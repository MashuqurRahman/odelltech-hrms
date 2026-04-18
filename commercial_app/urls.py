
from django.urls import path,include

from .views.export import export_views,fdbc_views
from .views import module_views,user_managaement_views, new_order_views, report_views
# support_views
from .views.UD import consignment_views

module_patterns = [
    path('create/', module_views.module_create_view, name = 'module-create'),
    path('index/', module_views.module_index_view, name = 'module-index'),
    path('update/<int:id>', module_views.module_update_view, name = 'module-update'),
    path('delete/<int:pk>', module_views.module_delete_view, name = 'module-delete'),
]
user_create_patterns = [
    path('create/', user_managaement_views.commercial_user_create_view, name = 'com-user-create'),
    path('index/', user_managaement_views.commercial_user_index_view, name = 'com-user-index'),
    # path('index/', module_views.module_index_view, name = 'module-index'),
    path('update/<int:id>', user_managaement_views.commercial_user_update_view, name = 'com-user-update'),
    path('delete/<int:pk>', user_managaement_views.commercial_user_delete_view, name = 'com-user-delete'),
]
consignment_patterns = [
    path('create/', consignment_views.consignment_pi_wise_create_view, name = 'consignment_pi_wise_create'),
    path('index/', consignment_views.consignment_index_view, name = 'consignment_index'),
    path('ajax/pi-load/', consignment_views.ajax_pi_load_budget, name = 'ajax_pi_load'),
    path('ajax/pi-item-load/', consignment_views.pi_item_load, name = 'ajax_pi_item_load'),
    path('ajax/consignment_item/pi-item-load/', consignment_views.ajax_consignment_item_load, name = 'ajax_consignment_pi_item_load'),
    path('sales_contract_wise/create/', consignment_views.consignment_sales_contract_wise_create_view, name = 'consignment_sales_contract_wise_create'),
    path('sales_contract_wise/ajax/item-load/', consignment_views.sales_contract_wise_item_load, name = 'ajax_consignment_sales_contract_item_load'),
    # path('index/', module_views.module_index_view, name = 'module-index'),
#     path('update/<int:id>', user_managaement_views.commercial_user_update_view, name = 'com-user-update'),
    path('delete/<int:id>', consignment_views.consignment_delete, name = 'consignment-delete'),
    path('details/<int:id>', consignment_views.consignment_details, name = 'consignment-details'),
    path('search/', consignment_views.search_consignment_view, name = 'consignment-search'),
]

export_patterns = [
    path('index/', export_views.export_index_view, name='export_index'),
    path('archive/index/', export_views.export_archive_index_view, name='export_archive_index'),
    path('export-request/index/', export_views.export_request_index_views, name='commercial_export_request_index'),
    path('invoicing/index/', export_views.export_invoicing_index_view, name='export_invoicing_index'),
    path('upcoming_details/<int:pk>/', export_views.export_request_upcoming_details_views, name='export_upcoming_details'),
    path('invoicing_billing_details/<int:pk>/', export_views.export_request_invoicing_billing_details_views, name='export_invoicing_billing_details'),
    path('archive_details/<int:pk>/', export_views.export_request_invoicing_archive_details_views, name='export_archive_details'),
    path('advance_payment_adjustment/<int:pk>/<str:action>', export_views.export_request_advance_payment_adjustment_views, name='export_advance_payment_adjustment'),
    path('export/bulk-action/<str:action_type>/', export_views.export_bulk_action, name='export_bulk_action'),
    path("calculate-trucks/", export_views.calculate_trucks, name="calculate_trucks"),
    path('commercial-invoice/<int:pk>/', export_views.commercial_invoice_view, name='commercial_invoice'),

    path("add-commercial-request/<int:pk>/", export_views.add_commercial_export_request, name='add_commercial_export_request'),
    path("commercial-request-details/<int:pk>/", export_views.commercial_export_request_details_view, name='commercial_export_request_details'),
    path('delete-commercial-request/<int:pk>/', export_views.delete_commercial_export_request, name='delete_commercial_export_request'),

    path('forwarder-name/index/', export_views.forwarder_name_index_view, name='forwarder_name_index'),
    path('forwarder-name/create/', export_views.forwarder_name_create_view, name='forwarder_name_create'),
    path('forwarder-name/update/<int:pk>/', export_views.forwarder_name_update_view, name='forwarder_name_update'),
    path('forwarder-name/delete/<int:pk>/', export_views.forwarder_name_delete_view, name='forwarder_name_delete'),
    path('forwarder-name/search/', export_views.forwarder_name_search_view, name='forwarder_name_search'),
]
new_order_list_patterns =[
    path('index/',new_order_views.new_order_index_view,name='new_order_list'),
    path('employee/align/<int:pk>/',new_order_views.commercial_employee_align_view,name='employee_align'),
    path('employee/align/delete/<int:pk>/',new_order_views.delete_budget_align_employee,name='delete_employee_align'),
]
bill_of_exchange_patterns =[
    path('index/',export_views.bill_of_exchange_index_view,name='bill_of_exchange_list'),
    path('archive/index/',export_views.bill_of_exchange_index_archive_view,name='bill_of_exchange_archive_list'),
    path('add-export-bill-collection/', export_views.add_export_bill_collection_view, name='add_export_bill_collection'),
    path('export-bill-collection/details/<int:pk>/', export_views.export_bill_collection_details_views, name='export_bill_collection_details'),
    path('export-bill-collection-archive/details/<int:pk>/', export_views.export_bill_collection_archive_details_views, name='export_bill_collection_archive_details'),
    path('export-bill-collection/delete/<int:pk>/', export_views.bill_collection_delete_view, name='bill_collection_delete'),

    path('ajax/load_invoice_no_from_order/', export_views.ajax_load_invoice_no_from_order, name='ajax_load_invoice_no_from_order'),
    path("bill-of-exchange/delete/<int:pk>/",export_views.delete_bill_of_exchange,name="delete_bill_of_exchange"),
    path("bill-collection/add/<int:pk>/",export_views.add_export_bill_collection_new_view,name="add_export_bill_collection"),
]

report_patterns = [
    path('file-wise-summary-report/', report_views.export_file_wise_summary_report, name='export_file_wise_summary_report'),
    path('document-pending-report/', report_views.document_pending_report_view, name='document_pending_report'),
    path('bl-pending-report/', report_views.bl_pending_report_view, name='bl_pending_report'),
    path('bl-collect-pending-report/', report_views.bl_collect_pending_report_view, name='bl_collect_pending_report'),
    path('bill-of-export-pending-report/', report_views.bill_of_export_pending_report_view, name='bill_of_export_pending_report'),
    path('fdbc_pending_report/', report_views.fdbc_pending_report_view, name='fdbc_pending_report'),
    path('maturity_pending_pending_report/', report_views.maturity_pending_report_view, name='maturity_pending_pending_report'),
    path('payement_pending_report_view/', report_views.payement_pending_report_view, name='payment_pending_report'),
]
fdbc_patterns = [
    path('create',fdbc_views.fdbc_create , name='export_fdbc_create'),
    path('update/<int:pk>',fdbc_views.fdbc_update , name='export_fdbc_update'),
    path('index',fdbc_views.fdbc_index , name='export_fdbc_index'),
    path('delete/<int:pk>',fdbc_views.fdbc_delete , name='export_fdbc_delete'),
   
]

urlpatterns = [
    path('module/', include(module_patterns)),
    path('commercial-user/', include(user_create_patterns)),
    path('consignment/', include(consignment_patterns)),
    path('export/', include(export_patterns)),
    path('new_order/', include(new_order_list_patterns)),
    path('bill_of_exchange/', include(bill_of_exchange_patterns)),
    path('report/', include(report_patterns)),
    path('fdbc-number/', include(fdbc_patterns)),

   
]
