"""
SQLAlchemy models.

Import all models here so they are registered with Base.metadata for migrations.
"""

from app.models.bank_account import BankAccount
from app.models.category_rule import CategoryRule
from app.models.fire_profile import FireProfile
from app.models.goal import Goal
from app.models.setting import Setting
from app.models.statement import Statement
from app.models.transaction import Transaction

__all__ = [
    "BankAccount",
    "CategoryRule",
    "FireProfile",
    "Goal",
    "Setting",
    "Statement",
    "Transaction",
]
