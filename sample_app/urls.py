from django.urls import path,include
from sample_app.views import dashboard_views, sample_section_views, sample_views,sample_user_management_views
dashboard_urlpattern = [
    path('', dashboard_views.sample_dashboard_view, name='sample_app_dashboard'),
    path('requistion-list/', dashboard_views.sample_dashboard_requistion_view, name='sample_app_dashboard_requistion_list'),
    path('submissions-list/', dashboard_views.sample_dashboard_today_submissions_view, name='sample_app_today_submissions_list'),
    path('pending-list/', dashboard_views.sample_dashboard_pending_view, name='sample_app_today_pending_list'),

]

seetings_urlpattern = [
    path('section/index/', sample_section_views.sample_section_index_view, name='sample_app_section_index'),
    path('section/create/', sample_section_views.sample_section_create_view, name='sample_app_section_create'),
    path('section/update/<int:id>/', sample_section_views.sample_section_update_view, name='sample_app_section_update'),
    path('section/delete/<int:id>/', sample_section_views.sample_section_delete_view, name='sample_app_section_delete'),

    path('user/create/', sample_user_management_views.sample_user_create_view, name='sample_app_user_create'),
    path('user/index/', sample_user_management_views.sample_user_index_view, name='sample_app_user_index'),
    path('user/update/<int:id>', sample_user_management_views.sample_section_update_view, name='sample_app_user_update'),
    path('user/delete/<int:id>', sample_user_management_views.sample_user_delete_view, name='sample_app_user_delete'),
    path('user/search', sample_user_management_views.search_sample_user_view, name='sample_app_user_search'),

    path('employee/create/', sample_section_views.sample_section_employee_create_view, name='sample_section_employee_create'),
    path('employee/index/', sample_section_views.sample_section_employee_index_view, name='sample_section_employee_index'),
    path('employee/delete/<int:id>', sample_section_views.sample_section_employee_delete_view, name='sample_section_employee_delete'),


    # path('department/index/', sample_settings_views.sample_department_index_view, name='sample_app_department_index'),
    # path('department/create/', sample_settings_views.sample_department_create_view, name='sample_app_department_create'),
    # path('department/update/<int:id>', sample_settings_views.sample_department_update_view, name='sample_app_department_update'),
    # path('department/delete/<int:id>', sample_settings_views.sample_department_delete_view, name='sample_app_department_delete'),

    # path('department_admin/index/', sample_settings_views.sample_department_admin_index_view, name='sample_app_department_admin_index'),
    # path('department_admin/create/', sample_settings_views.sample_department_admin_user_create_view, name='sample_app_department_admin_create'),
    # path('department_admin/delete/<int:id>/', sample_settings_views.sample_department_admin_user_delete_view, name='sample_app_department_admin_delete'),
    # path('registered_department_load/', sample_settings_views.registered_department_load, name='sample_app_registered_department_load'),

    # path('department_regular/index/', sample_settings_views.sample_department_regular_index_view, name='sample_app_department_regular_index'),
    # path('department_regular/create/', sample_settings_views.sample_department_regular_user_create_view, name='sample_app_department_regular_create'),
    # path('department_regular/delete/<int:id>/', sample_settings_views.sample_department_regular_user_delete_view, name='sample_app_department_regular_delete'),

    # path('sample_employee/index/', sample_settings_views.sample_employee_index_view, name='sample_app_employee_index'),
    # path('sample_employee/create/', sample_settings_views.sample_employee_create_view, name='sample_app_employee_create'),
    # path('sample_employee/delete/<int:id>', sample_settings_views.sample_employee_delete_view, name='sample_app_employee_delete')
]

sample_urlpattern = [
    path('index/', sample_views.sample_index_view, name='sample_app_sample_index'),
    path('search/', sample_views.search_sample_view, name='sample_app_sample_search'),
    path('details/<int:id>', sample_views.sample_details_view, name='sample_app_sample_details'),
    path('planning/<int:id>', sample_views.sample_planning_create_views, name='sample_app_sample_planning'),
    path('planning/delete/<int:id>', sample_views.sample_planning_delete_views, name='sample_app_sample_planning_delete'),
    path('planning/update/<int:id>', sample_views.sample_planning_update_views, name='sample_app_sample_planning_update'),
    path('material-receiving/create/<int:id>', sample_views.material_receiving_create_views, name='sample_app_material_receiving_create'),
    path('material-receiving/delete/<int:pk>/<int:id>', sample_views.material_receiving_fabric_delete_views, name='sample_app_material_receiving_delete'),
    path('material-receiving/fabric_package/delete/<int:pk>/<int:id>', sample_views.material_receiving_package_delete_views, name='sample_app_material_receiving_package_delete'),
    path('material-receiving/accessory/delete/<int:pk>/<int:id>', sample_views.material_receiving_accessory_delete_views, name='sample_app_material_receiving_accessory_delete'),
    path('production/<int:id>', sample_views.sample_production_create_views, name='sample_app_production_create'),
    path('production/details/<int:id>', sample_views.sample_production_details_views, name='sample_app_production_details'),

    path('fabric/receive/status/<int:id>', sample_views.sample_fabric_receive_sataus_create_views, name='single_fabric_receive_sataus'),
    path('trim/delete/<int:pk>', sample_views.material_receiving_trim_card_delete_views, name='trim_card_delete'),
    path('accessory/receive/status/<int:id>', sample_views.sample_accessory_receive_sataus_create_views, name='single_accessory_receive_sataus'),
    path('submission/<int:id>', sample_views.sample_submission_create_views, name='sample_app_sample_submission'),
    path('submission/delete/<int:id>', sample_views.sample_submission_delete_views, name='sample_app_sample_submission_delete'),
    path('submission/delete/<int:pk>/<int:id>', sample_views.sample_submission_qty_delete_views, name='sample_app_sample_size_wise_qty_delete'),
    
    path('department_assignment/delete/<int:id>/', sample_views.sample_department_assignment_delete_view, name="sample_app_department_assignment_delete"),
    path('department_assignment/update/<int:id>/', sample_views.sample_department_assignment_update_view, name="sample_app_department_assignment_update"),
    path('activity_timeline/update/<int:id>/', sample_views.sample_activity_timeline_update_view, name="sample_activity_timeline_update"),
    path('activity_timeline/delete/<int:id>/', sample_views.sample_activity_timeline_delete_view, name="sample_activity_timeline_delete"),
    path('fabric/update/<int:id>/', sample_views.fabric_sample_update_view, name="sample_appfabric_sample_update"),
    path('fabric/delete/<int:id>/', sample_views.fabric_sample_delete_view, name="sample_appfabric_sample_delete"),
    path('accessory/update/<int:id>/', sample_views.accessory_sample_update_view, name="sample_app_accessory_sample_update"),
    path('accessory/delete/<int:id>/', sample_views.accessory_sample_delete_view, name="sample_app_accessory_sample_delete"),
    path('wash/update/<int:id>/', sample_views.wash_sample_update_view, name="sample_app_wash_sample_update"),
    path('wash/delete/<int:id>/', sample_views.wash_sample_delete_view, name="sample_app_wash_sample_delete"),
    path('print/update/<int:id>/', sample_views.print_sample_update_view, name="sample_app_print_sample_update"),
    path('print/delete/<int:id>/', sample_views.print_sample_delete_view, name="sample_app_print_sample_delete"),
    path('embroidery/update/<int:id>/', sample_views.embroidery_sample_update_view, name="sample_app_embroidery_sample_update"),
    path('embroidery/delete/<int:id>/', sample_views.embroidery_sample_delete_view, name="sample_app_embroidery_sample_delete"),
    path('special_comment/update/<int:id>/', sample_views.comment_sample_update_view, name="sample_app_comment_sample_update"),
    path('special_comment/delete/<int:id>/', sample_views.comment_sample_delete_view, name="sample_app_comment_sample_delete"),
]

urlpatterns = [
    path('', include(dashboard_urlpattern)),
    path('settings/', include(seetings_urlpattern)),
    path('sample/', include(sample_urlpattern)),
]