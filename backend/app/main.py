"""
FinPilot FastAPI application entry point.

Configures CORS, registers API routers, and initializes the database on startup.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import accounts, statements, transactions
from app.core.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and other resources on startup."""
    await init_db()
    yield
    # Cleanup on shutdown (if needed)


app = FastAPI(
    title="FinPilot API",
    description="Local-first AI Financial Analyst for Indian salaried professionals",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(statements.router, prefix="/api/v1/statements", tags=["statements"])
app.include_router(transactions.router, prefix="/api/v1/transactions", tags=["transactions"])
app.include_router(accounts.router, prefix="/api/v1/accounts", tags=["accounts"])


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint for load balancers and monitoring."""
    return {"status": "ok"}
