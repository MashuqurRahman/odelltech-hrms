from math import ceil, floor
from hr_app.models import leave_models,employee_models,movement_models
import datetime 
from datetime import datetime
import calendar
from datetime import date
from datetime import date
from django.db.models import Sum,Count
from calendar import monthrange
import datetime
from hr_app.models import holiday_setup_models, employee_models, leave_models
from attendance_app.models import attendance_log_models,working_shift_setup_models
from payroll_app.models import over_time_models

def notifications(request):
    user=request.user
    leave_approvals=0
    movement_approvals=0
    all_messages=0
    causes_is_answered =0
    causes_is_not_ans = 0
    employee_show_causes = 0
    try:
        approver= employee_models.Employees.objects.get(user=user)
    except:
        pass
    try:
        leave_approver=leave_models.LeaveAplications.objects.filter(approver=approver,status='pending')
        for item in leave_approver:
            leave_approvals=leave_approvals+1
    except:
        pass
    try:
        movement_pending=movement_models.Movements.objects.filter(approver=approver,status='pending')
        for item in movement_pending:
            movement_approvals=movement_approvals+1
    except:
        pass

    all_messages=leave_approvals+movement_approvals
    context={
        'leave_approvals':leave_approvals,
        'movement_approvals':movement_approvals,
        'all_messages':all_messages,  
        }
    return context