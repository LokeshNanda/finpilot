"""Pydantic schemas for transactions."""

from pydantic import BaseModel


class TransactionBase(BaseModel):
    """Base schema for transaction."""

    date: str
    amount_paise: int
    description: str
    category: str | None = None
    subcategory: str | None = None
    notes: str | None = None


class TransactionResponse(BaseModel):
    """Schema for transaction response."""

    id: int
    account_id: int
    date: str
    value_date: str | None
    amount_paise: int
    balance_paise: int | None
    description: str
    raw_description: str | None
    category: str | None
    subcategory: str | None
    merchant: str | None
    notes: str | None

    class Config:
        """Pydantic config."""

        from_attributes = True


class TransactionUpdate(BaseModel):
    """Schema for transaction update (category, notes)."""

    category: str | None = None
    subcategory: str | None = None
    notes: str | None = None


class TransactionListResponse(BaseModel):
    """Schema for transaction list response."""

    transactions: list[TransactionResponse]
    total: int


class CategorySummary(BaseModel):
    """Schema for category summary."""

    category: str
    total_paise: int
    count: int


class TransactionSummaryResponse(BaseModel):
    """Schema for monthly summary by category."""

    year: int
    month: int
    income_paise: int
    expense_paise: int
    by_category: list[CategorySummary]
