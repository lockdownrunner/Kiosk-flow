from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordResetForm
from django.contrib.auth.models import User
from .models import Supplier, Transaction


class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'password1', 'password2')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter username'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ['name', 'phone_number', 'item_supplied', 'status']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Supplier name'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone number'
            }),
            'item_supplied': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Item supplied (e.g., Milk, Sugar)'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['transaction_type', 'supplier', 'amount', 'item']
        widgets = {
            'transaction_type': forms.Select(attrs={
                'class': 'form-control',
                'id': 'transaction-type'
            }),
            'supplier': forms.Select(attrs={
                'class': 'form-control',
                'id': 'supplier-select'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Amount in Ksh',
                'step': '0.01'
            }),
            'item': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Item description',
                'id': 'item-field'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initially show all active suppliers
        self.fields['supplier'].queryset = Supplier.objects.filter(status='active')
        
        # Add empty label
        self.fields['supplier'].empty_label = "Select Supplier"
        self.fields['transaction_type'].empty_label = "Select Type"


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['supplier', 'amount', 'item']
        widgets = {
            'supplier': forms.HiddenInput(),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Amount in Ksh',
                'step': '0.01'
            }),
            'item': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Item description'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        supplier = kwargs.pop('supplier', None)
        super().__init__(*args, **kwargs)
        if supplier:
            self.fields['supplier'].initial = supplier.id
            self.fields['item'].initial = supplier.item_supplied