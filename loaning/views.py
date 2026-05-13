from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Borrower, Loan, Payment
from .forms import BorrowerForm, LoanForm, LoanStatusForm, PaymentForm



def home(request):
    borrower_count = Borrower.objects.count()
    loan_count = Loan.objects.count()
    active_loans = Loan.objects.filter(status='active').count()
    return render(request, 'loans/home.html', {
        'borrower_count': borrower_count,
        'loan_count': loan_count,
        'active_loans': active_loans,
    })


def borrower_list(request):
    borrowers = Borrower.objects.all()
    return render(request, 'loans/borrower_list.html', {'borrowers': borrowers})


def borrower_create(request):
    if request.method == 'POST':
        form = BorrowerForm(request.POST)
        try:
            if form.is_valid():
                form.save()
                messages.success(request, "Borrower added successfully.")
                return redirect('borrower_list')
        except Exception as e:
            # ERROR HANDLING: catch unexpected save errors
            messages.error(request, f"Error saving borrower: {e}")
    else:
        form = BorrowerForm()
    return render(request, 'loans/borrower_form.html', {'form': form, 'title': 'Add Borrower'})



def loan_list(request):
    loans = Loan.objects.select_related('borrower').all()
    return render(request, 'loans/loan_list.html', {'loans': loans})


def loan_create(request):
    if request.method == 'POST':
        form = LoanForm(request.POST)
        try:
            if form.is_valid():
                form.save()
                messages.success(request, "Loan application submitted.")
                return redirect('loan_list')
        except Exception as e:
            messages.error(request, f"Error creating loan: {e}")
    else:
        form = LoanForm()
    return render(request, 'loans/loan_form.html', {'form': form, 'title': 'Apply for Loan'})


def loan_detail(request, pk):
    try:
        loan = Loan.objects.get(pk=pk)
    except Loan.DoesNotExist:
        # ERROR HANDLING
        messages.error(request, "Loan not found.")
        return redirect('loan_list')

    payments = loan.payment_set.all()
    status_form = LoanStatusForm(instance=loan)
    payment_form = PaymentForm()

    return render(request, 'loans/loan_detail.html', {
        'loan': loan,
        'payments': payments,
        'status_form': status_form,
        'payment_form': payment_form,
    })


def loan_update_status(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    if request.method == 'POST':
        form = LoanStatusForm(request.POST, instance=loan)
        if form.is_valid():
            form.save()
            messages.success(request, "Loan status updated.")
    return redirect('loan_detail', pk=pk)



def payment_create(request, loan_pk):
    loan = get_object_or_404(Loan, pk=loan_pk)
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        try:
            if form.is_valid():
                payment = form.save(commit=False)
                payment.loan = loan
                payment.save()

                if loan.balance <= 0:
                    loan.status = 'repaid'
                    loan.save()
                    messages.success(request, "Loan fully repaid!")
                else:
                    messages.success(request, f"Payment recorded. Remaining balance: ₱{loan.balance}")
        except Exception as e:
            messages.error(request, f"Payment error: {e}")
    return redirect('loan_detail', pk=loan_pk)