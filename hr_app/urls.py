
from django.urls import path,include

from .views import department_views, designation_views,employee_views,movement_views, show_causes_views,leave_views,holiday_setup_views, attendance_device_views,appointment_letter_views,leave_balance_views,employee_input_for_xl_file_views,working_place_views,employee_id_card_print_views,transfer_views,skills_views,employee_biomartic_delete_views,employee_projection_views,production_views

# support_views


department_patterns = [
    
    path('index/', department_views.department_index_view, name = 'department-index'),
    path('create/', department_views.department_create_view, name = 'department-create'),
    path('update/<int:id>', department_views.department_update_view, name = 'department-update'),
    path('delete/<int:pk>', department_views.department_delete_view, name = 'department-delete'),

    path('ajax_load_branchs', department_views.branchs_load , name = 'ajax_load_branchs'),
    path('ajax-load-department', department_views.department_load , name = 'ajax-load-department'),
    path('dept-search', department_views.search_department_view , name = 'dept_search'),
]

working_place_patterns = [
    
    path('index/', working_place_views.working_place_index_view, name = 'working-place-index'),
    path('create/', working_place_views.working_place_create_view, name = 'working-place-create'),
    path('update/<int:id>', working_place_views.working_place_update_view, name = 'working-place-update'),
    path('delete/<int:pk>', working_place_views.working_place_delete_view, name = 'working-place-delete'),
]

designation_patterns = [
    
    path('index/', designation_views.designation_index_view, name = 'designation-index'),
    path('create/', designation_views.designation_create_view, name = 'designation-create'),
    path('update/<int:id>', designation_views.designation_update_view, name = 'designation-update'),
    path('delete/<int:pk>', designation_views.designation_delete_view, name = 'designation-delete'),
    path('ajax-load-designation', designation_views.designation_load , name = 'ajax-load-designation'),
    path('ajax-projection-designation', designation_views.projection_designation_load , name = 'ajax-projection-designation'),
    
    path('ajax-load-branch-designation', designation_views.branch_designation_load , name = 'ajax-load-branch-designation'),
    path('designation-search', designation_views.search_designation_view , name = 'designation_search'),
]
employee_patterns = [
    
    path('create/',employee_views.employee_create_view, name = 'employee-create'),
    path('ajax-district', employee_views.load_districts , name = 'ajax_load_districts'),
    path('ajax-thana', employee_views.load_thana , name = 'ajax_load_thanas'),
    path('load-designations/', employee_views.load_designation, name='ajax-hr-app-load-designation'),
    path('index/', employee_views.employee_index_view, name = 'employee-index'),
    path('import/file/', employee_input_for_xl_file_views.employee_import_file_views, name = 'employee-import-file'),
    path('import/banck-ac/', employee_input_for_xl_file_views.employee_import_bank_ac_file_views, name = 'employee-import-bank-ac'),
    
    path('diana/import/file',employee_input_for_xl_file_views.employee_import_diana_file_views,name = 'diana-employee-import-file'),
    path('ajax-search-resing', employee_views.search_for_resing_employee_view, name = 'ajax_search_employee_resing'),
    path('resing/', employee_views.employee_resign_create_view, name = 'employee-resing'),
    path('resing-update/<int:pk>', employee_views.employee_update_for_resing_view, name = 'employee-update-resing'),
    # path('update/<int:id>', designation_views.designation_update_view, name = 'designation-update'),
    path('employee-skill-delete/<int:pk>', employee_views.employee_skills_process_delete_view, name = 'employee-skill-delete'),

    # path('ajax_load_department', designation_views.department_load , name = 'ajax_load_department'),
    path('leftee-sheet/create/',employee_views.leftee_sheet_create_view, name = 'leftee-sheet-create'),
    path('ajax-search-increment', employee_views.search_for_increment_employee_view, name = 'ajax_search_employee_increment'),
 
    path('details/<pk>', employee_views.employee_details_view.as_view(), name = 'employee_details'),
    path('employee-details', employee_views.single_employee_index_view, name = 'single_employee_details'),
    path('update/<int:pk>', employee_views.employee_update_view, name = 'employee_update'),
    
    path('delete/<int:pk>', employee_views.employee_delete_view, name = 'employee_delete'),
    path('<int:pk>/document/add/', employee_views.employee_document_add, name='employee-document-add'),
    path('document/<int:doc_id>/delete/', employee_views.employee_document_delete, name='employee-document-delete'),
    path('ajax-search', employee_views.search_employee_view, name = 'ajax_search_employee'),
    path('employee-user-profile', employee_views.single_employee_index_view , name = 'user_profile'),
    # path('ajax-thana', employee_views.load_thana , name = 'ajax_load_thanas'),
    path('load-designations/', employee_views.load_designation, name='hr-app-load-designation'),
    path('load-attendance-device/', employee_views.branch_attendance_device_load, name='branch-attendance-device-load'),
    path('load-shift-name/', employee_views.shift_name_load, name='shift-name-load'),
    path('load-leave_approver/', employee_views.leave_approver_load, name='leave-approver-load'),
    path('designations-wise/employee/', employee_views.load_employee, name='designation-wise-employee-load'),
    path('work-place/', employee_views.load_work_place, name='work-place-load'),
    path('biomartic/index/', employee_biomartic_delete_views.single_employee_biometric_delete_index, name='employee-biomartic-delete'),
    path('biomartic/delete/<int:pk>', employee_biomartic_delete_views.biomartic_delete_view, name='employee-biomartic-delete-views'),
    path('new-grade/',employee_views.NewGradeEmployeeUpload, name= 'new-grade-upload'),
    path('new-Designation/',employee_views.NewDesignationEmployeeUpload, name= 'new-Designation-upload'),
    path('update-skill/<int:pk>/<int:id>/', employee_views.update_employee_skill, name='update_employee_skill'),

    
    
]




movement_patterns = [
    path('movement-index/', movement_views.employee_movement_index_view, name = 'movement_index'),
    path('movement-cerate/', movement_views.movement_create_view ,name = 'movement_create'),  
    path('movement-update/<int:pk>', movement_views.movement_update_view, name = 'movement_update'),  
    path('movement-delete/<int:pk>', movement_views.movement_delete_view, name = 'movement_delete'),
    path('movement-manage-details/<int:pk>', movement_views.movement_manage_details_index_view, name = 'movement_manage_details'),    
    path('movement-manage-approved-details/<int:pk>', movement_views.movement_manage_approved_details_index_view, name = 'movement_manage_approved_details'),
    path('movement-manage-reject-details/<int:pk>', movement_views.movement_manage_reject_details_index_view, name = 'movement_manage_reject_details'),
    path('movement-manage/', movement_views.movement_manage_index_view, name = 'movement_manage'), 
    path('ajax-search', movement_views.search_Movement_view, name = 'ajax_search_movement'),
]

show_causes_patterns = [
    path('index/', show_causes_views.show_causes_index_view, name = 'show-causes-index'),
    path('cerate/', show_causes_views.show_causes_create_views, name = 'show-causes-create'),  
    path('delete/<int:pk>', show_causes_views.show_causes_delete_view, name = 'show-causes-delete'),  
    path('update/<int:id>', show_causes_views.show_causes_update_view, name = 'show-causes-update'), 
    path('ans/update/<int:pk>', show_causes_views.show_causes_ans_update_view, name = 'show-causes-ans-update'), 
    path('details/', show_causes_views.show_causes_details_index_view , name = 'showcauses-details-index'),
    
]
leave_allocation_patterns = [
    path('index/', leave_views.leave_allocation_index_view, name = 'leave-allocation-index'),
    path('cerate/', leave_views.leave_allocation_create_view, name = 'leave-allocation-create'),  
    path('delete/<int:pk>', leave_views.leave_allocation_delete_view, name = 'allocation-delete'),  
    path('update/<int:pk>', leave_views.leave_allocation_update_view, name = 'allocation-update'), 
    path('leave_balance/', leave_balance_views.leave_balance_index_view, name = 'leave-balance-index'), 
    path('allocation-search/', leave_views.search_leave_allocation_view, name ='leave_allocation_search'),

    
]
leave_application_patterns = [
    path('application/applications/', leave_views.leave_application_index_view, name = 'leave-apalications'),
    path('application/applications_create/', leave_views.leave_application_create_view, name = 'application-create'),
    path('application/application_update/<int:pk>', leave_views.leave_application_update_view, name = 'leave-application-update'),
    path('delete/<int:pk>', leave_views.leave_application_delete_view, name = 'leave-application-delete'),
    path('leave-manage/', leave_balance_views.leave_manage_index_view , name = 'leave-manage-index'),
    path('leave-manage-details-index/<int:pk>', leave_balance_views.leave_manage_details_index_view, name = 'leave_manage_details_index'),
    path('leave-manage-approved-details-index/<int:pk>', leave_balance_views.leave_manage_approved_details_index_view, name = 'leave_manage_approved_details_index'),
    path('leave-manage-reject-details-index/<int:pk>', leave_balance_views.leave_manage_reject_details_index_view, name = 'leave_manage_reject_details_index'),
    path('application-search/', leave_views.search_leave_application_view, name ='leave_application_search'),
    path('el-create/', leave_views.Eran_Leavecreate_view, name = 'eranleave-create'),
    path('el-index/', leave_views.Eran_Leave_index_view, name = 'eranleave-index'),
    path('el-update/<int:id>', leave_views.Eran_Leave_update_view, name = 'eranleave-update'), 
    path('el-delete/<int:pk>', leave_views.Eran_Leave_delete_view, name = 'eranleave-delete'),  
    path('print-application/', leave_views.leave_print_view, name = 'application-print'), 
    path('bulk-delete/', leave_views.superuser_bulk_leave_index, name = 'leave-bulk-delete'), 
    path('bulk-select-delete/', leave_views.salary_sheet_delete_view, name = 'select-leave-bulk-delete'), 
    
]
holiday_setup_patterns = [
    path('holiday-setup/', holiday_setup_views.holiday_setup_index, name = 'holiday_index'),
    path('ajax-calender/', holiday_setup_views.ajax_calender_call, name = 'ajax_calender'),
    path('holiday-setup-update/<int:year>/<int:pk>/', holiday_setup_views.holiday_setup_update, name = 'holiday_update'),
    path('holiday-setup-delete/<int:year>', holiday_setup_views.holiday_delete_view, name = 'holiday_delete'),
    path('holiday-setup-update-index/', holiday_setup_views.holiday_setup_update_index, name = 'holiday_update_index'),
    path('holiday-index/', holiday_setup_views.holiday_index, name = 'holiday_list_index'),
   
]

employee_id_card_patterns = [
    path('index/', employee_id_card_print_views.employee_id_card_print_view, name = 'id-card-print'),
]

attendance_device_patterns = [
    path('create/', attendance_device_views.attendance_device_create_view, name = 'attendance-device-create'),
    path('index/', attendance_device_views.attendance_device_index_view, name = 'attendance-device-index'),
    path('update/<int:pk>', attendance_device_views.attendance_device_update, name = 'attendance-device-update'),
    path('search-device/',attendance_device_views.search_attendance_device_view,name='attendance-device-search')
    # path('holiday-setup-update/<int:year>', holiday_setup_views.holiday_setup_update, name = 'holiday_update'),
    # path('holiday-setup-update-index/', holiday_setup_views.holiday_setup_update_index, name = 'holiday_update_index'),
    # path('holiday-index/', holiday_setup_views.holiday_index, name = 'holiday_list_index'),
   
]
apointment_letter_patterns=[
    path('index/', appointment_letter_views.employee_apointment_letter_index_view, name = 'apointment-letter-index'),
]

# support_patterns=[
#     path('create/', support_views.support_create_view, name = 'support-create'),
#     path('index/', support_views.support_index_view, name = 'support-index'),
#     path('delete/<int:pk>', support_views.support_delete_view, name = 'support-delete'), 
#     path('details/<int:pk>', support_views.support_details_view, name = 'support-details'),
#     path('update/<int:pk>', support_views.support_status_update_view, name = 'support-update'),
    
    
    
# ]

transfer_patterns = [
    
    path('index/', transfer_views.transfer_create_index_views, name = 'transfer-index'),
    path('create/', transfer_views.transfer_create_view, name = 'transfer-create'),
    path('promition/index',transfer_views.transfer_index_view, name='transfer-index-list'),
    #path('update/<int:pk>', benefit_views.benefites_type_update_view, name = 'benefit-type-update'),
    # path('delete/<int:pk>', benefit_views.benefites_type_delete_view, name = 'benefit-type-delete'),
    # path('load-employee/', promotion_views.load_employee, name='employee-load')
]
skills_patterns=[
    path('create/', skills_views.skills_create_view, name = 'skills-create'),
    path('index/', skills_views.skills_index_view, name = 'skills-index'),
    path('update/<int:id>', skills_views.skills_update_view, name = 'skills-update'),

    path('delete/<int:pk>', skills_views.skills_delete_view, name = 'skills-delete'),

    path('update/<int:pk>', skills_views.skills_delete_view, name = 'skills-delete'),
    path('process/create/', skills_views.skills_process_create_view, name = 'skills-process-create'),
    path('process/index/', skills_views.skills_process_index_view, name = 'skills-process-index'),
    path('process/index/<int:pk>', skills_views.skills_process_delete_view, name = 'skills-process-delete'),
    path('skills-load/', skills_views.skills_load, name = 'ajax-skills-load'),
    path('skills-process-load/', skills_views.skill_process_load, name = 'ajax-skill-process-load'),
    
]

employee_projection_patterns = [
    
    path('index/', employee_projection_views.employee_projection_index_view, name = 'employee-projection-index'),
    path('create/', employee_projection_views.employee_projection_create_view, name = 'employee-projection-create'),
    path('load/department/', employee_projection_views.department__load_for_projection, name = 'load-employee-projection-department'),
    
    # path('promition/index',transfer_views.transfer_index_view, name='transfer-index-list'),
    path('update/<int:id>', employee_projection_views.employee_projection_update_view, name = 'employee-projection-update'),
    path('delete/<int:pk>', employee_projection_views.employee_projection_delete_view, name = 'employee-projection-delete'),
    # path('load-employee/', promotion_views.load_employee, name='employee-load')
]

production_patterns=[

    path('monthly-sewing-report/create/', production_views.monthly_prodction_information_create, name = 'sewing-production-create'),
    path('monthly-sewing-report/update/<int:id>', production_views.monthly_prodction_information_update, name = 'sewing-production-update'),
    path('monthly-sewing-report/index/', production_views.monthly_prodction_information_index, name = 'sewing-production-index'),
    path('monthly-sewing-report/delete/<int:id>', production_views.monthly_prodction_information_delete, name = 'sewing-production-delete'),


]


urlpatterns = [
    path('department/', include(department_patterns)),
    path('designation/', include(designation_patterns)),
    path('employee/', include(employee_patterns)),
    path('skills/',include(skills_patterns)),
    path('leave-application/',include(leave_application_patterns)),
    path('leave-allocation/', include(leave_allocation_patterns)),
    path('holiday-setup/', include(holiday_setup_patterns)),
    # path('leave-balance/', include(leave_balance_patterns)),
    path('movement/', include(movement_patterns)),
    # path('dashbord/', include(dashboard_patterns)),
    path('show-causes/', include(show_causes_patterns)),
    path('attendance-device/', include(attendance_device_patterns)),
    path('appointment-letter/',include(apointment_letter_patterns)),
    path('employee-id-card-print/',include(employee_id_card_patterns)),
    path('working-place/',include(working_place_patterns)),
    path('transfer/',include(transfer_patterns)),
    path('projections/',include(employee_projection_patterns)),
    path('production/',include(production_patterns)),
    
    
    # path('support/',include(support_patterns)),
   
]
