# Flask Auth API

A production-ready REST API for user authentication built with Flask.  
Covers the full auth lifecycle: registration, OTP email verification, login, token refresh, logout, and password reset.

---

## Features

- **JWT Authentication** — short-lived access tokens (15 min) + long-lived refresh tokens (30 days)
- **Token Blocklisting** — revoked tokens tracked in-memory; logout immediately invalidates both tokens
- **OTP Verification** — 6-digit one-time password sent via email on registration; expires in 5 minutes
- **Password Reset** — secure time-limited reset flow via email link
- **Flask-Mail** — transactional email through any SMTP provider (Gmail, SendGrid, etc.)
- **SQLAlchemy ORM** — SQLite by default; swap to PostgreSQL or MySQL via `DATABASE_URL`
- **CORS enabled** — ready for frontend integration

---

## Project Structure

```
├── app.py            # App factory, JWT setup, blueprint registration
├── config.py         # All config via environment variables
├── extensions.py     # db, mail, BLOCKLIST — shared singletons
├── models.py         # User model with OTP and password helpers
├── db.py             # Dev utility — list all users in DB
├── routes/
│   └── auth.py       # /api/auth/* endpoints
├── templates/
│   └── index.html    # Optional frontend entry point
├── requirements.txt
└── .env.example
```

---

## Quickstart

```bash
# 1. Clone and create a virtual environment
git clone <repo-url>
cd <repo>
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your JWT secret, email credentials, etc.

# 4. Run
python app.py
# → http://localhost:5000
```

---

## API Endpoints

All endpoints are prefixed with `/api/auth`.

| Method | Endpoint | Description | Auth required |
|--------|----------|-------------|---------------|
| `POST` | `/register` | Create account, send OTP email | No |
| `POST` | `/verify-otp` | Verify 6-digit OTP | No |
| `POST` | `/login` | Returns access + refresh tokens | No |
| `POST` | `/refresh` | Issue new access token | Refresh token |
| `POST` | `/logout` | Revoke tokens (blocklist) | Access token |
| `POST` | `/forgot-password` | Send password reset email | No |
| `POST` | `/reset-password` | Set new password via reset token | No |

---

## Environment Variables

Copy `.env.example` to `.env` and fill in:

```env
DATABASE_URL=sqlite:///auth.db          # or postgresql://...
JWT_SECRET_KEY=replace-with-long-random-string

MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-gmail-app-password   # use an App Password, not your account password
MAIL_DEFAULT_SENDER=your-email@gmail.com

RESET_TOKEN_EXPIRES=3600   # seconds (default: 1 hour)
OTP_EXPIRES_SECONDS=300    # seconds (default: 5 minutes)
```

> **Gmail users:** enable 2FA and generate an [App Password](https://myaccount.google.com/apppasswords) — do not use your main account password.

---

## Token Flow

```
Register → verify OTP → Login
                           ↓
                    access token (15 min)   ← use for protected routes
                    refresh token (30 days) ← use to get new access token
                           ↓
                        Logout → both tokens blocklisted
```

---

## Tech Stack

- **Python 3.10+**
- **Flask 3** — web framework
- **Flask-JWT-Extended** — JWT access/refresh/blocklist
- **Flask-SQLAlchemy** — ORM
- **Flask-Mail** — SMTP email
- **Flask-CORS** — cross-origin support
- **Werkzeug** — password hashing
- **python-dotenv** — environment config
