"""Initial schema - bank_accounts, transactions, statements, goals, fire_profiles, category_rules, settings

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all initial tables."""
    op.create_table(
        "bank_accounts",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("bank_name", sa.String(), nullable=False),
        sa.Column("account_number_masked", sa.String(), nullable=False),
        sa.Column("account_type", sa.String(), nullable=False),
        sa.Column("display_name", sa.String(), nullable=False),
        sa.Column("currency", sa.String(), nullable=False, server_default="INR"),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("is_active", sa.Integer(), nullable=False, server_default="1"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "statements",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("account_id", sa.Integer(), nullable=False),
        sa.Column("filename", sa.String(), nullable=False),
        sa.Column("from_date", sa.String(), nullable=False),
        sa.Column("to_date", sa.String(), nullable=False),
        sa.Column("bank_name", sa.String(), nullable=False),
        sa.Column("parsed_at", sa.String(), nullable=False),
        sa.Column("tx_count", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["bank_accounts.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "transactions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("account_id", sa.Integer(), nullable=False),
        sa.Column("date", sa.String(), nullable=False),
        sa.Column("value_date", sa.String(), nullable=True),
        sa.Column("amount_paise", sa.Integer(), nullable=False),
        sa.Column("balance_paise", sa.Integer(), nullable=True),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column("raw_description", sa.String(), nullable=True),
        sa.Column("category", sa.String(), nullable=True),
        sa.Column("subcategory", sa.String(), nullable=True),
        sa.Column("merchant", sa.String(), nullable=True),
        sa.Column("is_recurring", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_split", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("parent_id", sa.Integer(), nullable=True),
        sa.Column("source_hash", sa.String(), nullable=False),
        sa.Column("statement_id", sa.Integer(), nullable=True),
        sa.Column("notes", sa.String(), nullable=True),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["bank_accounts.id"]),
        sa.ForeignKeyConstraint(["parent_id"], ["transactions.id"]),
        sa.ForeignKeyConstraint(["statement_id"], ["statements.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_hash"),
    )
    op.create_index("ix_transactions_account_date", "transactions", ["account_id", "date"])
    op.create_index("ix_transactions_date", "transactions", ["date"])
    op.create_index("ix_transactions_category", "transactions", ["category"])
    op.create_index("ix_transactions_source_hash", "transactions", ["source_hash"])

    op.create_table(
        "goals",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("goal_type", sa.String(), nullable=False),
        sa.Column("target_amount_paise", sa.Integer(), nullable=False),
        sa.Column("current_amount_paise", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("target_date", sa.String(), nullable=False),
        sa.Column("monthly_sip_paise", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("expected_return_rate", sa.Float(), nullable=False, server_default="0.12"),
        sa.Column("notes", sa.String(), nullable=True),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("is_active", sa.Integer(), nullable=False, server_default="1"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "fire_profiles",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(), nullable=False, server_default="Default"),
        sa.Column("current_age", sa.Integer(), nullable=False),
        sa.Column("target_retirement_age", sa.Integer(), nullable=False),
        sa.Column("monthly_expenses_paise", sa.Integer(), nullable=False),
        sa.Column("current_corpus_paise", sa.Integer(), nullable=False),
        sa.Column("nps_corpus_paise", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("epf_corpus_paise", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("monthly_savings_paise", sa.Integer(), nullable=False),
        sa.Column("expected_return_rate", sa.Float(), nullable=False, server_default="0.12"),
        sa.Column("inflation_rate", sa.Float(), nullable=False, server_default="0.06"),
        sa.Column("home_loan_outstanding_paise", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("home_loan_emi_paise", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("home_loan_end_date", sa.String(), nullable=True),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("updated_at", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "category_rules",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("pattern", sa.String(), nullable=False),
        sa.Column("category", sa.String(), nullable=False),
        sa.Column("subcategory", sa.String(), nullable=True),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("source", sa.String(), nullable=False, server_default="user"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "settings",
        sa.Column("key", sa.String(), nullable=False),
        sa.Column("value", sa.String(), nullable=False),
        sa.Column("updated_at", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("key"),
    )


def downgrade() -> None:
    """Drop all tables."""
    op.drop_table("settings")
    op.drop_table("category_rules")
    op.drop_table("fire_profiles")
    op.drop_table("goals")
    op.drop_index("ix_transactions_source_hash", table_name="transactions")
    op.drop_index("ix_transactions_category", table_name="transactions")
    op.drop_index("ix_transactions_date", table_name="transactions")
    op.drop_index("ix_transactions_account_date", table_name="transactions")
    op.drop_table("transactions")
    op.drop_table("statements")
    op.drop_table("bank_accounts")
