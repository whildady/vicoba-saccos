from django.urls import path
from . import views

app_name = 'savings'

urlpatterns = [
    path('treasury/', views.treasury_portal_view, name='treasury_portal'),
    path('shares/', views.shares_ledger_view, name='shares_ledger'),
    path('deposits/', views.savings_ledger_view, name='savings_ledger'),
    path('repayments/', views.repayments_ledger_view, name='repayments_ledger'),
]
