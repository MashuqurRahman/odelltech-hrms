
from calendar import monthrange
import datetime
from django.shortcuts import render
from attendance_app.models import attendance_log_models,working_shift_setup_models
from hr_app.models import employee_models, designation_models
from ..forms import attendance_report_forms, global_forms
# from hr_app.views import global_function
from report_app.views import global_function
from mother_organization_app.models import branch_models
from django.contrib.auth.decorators import login_required


@login_required
def load_designation(request):
    department_id = request.GET.get('departmentID')
    designation_list = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
    return render(request, 'report_app/attendance_report/designation_dropdown_list_options.html', {'designation_list': designation_list})


@login_required
def attendence_reports_index(request):
    
    if request.user.is_superuser == True:
        search_form = global_forms.SuperUserSearchForms()
        form = attendance_report_forms.SupperUserAttendenceReportForms()
        if request.method == "POST":
            search_form = global_forms.SuperUserSearchForms(request.POST)
            print(search_form)
            form = attendance_report_forms.SupperUserAttendenceReportForms(request.POST)
            if form.is_valid():
                mother_organization=search_form.cleaned_data['mother_organization']
                sister_organization=search_form.cleaned_data['sister_organization']
                branch=search_form.cleaned_data['branch']
                year = int(form.cleaned_data['year'])
                month = int(form.cleaned_data['month'])
                department_name = search_form.cleaned_data['department']
                designation_name = search_form.cleaned_data['designation']

                num_days = monthrange(year, month)[1]
                report_list = []
                # print(branch)
                # company_address = branch_models.Branches.objects.filter(branch=branch)
                # print(company_address)

                if department_name != None and designation_name == None:
                    employess = employee_models.Employees.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,branch__id=branch.id,department__id = department_name.id)
                    
                    for employee in employess:
                        employee_ID = employee.id
                        user_list = []
                        user_list.append(employee.employee_code)
                        user_list.append(employee.name_en)
                        for day in range(1,num_days+1):
                            date = datetime.date(year, month, day)

                            temp=[]
                            if attendance_log_models.AttendanceLogs.objects.filter(employee_id =employee_ID ).filter(in_time__date = date,out_time__date = date,log_deleted = False).exists():
                                query_set=attendance_log_models.AttendanceLogs.objects.filter(employee_id = employee_ID ).filter(in_time__date = date,out_time__date = date,log_deleted = False)
                                for log in query_set:
                                    temp.append(log.in_time)
                                    temp.append(log.out_time)
                                
                                cin = global_function.checkin(temp)
                                cout = global_function.checkout(temp)
                                status = global_function.attendence_status(cin, cout)
                                user_list.append(status['status'])

                            else:
                                user_list.append('A')
                        report_list.append(user_list)
        
                if department_name != None and designation_name != None:
                    employess = employee_models.Employees.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,branch__id=branch.id,department__id = department_name.id, designation__id = designation_name.id)
                
                    for employee in employess:
                        employee_ID = employee.id
                        user_list = []
                        user_list.append(employee.employee_code)
                        user_list.append(employee.name_en)
                        for day in range(1,num_days+1):
                            date = datetime.date(year, month, day)

                            temp=[]
                            if attendance_log_models.AttendanceLogs.objects.filter(employee_id = employee_ID ).filter(in_time__date = date,out_time__date = date,log_deleted = False).exists():
                                query_set=attendance_log_models.AttendanceLogs.objects.filter(employee_id = employee_ID ).filter(in_time__date = date,out_time__date = date,log_deleted = False)
                                for log in query_set:
                                    temp.append(log.in_time)
                                    temp.append(log.out_time)
                                
                                cin = global_function.checkin(temp)
                                cout = global_function.checkout(temp)

                                status = global_function.attendence_status(cin, cout,employee)
                                user_list.append(status['status'])
                            else:
                                user_list.append('A')
                        report_list.append(user_list)

                if department_name == None and designation_name == None:
                    employess = employee_models.Employees.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,branch__id=branch.id,)

                    for employee in employess:
                        employee_ID = employee.id
                        user_list = []
                        user_list.append(employee.employee_code)
                        user_list.append(employee.name_en)
                        for day in range(1,num_days+1):
                            date = datetime.date(year, month, day)

                            temp=[]
                            if attendance_log_models.AttendanceLogs.objects.filter(employee_id = employee_ID).filter(in_time__date = date,out_time__date = date,log_deleted = False).exists():
                                query_set=attendance_log_models.AttendanceLogs.objects.filter(employee_id = employee_ID ).filter(in_time__date = date,out_time__date = date,log_deleted = False)
                                for log in query_set:
                                    temp.append(log.in_time)
                                    temp.append(log.out_time)
                                
                                cin = global_function.checkin(temp)
                                cout = global_function.checkout(temp)

                                status = global_function.attendence_status(cin, cout,employee)
                                
                                user_list.append(status['status'])
                            else:
                                user_list.append('A')
                        report_list.append(user_list)

                context = {
                'form': form, 
                'search_form':search_form,
                'report_list': report_list,
                'day_of_month': range(1, num_days+1),
                'department': department_name,
                'designation': designation_name,
                'month_name': datetime.date(1900, month, 1).strftime('%B'),
                'year_name': year,
                }
                return render(request, 'report_app/attendance_report/index.html', context)

        context = {
            'form': form,
            'search_form':search_form
        }
        return render(request, 'report_app/attendance_report/index.html', context)
    # else:
    #     return render(request, 'permission_denied/index.html', {'user_permission_list': user_permission_list})



