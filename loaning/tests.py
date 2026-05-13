from django.test import TestCase
from decimal import Decimal
from .models import Borrower, Loan, Payment


class BorrowerModelTest(TestCase):
    def setUp(self):
        self.borrower = Borrower.objects.create(
            first_name="Juan",
            last_name="Dela Cruz",
            email="juan@example.com",
            monthly_income=20000
        )

    # TEST 1: Check display name override works correctly
    def test_get_display_name(self):
        self.assertEqual(
            self.borrower.get_display_name(),
            "Juan Dela Cruz (Borrower)"
        )

    # TEST 2: Total loans count starts at zero
    def test_total_loans(self):
        self.assertEqual(self.borrower.total_loans(), 0)


class LoanModelTest(TestCase):
    def setUp(self):
        self.borrower = Borrower.objects.create(
            first_name="Maria",
            last_name="Santos",
            email="maria@example.com",
            monthly_income=15000
        )
        self.loan = Loan.objects.create(
            borrower=self.borrower,
            amount=Decimal('10000.00'),
            interest_rate=Decimal('10.00'),
            term_months=12,
            purpose="Business capital"
        )

    # TEST 3: total_repayable calculates correctly
    def test_total_repayable(self):
        # 10000 + (10000 * 0.10 * 12/12) = 11000
        self.assertEqual(self.loan.total_repayable, Decimal('11000.00'))

    # TEST 4: balance decreases after payment
    def test_balance_after_payment(self):
        Payment.objects.create(loan=self.loan, amount=Decimal('1000.00'))
        self.assertEqual(self.loan.balance, Decimal('10000.00'))