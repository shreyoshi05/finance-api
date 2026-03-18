from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List
from datetime import datetime
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.finance import Transaction, Budget, TransactionType
from app.schemas.schemas import SpendingSummary, BudgetAlert

router = APIRouter()


@router.get("/summary", response_model=SpendingSummary)
def get_spending_summary(
    month: int = Query(datetime.now().month, ge=1, le=12),
    year: int = Query(datetime.now().year),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get income vs expense summary with category breakdown for a given month."""
    transactions = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        extract("month", Transaction.date) == month,
        extract("year", Transaction.date) == year
    ).all()

    total_income = sum(t.amount for t in transactions if t.type == TransactionType.income)
    total_expense = sum(t.amount for t in transactions if t.type == TransactionType.expense)

    category_breakdown = {}
    for t in transactions:
        if t.type == TransactionType.expense:
            category_breakdown[t.category] = category_breakdown.get(t.category, 0) + t.amount

    return SpendingSummary(
        total_income=round(total_income, 2),
        total_expense=round(total_expense, 2),
        net_balance=round(total_income - total_expense, 2),
        category_breakdown={k: round(v, 2) for k, v in category_breakdown.items()}
    )


@router.get("/budget-alerts", response_model=List[BudgetAlert])
def get_budget_alerts(
    month: int = Query(datetime.now().month, ge=1, le=12),
    year: int = Query(datetime.now().year),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Check how much of each budget has been used and flag overspending."""
    budgets = db.query(Budget).filter(
        Budget.user_id == current_user.id,
        Budget.month == month,
        Budget.year == year
    ).all()

    alerts = []
    for budget in budgets:
        spent = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.category == budget.category,
            Transaction.type == TransactionType.expense,
            extract("month", Transaction.date) == month,
            extract("year", Transaction.date) == year
        ).scalar() or 0.0

        pct = round((spent / budget.limit_amount) * 100, 1) if budget.limit_amount else 0

        if pct >= 100:
            status = "exceeded"
        elif pct >= 80:
            status = "warning"
        else:
            status = "safe"

        alerts.append(BudgetAlert(
            category=budget.category,
            budget_limit=budget.limit_amount,
            spent=round(spent, 2),
            percentage_used=pct,
            status=status
        ))

    return alerts
