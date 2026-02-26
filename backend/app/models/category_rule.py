"""Category rule model - user-customized categorization rules."""

from sqlalchemy import Column, Integer, String

from app.core.db import Base


class CategoryRule(Base):
    """User-customized category rule (YAML is default source)."""

    __tablename__ = "category_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pattern = Column(String, nullable=False)
    category = Column(String, nullable=False)
    subcategory = Column(String, nullable=True)
    priority = Column(Integer, nullable=False, default=0)
    is_active = Column(Integer, nullable=False, default=1)
    source = Column(String, nullable=False, default="user")
