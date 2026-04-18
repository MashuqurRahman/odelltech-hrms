from django.contrib import admin
from django.urls import path, include
from .views import home_views

urlpatterns = [
   
    path('hr/',home_views.HRHomeView, name='dashboard_index'),
    path('merchant/',home_views.merchant_home_view, name='merchant-dashboard'),
    # path('sample/',home_views.SampleHomeView, name='sample-dashboard'),
    path('finance_and_banking/',home_views.finance_and_banking_home_view, name='finance_and_banking-dashboard'),
    path('pyroll/',home_views.payroll_home_view, name='payroll-dashboard'),
    path('user-management/',home_views.account_user_management_home_view, name='account-user-management'),
    path('account-home/',home_views.Acount_HomeView, name='account-home'),
    path('demo-dashboard/',home_views.demo_deshboard, name='demo-deshboard'),
    path('VAT-&-Tax/',home_views.vat_and_tax_home_view, name='vat-and-tax-deshboard'),
    path('petty-cash/',home_views.petty_cash_home_view, name='petty-cash-deshboard'),
    path('ie/',home_views.IEHomeView, name='ie-deshboard'),
    path('central-management/', include('central_app.urls')),
    path('Commercial/',home_views.Commercial_HomeView, name='commercial-deshboard'),
    path('odelltech_dashboard/', home_views.odelltech_dashboard_view, name='odelltech_dashboard'),
    path('',home_views.HomeView, name='home_index'),
]