from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('logout/', views.logout_view, name='logout'),

    # Pages
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('suppliers/', views.suppliers_view, name='suppliers'),
    path('transactions/', views.transactions_view, name='transactions'),
    path('balances/', views.balances_view, name='balances'),

    # API
    path('api/dashboard-stats/', views.api_dashboard_stats, name='api_dashboard_stats'),
    path('api/suppliers/', views.api_suppliers, name='api_suppliers'),
    path('api/suppliers/with-debt/', views.api_suppliers_with_debt, name='api_suppliers_with_debt'),
    path('api/suppliers/active/', views.api_active_suppliers, name='api_active_suppliers'),
    path('api/suppliers/<int:pk>/', views.api_supplier_detail, name='api_supplier_detail'),
    path('api/suppliers/<int:pk>/balance/', views.api_supplier_balance, name='api_supplier_balance'),
    path('api/transactions/', views.api_transactions, name='api_transactions'),
    path('api/transactions/<int:pk>/', views.api_transaction_detail, name='api_transaction_detail'),
    path('api/balances/', views.api_balances, name='api_balances'),
]
