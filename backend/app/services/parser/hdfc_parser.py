"""
HDFC Bank statement PDF parser.

Handles table-based HDFC statements. Password-protected PDFs use DOB (DDMMYYYY).
"""

import logging
import re
from datetime import datetime
from pathlib import Path

import pdfplumber

from app.core.exceptions import ParserError
from app.services.parser.base_parser import BaseBankParser, RawTransaction

logger = logging.getLogger(__name__)


class HDFCParser(BaseBankParser):
    """Parser for HDFC Bank statement PDFs."""

    bank_name = "HDFC"
    HEADER_MARKER = "HDFC BANK"
    DATE_PATTERN = r"\d{2}/\d{2}/\d{4}"

    def can_parse(self, text: str) -> bool:
        """Return True if PDF contains HDFC Bank markers."""
        return "HDFC BANK" in text.upper() or "HDFCBANK" in text.upper()

    def parse(self, filepath: str, password: str | None = None) -> list[RawTransaction]:
        """
        Extract transactions from HDFC PDF.

        Raises ParserError on password-protected file without password,
        or on corrupt/invalid PDF.
        """
        path = Path(filepath)
        if not path.exists():
            raise ParserError(f"File not found: {filepath}")

        transactions: list[RawTransaction] = []
        try:
            with pdfplumber.open(str(path), password=password) as pdf:
                for page in pdf.pages:
                    tables = page.extract_tables()
                    for table in tables or []:
                        for row in table or []:
                            tx = self._parse_hdfc_row(row)
                            if tx:
                                transactions.append(tx)
        except Exception as e:
            err_msg = str(e).lower()
            if "password" in err_msg or "encrypted" in err_msg:
                raise ParserError(
                    "PDF is password-protected. Provide password (often DOB as DDMMYYYY)."
                ) from e
            raise ParserError(f"Cannot parse PDF: {e}") from e

        return transactions

    def _parse_hdfc_row(self, row: list[str | None]) -> RawTransaction | None:
        """
        Parse single HDFC table row.

        Format: [Date, Narration, Value Date, Debit, Credit, Balance]
        """
        if not row or len(row) < 6:
            return None

        date_str, narration, value_date, debit, credit, balance = row[:6]
        if not date_str or not re.match(self.DATE_PATTERN, str(date_str).strip()):
            return None

        debit_paise = self._parse_amount(debit)
        credit_paise = self._parse_amount(credit)
        balance_paise = self._parse_amount(balance) or None

        raw_str = "|".join(str(x or "") for x in row)
        return RawTransaction(
            date=self._normalize_date(str(date_str).strip()),
            value_date=self._normalize_date(str(value_date).strip()) if value_date else None,
            description=str(narration).strip() if narration else "",
            debit_paise=debit_paise,
            credit_paise=credit_paise,
            balance_paise=balance_paise,
            source_hash=self.compute_hash(raw_str),
        )

    def _parse_amount(self, value: str | None) -> int:
        """Convert Indian format '1,50,000.00' to paise."""
        if not value or not str(value).strip():
            return 0
        cleaned = re.sub(r"[,\s]", "", str(value).strip())
        try:
            return int(float(cleaned) * 100)
        except (ValueError, TypeError):
            return 0

    def _normalize_date(self, date_str: str) -> str:
        """Convert DD/MM/YYYY to ISO 8601 YYYY-MM-DD."""
        try:
            return datetime.strptime(date_str.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")
        except ValueError:
            return date_str
