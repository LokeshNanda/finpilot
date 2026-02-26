"""Statement model - represents an uploaded bank statement PDF."""

from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.core.db import Base


class Statement(Base):
    """
    Uploaded bank statement record.

    Tracks parsing status and links to extracted transactions.
    """

    __tablename__ = "statements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(Integer, ForeignKey("bank_accounts.id"), nullable=False)
    filename = Column(String, nullable=False)
    from_date = Column(String, nullable=False)
    to_date = Column(String, nullable=False)
    bank_name = Column(String, nullable=False)
    parsed_at = Column(String, nullable=False)
    tx_count = Column(Integer, nullable=False)
    status = Column(String, nullable=False)

    account = relationship("BankAccount", back_populates="statements")
    transactions = relationship("Transaction", back_populates="statement")
