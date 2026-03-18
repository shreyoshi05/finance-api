import pytest
import os

# Point to SQLite BEFORE importing app so database.py picks it up
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base, get_db

# Use SQLite for tests (no Postgres needed)
SQLALCHEMY_TEST_URL = "sqlite:///./test.db"
test_engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

Base.metadata.create_all(bind=test_engine)

from app.main import app   # noqa: E402 — must import after env var is set


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield


def register_and_login():
    client.post("/api/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123"
    })
    response = client.post("/api/auth/login", data={
        "username": "testuser",
        "password": "testpassword123"
    })
    return response.json()["access_token"]


# ── Auth Tests ────────────────────────────────────────────────
def test_register_user():
    response = client.post("/api/auth/register", json={
        "username": "newuser",
        "email": "new@example.com",
        "password": "password123"
    })
    assert response.status_code == 201
    assert response.json()["username"] == "newuser"


def test_register_duplicate_email():
    client.post("/api/auth/register", json={
        "username": "user1", "email": "dup@example.com", "password": "pass123"
    })
    response = client.post("/api/auth/register", json={
        "username": "user2", "email": "dup@example.com", "password": "pass123"
    })
    assert response.status_code == 400


def test_login_success():
    token = register_and_login()
    assert token is not None


def test_login_wrong_password():
    client.post("/api/auth/register", json={
        "username": "user1", "email": "u@e.com", "password": "correct"
    })
    response = client.post("/api/auth/login", data={
        "username": "user1", "password": "wrong"
    })
    assert response.status_code == 401


# ── Transaction Tests ─────────────────────────────────────────
def test_create_transaction():
    token = register_and_login()
    response = client.post("/api/transactions/", json={
        "title": "Salary", "amount": 50000.0, "category": "income", "type": "income"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 201
    assert response.json()["amount"] == 50000.0


def test_get_transactions():
    token = register_and_login()
    client.post("/api/transactions/", json={
        "title": "Rent", "amount": 10000.0, "category": "housing", "type": "expense"
    }, headers={"Authorization": f"Bearer {token}"})
    response = client.get("/api/transactions/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_delete_transaction():
    token = register_and_login()
    create_resp = client.post("/api/transactions/", json={
        "title": "Coffee", "amount": 150.0, "category": "food", "type": "expense"
    }, headers={"Authorization": f"Bearer {token}"})
    t_id = create_resp.json()["id"]
    del_resp = client.delete(f"/api/transactions/{t_id}", headers={"Authorization": f"Bearer {token}"})
    assert del_resp.status_code == 204


def test_unauthorized_access():
    response = client.get("/api/transactions/")
    assert response.status_code == 401


# ── Analytics Tests ───────────────────────────────────────────
def test_spending_summary():
    token = register_and_login()
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/api/transactions/", json={
        "title": "Salary", "amount": 50000.0, "category": "salary", "type": "income"
    }, headers=headers)
    client.post("/api/transactions/", json={
        "title": "Groceries", "amount": 3000.0, "category": "food", "type": "expense"
    }, headers=headers)
    response = client.get("/api/analytics/summary", headers=headers)
    data = response.json()
    assert response.status_code == 200
    assert data["total_income"] == 50000.0
    assert data["total_expense"] == 3000.0
    assert data["net_balance"] == 47000.0


def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
