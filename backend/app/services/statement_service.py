"""
Statement upload and processing service.

Orchestrates: PDF parse → categorize → store.
"""

import logging
from datetime import datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ParserError, UnsupportedBankError
from app.models.bank_account import BankAccount
from app.models.statement import Statement
from app.models.transaction import Transaction
from app.services.categorizer.rule_engine import categorize
from app.services.parser.base_parser import RawTransaction
from app.services.parser.parser_factory import get_parser

logger = logging.getLogger(__name__)


async def process_statement_upload(
    session: AsyncSession,
    filepath: str,
    filename: str,
    password: str | None = None,
) -> tuple[Statement, int]:
    """
    Parse PDF, categorize, and store transactions.

    Returns (Statement, tx_count). Creates bank account if needed.
    """
    parser = get_parser(filepath, password)
    raw_txs = parser.parse(filepath, password)

    if not raw_txs:
        raise ParserError("No transactions found in PDF")

    # Infer account from first transaction - use bank name + masked from filename
    bank_name = parser.bank_name
    account_masked = "XXXX"  # Will be updated when we extract from PDF
    from_date = min(t.date for t in raw_txs)
    to_date = max(t.date for t in raw_txs)

    # Find or create bank account
    result = await session.execute(
        select(BankAccount).where(
            BankAccount.bank_name == bank_name,
            BankAccount.is_active == 1,
        ).limit(1)
    )
    account = result.scalar_one_or_none()
    if not account:
        account = BankAccount(
            bank_name=bank_name,
            account_number_masked=account_masked,
            account_type="savings",
            display_name=f"{bank_name} Account",
            currency="INR",
            created_at=datetime.utcnow().isoformat(),
            is_active=1,
        )
        session.add(account)
        await session.flush()

    now = datetime.utcnow().isoformat()
    statement = Statement(
        account_id=account.id,
        filename=filename,
        from_date=from_date,
        to_date=to_date,
        bank_name=bank_name,
        parsed_at=now,
        tx_count=0,
        status="success",
    )
    session.add(statement)
    await session.flush()

    # Check existing hashes to skip duplicates
    existing = await session.execute(
        select(Transaction.source_hash).where(Transaction.account_id == account.id)
    )
    existing_hashes = set(existing.scalars().all())

    stored = 0
    for raw in raw_txs:
        if raw.source_hash in existing_hashes:
            logger.debug("Duplicate transaction skipped: %s", raw.source_hash)
            continue
        category, subcategory = categorize(raw.description)
        amount_paise = raw.credit_paise - raw.debit_paise
        tx = Transaction(
            account_id=account.id,
            date=raw.date,
            value_date=raw.value_date,
            amount_paise=amount_paise,
            balance_paise=raw.balance_paise,
            description=raw.description,
            raw_description=raw.description,
            category=category,
            subcategory=subcategory,
            source_hash=raw.source_hash,
            statement_id=statement.id,
            created_at=now,
        )
        session.add(tx)
        existing_hashes.add(raw.source_hash)
        stored += 1

    statement.tx_count = stored
    statement.status = "success" if stored == len(raw_txs) else "partial"
    return statement, stored
