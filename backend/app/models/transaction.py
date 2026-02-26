"""Transaction model - individual bank transaction."""

from sqlalchemy import Boolean, Column, ForeignKey, Index, Integer, String
from sqlalchemy.orm import relationship

from app.core.db import Base


class Transaction(Base):
    """
    Bank transaction entity.

    amount_paise: positive = credit, negative = debit.
    source_hash prevents duplicate imports.
    """

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(Integer, ForeignKey("bank_accounts.id"), nullable=False)
    date = Column(String, nullable=False)
    value_date = Column(String, nullable=True)
    amount_paise = Column(Integer, nullable=False)
    balance_paise = Column(Integer, nullable=True)
    description = Column(String, nullable=False)
    raw_description = Column(String, nullable=True)
    category = Column(String, nullable=True)
    subcategory = Column(String, nullable=True)
    merchant = Column(String, nullable=True)
    is_recurring = Column(Integer, nullable=False, default=0)
    is_split = Column(Integer, nullable=False, default=0)
    parent_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)
    source_hash = Column(String, nullable=False, unique=True)
    statement_id = Column(Integer, ForeignKey("statements.id"), nullable=True)
    notes = Column(String, nullable=True)
    created_at = Column(String, nullable=False)

    account = relationship("BankAccount", back_populates="transactions")
    statement = relationship("Statement", back_populates="transactions")

    __table_args__ = (
        Index("ix_transactions_account_date", "account_id", "date"),
        Index("ix_transactions_date", "date"),
        Index("ix_transactions_category", "category"),
        Index("ix_transactions_source_hash", "source_hash"),
    )
