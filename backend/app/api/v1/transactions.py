"""Transactions API routes - list, update, summary."""

import calendar
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.exceptions import NotFoundError
from app.models.transaction import Transaction
from app.schemas.transaction import (
    CategorySummary,
    TransactionListResponse,
    TransactionResponse,
    TransactionSummaryResponse,
    TransactionUpdate,
)

router = APIRouter()


@router.get("/", response_model=TransactionListResponse)
async def list_transactions(
    account_id: int | None = Query(None),
    category: str | None = Query(None),
    from_date: str | None = Query(None),
    to_date: str | None = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> TransactionListResponse:
    """List transactions with optional filters."""
    q = select(Transaction)
    count_q = select(func.count(Transaction.id))

    if account_id is not None:
        q = q.where(Transaction.account_id == account_id)
        count_q = count_q.where(Transaction.account_id == account_id)
    if category:
        q = q.where(Transaction.category == category)
        count_q = count_q.where(Transaction.category == category)
    if from_date:
        q = q.where(Transaction.date >= from_date)
        count_q = count_q.where(Transaction.date >= from_date)
    if to_date:
        q = q.where(Transaction.date <= to_date)
        count_q = count_q.where(Transaction.date <= to_date)

    total_result = await db.execute(count_q)
    total = total_result.scalar() or 0

    q = q.order_by(Transaction.date.desc()).limit(limit).offset(offset)
    result = await db.execute(q)
    transactions = result.scalars().all()

    return TransactionListResponse(
        transactions=[TransactionResponse.model_validate(t) for t in transactions],
        total=total,
    )


@router.patch("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: int,
    payload: TransactionUpdate,
    db: AsyncSession = Depends(get_db),
) -> TransactionResponse:
    """Update transaction category, subcategory, or notes."""
    result = await db.execute(select(Transaction).where(Transaction.id == transaction_id))
    tx = result.scalar_one_or_none()
    if not tx:
        raise HTTPException(404, "Transaction not found")

    if payload.category is not None:
        tx.category = payload.category
    if payload.subcategory is not None:
        tx.subcategory = payload.subcategory
    if payload.notes is not None:
        tx.notes = payload.notes

    await db.flush()
    await db.refresh(tx)
    return TransactionResponse.model_validate(tx)


@router.get("/summary", response_model=TransactionSummaryResponse)
async def transactions_summary(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    account_id: int | None = Query(None),
    db: AsyncSession = Depends(get_db),
) -> TransactionSummaryResponse:
    """Monthly totals by category."""
    from_str = f"{year}-{month:02d}-01"
    last_day = calendar.monthrange(year, month)[1]
    to_str = f"{year}-{month:02d}-{last_day}"

    income_q = select(func.coalesce(func.sum(Transaction.amount_paise), 0)).where(
        Transaction.date >= from_str,
        Transaction.date <= to_str,
        Transaction.amount_paise > 0,
    )
    expense_q = select(func.coalesce(func.sum(Transaction.amount_paise), 0)).where(
        Transaction.date >= from_str,
        Transaction.date <= to_str,
        Transaction.amount_paise < 0,
    )
    if account_id:
        income_q = income_q.where(Transaction.account_id == account_id)
        expense_q = expense_q.where(Transaction.account_id == account_id)

    inc_r = await db.execute(income_q)
    exp_r = await db.execute(expense_q)
    income_paise = inc_r.scalar() or 0
    expense_paise = abs(exp_r.scalar() or 0)

    cat_q = (
        select(
            Transaction.category,
            func.sum(Transaction.amount_paise).label("total"),
            func.count(Transaction.id).label("cnt"),
        )
        .where(
            Transaction.date >= from_str,
            Transaction.date <= to_str,
            Transaction.amount_paise < 0,
            Transaction.category.isnot(None),
        )
        .group_by(Transaction.category)
    )
    if account_id:
        cat_q = cat_q.where(Transaction.account_id == account_id)
    cat_result = await db.execute(cat_q)
    by_category = [
        CategorySummary(
            category=r[0] or "uncategorized",
            total_paise=abs(r[1]),
            count=r[2],
        )
        for r in cat_result.all()
    ]

    return TransactionSummaryResponse(
        year=year,
        month=month,
        income_paise=income_paise,
        expense_paise=expense_paise,
        by_category=by_category,
    )
