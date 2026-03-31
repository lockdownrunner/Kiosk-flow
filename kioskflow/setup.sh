#!/bin/bash
echo "=== Setting up KioskFlow ==="

# Install dependencies
pip install django

# Run migrations
python manage.py makemigrations
python manage.py migrate

echo ""
echo "=== Setup complete! ==="
echo "Run the server with: python manage.py runserver"
echo "Then open: http://127.0.0.1:8000"
echo "Sign up for a new account to get started."
