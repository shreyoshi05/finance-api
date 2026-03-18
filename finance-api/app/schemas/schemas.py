from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


# ── Auth Schemas 
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# ── Transaction Schemas 
class TransactionCreate(BaseModel):
    title: str
    amount: float
    category: str
    type: TransactionType
    description: Optional[str] = None


class TransactionUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[float] = None
    category: Optional[str] = None
    description: Optional[str] = None


class TransactionResponse(BaseModel):
    id: int
    title: str
    amount: float
    category: str
    type: TransactionType
    description: Optional[str]
    date: datetime

    class Config:
        from_attributes = True


# ── Budget Schemas
class BudgetCreate(BaseModel):
    category: str
    limit_amount: float
    month: int
    year: int


class BudgetResponse(BaseModel):
    id: int
    category: str
    limit_amount: float
    month: int
    year: int

    class Config:
        from_attributes = True


# ── Analytics Schemas 
class SpendingSummary(BaseModel):
    total_income: float
    total_expense: float
    net_balance: float
    category_breakdown: dict


class BudgetAlert(BaseModel):
    category: str
    budget_limit: float
    spent: float
    percentage_used: float
    status: str  # "safe", "warning", "exceeded"
