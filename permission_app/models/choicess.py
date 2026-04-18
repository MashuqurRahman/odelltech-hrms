

permissions_choices = (
    ('hr_employee_add', 'HR Employee : Add'),
    ('hr_employee_index', 'HR Employee : Index'),
    ('hr_employee_update', 'HR Employee : Update'),
    ('hr_employee_view', 'HR Employee : View'),
    ('hr_employee_delete', 'HR Employee : Delete'),
    ('hr_employee_transfer', 'HR Employee : Transfer')
)
merchant_permissions_choices = (
    ('budget_unlock', 'Budget Unlock'),
    ('supplier_pi_manager_approval', 'Supplier Pi Manager Approval'),
    ('payment_request_manager_approval', 'Payment Request Manager Approval'),
    ('advance_adjustment_approval', 'Advance Adjustment Approval'),
   
)
f_nd_b_permissions_choices = (

    ('pi_approvals_for_btb_lc', 'PI Approvals For BTB LC'),
    ('doc_approvals_management', 'Document Approval Mangement'),
    ('advance_adjustment_approval', 'Advance Adjustment Approval'),
    ('f_nd_b_supplier_manage', 'Fnb Supplier Manage'),
    ('f_nd_b_pi_origin_supplier_change', 'Fnb PI Origin Supplier Change'),
    ('archived_doc_change', 'Archived Doc Change'),
    ('btb_settlement_approval', 'BTB Settlement Approval'),

    ('force_loan_unlock', 'Force Loan Unlock'),

   
)

odelltech_permission_choices = (
    ('support_permission', "Support Permission"),
)

commercial_permission_choices = (
    ('export_request_back_to_merchant', "Export Request Back to Merchant"),
)