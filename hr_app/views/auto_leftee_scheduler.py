import schedule
import time
import os,sys
import django
from datetime import datetime,timedelta
import pytz
from django.utils.timezone import now

sys.path.append('/home/odelltech/ally.odelltech.com')#change the path at server
# sys.path.append(r'D:\ally_29_10_2025')
# Set Django settings module (adjust if different)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'odell_hrm_project.settings')

# Setup Django
django.setup()
 
# Step 2: Import models and global function
from hr_app.models import employee_models,holiday_setup_models
from hr_app.views import global_function
from attendance_app.models import attendance_log_models,roaster_plan_models
from django.db.models import Max

 
# Step 5: Define the task function
def generate_leftee_sheets(number_of_days=11, process='continuous'):
    leftee_log = 'leftee_log'
    log_file_path = os.path.join(leftee_log, 'leftee.txt')
 
    os.makedirs(leftee_log, exist_ok=True)
 
    
    with open(log_file_path, 'a', encoding='utf-8') as f:
        f.write(f"[{now()}] 🔄 Starting Leftee Sheet Generation...\n")

 
    try:
        today = now()
       
        year = today.year
        month = today.month
        created_count = 0
        
        # Filter employees with running status and excluding some branches
        employees=employee_models.Employees.objects.filter(emplyment_status='running').exclude(branch__id__in=[18, 19])
        # employees=employee_models.Employees.objects.filter(emplyment_status='running', branch__id=18)

        for employee in employees:
            
            if employee.salary_mode == 'regular':
               
                if global_function.continue_ten_days_absent(employee, number_of_days):
                    if employee_models.LefteeSheet.objects.filter(employee=employee).exists():
                        continue
                    start_date = today - timedelta(days=34)
                    end_date = today

                    last_attendance_date = attendance_log_models.AttendanceLogs.objects.filter(
                        employee=employee,
                        date__range=(start_date, end_date)
                    ).aggregate(
                        max_date=Max('date')
                    )['max_date']
                    leftee_date=last_attendance_date +timedelta(days=1)
                    if employee.duty_mode == "roasting":
                        holidays_date = roaster_plan_models.RoastingPlans.objects.filter(
                            group__employee=employee,
                            date__range=(start_date, end_date)
                        ).values_list('date', flat=True)
                    else:
                        holidays_date = holiday_setup_models.Holidays.objects.filter(
                            branch=employee.branch,
                            date__range=(start_date, end_date)
                        ).values_list('date', flat=True)
                    if leftee_date in holidays_date:
                        leftee_date=leftee_date + timedelta(days=1)

                    employee_models.LefteeSheet.objects.create(
                        employee=employee,
                        department=employee.department,
                        designation=employee.designation,
                        mother_organization=employee.mother_organization,
                        sister_organization=employee.sister_organization,
                        branch=employee.branch,
                        year=year,
                        month=month,
                        process=process,
                        number_of_days=number_of_days,
                        leftee_date=leftee_date
                    )
                    created_count += 1
    
        print(f" ✅ Leftee sheets created: {created_count}")
        
        with open(log_file_path, 'a', encoding='utf-8') as f:
            f.write(f" ✅ Leftee sheets created: {created_count}\n")
     
    except Exception as e:
        print(f"❌ Error: {e}")
        

generate_leftee_sheets(number_of_days=11, process='continuous')
 
 

 