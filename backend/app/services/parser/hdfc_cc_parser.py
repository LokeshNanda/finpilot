"""
HDFC Credit Card statement PDF parser.

Handles Infinia and other HDFC credit card statements.
Format: "DD/MM/YYYY| HH:MM DESCRIPTION + C amount" (credit) or "C amount" (debit)
"""

import logging
import re
from datetime import datetime
from pathlib import Path

import pdfplumber

from app.core.exceptions import ParserError
from app.services.parser.base_parser import BaseBankParser, RawTransaction

logger = logging.getLogger(__name__)

# Match transaction rows: "18/01/2026| 20:59 DESCRIPTION C 308.65 l" or "+ C 47,704.00 l"
DATE_TIME_PATTERN = re.compile(r"(\d{2}/\d{2}/\d{4})\|\s*\d{1,2}:\d{2}")
AMOUNT_PATTERN = re.compile(r"C\s*([\d,]+\.?\d*)\s*l?\s*$")
CREDIT_INDICATOR = " + C "  # Payment/refund has "+ C " before amount


class HDFCCreditCardParser(BaseBankParser):
    """Parser for HDFC Credit Card statement PDFs."""

    bank_name = "HDFC Credit Card"

    def can_parse(self, text: str) -> bool:
        """Return True if PDF is HDFC Credit Card statement."""
        upper = text.upper()
        return ("HDFC" in upper or "HDFC BANK" in upper) and (
            "CREDIT CARD" in upper or "INFINIA" in upper
        )

    def parse(self, filepath: str, password: str | None = None) -> list[RawTransaction]:
        """
        Extract transactions from HDFC Credit Card PDF.

        Each row format: "DD/MM/YYYY| HH:MM DESCRIPTION C amount" or "+ C amount" for payments.
        """
        path = Path(filepath)
        if not path.exists():
            raise ParserError(f"File not found: {filepath}")

        transactions: list[RawTransaction] = []
        seen_hashes: set[str] = set()

        try:
            with pdfplumber.open(str(path), password=password) as pdf:
                for page in pdf.pages:
                    tables = page.extract_tables()
                    for table in tables or []:
                        for row in table or []:
                            for cell in row:
                                if not cell or not isinstance(cell, str):
                                    continue
                                for line in cell.split("\n"):
                                    tx = self._parse_cc_row(line.strip())
                                    if tx and tx.source_hash not in seen_hashes:
                                        seen_hashes.add(tx.source_hash)
                                        transactions.append(tx)
        except Exception as e:
            err_msg = str(e).lower()
            if "password" in err_msg or "encrypted" in err_msg:
                raise ParserError(
                    "PDF is password-protected. Provide password."
                ) from e
            raise ParserError(f"Cannot parse PDF: {e}") from e

        return transactions

    def _parse_cc_row(self, line: str) -> RawTransaction | None:
        """
        Parse single credit card transaction line.

        Format: "18/01/2026| 20:59 ADITYA BIRLA FASHION C 308.65 l"
        Or: "26/01/2026| 12:39 BPPY CC PAYMENT ... + C 47,704.00 l"
        """
        if not line or "DATE & TIME" in line or "TRANSACTION DESCRIPTION" in line:
            return None

        date_match = DATE_TIME_PATTERN.search(line)
        amount_match = AMOUNT_PATTERN.search(line)
        if not date_match or not amount_match:
            return None

        date_str = date_match.group(1)
        amount_str = amount_match.group(1).replace(",", "")
        try:
            amount_paise = int(float(amount_str) * 100)
        except ValueError:
            return None

        is_credit = CREDIT_INDICATOR in line
        debit_paise = 0 if is_credit else amount_paise
        credit_paise = amount_paise if is_credit else 0

        # Description: between date/time and amount
        desc_start = date_match.end()
        desc_end = amount_match.start()
        description = line[desc_start:desc_end].strip()
        # Clean up: remove " + 10" (rewards) and trailing " + " before "C"
        description = re.sub(r"\s+\+\s*\d+\s*$", "", description).strip()
        description = re.sub(r"\s+\+\s*$", "", description).strip()

        if not description:
            return None

        try:
            normalized_date = datetime.strptime(date_str, "%d/%m/%Y").strftime("%Y-%m-%d")
        except ValueError:
            return None

        source_hash = self.compute_hash(line)
        return RawTransaction(
            date=normalized_date,
            value_date=normalized_date,
            description=description[:500],
            debit_paise=debit_paise,
            credit_paise=credit_paise,
            balance_paise=None,
            source_hash=source_hash,
        )
