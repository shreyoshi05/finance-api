# 💰 Personal Finance Manager API

A production-grade **RESTful API** built with **Python + FastAPI** for tracking personal income, expenses, and budgets — with JWT authentication, PostgreSQL, Docker, and a CI/CD pipeline via GitHub Actions.

---

## 🏗️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI (Python 3.11) |
| Database | PostgreSQL 15 |
| ORM | SQLAlchemy 2.0 |
| Auth | JWT (python-jose + bcrypt) |
| Containerization | Docker + Docker Compose |
| CI/CD | GitHub Actions |
| Testing | Pytest + pytest-cov |

---

## 📁 Project Structure

```
finance-api/
├── app/
│   ├── core/
│   │   ├── database.py        # SQLAlchemy engine & session
│   │   └── security.py        # JWT creation, password hashing
│   ├── models/
│   │   ├── user.py            # User ORM model
│   │   └── finance.py         # Transaction & Budget ORM models
│   ├── routers/
│   │   ├── auth.py            # Register / Login endpoints
│   │   ├── transactions.py    # Full CRUD for transactions
│   │   ├── budgets.py         # Budget management endpoints
│   │   └── analytics.py       # Spending summary & budget alerts
│   ├── schemas/
│   │   └── schemas.py         # Pydantic request/response models
│   └── main.py                # App entry point
├── tests/
│   └── test_api.py            # 10+ pytest test cases
├── .github/
│   └── workflows/
│       └── ci.yml             # GitHub Actions CI/CD pipeline
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### Option 1 — Docker (Recommended)

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/finance-api.git
cd finance-api

# Start PostgreSQL + API together
docker-compose up --build

# API is live at http://localhost:8000
# Interactive docs at http://localhost:8000/docs
```

### Option 2 — Local Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your PostgreSQL credentials

# Run the server
uvicorn app.main:app --reload
```

### Environment Variables

Create a `.env` file:
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/financedb
SECRET_KEY=your-super-secret-key-change-in-production
```

---

## 📡 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login and get JWT token |

### Transactions
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/transactions/` | Create transaction |
| GET | `/api/transactions/` | Get all (with filters) |
| GET | `/api/transactions/{id}` | Get single transaction |
| PUT | `/api/transactions/{id}` | Update transaction |
| DELETE | `/api/transactions/{id}` | Delete transaction |

### Budgets
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/budgets/` | Set category budget |
| GET | `/api/budgets/` | List all budgets |
| DELETE | `/api/budgets/{id}` | Delete budget |

### Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/summary` | Monthly income vs expense breakdown |
| GET | `/api/analytics/budget-alerts` | Budget usage with overspend alerts |

---

## 🔒 Authentication Flow

```
POST /api/auth/register  →  Creates user with bcrypt-hashed password
POST /api/auth/login     →  Returns JWT token (expires in 30 mins)
All other endpoints      →  Require "Authorization: Bearer <token>" header
```

---

## 📊 Sample API Usage

**Register:**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "john", "email": "john@example.com", "password": "secure123"}'
```

**Login:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -d "username=john&password=secure123"
# Returns: {"access_token": "eyJ...", "token_type": "bearer"}
```

**Add Expense:**
```bash
curl -X POST http://localhost:8000/api/transactions/ \
  -H "Authorization: Bearer eyJ..." \
  -H "Content-Type: application/json" \
  -d '{"title": "Groceries", "amount": 2500, "category": "food", "type": "expense"}'
```

**Monthly Summary:**
```bash
curl http://localhost:8000/api/analytics/summary?month=3&year=2026 \
  -H "Authorization: Bearer eyJ..."
# Returns: total_income, total_expense, net_balance, category_breakdown
```

---

## ✅ Running Tests

```bash
# Run all tests with coverage report
pytest tests/ -v --cov=app --cov-report=term-missing
```

Expected output:
```
tests/test_api.py::test_register_user          PASSED
tests/test_api.py::test_register_duplicate_email PASSED
tests/test_api.py::test_login_success          PASSED
tests/test_api.py::test_login_wrong_password   PASSED
tests/test_api.py::test_create_transaction     PASSED
tests/test_api.py::test_get_transactions       PASSED
tests/test_api.py::test_delete_transaction     PASSED
tests/test_api.py::test_unauthorized_access    PASSED
tests/test_api.py::test_spending_summary       PASSED
tests/test_api.py::test_health_check           PASSED

---------- coverage: 87% ----------
```

---

## ⚙️ CI/CD Pipeline

Every push to `main` or `develop` triggers GitHub Actions to:

1. **Test** — runs all pytest tests with coverage
2. **Lint** — checks code quality with flake8
3. **Build** — builds Docker image and runs smoke test (on `main` only)

See `.github/workflows/ci.yml` for full pipeline config.

---

## 🔑 Security Highlights

- Passwords hashed with **bcrypt** (never stored in plain text)
- **JWT tokens** with expiry for stateless auth
- Every user can only access **their own data** (enforced at query level)
- Docker container runs as **non-root user**
- Environment variables used for all secrets (never hardcoded)

---

## 📝 Resume Bullet Points

Use these directly on your resume under this project:

```
Personal Finance Manager API | Python, FastAPI, PostgreSQL, Docker, GitHub Actions
• Designed and developed a secure RESTful API with JWT-based authentication and
  bcrypt password hashing, enforcing per-user data isolation across all endpoints
• Implemented full CRUD operations for financial transactions and budgets using
  SQLAlchemy ORM with PostgreSQL, supporting category-wise filtering and pagination
• Built an analytics module to compute monthly income/expense summaries and generate
  real-time budget overspend alerts across spending categories
• Containerized application using Docker and Docker Compose for consistent local and
  production environments; configured non-root container user for security compliance
• Established CI/CD pipeline via GitHub Actions with automated pytest test suite
  (87% coverage), flake8 linting, and Docker build verification on every push to main
```

---

## 🔮 Future Improvements (mention in interviews)

- Add Redis caching for analytics endpoints
- Implement rate limiting to prevent API abuse
- Add export to CSV/PDF for transaction history
- Deploy to AWS EC2 with RDS PostgreSQL using Terraform
