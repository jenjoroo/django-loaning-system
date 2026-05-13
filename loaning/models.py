from django.db import models
from abc import ABC, abstractmethod
from decimal import Decimal


class BaseProfile(models.Model):
    """
    Abstract base class for any person in the system.
    Uses Django's abstract = True so no table is created for this class.
    """
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True  # ABSTRACTION

    # POLYMORPHISM
    def get_display_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return self.get_display_name()


class Borrower(BaseProfile):
    """
    Represents a loan applicant. Inherits from BaseProfile.
    """
    # ENCAPSULATION
    _phone = models.CharField(max_length=20, db_column='phone', blank=True)
    address = models.TextField(blank=True)
    monthly_income = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # ENCAPSULATION
    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        if not value.isdigit():
            raise ValueError("Phone number must contain digits only.")
        self._phone = value

    # METHOD OVERRIDING
    def get_display_name(self):
        return f"{self.first_name} {self.last_name} (Borrower)"

    # METHOD OVERRIDING
    def __str__(self):
        return self.get_display_name()

    def total_loans(self):
        return self.loan_set.count()


class Loan(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('active', 'Active'),
        ('repaid', 'Repaid'),
        ('rejected', 'Rejected'),
    ]

    borrower = models.ForeignKey(Borrower, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=5.0)
    term_months = models.PositiveIntegerField()  # loan duration in months
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    purpose = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # ENCAPSULATION: computed property for total repayable
    @property
    def total_repayable(self):
        rate = self.interest_rate / Decimal('100')
        return round(self.amount + (self.amount * rate * self.term_months / 12), 2)

    @property
    def total_paid(self):
        result = self.payment_set.aggregate(total=models.Sum('amount'))
        return result['total'] or Decimal('0.00')

    @property
    def balance(self):
        return self.total_repayable - self.total_paid

    # POLYMORPHISM: same method name as Borrower's __str__, different behavior
    def get_display_name(self):
        return f"Loan #{self.id} — {self.borrower} — ₱{self.amount}"

    def __str__(self):
        return self.get_display_name()

    # METHOD OVERRIDING: override save() to auto-set status to active on approval
    def save(self, *args, **kwargs):
        if self.status == 'approved':
            self.status = 'active'
        super().save(*args, **kwargs)


class Payment(models.Model):
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_at = models.DateTimeField(auto_now_add=True)
    note = models.CharField(max_length=255, blank=True)

    def get_display_name(self):
        return f"Payment of ₱{self.amount} for {self.loan}"

    def __str__(self):
        return self.get_display_name()