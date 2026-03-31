from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Supplier(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]

    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, blank=True)
    item_supplied = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    date_added = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True)

    def __str__(self):
        return self.name

    @property
    def balance_owed(self):
        """Total owed to this supplier (purchases - payments)"""
        from django.db.models import Sum
        purchases = self.transactions.filter(transaction_type='purchase').aggregate(
            total=Sum('amount'))['total'] or 0
        payments = self.transactions.filter(transaction_type='payment').aggregate(
            total=Sum('amount'))['total'] or 0
        return purchases - payments

    @property
    def total_purchases(self):
        from django.db.models import Sum
        return self.transactions.filter(transaction_type='purchase').aggregate(
            total=Sum('amount'))['total'] or 0

    @property
    def total_paid(self):
        from django.db.models import Sum
        return self.transactions.filter(transaction_type='payment').aggregate(
            total=Sum('amount'))['total'] or 0

    @property
    def last_transaction_date(self):
        last = self.transactions.order_by('-date').first()
        return last.date if last else None

    class Meta:
        ordering = ['-date_added']


class Transaction(models.Model):
    TYPE_CHOICES = [
        ('purchase', 'Purchase'),
        ('payment', 'Payment'),
    ]

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    item = models.CharField(max_length=200, blank=True)
    date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.supplier.name} - {self.amount}"

    class Meta:
        ordering = ['-date', '-created_at']
