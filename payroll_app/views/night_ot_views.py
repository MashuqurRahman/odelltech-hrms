from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import night_ot_models
from ..forms import night_ot_forms
from hr_app.forms import global_forms,employee_forms
from hr_app.models import employee_models,department_models
from attendance_app.models import attendance_log_models
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from permission_app.views.permission_function import has_permissions
from datetime import datetime
from datetime import time,timedelta
import pytz
utc = pytz.UTC
@login_required
def night_ot_deduct_time_create_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            branch_id=request.user.branch_id
            form = night_ot_forms.BranchAdminNightOTDeductionTimeForms()
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = night_ot_forms.BranchAdminNightOTDeductionTimeForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Night OT deducttion Time Create!!')
                    return redirect('night-ot-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/night_ot/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = night_ot_forms.SisterAdminNightOTDeductionTimeForms()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = night_ot_forms.SisterAdminNightOTDeductionTimeForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Night OT deducttion Time Create!!')
                    return redirect('night-ot-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/night_ot/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = night_ot_forms.MotherAdminNightOTDeductionTimeForms()
            notification=global_function.notifications(request)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = night_ot_forms.MotherAdminNightOTDeductionTimeForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Night OT deducttion Time Create!!')
                    return redirect('night-ot-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/night_ot/create.html', context)

        if request.user.is_superuser == True:
            form = night_ot_forms.SuperUserNightOTDeductionTimeForm()
            if request.method == 'POST':
                form = night_ot_forms.SuperUserNightOTDeductionTimeForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Night OT deducttion Time Create!!')
                    return redirect('night-ot-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/night_ot/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

 
    


@login_required
def night_ot_deduct_time_index_view(request):

    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            night_ot_time = night_ot_models.NightOTDeductionTime.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(night_ot_time, 100)
            try:
                night_ot_time = paginator.page(page)
            except PageNotAnInteger:
                night_ot_time = paginator.page(1)
            except EmptyPage:
                night_ot_time = paginator.page(paginator.num_pages)
            context = {
                'night_ot_time':night_ot_time,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'payroll/night_ot/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    night_ot_time = night_ot_models.NightOTDeductionTime.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    context = {
                        'night_ot_time':night_ot_time,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'payroll/night_ot/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                night_ot_time = night_ot_models.NightOTDeductionTime.objects.filter(sister_organization=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator(night_ot_time, 100)
                try:
                    night_ot_time = paginator.page(page)
                except PageNotAnInteger:
                    night_ot_time = paginator.page(1)
                except EmptyPage:
                    night_ot_time = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'night_ot_time':night_ot_time,
                'notification':notification,
            }
            return render(request,'payroll/night_ot/index.html',context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    night_ot_time = night_ot_models.NightOTDeductionTime.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    context = {
                        'night_ot_time':night_ot_time,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'payroll/night_ot/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                night_ot_time = night_ot_models.NightOTDeductionTime.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator(night_ot_time, 100)
                try:
                    night_ot_time = paginator.page(page)
                except PageNotAnInteger:
                    night_ot_time = paginator.page(1)
                except EmptyPage:
                    night_ot_time = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'night_ot_time':night_ot_time,
                'notification':notification,
            }
            return render(request,'payroll/night_ot/index.html',context)



        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    night_ot_time = night_ot_models.NightOTDeductionTime.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'night_ot_time':night_ot_time,
                        'form': form
                    }
                    return render(request,'payroll/night_ot/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                night_ot_time = night_ot_models.NightOTDeductionTime.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(night_ot_time, 100)
                try:
                    night_ot_time = paginator.page(page)
                except PageNotAnInteger:
                    night_ot_time = paginator.page(1)
                except EmptyPage:
                    night_ot_time = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'night_ot_time':night_ot_time,
            }
            return render(request,'payroll/night_ot/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def night_ot_deduct_time_update_view(request, id):
    
    user_permission_list = has_permissions(request)
    if 'department_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_night_ot_time = night_ot_models.NightOTDeductionTime.objects.get(id=id)
            form = night_ot_forms.SuperUserUpdateNightOTDeductionTimeForm(instance=get_night_ot_time)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_night_ot_time.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_night_ot_time.sister_organization.id)
            if request.method == 'POST':
                form = night_ot_forms.SuperUserUpdateNightOTDeductionTimeForm(request.POST, instance=get_night_ot_time)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Night OT deducttion Time Update!!')
                    return redirect('night-ot-index')
            context = {
                'form': form
            }
            return render(request, 'payroll/night_ot/update.html', context)

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_night_ot_time = night_ot_models.NightOTDeductionTime.objects.get(id=id)
            notification=global_function.notifications(request)
            branch_id=request.user.branch_id
            form = night_ot_forms.BranchAdminNightOTDeductionTimeForms(instance=get_night_ot_time)
            if request.method == 'POST':
                form = night_ot_forms.BranchAdminNightOTDeductionTimeForms(request.POST, instance=get_night_ot_time)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Night OT deducttion Time Update!!')
                    return redirect('night-ot-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'payroll/night_ot/update.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            get_night_ot_time = night_ot_models.NightOTDeductionTime.objects.get(id=id)
            notification=global_function.notifications(request)
            form = night_ot_forms.SisterAdminNightOTDeductionTimeForms(instance=get_night_ot_time)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = night_ot_forms.SisterAdminNightOTDeductionTimeForms(request.POST, instance=get_night_ot_time)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Night OT deducttion Time Update!!')
                    return redirect('night-ot-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'payroll/night_ot/update.html', context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            get_night_ot_time = night_ot_models.NightOTDeductionTime.objects.get(id=id)
            notification=global_function.notifications(request)
            form = night_ot_forms.MotherAdminUpdateNightOTDeductionTimeForms(instance=get_night_ot_time)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_night_ot_time.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = night_ot_forms.MotherAdminUpdateNightOTDeductionTimeForms(request.POST, instance=get_night_ot_time)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Night OT deducttion Time Update!!')
                    return redirect('night-ot-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'payroll/night_ot/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def night_ot_deduct_time_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_night_ot = get_object_or_404(night_ot_models.NightOTDeductionTime, id = pk)   
            selected_night_ot.delete()
            messages.success(request, 'Night OT deducttion Time Deleted is')
            return redirect('night-ot-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('night-ot-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


def night_ot_deducations_log_create_view(request):
    user_permission_list = has_permissions(request)
    if 'leftee_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            night_ot_form = night_ot_forms.MotherAdminOTTimeCreateForm()
            night_ot_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            night_ot_form.fields['employee'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id)
            #year_month_wise_form = employee_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            night_ot_form = night_ot_forms.SisterAdminOTTimeCreateForm()
            night_ot_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            night_ot_form.fields['employee'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id)
            #year_month_wise_form = employee_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            night_ot_form = night_ot_forms.BranchAdminOTTimeCreateForm()
            night_ot_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            night_ot_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
            night_ot_form.fields['deduct_ot_hour'].queryset = night_ot_models.NightOTDeductionTime.objects.filter(branch__id =request.user.branch.id)
            #year_month_wise_form = employee_forms.YearMonthWiseForm()
        elif request.user.is_superuser == True:
            night_ot_form = night_ot_forms.SuperUserOTTimeCreateForm()
            #year_month_wise_form = employee_forms.YearMonthWiseForm()
        if request.method == 'POST':
            if request.user.user_type == 'Mother_Organization_admin':
                night_ot_form = night_ot_forms.MotherAdminOTTimeCreateForm(request.POST)
                night_ot_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                night_ot_form.fields['employee'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id)
                #year_month_wise_form = employee_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                night_ot_form = night_ot_forms.SisterAdminOTTimeCreateForm(request.POST)
                night_ot_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                #year_month_wise_form = employee_forms.YearMonthWiseForm(request.POST)
                night_ot_form.fields['employee'].queryset = employee_models.Employees.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                night_ot_form = night_ot_forms.BranchAdminOTTimeCreateForm(request.POST)
                night_ot_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                night_ot_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
                night_ot_form.fields['deduct_ot_hour'].queryset = night_ot_models.NightOTDeductionTime.objects.filter(branch__id =request.user.branch.id)
                # #year_month_wise_form = employee_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                night_ot_form = night_ot_forms.SuperUserOTTimeCreateForm(request.POST)
                #year_month_wise_form = employee_forms.YearMonthWiseForm(request.POST)
                # print("Errors",year_month_wise_form.errors,night_ot_form.errors)  
   
            if night_ot_form.is_valid():
        
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = night_ot_form.cleaned_data['sister_organization']
                    branch = night_ot_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = night_ot_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                department = night_ot_form.cleaned_data['department']
                designation = night_ot_form.cleaned_data['designation']
                employee = night_ot_form.cleaned_data['employee']
                out_time = night_ot_form.cleaned_data['from_out_time']
                to_out_time = night_ot_form.cleaned_data['to_out_time']
          
                date =night_ot_form.cleaned_data['date']
          
                ot_munite=night_ot_form.cleaned_data['deduct_ot_hour']
                leftee_date = request.POST.getlist('left_date')
                employee_ids = request.POST.getlist('leftee_sheet')
                print("Emplouyeee IDS", ot_munite)
                leftee_employee=[]
                for i in range(len(employee_ids)):
                    print(leftee_date[i])
                    if leftee_date[i] == 'yes':
                        temp={'employee_ids': employee_ids[i],'leftee_date': leftee_date[i]}
                        leftee_employee.append(temp)
                if branch is not None and department is None and designation is None and employee is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,over_time='Eligible')
                    employee_list = []
                    for employee in employees:

                        try:
                            log=attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id)
                            if out_time >= time(0, 0, 0) and out_time < log.shift.over_time_boundary:
                                temp_date=date+timedelta(days=1)
                                
                            else:
                                temp_date=date
                            out_date_time=datetime.combine(temp_date, out_time)
                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                            to_out_date_time=datetime.combine(temp_date, to_out_time)
                            to_out_date_time=to_out_date_time.replace(tzinfo=pytz.UTC)
                            employee_log=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__id=employee.id,actual_out_time__range=(out_date_time,to_out_date_time))
                            for item in employee_log:
                                # if item.actual_out_time >= out_date_time:
                                    employee_list.append({'employee':item,})
                        except:
                            pass
                    if leftee_employee:
                        for employee in leftee_employee:
                            print('employee',employee)
                            employee_id = int(employee['employee_ids'])
                            try:
                                log=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__id=employee_id).update(night_ot_deducat=ot_munite.night_ot_time_deduct)
                            except:
                                pass
                        context = {
                            'night_ot_form': night_ot_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'payroll/night_ot/leftee_sheet/multiple_leftee_sheet.html', context)
                    
                    
                    context = {
                        'employee_list': employee_list,
                        'night_ot_form': night_ot_form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/night_ot/leftee_sheet/multiple_leftee_sheet.html', context)  
                elif branch is not None and department is not None and designation is None and employee is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, over_time='Eligible',department__id=department.id)
                    employee_list = []
                    for employee in employees:
                        try:
                            log=attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id)
                            if out_time >= time(0, 0, 0) and out_time < log.shift.over_time_boundary:
                                temp_date=date+timedelta(days=1)
                                
                            else:
                                temp_date=date
                            out_date_time=datetime.combine(temp_date, out_time)
                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                            to_out_date_time=datetime.combine(temp_date, to_out_time)
                            to_out_date_time=to_out_date_time.replace(tzinfo=pytz.UTC)
                            employee_log=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__id=employee.id,actual_out_time__range=(out_date_time,to_out_date_time))
                            for item in employee_log:
                                # if item.actual_out_time >= out_date_time:
                                    employee_list.append({'employee':item,})
                        except:
                            pass
                    if leftee_employee:
                        for employee in leftee_employee:
                            print('employee',employee)
                            employee_id = int(employee['employee_ids'])
                            try:
                                log=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__id=employee_id).update(night_ot_deducat=ot_munite.night_ot_time_deduct)
                            except:
                                pass
                        context = {
                            'night_ot_form': night_ot_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'payroll/night_ot/leftee_sheet/multiple_leftee_sheet.html', context)
                    
                    
                    context = {
                        'employee_list': employee_list,
                        'night_ot_form': night_ot_form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/night_ot/leftee_sheet/multiple_leftee_sheet.html', context)
                elif branch is not None and department is not None and designation is not None and employee is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, over_time='Eligible',department__id=department.id,designation__id=designation.id)
                    employee_list = []
                    for employee in employees:
                        try:
                            log=attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id)
                            if out_time >= time(0, 0, 0) and out_time < log.shift.over_time_boundary:
                                temp_date=date+timedelta(days=1)
                                
                            else:
                                temp_date=date
                            out_date_time=datetime.combine(temp_date, out_time)
                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                            to_out_date_time=datetime.combine(temp_date, to_out_time)
                            to_out_date_time=to_out_date_time.replace(tzinfo=pytz.UTC)
                            employee_log=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__id=employee.id,actual_out_time__range=(out_date_time,to_out_date_time))
                            for item in employee_log:
                                # if item.actual_out_time >= out_date_time:
                                    employee_list.append({'employee':item,})
                        except:
                            pass
                    if leftee_employee:
                        for employee in leftee_employee:
                            print('employee',employee)
                            employee_id = int(employee['employee_ids'])
                            try:
                                log=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__id=employee_id).update(night_ot_deducat=ot_munite.night_ot_time_deduct)
                            except:
                                pass
                        context = {
                            'night_ot_form': night_ot_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'payroll/night_ot/leftee_sheet/multiple_leftee_sheet.html', context)
                    
                    
                    context = {
                        'employee_list': employee_list,
                        'night_ot_form': night_ot_form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/night_ot/leftee_sheet/multiple_leftee_sheet.html', context)   
                elif branch is not None and department is not None and designation is not None and employee is not None:
                    employees = employee_models.Employees.objects.filter(id=employee.id)
                    employee_list = []
                    for employee in employees:
                        print('employee',employee)
                        try:
                            log=attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id)
                            if out_time >= time(0, 0, 0) and out_time < log.shift.over_time_boundary:
                                temp_date=date+timedelta(days=1)
                                
                            else:
                                temp_date=date
                            out_date_time=datetime.combine(temp_date, out_time)
                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                            to_out_date_time=datetime.combine(temp_date, to_out_time)
                            to_out_date_time=to_out_date_time.replace(tzinfo=pytz.UTC)
                            employee_log=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__id=employee.id,actual_out_time__range=(out_date_time,to_out_date_time))
                            for item in employee_log:
                                # if item.actual_out_time >= out_date_time:
                                    employee_list.append({'employee':item,})
                        except:
                            pass
                    if leftee_employee:
                        for employee in leftee_employee:
                            print('employee',employee)
                            employee_id = int(employee['employee_ids'])
                            try:
                                log=attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__id=employee_id).update(night_ot_deducat=ot_munite.night_ot_time_deduct)
                            except:
                                pass
                        context = {
                            'night_ot_form': night_ot_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'payroll/night_ot/leftee_sheet/multiple_leftee_sheet.html', context)
                    
                    
                    context = {
                        'employee_list': employee_list,
                        'night_ot_form': night_ot_form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/night_ot/leftee_sheet/multiple_leftee_sheet.html', context)     
        context={
            'night_ot_form': night_ot_form,
            'user_permission_list': user_permission_list,
        }
        return render(request,'payroll/night_ot/leftee_sheet/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

