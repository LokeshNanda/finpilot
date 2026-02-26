"""Pydantic schemas for statements."""

from pydantic import BaseModel


class StatementResponse(BaseModel):
    """Schema for statement response."""

    id: int
    account_id: int
    filename: str
    from_date: str
    to_date: str
    bank_name: str
    parsed_at: str
    tx_count: int
    status: str

    class Config:
        """Pydantic config."""

        from_attributes = True


class StatementListResponse(BaseModel):
    """Schema for statement list response."""

    statements: list[StatementResponse]
