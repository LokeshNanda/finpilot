"""Goal model - financial goals (retirement, education, custom)."""

from sqlalchemy import Column, Float, Integer, String

from app.core.db import Base


class Goal(Base):
    """Financial goal entity for goal planner module."""

    __tablename__ = "goals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    goal_type = Column(String, nullable=False)
    target_amount_paise = Column(Integer, nullable=False)
    current_amount_paise = Column(Integer, nullable=False, default=0)
    target_date = Column(String, nullable=False)
    monthly_sip_paise = Column(Integer, nullable=False, default=0)
    expected_return_rate = Column(Float, nullable=False, default=0.12)
    notes = Column(String, nullable=True)
    created_at = Column(String, nullable=False)
    is_active = Column(Integer, nullable=False, default=1)
