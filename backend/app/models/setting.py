"""Setting model - key-value application settings."""

from sqlalchemy import Column, String

from app.core.db import Base


class Setting(Base):
    """Application settings (AI keys, theme, financial year)."""

    __tablename__ = "settings"

    key = Column(String, primary_key=True)
    value = Column(String, nullable=False)
    updated_at = Column(String, nullable=False)
