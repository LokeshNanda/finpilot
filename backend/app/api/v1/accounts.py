"""Accounts API routes - list and balance."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.models.bank_account import BankAccount
from app.models.transaction import Transaction
from app.schemas.account import BalanceResponse, BankAccountResponse

router = APIRouter()


@router.get("/", response_model=list[BankAccountResponse])
async def list_accounts(
    db: AsyncSession = Depends(get_db),
) -> list[BankAccountResponse]:
    """List all bank accounts."""
    result = await db.execute(
        select(BankAccount).where(BankAccount.is_active == 1).order_by(BankAccount.id)
    )
    accounts = result.scalars().all()
    return [BankAccountResponse.model_validate(a) for a in accounts]


@router.get("/{account_id}/balance", response_model=BalanceResponse)
async def get_account_balance(
    account_id: int,
    db: AsyncSession = Depends(get_db),
) -> BalanceResponse:
    """Get current balance for account (latest transaction balance)."""
    result = await db.execute(
        select(BankAccount).where(BankAccount.id == account_id, BankAccount.is_active == 1)
    )
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(404, "Account not found")

    balance_q = (
        select(Transaction.balance_paise)
        .where(Transaction.account_id == account_id)
        .order_by(Transaction.date.desc(), Transaction.id.desc())
        .limit(1)
    )
    bal_result = await db.execute(balance_q)
    balance_paise = bal_result.scalar_one_or_none() or 0

    return BalanceResponse(account_id=account_id, balance_paise=balance_paise)
