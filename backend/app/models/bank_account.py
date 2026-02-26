"""BankAccount model - represents a user's bank account."""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.core.db import Base


class BankAccount(Base):
    """
    Bank account entity.

    Stores masked account number (last 4 digits only) for privacy.
    """

    __tablename__ = "bank_accounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bank_name = Column(String, nullable=False)
    account_number_masked = Column(String, nullable=False)
    account_type = Column(String, nullable=False)
    display_name = Column(String, nullable=False)
    currency = Column(String, nullable=False, default="INR")
    created_at = Column(String, nullable=False)
    is_active = Column(Integer, nullable=False, default=1)

    statements = relationship("Statement", back_populates="account")
    transactions = relationship("Transaction", back_populates="account")
