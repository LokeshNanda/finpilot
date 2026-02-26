"""Pydantic schemas for bank accounts."""

from pydantic import BaseModel


class BankAccountBase(BaseModel):
    """Base schema for bank account."""

    bank_name: str
    account_number_masked: str
    account_type: str
    display_name: str
    currency: str = "INR"


class BankAccountCreate(BankAccountBase):
    """Schema for creating bank account."""

    pass


class BankAccountResponse(BankAccountBase):
    """Schema for bank account response."""

    id: int
    is_active: int = 1

    class Config:
        """Pydantic config."""

        from_attributes = True


class BalanceResponse(BaseModel):
    """Schema for account balance response."""

    account_id: int
    balance_paise: int
