from django.contrib import admin
from django.urls import path,include
from django.conf.urls.static import static
from django.conf import settings
from .views import sales_forecasting_views,order_check_list_views,budget_costing_views
from merchant_app.views import consolidated_item_views

report_patterns = [
    path('sales-forecasting/',sales_forecasting_views.SalesForecasting_create_views, name='sale-forecasting-report'),
    path('order-check-list/',order_check_list_views.orderchecklist_report_views, name='order-check-list-report'),
    path('budget-costing/',budget_costing_views.budget_costing_report_views, name='budget-costing-report'),
    path('ajax_order_loading/',budget_costing_views.merchant_ajax_order_load_from_parent_file, name='file_to_order_loading'),
    path('consolidated-budget/final/report/index/<int:budget_id>/', consolidated_item_views.consolidated_budget_final_report, name='consolidated_budget_report_final'),
    path('final/report/<int:budget_id>/', consolidated_item_views.consolidated_budget_approval_report, name='consolidated_budget_approval_report'),
    path('dxl-costing-report/', sales_forecasting_views.dxl_costing_report_views, name='dxl_costing_report'),
    
]
urlpatterns = [
    path('report/',include(report_patterns )),
]