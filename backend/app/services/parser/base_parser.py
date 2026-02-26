"""
Abstract base class for bank statement PDF parsers.

Each bank implements its own parser extending BaseBankParser.
"""

import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class RawTransaction:
    """
    Raw transaction extracted from a bank statement PDF.

    All amounts in paise. date/value_date in ISO 8601.
    source_hash is MD5 of raw row for deduplication.
    """

    date: str
    value_date: str | None
    description: str
    debit_paise: int
    credit_paise: int
    balance_paise: int | None
    source_hash: str


class BaseBankParser(ABC):
    """Abstract base for bank-specific statement parsers."""

    bank_name: str = ""

    @abstractmethod
    def can_parse(self, text: str) -> bool:
        """Return True if this parser can handle the given PDF text."""
        ...

    @abstractmethod
    def parse(self, filepath: str, password: str | None = None) -> list[RawTransaction]:
        """Extract transactions from the PDF. Raise ParserError on failure."""
        ...

    def compute_hash(self, row: str) -> str:
        """Compute MD5 hash of raw row for deduplication."""
        return hashlib.md5(row.encode()).hexdigest()
