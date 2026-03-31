# KioskFlow 💰

A financial management system for kiosk managers to track suppliers, transactions, and outstanding balances.

## Quick Start

```bash
# 1. Install Python 3.8+ if not already installed

# 2. Install Django
pip install django

# 3. Run database setup
python manage.py makemigrations
python manage.py migrate

# 4. Start the server
python manage.py runserver

# 5. Open your browser
# http://127.0.0.1:8000
```

Then go to http://127.0.0.1:8000/signup/ to create your manager account.

## Project Structure

```
kioskflow/
├── manage.py
├── requirements.txt
├── kioskflow/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── core/
    ├── models.py          # Supplier, Transaction models
    ├── views.py           # All page views + REST API
    ├── urls.py            # URL routing
    ├── admin.py
    ├── templates/core/
    │   ├── base.html
    │   ├── app_base.html  # Sidebar layout
    │   ├── login.html
    │   ├── signup.html
    │   ├── forgot_password.html
    │   ├── dashboard.html
    │   ├── suppliers.html
    │   ├── transactions.html
    │   └── balances.html
    └── static/
        └── css/
            └── main.css
```

## Currency
All amounts are in Kenyan Shillings (Ksh).

## Features
- Secure login/signup/password reset
- Dashboard with live stat cards and animated carousels
- Supplier management with cards showing debt status
- Full transaction log (purchases & payments) with filtering
- Balances page with sortable outstanding amounts and Pay Now flow
- All data persists in SQLite (db.sqlite3)
