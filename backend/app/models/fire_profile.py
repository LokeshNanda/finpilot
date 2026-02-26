"""FIRE profile model - retirement simulation parameters."""

from sqlalchemy import Column, Float, Integer, String

from app.core.db import Base


class FireProfile(Base):
    """FIRE (Financial Independence, Retire Early) simulation profile."""

    __tablename__ = "fire_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False, default="Default")
    current_age = Column(Integer, nullable=False)
    target_retirement_age = Column(Integer, nullable=False)
    monthly_expenses_paise = Column(Integer, nullable=False)
    current_corpus_paise = Column(Integer, nullable=False)
    nps_corpus_paise = Column(Integer, nullable=False, default=0)
    epf_corpus_paise = Column(Integer, nullable=False, default=0)
    monthly_savings_paise = Column(Integer, nullable=False)
    expected_return_rate = Column(Float, nullable=False, default=0.12)
    inflation_rate = Column(Float, nullable=False, default=0.06)
    home_loan_outstanding_paise = Column(Integer, nullable=False, default=0)
    home_loan_emi_paise = Column(Integer, nullable=False, default=0)
    home_loan_end_date = Column(String, nullable=True)
    created_at = Column(String, nullable=False)
    updated_at = Column(String, nullable=False)
