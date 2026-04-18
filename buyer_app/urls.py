from django.contrib import admin
from django.urls import path,include

from buyer_app.views.home_app import home_views
from buyer_app.views.attendance_app import attendance_device_log_views,attendance_log_views,movement_attendance_views
from buyer_app.views.hr_app import employee_views,appointment_letter_views,employee_id_card_print_views,leave_views,leave_balance_views,department_views,designation_views,working_place_views
from buyer_app.views.report_app import absent_report_views,attendance_summary_report_views,daily_attendance_report_views,single_employee_monthly_attendance_report_view,salary_sheet_report_views,payslip_report_views,employee_report_views,Leftee_employee_report_views,resign_employee_report_views,tow_hour_salary_summary_report_views,tow_hour_ot_bank_salary_report_views


from buyer_app.views.payroll_app import payroll_views,eid_bonus_views,increment_entry_views
home_pattern=[
    path('index/', home_views.HomeView, name = 'buyer-mode-dashbord'),
]

attendance_with_import_file_views=[
    path('index/', attendance_device_log_views.attendance_with_import_file_views, name = 'attendance-with-import-file-buyer'),
    path('index/hannov/', attendance_device_log_views.attendance_with_import_hanvon_file_views, name = 'attendance-with-hanvon-import-file-buyer'),
    
]

attendance_log_pattern=[
    path('index/', attendance_log_views.attendence_log_index_view, name = 'attendance-index-buyer'),
    path('create/', attendance_log_views.log_create_view, name = 'attendance-create-buyer'),
    path('update/<int:id>', attendance_log_views.log_update_view, name = 'attendance-update'),
    path('delete/<int:pk>', attendance_log_views.log_delete_view, name = 'attendance-delete'),
    path('employee-wise-delete/', attendance_log_views.employee_attendence_log_delate_views, name = 'employee-wise-delete-buyer'),
    path('employee-wise-delete-index/', attendance_log_views.employee_attendence_log_delate_index_views, name = 'employee-wise-delete-index-buyer'),
    path('employee-log-delete/<int:pk>', attendance_log_views.employee_wise_log_delete_view, name = 'employee-attendance-delete-buyer'),
    #ajax call ajax_employee_log_load
    path('log-load', attendance_log_views.ajax_employee_log_load, name = 'ajax-load-employee-log'),
]

movement_attendance_pattern=[
    path('index/', movement_attendance_views.movement_attendance_index_view, name = 'movement-attendance-index-buyer'),

]



factory_employee_patterns = [
    
    path('create/',employee_views.employee_create_view, name = 'employee-create-buyer'),
    path('ajax-district', employee_views.load_districts , name = 'ajax_load_districts'),
    path('ajax-thana', employee_views.load_thana , name = 'ajax_load_thanas'),
    path('load-designations/', employee_views.load_designation, name='hr-app-load-designation'),
    path('index/', employee_views.employee_index_view, name = 'employee-index-buyer'),
    #path('import/file/', employee_input_for_xl_file_views.employee_import_file_views, name = 'employee-import-file'),
    
    path('ajax-search-resing', employee_views.search_for_resing_employee_view, name = 'ajax_search_employee_resing'),
    path('resing/', employee_views.employee_resign_create_view, name = 'employee-resing-buyer'),
    path('resing-update/<int:pk>', employee_views.employee_update_for_resing_view, name = 'employee-update-resing-buyer'),
    # path('update/<int:id>', designation_views.designation_update_view, name = 'designation-update'),
    # path('delete/<int:pk>', designation_views.designation_delete_view, name = 'designation-delete'),
    # path('ajax_load_department', designation_views.department_load , name = 'ajax_load_department'),
    path('leftee-sheet/create/',employee_views.leftee_sheet_create_view, name = 'leftee-sheet-create-buyer'),
    
 
    path('details/<pk>', employee_views.employee_details_view.as_view(), name = 'employee_details-buyer'),
    path('employee-details', employee_views.single_employee_index_view, name = 'single_employee_details'),
    path('update/<int:pk>', employee_views.employee_update_view, name = 'employee_update-buyer'),
    
    path('delete/<int:pk>', employee_views.employee_delete_view, name = 'employee_delete'),
    path('ajax-search', employee_views.search_employee_view, name = 'ajax_search_employee'),
    path('employee-user-profile', employee_views.single_employee_index_view , name = 'user_profile'),
    path('employee-user-change-picture', employee_views.user_change_profile_picture , name = 'user_change_picture'),
    # path('ajax-thana', employee_views.load_thana , name = 'ajax_load_thanas'),
    path('load-designations/', employee_views.load_designation, name='hr-app-load-designation'),
    path('load-attendance-device/', employee_views.branch_attendance_device_load, name='branch-attendance-device-load'),
    path('load-shift-name/', employee_views.shift_name_load, name='shift-name-load'),
    path('load-leave_approver/', employee_views.leave_approver_load, name='leave-approver-load'),
    path('designations-wise/employee/', employee_views.load_employee, name='designation-wise-employee-load'),
    
]
apointment_letter_patterns=[
    path('index/', appointment_letter_views.employee_apointment_letter_index_view, name = 'apointment-letter-index-buyer'),
]
employee_id_card_patterns = [
    path('index/', employee_id_card_print_views.employee_id_card_print_view, name = 'id-card-print-buyer'),
]

leave_allocation_patterns = [
    path('index/', leave_views.leave_allocation_index_view, name = 'leave-allocation-index-buyer'),
    path('cerate/', leave_views.leave_allocation_create_view, name = 'leave-allocation-create-buyer'),  

    path('delete/<int:pk>', leave_views.leave_allocation_delete_view, name = 'allocation-delete-buyer'),  
    path('update/<int:pk>', leave_views.leave_allocation_update_view, name = 'allocation-update-buyer'), 

    path('leave_balance/', leave_balance_views.leave_balance_index_view, name = 'leave-balance-index-buyer'), 
    path('allocation-search/', leave_views.search_leave_allocation_view, name ='leave_allocation_search'),

    
]
leave_application_patterns = [
    path('application/applications/', leave_views.leave_application_index_view, name = 'leave-apalications-buyer'),
    path('application/applications_create/', leave_views.leave_application_create_view, name = 'application-create-buyer'),
    path('application/application_update/<int:pk>', leave_views.leave_application_update_view, name = 'leave-application-update-buyer'),
    path('delete/<int:pk>', leave_views.leave_application_delete_view, name = 'leave-application-delete'),
    path('leave-manage/', leave_balance_views.leave_manage_index_view , name = 'leave-manage-index-buyer'),
    path('leave-manage-details-index/<int:pk>', leave_balance_views.leave_manage_details_index_view, name = 'leave_manage_details_index-buyer'),
    path('leave-manage-approved-details-index/<int:pk>', leave_balance_views.leave_manage_approved_details_index_view, name = 'leave_manage_approved_details_index-buyer'),
    path('leave-manage-reject-details-index/<int:pk>', leave_balance_views.leave_manage_reject_details_index_view, name = 'leave_manage_reject_details_index-buyer'),
    # path('application-search/', leave_views.search_leave_application_view, name ='leave_application_search'),

]

department_patterns = [
    path('index/', department_views.department_index_view, name = 'department-index-buyer'),
    path('create/', department_views.department_create_view, name = 'department-create-buyer'),
    path('update/<int:id>', department_views.department_update_view, name = 'department-update-buyer'),
    path('delete/<int:pk>', department_views.department_delete_view, name = 'department-delete'),

    path('ajax_load_branchs', department_views.branchs_load , name = 'ajax_load_branchs'),
    path('ajax-load-department', department_views.department_load , name = 'ajax-load-department'),
    path('dept-search', department_views.search_department_view , name = 'dept_search'),
]

designation_patterns = [
    path('index/', designation_views.designation_index_view, name = 'designation-index-buyer'),
    path('create/', designation_views.designation_create_view, name = 'designation-create-buyer'),
    path('update/<int:id>', designation_views.designation_update_view, name = 'designation-update-buyer'),
    path('delete/<int:pk>', designation_views.designation_delete_view, name = 'designation-delete'),
    path('ajax-load-designation', designation_views.designation_load , name = 'ajax-load-designation'),
    path('designation-search', designation_views.search_designation_view , name = 'designation_search'),
]

working_place_patterns = [
    
    path('index/', working_place_views.working_place_index_view, name = 'working-place-index-buyer'),
    path('create/', working_place_views.working_place_create_view, name = 'working-place-create-buyer'),
    path('update/<int:id>', working_place_views.working_place_update_view, name = 'working-place-update-buyer'),
    path('delete/<int:pk>', working_place_views.working_place_delete_view, name = 'working-place-delete'),
]
absent_report_patterns=[
    path('index/', absent_report_views.absent_reports_index , name = 'absent-report-index-buyer'),
]

attendance_summary_report_patterns=[
    path('attendance-summary-report/index/', attendance_summary_report_views.attendance_summary_reports_index , name = 'buyer-attendance-summary-report-index'),
    path('today-attendance-summary-report/index/', attendance_summary_report_views.today_attendance_summary_reports_index , name = 'buyer-today-attendance-summary-report-index'),   
]
daily_attendance_report_patterns = [
    path('index/', daily_attendance_report_views.daily_attendence_report_index , name = 'buyer-daily-attendance-report-index'),  
]

single_employee_monthly_attendance_report_patterns = [
    path('index/', single_employee_monthly_attendance_report_view.single_employee_monthly_attendence_reports_index , name = 'tow-hour-single-employee-monthly-attendance-report-index'), 
]


payroll_report_patterns = [
    path('salary-sheet/index/', salary_sheet_report_views.salary_sheet_report_views , name = 'payroll-salary-sheet-report-index-buyer'),
    path('leftee/salary-sheet/index/', salary_sheet_report_views.leftee_salary_sheet_report_views , name = 'payroll-leftee-salary-sheet-report-index-buyer'),
    path('new-employee/salary-sheet/index/', salary_sheet_report_views.new_employee_salary_sheet_report_views , name = 'payroll-new-employee-salary-sheet-report-index-buyer'),
    # path('actual/salary-sheet/index/', salary_sheet_report_views.actual_salary_sheet_report_views , name = 'payroll-actual-salary-sheet-report-index'),
    # path('actual/salary-summary/index/', salary_summary_report_views.salary_summary_report , name = 'payroll-salary-summary-report'),
    
    # path('load-designation/', attendence_general_report_views.load_designation, name='load-designation')  
]

payslip_report_patterns=[
    path('payslip-report/index/', payslip_report_views.payslip_reports_index , name = 'payslip-report-index-buyer'),
]


employee_report_patterns = [
    path('index/', employee_report_views.employee_report_index , name = 'employee-report-index-buyer'),  
    path('new-employee-index/', employee_report_views.new_employee_report_index , name = 'new-employee-report-index-buyer'), 
    
]
leftee_employee_report_patterns=[
    path('leftee-employee-report/index/', Leftee_employee_report_views.leftee_employee_report_index , name = 'leftee-employee-report-index-buyer'),
    path('leftee-employee-report-list/index/', Leftee_employee_report_views.leftee_sheet_employee_list_view , name = 'leftee-employee-report-index-list-buyer'),
    
    
]

resing_employee_report_patterns=[
    path('resing-employee-report/index/', resign_employee_report_views.resign_employee_report_index, name = 'resign-employee-report-index-buyer'),
]

salary_sheet_patterns = [
    
    # path('delete/', payroll_views.salary_sheet_delete_view, name = 'salary-sheet-delete'),
    # path('index/', payroll_views.salary_sheet_index_view, name = 'salary-sheet-index'),
    path('create/', payroll_views.salary_sheet_create_view, name = 'salary-sheet-create-buyer'),
    path('new-employee/create/', payroll_views.new_employees_salary_sheet_create_view, name = 'new-employee-leftee-salary-sheet-create-buyer'),
    path('leftee-employee/create/', payroll_views.leftee_employees_salary_sheet_create_view, name = 'leftee-employee-salary-sheet-create-buyer'),
    
    # path('update/<int:pk>', mercy_time_views.mercy_time_update_view, name = 'mercy-time-update'),
    # path('delete/<int:pk>', mercy_time_views.mercy_time_delete_view, name = 'over-time-setup-delete'),
    path('salary-sheet-load-employee/', payroll_views.salary_sheet_load_employee, name='salary-employee-load'),
    path('salary-sheet-load-leftee-employee/<int:month>/<int:year>', payroll_views.salary_sheet_load_leftee_employee, name='salary-leftee-employee-load'),
]

eid_bonus_patterns = [
    path('index/', eid_bonus_views.eid_bonus_index_view, name='eid-bonus-index-buyer'),
    path('search/',eid_bonus_views.search_eid_bonus_view,name='search-eid-bonus'),
    path('delete/',eid_bonus_views.eid_bonus_delete_view,name='eid-bonus-delete-buyer')

]

increment_patterns = [
    path('create/', increment_entry_views.increment_create_view, name='increment-create-buyer'),
    path('index/', increment_entry_views.increment_index_views, name='increment-index-buyer'),
    path('entry/<int:id>', increment_entry_views.employe_wise_increment_entry_views, name='increment-entry-buyer'),
    
]


tow_hour_bank_salary_summary_report_patterns=[
    path('index/', tow_hour_salary_summary_report_views.tow_hour_salary_summary_report, name = 'tow-hour-ot-salary-summary-index-buyer'),
]
tow_hour_bank_salary_report_patterns=[
    path('index/', tow_hour_ot_bank_salary_report_views.tow_hour_ot_bank_salary_report, name = 'tow-hour-ot-bank-salary-buyer'),
]

urlpatterns = [  
    path('dashbord-home/',include(home_pattern)),
    path('attendance_import/',include(attendance_with_import_file_views)),
    path('attendance_log/',include(attendance_log_pattern)),
    path('movement_attendance/',include(movement_attendance_pattern)),
    path('factory-employee/',include(factory_employee_patterns)),
    path('factory-apointment-employee/',include(apointment_letter_patterns)),
    path('factory-employee-id-card/',include(employee_id_card_patterns)),
    path('factory-leave/',include(leave_application_patterns)),
    path('factory-leave-allocation/',include(leave_allocation_patterns)),
    path('factory-department/',include(department_patterns)),
    path('factory-designation/',include(designation_patterns)),
    path('factory-working-place/',include(working_place_patterns)),
    path('factory-absent-report/',include(absent_report_patterns)),
    path('factory-absent-summary-report/',include(attendance_summary_report_patterns)),
    path('factory-daily-attendance-report/',include(daily_attendance_report_patterns)),
    path('factory-single-employee-monthly-attendance-report/',include(single_employee_monthly_attendance_report_patterns)),
    path('factory-payroll-salary-report/',include(payroll_report_patterns)),
    path('factory-pyslip/',include(payslip_report_patterns)),
    path('factory-employee-report/',include(employee_report_patterns)),
    path('factory-leftee-report/',include(leftee_employee_report_patterns)),
    path('factory-resing/',include(resing_employee_report_patterns)),
    path('factory-payroll/',include(salary_sheet_patterns)),
    path('factory-eid-bonus/',include(eid_bonus_patterns)),
    path('factory-increment/',include(increment_patterns)),
    path('factory-salary-summary/',include(tow_hour_bank_salary_summary_report_patterns)),
    path('factory-bank-salary/',include(tow_hour_bank_salary_report_patterns)),
    
    
    
]