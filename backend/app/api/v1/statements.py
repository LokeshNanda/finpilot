"""Statements API routes - PDF upload and listing."""

import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.exceptions import ParserError, UnsupportedBankError
from app.models.statement import Statement
from app.schemas.statement import StatementListResponse, StatementResponse
from app.services.statement_service import process_statement_upload

router = APIRouter()


@router.post("/upload", response_model=dict)
async def upload_statement(
    file: UploadFile = File(...),
    password: str | None = Form(None, description="PDF password if statement is encrypted (e.g. DOB as DDMMYYYY for HDFC)"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Upload PDF bank statement.

    Detects bank, parses transactions, categorizes, and stores.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "File must be a PDF")

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        statement, tx_count = await process_statement_upload(
            db, tmp_path, file.filename, password
        )
        await db.refresh(statement)
        return {
            "id": statement.id,
            "filename": statement.filename,
            "tx_count": tx_count,
            "status": statement.status,
        }
    except (ParserError, UnsupportedBankError) as e:
        raise HTTPException(400, str(e))
    finally:
        Path(tmp_path).unlink(missing_ok=True)


@router.get("/", response_model=StatementListResponse)
async def list_statements(
    db: AsyncSession = Depends(get_db),
) -> StatementListResponse:
    """List all uploaded statements."""
    result = await db.execute(
        select(Statement).order_by(Statement.parsed_at.desc())
    )
    statements = result.scalars().all()
    return StatementListResponse(
        statements=[StatementResponse.model_validate(s) for s in statements]
    )
