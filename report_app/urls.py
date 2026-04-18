
from django.urls import path,include
from .views import attedance_general_report_views,salary_sheet_report_views, daily_attendance_report_views, employee_report_views, late_summary_report_views, holidays_attendance_report_views, leave_audit_report_views, single_employee_leave_report_views,movement_report_views, show_causes_report_views, single_employee_monthly_attendance_report_view, leave_balance_report_views,night_bonus_report_views,eid_bonus_report_views,attendance_bonus_report_views,intime_outtime_missing_report_views,Leftee_employee_report_views,absent_report_views,salary_costing_report_views,employee_user_report_views,bank_salary_report_views,today_absent_report_views,today_present_report_views,attendance_summary_report_views,ot_summary_report_views,ot_holder_employee_report_views,payslip_report_views,resign_employee_report_views,increment_report_views, multiple_employee_monthly_attendance_report_views, salary_summary_report_views,working_hour_control_report_views,single_employee_leave_balance_report_views,eid_bonus_bank_sheet_views, eid_bonus_summary_views,single_employee_increment_reports_views,line_wise_ot_report_views,intime_outtime_entry_report_views,monthly_absent_summary_report_views,employee_skills_report_views,el_payment_report_views,wages_gazette_23_views,emlployee_projections_report_views,salary_comparison_report,ot_holder_and_ot_holder_employee_report_views,highest_ot_holder_report_views,present_report_views,tax_report_views,extra_ot_payment_report_views





attendance_general_report_patterns = [
    path('index/', attedance_general_report_views.attendance_general_reports_index , name = 'attendance-general-report-index'),
]

payroll_report_patterns = [
    path('salary-sheet/index/', salary_sheet_report_views.salary_sheet_report_views , name = 'payroll-salary-sheet-report-index'),
    path('salary-sheet/index/mode/', salary_sheet_report_views.salary_sheet_create_mode_report_views , name = 'payroll-salary-sheet-report-index-mode'),
    path('leftee/salary-sheet/index/', salary_sheet_report_views.leftee_salary_sheet_report_views , name = 'payroll-leftee-salary-sheet-report-index'),
    path('new-employee/salary-sheet/index/', salary_sheet_report_views.new_employee_salary_sheet_report_views , name = 'payroll-new-employee-salary-sheet-report-index'),
    path('actual/salary-sheet/index/', salary_sheet_report_views.actual_salary_sheet_report_views , name = 'payroll-actual-salary-sheet-report-index'),
    path('head-office/salary-sheet/index/', salary_summary_report_views.salary_head_office_summary_report , name = 'head-office-salary-summary-report'),
    path('actual/salary-summary/index/', salary_summary_report_views.salary_summary_report , name = 'payroll-salary-summary-report'),
    path('actual/line-wise-salary-summary/index/', salary_summary_report_views.salary_summary_line_wise_report , name = 'payroll-line-wise-salary-summary-report'),
    path('partial/salary-summary/index/', salary_summary_report_views.partial_salary_summary_report , name = 'partial-salary-summary-report'),
    path('partial-salary-sheet/index/', salary_sheet_report_views.partial_salary_sheet_report_views , name = 'partial-salary-sheet-report-index'),
    path('tax/index/', tax_report_views.tax_report_views , name = 'tax-report-index'),
    
    
    # path('load-designation/', attendence_general_report_views.load_designation, name='load-designation')  
]
night_bonus_report_patterns=[
    path('night-bonus-report/index/', night_bonus_report_views.night_bonus_reports_index , name = 'night-bonus-report-index'),
    
]


daily_attendance_report_patterns = [
    path('index/', daily_attendance_report_views.daily_attendence_report_index , name = 'daily-attendance-report-index'),  
]
working_hour_control_report_patterns = [
    path('index/', working_hour_control_report_views.working_hour_control_report_index , name = 'working-hour-control-report-index'),  
    path('index/thu_to_fri/', working_hour_control_report_views.working_hour_control_report_index_thu_to_fri , name = 'working-hour-control-report-index_thu_to_fri'),  
    path('attendance/index/', working_hour_control_report_views.attendance_working_hour_control_view_index , name = 'working-hour-control-views-index'),  
    path('attendance/index/thu_to_fri/', working_hour_control_report_views.attendance_working_hour_control_view_index_thu_to_fri , name = 'working-hour-control-views-index_thu_to_fri'),  

    
]
employee_report_patterns = [
    path('index/', employee_report_views.employee_report_index , name = 'employee-report-index'), 
    path('ot-holder-and-non-holder/',ot_holder_and_ot_holder_employee_report_views.employee_report_ot_holder_and_non_ot_holder_index , name = 'employee-report-ot_holder_and_non_ot_holder-index'), 
    path('employee-salary-mode/', employee_report_views.employee_salary_mode_report_index , name = 'employee-salary-mode-report-index'),   
    path('new-employee-index/', employee_report_views.new_employee_report_index , name = 'new-employee-report-index'), 
    path('employee-skill/', employee_skills_report_views.employee_skill_reports_index , name = 'employee-skill-report'), 
    path('load-skill-process/', employee_skills_report_views.report_skill_process_load , name = 'load-employee-skill-process'), 
    path('employee-grade/', employee_report_views.employee_report_grade_index , name = 'employee-report-grade'), 
    path('employee-bgmea/', employee_report_views.employee_report_bgmea_index , name = 'employee-report-bgmea'), 
    path('employee-projection/', emlployee_projections_report_views.employee_projections_report , name = 'employee-report-projection'), 
    
]

late_summary_report_patterns = [
    path('index/', late_summary_report_views.late_summary_report_views , name = 'late-summary-report-index'),  
]

holiday_attendance_report_patterns = [
    path('index/', holidays_attendance_report_views.holidays_attendance_report_views , name = 'holidays-attendance-report-index'),  
]

leave_audit_report_patterns = [
    path('index/', leave_audit_report_views.leave_audit_report_views , name = 'leave-audit-report-index'), 
    path('single/employee/', single_employee_leave_report_views.single_employee_leave_audit_report_views , name = 'single-employee-leave-audit-report-index'),
    path('leave-summary', leave_audit_report_views.monthly_leave_summary_report_views , name = 'monthly-leave-report-summary'), 
     
]
movement_report_patterns = [
    path('index/', movement_report_views.movement_report_views , name = 'movement-report-index'), 

    

]
employee_user_report_patterns = [
    path('index/', employee_user_report_views.employee_user_list , name = 'employee-user-name-index'), 

]

show_causes_report_patterns = [
    path('index/', show_causes_report_views.show_causes_report_views , name = 'show-causes-report-index'), 
  
]

single_employee_monthly_attendance__report_patterns = [
    path('index/', single_employee_monthly_attendance_report_view.single_employee_monthly_attendence_reports_index , name = 'single-employee-monthly-attendance-report-index'), 
    path('index/multiple/', single_employee_monthly_attendance_report_view.single_employee_multiple_monthly_attendence_reports_index , name = 'single-employee-multiple-monthly-attendance-report-index'), 
    path('index/deshboard/', single_employee_monthly_attendance_report_view.deshboard_single_employee_monthly_attendence_reports_index, name = 'deshboard-single-employee-monthly-attendance-report-index'), 
    
 
]

multiple_employee_monthly_attendance_report_patterns = [
    path('index/', multiple_employee_monthly_attendance_report_views.multiple_employee_monthly_attendence_reports_index , name = 'multiple_employee_monthly_attendance_report_index'), 
    path('multiple/index/', multiple_employee_monthly_attendance_report_views.multiple_employee_monthly_attendence_with_row_data_reports_index , name = 'multiple_employee_monthly_attendance_with_row_data_report_index'), 
 
]
multiple_employee_wages_report_patterns = [
    path('index/', wages_gazette_23_views.multiple_employee_wages_reports_index , name = 'multiple_employee_wages_report_index'), 
 
]

leave_balance_report_patterns = [
    path('index/', leave_balance_report_views.leave_balance_report_views
 , name = 'leave-balance-report-index'), 
 
]

eid_bonus_report_patterns=[
    path('eid-bonus-report/index/', eid_bonus_report_views.eid_bonus_reports_index , name = 'eid-bonus-report-index'),
    
]
attendance_bonus_report_patterns=[
    path('attendance-bonus-report/index/', attendance_bonus_report_views.attendance_bonus_reports_index , name = 'attendance-bonus-report-index'),
    
]
absent_report_patterns=[
    path('absent-report/index/', absent_report_views.absent_reports_index , name = 'absent-report-index'),
    path('present-report/index/', present_report_views.present_reports_index , name = 'present-report-index'),
    path('problematic/index/', present_report_views.problematic_attendance_index , name = 'problematic-report-index'),
    path('absent-report-summary/index/', monthly_absent_summary_report_views.absent_summary_reports_index , name = 'absent-report-summary'),
    
]
attendance_summary_report_patterns=[
    path('attendance-summary-report/index/', attendance_summary_report_views.attendance_summary_reports_index , name = 'attendance-summary-report-index'),
    path('today-attendance-summary-report/index/', attendance_summary_report_views.today_attendance_summary_reports_index , name = 'today-attendance-summary-report-index'),
    path('today-depart-summary-report/index/', attendance_summary_report_views.today_attendance_summary_department_reports_index , name = 'today-attendance-summary-depart-index'),
    
    
]
ot_summary_report_patterns=[
    path('ot-summary-report/index/', ot_summary_report_views.ot_summary_reports_index , name = 'ot-summary-report-index'),
    
]
line_wise_ot_report_patterns=[
    path('line-wise-ot-report/index/', line_wise_ot_report_views.line_wise_ot_report_index , name = 'line-wise-ot-report'),
    path('line-wise-ot-summary-report/index/', line_wise_ot_report_views.line_wise_ot_summary_report_index, name = 'line-wise-summary-ot-report'),
    
]

ot_holder_employee_report_patterns=[
    path('ot-holder-report/index/', ot_holder_employee_report_views.ot_holder_employee_reports_index , name = 'ot-holder-employee-report-index'),
    path('highest-ot-holder-report/index/', highest_ot_holder_report_views.highest_ot_holder_report_index , name = 'highest-ot-holder-report-index'),
    
]
payslip_report_patterns=[
    path('payslip-report/index/', payslip_report_views.payslip_reports_index , name = 'payslip-report-index'),
]

perday_salary_costing_report_patterns=[
    path('salary-costing-report/index/', salary_costing_report_views.salary_costing_reports_index , name = 'salary-costing-report-index'),
    
]
leftee_employee_report_patterns=[
    path('leftee-employee-report/index/', Leftee_employee_report_views.leftee_employee_report_index , name = 'leftee-employee-report-index'),
    path('leftee-employee-report/letter/', Leftee_employee_report_views.leftee_employee_letter_index , name = 'leftee-employee-report-letter'),
    path('leftee-employee-report-list/index/', Leftee_employee_report_views.leftee_sheet_employee_list_view , name = 'leftee-employee-report-index-list'),
    path('leftee-employee-report/letter/<int:id>', Leftee_employee_report_views.leftee_employee_1st_letter , name = 'leftee-letter-1st'),
    path('leftee-employee-report/letter_2nd/<int:id>', Leftee_employee_report_views.leftee_employee_2nd_letter , name = 'leftee-letter-2nd'),
    path('leftee-employee-report/letter_3rd/<int:id>', Leftee_employee_report_views.leftee_employee_3rd_letter , name = 'leftee-letter-3rd'),
    
]

resing_employee_report_patterns=[
    path('resing-employee-report/index/', resign_employee_report_views.resign_employee_report_index, name = 'resign-employee-report-index'),
]


bank_salary_report_patterns=[
    path('bank-salary-report/index/', bank_salary_report_views.bank_salary_report, name = 'bank-salary-report-index'),
    path('partial-salary-bank-report/index/', bank_salary_report_views.partial_salary_bank_report, name = 'partial-salary-bank-report-index'),
    path('remaining-bank-salary-report/index/', bank_salary_report_views.remaining_bank_salary_report, name = 'remaining-bank-salary-report-index'),
    path('bank-salary-final-report/index/', bank_salary_report_views.final_bank_salary_report, name = 'bank-salary-final-report-index'),

    
]
today_absent_report_patterns=[
    path('today-absent-report/index/', today_absent_report_views.today_absent_reports_index, name = 'today-absent-report-index'), 
]
today_present_report_patterns=[
    path('today-present-report/index/', today_present_report_views.today_present_reports_index, name = 'today-present-report-index'), 
]
increment_report_patterns=[
    path('increment-report/index/', increment_report_views.increment_report_index, name = 'increment-report-index'), 
    path('increment-report/final/index/', increment_report_views.increment_report_final_index, name = 'increment-final-report-index'), 
]

intime_outtime_missing_report_patterns=[
    path('intime_outtime_missing/index/', intime_outtime_missing_report_views.intime_outtime_index , name = 'intime_outtime_index'),
    path('intime_outtime_missing/report/', intime_outtime_missing_report_views.intime_outtime_report_index , name = 'intime_outtime_report_index'),
    path('update/<int:id>',intime_outtime_missing_report_views.Intime_Outtime_Missing_update_view,name='intime_outtime_update'),
    path('date-input/',intime_outtime_missing_report_views.intime_outtime_form_selection,name='intime_outtime_form_selection'),
    path('entry-report/',intime_outtime_entry_report_views.intime_outtime_entry_report,name='entry-report'),
    path('entry-report-summary/',intime_outtime_entry_report_views.intime_outtime_entry_summary_report,name='entry-report-summary'),
    
]
leave_balance_report_patterns=[
    path('index/', single_employee_leave_balance_report_views.single_employee_leave_balance_reports_index, name = 'single-leave-balance-report'), 
    path('index-details/', single_employee_leave_balance_report_views.single_employee_leave_balance_reports_details_index, name = 'single-leave-balance-report-details'), 
    
]

eid_bank_salary_report_patterns=[
    path('eid-bonus-bank-sheet/', eid_bonus_bank_sheet_views.eid_bonus_bank_salary_report, name = 'eid-bonus-bank-sheet'),
    path('eid-bonus-summary-head-office/', eid_bonus_summary_views.eid_bonus_head_office_summary_report, name = 'eid-bonus-Summary-head-office'),
    path('eid-bonus-summary-sheet/', eid_bonus_summary_views.eid_bonus_summary_report, name = 'eid-bonus-Summary'),
    path('eid-bonus-final-bank-sheet/', eid_bonus_bank_sheet_views.eid_bonus_final_bank_salary_report, name = 'eid-bonus-final-bank-sheet'),
    
]
single_employee_increment_report_patterns=[
    path('single-employee-increment/', single_employee_increment_reports_views.single_employee_increment_reports_index, name = 'singel-employee-incremnt-report'),
    
]
el_report_patterns=[
    path('el-payment-sheet/', el_payment_report_views.el_payment_report_index, name = 'el-paymant-sheet'),
    
]
extra_payment_patterns=[
    path('extra-payment-sheet/', extra_ot_payment_report_views.extra_payment_report_views, name = 'extra-paymant-sheet'),
    path('extra-payment-sheet/bank/', extra_ot_payment_report_views.extra_payment_report_bank_sheet_views, name = 'extra-paymant-bank-sheet'),
    
]
salary_comparison_patterns=[
    path('salary-comparison-report/', salary_comparison_report.salary_comparison_report_view
, name = 'salary-comparison'),
    
]
urlpatterns = [
    path('attendance-general/', include(attendance_general_report_patterns)),
    path('payroll/', include(payroll_report_patterns)),
    path('daily-attendance/', include(daily_attendance_report_patterns)),
    path('employee/', include(employee_report_patterns)),
    path('late-summary/', include(late_summary_report_patterns)),
    path('holiday-attendance/', include(holiday_attendance_report_patterns)),
    path('leave-audit/', include(leave_audit_report_patterns)),
    path('leave-balance/', include(leave_balance_report_patterns)),
    path('movement/', include(movement_report_patterns)),
    path('show-causes/', include(show_causes_report_patterns)),
    path('monthly-attendance-single-employee/', include(single_employee_monthly_attendance__report_patterns)),
    path('monthly_attendance_multiple_employee/', include(multiple_employee_monthly_attendance_report_patterns)),
    path('attendance-general/', include(attendance_general_report_patterns)),
    path('payroll/', include(payroll_report_patterns)),
    path('night-bonus/',include(night_bonus_report_patterns)),
    path('eid-bonus/',include(eid_bonus_report_patterns)),
    path('attendance-bonus/',include(attendance_bonus_report_patterns)),
    path('intime-outtime-missing/',include(intime_outtime_missing_report_patterns)),
    path('absent-report/',include(absent_report_patterns)),
    path('leftee-report/',include(leftee_employee_report_patterns)),
    path('salary-costing/',include(perday_salary_costing_report_patterns)),
    path('employee-user-name-report/',include(employee_user_report_patterns)),
    path('bank-salary-sheet/',include(bank_salary_report_patterns)),
    path('today-absent-report/',include(today_absent_report_patterns)),
    path('today-present-report/',include(today_present_report_patterns)),
    path('attendance-summary-report/',include(attendance_summary_report_patterns)),
    path('ot-summary-report/',include(ot_summary_report_patterns)),
    path('ot-holder-employee-report/',include(ot_holder_employee_report_patterns)),
    path('payslip-report/',include(payslip_report_patterns)),
    path('resign-report/',include(resing_employee_report_patterns)),
    path('increment-report/',include(increment_report_patterns)),
    path('leave-balance/',include(leave_balance_report_patterns)),
    path('working-hour-control/',include(working_hour_control_report_patterns)),
    path('eid-bonus-bank/',include(eid_bank_salary_report_patterns)),
    path('increment/',include(single_employee_increment_report_patterns)),
    path('line-wise-ot/',include(line_wise_ot_report_patterns)),
    path('EL/',include(el_report_patterns)),
    path('wages-23/',include(multiple_employee_wages_report_patterns)),
    path('salary-comparison/',include(salary_comparison_patterns)),
    path('extra-payment/',include(extra_payment_patterns)),
    
    
]