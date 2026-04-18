from django.shortcuts import render
from ..forms import global_forms,intime_outtime_missing_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models,working_place_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
from datetime import datetime
from django.db.models import F
from django.http import HttpResponse
from datetime import datetime, timedelta
from attendance_app.models import working_shift_setup_models
from payroll_app.models import payroll_models
@login_required
def intime_outtime_form_selection(request):
    if request.method == "POST":
        if request.user.is_superuser==True:
            form = global_forms.SuperUserSearchForms(request.POST)
            date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm(request.POST)
           
            if form.is_valid() and date_form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization'].id
                print(mother_organization_id)
                sister_organization_id = form.cleaned_data['sister_organization'].id
                print(sister_organization_id)
                branch_id = form.cleaned_data['branch'].id
                print(branch_id)
                date=date_form.cleaned_data['date']
                print(date)
                department_id=form.cleaned_data['department']
                designation_id=form.cleaned_data['designation']         

        elif request.user.user_type=='Mother_Organization_admin':
            form = global_forms.MotherAdminSearchForms(request.POST)
            date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm(request.POST)

            if form.is_valid() and date_form.is_valid():
                mother_organization_id = request.user.mother_organization.id
                # print(mother_organization_id)
                sister_organization_id = form.cleaned_data['sister_organization'].id
                # print(sister_organization_id)
                branch_id = form.cleaned_data['branch'].id
                # print(branch_id)
                date=date_form.cleaned_data['date']
                # print(date)
                department_id=form.cleaned_data['department']
                designation_id=form.cleaned_data['designation']

        elif request.user.user_type=='Sister_Organization_admin':
            form = global_forms.SisterAdminSearchForms(request.POST)
            date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm(request.POST)

            if form.is_valid() and date_form.is_valid():
                mother_organization_id = request.user.mother_organization.id
                # print(mother_organization_id)
                sister_organization_id = request.user.sister_organization.id
                # print(sister_organization_id)
                branch_id = form.cleaned_data['branch'].id
                # print(branch_id)
                date=date_form.cleaned_data['date']
                # print(date)
                department_id=form.cleaned_data['department']
                designation_id=form.cleaned_data['designation']

        elif request.user.user_type == 'Branch':
            form = global_forms.BranchAdminSearchForms(request.POST)
            date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm(request.POST)

            if form.is_valid() and date_form.is_valid():
                mother_organization_id = request.user.mother_organization.id
                # print(mother_organization_id)
                sister_organization_id = request.user.sister_organization.id
                # print(sister_organization_id)
                branch_id = request.user.branch.id
                # print(branch_id)
                date=date_form.cleaned_data['date']
                # print(date)
                department_id=form.cleaned_data['department']
                designation_id=form.cleaned_data['designation']

        request.session['mother_id'] = int(mother_organization_id)
        request.session['sister_id'] = int(sister_organization_id)
        request.session['branch_id'] = int(branch_id)
        request.session['date'] = str(date)
        request.session['user_type'] = request.user.user_type
        
        if designation_id is not None:
            request.session['designation_id'] = int(designation_id.id)
        else:
            request.session['designation_id'] = None

        if department_id is not None:
            request.session['department_id'] =  int(department_id.id)
        else:
            request.session['department_id'] =  None
        

        # 
        return redirect('intime_outtime_index')
        # return HttpResponse("testing the view")

    

    else:
        print("this is view is working")

        
        if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm()
                
                context = {'form': form,'date_form':date_form}
        elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm()
                context = {'form': form,'date_form':date_form}
        elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm()
                context = {'form': form,'date_form':date_form}
        elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm()
                context = {'form': form,'date_form':date_form}

        return render(request, 'payroll/intime_outtime_missing/form_input.html', context)   
        


@login_required
def intime_outtime_index(request):
    mother_organization_id=request.session.get('mother_id') 
    sister_organization_id=request.session['sister_id']
    branch_id=request.session['branch_id'] 
    date=request.session['date'] 
    user_type=request.session['user_type']
    
    designation_id=request.session['designation_id']
    department_id=request.session['department_id']
    
    if request.user.is_superuser==True:
           
            
            if department_id == None and designation_id == None:
                
                log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
                
                intime_outtime_list=[]
                for log in log_list:
                    in_out_list=[]
                    if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                        in_out_list.append(log.id)
                        in_out_list.append(log.employee)
                        in_out_list.append(log.employee.department)
                        in_out_list.append(log.employee.designation)
                        in_out_list.append(log.employee.work_place)
                        in_out_list.append(log.in_time.time())
                        in_out_list.append(log.out_time.time())
                        intime_outtime_list.append(in_out_list)
                context = {'intime_outtime_list':intime_outtime_list,'date':date}
                return render(request, 'payroll/intime_outtime_missing/index.html', context)    
            if department_id != None and designation_id != None:
                log_list=attendance_log_models.AttendanceLogs.objects.filter(date = date,employee__branch__id=branch_id.id,employee__department__id=department_id,employee__designation__id=designation_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
                for log in log_list:
                    in_out_list=[]
                    if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                        in_out_list.append(log.id)
                        in_out_list.append(log.employee)
                        in_out_list.append(log.employee.department)
                        in_out_list.append(log.employee.designation)
                        in_out_list.append(log.employee.work_place)
                        in_out_list.append(log.in_time.time())
                        intime_outtime_list.append(in_out_list)
                context = {'intime_outtime_list':intime_outtime_list,'date':date}
                return render(request, 'payroll/intime_outtime_missing/index.html', context)   
    elif request.user.user_type=='Mother_Organization_admin':
        if department_id == None and designation_id == None:
            log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__mother_organization__id=mother_organization_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
            intime_outtime_list=[]
            for log in log_list:
                if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                    in_out_list=[]
                    in_out_list.append(log.id)
                    in_out_list.append(log.employee)
                    in_out_list.append(log.employee.department)
                    in_out_list.append(log.employee.designation)
                    in_out_list.append(log.employee.work_place)
                    in_out_list.append(log.in_time.time())
                    in_out_list.append(log.out_time.time())
                    intime_outtime_list.append(in_out_list)
            context = {'intime_outtime_list':intime_outtime_list,'date':date}
            return render(request, 'payroll/intime_outtime_missing/index.html', context)    
        elif department_id != None and designation_id != None:
            log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__mother_organization__id=mother_organization_id,employee__department__id=department_id.id,employee__designation__id=designation_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
            intime_outtime_list=[]
            for log in log_list:
                in_out_list=[]
                if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                    in_out_list.append(log.id)
                    in_out_list.append(log.employee)
                    in_out_list.append(log.employee.department)
                    in_out_list.append(log.employee.designation)
                    in_out_list.append(log.employee.work_place)
                    in_out_list.append(log.in_time.time())
                    in_out_list.append(log.out_time.time())
                    intime_outtime_list.append(in_out_list)
            context = {'intime_outtime_list':intime_outtime_list,'date':date}
            return render(request, 'payroll/intime_outtime_missing/index.html', context)    
        elif department_id != None and designation_id == None:
            log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__mother_organization__id=mother_organization_id,employee__department__id=department_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
            intime_outtime_list=[]
            for log in log_list:
                in_out_list=[]
                if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                    in_out_list.append(log.id)
                    in_out_list.append(log.employee)
                    in_out_list.append(log.employee.department)
                    in_out_list.append(log.employee.designation)
                    in_out_list.append(log.employee.work_place)
                    in_out_list.append(log.in_time.time())
                    in_out_list.append(log.out_time.time())
                    intime_outtime_list.append(in_out_list)
            context = {'intime_outtime_list':intime_outtime_list,'date':date}
            return render(request, 'payroll/intime_outtime_missing/index.html', context)    
    elif request.user.user_type=='Sister_Organization_admin':
            
                if department_id == None and designation_id == None:
                    log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
                    intime_outtime_list=[]
                    for log in log_list:
                        in_out_list=[]
                        if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                            in_out_list.append(log.id)
                            in_out_list.append(log.employee)
                            in_out_list.append(log.employee.department)
                            in_out_list.append(log.employee.designation)
                            in_out_list.append(log.employee.work_place)
                            in_out_list.append(log.in_time.time())
                            in_out_list.append(log.out_time.time())
                            intime_outtime_list.append(in_out_list)
                    context = {'intime_outtime_list':intime_outtime_list,'date':date}
                    return render(request, 'payroll/intime_outtime_missing/index.html', context)    
                elif department_id != None and designation_id != None:
                    log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
                    intime_outtime_list=[]
                    for log in log_list:
                        in_out_list=[]
                        if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                            in_out_list.append(log.id)
                            in_out_list.append(log.employee)
                            in_out_list.append(log.employee.department)
                            in_out_list.append(log.employee.designation)
                            in_out_list.append(log.employee.work_place)
                            in_out_list.append(log.in_time.time())
                            in_out_list.append(log.out_time.time())
                            intime_outtime_list.append(in_out_list)
                    context = {'intime_outtime_list':intime_outtime_list,'date':date}
                    return render(request, 'payroll/intime_outtime_missing/index.html', context) 
                elif department_id != None and designation_id == None:
                    log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id,employee__department__id=department_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
                    intime_outtime_list=[]
                    if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                        in_out_list=[]
                        in_out_list.append(log.id)
                        in_out_list.append(log.employee)
                        in_out_list.append(log.employee.department)
                        in_out_list.append(log.employee.designation)
                        in_out_list.append(log.employee.work_place)
                        in_out_list.append(log.in_time.time())
                        in_out_list.append(log.out_time.time())
                        intime_outtime_list.append(in_out_list)

                    context = {'intime_outtime_list':intime_outtime_list,'date':date}
                    return render(request, 'payroll/intime_outtime_missing/index.html', context) 
    elif request.user.user_type == 'Branch':
            
                if department_id == None and designation_id == None:
                    log_list=attendance_log_models.AttendanceLogs.objects.filter(date = date,employee__branch__id=branch_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
                    intime_outtime_list=[]
                    for log in log_list:
                        
                        in_out_list=[]
                        if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                            in_out_list.append(log.id)
                            in_out_list.append(log.employee)
                            in_out_list.append(log.employee.department)
                            in_out_list.append(log.employee.designation)
                            in_out_list.append(log.employee.work_place)
                            in_out_list.append(log.in_time.time())
                            in_out_list.append(log.out_time.time())
                            intime_outtime_list.append(in_out_list)
                    context = {'intime_outtime_list':intime_outtime_list,'date':date}
                    return render(request, 'payroll/intime_outtime_missing/index.html', context)    
                elif department_id != None and designation_id != None:
                    log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id,employee__department__id=department_id,employee__designation__id=designation_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
                    intime_outtime_list=[]
                    for log in log_list:
                        
                        in_out_list=[]
                        if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                            in_out_list.append(log.id)
                            in_out_list.append(log.employee)
                            in_out_list.append(log.employee.department)
                            in_out_list.append(log.employee.designation)
                            in_out_list.append(log.employee.work_place)
                            in_out_list.append(log.in_time.time())
                            in_out_list.append(log.out_time.time())
                            intime_outtime_list.append(in_out_list)
                    context = {'intime_outtime_list':intime_outtime_list,'date':date}
                    return render(request, 'payroll/intime_outtime_missing/index.html', context)   
                elif department_id != None and designation_id == None:
                    log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id,employee__department__id=department_id, log_deleted = False).exclude(employee__salary_mode='single_punch')
                    intime_outtime_list=[]
                    for log in log_list:
                        in_out_list=[]
                        if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                            in_out_list.append(log.id)
                            in_out_list.append(log.employee)
                            in_out_list.append(log.employee.department)
                            in_out_list.append(log.employee.designation)
                            in_out_list.append(log.employee.work_place)
                            in_out_list.append(log.in_time.time())
                            in_out_list.append(log.out_time.time())
                            intime_outtime_list.append(in_out_list)
                    context = {'intime_outtime_list':intime_outtime_list,'date':date}
                    return render(request, 'payroll/intime_outtime_missing/index.html', context)                     
    


def Intime_Outtime_Missing_update_view(request, id):
    if request.user.is_superuser==True:
        get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id=id)
        form_employee = get_attendance_log.employee
        form = intime_outtime_missing_report_forms.IntimeOuttimeMissingUpdateForm(instance=get_attendance_log)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(id=get_attendance_log.employee.id).order_by('name_en')
        
        if request.method == 'POST':
            salary_obj=payroll_models.SalarySheets.objects.filter(employee=get_attendance_log.employee,month=get_attendance_log.date.month,year=get_attendance_log.date.year,salary_submitted=True)
            if salary_obj:
                messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                return redirect('intime_outtime_index')
            form = intime_outtime_missing_report_forms.IntimeOuttimeMissingUpdateForm(request.POST, instance=get_attendance_log)
            if form.is_valid():
                post = form.save(commit=False)
                post.employee = form_employee
                post.input_method = 'menually updated intime out time missing'
                post.updated_by=request.user.username
                post.save()
                messages.success(request, 'Success: Attendance Update!!')
                return redirect('intime_outtime_index')
        context = {
            'form': form,
            'get_attendance_log':get_attendance_log , 
        }
        return render(request, 'payroll/intime_outtime_missing/intme_outtime_update.html', context)
    elif request.user.user_type == 'Branch':
        get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id=id,log_deleted = False)
        # print(get_attendance_log.employee.name_en)
        form_employee = get_attendance_log.employee

        form = intime_outtime_missing_report_forms.IntimeOuttimeMissingUpdateForm(instance=get_attendance_log)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(id=get_attendance_log.employee.id).order_by('name_en')
        
        if request.method == 'POST':
            salary_obj=payroll_models.SalarySheets.objects.filter(employee=get_attendance_log.employee,month=get_attendance_log.date.month,year=get_attendance_log.date.year,salary_submitted=True)
            if salary_obj:
                messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                return redirect('intime_outtime_index')
            form = intime_outtime_missing_report_forms.IntimeOuttimeMissingUpdateForm(request.POST, instance=get_attendance_log)
            
            if form.is_valid():
                post = form.save(commit=False)
              
                post.employee = form_employee
                post.input_method = 'menually updated intime out time missing'
                post.updated_by=request.user.username
                post.save()
                messages.success(request, 'Success: Attendance Updated!!')
                return redirect('intime_outtime_index')
        context = {
            'form': form,
            'get_attendance_log':get_attendance_log , 
        }
        return render(request, 'payroll/intime_outtime_missing/intme_outtime_update.html', context)
    elif request.user.user_type=='Sister_Organization_admin':
        get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id=id)
        # print(get_attendance_log.employee.name_en)
        form_employee = get_attendance_log.employee
        form = intime_outtime_missing_report_forms.IntimeOuttimeMissingUpdateForm(instance=get_attendance_log)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(id=get_attendance_log.employee.id).order_by('name_en')
        
        if request.method == 'POST':
            salary_obj=payroll_models.SalarySheets.objects.filter(employee=get_attendance_log.employee,month=get_attendance_log.date.month,year=get_attendance_log.date.year,salary_submitted=True)
            if salary_obj:
                messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                return redirect('intime_outtime_index')
            form = intime_outtime_missing_report_forms.IntimeOuttimeMissingUpdateForm(request.POST, instance=get_attendance_log)
            
            if form.is_valid():
                post = form.save(commit=False)
                post.employee = form_employee
                post.input_method = 'menually updated intime out time missing'
                post.updated_by=request.user.username
                post.save()
                messages.success(request, 'Success: Attendance Update!!')
                return redirect('intime_outtime_index')
        context = {
            'form': form,
            'get_attendance_log':get_attendance_log , 
        }
        return render(request, 'payroll/intime_outtime_missing/intme_outtime_update.html', context)
    elif request.user.user_type=='Mother_Organization_admin':
        get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id=id,log_deleted = False)
        # print(get_attendance_log.employee.name_en)
        form_employee = get_attendance_log.employee
        form = intime_outtime_missing_report_forms.IntimeOuttimeMissingUpdateForm(instance=get_attendance_log)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(id=get_attendance_log.employee.id).order_by('name_en')
        
        if request.method == 'POST':
            salary_obj=payroll_models.SalarySheets.objects.filter(employee=get_attendance_log.employee,month=get_attendance_log.date.month,year=get_attendance_log.date.year,salary_submitted=True)
            if salary_obj:
                messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                return redirect('intime_outtime_index')
            form = intime_outtime_missing_report_forms.IntimeOuttimeMissingUpdateForm(request.POST, instance=get_attendance_log)
            
            if form.is_valid():
                post = form.save(commit=False)
                post.employee = form_employee
                post.input_method = 'menually updated intime out time missing'
                post.updated_by=request.user.username
                post.save()
                messages.success(request, 'Success: Attendance Update!!')
                return redirect('intime_outtime_index')
        context = {
            'form': form,
            'get_attendance_log':get_attendance_log , 
        }
        return render(request, 'payroll/intime_outtime_missing/intme_outtime_update.html', context)



def intime_outtime_report_index(request):

    user_permission_list = permission_function.has_permissions(request)
    if 'intime_outime_Report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchInTimeOutTimeForms(request.POST)
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm(request.POST)
                
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    work_place=form.cleaned_data['work_place']
                    if department_id == None and designation_id == None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)    
                    elif department_id != None and designation_id != None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context) 
                    elif department_id != None and designation_id == None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id.id,employee__department__id=department_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)     
                    elif department_id == None and designation_id == None and work_place != None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id.id,employee__working_place__id=work_place.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date,'work_place':work_place}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)     
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchInTimeOutTimeForms(request.POST)
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    work_place=form.cleaned_data['work_place']
                    date=date_form.cleaned_data['date']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__mother_organization__id=mother_organization_id.id,employee__branch__id=branch_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)    
                    elif department_id != None and designation_id != None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__mother_organization__id=mother_organization_id.id,employee__branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)   
                    elif department_id != None and designation_id == None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__mother_organization__id=mother_organization_id.id,employee__branch__id=branch_id.id,employee__department__id=department_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)    
                    elif department_id == None and designation_id == None and work_place !=None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__mother_organization__id=mother_organization_id.id,employee__branch__id=branch_id.id,employee__working_place__id=work_place.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date,'work_place':work_place}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)    
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchInTimeOutTimeForms(request.POST)
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    work_place=form.cleaned_data['work_place']
                    if department_id == None and designation_id == None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__sister_organization__id=sister_organization_id.id,employee__branch__id=branch_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)    
                    elif department_id != None and designation_id != None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__sister_organization__id=sister_organization_id.id,employee__branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context) 
                    elif department_id != None and designation_id == None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__sister_organization__id=sister_organization_id.id,employee__branch__id=branch_id.id,employee__department__id=department_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context) 
                    elif department_id == None and designation_id == None and work_place != None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__sister_organization__id=sister_organization_id.id,employee__branch__id=branch_id.id,employee__working_place__id=work_place.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date,'work_place':work_place}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context) 
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchInTimeOutTimeForms(request.POST)
                form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    date=date_form.cleaned_data['date']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    work_place=form.cleaned_data['work_place']
                    if department_id == None and designation_id == None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list=[]
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)    
                    elif department_id != None and designation_id != None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context) 
                    elif department_id != None and designation_id == None and work_place == None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id.id,employee__department__id=department_id.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)            
                    elif department_id == None and designation_id == None and work_place != None:
                        log_list=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__branch__id=branch_id.id,employee__working_place__id=work_place.id,log_deleted = False).exclude(employee__salary_mode='single_punch')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        intime_outtime_list=[]
                        for log in log_list:
                            in_out_list=[]
                            if log.out_time - log.in_time <= timedelta(minutes=1) and log.out_time - log.in_time >= timedelta(minutes=0):
                                in_out_list.append(log.employee)
                                in_out_list.append(log.employee.department)
                                in_out_list.append(log.employee.designation)
                                in_out_list.append(log.employee.work_place)
                                in_out_list.append(log.in_time.time())
                                in_out_list.append(log.out_time.time())
                                in_out_list.append(log.shift.single_punch_time)
                                intime_outtime_list.append(in_out_list)
                        context = {'form': form,'date_form':date_form,'intime_outtime_list':intime_outtime_list,'company_info':company_info,'date':date,'work_place':work_place}
                        return render(request, 'payroll/intime_outtime_missing/report.html', context)            
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchInTimeOutTimeForms()
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchInTimeOutTimeForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchInTimeOutTimeForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchInTimeOutTimeForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)

                date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm()
                context = {'form': form,'date_form':date_form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'payroll/intime_outtime_missing/report.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')