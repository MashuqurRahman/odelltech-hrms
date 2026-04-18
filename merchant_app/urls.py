from django.urls import path, include

from .views import department_registration_views, team_views, team_admin_views, team_regular_user_views, accessory_unit_conversion_views, supplier_views, style_views, materials_views, fabric_views, accessory_views, wash_views, embroidery_views, print_views, costing_dashboard_views, costing_preview_views, purchase_order_views, budget_views, item_merging_views, consolidated_item_views, sample_views, sample_approval_views, unit_related_views, material_approivals_view, destination_port_and_country_views
from .views import department_registration_views, team_views, team_admin_views, team_regular_user_views, accessory_unit_conversion_views, supplier_views, style_views, materials_views, fabric_views, accessory_views, wash_views, embroidery_views, print_views, costing_dashboard_views, costing_preview_views, purchase_order_views, budget_views, item_merging_views, consolidated_item_views, sample_views, sample_approval_views, unit_related_views, production_request_views

from .views import department_registration_views, team_views, team_admin_views, team_regular_user_views, accessory_unit_conversion_views, supplier_views, style_views, materials_views, fabric_views, accessory_views, wash_views, embroidery_views, print_views, costing_dashboard_views, costing_preview_views, purchase_order_views, budget_views, item_merging_views, consolidated_item_views, sample_views, sample_approval_views, unit_related_views, material_approivals_view
from .views import department_registration_views, team_views, team_admin_views, team_regular_user_views, accessory_unit_conversion_views, supplier_views, style_views, materials_views, fabric_views, accessory_views, wash_views, embroidery_views, print_views, costing_dashboard_views, costing_preview_views, purchase_order_views, budget_views, item_merging_views, consolidated_item_views, sample_views, sample_approval_views, unit_related_views, production_request_views, buyer_info_views


from .views import department_registration_views, team_views, team_admin_views, team_regular_user_views, accessory_unit_conversion_views, supplier_views, style_views, materials_views, fabric_views, accessory_views, wash_views, embroidery_views, print_views, costing_dashboard_views, costing_preview_views, purchase_order_views, budget_views, item_merging_views, consolidated_item_views,procurement_views,tna_settings_views,tna_views,finanace_company_views,size_wise_quantity_views, proforma_invoice_views,quotations_views,budget_report_views,pi_upload_views
from .views import department_registration_views, team_views, team_admin_views, team_regular_user_views, accessory_unit_conversion_views, supplier_views, style_views, materials_views, fabric_views, accessory_views, wash_views, embroidery_views, print_views, costing_dashboard_views, costing_preview_views, purchase_order_views, budget_views, item_merging_views, consolidated_item_views,procurement_views,tna_settings_views,tna_views,finanace_company_views,size_wise_quantity_views, proforma_invoice_views,quotations_views,budget_report_views,terms_conditions_views,sales_contract_views,btb_opening_request_views,special_user_views,export_request_views,advance_adjustment_views,new_budget_views

from .views import global_ajax





buyer_proforma_patterns=[
    path('create/', proforma_invoice_views.proforma_create_view, name='proforma_create'),
    path('index/', proforma_invoice_views.proforma_index_view, name='proforma_index'),
    path('report/<int:id>/', proforma_invoice_views.proforma_print_report_view, name='proforma_report'),

]
settings_patterns = [
    #merchant_department_registration
    path('department_registration/index', department_registration_views.department_index_view, name='merchant_department_registration_index'),
    path('department_registration/create', department_registration_views.department_create_view, name='merchant_department_registration_create'),
    path('department_registration/update/<int:id>', department_registration_views.department_update_view, name='merchant_department_registration_update'),
    path('department_registration/delete/<int:id>', department_registration_views.department_delete_view, name='merchant_department_registration_delete'),
    path('department_registration/search', department_registration_views.search_department_reg_view, name='merchant_registered_department_search'),

    #merchant_team
    path('team/index', team_views.team_index_view, name='merchant_team_index'),
    path('team/create', team_views.team_create_view, name='merchant_team_create'),
    path('team/update/<int:id>', team_views.team_update_view, name='merchant_team_update'),
    path('team/delete/<int:id>', team_views.team_delete_view, name='merchant_team_delete'),
    path('team/search', team_views.search_merchant_team_view, name='merchant_team_search'),

    #merchant_team_admin_user
    path('team_admin_user/index', team_admin_views.team_admin_user_index_view, name='merchant_team_admin_user_index'),
    path('team_admin_user/create', team_admin_views.team_admin_user_create_view, name='merchant_team_admin_user_create'),
    path('team_admin_user/delete/<int:pk>', team_admin_views.merchant_team_admin_delete_view, name='merchant_team_admin_delete'),
    path('team_admin_user/search', team_admin_views.search_marchant_Admin_view, name='merchant_team_admin_search'),
    path('team_admin_user/ajax_call/team', team_admin_views.team_load, name='ajax_call_team_load'),

    #merchant_team_regular_user
    path('team_regular_user/index', team_regular_user_views.team_regular_user_index_view, name='merchant_team_regular_user_index'),
    path('team_regular_user/create', team_regular_user_views.team_regular_user_create_view, name='merchant_team_regular_user_create'),
    path('team_regular_user/delete/<int:pk>', team_regular_user_views.merchant_team_regular_user_delete_view, name='merchant_team_regular_user_delete'),

    #accessory_unit_conversion
    path('accessory_unit_conversion', accessory_unit_conversion_views.accessory_unit_conversions_create_view, name='accessory_unit_conversion_index'),
    path('accessory_unit_conversion/ajax_load', accessory_unit_conversion_views.accessory_unit_load_ajax_view, name='accessory_unit_load_ajax'),
    path('accessory_unit_conversion/delete/<int:pk>', accessory_unit_conversion_views.accessory_unit_conversions_delete_view, name='accessory_unit_conversions_delete'),

    #tna_settings
    path('tna-head/',tna_settings_views.tna_head_index, name='tna_head_index'),
    path('tna-head-create/',tna_settings_views.tna_head_create, name='tna_head_create'),
    path('tna-head-update/<int:id>',tna_settings_views.tna_head_update, name='tna_head_update'),
    path('tna-head-delete/<int:id>',tna_settings_views.tna_head_delete, name='tna_head_delete'),


    #tna_settings
    path('tna-calculation/',tna_settings_views.tna_calculation_index, name='tna_calculation_index'),
    path('tna-head-create-update/',tna_settings_views.tna_calculation_create_update, name='tna_calculation_create_update'),
    path('tna-head-create-update/<int:id>',tna_settings_views.tna_calculation_create_update, name='tna_head_create_update'),

    # path('tna-head-update/<int:id>',tna_settings_views.tna_head_update, name='tna_head_update'),
    path('tna-calculation-delete/<int:id>',tna_settings_views.tna_calculation_delete, name='tna_calculation_delete')


]

tna_patterns = [
    path('tna-index',tna_views.tna_index, name='tna_index'),
    # path('tna-status-create-update',tna_views.tna_status_create_update_view, name='tna-status-update'),
    path('tna-status-create/<int:id>',tna_views.tna_status_create_view, name='tna-status-create'),
    path('tna-status-update/<int:id>',tna_views.tna_status_update_view, name='tna-status-update'),
    # tna_accessories_status_create_view
    path('tna-accessories-status-create/<int:id>/<int:lot>',tna_views.tna_accessories_status_create_view, name='tna-accessories-status-create'),
    path('tna-accessories-status-update/<int:id>',tna_views.tna_accessories_status_update_view, name='tna-accessories-status-update'),
    path('tna-fabrics-status-create/<int:id>/<int:lot>',tna_views.tna_fabric_status_create_view, name='tna-fabrics-status-create'),
    path('tna-fabrics-status-update/<int:id>',tna_views.tna_accessories_status_update_view, name='tna-fabrics-status-update'),


]

supplier_patterns = [
    path('index/', supplier_views.supplier_index_view, name='merchant_supplier_index'),
    path('create/', supplier_views.supplier_create_view, name='merchant_supplier_create'),
    path('update/<int:id>', supplier_views.supplier_update_view, name='merchant_supplier_update'),
    path('delete/<int:id>', supplier_views.supplier_delete_view, name='merchant_supplier_delete'),
]

query_patterns = [
    #style_paths
    path('style/index/', style_views.style_index_view, name='merchant_style_index'),
    path('style/create/', style_views.create_style_view, name='merchant_style_create'),
    path('style/update/<int:id>', style_views.update_style_view, name='merchant_style_update'),
    path('style/details/<int:pk>', style_views.style_details_view, name='merchant_style_details'),
    path('style/delete/<int:pk>', style_views.style_delete_views, name='merchant_style_delete'),
    path('style/search', style_views.search_style_view, name='merchant_style_search'),
    path('style/copy/<int:id>', style_views.style_copy_views, name='merchant_style_copy'),

    path('style/costing-report/<int:style_id>', costing_preview_views.costing_report_view, name='merchant_style_costing_report'),

    path('style/ajax-acc-update/', style_views.ajax_accessory_update_modal_form_view, name='ajax_merchant_accessory_update'),

    path('style/acceesory-mat-costing/delete/<int:id>', style_views.accessory_mat_costing_delete, name='accessory_mat_costing_delete'),
    path('style/fabric_mat_costing_delete/delete/<int:id>', style_views.fabric_mat_costing_delete, name='fabric_mat_costing_delete'),
    path('style/print/delete/<int:id>', style_views.style_print_delete_view, name='style_print_delete'),
    path('style/embroidery/delete/<int:id>', style_views.style_embroidery_delete_view, name='style_embroidery_delete'),
    path('style/wash/delete/<int:id>', style_views.style_wash_delete_view, name='style_wash_delete'),
    path('style/test/delete/<int:id>', style_views.style_test_delete_view, name='style_test_delete'),
    path('style/cm/delete/<int:id>', style_views.style_cm_cost_delete_view, name='style_cm_delete'),
    path('style/commercial/delete/<int:id>', style_views.style_commercical_cost_delete_view, name='style_commercical_cost_delete'),




    #material_patterns
    path('material/preview/<int:id>/<str:link>', materials_views.materials_preview_view, name='merchant_materials_preview'),
    path('material/preview/<int:id>', materials_views.materials_preview_view, name='merchant_materials_preview'),
    path('global_fabric/create/<int:id>', fabric_views.global_fabric_create_view, name='merchant_global_fabric_create'),
    path('global_fabric/left_panel/create/', fabric_views.global_fabric_create_left_panel_view, name='merchant_global_fabric_create_left_panel'),
    path('global_fabric/left_panel/update/<int:id>', fabric_views.global_fabric_update_view_left_panel, name='merchant_global_fabric_update_left_panel'),

    path('global_fabric/update/<int:id>/<int:style_id>', fabric_views.global_fabric_update_view, name='merchant_global_fabric_update'),
    path('fabric_material/create/<int:id>', fabric_views.fabric_material_create_view, name='merchant_fabric_material_create'),
    path('fabric_material/update/<int:id>', fabric_views.fabric_material_update_view, name='merchant_fabric_material_update'),
    path('fabric_material/delete/<int:pk>', fabric_views.fabric_material_delete_view, name='merchant_fabric_material_delete'),
    path('fabric_material/details/<int:pk>', fabric_views.fabric_material_details_view, name='merchant_fabric_material_details'),
    path('global_accessory/create/<int:id>', accessory_views.global_accessory_create_view, name='merchant_global_accessory_create'),
    path('global_accessory/update/details/<int:id>', accessory_views.global_accessory_update_details_view, name='merchant_global_accessory_update_details'),
    path('global_accessory/update/details/base-unit-update/<int:id>', accessory_views.global_accessory_base_unit_update_view, name='global_accessory_base_unit_update'),
    path('global_accessory/update/details/unit-conversion-update/<int:id>/<int:pk>', accessory_views.accessory_unit_conversion_update_view, name='accessory_unit_conversion_update'),
    path('global_accessory/update/details/unit-conversion-create/<int:id>', accessory_views.accessory_unit_conversion_create_view, name='accessory_unit_conversion_create'),
    path('global_accessory/update/details/unit-conversion-delete/<int:id>/<int:pk>', accessory_views.accessory_unit_conversion_delete_view, name='accessory_unit_conversion_delete'),


    path('global_accessory/create/index/', accessory_views.global_accessory_create_and_index_view, name='merchant_global_accessory_create_index'),
    path('global_accessory/update/index/<int:id>', accessory_views.global_accessory_update_index_view, name='merchant_global_accessory_update_index'),

    path('global_accessory/update/<int:id>/<int:style_id>', accessory_views.global_accessory_update_view, name='merchant_global_accessory_update'),
    path('global_accessory/delete/<int:id>', accessory_views.global_accessory_delete_view, name='merchant_global_accessory_delete'),
    path('accessory_material/create/<int:id>', accessory_views.accessory_material_create_view, name='merchant_accessory_material_create'),
    path('accessory_material/unit_load', accessory_views.unit_load_ajax_view, name='merchant_accessory_material_unit_load'),
    path('accessory_material/update/<int:id>', accessory_views.accessory_material_update_view, name='merchant_accessory_material_update'),
    path('accessory_material/delete/<int:pk>', accessory_views.accessory_material_delete_view, name='merchant_accessory_material_delete'),
    path('accessory_material/details/<int:id>', accessory_views.accessory_material_details_view, name='merchant_accessory_material_details'),
    path('wash/create/<int:id>', wash_views.wash_create_view, name='merchant_wash_create'),
    path('wash/update/<int:id>', wash_views.wash_update_view, name='merchant_wash_update'),
    path('wash/delete/<int:id>', wash_views.wash_delete_view, name='merchant_wash_delete'),
    path('wash/details/<int:id>', wash_views.wash_details_view, name='merchant_wash_details'),
    path('embroidery/create/<int:id>', embroidery_views.embroidery_create_view, name='merchant_embroidery_create'),
    path('embroidery/update/<int:id>', embroidery_views.embroidery_update_view, name='merchant_embroidery_update'),
    path('embroidery/delete/<int:id>', embroidery_views.embroidery_delete_view, name='merchant_embroidery_delete'),
    path('embroidery/details/<int:id>', embroidery_views.embroidery_details_view, name='merchant_embroidery_details'),
    path('print/create/<int:id>', print_views.print_create_view, name='merchant_print_create'),
    path('print/update/<int:id>', print_views.print_update_view, name='merchant_print_update'),
    path('print/delete/<int:id>', print_views.print_delete_view, name='merchant_print_delete'),
    path('print/details/<int:id>', print_views.print_details_view, name='merchant_print_details'),

    #costing_patterns
    path('costing/dashboard/', costing_dashboard_views.costing_dashboard, name='merchant_costing_dashboard'),
    path('costing/dashboard/approval', costing_dashboard_views.costing_dashboard_approval_view, name='merchant_costing_dashboard_approval'),
    path('costing/dashboard/search', costing_dashboard_views.costing_dashboard_search_view, name='merchant_costing_dashboard_search'),
    path('costing/dashboard/approval/search', costing_dashboard_views.costing_dashboard_approval_search_view, name='merchant_costing_dashboard_approval_search'),
    path('costing/preview/<int:id>', costing_preview_views.costing_preview_before_approval, name='merchant_costing_preview_before_approval'),
    path('costing/preview/approval/<int:id>', costing_preview_views.costing_preview_approval, name='merchant_costing_preview_approval'),
    path('costing/preview/fabric_details/<int:id>', costing_preview_views.costing_preview_fabric_details_view, name='merchant_costing_preview_fabric_details'),
    path('costing/preview/fabric_delete/<int:id>', costing_preview_views.costing_preview_fabric_delete_view, name='merchant_costing_preview_fabric_delete'),
    path('costing/preview/accessory_delete/<int:id>', costing_preview_views.costing_preview_accessory_delete_view, name='merchant_costing_preview_accessory_delete'),
    path('costing/preview/wash_cost_update/<int:id>', costing_preview_views.costing_preview_wash_cost_update_view, name='merchant_costing_preview_wash_cost_update'),
    path('costing/preview/wash_cost_delete/<int:id>', costing_preview_views.costing_preview_wash_cost_delete_view, name='merchant_costing_preview_wash_cost_delete'),
    path('costing/preview/embroidery_cost_update/<int:id>', costing_preview_views.costing_preview_embroidery_cost_update_view, name='merchant_costing_preview_embroidery_cost_update'),
    path('costing/preview/embroidery_cost_delete/<int:id>', costing_preview_views.costing_preview_embroidery_cost_delete_view, name='merchant_costing_preview_embroidery_cost_delete'),
    path('costing/preview/print_cost_update/<int:id>', costing_preview_views.costing_preview_print_cost_update_view, name='merchant_costing_preview_print_cost_update'),
    path('costing/preview/print_cost_delete/<int:id>', costing_preview_views.costing_preview_print_cost_delete_view, name='merchant_costing_preview_print_cost_delete'),
    path('costing/preview/material_test_cost_update/<int:id>', costing_preview_views.costing_preview_material_test_cost_update_view, name='merchant_costing_preview_material_test_cost_update'),
    path('costing/preview/material_test_cost_delete/<int:id>', costing_preview_views.costing_preview_material_test_cost_delete_view, name='merchant_costing_preview_material_test_cost_delete'),
    path('costing/preview/cm_cost_update/<int:id>', costing_preview_views.costing_preview_cm_cost_update_view, name='merchant_costing_preview_cm_cost_update'),
    path('costing/preview/cm_cost_delete/<int:id>', costing_preview_views.costing_preview_cm_cost_delete_view, name='merchant_costing_preview_cm_cost_delete'),
    path('costing/preview/commercial_update/<int:id>', costing_preview_views.costing_preview_commercial_cost_update_view, name='merchant_costing_preview_commercial_cost_update'),
    path('costing/preview/commercial_delete/<int:id>', costing_preview_views.costing_preview_commercial_cost_delete_view, name='merchant_costing_preview_commercial_cost_delete')
]


order_specification_patterns = [
    path('purchase_order/index', purchase_order_views.purchase_order_index_views, name='merchant_purchase_order_index'),
    path('purchase_order/create', purchase_order_views.purchase_order_create_views, name='merchant_purchase_order_create'),
    path('purchase_order/search', purchase_order_views.purchase_order_search_views, name='merchant_purchase_order_search'),
    path('purchase_order/update/<int:id>/<int:pk>', purchase_order_views.purchase_order_update_views, name='merchant_purchase_order_update'),
    path('purchase_order/details/<int:id>', purchase_order_views.purchase_order_details_view, name='merchant_purchase_order_details'),
    path('purchase_order/delete/<int:id>/<int:pk>', purchase_order_views.purchase_order_delete_view, name='merchant_purchase_order_delete'),
    path('purchase_order/lot_create/<int:pk>', purchase_order_views.update_page_lot_create_views, name='lot-create'),
    path('purchase_order/file-delete/<int:id>/<int:lot_id>/<int:po_id>', purchase_order_views.po_file_delete_view, name='po-file-delete'),
    path('purchase_order/file-create/<int:lot_id>/<int:po_id>', purchase_order_views.po_file_create_view, name='po-file-create'),

    path('lot-division/create/', purchase_order_views.lot_division_create_view, name='lot_division_create'),
]
budget_patterns = [
    path('index/', budget_views.budget_index_views, name='merchant_budget_index'),
    path('report/', budget_views.budget_index_report_views, name='merchant_budget_index_report'),

    path('details/report/', budget_views.budget_details_costing_report_index_views, name='merchant_budget_details_index_report'),

    path('delete/<int:pk>', budget_views.budgetNames_delete_view, name='merchant_budget_delete'),
    path('update/<int:pk>', budget_views.budget_update_views, name='merchant_budget_update'),
    path('po/delete/<int:pk>/<int:id>', budget_views.budget_po_delete_views, name='merchant_budget_po_delete'),
    path('po/create/<int:pk>', budget_views.budget_po_create_views, name='merchant_budget_po_create'),

    path('search/', budget_views.budget_search_views, name='merchant_budget_search'),
    path('create/', budget_views.budget_create_views, name='merchant_budget_create'),
    path('purchase_order/load', budget_views.purchase_order_load_views, name='merchant_purchase_order_load'),
    path('budget-style/load', budget_views.mode_of_price_load_views, name='price_mode_budget_style_load'),

    path('preview/<int:id>', budget_views.budget_preview_view, name='merchant_budget_preview'),
    path('details/<int:id>', budget_views.budget_details_view, name='merchant_budget_details'),
    path('budget/change/<int:pk>', budget_views.budget_change_log_views, name='merchant_budget_change_details'),
    path('fabric/update/<int:pk>/<int:id>', budget_views.fabric_budget_update_views, name='merchant_budget_fabric_update'),
    path('accessory/update/<int:pk>/<int:id>', budget_views.accessory_budget_update_views, name='merchant_budget_accessory_update'),
    path('wash/update/<int:pk>/<int:id>', budget_views.update_consolidated_wash_budget, name='merchant_budget_wash_update'),
    path('approvals/', budget_views.budget_approvals_view, name='merchant_budget_approvals'),
    path('management/approvals/<str:job>', budget_views.management_budget_approvals_view, name='merchant_budget_management_approvals'),

    path('style/document/<int:pk>', budget_views.budget_wise_all_style_document_views, name='merchant_budget_style_document'),
    path('approvals/search/', budget_views.budget_approvals_search_views, name='merchant_budget_approvals_search'),
    path('approvals/index/search/', budget_views.budget_approvals_index_search_views, name='merchant_budget_approvals_search_index'),
    path('approvals/details/<int:id>', budget_views.budget_approvals_details_view, name='merchant_budget_approvals_details'),
    path('management/approvals/details/<int:id>', budget_views.budget_management_approvals_details_view, name='merchant_budget_management_approvals_details'),
   


    path('style_wise_preview/<int:budget_id>/<int:style_id>', budget_views.style_wise_budget_costing_view, name='merchant_budget_style_wise_preview'),
    path('style_wise_preview/accessory/material_costing/delete<int:budget_id>/<int:material_id>', budget_views.accessories_material_costiing_delete_view, name='merchant_budget_accessories_material_costiing_delete_view'),
    path('style_wise_preview/accessory_budget/delete/<int:id>', budget_views.budget_accessories_delete_view, name='merchant_budget_accessories_delete'),
    path('style_wise_preview/fabric/material_costing/delete/<int:budget_id>/<int:material_id>', budget_views.fabric_material_costiing_delete_view, name='merchant_budget_fabric_material_costiing_delete_view'),
    path('style_wise_preview/fabric_budget/delete/<int:id>', budget_views.budget_fabrics_delete_view, name='merchant_budget_fabric_delete'),
    path('fabric_material_costing/create/<int:id>/<int:budget_id>', budget_views.fabric_material_costing_create_view, name='merchant_budget_fabric_material_create'),
    path('global_fabric/create/<int:id>/<int:budget_id>', budget_views.fabric_add_create_budget_view, name='merchant_budget_global_fabric_create'),
    path('accessory_material_costing/create/<int:id>/<int:budget_id>', budget_views.accessory_material_costiing_create_view, name='merchant_budget_accessory_material_create'),
    path('global_accessory/create/<int:id>/<int:budget_id>', budget_views.accessory_add_create_budget_view, name='merchant_budget_global_accessory_create'),

    path('item_merging/accessory/index/<int:budget_id>', item_merging_views.merging_budget_materials_index, name='merchant_budget_accessory_merging'),
    path('item_merging/accessory/update/<int:id>', item_merging_views.accessory_description_update_view, name='merchant_budget_accessory_merging_update'),
    path('item_merging/accessory/delete/<int:id>', item_merging_views.unmerged_acessory_delete_view, name='merchant_budget_accessory_unmerged_item_delete'),
    path('item_merging/accessory/merging_unmerged_accessories/<int:budget_id>', item_merging_views.merge_all_remaining_items_accessory, name='merchant_budget_accessory_remaining_unmerged_item_merging'),
    path('item_merging/accessory/showing_all_merged_accessories/<int:budget_id>', item_merging_views.show_all_merged_accessories, name='merchant_budget_show_all_merged_accessories'),
    path('item_merging/accessory/base_accessory_delete/<int:id>', item_merging_views.base_acessory_delete_view, name='merchant_budget_base_accessory_delete'),
    path('item_merging/accessory/merged_accessory_delete/<int:id>', item_merging_views.merged_accessories_delete_view, name='merchant_budget_merged_accessory_delete'),

    path('item_merging/fabrics/index/<int:budget_id>', item_merging_views.merging_budget_fabrics_materials_index, name='merchant_budget_fabric_merging'),
    path('item_merging/fabrics/merging_remaining_fabrics/<int:budget_id>', item_merging_views.merge_all_remaining_items_fabrics, name='merchant_budget_merging_remaining_fabrics'),
    path('item_merging/fabrics/base_fabric_delete/<int:id>', item_merging_views.base_fabric_delete_view, name='merchant_budget_base_fabric_delete'),
    path('item_merging/fabrics/show_all_merged_fabrics/<int:budget_id>', item_merging_views.show_all_merged_fabrics, name='merchant_budget_show_all_merged_fabrics'),
    path('item_merging/fabrics/merged_fabric_delete/<int:id>', item_merging_views.merged_fabrics_delete_view, name='merchant_budget_merged_fabric_delete'),

    path('item_merging/wash/index/<int:budget_id>', item_merging_views.merging_budget_wash_materials_index, name='merchant_budget_wash_merging'),
    path('item_merging/wash/merging_remaining_wash/<int:budget_id>', item_merging_views.merge_all_remaining_items_wash, name='merchant_budget_merging_remaining_wash'),
    path('item_merging/wash/base_wash_delete/<int:id>/<int:budget_id>', item_merging_views.base_wash_delete_view, name='merchant_budget_base_wash_delete'),
    path('item_merging/wash/show_all_merged_wash/<int:budget_id>', item_merging_views.show_all_merged_washes, name='merchant_budget_show_all_merged_wash'),
    path('item_merging/wash/merged_wash_delete/<int:id>/<int:budget_id>', item_merging_views.merged_washes_delete_view, name='merchant_budget_merged_wash_delete'),

    path('item_merging/embroidery/index/<int:budget_id>', item_merging_views.merging_budget_embroidery_materials_index, name='merchant_budget_embroidery_merging'),
    path('item_merging/embroidery/merging_remaining_embroidery/<int:budget_id>', item_merging_views.merge_all_remaining_items_embroidery, name='merchant_budget_merging_remaining_embroidery'),
    path('item_merging/embroidery/base_embroidery_delete/<int:id>/<int:budget_id>', item_merging_views.base_embroidery_delete_view, name='merchant_budget_base_embroidery_delete'),
    path('item_merging/embroidery/show_all_merged_embroidery/<int:budget_id>', item_merging_views.show_all_merged_embroidery, name='merchant_budget_show_all_merged_embroidery'),
    path('item_merging/embroidery/merged_embroidery_delete/<int:id>/<int:budget_id>', item_merging_views.merged_embroidery_delete_view, name='merchant_budget_merged_embroidery_delete'),

    path('item_merging/cm/index/<int:budget_id>', item_merging_views.merging_budget_cm_materials_index, name='merchant_budget_cm_merging'),
    path('item_merging/cm/merging_remaining_cm/<int:budget_id>', item_merging_views.merge_all_remaining_items_cm, name='merchant_budget_merging_remaining_cm'),
    path('item_merging/cm/base_cm_delete/<int:id>/<int:budget_id>', item_merging_views.base_cm_delete_view, name='merchant_budget_base_cm_delete'),
    path('item_merging/cm/show_all_merged_cm/<int:budget_id>', item_merging_views.show_all_merged_cm, name='merchant_budget_show_all_merged_cm'),
    path('item_merging/cm/merged_cm_delete/<int:id>/<int:budget_id>', item_merging_views.merged_cm_delete_view, name='merchant_budget_merged_cm_delete'),

    path('item_merging/commercial/index/<int:budget_id>', item_merging_views.merging_budget_commercial_index, name='merchant_budget_commercial_merging'),
    path('item_merging/commercial/merging_remaining_commercial/<int:budget_id>', item_merging_views.merge_all_remaining_items_commercial, name='merchant_budget_merging_remaining_commercial'),
    path('item_merging/commercial/base_commercial_delete/<int:id>/<int:budget_id>', item_merging_views.base_commercial_delete_view, name='merchant_budget_base_commercial_delete'),
    path('item_merging/commercial/show_all_merged_commercial/<int:budget_id>', item_merging_views.show_all_merged_commercial, name='merchant_budget_show_all_merged_commercial'),
    path('item_merging/commercial/merged_commercial_delete/<int:id>/<int:budget_id>', item_merging_views.merged_comercial_delete_view, name='merchant_budget_merged_commercial_delete'),



    path('item_merging/print/index/<int:budget_id>', item_merging_views.merging_budget_print_materials_index, name='merchant_budget_print_merging'),
    path('item_merging/print/merging_remaining_print/<int:budget_id>', item_merging_views.merge_all_remaining_items_print, name='merchant_budget_merging_remaining_print'),
    path('item_merging/print/base_print_delete/<int:id>/<int:budget_id>', item_merging_views.base_print_delete_view, name='merchant_budget_base_print_delete'),
    path('item_merging/print/show_all_merged_print/<int:budget_id>', item_merging_views.show_all_merged_print, name='merchant_budget_show_all_merged_print'),
    path('item_merging/print/merged_print_delete/<int:id>/<int:budget_id>', item_merging_views.merged_print_delete_view, name='merchant_budget_merged_print_delete'),

    path('item_merging/material_test/index/<int:budget_id>', item_merging_views.merging_budget_test_materials_index, name='merchant_budget_material_test_merging'),
    path('item_merging/material_test/merging_remaining_material_test/<int:budget_id>', item_merging_views.merge_all_remaining_items_test, name='merchant_budget_merging_remaining_material_test'),
    path('item_merging/material_test/base_material_test_delete/<int:id>/<int:budget_id>', item_merging_views.base_test_delete_view, name='merchant_budget_base_material_test_delete'),
    path('item_merging/material_test/show_all_merged_material_test/<int:budget_id>', item_merging_views.show_all_merged_test, name='merchant_budget_show_all_merged_material_test'),
    path('item_merging/material_test/merged_material_test_delete/<int:id>/<int:budget_id>', item_merging_views.merged_test_delete_view, name='merchant_budget_merged_material_test_delete'),

    path('fabric-unit-conversion/', consolidated_item_views.ajax_fabric_unit_conversion, name='ajax-fabric-unit-conversion'),
    path('fabric-modal-load/', consolidated_item_views.ajax_fabric_modal_info_load, name='ajax-fabric-modal-load'),
    path('accessory-unit-conversion/', consolidated_item_views.ajax_accessory_unit_conversion, name='ajax-accessory-unit-conversion'),
    path('fabric-consumption-modal-load/', consolidated_item_views.ajax_fabric_consumption_modal_info_load, name='ajax-fabric-consumption-modal-load'),
    path('accessories-modal-load/', consolidated_item_views.ajax_accessories_modal_info_load, name='ajax-accessories-modal-load'),
    path('accessories-consumption-modal-load/', consolidated_item_views.ajax_accessories_consumption_modal_info_load, name='ajax-accessories-consumption-modal-load'),

    path('consolidated-budget/index/<int:budget_id>/', consolidated_item_views.consolidated_budget, name='consolidated_budget'),
    path('consolidated-budget/report/index/<int:budget_id>/', consolidated_item_views.consolidated_budget_report, name='consolidated_budget_report'),
    path('consolidated-budget-details/report/index/<int:budget_id>/', consolidated_item_views.details_costing_budget_report, name='consolidated_budget_report_details'),

    path('consolidated-budget/fabric/delete/<int:fabric_id>/', consolidated_item_views.consolidated_fabric_budgets_delete_view, name='consolidated_fabric_budget_delete'),
    path('consolidated-budget/delete/accessories/<int:accessories_id>/', consolidated_item_views.consolidated_accessories_budgets_delete_view, name='consolidated_accessories_budget_delete'),
    path('consolidated-budget/delete/cm/<int:cm_id>/<int:budget_id>/', consolidated_item_views.consolidated_cm_budgets_delete_view, name='consolidated_cm_budget_delete'),
    path('consolidated/budget/delete/cm/<int:cm_id>/<int:budget_id>/', consolidated_item_views.consolidated_cm_budget_delete_view, name='consolidated_cm_budget_delete_budget'),
    path('consolidated-budget/delete/wash/<int:wash_id>/<int:budget_id>', consolidated_item_views.consolidated_wash_budget_delete_view, name='consolidated_wash_budget_delete'),

    path('consolidated-budget/index/fabrics/<int:budget_id>/', consolidated_item_views.consolidated_budget_fabrics, name='consolidated_budget_fabrics'),
    path('consolidated-budget/delete/individual/fabric/<int:fabric_id>/<int:budget_id>', consolidated_item_views.consolidated_fabric_budget_delete_individual, name='consolidated_fabric_budget_delete_individual'),

    path('consolidated-budget/delete/accessories/individual<int:accessories_id>/<int:budget_id>', consolidated_item_views.consolidated_accessories_budget_delete_individual, name='consolidated_accessories_budget_delete_individual'),
    path('consolidated-budget/index/accessories/<int:budget_id>/', consolidated_item_views.consolidated_budget_accessories, name='consolidated_budget_accessories'),

    path('consolidated-budget/index/wash/<int:budget_id>/', consolidated_item_views.consolidated_budget_wash, name='consolidated_budget_wash'),
    path('consolidated-budget/delete/wash/individual/<int:wash_id>/<int:budget_id>', consolidated_item_views.consolidated_wash_budget_delete_individual, name='consolidated_wash_budget_delete_individual'),

    path('consolidated-budget/index/cm/<int:budget_id>/', consolidated_item_views.consolidated_budget_cm, name='consolidated_budget_cm'),
    path('consolidated-budget/delete/cm/individual/<int:cm_id>/<int:budget_id>/', consolidated_item_views.consolidated_cm_budget_delete_individual, name='consolidated_cm_budget_delete_individual'),


    path('consolidated-budget/index/commercial/<int:budget_id>/', consolidated_item_views.consolidated_budget_commercial, name='consolidated_budget_commercial'),
    path('consolidated-budget/delete/commercial/individual/<int:commercial_id>/<int:budget_id>', consolidated_item_views.consolidated_commercial_budget_delete_individual, name='consolidated_commercial_budget_delete_individual'),
    path('consolidated-budget/index/embroidery/<int:budget_id>/', consolidated_item_views.consolidated_budget_embroidery, name='consolidated_budget_embroidery'),
    path('consolidated-budget/delete/embroidery/individual/<int:embroidery_id>/<int:budget_id>', consolidated_item_views.consolidated_embroidery_budget_delete_individual, name='consolidated_embroidery_budget_delete_individual'),
    path('consolidated-budget/index/print/<int:budget_id>/', consolidated_item_views.consolidated_budget_print, name='consolidated_budget_print'),
    path('consolidated-budget/delete/print/individual/<int:print_id>/<int:budget_id>', consolidated_item_views.consolidated_print_budget_delete_individual, name='consolidated_print_budget_delete_individual'),
    path('budget/dependency-list/<int:budget_id>/', consolidated_item_views.budget_dependancy_check, name='budget_dependancy_check'),
    path('budget/consolidated/commercial/<int:budget_id>/', consolidated_item_views.commercial_budget, name='commercial_budget'),
    path('budget/consolidated/commercial/delete/<int:budget_id>/<int:id>', consolidated_item_views.commercial_budget_delete, name='commercial_budget_delete'),
    path('budget/consolidated/commercial/update/<int:budget_id>/<int:id>', consolidated_item_views.commercial_budget_update, name='commercial_budget_update'),
    path('budget/consolidated/test/delete/<int:budget_id>/<int:id>', consolidated_item_views.consolidated_test_budget_delete, name='consolidated_test_budget_delete'),


    #cmptw

    path('budget/cmptw-budgeting/<int:id>/', budget_views.cmptw_budgeting_home_view, name='budget_cmptw'),
    path('budget/cmptw-consolidated-budgeting/<int:id>', budget_views.cmptw_consolidated_budget, name='budget_cmptw_consolidated'),
    path('budget/cmptw-consolidated-price-delete/<int:pk>/<int:budget_id>', budget_views.cmptw_price_delete, name='cmptw_price_delete'),
    path('budget/cmptw-cm-delete/<int:budget_id>/<int:id>', budget_views.cmptw_cm_delete, name='budget_cmptw_cm_delete'),
    path('budget/cmptw-material-delete/<int:budget_id>/<int:id>', budget_views.cmptw_material_delete, name='cmptw_material_delete'),

    path('budget/cmptw-detail-budget-preview/<int:id>/', budget_views.cmptw_detail_material_preview, name='cmptw-detail-budget-preview'),
    path('budget/cmptw-budget-fabric-create/<int:id>/', budget_views.cmptw_fabric_create_view, name='cmptw-budget-fabric-create'),
    path('budget/cmptw-budget-accessories-create/<int:id>/', budget_views.cmptw_accessories_create_view, name='cmptw-budget-accessories-create'),
    path('budget/cmptw-budget-embroidery-create/<int:id>/', budget_views.cmptw_embroidery_create_view, name='cmptw-budget-embroidery-create'),
    path('budget/cmptw-budget-wash-create/<int:id>/', budget_views.cmptw_wash_create_view, name='cmptw-budget-wash-create'),
    path('budget/cmptw-budget-print-create/<int:id>/', budget_views.cmptw_print_create_view, name='cmptw-budget-print-create'),
    path('budget/cmptw-budget-test-create/<int:id>/', budget_views.cmptw_test_create_view, name='cmptw-budget-test-create'),
    # path('budget/cmptw-budget-preview-view/<int:id>/', budget_views.cmptw_budget_preview_view, name='cmptw-budget-preview-view'),
    path('budget/cmptw-budget-material-fabric-delete/<int:pk>/<int:id>/', budget_views.CMPTW_material_fabric_delete, name='cmptw_budget_material_fabric_delete'),
    path('budget/cmptw-budget-material-accessory-delete/<int:pk>/<int:id>/', budget_views.CMPTW_material_accessory_delete, name='cmptw_budget_material_accessory_delete'),
    path('budget/cmptw-budget-material-wash-delete/<int:pk>/<int:id>/', budget_views.CMPTW_material_wash_delete, name='cmptw_budget_material_wash_delete'),
    path('budget/cmptw-budget-material-print-delete/<int:pk>/<int:id>/', budget_views.CMPTW_material_print_delete, name='cmptw_budget_material_print_delete'),
    path('budget/cmptw-budget-material-embroidery-delete/<int:pk>/<int:id>/', budget_views.CMPTW_material_embroidery_delete, name='cmptw_budget_material_embroidery_delete'),
    path('budget/cmptw-budget-material-test-delete/<int:pk>/<int:id>/', budget_views.CMPTW_consolidated_base_test_delete, name='cmptw_budget_material_test_delete'),


    path('consolidated-budget/final/report/index/<int:budget_id>/<int:approvals>', consolidated_item_views.consolidated_budget_final_report, name='consolidated_budget_report_final_approval'),

    # STYLE ALIAS
    path('budget-style-alias-create/<int:pk>/', budget_views.budget_style_alias_create_view, name='budget_style_alias_create'),
    path('budget-style-alias-index/<int:pk>/', budget_views.budget_style_alias_index_view, name='budget_style_alias_index'),
    path('budget-style-alias-update/<int:pk>/<int:budget_id>/', budget_views.budget_style_alias_update_view, name='budget_style_alias_update'),
    path('budget-style-alias-delete/<int:pk>/<int:budget_id>/', budget_views.budget_style_alias_delete_view, name='budget_style_alias_delete'),
    path('budget-style-alias-search/<int:pk>/', budget_views.budget_style_alias_search_view, name='budget_style_alias_search'),

    # PO
    path('budget/po-index/<int:pk>/', budget_views.budget_pos_index_view, name='budget_pos_index_url'),
    path('budget/po-create/<int:pk>/', budget_views.budget_pos_create_view, name='budget_pos_create_url'),
    path('budget/po-details/<int:pk>/<int:budget_id>/', budget_views.budget_pos_details_view, name='budget_pos_details_url'),
    path('budget/po-update/<int:pk>/<int:lot_id>/<int:budget_id>/', budget_views.budget_pos_update_view, name='budget_pos_update_url'),
    path('budget/po-delete/<int:pk>/<int:lot_id>/<int:budget_id>/', budget_views.budget_pos_delete_view, name='budget_pos_delete_url'),
    path('budget/po/add-file/<int:lot_id>/<int:pk>/<int:budget_id>/', budget_views.budget_pos_add_file_view, name='budget_pos_add_file_url'),
    path('budget/po/delete-file/<int:file_id>/<int:lot_id>/<int:pk>/<int:budget_id>/', budget_views.budget_pos_delete_file_view, name='budget_pos_delete_file_url'),
    path('budget/po/lot-create/<int:pk>/<int:budget_id>/', budget_views.budget_pos_lot_create_view, name='budget_pos_lot_create_url'),
    path('budget/po/lot-division/<int:pk>/', budget_views.budget_pos_lot_division_view, name='budget_pos_lot_division_url'),
    path('budget/po/search/<int:pk>/', budget_views.budget_pos_search_views, name='budget_pos_search'),
    path('budget/new/details/<int:id>/', new_budget_views.new_budget_details_view, name='new_budget_view'),
    path('budget/accessory/add/<int:budget_id>/', new_budget_views.merchant_budget_accessory_create, name='merchant_budget_accessory_create'),
    # path('ajax/get-accessory-details/', new_budget_views.get_accessory_details, name='get_accessory_details'),
    path('accessory/delete/<int:pk>/<int:id>/',new_budget_views.accessory_budget_delete_view, name='accessory_budget_delete'),
    # path('get-accessory-unit/', new_budget_views.get_accessory_unit, name='get_accessory_unit'),
    # path('get-accessory-unit/converted/', new_budget_views.get_accessory_unit_converted, name='get_accessory_unit_converted'),
    path('get-accessory-unit/converted_combined/', new_budget_views.get_accessory_combined, name='get_accessory_combined'),
    path('budget/fabric/add/<int:budget_id>/', new_budget_views.merchant_budget_fabric_create, name='merchant_budget_fabric_create'),
    path('ajax/fabric/unit_load/', new_budget_views.get_fabric_unit, name='get_fabric_unit'),
    path('fabric/delete/<int:pk>/<int:budget_id>/', new_budget_views.delete_fabric_budget_view, name='delete_fabric_budget'),
    path('budget/<int:budget_id>/create_wash/', new_budget_views.create_wash_budget, name='create_wash_budget'),
    path('wash-budget/delete/<int:pk>/<int:id>/', new_budget_views.wash_budget_delete_view, name='wash_budget_delete_view'),
    path('embroidery/create/<int:budget_id>/', new_budget_views.create_embroidery_budget, name='create_embroidery_budget'),
    path('embroidery-budget/delete/<int:pk>/<int:id>/', new_budget_views.embroidery_budget_delete_view, name='embroidery_budget_delete_view'),
    path('add-print-budget/<int:id>/', new_budget_views.add_print_budget_view, name='add_print_budget_view'),
    path('print-budget/delete/<int:pk>/<int:budget_id>/', new_budget_views.print_budget_delete_view, name='print_budget_delete'),
    path('print-budget/delete/<int:pk>/<int:budget_id>/', new_budget_views.print_budget_delete_view, name='print_budget_delete'),
    path('budget/<int:budget_id>/test-budget/create/',new_budget_views.create_test_budget, name='create_test_budget'),
    path('budget/test-budget/delete/<int:id>/<int:budget_id>/', new_budget_views.consolidated_test_budget_delete, name='consolidated_test_budget_delete'),
    path('get-wash-combined/', new_budget_views.get_wash_combined, name='get_wash_combined'),
    path('ajax/get-embroidery-combined/', new_budget_views.get_embroidery_combined, name='get_embroidery_combined'),
    path('get-print-combined/', new_budget_views.get_print_combined, name='get_print_combined'),
    path('get-test-combined/', new_budget_views.get_test_combined, name='get_test_combined'),
    path('budget/<int:pk>/fabric/update/<int:id>/',new_budget_views.new_fabric_budget_update_views,name='new_fabric_budget_update_views'),
    path('budget/accessory/update/<int:pk>/<int:id>', new_budget_views.new_accessory_budget_update_views, name='new_merchant_budget_accessory_update'),
    path('budget/wash/update/<int:pk>/<int:id>', new_budget_views.new_update_consolidated_wash_budget, name='new_merchant_budget_wash_update'),
    path('budget/embroidery/update/<int:pk>/<int:id>', new_budget_views.new_embroidery_consolidated_budget_update_views, name='new_merchant_budget_embroidery_update'),
    path('budget/print/update/<int:pk>/<int:id>', new_budget_views.new_print_consolidated_budget_update_views, name='new_merchant_budget_print_update'),
    path('budget/test/update/<int:pk>/<int:id>', new_budget_views.new_test_consolidated_budget_update_views, name='new_merchant_budget_test_update'),
    path('budget/consumption/revised/<int:pk>/', new_budget_views.consumption_budget_revised, name='new_merchant_consumption_budget_revised'),
    path("fabric-budget/update/", new_budget_views.fabric_budget_negotiated_consumption_update, name="fabric_budget_negotiated_consumption_update"),
    path('accessory-budget/update/', new_budget_views.accessory_budget_negotiated_consumption_update, name='accessory_budget_update'),
    path('ajax/budget_summery_table_load/<int:id>/', new_budget_views.ajax_new_budget_summery_table_load, name='ajax_budget_summary_load'),
    path('load-grand-fabric-cost/<int:budget_id>/', new_budget_views.load_grand_fabric_cost, name='load_grand_fabric_cost'),
    path('load-grand-accessory-cost/<int:budget_id>/', new_budget_views.load_grand_accessory_cost, name='load_grand_accessory_cost'),
    path('load-grand-wash-cost/<int:budget_id>/', new_budget_views.load_grand_wash_cost, name='load_grand_wash_cost'),
    path('load-grand-embroidery-cost/<int:budget_id>/', new_budget_views.load_grand_embroidery_cost, name='load_grand_embroidery_cost'),
    path('load-grand-print-cost/<int:budget_id>/', new_budget_views.load_grand_print_cost, name='load_grand_print_cost'),
]
procurement_patterns = [
    path('create/', procurement_views.procurement_create_views, name='booking'),
    path('load-fabric/', procurement_views.procurement_fabric_load, name='fabric-load'),
    path('load-accessory/', procurement_views.procurement_accessory_load, name='accessory-load'),
    path('load-wash/', procurement_views.procurement_wash_load, name='wash-load'),
    path('load-print/', procurement_views.procurement_print_load, name='print-load'),
    path('load-embroidery/', procurement_views.procurement_embroidery_load, name='embroidery-load'),
#     path('load-cost_per_unit/', procurement_views.cost_per_unit_load, name='cost_per_unit_load'),
    path('booking/<int:pk>', procurement_views.item_wise_procurement_create_views, name='booking-index'),
    path('fabric-booking/<int:pk>', procurement_views.fabric_procurement_specification_create_views, name='fabric-specification'),
    path('accessory-booking/<int:pk>', procurement_views.accessory_procurement_specification_create_views, name='accessory-specification'),
    path('wash-booking/<int:pk>', procurement_views.wash_procurement_specification_create_views, name='wash-specification'),
    path('print-booking/<int:pk>', procurement_views.print_procurement_specification_create_views, name='print-specification'),
    path('embroidery-booking/<int:pk>', procurement_views.embroidery_procurement_specification_create_views, name='embroidery-specification'),
    path('fabric-booking/delete/<int:pk>/<int:id>', procurement_views.fabric_booking_specification_delete, name='fabric-specification-delete'),
    path('accessory-booking/delete/<int:pk>/<int:id>', procurement_views.accessory_booking_specification_delete, name='accessory-specification-delete'),
    path('booking-index/', procurement_views.booking_index_views, name='procurement-index'),
    path('booking/invoice/<int:pk>', procurement_views.generate_booking_sheet_views, name='booking_invoice'),
#     path('booking/delete/<int:pk>', procurement_views.bokking_delete_views, name='booking_sheet_delete'),
#     path('load-procurement-history/', procurement_views.procurement_history_load, name='procurement_history_load'),

    path('load-procurement-supplier/', procurement_views.ajax_supplier_load, name='ajax_supplier_load'),
    path('booking-po-create/<int:booking_id>', procurement_views.booking_po_create, name='booking_po_create'),
    path('booking-po-delete/<int:id>/<int:booking_id>', procurement_views.booking_po_delete, name='booking_po_delete'),
    path('booking-delete/<int:id>', procurement_views.booking_delete_view, name='booking_delete'),


#     path('procurement-index/', procurement_views.procurement_index_view, name='procurement_index'),
]

quotation_patterns=[
    path('create/',quotations_views.quotation_create_views,name='quotation-create'),
    path('index/',quotations_views.quotation_create_index,name='quotation-index'),
    path('index/quotations/<int:pk>',quotations_views.quotation_index,name='quotation-index-font'),
    path('index/quotations/<int:id>/<int:pk>/',quotations_views.style_quotation_index,name='quotation-style-wise-preview'),

    path('index/quotations/style/update/<int:quotation_id>/<int:style_id>',quotations_views.style_quotation_style_update_view,name='style_quotation_style_update_view'),

    path('index/quotations/fabric/update/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_fabric_update,name='quotation-style-fabric-update'),

    path('index/quotations/fabric/create/<int:quotation_id>/<int:style_id>/',quotations_views.style_quotation_fabric_create,name='quotation-style-fabric-cteate'),
    path('index/quotations/fabric/details/<int:id>/',quotations_views.style_quotation_preview_fabric_details_view,name='quotation-style-fabric-details'),
    path('index/quotations/fabric/delete/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_fabric_delete_view,name='quotation-style-fabric-delete'),
    path('index/quotations/accessory/update/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_accessory_update,name='quotation-style-accessory-update'),
    path('index/quotations/accessory/create/<int:quotation_id>/<int:style_id>/',quotations_views.style_quotation_accessory_create,name='quotation-style-accessory-create'),
    path('index/quotations/wash/update/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_wash_update,name='quotation-style-wash-update'),
    path('index/quotations/wash/delete/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_wash_delete_view,name='quotation-style-wash-delete'),

    path('index/quotations/wash/create/<int:quotation_id>/<int:style_id>/',quotations_views.style_quotation_wash_create,name='quotation-style-wash-create'),

    path('index/quotations/embroidery/update/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_embroidery_update,name='quotation-style-embroidery-update'),

    path('index/quotations/print/create/<int:quotation_id>/<int:style_id>/',quotations_views.style_quotation_print_create,name='quotation-style-print-create'),
    path('index/quotations/print/update/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_print_update,name='quotation-style-print-update'),
    path('index/quotations/print/delete/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_print_delete_view,name='quotation-style-print-delete'),

    path('index/quotations/cm/create/<int:quotation_id>/<int:style_id>/',quotations_views.style_quotation_cm_create,name='quotation-style-cm-create'),
    path('index/quotations/embroidery/create/<int:quotation_id>/<int:style_id>/',quotations_views.style_quotation_embroidery_create,name='quotation-style-embroidery-create'),
    path('index/quotations/embroidery/delete/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_embroidery_delete_view,name='quotation-style-embroidery-delete'),

    path('index/quotations/cm/update/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_cm_update,name='quotation-style-cm-update'),
    path('index/quotations/cm/delete/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_cm_delete_view,name='quotation-style-cm-delete'),

    path('index/quotations/commercial/create/<int:quotation_id>/<int:style_id>/',quotations_views.style_quotation_CommercialAndOtherCost_create,name='quotation-style-commercial-create'),
    path('index/quotations/commercial/update/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_CommercialAndOtherCost_update,name='quotation-style-commercial-update'),
    path('index/quotations/commercial/delete/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_commercial_delete_view,name='quotation-style-commercial-delete'),

    path('index/quotations/material-test/update/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views. style_quotation_test_cost_update,name='quotation-style-material-test-update'),
    path('index/quotations/material-test/create/<int:quotation_id>/<int:style_id>/',quotations_views. style_quotation_test_cost_create,name='quotation-style-material-test-create'),
    path('index/quotations/material-test/delete/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_test_delete_view,name='quotation-style-material-test-delete'),



    path('index/quotations/accessory/details/<int:id>/',quotations_views.style_quotation_preview_accessory_details_view,name='quotation_accessory_details'),
    path('index/quotations/accessory/delete/<int:quotation_id>/<int:style_id>/<int:id>/',quotations_views.style_quotation_accessory_delete_view,name='quotation-style-accessory-delete'),

    path('index/quotations/accessory/ajax-unit-load',quotations_views.ajax_accessory_unit_load,name='ajax_quotation_accessory_unit_load'),
    path('index/quotations/close-quotation/<int:id>',quotations_views.close_quotation,name='generate_close_quotation'),

    path('index/quotations/costing-adjustment/<int:id>',quotations_views.costing_adjustment_index,name='costing_adjustment_index'),

    path('index/quotations/costing-adjustment/<int:id>/<int:pk>/',quotations_views.costing_adjustment_details,name='quotation-costing-adjustment-style-wise-preview'),
    path('index/quotations/costing-adjustment/approvals/',quotations_views.costing_adjustment_approval,name='quotation-adjustment-approval-index'),
    path('index/quotations/costing-adjustment/approval-preview/<int:id>',quotations_views.costing_adjustment_approval_preview,name='quotation-costing-adjustment-approval-preview'),


    #terms and condtions
    path('index/quotations/terms-condition-index/<int:id>',quotations_views.quotation_terms_condtion_index_view,name='quotation_terms_condtion_index'),
    path('index/quotations/terms-condition-create/<int:id>',quotations_views.quotation_terms_condtion_create_view,name='quotation_terms_condtion_create'),
    path('index/quotations/terms-condition-delete/<int:id>/<int:quotation_id>',quotations_views.quotation_terms_condtion_delete_view,name='quotation_terms_condition_delete'),

    #open quotation open_quotation_report_view
    path('index/quotations/open-quotation/<int:quotation_id>',quotations_views.open_quotation_report_view,name='open_quotation_report'),



]


sample_patterns = [
    path('index/', sample_views.sample_index_view, name='merchant_app_sample_index'),
    path('index/search/', sample_views.search_sample_view, name='merchant_app_sample_search'),
    path('index/buyer-comment/', sample_views.sample_index_for_buyer_comment_view, name='merchant_app_sample_buyer_comment'),
    path('index/buyer-comment/details/<int:id>', sample_views.sample_index_for_buyer_comment_details_view, name='merchant_app_sample_buyer_comment_details'),
    path('index/buyer-comment/create/<int:id>', sample_views.sample_index_for_buyer_comment_create_view, name='merchant_app_sample_buyer_comment_create'),

    path('create/', sample_views.sample_create_view, name='merchant_app_sample_create'),
    path('update/<int:id>', sample_views.sample_update_view, name='merchant_app_sample_update'),
    path('style_form_load/', sample_views.ajax_style_form_load_view, name='ajax_style_form_load'),
    path('delete/<int:id>', sample_views.sample_delete_view, name='merchant_app_sample_delete'),
    path('details/<int:id>', sample_views.sample_details_view, name='merchant_app_sample_details'),
    path('ajax/accessory_unit_type/', sample_views.sample_accessory_unit_type, name='ajax-accessory-unit-type'),

    path('fabric_sample/delete/<int:id>', sample_views.fabric_sample_delete_view, name='merchant_app_fabric_sample_delete'),
    path('fabric_sample/update/<int:id>', sample_views.fabric_sample_edit_view, name='merchant_app_fabric_sample_update'),
    path('accessory_sample/delete/<int:id>', sample_views.accessory_sample_delete_view, name='merchant_app_accessory_sample_delete'),
    path('accessory_sample/update/<int:id>', sample_views.accessory_sample_edit_view, name='merchant_app_accessory_sample_update'),
    path('buyer_feed_back/update/<int:id>/<int:pk>/', sample_views.sample_buyer_feedback_update, name='merchant_app_buyer_feedback_sample_update'),
    path('buyer_feed_back/delete/<int:id>/<int:pk>', sample_views.sample_buyer_feedback_delete, name='merchant_app_buyer_feedback_sample_delete'),
    path('sample/submit/<int:id>', sample_views.sample_submit_view, name='merchant_app_sample_submit'),
    path('sample/cancel/<int:id>', sample_views.sample_cancel_create_view, name='merchant_app_sample_cancel'),
    path('sample/not-submit/<int:id>', sample_views.sample_back_to_not_submit_view, name='merchant_app_sample_back_to_not_submit'),

    path('approval/index/', sample_approval_views.sample_approving_dashboard_view, name='merchant_app_sample_approval_index'),
    path('approval/details/<int:id>', sample_approval_views.sample_approving_view, name='merchant_app_sample_approval'),
    path('sample/approval/<int:id>', sample_approval_views.sample_approve_view, name='merchant_app_sample_approve'),
    path('sample/reject/<int:id>', sample_approval_views.sample_reject_view, name='merchant_app_sample_reject'),
    path('sample/size-scale/delete/<int:id>/<int:sample_id>', sample_views.size_scale_delete_view, name='merchant_app_sample_size_scale_delete'),
    path('sample/accessory/delete/<int:id>/<int:sample_id>', sample_views.accessory_item_delete_view, name='merchant_app_sample_accessory_delete'),
    path('sample/accessory/package/delete/<int:id>/<int:sample_id>', sample_views.accessory_item_package_delete_view, name='merchant_app_sample_accessory_package_delete'),
    path('sample/fabric/delete/<int:id>/<int:sample_id>', sample_views.fabric_item_delete_view, name='merchant_app_sample_fabric_delete'),
    path('sample/fabric/package/delete/<int:id>/<int:sample_id>', sample_views.fabric_item_package_delete_view, name='merchant_app_sample_fabric_package_delete'),
    path('sample/wash/delete/<int:id>/<int:sample_id>', sample_views.wash_item_delete_view, name='merchant_app_sample_wash_delete'),
    path('sample/print/delete/<int:id>/<int:sample_id>', sample_views.print_item_delete_view, name='merchant_app_sample_print_delete'),
    path('sample/embroidery/delete/<int:id>/<int:sample_id>', sample_views.embroidery_item_delete_view, name='merchant_app_sample_embroidery_delete'),

    #ajax material form load  size_scale_delete_view

    path('sample/ajax-accessory-unit-load', sample_views.ajax_accessory_unit_load, name='sample_ajax_accessory_unit_load'),
    path('sample/material-form-load', sample_views.ajax_material_delivery_form_load, name='material_form_load'),
    path('sample/sample-details-load/', sample_views.ajax_sample_details_load, name='sample_details_load'),
    path('sample/sample-rcv-status-load/', sample_views.ajax_sample_rcv_status_load, name='sample_rcv_status_load'),
    path('sample/sample-details-all-submission-load/', sample_views.ajax_sample_details_all_submission_load, name='sample_detailsall_submission_load'),

]

unit_patterns = [
    path('fabric/unit/index/', unit_related_views.fabric_unit_index, name='merchant_app_fabric_unit_index'),
    path('fabric/unit/create/', unit_related_views.fabric_unit_create, name='merchant_app_fabric_unit_create'),
    path('fabric/unit/update/<int:id>', unit_related_views.fabric_unit_update, name='merchant_app_fabric_unit_update'),
    path('fabric/unit/delete/<int:id>', unit_related_views.fabric_unit_delete, name='merchant_app_fabric_unit_delete'),

    path('fabric/unit/conversion/', unit_related_views.fabric_unit_conversions_create_view, name='merchant_app_fabric_unit_conversion'),
    path('fabric/unit/conversion/delete/<int:id>', unit_related_views.fabric_unit_conversions_delete_view, name='merchant_app_fabric_unit_conversion_delete'),

    path('accessory/unit_type/', unit_related_views.accessory_unit_type_view, name='merchant_app_accessory_unit_type'),
    path('accessory/unit_type/update/<int:id>', unit_related_views.accessory_unit_type_update_view, name='merchant_app_accessory_unit_type_update'),
    path('accessory/unit_type/delete/<int:id>', unit_related_views.accessory_unit_type_delete_view, name='merchant_app_accessory_unit_type_delete'),

    path('accessory/unit/', unit_related_views.accessory_unit_view, name='merchant_app_accessory_unit'),
    path('accessory/unit/update/<int:id>', unit_related_views.accessory_unit_update_view, name='merchant_app_accessory_unit_update'),
    path('accessory/unit/delete/<int:id>', unit_related_views.accessory_unit_delete_view, name='merchant_app_accessory_unit_delete'),
    path('global/unit/create/', unit_related_views.globalunit_create_views, name='global_unit_create'),
    path('global/unit/index/', unit_related_views.globalunit_index_views, name='global_unit_index'),
    path('global/unit/delete/<int:id>', unit_related_views.globalunit_delete_views, name='global_unit_delete'),
    path('global/unit/update/<int:id>', unit_related_views.globalunit_update_view, name='global_unit_update'),
    path('global/unit/conversion/index/', unit_related_views.globalunit_Conversion_index_views, name='global_unit_conversion_index'),
    path('global/unit/conversion/create/', unit_related_views.globalunit_Conversion_create_views, name='global_unit_conversion_create'),
    path('global/unit/conversion/update/<int:id>', unit_related_views.globalunit_Conversion_update_view, name='global_unit_conversion_update'),
    path('global/unit/conversion/delete/<int:id>', unit_related_views.globalunit_Conversion_delete_views, name='global_unit_conversion_delete'),
    path('unit/conversion/craete/', unit_related_views.unit_Conversion_create_views, name='unit_conversion_create'),
    path('unit/conversion/craete/type/<int:id>', unit_related_views.unit_Conversion_create_type_views, name='unit_conversion_create_type'),

]

order_checklist_patterns = [
    path('index/', material_approivals_view.order_checklist_index_view, name='merchant_app_order_checklist_index'),
    path('create/', material_approivals_view.order_checklist_create_view, name='merchant_app_order_checklist_create'),
    path('delete/<int:id>/', material_approivals_view.order_checklist_delete_view, name='merchant_app_order_checklist_delete'),
    path('edit/<int:id>/', material_approivals_view.order_checklist_edit_view, name='merchant_app_order_checklist_edit'),
    path('addmore/<int:id>/', material_approivals_view.order_checklist_addmore_view, name='merchant_app_order_checklist_addmore'),
    path('fabric_item_load/', material_approivals_view.ajax_fabric_item_load_view, name='merchant_app_fabric_item_load'),

    path('accessory/index/', material_approivals_view.order_checklist_accessory_index_view, name='merchant_app_order_checklist_accessory_index'),
    path('accessory/create/', material_approivals_view.order_checklist_accessory_create_view, name='merchant_app_order_checklist_accessory_create'),
    path('accessory/delete/<int:id>/', material_approivals_view.order_checklist_accessory_delete_view, name='merchant_app_order_checklist_accessory_delete'),
    path('accessory/edit/<int:id>/', material_approivals_view.order_checklist_accessory_edit_view, name='merchant_app_order_checklist_accessory_edit'),
    path('accessory/addmore/<int:id>/', material_approivals_view.order_checklist_accessory_addmore_view, name='merchant_app_order_checklist_accessory_addmore'),
    path('accessory/fabric_item_load/', material_approivals_view.ajax_accessory_item_load_view, name='merchant_app_accessory_item_load'),
]
company_patterns =[
    path('index/', finanace_company_views.finance_companies_index, name='finanace_company_index'),
    path('create/', finanace_company_views.finance_companies_create, name='finanace_company_create'),
    path('update/<int:id>/', finanace_company_views.finance_companies_update, name='finanace_company_update'),
    path('delete/<int:id>/', finanace_company_views.finance_companies_delete, name='finanace_company_delete'),

]

sizewise_quantity_patterns =[
    path('index/', size_wise_quantity_views.sizewise_quantity_index_views, name='size_wise_quantity_index'),
    path('create/', size_wise_quantity_views.sizewise_quantity_create_view, name='size_wise_quantity_create'),
    path('load_lot', size_wise_quantity_views.lot_number_load, name = 'merchant_load_lot'),
    path('update/<int:id>/', size_wise_quantity_views.sizewise_quantity_edit_view, name='size_wise_quantity_update'),
    path('single-details/<int:pk>/', size_wise_quantity_views.sizewise_lot_single_details_view, name='sizewise_lot_single_details'),
    path('delete/<int:id>/', size_wise_quantity_views.sizewise_quantity_delete_view, name='size_wise_quantity_delete'),
    path('search', size_wise_quantity_views.sizewise_quantity_search_view, name='size_wise_quantity_search'),
    path('sizescale/search/<int:lot_id>/', size_wise_quantity_views.sizewise_lot_single_details_search_view, name='sizewise_lot_single_details_search'),
    path('create/exel/', size_wise_quantity_views.sizewise_quantity_create_with_exel_file, name='size_wise_quantity_create_exel'),
    path('create/dxl/exel/', size_wise_quantity_views.sizewise_quantity_dxl_create_with_exel_file, name='size_wise_dxl_quantity_create_exel'),


]

ajax_patterns =[
    path('ajax/accessory_unit_conversion/ajax_load', global_ajax.unit_load_ajax_view, name='accessory_unit_load_ajax'),
    path('ajax/ajax-po-load-from-budget/ajax_load', procurement_views.ajax_po_load_from_budget, name='ajax_po_load_from_budget'),
    path('ajax/load-buyer-from-budget/', global_ajax.load_buyer_from_budget, name='load_buyer_from_buget'),
    path('ajax/load-buyer-name-from-budget/', global_ajax.ajax_load_buyer_name_from_budget, name="ajax_load_buyer_name_from_budget"),
    path('ajax/load-po-from-style/', global_ajax.ajax_load_po_from_style, name="ajax_load_po_from_style"),
    path('ajax/load-po-from-style-lot-segregation/', global_ajax.ajax_load_po_from_style_in_lot_segregation, name="ajax_load_po_from_style_in_lot_segregation"),
    path('ajax/load-new-po-from-style-lot-segregation/', global_ajax.ajax_load_new_po_from_style_in_lot_segregation, name="ajax_load_new_po_from_style_in_lot_segregation"),
    path('ajax/load-lot-no-from-po/', global_ajax.ajax_load_lot_no_from_po, name='ajax_load_lot_no_from_po'),
    path('ajax/load_readonly_field_from_lot_no/', global_ajax.ajax_load_readonly_field_from_lot_no, name='ajax_load_readonly_field_from_lot_no'),
    path('ajax/load-size-scale-formset/', global_ajax.ajax_load_size_scale_fromset, name='ajax_load_size_scale_fromset'),
    path('ajax/load-item-from-pi/', global_ajax.ajax_load_item_from_pi, name='ajax_load_item_from_pi'),


]
budget_report_patterns=[
    path('summarized-budget/<int:id>', budget_report_views.summarized_budget_report_views, name='summarized_budget'),

]

pi_upload_patterns=[
    path('create/',pi_upload_views.pi_upload_create_views, name='pi-create'),
    path('pi/create/',pi_upload_views.pi_create_views, name='pi-upload-create'),

    path('index/',pi_upload_views.pi_upload_index_views, name='pi-index'),
    path('pi/index/',pi_upload_views.pi_index_views, name='pi-upload-index'),
    path('booking-load/',pi_upload_views.booking_load, name='booking-load'),
    path('sales_contract_load/',pi_upload_views.sales_contract_load, name='sales-contract-load'),
    path('booking-item-load/',pi_upload_views.booking_item_load, name='booking-item-load'),
    path('details/<int:pk>',pi_upload_views.pi_upload_details_views, name='pi-details'),
    path('pi-details/update/<int:pk>/', pi_upload_views.pi_upload_details_update_view, name='pi_upload_details_view'),
    path('material-details/create/<int:pk>/', pi_upload_views.materials_details_create_view, name='material_details_create'),
    path('material-details/update/<int:pk>/', pi_upload_views.materials_details_update_view, name='material_details_update'),
    path('material-details/delete/<int:pk>/', pi_upload_views.materials_details_delete_view, name='material_details_delete'),
    path('po-wise/garments/details/create/<int:pk>/', pi_upload_views.po_wise_garments_details_create_view, name='po_wise_garments_details_create'),
    path('po-wise/garments/details/update/<int:pk>/', pi_upload_views.po_wise_garments_details_update_view, name='po_wise_garments_details_update'),
    path('po-wise/garments/details/delete/<int:pk>/', pi_upload_views.po_wise_garments_details_delete_view, name='po_wise_garments_details_delete'),
    path('delete/<int:pk>',pi_upload_views.pi_upload_delete_views, name='pi-delete'),
    path('ajax/get-unit-balance/', global_ajax.get_unit_balance, name='get_unit_balance'),
    path('ajax/search-pi/', pi_upload_views.ajax_search_pi, name='ajax_search_pi'),
]
btb_opening_patterns=[
    path('create/',btb_opening_request_views.btb_opening_create_views, name='btb-opening-create'),
    path('payment/create/',btb_opening_request_views.btb_payment_create_views, name='btb-payment-create'),
    path('index/',btb_opening_request_views.btb_opening_index_views, name='btb-opening-index'),
    path('update/<int:pk>/', btb_opening_request_views.btb_opening_update_views, name='btb_opening_update'),
    path('delete/<int:pk>/', btb_opening_request_views.btb_opening_delete_views, name='btb_opening_delete'),
    path('payment-request/delete/<int:id>/<int:pk>', btb_opening_request_views.payment_request_delete, name='btb_request_delete'),
    path('payment-request/update/<int:id>/<int:pk>', btb_opening_request_views. payment_request_update, name='btb_request_update'),

    path('btb-positions/details/<int:pk>/', btb_opening_request_views.btb_positions_details_view, name='btb_position_details'),
    path('btb-positions/delete/<int:pk>/', btb_opening_request_views.btb_positions_delete_view, name='btb_position_delete'),

    path('btb-positions/breakdown/create/<int:pk>/', btb_opening_request_views.btb_position_breakdown_create, name='btb_position_breakdown_create'),
    path('btb-positions/breakdown/update/<int:pk>/', btb_opening_request_views.btb_position_breakdown_update, name='btb_position_breakdown_update'),
    path('btb-positions/breakdown/delete/<int:pk>/', btb_opening_request_views.btb_position_breakdown_delete, name='btb_position_breakdown_delete'),


    path('btb-payment-request-material-load/', global_ajax.btb_payment_request_material_load, name='btb_payment_request_material_load'),
    path('btb-payment-request-material-add-form-load/', global_ajax.btb_payment_request_material_add_form_load, name='btb_payment_request_material_add_form_load'),
    path('get-pi-data/', btb_opening_request_views.get_pi_data, name='get_pi_data'),
    path('ajax/btb-opening-index-search/', btb_opening_request_views.btb_opening_index_search, name='btb_opening_index_search'),
    path('get-btb-max-value/', btb_opening_request_views.get_btb_max_value, name='get_btb_max_value'),

    path('ajax/budget/pi-load/', btb_opening_request_views.ajax_load_btb_lc_from_file, name='ajax_load_btb_lc_from_file'),
    path('ajax/budget/pi-details/', btb_opening_request_views.ajax_load_pi_details, name='load_pi_details'),

    path('ajax/item-data-load/', btb_opening_request_views.ajax_load_items_data, name='ajax_load_item_data'),
    path('ajax/btb-lc/pi-load/', btb_opening_request_views.ajax_load_pi_from_btb_lc, name='ajax_load_pi_from_btb_lc'),

    # path('index/',pi_upload_views.pi_upload_index_views, name='pi-index'),
    # path('booking-load/',pi_upload_views.booking_load, name='booking-load'),
    # path('sales_contract_load/',pi_upload_views.sales_contract_load, name='sales-contract-load'),
    # path('booking-item-load/',pi_upload_views.booking_item_load, name='booking-item-load'),
    # path('details/<int:pk>',pi_upload_views.pi_upload_details_views, name='pi-details'),
]

terms_conditions_patterns=[
    path('payment-terms/index/', terms_conditions_views.payment_terms_index_views, name='payment_terms_index'),
    path('payment-terms/delete/<int:id>', terms_conditions_views.payment_terms_delete, name='payment_terms_delete'),
    path('payment-terms/create', terms_conditions_views.payment_terms_create_views, name='payment_terms_create'),

]

sale_contract_patterns=[
    path('create/', sales_contract_views.salecontract_create_views, name='sale_contract_create'),
    path('load-style/', sales_contract_views.budget_style_load_views, name='sale_contract_load_style'),
    path('load-po/', sales_contract_views.purchase_order_sale_contract_load_views, name='sale_contract_load_po'),
    path('index/', sales_contract_views.salecontract_index_views, name='sale_contract_index'),
    path('details/<int:pk>', sales_contract_views.salecontract_details_views, name='sale_contract_details'),
    path('sales-contract/update/<int:pk>/', sales_contract_views.sales_contract_update_view, name='sales_contract_update'),
    path('po/delete/<int:id>', sales_contract_views.salecontract_po_delete_view, name='sale_contract_po_delete'),
    path('po/create/<int:id>', sales_contract_views.salecontract_po_create_view, name='sale_contract_po_create'),
    path('doc/delete/<int:id>', sales_contract_views.salecontract_doc_delete_view, name='sale_contract_doc_delete'),
    path('delete/<int:id>', sales_contract_views.salecontract_all_delete_view, name='sale_contract_delete'),
    path('doc/create/<int:id>', sales_contract_views.salecontract_doc_create_view, name='sale_contract_doc_create'),

]
special_user_patterns = [

    path('sp-create/', special_user_views.merchant_special_user_views, name='merchant_special_user_create'),

]

production_request_patterns = [
    path('index/', production_request_views.production_request_index_view, name='production_request_index'),
    path('create/', production_request_views.production_request_create_view, name='production_request_create'),
    path('update/<int:pk>/', production_request_views.production_request_update_view, name='production_request_update'),
    path('delete/<int:pk>/', production_request_views.production_request_delete_view, name='production_request_delete'),
    path('details/<int:pk>/', production_request_views.production_request_details_view, name='production_request_details'),
    path('lot-add/<int:pk>/', production_request_views.production_request_add_lot_number_view, name='production_request_add_lot_number'),
    path('lot-delete/<int:pk>/', production_request_views.production_request_delete_lot_number_view, name='production_request_delete_lot_number'),
    path('production-request/search/', production_request_views.production_request_search_view, name='production_request_search'),

    path('ajax/load-style-from-budget/', global_ajax.ajax_load_style_from_budget, name='ajax_load_style_from_budget'),
    path('ajax/load-pos-from-style/', global_ajax.ajax_load_pos_from_style, name='ajax_load_pos_from_style'),
    path('ajax/load-lotno-from-pos/', global_ajax.ajax_load_lotno_from_pos, name='ajax_load_lotno_from_pos'),
    path('ajax/load-lotno-from-style/', global_ajax.ajax_load_lotno_from_style, name='ajax_load_lotno_from_style'),
    path('ajax/load-ttl-value-from-pos/', global_ajax.ajax_load_ttl_from_pos, name='ajax_load_ttl_from_pos'),
    path('ajax/load-read-only-data-from-style/', global_ajax.ajax_load_read_only_data_from_style, name='ajax_load_read_only_data_from_style'),
]

buyers_patterns = [
    path('index/', buyer_info_views.buyers_index_view, name="buyer_index"),
    path('create/', buyer_info_views.buyers_create_view, name="buyer_create"),
    path('update/<int:pk>/', buyer_info_views.buyers_update_view, name="buyer_update"),
    path('delete/<int:pk>/', buyer_info_views.buyers_delete_view, name="buyer_delete"),
    path('buyer/search/', buyer_info_views.buyer_search_view, name="buyer_search"),

    path('buyer-notifier/index/', buyer_info_views.buyer_notifiers_index_view, name="buyer_notifier_index"),
    path('buyer-notifier/create/', buyer_info_views.buyer_notifiers_create_view, name="buyer_notifier_create"),
    path('buyer-notifier/update/<int:pk>/', buyer_info_views.buyer_notifiers_update_view, name="buyer_notifier_update"),
    path('buyer-notifier/delete/<int:pk>/', buyer_info_views.buyer_notifiers_delete_view, name="buyer_notifier_delete"),
    path('buyer-notifier/search/', buyer_info_views.buyer_notifiers_search_view, name="buyer_notifier_search"),

    path('buyer-bank/index/', buyer_info_views.buyer_bank_index_view, name='buyer_bank_index'),
    path('buyer-bank/create/', buyer_info_views.buyer_bank_create_view, name='buyer_bank_create'),
    path('buyer-bank/update/<int:pk>/', buyer_info_views.buyer_bank_update_view, name='buyer_bank_update'),
    path('buyer-bank/delete/<int:pk>/', buyer_info_views.buyer_bank_delete_view, name='buyer_bank_delete'),
    path('buyer-bank/search/', buyer_info_views.buyer_bank_search_view, name='buyer_bank_search'),

    path('agents/', buyer_info_views.agent_index_view, name='agent_index'),
    path('agents/create/', buyer_info_views.agent_create_view, name='agent_create'),
    path('agents/<int:pk>/update/', buyer_info_views.agent_update_view, name='agent_update'),
    path('agents/<int:pk>/delete/', buyer_info_views.agent_delete_view, name='agent_delete'),
]


destination_port_and_country_patterns = [
    path('destination-port/index/', destination_port_and_country_views.destination_port_index_view, name='destination_port_index'),
    path('destination-port/create/', destination_port_and_country_views.destination_port_create_view, name='destination_port_create'),
    path('destination-port/update/<int:pk>/', destination_port_and_country_views.destination_port_update_view, name='destination_port_update'),
    path('destination-port/delete/<int:pk>/', destination_port_and_country_views.destination_port_delete_view, name='destination_port_delete'),
    path('destination-port/search/', destination_port_and_country_views.destination_port_search_view, name='destination_port_search'),

    path('destination-country/index/', destination_port_and_country_views.destination_country_index_view, name='destination_country_index'),
    path('destination-country/create/', destination_port_and_country_views.destination_country_create_view, name='destination_country_create'),
    path('destination-country/update/<int:pk>/', destination_port_and_country_views.destination_country_update_view, name='destination_country_update'),
    path('destination-country/delete/<int:pk>/', destination_port_and_country_views.destination_country_delete_view, name='destination_country_delete'),
    path('destination-country/search/', destination_port_and_country_views.destination_country_search_view, name='destination_country_search'),
]


export_reuest_patterns = [
    path('index/', export_request_views.export_request_list, name='export_request_index'),
    path('create/', export_request_views.export_request_create, name='export_request_create'),
    path('update/<int:pk>', export_request_views.export_request_update_view, name='export_request_update'),
    path('load_style_export_budget/', global_ajax.ajax_load_style_export_budget, name='ajax_style_export_budget'),
    path('load_style_export_lot_number/', global_ajax.ajax_load_style_to_lot_number, name='ajax_style_export_lot_number'),
    path('load_style_size_scale/', export_request_views.ajax_form_size_scale_view, name='ajax_size_scale_form_load'),
    path('load-style-size-scale/add-style/', export_request_views.ajax_form_size_scale_view_add_style, name='ajax_form_size_scale_view_add_style'),
    path('details/<int:pk>/', export_request_views.export_request_details_views, name='export_request_details'),
    path('delete/<int:pk>/', export_request_views.export_request_delete, name='export_request_delete'),
    path('add-style/<int:pk>/', export_request_views.add_style_to_export_request, name='add_style_to_export_request'),
    path('delete-style/<int:pk>/', export_request_views.delete_style_to_export_request, name='delete_style_to_export_request'),
    path('extra-cost/<int:pk>/delete/', export_request_views.commercial_extra_cost_delete, name='extra_cost_delete'),
    path('ajax-load/sales-contract-info/', global_ajax.ajax_load_sales_contract_info, name='ajax_load_sales_contract_info'),
    path('export-request/<int:export_request_id>/extra-cost/add/',export_request_views.commercial_extra_cost_create,name='extra_cost_create')
]


advance_adjustment_patterns = [
    path("adjustment/", advance_adjustment_views.advance_adjustment_view, name="advance-adjustment"),
    path("adjustment/index/", advance_adjustment_views.advance_adjustment_index_view, name="advance-adjustment-index"),
    path("ajax/load-lotnumbers/", advance_adjustment_views.load_lotnumbers_formset, name="load-lotnumbers-formset"),
    path("ajax/load-budgets/", advance_adjustment_views.load_budgets, name="load-budgets"),
    path("ajax/load-purchase-orders/", advance_adjustment_views.load_purchase_orders, name="load-purchase-orders"),
    path('advance-adjustment/delete/<int:pk>/', advance_adjustment_views.advance_adjustment_delete_view, name='advance-adjustment-delete'),
    path('advance-adjustment/<int:pk>/', advance_adjustment_views.advance_adjustment_detail_view, name='advance-adjustment-detail'),
    path("advance-adjustment/lot/<int:lot_id>/delete/",advance_adjustment_views.advance_adjustment_lot_delete_view,name="advance-adjustment-lot-delete"),
    path("advance-adjustment/lot/<int:pk>/add/",advance_adjustment_views.advance_adjustment_lot_entry_views,name="advance-adjustment-lot-add",),
]

budget_approval_pattern = [
    path('final/report/<int:budget_id>/<int:approvals>', consolidated_item_views.consolidated_budget_approval_report, name='consolidated_budget_approval_report'),
    
]

urlpatterns = [
    path('settings/', include(settings_patterns)),
    path('supplier/', include(supplier_patterns)),
    path('query/', include(query_patterns)),
    path('order_specfication/', include(order_specification_patterns)),
    path('budget/', include(budget_patterns)),
    path('sample/', include(sample_patterns)),
    path('unit/', include(unit_patterns)),
    path('order_checklist/', include(order_checklist_patterns)),
    path('procurement/',include(procurement_patterns)),
    path('tna/',include(tna_patterns)),
    path('company/',include(company_patterns)),
    path('sizewise_quantity/',include(sizewise_quantity_patterns)),
    path('buyer-proforma/',include(buyer_proforma_patterns)),
    path('quotation/',include(quotation_patterns)),
    path('ajax/',include(ajax_patterns)),
    path('budget-report/',include(budget_report_patterns)),
    path('pi/',include(pi_upload_patterns)),
    path('terms-conditions/',include(terms_conditions_patterns)),
    path('sale_contract/',include(sale_contract_patterns)),
    path('btb_opening/',include(btb_opening_patterns)),
    path('special-user/',include(special_user_patterns)),
    path('production-request/', include(production_request_patterns)),
    path('destination/', include(destination_port_and_country_patterns)),
    path('export-request/', include(export_reuest_patterns)),
    path('buyer-info/', include(buyers_patterns)),
    path('advance/', include(advance_adjustment_patterns)),
    path('budget/approval/', include(budget_approval_pattern))
]



