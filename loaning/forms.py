from django import forms
from .models import Borrower, Loan, Payment


class BorrowerForm(forms.ModelForm):
    class Meta:
        model = Borrower
        fields = ['first_name', 'last_name', 'email', '_phone', 'address', 'monthly_income']
        labels = {'_phone': 'Phone Number'}


class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ['borrower', 'amount', 'interest_rate', 'term_months', 'purpose']


class LoanStatusForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ['status']


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'note']