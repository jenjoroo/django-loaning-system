from django.urls import path
from . import views

urlpatterns = [
     path('', views.home, name='home'),
    # Borrower URLs
    path('borrowers/', views.borrower_list, name='borrower_list'),
    path('borrowers/add/', views.borrower_create, name='borrower_create'),

    # Loan URLs
    path('loans/', views.loan_list, name='loan_list'),
    path('loans/apply/', views.loan_create, name='loan_create'),
    path('loans/<int:pk>/', views.loan_detail, name='loan_detail'),
    path('loans/<int:pk>/status/', views.loan_update_status, name='loan_update_status'),

    # Payment URLs
    path('loans/<int:loan_pk>/pay/', views.payment_create, name='payment_create'),
]