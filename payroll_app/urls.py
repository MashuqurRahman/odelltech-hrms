from django.urls import path,include
from payroll_app.views import benefit_views,promotion_views,over_time_views,mercy_time_views,payroll_views,atttendance_bonus_views,eid_bonus_views,night_bonus_views,increment_entry_views, new_attendance_bonous_views,lunch_bill_views,personal_loan_views,advance_salary_views,night_ot_views,el_payment_views,final_settlement_views,tiffin_bill_views,additional_salary_views,salary_update_views,extra_ot_payment_views, salary_rules_views
from report_app.views import bank_salary_report_views


benefit_type_patterns = [
    
    path('index/', benefit_views.benefites_type_index_view, name = 'benefit-type-index'),
    path('create/', benefit_views.benefit_type_create_view, name = 'benefit-type-create'),
    path('update/<int:pk>', benefit_views.benefites_type_update_view, name = 'benefit-type-update'),
    path('delete/<int:pk>', benefit_views.benefites_type_delete_view, name = 'benefit-type-delete'),
    path('benefit_type_search/',benefit_views.search_benefit_type_view,name='benefit-type-search'),
]
benefites_patterns = [
    
    path('index/', benefit_views.benefites_index_view, name = 'benefites-index'),
    path('create/', benefit_views.benefites_create_view, name = 'benefites-create'),
    path('update/<int:pk>', benefit_views.benefites_update_view, name = 'benefites-update'),
    path('delete/<int:pk>', benefit_views.benefites_delete_view, name = 'benefites-delete'),
    path('load-benefit-type/', benefit_views.benefit_type_load, name='benefit-type-load'),
    path('search-benefites/',benefit_views.search_benefites_view, name='benefites-search'),
    path('load-benefit_type/',benefit_views.load_benefit_type,name='load-benefit-type')
]
promotion_patterns = [
    
    path('index/', promotion_views.promotion_create_index_views, name = 'promotion-index'),
    path('create/', promotion_views.promotion_create_view, name = 'promotion-create'),
    path('promition/index',promotion_views.promotion_index_view, name='promotion-index-list'),
    #path('update/<int:pk>', benefit_views.benefites_type_update_view, name = 'benefit-type-update'),
    # path('delete/<int:pk>', benefit_views.benefites_type_delete_view, name = 'benefit-type-delete'),
    path('load-employee/', promotion_views.load_employee, name='employee-load'),
   
    path('load-employee-from-department/', promotion_views.load_employee_from_department, name='employee_load_from_department'),
]
over_time_patterns = [
    path('index/', over_time_views.over_time_setup_index_view, name = 'over-time-setup-index'),
    path('create/', over_time_views.over_time_setup_create_view, name = 'over-time-setup-create'),
    path('update/<int:pk>', over_time_views.over_time_setup_update_view, name = 'over-time-setup-update'),
    path('over-time/delete/<int:pk>', over_time_views.over_time_setup_delete_view, name = 'over-time-setup-delete'),
    path('search-over_time/',over_time_views.search_over_time_setup_view,name='over-time-search')
]
mercy_time_patterns = [
    path('index/', mercy_time_views.mercy_time_index_view, name = 'mercy-time-index'),
    path('create/', mercy_time_views.mercy_time_create_view, name = 'mercy-time-create'),
    path('update/<int:pk>', mercy_time_views.mercy_time_update_view, name = 'mercy-time-update'),
    path('delete/<int:pk>', mercy_time_views.mercy_time_delete_view, name = 'mercy-time-setup-delete'),
   
]
final_settlement_patterns = [
    path('create/', final_settlement_views.final_settlemant_index_view, name = 'final-settlement-create'),
    path('calculations/', final_settlement_views.final_settlement_calculations_view, name = 'final-settlement-calculations'),
    path('index/', final_settlement_views.final_settlemant_create_index_view, name = 'final-settlement-index'),
    path('delete/<int:pk>', final_settlement_views.final_settlemant_delete_view, name = 'final-settlement-delete'),
    path('doc/<int:pk>', final_settlement_views.final_settlemant_doc_print_view, name = 'final-settlement-doc'),
    
    # path('create/', mercy_time_views.mercy_time_create_view, name = 'mercy-time-create'),
    # path('update/<int:pk>', mercy_time_views.mercy_time_update_view, name = 'mercy-time-update'),
    # path('delete/<int:pk>', mercy_time_views.mercy_time_delete_view, name = 'mercy-time-setup-delete'),
   
]

salary_sheet_patterns = [
    
    path('delete/', payroll_views.salary_sheet_delete_view, name = 'salary-sheet-delete'),
    
    path('submission/', payroll_views.salary_sheet_submission_view, name = 'salary-sheet-submission'),
    path('index/', payroll_views.salary_sheet_index_view, name = 'salary-sheet-index'),
    path('index/submission/', payroll_views.salary_sheet_submission_index_view, name = 'submission_salary-sheet-index'),
    
    path('manual/salary/', payroll_views.manual_salary_sheet_create_view, name = 'salary-sheet-manual'),
    path('manual/salary/new-employee/', payroll_views.new_employee_manual_salary_sheet_create_view, name = 'new-employee-salary-sheet-manual'),
    
    path('manual/leftee/salary/', payroll_views.manual_leftee_employees_salary_sheet_create_view, name = 'manual-leftee-salary-sheet-manual'),
    
    path('create/', payroll_views.salary_sheet_create_view, name = 'salary-sheet-create'),
    path('new-employee/create/', payroll_views.new_employees_salary_sheet_create_view, name = 'new-employee-leftee-salary-sheet-create'),
    path('leftee-employee/create/', payroll_views.leftee_employees_salary_sheet_create_view, name = 'leftee-employee-salary-sheet-create'),
    path('partial-salary/create/', payroll_views.partial_salary_sheet_create_view, name = 'partial-salary-sheet-create'),
    path('new-employee-partial-salary/create/', payroll_views.new_employees_partial_salary_sheet_create_view, name = 'new-employee-partial-salary-sheet-create'),
    
    path('partial-index/', payroll_views.partial_salary_sheet_index_view, name = 'partial-salary-sheet-index'),
    path('partial-delete/', payroll_views.partial_salary_sheet_delete_view, name = 'partial-salary-sheet-delete'),
    # path('update/<int:pk>', mercy_time_views.mercy_time_update_view, name = 'mercy-time-update'),
    # path('delete/<int:pk>', mercy_time_views.mercy_time_delete_view, name = 'over-time-setup-delete'),
    path('salary-sheet-load-employee/', payroll_views.salary_sheet_load_employee, name='salary-employee-load'),
    path('salary-sheet-load-leftee-employee/<int:month>/<int:year>', payroll_views.salary_sheet_load_leftee_employee, name='salary-leftee-employee-load'),
    path('night-tiffin-index/', payroll_views.night_tiffin_create_salary_sheet_views, name = 'night-tiffin-create'),
    path('dibursement/retrieve/', payroll_views.dibursement_bank_salary_crud, name = 'dibursement-crud'),
    path('salary/retrieve/<int:pk>', payroll_views.salary_sheet_retrieve_view, name = 'salary-retrieve'),
    path('salary/employee/wise', salary_update_views.salary_update_employee_wise_view, name = 'salary-employee-wise-update'),
    path('salary/arrear/wise', salary_update_views.salary_arrear_employee_wise_view, name = 'salary-arrear-employee-wise'),
    path('salary/update/', salary_update_views.salary_update_view, name = 'salary-update'),
    path('salary/arrear/', salary_update_views.salary_arrear_view, name = 'salary-arrear'),
     path('load-employee-manual-salary/', promotion_views.load_employee_manual_salary, name='manual-salary-employee-load'),
    
   
]

attendance_bonus_patterns = [
    path('index/', atttendance_bonus_views.attendance_bonus_index_view, name='attendance-bonus-index'),
    path('search/',atttendance_bonus_views.search_attendance_bonus_view,name='search-atttendance-bonus')

]
eid_bonus_patterns = [
    path('index/', eid_bonus_views.eid_bonus_index_view, name='eid-bonus-index'),
    path('search/',eid_bonus_views.search_eid_bonus_view,name='search-eid-bonus'),
    path('delete/',eid_bonus_views.eid_bonus_delete_view,name='eid-bonus-delete'),
    path('eid-index/',eid_bonus_views.eid_bonus_reports_index, name='supperuser-eid-bonus-index'),
    path('eid-edit-index/',eid_bonus_views.eid_bonus_reports_edit_index, name='supperuser-eid-bonus-eidt-index'),
    path('eid-update-index/<int:id>',eid_bonus_views.eid_bonus_update_view, name='supperuser-eid-bonus-update-index'),
    
    

]
night_bonus_patterns = [
    path('index/', night_bonus_views.night_bonus_index_view, name='night-bonus-index'),
    path('tiffin/index/', tiffin_bill_views.tiffin_bill_index_view, name='tiffin-bill-index'),
    # path('submit/', night_bonus_views.night_bill_submit_view, name='night-bonus-submit'),
    path('el/old-data/', el_payment_views.el_paymant_old_data_view, name='el-old-data'),
    path('el/create/', el_payment_views.el_paymant_calculations_view, name='el-create'),
    path('el/index/', el_payment_views.el_paymant_index_view, name='el-index'),
    path('el/delete/,<int:pk>', el_payment_views.el_paymant_delete_view, name='el-delete'),
    path('el/manual/create/', el_payment_views.el_paymant_manual_entry_view, name='el-manual-create'),
    path('el/index-mode/', el_payment_views.el_paymant_salary_sheet_view, name='el-index-mode'),
    path('el/index-mode/submit/', el_payment_views.el_paymant_salary_submission_view, name='el-index-mode-submit'),
    
    
]
night_ot_time_deduct_patterns = [
    path('create/', night_ot_views.night_ot_deduct_time_create_view, name='night-ot-create'),
    path('index/', night_ot_views.night_ot_deduct_time_index_view, name='night-ot-index'),
    path('update/<int:id>', night_ot_views.night_ot_deduct_time_update_view, name='night-ot-update'),
    path('delete/<int:pk>', night_ot_views.night_ot_deduct_time_delete_view, name='night-ot-delete'),
    path('night-ot/create/', night_ot_views.night_ot_deducations_log_create_view, name='night-ot-create-log'),
    
]
increment_patterns = [
    path('create/', increment_entry_views.increment_create_view, name='increment-create'),
    path('index/', increment_entry_views.increment_index_views, name='increment-index'),
    path('entry/<int:id>/<int:special>', increment_entry_views.employe_wise_increment_entry_views, name='increment-entry'),
    path('special-create/', increment_entry_views.special_increment_create_view, name='special-increment-create'),
    path('special-index/', increment_entry_views.special_increment_index_views, name='special-increment-index'),
    path('increment/index',increment_entry_views.increment_index_views_befor_entry,name='all-increment-index'),
    path('delete/<int:pk>/',increment_entry_views.increment_delete_view,name='increment-delete'),
    path('user/approval/index/', increment_entry_views.increment_approval_users_index, name='increment_approval_user_index'),
    path('user/approval/create/', increment_entry_views.increment_approval_users_create, name='increment_approval_user_create'),
    path('user/approval/update/<int:pk>/', increment_entry_views.increment_approval_users_update, name='increment_approval_user_update'),
    path('user/approval/delete/<int:pk>/', increment_entry_views.increment_approval_user_delete, name='increment_approval_user_delete'),
    path('approval/index/', increment_entry_views.increment_approval_index, name='increment_approval_index'),
    path('approval/create/', increment_entry_views.increment_approval_create, name='increment_approval_create'),
    path('approval/update/<int:pk>/', increment_entry_views.increment_approval_update, name='increment_approval_update'),
    path('approval/delete/<int:pk>/', increment_entry_views.increment_approval_delete, name='increment_approval_delete'),
    path('approval/request/index/<int:pk>/', increment_entry_views.increment_requests_view, name='increment_approval_request_index'),
    path('ajax/approval-level-load', increment_entry_views.approval_level_load,name='ajax_approval_level_load'),
    path('approval-entry-ui/<int:pk>/', increment_entry_views.incremant_approvals_entry_views,name='approval-entry-url'),
    path('approval-entry-index', increment_entry_views.increment_approvals_index_view,name='approval-entry-index'),
    path('approval-entry-index/<int:pk>/', increment_entry_views.increment_level_wise_update,name='approval-level-wise-update'),
    path('enlistment-sister/create/', increment_entry_views.increment_approval_user_sister_create,name='approval-sister-enlistment-create'),
    path('enlistment-sister/index/', increment_entry_views.increment_approval_user_sister_index,name='approval-sister-enlistment-index'),
    path('enlistment-sister/update/<int:pk>', increment_entry_views.increment_approval_user_sister_update,name='approval-sister-enlistment-update'),
    path('enlistment-sister/delete/<int:pk>', increment_entry_views.increment_approval_user_sister_delete,name='approval-sister-enlistment-delete'),
]
lunch_bill_patterns = [
    path('create/', lunch_bill_views.lunch_bill_create_view, name='lunch-bill-create'),
    path('index/', lunch_bill_views.lunch_bill_index_view, name='lunch-bill-index'),
    path('update/<int:id>', lunch_bill_views.lunch_bill_update_view, name='lunch-bill-update'),
    path('delete/<int:pk>', lunch_bill_views.lunch_bill_delete_view, name='lunch-bill-delete'),
]
advance_salary_patterns = [
    path('create/', advance_salary_views.advance_salary_view, name='advance-salary-create'),
    path('index/', advance_salary_views.advance_salary_index_view, name='advance-salary-index'),
    path('update/<int:id>', advance_salary_views.advance_salary_update_view, name='advance-salary-update'),
    path('delete/<int:pk>', advance_salary_views.advance_salary_delete_view, name='advance-salary-delete'),
]
additional_salary_patterns = [
    path('create/', additional_salary_views.additional_salary_create_view, name='additional-salary-create'),
    path('index/', additional_salary_views.additional_salary_index_view, name='additional-salary-index'),
    path('update/<int:id>', additional_salary_views.additional_salary_update_view, name='additional-salary-update'),
    path('delete/<int:pk>', additional_salary_views.additional_salary_delete_view, name='additional-salary-delete'),
]
personal_loan_patterns = [
    path('create/', personal_loan_views.personal_loan_create_view, name='personal-loan-create'),
    path('index/', personal_loan_views.personal_loan_index_view, name='personal-loan-index'),
    path('update/<int:id>', personal_loan_views.persoanl_loan_update_view, name='personal-loan-update'),
    path('delete/<int:pk>', personal_loan_views.personal_loan_delete_view, name='persoanl-loan-delete'),
    path('installment/create/', personal_loan_views.personal_loan_installment_create_view, name='installment-create'),
    path('installment/index/', personal_loan_views.personal_loan_installment_index_view, name='installment-index'),
    path('installment/update/<int:id>', personal_loan_views.persoanl_loan_installment_update_view, name='installment-update'),
    path('installment/delete/<int:pk>', personal_loan_views.personal_loan_installment_delete_view, name='installment-delete'),
    
    
]
new_attendance_bonous_pattern = [
    path('attendance_bonous_mode_index/', new_attendance_bonous_views.attendance_bonous_index_view, name = 'attendance_bonous_mode'),
    path('attendance_bonus_mode_create/', new_attendance_bonous_views.attendance_bonous_create_view, name = 'attendance_bonous_mode_create'),
    path('attendance_bonus_mode_update/<int:id>', new_attendance_bonous_views.attendance_bonous_update_view, name = 'attendance_bonus_mode_update'),
    path('attendance_bonus_mode_delete/<int:id>', new_attendance_bonous_views.attendance_bonous_delete_view, name = 'attendance_bonus_mode_delete'),

    path('attendance_bonus_range_index/', new_attendance_bonous_views.attendance_bonous_range_index_view, name = 'attendance_bonus_range_index'),
    path('attendance_bonus_range_create/', new_attendance_bonous_views.attendance_bonous_range_create_view, name = 'attendance_bonus_range_create'),
    path('attendance_bonus_range_update/<int:id>', new_attendance_bonous_views.attendance_bonous_range_update_view, name = 'attendance_bonus_range_update'),
    path('attendance_bonus_range_delete/<int:id>', new_attendance_bonous_views.attendance_bonous_range_delete_view, name = 'attendance_bonus_range_delete'),

    path('salarywise_designation_index/', new_attendance_bonous_views.salarywise_designation_index_view, name = 'salarywise_designation_index'),
    path('salarywise_designation_create/', new_attendance_bonous_views.salarywise_designation_create_view, name = 'salarywise_designation_create'),
    path('salarywise_designation_update/<int:id>', new_attendance_bonous_views.salarywise_designation_update_view, name = 'salarywise_designation_update'),
    path('salarywise_designation_delete/<int:id>', new_attendance_bonous_views.salarywise_designation_delete_view, name = 'salarywise_designation_delete')
]

salary_disbursepent_patterns = [
     path('bank-salary-report/index/<int:disbursement_view>', bank_salary_report_views.bank_salary_report, name = 'bank-salary-report-index')
]

salary_rules_patterns = [
    path('index/', salary_rules_views.salary_rules_index_view, name='salary_rules_index'),
    path('create/', salary_rules_views.salary_rules_create_view, name='salary_rules_create'),
    path('update/<int:pk>/', salary_rules_views.salary_rules_update_view, name='salary_rules_update'),
    path('delete/<int:pk>/', salary_rules_views.salary_rules_delete_view, name='salary_rules_delete'),
]


extra_ot_payment_patterns=[
    path('create/', extra_ot_payment_views.extra_ot_payment_create_view, name='extra_ot_paymant_create')
]

urlpatterns = [
    path('benefit-type/', include(benefit_type_patterns)),
    path('benefites/', include(benefites_patterns)),
    path('promotion/', include(promotion_patterns)),
    path('over-time-setup/', include(over_time_patterns)),
    path('mercy-time/', include(mercy_time_patterns)),
    path('salary-sheet/', include(salary_sheet_patterns)),
    path('attendance-bonus/',include(attendance_bonus_patterns)),
    path('eid-bonus/',include(eid_bonus_patterns)),
    path('night-bouns/',include(night_bonus_patterns)),
    path('increment/',include(increment_patterns)),
    path('new-attendance-bonous/', include(new_attendance_bonous_pattern)),
    path('lunch-bill/',include(lunch_bill_patterns)),
    path('personal-loan/',include(personal_loan_patterns)),
    path('additional-salary/',include(additional_salary_patterns)),
    path('advance-salary/',include(advance_salary_patterns)),
    path('night-ot/',include(night_ot_time_deduct_patterns)),
    path('settlement/',include(final_settlement_patterns)),
    path('disbursement/', include(salary_disbursepent_patterns)),
    path('extra-payment/', include(extra_ot_payment_patterns)),
    path('salary-rules/', include(salary_rules_patterns))

]
