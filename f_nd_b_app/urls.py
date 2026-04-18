
from django.urls import path,include

from .views import btb_settlement_views, f_nd_b_dashboard_views, file_views,sales_contract_views,back_to_back_views,f_nd_b_report_views, report_views, budgets_views, file_performance_report_views,global_ajax,btblc_budget_report_views, advance_paymenet_receivings_views


from .views import file_views,sales_contract_views,back_to_back_views, dummy_contract_views,f_nb_b_teams_views,beneficiary_companies_views, btblc_budget_report_views,financial_calculation_views,roman_numbers_views,f_nd_b_export_collection_views,f_nd_b_supplier_views,bill_realisation_views


from .views import file_views,sales_contract_views,back_to_back_views, dummy_contract_views,f_nb_b_teams_views,beneficiary_companies_views, btblc_budget_report_views,financial_calculation_views,roman_numbers_views,global_functions
from . views.reports import export_forecasting_report_views

# support_views


file_patterns = [
    
    path('create/', file_views.file_create_view, name = 'file-create'),
    path('index/', file_views.file_index_view, name = 'file-index'),
    path('update/<int:id>/', file_views.file_update_view, name = 'file-update'),
    path('details/<int:id>', file_views.file_details_view, name = 'file-details'),
    path('delete/<int:pk>', file_views.file_delete_view, name = 'file-delete'),
    path('file-search', file_views.search_file_view , name = 'file_search'),
    path('file-sales-contract/create/<int:pk>/', file_views.file_sales_contract_create , name = 'file_sales_contract_create'),
    path('file-sales-contract/index', file_views.file_sales_contract_index , name = 'file_sales_contract_index'),
    path('file-sales-contract/search', file_views.search_sales_contract_view , name = 'file_sales_contract_search'),
    path('file-sales-contract/delete/<int:id>', file_views.files_sales_contract_delete , name = 'files_sales_contract_delete'),
    path('file-sales-contract/update/<int:id>', file_views.file_sales_contract_update , name = 'file_sales_contract_update'),
    path('revised/create/<int:pk>/<int:id>', file_views.file_sales_contract_revised_create, name = 'file-revised-create'),
    path('revised/details/<int:pk>', file_views.file_sales_contract_details_views, name = 'file-revised-details'),
    path('revised/update/<int:pk>/<int:id>/', file_views.file_sales_contract_revised_update, name = 'file-revised-update'),
    path('revised/delete/<int:pk>/<int:id>/', file_views.file_sales_contract_revised_delete, name = 'file-revised-delete'),
    path('file/backlog/index/', file_views.file_backlog_budget_index, name = 'file-backlog-index'),
    path('file/backlog/create/', file_views.create_backlog_budget, name = 'file-backlog-create'),
    path('file/backlog/update/<int:pk>/', file_views.update_backlog_budget, name = 'file-backlog-update'),
    path('file/backlog/delete/<int:pk>/', file_views.delete_backlog_budget, name = 'file-backlog-delete'),
    path('file/backlog/search/', file_views.search_backlog_file_budget_view, name = 'file-backlog-search'),
    path("backlog-pi/<int:pk>/change-supplier/",file_views.change_supplier_pi_modal,name="change_supplier_pi_modal",),
    path('backlog/pi/index/', file_views.back_log_pi_index_view, name='backlog_pi_index'),
    path('backlog/pi/create/', file_views.back_log_pi_create_view, name='backlog_pi_create'),
    #path('file/backlog/pi/update/<int:pk>', file_views.back_log_pi_update_view, name='backlog_pi_update'),
    path('backlog/pi/delete/<int:pk>', file_views.back_log_pi_delete_view, name='backlog_pi_delete'),
    path('backlog/pi/delete/<int:pk>/<int:file_id>/<int:order_id>', file_views.new_back_log_pi_delete_view, name='fnb_new_backlog_pi_delete'),
    path('backlog/pi/details/<int:pk>', file_views.old_pi_upload_details_views, name='old_backlog_pi_details'),
    path('backlog/pi/details/archived/<int:pk>', file_views.pi_archived_details_views, name='old_backlog_pi_archived_details'),
    path('backlog/pi/pi-details/<int:pk>', file_views.financing_pi_details_view, name='financing_pi_details'),
    path('backlog/pi/approval-pi-details/<int:pk>', file_views.approval_pi_details_view, name='approval_pi_details'),
    path('backlog/pi/details/update/<int:pk>', file_views.old_pi_upload_details_update_view, name='old_pi_upload_details_update'),
    path('backlog/pi/details/update/fnb/<int:pk>/<int:file_id>/<int:order_id>', file_views.fnb_old_pi_upload_details_update_view, name='fnb_old_pi_upload_details_update'),
    path('backlog/material/details/create/<int:pk>', file_views.old_materials_details_create_view, name='old_materials_details_create'),
    path('backlog/material/details/fnb/create/<int:pk>', file_views.fnb_old_materials_details_create_view, name='fnb_old_materials_details_create'),
    path('backlog/material/details/update/<int:pk>', file_views.old_materials_details_update_view, name='old_materials_details_update'),
    path('backlog/material/details/fnb/update/<int:pk>', file_views.old_fnb_materials_details_update_view, name='old_fbn_materials_details_update'),
    path('backlog/material/details/delete/<int:pk>', file_views.old_materials_details_delete_view, name='old_materials_details_delete'),
    path('backlog/material/details/fnb/delete/<int:pk>', file_views.fnb_old_materials_details_delete_view, name='fnb_old_materials_details_delete'),
    path('po-wise/garments/details/create/<int:pk>', file_views.old_po_wise_garments_details_create_view, name='old_po_wise_garments_details_create'),
    path('po-wise/garments/details/update/<int:pk>', file_views.old_po_wise_garments_details_update_view, name='old_po_wise_garments_details_update'),
    path('po-wise/garments/details/delete/<int:pk>', file_views.old_po_wise_garments_details_delete_view, name='old_po_wise_garments_details_delete'),
    path('backlog/pi/search/', file_views.search_backlog_pi_view, name='backlog_pi_search'),

    path('backlog-budget-consting/index/', file_views.backlog_budget_costing_index_view, name='backlog_budget_costing_index'),
    path('backlog-budget-consting/create/', file_views.backlog_budget_costing_create_view, name='backlog_budget_costing_create'),
    path('backlog-budget-consting/update/<int:pk>', file_views.backlog_budget_costing_update_view, name='backlog_budget_costing_update'),
    path('backlog-budget-consting/delete/<int:pk>', file_views.backlog_budget_costing_delete_view, name='backlog_budget_costing_delete'),
    path('backlog-budget-consting/fnb/delete/<int:pk>/<int:file_id>/<int:order_id>', file_views.new_fnb_backlog_budget_costing_delete_view, name='fnb_backlog_budget_costing_delete'),
    path('backlog-budget-consting/search/', file_views.backlog_budget_costing_search_view, name='backlog_budget_costing_search'),
    path('backlog-budget-consting/replace/', file_views.budget_costing_replace_views, name='backlog_budget_costing_replace'),

    path('ajax/load-order-no/', global_ajax.ajax_order_load_from_parent_file, name='ajax_order_no_load_from_parent_file'),
    path('ajax/file/budget/revision/', global_ajax.ajax_revision_budget_load_from_file, name='ajax_revision_budget_file'),
    path('ajax/load-backlog-budget-costing/', global_ajax.ajax_backlog_budget_costing_load_from_parent_order, name='ajax_backlog_budget_costing_load_from_parent_order'),


    
]
file_budget_patterns = [
    
    path('create/', file_views.file_budget_create_view, name = 'file-budget-create'),
    path('create/<int:forward_budget_id>', file_views.file_budget_forward_create_view, name = 'file-budget-forward-create'),
    path('ajax/file-budget-forward-form-load/', global_ajax.ajax_file_budget_forward_create_form_load, name='ajax-file-budget-forward-create-form-load'),
    path('revision/', file_views.file_budget_revision_create_view, name = 'file-budget-revision'),
    path('transfer/<int:pk>/', file_views.file_budget_transfer_create_view, name = 'file-budget-transfer'),
    #path('preview/<int:id>/', file_views.budget_preview_view, name='budget_preview'),
    path('index/', file_views.file_budget_index_view, name = 'file-budget-index'),
    path('update/<int:pk>/', file_views.file_budgets_update_views, name='file_budgets_update'),
    path('details/<int:id>/', file_views.file_budget_details_view, name = 'file-budget-details'),
    path('delete/<int:pk>/', file_views.file_budget_delete_view, name = 'file-budget-delete'),
    path('file-budget-search', file_views.search_file_budget_view , name = 'file_search-budget'),
    path('budget-projected-beneficiary_company', global_ajax.ajax_budget_from_projected_beneficiary_company_load , name = 'budget_from_projected_beneficiary_company'),
    path('ajax/budget-load/', global_ajax.ajax_budget_load_from_file , name = 'file-budget-load'),
    path('file-budget/mdr-sales-contract/<int:pk>/',file_views.FileBudgetMDRSalesContract, name='file-budget-mdr-create'),
    path('file-budget/mdr-sales-contract/update/<int:pk>/<int:id>/',file_views.FileBudgetMDRSalesContractUpdate, name='file-budget-mdr-update'),
    path('file-budget/mdr-sales-contract/delete/<int:pk>/<int:id>/',file_views.FileBudgetMDRSalesContractdelete, name='file-budget-mdr-delete'),
    path('ajax/mdr-sales-contract-load/', global_ajax.load_mdr_sales_contract_from_budget, name='mdr_sales_contract_load'),
    path('ajax/mdr-sales-contract-load_info/', global_ajax.salesContractmdrSalesContract, name='ajax-get-contract-details'),

]
    
sale_contract_patterns = [
    
    # path('create/', sales_contract_views.sale_contract_create_view, name = 'sale-contract-create'),
    path('ajax-file-load/', sales_contract_views.file_load, name = 'ajax-file'),
    path('ajax-file-sale-load/', sales_contract_views.sales_contract_file_load, name = 'ajax-file-sale'),
    path('ajax-file=budget-load/', sales_contract_views.file_budget_load, name = 'ajax-budget-file'),
    # path('index/',  sales_contract_views.sale_contract_index_view, name = 'sale-contract-index'),
    # path('details/<int:pk>', sales_contract_views.sale_contract_details_view, name = 'sale-contract-details'),
    # path('update/<int:id>', sales_contract_views.sale_contract_update_view, name = 'sale-contract-update'),
    # path('doc-update/<int:id>', sales_contract_views.sale_contract_doc_update_view, name = 'sale-contract-doc-update'),
    # path('delete/<int:pk>', sales_contract_views.SalesContract_delete_view, name = 'sale-contract-delete'),
    # path('load-po/>', sales_contract_views.sale_purchase_order_load_views, name = 'sale-purchase_order_load'),

    #fabricated/dummy contracts
    path('fabricated-contract/index/',  dummy_contract_views.dummy_sales_contract_index_views, name = 'dummy-contract-index'),
    path('fabricated-contract/create/',  dummy_contract_views.dummy_contract_create_views, name = 'dummy-contract-create'),
    path('fabricated-contract/details/<int:pk>',  dummy_contract_views.dummy_contract_details_views, name = 'dummy_contract_details'),
    path('fabricated-contract/delete/<int:pk>',  dummy_contract_views.dummy_contract_delete_views, name = 'dummy_contract_delete'),

     #fabricated/dummy btb
     path('fabricated-btb/btb-index/<int:file_id>/<int:contract_id>',  dummy_contract_views.dummy_btb_index_view, name = 'dummy_btb_index'),

    
] 
btb_patterns = [
    path('btb_lc_create/', back_to_back_views.btb_lc_create_view, name='btb_lc_create'),
    path('btb_lc_create/<str:btb_opening_pis>', back_to_back_views.forward_btb_lc_create_view, name='forward_btb_lc_create'),
    path('btb_lc_index/', back_to_back_views.btb_lc_index_view, name='btb_lc_index'),
    path('running-btb-lc/<int:pi_id>/', back_to_back_views.running_btb_lc_and_amendments, name='running_btb_lc_and_amendments'),
    path('btb_ammendments_create/', back_to_back_views.btb_ammendments_create_view, name='btb_ammendments_create'),
    path('btb_ammendments_create/<str:btb_opening_pis_amendments>', back_to_back_views.forward_btb_ammendments_create_view, name='forward_btb_ammendments_create'),
    path('btb_lc_update/<int:pk>/', back_to_back_views.btb_lc_update_view, name='btb_lc_update'),
    path('btb_amendments_update/<int:pk>/', back_to_back_views.btb_amendments_update_view, name='btb_amendments_update'),
    path('btb_lcs_pi_delete/<int:pk>/', back_to_back_views.btb_lc_pi_delete, name='btb_lc_pi_delete'),
    path('btb_amendments_delete/<int:pk>/', back_to_back_views.btb_amendments_delete, name='btb_amendments_delete'),
    path('btb_lc_amendments_details/<int:pk>/', back_to_back_views.btb_lc_amendments_details, name='btb_lc_amendments_details'),
    path('report/btb_lc_amendments_details/<int:pk>/', back_to_back_views.btb_lc_amendments_report_details, name='report_btb_lc_details'),
    path('btb_lc-pi-add/<int:pk>/', back_to_back_views.btb_lc_pi_add_views, name='btb_lc_pi_add'),
    path('btb_lc-amendment-pi-add/<int:pk>/', back_to_back_views.btb_lc_amendment_pi_add_views, name='btb_lc_amendment_pi_add'),
    path('btb-amendment-delete/<int:pk>/<int:id>', back_to_back_views.btb_amendment_delete, name='btb_amendment_delete'),
    path('btb-lc-delete/<int:pk>', back_to_back_views.btb_lc_delete, name='btb_lc_delete'),
    path('btb-lc-open-request/update/<int:pk>', back_to_back_views.btb_lc_open_request_update_view, name='lc_open_request_update'),
    path('forwording-letter/<int:pk>/', back_to_back_views.btb_forwording_letter_print_view, name='btb_forwording_letter'),
    path('amendment-letter/<int:pk>/', back_to_back_views.amendment_forwording_letter_print_view, name='amendment_forwording_letter'),
    path('bank-application/<int:pk>/', back_to_back_views.bank_report_view, name='bank_report' ),


    path('ajax-btb-lc-search/', back_to_back_views.search_btb_lc, name='ajax_search_btb_lc'),

    path('ajax-btb-lc-load/', back_to_back_views.ajax_btb_lc_load, name='ajax_btb_lc_load'),
    path('ajax-file-wise-btb-lc-load/', back_to_back_views.ajax_file_btb_lc_load, name='ajax_file_wise_btb_lc_load'),
    path('ajax-btb-pi-load/', back_to_back_views.ajax_pi_load, name='ajax_btb_pi_load'),
    #path('ajax-load-sales-contract/', global_ajax.ajax_load_sales_contract_from_btb_file, name='ajax_load_sales_contract_from_btb_file'),
    path('ajax/load-sales-contract/', global_ajax.ajax_load_sales_contract_form_file, name="ajax_load_sales_contract"),

  

    path('ajax/calculate-pi-value/', back_to_back_views.calculate_pi_value, name='calculate_pi_value'),
    path('ajax/get-orginal-lc-value/', back_to_back_views.get_orginal_lc_value, name='get_orginal_lc_value'),
    path('ajax/get-total-lc-value/', back_to_back_views.get_total_lc_value, name='get_total_lc_value'),
    #dummy btb lcs
    path('dummy-ofc-head-lc/create/', back_to_back_views.dummy_btb_lc_create_view, name='dummy_btb_lc_create'),
    path('dummy-ofc-head-lc/index/', back_to_back_views.dummy_btb_lc_index_view, name='dummy_btb_lc_index'),
    path('dummy-ofc-head-lc/update/<int:pk>/', back_to_back_views.office_head_update_views, name='office_head_update'),
    path('dummy-ofc-head-lc/delete/<int:pk>/', back_to_back_views.office_head_delete_views, name='office_head_delete'),
    path('ajax/dummy-ofc-head-lc/search/', back_to_back_views.ajax_dummy_btb_lc_search, name='ajax_dummy_btb_lc_search'),


    #agent commission btb lcs
    path('agent-commission-btb-lc/create/', back_to_back_views.agent_commission_btb_lc_create_view, name='agent_commission_btb_lc_create'),
    path('agent-commission-btb-lc/search/', back_to_back_views.ajax_agent_commission_search, name='agent_commission_btb_lc_search'),
    path('agent-commission-btb-lc/index/', back_to_back_views.agent_commission_btb_lc_index_view, name='agent_commission_btb_lc_index'),
    path('agent-commission-btb-lc/update/<int:pk>/', back_to_back_views.agent_commission_update_views, name='agent_commission_update'),
    path('agent-commission-btb-lc/delete/<int:pk>/', back_to_back_views.agent_commission_delete_views, name='agent_commission_delete'),

    #Cash Payments
    path('cash-payment/create/<str:btb_opening_pis_cash>', back_to_back_views.cash_payment_create_view, name='cash_payment_create'),
    path('cash-payment/index/', back_to_back_views.cash_payment_index_view, name='cash_payment_index'),
    path('cash-payment/search', back_to_back_views.ajax_cash_payment_search, name='cash_payment_search'),
    path('cash-payment/update/<int:pk>/', back_to_back_views.cash_payment_update_view, name='cash_payment_update'),
    path('cash-payment/delete/<int:pk>/', back_to_back_views.cash_payment_delete_view, name='cash_payment_delete'),
    path('cash-payment/pi/add/<int:pk>/', back_to_back_views.cash_payment_pi_add_view, name='cash_payment_pi_add'),
    path('cash-payment/delete/<int:pk>/<int:id>/', back_to_back_views.cash_payment_pi_delete_view, name='cash_pi_payment_delete'),



    path('btb-document-print/<int:id>/', back_to_back_views.btb_document_print_view, name='btb_document-print'),

    
]

financial_calculation_patterns =[
    path('financial-caclulation/index', financial_calculation_views.financial_calculation_index_view, name='financial-caclulation-index'),
    path('financial-caclulation/search', financial_calculation_views.ajax_financial_calculation_search, name='financial-caclulation-search'),
    path('financial-caclulation/create', financial_calculation_views.financial_calculation_create_view, name='financial-caclulation-create'),
    path('financial-caclulation/update/<int:pk>/', financial_calculation_views.financial_calculation_update_view, name='financial-caclulation-update'),
    path('financial-caclulation/delete/<int:pk>/', financial_calculation_views.financial_calculation_delete_view, name='financial-caclulation-delete'),

]

report_patterns = [
    path('consignment-report/', report_views.consignment_report_views, name='consignment_report'),
    path('calculation-report/', report_views.calculation_report_views, name='calculation_report'),
    path('new/calculation-report/', report_views.new_calculation_report_views, name='new_calculation_report'),
    path('file-calulation/report/modal/pi/approval/<int:id>', global_ajax.file_calculation_report_pi_approval_modal_load, name='file_calculation_report_load'),

    path('btblc-budget-report/', btblc_budget_report_views.btblc_budget_report_views, name='btblc_budget_report'),
    path('file-performance-report/summary/', file_performance_report_views.file_performance_summary_report_views, name='file_preformance_report_summary'),
    path('file-performance-report/', file_performance_report_views.file_performance_report_views, name='file_preformance_report'),
    path('old-budget-report/', report_views.old_budget_costing_report_views, name='old-budget-report'),
    path('old-budget-update/<int:pk>/<int:id>', report_views.old_budget_costing_and_old_pi_update_views, name='old-budget-update'),
    path('old-budget-costing-update/<int:pk>/', report_views.old_budget_costing_update, name='old-budget-costing-update'),
    path('old-budget-costing-create/<int:pk>/<int:id>/', report_views.old_budget_costing_fnb_create, name='old-budget-costing-create'),

    path('old-budget-extra-costing-create/<int:pk>/<int:id>/', report_views.old_budget_extra_info_fnb_create, name='old-budget-extra-costing-create'),
    path('old-budget-extra-costing-update/<int:pk>/<int:id>/<int:obj_id>/', report_views.old_budget_extra_info_fnb_update, name='old-budget-extra-costing-update'),
    path('extra-cost/delete/<int:pk>/<int:id>/<int:obj_id>/',report_views.old_budget_extra_info_fnb_delete,name='extra-cost-delete'),

    path('old-pi-create/<int:pk>/<int:id>/', report_views.new_fnb_backlog_pi_create_views, name='old-pi-create'),
    path('old-pi_upload-update/<int:pk>/', report_views.old_budget_costing_pi_upload_details_views, name='old-pi_upload-update'),
    path('old-budget-order-wise-financed-report/', report_views.old_budget_order_wise_financed_report_views, name='old-budget-order-wise-financed-report'),
    path('old-budget-order-wise-lend-report/', report_views.old_budget_order_wise_lend_report_views, name='old-budget-order-wise-lend-report'),
    path('export-forecasting-report/', export_forecasting_report_views.export_forecasting_report, name='export-forecasting-report'),
    path("get-expense-data/<int:order_id>/", global_ajax.get_expense_data, name="get_expense_data"),
    path("Lend_to_Others_details/<int:pk>/", global_functions.Lend_to_Others_details, name="Lend_to_Others_details"),
    path('new-consignment-report/', report_views.new_consignment_report, name='new_consignment_report'),

    path("file-performance/", report_views.file_performance_view, name="file-performance"),
    path("liability_status/", report_views.liability_status_report_view, name="liability_status_report"),

    #path('ajax/budgets-load-from-file/', btblc_budget_report_views.ajax_budgets_load_from_files, name='budgets_load_form_files')
    #path('ajax/budgets-load-from-file/', btblc_budget_report_views.ajax_budgets_load_from_files, name='budgets_load_form_files'),
]


team_patterns = [
    
    path('create/', f_nb_b_teams_views.team_create_view, name = 'team-create'),
    path('index/', f_nb_b_teams_views.team_index_view, name = 'team-index'),
    path('update/<int:id>', f_nb_b_teams_views.team_update_view, name = 'team-update'),
    path('details/<int:id>', f_nb_b_teams_views.team_details_view, name = 'team-details'),
    path('delete/<int:pk>', f_nb_b_teams_views.team_delete_view, name = 'team-delete'),
    path('search', f_nb_b_teams_views.search_team_view , name = 'team_search'),
]

team_user_patterns = [
    
    path('create/', f_nb_b_teams_views.team_user_create_view, name = 'team-user-create'),
    path('index/', f_nb_b_teams_views.team_user_index_view, name = 'team-user-index'),
    path('update/<int:id>', f_nb_b_teams_views.team_user_update_view, name = 'team-user-update'),
    path('details/<int:id>', f_nb_b_teams_views.team_user_details_view, name = 'team-user-details'),
    path('delete/<int:pk>', f_nb_b_teams_views.team_user_delete_view, name = 'team-user-delete'),
    path('search', f_nb_b_teams_views.search_team_user_view , name = 'team_user_search'),
]
management_user_patterns = [
    
    path('create/', f_nb_b_teams_views.management_user_create_view, name = 'management-user-create'),
    path('index/', f_nb_b_teams_views.management_user_index_view, name = 'management-user-index'),
    path('update/<int:id>', f_nb_b_teams_views.management_user_update_view, name = 'management-user-update'),
    # path('details/<int:id>', f_nb_b_teams_views.team_user_details_view, name = 'team-user-details'),
    path('delete/<int:pk>', f_nb_b_teams_views.management_user_delete_view, name = 'management-user-delete'),
    # path('search', f_nb_b_teams_views.search_team_user_view , name = 'team_user_search'),
]
beneficiary_companies_patterns = [
    
    path('create/', beneficiary_companies_views.beneficiary_companies_create_view, name = 'beneficiary-companies-create'),
    path('index/', beneficiary_companies_views.beneficiary_companies_index_view, name = 'beneficiary-companies-index'),
    path('update/<int:id>', beneficiary_companies_views.beneficiary_companies_update_view, name = 'beneficiary-companies-update'),
    # path('details/<int:id>', beneficiary_companies_views.team_user_details_view, name = 'team-user-details'),
    path('delete/<int:pk>', beneficiary_companies_views.beneficiary_companies_delete_view, name = 'beneficiary-companies-delete'),

    path('account-type/', beneficiary_companies_views.account_type_list, name='account_type_list'),
    path('account-type/create/', beneficiary_companies_views.account_type_create, name='account_type_create'),
    path('account-type/<int:pk>/update/', beneficiary_companies_views.account_type_update, name='account_type_update'),
    path('account-type/<int:pk>/delete/', beneficiary_companies_views.account_type_delete, name='account_type_delete'),


    path('bank-account/', beneficiary_companies_views.bank_account_index, name='bank-account-index'),
    path('bank-account/create/', beneficiary_companies_views.bank_account_create, name='bank-account-create'),
    path('bank-account/<int:pk>/update/', beneficiary_companies_views.bank_account_update, name='bank-account-update'),
    path('bank-account/<int:pk>/delete/', beneficiary_companies_views.bank_account_delete, name='bank-account-delete'),


    path('account-balance/',beneficiary_companies_views.account_balance_index,name='account-balance-index'),
    path('account-balance/create/',beneficiary_companies_views.account_balance_create,name='account-balance-create'),
    path('account-balance/<int:pk>/update/',beneficiary_companies_views.account_balance_update,name='account-balance-update'),
    path('account-balance/<int:pk>/delete/',beneficiary_companies_views.account_balance_delete,name='account-balance-delete'),





]


dashboard_patterns = [
    
    path('home/', f_nd_b_dashboard_views.f_nd_b_dashboard_index, name = 'dashboard-index'),
    path('budget-index/', f_nd_b_dashboard_views.dashboard_budget_index, name = 'dashboard-budget-index'),

    path('payment_request_index/', f_nd_b_dashboard_views.dashboard_btb_payment_request_index, name='dashboard_btb_payment_request_index'),
    path('opening_request_index/', f_nd_b_dashboard_views.dashboard_btb_opening_request_index, name='dashboard_btb_opening_request_index'),
    path('pi-upload/index/', f_nd_b_dashboard_views.dashboard_pi_upload_index_view, name='dashboard_pi_upload_index'),

    path('ajax/search_btb_opening_request/', f_nd_b_dashboard_views.ajax_btb_opening_request_search, name='ajax_btb_opening_request_search'),
    path('ajax/search_btb_payment_request/', f_nd_b_dashboard_views.ajax_btb_payment_request_search, name='ajax_btb_payment_request_search'),
    path('ajax/pi-upload/search/', f_nd_b_dashboard_views.ajax_pi_upload_index_search, name='ajax_pi_upload_search'),

]

budgets_patterns = [
    path('budget/', budgets_views.budgets_views, name='budgets_views'),
    path('budgets/search/', budgets_views.budget_search_views, name='budgets_search_view'),
    path('budget-files-modal/<int:budget_id>/<int:company_id>/',budgets_views.budget_files_modal,name='budget_files_modal'),
]
payment_position_patterns = [  
    path('index/', back_to_back_views.btb_payment_position_index_view, name = 'payment-index'),
    path('doc_receiving/<int:pk>/', back_to_back_views.btb_payment_doc_receiving_details_view, name = 'payment_doc_receiving'),
    path('doc_approvals/<int:pk>/', back_to_back_views.btb_payment_doc_approvals_details_view, name = 'payment_doc_approvals'),
    path('doc_approved/<int:pk>/', back_to_back_views.btb_payment_doc_approved_details_view, name = 'payment_doc_approved'),
    path('doc_acceptance/<int:pk>/', back_to_back_views.btb_payment_doc_acceptance_details_view, name = 'payment_doc_acceptance'),
    path('doc_archived/<int:pk>/', back_to_back_views.btb_payment_doc_archived_details_view, name = 'payment_doc_archived'),
    path('create/', back_to_back_views.btb_payment_create_view, name = 'payment-create'),
    path('old-btb-payment-create/', back_to_back_views.old_btb_payment_create_view, name = 'old-btb-payment-create'),
    path('old-btb-payment-update/<int:pk>/', back_to_back_views.old_btb_payment_update_view, name = 'old_btb_payment_update'),
    path('old-btb-payment-delete/<int:pk>/', back_to_back_views.old_btb_payment_delete_view, name = 'old_btb_payment_delete'),
    path('old-materials-update/<int:pk>/', back_to_back_views.old_payment_material_details_update_view, name = 'old_payment_material_details_update_view'),
    path('add-old-payment-materials/<int:pk>/', back_to_back_views.add_old_payment_materials_view, name = 'add_old_payment_materials'),
    path('delete-old-payment-materials/<int:pk>/', back_to_back_views.old_payment_materials_delete_view, name = 'old_payment_materials_delete'),
    path('old-btb-payment-upload/', back_to_back_views.old_btb_payment_upload_view, name = 'old-btb-payment-Upload'),
    path('update/<int:pk>/', back_to_back_views.btb_payment_update_views, name='btb_payment_update'),
    path('delete/<int:pk>/', back_to_back_views.btb_payment_delete_view, name='btb_payment_delete'),
    path('btb-lc-load/', back_to_back_views.btb_lc_load_from_payment_request, name = 'load-btb-lc-payment'),
    path('btb-lc-load-old-pi-payment/', back_to_back_views.btb_lc_load_from_old_pi_payment, name = 'load-btb-lc-old-pi-payment'),
    path('btb-lc-info-load/', back_to_back_views.btb_lc_information_load, name = 'load-btb-lc-info'),

    path('ajax-btb-lc-payment-search/', back_to_back_views.btb_lc_payment_search, name='btb_lc_payment_search'),
    path('ajax-btb-lc-archived-search/', back_to_back_views.btb_lc_payment_archived_search, name='btb_lc_archived_search'),
    path('btb-lc-payment-file-wise-delete/', back_to_back_views.btb_payment_file_wise_delete_views, name='btb_lc_payment_file_wise_delete'),

] 

ajax_patterns = [
    path('team/', global_ajax.ajax_team_load_from_department, name='ajax_team_load'),
    path('budget/', global_ajax.ajax_budget_load_from_file, name='ajax_budget_load'),
    path('budget/main-budget/', global_ajax.ajax_main_budget_load_from_file, name='ajax_budget_main_load'),
    path('sales-contracts/', global_ajax.ajax_salescontract_load_from_file_budget, name='ajax_salescontract_load_from_file_budget'),
    path('ajax-load-bank-branch/', global_ajax.bank_branch_load, name = 'load-bank-branch'),
    path('ajax-load-btb-opening-req-from-btb/', global_ajax.ajax_opening_request_load_from_btb_lc_supplier, name = 'ajax_opening_req_load_btb_lc'),
    path('ajax-load-sales-contract-from-file/', global_ajax.load_sales_contract_from_file, name = 'load_sales_contract_from_file'),
    path('ajax-lc-opened-request-form-load/', global_ajax.ajax_lc_opened_request_form_load, name = 'ajax_lc_opened_request_form_load'),
    path('ajax-lc-pi-form-load/', global_ajax.ajax_pi_form_load, name = 'ajax_lc_pi_form_load'),
    path('ajax-lc-pi-old-form-load/', global_ajax.ajax_pi_old_form_load, name = 'ajax_lc_old_pi_form_load'),
    path('ajax-lc-opened-request-form-update-load/', global_ajax.ajax_lc_opened_request_update_form_load, name = 'ajax_lc_opened_request_update_form_load'),
    path('ajax-lc-amendment-request-form-load/', global_ajax.ajax_lc_amendment_request_form_load, name = 'ajax_lc_amendment_request_form_load'),
    path('ajax/load-costing-report/', global_ajax.load_costing_report_from_order_no, name='load_costing_report_from_order_no'),
    path('ajax/btb-lc-informations/', global_ajax.ajax_load_btb_lc_details_button, name='ajax_load_btb_lc_information'),
    path('ajax/file-calulation/', global_ajax.ajax_load_btb_lc_details_button, name='ajax_file_calculation'),

    path('ajax/file-order/', global_ajax.ajax_order_load_file, name='ajax_file_order_load'),


    

    
]
roman_number_patterns = [
    path('create/', roman_numbers_views.roman_number_create_view, name='roman_numbers_create'),
    path('index/', roman_numbers_views.roman_number_index_view, name='roman_numbers_index'),
    path('update/<int:id>', roman_numbers_views.roman_number_update_view, name='roman_numbers_update'),
    path('delete/<int:pk>', roman_numbers_views.roman_number_delete_view, name='roman_numbers_delete'),
    # path('budget/', global_ajax.ajax_budget_load_from_file, name='ajax_budget_load'),
   
]
f_nd_b_export_bill_collection_patterns=[
   path('index/', f_nd_b_export_collection_views.export_bill_collection_index_view, name='export_bill_collection_index'), 
   path('bill-collection/index/', f_nd_b_export_collection_views.export_bill_collection_invoicing_index_view, name='export_bill_collection_invoicing_index'), 
   path('archive/index/', f_nd_b_export_collection_views.export_bill_collection_archive_index_view, name='export_bill_collection_archive_index'), 
   path('upcoming_details/<int:pk>/', f_nd_b_export_collection_views.export_request_upcoming_details_views, name='export_bill_upcoming_details'), 
   #path('bill_collection_details/<int:pk>/', f_nd_b_export_collection_views.export_request_bill_collection_details_views, name='export_bill_collection_details'), 
   #path('bill_collection_archive_details/<int:pk>/', f_nd_b_export_collection_views.export_request_bill_collection_archive_details_views, name='export_bill_collection_archive_details'), 
]

advance_payment_patterns = [
    path('advance_adjustment/index/fnb/', advance_paymenet_receivings_views.advance_adjustment_index_view, name='advance_adjustment_index_fnb'),
    path('advance-adjustment/detail/<int:pk>/', advance_paymenet_receivings_views.advance_adjustment_detail_view, name='advance-adjustment-detail-fnb'),
    # path('receiving/create/', advance_paymenet_receivings_views.advance_payment_receiving_create_view, name='advance_payment_receiving_create'),
    # path('receiving/update/<int:pk>/', advance_paymenet_receivings_views.advance_payment_receiving_update_view, name='advance_payment_receiving_update'),
    # path('receiving/details/<int:pk>/', advance_paymenet_receivings_views.advance_payment_receiving_details_view, name='advance_payment_receiving_details'),
    # path('receiving/delete/<int:pk>/', advance_paymenet_receivings_views.advance_payment_receiving_delete_view, name='advance_payment_receiving_delete'),
    # path('receiving/search/', advance_paymenet_receivings_views.advance_payment_receiving_search_view, name='advance_receiving_search'),

    # #path('revision/index/', advance_paymenet_receivings_views.advance_payment_revision_index_view, name='advance_payment_revision_index'),
    # #path('revision/create/', advance_paymenet_receivings_views.advance_payment_revision_create_view, name='advance_payment_revision_create'),
    # path('revision/update/<int:pk>/', advance_paymenet_receivings_views.advance_payment_revision_update_view, name='advance_payment_revision_update'),
    # path('revision/delete/<int:pk>/', advance_paymenet_receivings_views.advance_payment_revision_delete_view, name='advance_payment_revision_delete'),

    path('fdbc/index/', advance_paymenet_receivings_views.fdbc_index_view, name='fdbc_index'),
    path('fdbc/create/', advance_paymenet_receivings_views.fdbc_create_view, name='fdbc_create'),
    path('fdbc/update/<int:pk>/', advance_paymenet_receivings_views.fdbc_update_view, name='fdbc_update'),
    path('fdbc/delete/<int:pk>/', advance_paymenet_receivings_views.fdbc_delete_view, name='fdbc_delete'),
    path('fdbc/search/', advance_paymenet_receivings_views.fdbc_search_view, name='fdbc_search'),
]

supplier_patterns = [
    path('index/', f_nd_b_supplier_views.supplier_index_view, name='f_nd_b_supplier_index'),
    path('create/', f_nd_b_supplier_views.supplier_create_view, name='f_nd_b_supplier_create'),
    path('update/<int:id>', f_nd_b_supplier_views.supplier_update_view, name='f_nd_b_supplier_update'),
    path('delete/<int:id>', f_nd_b_supplier_views.supplier_delete_view, name='f_nd_b_supplier_delete'),
]

bill_realisation_patterns = [
    path('index/',bill_realisation_views.bill_realisation_list,name='bill_realisation_index'),
    path('actual_due_date_pending/index/',bill_realisation_views.bill_collection_actual_due_date_views,name='actual_due_date_bill_realisation_index'),
    path('bill_collection/index/',bill_realisation_views.bill_collection_views,name='bill_collection_index'),
    path('bills-realisation/create/<int:pk>/',bill_realisation_views.bills_realisation_create_views,name='bills-realisation-create'),
    path('bills-realisation/update/<int:pk>/',bill_realisation_views.bills_realisation_update_view,name='bills-realisation-update'),
    path('bill-realisation/delete/<int:pk>/',bill_realisation_views.bill_realisation_delete,name='bill_realisation_delete'),
    path('bank-account-balance/',bill_realisation_views.bank_account_balance_index,name='bank_account_balance'),
    path('actual-due-date/add/<int:pk>/',f_nd_b_export_collection_views.fnb_export_bill_collection_details_views,name='actual_due_date_add'),
    path('back-to-commercial/<int:pk>/', bill_realisation_views.back_to_commercial_view, name='back_to_commercial'),
    path('update-due-date/<int:pk>/', bill_realisation_views.update_actual_due_date, name='update-actual-due-date'),
]

btb_setlement_patterns = [
   path('pending/',btb_settlement_views.btb_payment_settlement_view,name='btb_payment_settlement'),
   path('approval/',btb_settlement_views.btb_payment_settlement_approval_view,name='btb_payment_settlement_approval'),
   path('create/<int:pk>/',btb_settlement_views.btb_settlement_create_views,name='btb_payment_settlement_create'),
   path('update/<int:pk>/',btb_settlement_views.btb_settlement_update_view,name='btb_payment_settlement_update'),
   path('btb-settlement/<int:pk>/delete/', btb_settlement_views.btb_settlement_delete, name='btb_settlement_delete'),
   path('payment/',btb_settlement_views.btb_settlement_index,name='btb_payment_settlement_payment'),
   path('order-financial-summary/<int:id>',btb_settlement_views.order_financial_summary_modal_load,name='order_financial_summary_modal_load'),

   path('pi-order-financial-summary/<int:id>',btb_settlement_views.pi_order_financial_summary_modal_load,name='pi_order_financial_summary_modal_load'),

   path('ajax/get-balances/', btb_settlement_views.get_account_balance_ajax, name='get_account_balance_ajax'),
   path('ajax/file-balances/', btb_settlement_views.get_file_order_balance_ajax_temp, name='get_file_order_balance_ajax'),
   path('ajax/account-load/', btb_settlement_views.account_load_ajax, name='get_account_ajax'),
   path('ajax/alll-account-load/', btb_settlement_views.all_account_load_ajax, name='get_all_account_ajax'),
   path('ajax/file-load/', btb_settlement_views.file_load_ajax, name='get_file_ajax'),

   path('many/ajax/file-load/', btb_settlement_views.many_file_load_ajax, name='get_many_file_ajax'),

   path('account-statement/',btb_settlement_views.account_statement_report, name='account_statement_report'),
   path('file/order/account-statement/',btb_settlement_views.file_order_statement_report, name='file_order_account_statement_report'),
   path('btb-settlement/document/delete/<int:pk>/',btb_settlement_views.btb_settlement_doc_delete,name='btb_settlement_doc_delete'),


]
force_loan_patterns=[
    path('create/<int:pk>/',financial_calculation_views.force_loan_create_view, name='force_loan_create'),
    path('update/<int:pk>/',financial_calculation_views.force_loan_update_view, name='force_loan_update'),
    path('delete/<int:pk>/',financial_calculation_views.force_loan_delete_view, name='force_loan_delete'),
    path('financial-calculation/<int:pk>/modal/', financial_calculation_views.financial_calculation_modal_view, name='financial-calculation-modal'),
    path('financial-calculation/<int:pk>/details/', financial_calculation_views.financial_calculation_view, name='financial-calculation-details'),
    path('ld-settlement-create/<str:ld_ids>/',financial_calculation_views.ld_settlement_create,name='ld_settlement_create'),
    path("ld-settlement/update/<int:pk>/",financial_calculation_views.ld_settlement_update,name="ld-settlement-update"),
    path("ld-settlement/delete/<int:pk>/",financial_calculation_views.ld_settlement_delete_view,name="ld-settlement-delete"),
]

urlpatterns = [
    path('force_loan/', include(force_loan_patterns)),

    path('btb_setlement/', include(btb_setlement_patterns)),
    path('bill_realisation/', include(bill_realisation_patterns)),
    path('supplier/', include(supplier_patterns)),
    path('file/', include(file_patterns)),
    path('team/', include(team_patterns)),
    path('management/', include(management_user_patterns)),
    path('team/user/', include(team_user_patterns)),
    path('beneficiary/', include(beneficiary_companies_patterns)),
    path('file/budget/', include(file_budget_patterns)),
    path('sale-contract/', include(sale_contract_patterns)),
    path('btb/', include(btb_patterns)),
    path('report/', include(report_patterns)),
    path('dashboard/', include(dashboard_patterns)),
    path('btb-payment/', include(payment_position_patterns)),
    path('budgets/', include(budgets_patterns)),
    path('financial-calculation/', include(financial_calculation_patterns)),
    path('ajax/', include(ajax_patterns)),
    path('roman/number/', include(roman_number_patterns)),
    path('advance-payment/', include(advance_payment_patterns)),
    path('export_bill_collection/', include(f_nd_b_export_bill_collection_patterns)),

    
    
]
