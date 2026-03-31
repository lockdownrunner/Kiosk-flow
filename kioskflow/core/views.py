from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_http_methods
from django.db.models import Sum, Q
from django.utils import timezone
from django.contrib import messages
import json
from datetime import date

from .models import Supplier, Transaction


# ─── Auth Views ────────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'core/login.html', {'error': 'Invalid username or password.'})
    return render(request, 'core/login.html')


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        confirm = request.POST.get('confirm_password', '')
        if not username or not password:
            return render(request, 'core/signup.html', {'error': 'Username and password are required.'})
        if password != confirm:
            return render(request, 'core/signup.html', {'error': 'Passwords do not match.'})
        if User.objects.filter(username=username).exists():
            return render(request, 'core/signup.html', {'error': 'Username already taken.'})
        user = User.objects.create_user(username=username, password=password)
        login(request, user)
        return redirect('dashboard')
    return render(request, 'core/signup.html')


def forgot_password_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        new_password = request.POST.get('new_password', '')
        confirm = request.POST.get('confirm_password', '')
        if not username or not new_password:
            return render(request, 'core/forgot_password.html', {'error': 'All fields required.'})
        if new_password != confirm:
            return render(request, 'core/forgot_password.html', {'error': 'Passwords do not match.'})
        try:
            user = User.objects.get(username=username)
            user.set_password(new_password)
            user.save()
            return render(request, 'core/forgot_password.html', {'success': 'Password updated. You can now log in.'})
        except User.DoesNotExist:
            return render(request, 'core/forgot_password.html', {'error': 'Username not found.'})
    return render(request, 'core/forgot_password.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# ─── Dashboard ─────────────────────────────────────────────────────────────────

@login_required
def dashboard_view(request):
    return render(request, 'core/dashboard.html')


# ─── Pages ─────────────────────────────────────────────────────────────────────

@login_required
def suppliers_view(request):
    return render(request, 'core/suppliers.html')


@login_required
def transactions_view(request):
    return render(request, 'core/transactions.html')


@login_required
def balances_view(request):
    return render(request, 'core/balances.html')


# ─── API: Dashboard Stats ───────────────────────────────────────────────────────

@login_required
def api_dashboard_stats(request):
    today = date.today()
    # Total outstanding balance
    all_purchases = Transaction.objects.filter(transaction_type='purchase').aggregate(
        total=Sum('amount'))['total'] or 0
    all_payments = Transaction.objects.filter(transaction_type='payment').aggregate(
        total=Sum('amount'))['total'] or 0
    total_balance = float(all_purchases - all_payments)

    # Payments this month
    month_payments = Transaction.objects.filter(
        transaction_type='payment',
        date__year=today.year,
        date__month=today.month
    )
    payments_count = month_payments.count()
    payments_list = list(month_payments.values('id', 'amount', 'supplier__name', 'item', 'date'))

    # Active suppliers
    active_count = Supplier.objects.filter(status='active').count()

    # Recent transactions (last 10)
    recent = Transaction.objects.select_related('supplier').order_by('-date', '-created_at')[:10]
    recent_list = [{
        'id': t.id,
        'supplier': t.supplier.name,
        'type': t.transaction_type,
        'amount': float(t.amount),
        'item': t.item,
        'date': t.date.strftime('%d %b %Y'),
    } for t in recent]

    # Monthly payments carousel
    payments_carousel = [{
        'id': t['id'],
        'supplier': t['supplier__name'],
        'amount': float(t['amount']),
        'item': t['item'],
        'date': t['date'].strftime('%d %b %Y') if t['date'] else '',
    } for t in payments_list]

    return JsonResponse({
        'total_balance': total_balance,
        'payments_this_month': payments_count,
        'active_suppliers': active_count,
        'recent_transactions': recent_list,
        'payments_carousel': payments_carousel,
    })


# ─── API: Suppliers ─────────────────────────────────────────────────────────────

@login_required
def api_suppliers(request):
    if request.method == 'GET':
        filter_type = request.GET.get('filter', 'all')
        search = request.GET.get('search', '').strip()
        qs = Supplier.objects.all()
        if filter_type == 'active':
            qs = qs.filter(status='active')
        elif filter_type == 'owed':
            # filter suppliers with balance > 0
            pass
        if search:
            qs = qs.filter(name__icontains=search)

        suppliers_data = []
        for s in qs:
            balance = float(s.balance_owed)
            last_tx = s.last_transaction_date
            if filter_type == 'owed' and balance <= 0:
                continue
            suppliers_data.append({
                'id': s.id,
                'name': s.name,
                'phone': s.phone,
                'item_supplied': s.item_supplied,
                'status': s.status,
                'date_added': s.date_added.strftime('%d %b %Y'),
                'balance_owed': balance,
                'last_transaction': last_tx.strftime('%d %b %Y') if last_tx else None,
            })
        return JsonResponse({'suppliers': suppliers_data})

    elif request.method == 'POST':
        data = json.loads(request.body)
        s = Supplier.objects.create(
            name=data['name'],
            phone=data.get('phone', ''),
            item_supplied=data.get('item_supplied', ''),
            status=data.get('status', 'active'),
            notes=data.get('notes', ''),
        )
        return JsonResponse({'success': True, 'id': s.id})


@login_required
@require_http_methods(['PUT', 'DELETE'])
def api_supplier_detail(request, pk):
    s = get_object_or_404(Supplier, pk=pk)
    if request.method == 'PUT':
        data = json.loads(request.body)
        s.name = data.get('name', s.name)
        s.phone = data.get('phone', s.phone)
        s.item_supplied = data.get('item_supplied', s.item_supplied)
        s.status = data.get('status', s.status)
        s.notes = data.get('notes', s.notes)
        s.save()
        return JsonResponse({'success': True})
    elif request.method == 'DELETE':
        s.delete()
        return JsonResponse({'success': True})


# ─── API: Transactions ──────────────────────────────────────────────────────────

@login_required
def api_transactions(request):
    if request.method == 'GET':
        filter_type = request.GET.get('type', 'all')
        month = request.GET.get('month', 'all')
        year = request.GET.get('year', str(date.today().year))
        search = request.GET.get('search', '').strip()

        qs = Transaction.objects.select_related('supplier').order_by('-date', '-created_at')

        if filter_type != 'all':
            qs = qs.filter(transaction_type=filter_type)
        if month != 'all':
            qs = qs.filter(date__month=int(month), date__year=int(year))
        if search:
            qs = qs.filter(supplier__name__icontains=search)

        data = [{
            'id': t.id,
            'date': t.date.strftime('%d %b %Y'),
            'supplier': t.supplier.name,
            'type': t.transaction_type,
            'amount': float(t.amount),
            'item': t.item,
        } for t in qs]
        return JsonResponse({'transactions': data})

    elif request.method == 'POST':
        data = json.loads(request.body)
        supplier = get_object_or_404(Supplier, pk=data['supplier_id'])
        tx = Transaction.objects.create(
            supplier=supplier,
            transaction_type=data['type'],
            amount=data['amount'],
            item=data.get('item', supplier.item_supplied),
            date=data.get('date', date.today()),
        )
        return JsonResponse({
            'success': True,
            'id': tx.id,
            'supplier_balance': float(supplier.balance_owed),
        })


@login_required
@require_http_methods(['DELETE'])
def api_transaction_detail(request, pk):
    tx = get_object_or_404(Transaction, pk=pk)
    tx.delete()
    return JsonResponse({'success': True})


# ─── API: Balances ──────────────────────────────────────────────────────────────

@login_required
def api_balances(request):
    sort = request.GET.get('sort', 'date_added')
    suppliers = Supplier.objects.all()

    balances = []
    for s in suppliers:
        balance = float(s.balance_owed)
        if balance <= 0:
            continue
        balances.append({
            'id': s.id,
            'name': s.name,
            'item_supplied': s.item_supplied,
            'total_purchases': float(s.total_purchases),
            'total_paid': float(s.total_paid),
            'balance_owed': balance,
            'date_added': s.date_added.isoformat(),
            'date_added_display': s.date_added.strftime('%d %b %Y'),
        })

    if sort == 'az':
        balances.sort(key=lambda x: x['name'].lower())
    elif sort == 'za':
        balances.sort(key=lambda x: x['name'].lower(), reverse=True)
    elif sort == 'highest':
        balances.sort(key=lambda x: x['balance_owed'], reverse=True)
    elif sort == 'lowest':
        balances.sort(key=lambda x: x['balance_owed'])
    elif sort == 'oldest':
        balances.sort(key=lambda x: x['date_added'])
    elif sort == 'newest':
        balances.sort(key=lambda x: x['date_added'], reverse=True)
    else:  # date_added default
        balances.sort(key=lambda x: x['date_added'], reverse=True)

    total = sum(b['balance_owed'] for b in balances)
    return JsonResponse({'balances': balances, 'total': total})


# ─── API: Supplier balance for payment ─────────────────────────────────────────

@login_required
def api_supplier_balance(request, pk):
    s = get_object_or_404(Supplier, pk=pk)
    return JsonResponse({'balance': float(s.balance_owed), 'item': s.item_supplied})


@login_required
def api_suppliers_with_debt(request):
    suppliers = []
    for s in Supplier.objects.filter(status='active'):
        if s.balance_owed > 0:
            suppliers.append({'id': s.id, 'name': s.name, 'balance': float(s.balance_owed)})
    return JsonResponse({'suppliers': suppliers})


@login_required
def api_active_suppliers(request):
    suppliers = list(Supplier.objects.filter(status='active').values('id', 'name', 'item_supplied'))
    return JsonResponse({'suppliers': suppliers})
