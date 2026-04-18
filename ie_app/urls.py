from django.urls import path,include

from .views import ie_organization_views,user_management_views,garments_parts_views, line_list_view, loading_plans_views, line_plans_views, daily_productions_views, floor_views, line_views, machine_views,employee_categorization_views, global_ajax


from .views import ie_organization_views,user_management_views,garments_parts_views, line_list_view, loading_plans_views, line_plans_views, daily_productions_views, floor_views, line_views, machine_views,employee_categorization_views,employee_projection_report_views,barcode_and_qr_code_generations_views,outside_machine_lending_views


mother_organization_patterns = [

    path('create/', ie_organization_views.mother_organization_create_view, name = 'ie_mother_organization_create'),
    path('index/', ie_organization_views.mother_organization_index, name = 'ie_mother_organization_index'),
    path('update/<int:pk>', ie_organization_views.mother_organization_update_view, name = 'ie_mother_organization_update'),
    path('delete/<int:pk>', ie_organization_views.mother_organization_delete_view, name = 'ie_mother_organization_delete'),
  
]

sister_organization_patterns = [

    path('create/', ie_organization_views.sister_organization_create_view, name = 'ie_sister_organization_create'),
    path('index/', ie_organization_views.sister_organization_index, name = 'ie_sister_organization_index'),
    path('update/<int:pk>', ie_organization_views.sister_organization_update_view, name = 'ie_sister_organization_update'),
    path('delete/<int:pk>', ie_organization_views.sister_organization_delete_view, name = 'ie_sister_organization_delete'),
]
production_unit_patterns = [

    path('create/', ie_organization_views.branch_create_view, name = 'ie_branch_create'),
    path('index/', ie_organization_views.branch_index, name = 'ie_branch_index'),
    path('update/<int:pk>', ie_organization_views.branch_update_view, name = 'ie_branch_update'),
    path('delete/<int:pk>', ie_organization_views.branch_delete_view, name = 'ie_branch_delete'),
]

mother_admin_patterns = [

    path('create/', user_management_views.mother_admin_create_view, name = 'ie_mother_admin_user_create'),
    path('index/', user_management_views.mother_admin_index, name = 'ie_mother_admin_user_index'),
    path('delete<int:pk>/', user_management_views.mother_admin_user_delete_view, name = 'ie_mother_admin_user_delete'),
   
]
sister_admin_patterns = [

    path('create/', user_management_views.sister_admin_create_view, name = 'ie_sister_admin_user_create'),
    path('index/', user_management_views.sister_admin_index, name = 'ie_sister_admin_user_index'),
    path('delete<int:pk>/', user_management_views.sister_admin_user_delete_view, name = 'ie_sister_admin_user_delete'),
   
]
branch_admin_patterns = [

    path('create/', user_management_views.branch_admin_create_view, name = 'ie_branch_admin_user_create'),
    path('index/', user_management_views.branch_admin_index, name = 'ie_branch_admin_user_index'),
    path('delete<int:pk>/', user_management_views.branch_admin_user_delete_view, name = 'ie_branch_admin_user_delete'),
   
]
regular_admin_patterns = [

    path('create/', user_management_views.regular_admin_create_view, name = 'ie_regular_admin_user_create'),
    path('index/', user_management_views.regular_admin_index, name = 'ie_regular_admin_user_index'),
    path('delete<int:pk>/', user_management_views.regular_admin_user_delete_view, name = 'ie_regular_admin_user_delete'),
    path('user-search/', user_management_views.user_search_view, name = 'user_search'),

    path('ajax-line-load/', global_ajax.ajax_load_line_from_production_factory, name='line_load'),
   
]

garments_parts_patterns = [
    path('create/', garments_parts_views.garments_parts_create_view, name = 'garments_parts_create'),
    path('index/', garments_parts_views.garments_parts_index, name = 'garments_parts_index'),
    path('update/<int:pk>', garments_parts_views.garments_parts_update_view, name='garments_parts_update'),
    path('delete/<int:pk>', garments_parts_views.garments_parts_delete, name='garments_parts_delete'),
    path('garments_parts/search', garments_parts_views.garments_parts_search, name='garments_parts_search')
]


line_list_patterns = [
    path('index/',line_list_view.line_list_index, name='line_list_index'),
    path('create/', line_list_view.line_list_create_view, name='line_list_create'),
    path('update/<int:pk>', line_list_view.line_list_update_view, name='line_list_update'),
    path('delete/<int:pk>', line_list_view.line_list_delete, name='line_list_delete'),
    path('line_list/search', line_list_view.line_list_search, name='line_list_search')
]


loading_plans_patterns = [
    path('index/', loading_plans_views.loading_plans_index, name='loading_plans_index'),
    path('create/', loading_plans_views.loading_plans_create_view, name='loading_plans_create'),
    path('update/<int:pk>', loading_plans_views.loading_plan_update_view, name='loading_plans_update'),
    path('delete/<int:pk>', loading_plans_views.loading_plan_delete, name='loading_plan_delete'),
    path('single_details/<int:pk>', loading_plans_views.showSingleDetailsLoadingPlan, name='show_single_details_loading_plan'),
    path('plan_list/search/', loading_plans_views.loading_plan_search, name='loading_plan_search'),

    
    path('ajax/load-style/', loading_plans_views.load_style, name='ajax_load_style'),
    path('ajax/load-po/', loading_plans_views.load_po, name="ajax_load_pos"),

]


line_plans_patterns = [
    path('index/', line_plans_views.line_plans_index, name='line_plans_index'),
    path('create/', line_plans_views.line_plans_create_view, name='line_plans_create_view'),
    path('update/<int:pk>', line_plans_views.line_plans_update_view, name='line_plans_update_view'),
    path('delete/<int:pk>', line_plans_views.line_plans_delete, name='line_plans_delete'),
]


daily_productions_patterns = [
    path('index/', daily_productions_views.dialy_productions_index_view, name='daily_productions_index'),
    path('create/', daily_productions_views.daily_productions_create_view, name='daily_productions_create'),
    path('update/<str:pk>', daily_productions_views.daily_productions_update_view, name='daily_productions_update'),

    path('ajax/load_lines/', daily_productions_views.get_available_lines, name='ajax_load_lines')
]

floor_patterns = [
    path('index/',floor_views.floor_index_view, name='floor_index'),
    path('create/',floor_views.floor_create_view, name='floor_create'),
    path('update/<int:pk>/',floor_views.floor_update_view, name='floor_update'),
    path('delete/<int:pk>/',floor_views.floor_delete_view, name='floor_delete'),

    path('floor-search/', floor_views.floor_search_view, name='floor_search')
]

line_patterns = [
    path('index/',line_views.line_index_view, name='line_index'),
    path('create/',line_views.line_create_view, name='line_create'),
    path('update/<int:pk>/',line_views.line_update_view, name='line_update'),
    path('delete/<int:pk>/',line_views.line_delete_view, name='line_delete'),

    path('line-search/', line_views.line_search_view, name='line_search'),
    path('ajax-load-hr-line/', line_views.load_work_place, name='ajax_load_hr_line'),
    path('ajax-load-floor/', global_ajax.ajax_load_floor_from_production_factory, name='ajax_load_floor'),

]

machine_management_patterns = [
    path('machine-types/index/', machine_views.machine_types_index_view, name='machine_type_index'),
    path('machine-types/create/', machine_views.machine_types_create_view, name='machine_type_create'),
    path('machine-types/update/<int:pk>/', machine_views.machine_types_update_view, name='machine_type_update'),
    path('machine-types/delete/<int:pk>/', machine_views.machine_types_delete_view, name='machine_type_delete'),
    path('machine-types-search/', machine_views.machine_types_search_view, name='machine_type_search'),

    # MACHINES START
    path('machines/index/', machine_views.machines_index_view, name='machines_index'),
    path('machines/create/', machine_views.machines_create_view, name='machines_create'),
    path('machines/update/<int:pk>/', machine_views.machines_update_view, name='machines_update'),
    path('machines/single-details/<int:pk>/', machine_views.machines_single_details_view, name='machines_single_details'),
    path('machines/delete/<int:pk>/', machine_views.machines_delete_view, name='machines_delete'),
    path('machines-search/', machine_views.machines_search_view, name='machines_search'),

    # INTRA MACHINE LENDINGS START
    path('intra-machine-lendings/index/', machine_views.intra_machine_lendings_index_view, name='intra_machine_lendings_index'),
    path('intra-machine-lendings/create/', machine_views.intra_machine_lendings_create_view, name='intra_machine_lendings_create'),
    path('intra-machine-lendings/update/<int:pk>/', machine_views.intra_machine_lendings_update_view, name='intra_machine_lendings_update'),
    path('intra-machine-lendings/details-view/<int:pk>/', machine_views.intra_machine_lendings_details_view, name='intra_machine_lendings_single_view'),
    path('intra-machine-lendings/add-machine/<int:pk>/', machine_views.intra_machine_lendings_add_single_machine, name='intra_machine_lendings_add_single_machine'),
    path('intra-machine-lendings/delete-machine/<int:pk>/', machine_views.intra_machine_lendings_delete_single_machine, name='intra_machine_lendings_delete_single_machine'),
    path('intra-machine-lendings/delete/<int:pk>/', machine_views.intra_machine_lendings_delete_view, name='intra_machine_lendings_delete'),
    path('intra-machine-lendings/search/', machine_views.intra_machine_lendings_search_view, name='intra_machine_lendings_search'),

    path('ajax/machine-load/', global_ajax.ajax_intra_machine_lendings_machine_load, name='ajax_intra_machine_lendings_machine_load'),
    path('ajax/machine-load-from-production-unit/', global_ajax.machine_load_from_production_unit, name='machine_load_from_production_unit'),

    # OUTSIDE MACHINE LENDING START
    path('outside-lend-to-others/index/', outside_machine_lending_views.outside_lend_to_other_index_view, name='outside_lend_to_other_index'),
    path('outside-lend-to-others/create/', outside_machine_lending_views.outside_lend_to_other_create_view, name='outside_lend_to_other_create'),
    path('outside-lend-to-others/update/<int:pk>/', outside_machine_lending_views.outside_lend_to_other_update_view, name='outside_lend_to_other_update'),
    path('outside-lend-to-others/delete/<int:pk>/', outside_machine_lending_views.outside_lend_to_other_delete_view, name='outside_lend_to_other_delete'),
    path('outside-lend-to-others/details/<int:pk>/', outside_machine_lending_views.outside_lend_to_other_details_view, name='outside_lend_to_other_details'),
    path('outside-lend-to-others/add-machine/<int:pk>/', outside_machine_lending_views.outside_lend_to_other_add_new_machine_view, name='outside_lend_to_other_add_new_machine'),
    path('outside-lend-to-others/delete-machine/<int:pk>/', outside_machine_lending_views.outside_lend_to_other_machine_detele_view, name='outside_lend_to_other_machine_detele'),
    
]
employee_categorization_patterns = [
    path('create/', employee_categorization_views.add_employee_categorization, name='employee_categorization_create'),
    path('ajax/load_designation/', employee_categorization_views.load_designation, name='ajax_load_designation'),
    path('ajax/department_load/', employee_categorization_views.department_load, name='ajax_department_load'),
    path('index/', employee_categorization_views.employee_categorization_index_view, name='employee_categorization_index'),
    path('delete/<int:pk>/', employee_categorization_views.employee_categorization_delete_view, name='employee_categorization_delete'),
    path('update/<int:pk>/', employee_categorization_views.update_employee_categorization, name='employee_categorization_update'),
    path('employee-categorization/search/', employee_categorization_views.employee_categorization_search_view, name='employee_categorization_search'),
  
]
ie_employee_projections__patterns = [
    path('report/index/', employee_projection_report_views.ie_employee_projections_report, name='employee_projection_report_index'),
   
]
barcode_and_qr_code_patterns = [
    path('generate-barcode-qrcode/', barcode_and_qr_code_generations_views.barcode_qrcode_generation_view, name='generate_barcode_qrcode'),
]

global_ajax_patterns = [
    path('ajax/ajax-machine-load-form-machine-type-production-unit/', global_ajax.ajax_machine_load_form_machine_type_production_unit, name='ajax_machine_load_form_machine_type_production_unit'),
]

outside_machine_lending_from_patterns = [
    path('index/', outside_machine_lending_views.outside_machine_lendings_from_index, name='outside_machine_lendings_from_index'),
    path('create/', outside_machine_lending_views.create_outside_lending_from, name='outside_machine_lendings_from_create'),
    path('update/<int:pk>/', outside_machine_lending_views.outside_machine_lending_from_update_view, name='outside_machine_lendings_from_update'),
    path('delete/<int:pk>/', outside_machine_lending_views.outside_machine_lendings_from_delete_view, name='outside_machine_lendings_from_delete'),
    path('details/<int:pk>/', outside_machine_lending_views.outside_machine_lendings_from_details_view, name='outside_machine_lendings_from_details'),
    path('search/', outside_machine_lending_views.outside_machine_lending_from_search_view, name='outside_machine_lendings_from_search'),

    path('outside_machine_lending/add-machine/<int:pk>/', outside_machine_lending_views.outside_machine_lending_from_add_single_machine, name='outside_machine_lending_from_add_single_machine'),
    path('outside_machine_lending/delete-machine/<int:pk>/<int:id>/', outside_machine_lending_views.outside_machine_lending_from_delete_single_machine, name='outside_machine_lending_from_delete_machine'),
]

machine_brands_patterns = [
    path('index/', machine_views.machine_brand_list, name='machine_brand_index'),
    path('create/', machine_views.machine_brand_create, name='machine_brand_create'),
    path('brands/<int:pk>/update/', machine_views.machine_brand_update, name='machine_brand_update'),
    path('brands/<int:pk>/delete/', machine_views.machine_brand_delete, name='machine_brand_delete'),
]

machine_suppliers_patterns = [
    path('index/', machine_views.machine_supplier_index_view, name='machine_supplier_index'),
    path('create/', machine_views.machine_supplier_create_view, name='machine_supplier_create'),
    path('update/<int:pk>/', machine_views.machine_supplier_update_view, name='machine_supplier_update'),
    path('delete/<int:pk>/', machine_views.machine_supplier_delete_view, name='machine_supplier_delete'),
    path('search/', machine_views.machine_supplier_search_view, name='machine_supplier_search'),
]

machine_rent_chart_patterns = [
    path('index/', machine_views.machine_rent_chart_index_view, name='machine_rent_chart_index'),
    path('create/', machine_views.machine_rent_chart_create_view, name='machine_rent_chart_create'),
    path('update/<int:pk>/', machine_views.machine_rent_chart_update_view, name='machine_rent_chart_update'),
    path('delete/<int:pk>/', machine_views.machine_rent_chart_delete_view, name='machine_rent_chart_delete'),
    path('search/', machine_views.machine_rent_chart_search_view, name='machine_rent_chart_search'),
]

urlpatterns = [
    path('mother_organization/', include(mother_organization_patterns)),
    path('sister_organization/', include(sister_organization_patterns)),
    path('production-unit/', include(production_unit_patterns)),
    path('mother/user/', include(mother_admin_patterns)),
    path('sister/user/', include(sister_admin_patterns)),
    path('branch/user/', include(branch_admin_patterns)),
    path('regular/user/', include(regular_admin_patterns)),
    path('garments_parts/', include(garments_parts_patterns)),
    path('line_list/', include(line_list_patterns)),
    path('loading_plans/', include(loading_plans_patterns)),
    path('line_plans/', include(line_plans_patterns)),
    path('daily_productions/', include(daily_productions_patterns)),
    path('floor/', include(floor_patterns)),
    path('line/', include(line_patterns)),
    path('machine-management/', include(machine_management_patterns)),
    path('employee_categorization/', include(employee_categorization_patterns)),
    path('employee_projections/', include(ie_employee_projections__patterns)),
    path('barcode_and_qr_code/', include(barcode_and_qr_code_patterns)),
    path('global-ajax/', include(global_ajax_patterns)),
    path('outside_machine_lending_from/', include(outside_machine_lending_from_patterns)),
    path('machine_brands/', include(machine_brands_patterns)),
    path('machine_suppliers/', include(machine_suppliers_patterns)),
    path('machine-rent-chart/', include(machine_rent_chart_patterns)),
]
