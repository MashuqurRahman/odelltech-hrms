from django.contrib import admin
from django.urls import path,include


from .views import attendance_device_log_views, working_shift_setup_views, attendance_log_views,movement_attendance_views,attendance_pull_views,line_wise_log_delete_views,roaster_group_views,roaster_plan_views,working_hour_control_views,row_data_download_views
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

api_patterns=[
    path('check-in/', attendance_device_log_views.attendance_device_log_views.as_view(), name = 'attendance-device-log-create'),
    path('check-in/<int:id>', attendance_device_log_views.attendance_device_log_views.as_view(), name = 'attendance-device-log-create'),

    
    path('token/', TokenObtainPairView.as_view(), name='token_generate'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    
]


working_shift_setup_patterns=[
    path('create/', working_shift_setup_views.working_shift_create_view, name = 'working-shift-setup-create'),
    path('index/', working_shift_setup_views.working_shift_setup_index_view, name = 'working-shift-setup-index'), 
    path('update/<int:id>', working_shift_setup_views.working_shift_setup_update_view, name = 'working-shift-setup-update'), 
    path('delete/<int:pk>', working_shift_setup_views.working_shift_delete_view, name = 'working-shift-setup-delete'), 
    path('search-working-shift/',working_shift_setup_views.search_working_shift_setup_view,name='search-working-shift-setup'),
    path('working-shift-allocation/',working_shift_setup_views.working_shift_allocation_create_view,name='working-shift-setup-allocation'),
    path('working-shift-activation/',working_shift_setup_views.working_shift_activation_create_view,name='working-shift-activation'),
    path('working-hour-controller/create/',working_shift_setup_views.working_hour_controller_create_view,name='working-hour-controller-create'),
    path('working-hour-controller/index/',working_shift_setup_views.working_hour_controller_index_view,name='working-hour-controller-index'),
    path('working-hour-controller/search/',working_shift_setup_views.search_working_hour_controller_setup_view,name='working-hour-controller-search'),
    path('working-hour-controller/delete/<int:pk>',working_shift_setup_views.working_hour_controller_delete_view,name='working-hour-controller-delete'),
    path('working-hour-controller/update/<int:id>',working_shift_setup_views.working_hour_controller_update_view,name='working-hour-controller-update'),
    
]
roaster_group_patterns=[
    path('create/', roaster_group_views.roaster_group_create_view, name = 'roaster-group-create'),
    path('index/', roaster_group_views.roaster_group_index_view, name = 'roaster-group-index'),
    path('update/<int:pk>', roaster_group_views.roaster_group_update_view, name = 'roaster-group-update'),
    path('delete/<int:pk>', roaster_group_views.roaster_group_delete_view, name = 'roaster-group-delete'),
    path('search/', roaster_group_views.search_roaster_groupt_view, name = 'roaster-group-search'),
]
roaster_plan_patterns=[
    path('create/', roaster_plan_views.roaster_plan_create_view, name = 'roaster-plan-create'),
    path('index/', roaster_plan_views.roaster_plan_index_view, name = 'roaster-plan-index'),
    # path('index/', roaster_group_views.roaster_group_index_view, name = 'roaster-group-index'),
    # path('update/<int:pk>', roaster_group_views.roaster_group_update_view, name = 'roaster-group-update'),
    path('delete/<int:pk>', roaster_plan_views.roaster_plan_delete_view, name = 'roaster-plan-delete'),
    path('search/', roaster_plan_views.search_roaster_plan_view, name = 'roaster-plan-search'),
    path('multiple/delete/', roaster_plan_views.roaster_plan_multiple_delete_view, name = 'roaster-multiple-delete'),

]
roaster_employee_group_patterns=[
    path('create/', roaster_group_views.roaster_employee_group_create_view, name = 'roaster-employee-group-create'),
    path('load-employee/', roaster_group_views.group_employee_load, name = 'load-employee-group'),
    path('load-group/', roaster_group_views.group_load, name = 'load-group'),
    path('index/', roaster_group_views.roaster_employee_group_index_view, name = 'roaster-group-employee-index'),
    path('update/<int:pk>', roaster_group_views.roaster_employee_group_update_view, name = 'roaster-group-employee-update'),
    path('delete/<int:pk>', roaster_group_views.roaster_employee_group_delete_view, name = 'roaster-group-employee-delete'),
    path('search/', roaster_group_views.search_roaster_employee_group_view, name = 'roaster-group-employee-search'),
]

attendance_with_import_file_views=[
    path('index/', attendance_device_log_views.attendance_with_import_file_views, name = 'attendance-with-import-file'),
    path('index/recovery/', attendance_device_log_views.attendance_with_import_data_recovery_file_views, name = 'attendance-with-import-file-recovery'),
    path('index/hannov/', attendance_device_log_views.attendance_with_import_hanvon_file_views, name = 'attendance-with-hanvon-import-file'),
    path('pull/', attendance_pull_views.attendence_pull_index_view, name = 'attendance-pull'),
    path('data-load/<int:pk>', attendance_pull_views.attendence_data_load_index_view, name='data-load'),
    path('index/old_data/', attendance_device_log_views.old_data_upload_views, name = 'old_data'),
    path('index/yagi/old_data/', attendance_device_log_views.yagi_old_data_upload_views, name = 'old_data_yagi'),
]

attendance_log_pattern=[
    path('index/', attendance_log_views.attendence_log_index_view, name = 'attendance-index'),
    path('old-data/delete/', attendance_log_views.attendence_log_all_delete_view, name = 'old-data-delete'),
    
    path('create/', attendance_log_views.log_create_view, name = 'attendance-create'),
    path('attendance/update/<int:id>', attendance_log_views.log_update_view, name = 'attendance-update-hr'),
    path('delete/<int:pk>', attendance_log_views.log_delete_view, name = 'attendance-delete'),
    path('employee-wise-delete/', attendance_log_views.employee_attendence_log_delate_views, name = 'employee-wise-delete'),
    path('employee-wise-delete-index/', attendance_log_views.employee_attendence_log_delate_index_views, name = 'employee-wise-delete-index'),
    path('employee-log-delete/<int:pk>', attendance_log_views.employee_wise_log_delete_view, name = 'employee-attendance-delete'),

    #ajax call ajax_employee_log_load
    path('log-load', attendance_log_views.ajax_employee_log_load, name = 'ajax-load-employee-log'),
    path('ot-deducation/', attendance_log_views.ot_deducation_index_view, name = 'ot-deducation'),
    path('line-wise-log-delete/',line_wise_log_delete_views.line_wise_employee_log_delete_views, name='line-wise-log-delete'),
    path('line-log-delete/',line_wise_log_delete_views.log_delete_view,name='log-delete')
    

]
movement_attendance_pattern=[
    path('index/', movement_attendance_views.movement_attendance_index_view, name = 'movement-attendance-index'),

]
data_pruning_patterns=[
    path('create/', working_hour_control_views.data_pruning_create_view, name = 'data-pruning-create'),
    path('index/', working_hour_control_views.working_hour_control_view_index, name = 'data-pruning-index'),

]
row_data_download_patterns=[
    path('download/', row_data_download_views.row_data_download_view, name = 'row-data-download'),
    path('download/dtt/', row_data_download_views.row_data_download_dtt_view, name = 'row-data-download-dtt'),
    path('download/excel/', row_data_download_views.row_data_download_excel_view, name = 'row-data-download-excel'),
    path('download/excel/upload/', row_data_download_views.attendance_row_data_upload_views, name = 'row-data-upload-excel'),

]


urlpatterns = [
    path('api/', include(api_patterns)),
    path('import-file/', include(attendance_with_import_file_views)),
    path('working-shift-setup/', include(working_shift_setup_patterns)),  
    path('attendance/', include(attendance_log_pattern)),   
    path('movement-attendance/',include(movement_attendance_pattern)),
    path('roaster-group/',include(roaster_group_patterns)),
    path('roaster-employee-group/',include(roaster_employee_group_patterns)),
    path('roaster-plan/',include(roaster_plan_patterns)),
    path('data-pruning/',include(data_pruning_patterns)),
    path('row-data/',include(row_data_download_patterns)),
]