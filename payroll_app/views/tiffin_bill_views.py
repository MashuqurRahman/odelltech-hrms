from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models
from payroll_app.models import payroll_models,benefites_models,bonus_models,night_bonus_models
from hr_app.models import employee_models,working_place_models
from payroll_app.forms import payroll_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count,Sum
# from hr_app.forms import global_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from ..forms import global_forms,atttendance_bonus_forms,eid_bonus_forms,tiffin_bill_forms
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from attendance_app.models import attendance_log_models
import datetime
from permission_app.views.permission_function import has_permissions
from django.db.models import F

@login_required 
def tiffin_bill_index_view(request):
    user_permission_list = has_permissions(request)
    if 'Night_bonus' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            if request.method == 'POST':
                notification=global_function.notifications(request)
                form = tiffin_bill_forms.SuperUserSearchTiffinForms(request.POST)
                time_form=tiffin_bill_forms.DateWiseForm(request.POST)
                if form.is_valid() and time_form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    from_date=time_form.cleaned_data['from_date']
                    to_date=time_form.cleaned_data['to_date']
                    branch_id=branch_id.id
                    branch_obj=branch_models.Branches.objects.get(id=branch_id)
                    employee_list=employee_models.Employees.objects.filter(emplyment_status='running',branch__id=branch_id)
                    tiffin_bill=[]
                    grand_total=0
                    for employee in employee_list:
                        temp=[]
                        temp_tiffin=global_function.night_and_tiffin_bill_calculations(from_date,to_date,employee,tiffin=True)
                        if temp_tiffin['total_tiffin'] >0:
                            temp.append(temp_tiffin['employee'])
                            temp.append(temp_tiffin['total_tiffin'])
                            temp.append(temp_tiffin['tiffin_bill_amount'])
                            temp.append(temp_tiffin['total_amount'])
                            grand_total+=temp_tiffin['total_amount']
                            tiffin_bill.append(temp)
                    context = {
                        
                        'form': form,
                        'time_form':time_form,
                        'tiffin_bill':tiffin_bill,
                        'notification':notification,
                        'branch':branch_obj,
                        'from_date':from_date,
                        'to_date':to_date,
                        'grand_total':grand_total,
                    }
                    return render(request,'payroll/tiffin_bill/index.html',context)
            else:
                form = tiffin_bill_forms.SuperUserSearchTiffinForms()
                time_form=tiffin_bill_forms.DateWiseForm()
                context={
                    'form': form,
                    'time_form':time_form
                }
            return render(request,'payroll/tiffin_bill/index.html',context)
        elif request.user.user_type=='Mother_Organization_admin':
            if request.method == 'POST':
                notification=global_function.notifications(request)
                form = tiffin_bill_forms.MotherUserSearchForms(request.POST)
                time_form=tiffin_bill_forms.DateWiseForm(request.POST)
                if form.is_valid() and time_form.is_valid():
                  
                    branch_id = form.cleaned_data['branch']
                    from_date=time_form.cleaned_data['from_date']
                    to_date=time_form.cleaned_data['to_date']
                    branch_id=branch_id.id
                    branch_obj=branch_models.Branches.objects.get(id=branch_id)
                    employee_list=employee_models.Employees.objects.filter(emplyment_status='running',branch__id=branch_id)
                    tiffin_bill=[]
                    grand_total=0
                    for employee in employee_list:
                        temp=[]
                        temp_tiffin=global_function.night_and_tiffin_bill_calculations(from_date,to_date,employee,tiffin=True)
                        if temp_tiffin['total_tiffin'] >0:
                            temp.append(temp_tiffin['employee'])
                            temp.append(temp_tiffin['total_tiffin'])
                            temp.append(temp_tiffin['tiffin_bill_amount'])
                            temp.append(temp_tiffin['total_amount'])
                            grand_total+=temp_tiffin['total_amount']
                            tiffin_bill.append(temp)
                    context = {
                        
                        'form': form,
                        'time_form':time_form,
                        'tiffin_bill':tiffin_bill,
                        'notification':notification,
                        'branch':branch_obj,
                        'from_date':from_date,
                        'to_date':to_date,
                        'grand_total':grand_total,
                    }
                    return render(request,'payroll/tiffin_bill/index.html',context)
            else:
                form = tiffin_bill_forms.MotherUserSearchForms()
                time_form=tiffin_bill_forms.DateWiseForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context={
                    'form': form,
                    'time_form':time_form
                }
            return render(request,'payroll/tiffin_bill/index.html',context)
        elif request.user.user_type=='Sister_Organization_admin':
            if request.method == 'POST':
                notification=global_function.notifications(request)
                form = tiffin_bill_forms.SisterAdminSearchForms(request.POST)
                time_form=tiffin_bill_forms.DateWiseForm(request.POST)
                if form.is_valid() and time_form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    from_date=time_form.cleaned_data['from_date']
                    to_date=time_form.cleaned_data['to_date']
                    branch_id=branch_id.id
        
                    branch_obj=branch_models.Branches.objects.get(id=branch_id)
                    employee_list=employee_models.Employees.objects.filter(emplyment_status='running',branch__id=branch_id)
                    tiffin_bill=[]
                    grand_total=0
                    for employee in employee_list:
                        temp=[]
                        temp_tiffin=global_function.night_and_tiffin_bill_calculations(from_date,to_date,employee,tiffin=True)
                        if temp_tiffin['total_tiffin'] >0:
                            temp.append(temp_tiffin['employee'])
                            temp.append(temp_tiffin['total_tiffin'])
                            temp.append(temp_tiffin['tiffin_bill_amount'])
                            temp.append(temp_tiffin['total_amount'])
                            grand_total+=temp_tiffin['total_amount']
                            tiffin_bill.append(temp)
                    context = {
                        'time_form':time_form,
                        'form': form,
                        'tiffin_bill':tiffin_bill,
                        'notification':notification,
                        'branch':branch_obj,
                        'from_date':from_date,
                        'to_date':to_date,
                        'grand_total':grand_total,
                        # 'submit_night_list':submit_night_list,
                    }
                    return render(request,'payroll/tiffin_bill/index.html',context)
            else:
                form = tiffin_bill_forms.SisterAdminSearchForms()
                time_form=tiffin_bill_forms.DateWiseForm()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')
                context={
                    'form': form,
                    'time_form':time_form
                }
            return render(request,'payroll/tiffin_bill/index.html',context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            if request.method == 'POST':
                time_form=tiffin_bill_forms.DateWiseForm(request.POST)
                form=tiffin_bill_forms.WorkingPlaceSeacrhELForms(request.POST)
                form.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                if time_form.is_valid() and form.is_valid():
                    branch_id = request.user.branch_id
                    from_date=time_form.cleaned_data['from_date']
                    to_date=time_form.cleaned_data['to_date']
                    line=form.cleaned_data['working_place']
                    branch_obj=branch_models.Branches.objects.get(id=branch_id)
                    if line:
                        employee_list=employee_models.Employees.objects.filter(emplyment_status='running',working_place__id=line.id,branch__id=branch_id)
                    else:
                        employee_list=employee_models.Employees.objects.filter(emplyment_status='running',branch__id=branch_id)
                    tiffin_bill=[]
                    grand_total=0
                    for employee in employee_list:
                        temp=[]
                        temp_tiffin=global_function.night_and_tiffin_bill_calculations(from_date,to_date,employee,tiffin=True)
                        if temp_tiffin['total_tiffin'] >0:
                            temp.append(temp_tiffin['employee'])
                            temp.append(temp_tiffin['total_tiffin'])
                            temp.append(temp_tiffin['tiffin_bill_amount'])
                            temp.append(temp_tiffin['total_amount'])
                            grand_total+=temp_tiffin['total_amount']
                            tiffin_bill.append(temp)
                    context = {
                        'time_form':time_form,
                        'form':form,
                        'tiffin_bill':tiffin_bill,
                        'notification':notification,
                        'branch':branch_obj,
                        'from_date':from_date,
                        'to_date':to_date,
                        'grand_total':grand_total,
                        'line':line
                        # 'submit_night_list':submit_night_list,
                    }
                    return render(request,'payroll/tiffin_bill/index.html',context)
            else:
            
                time_form=tiffin_bill_forms.DateWiseForm()
                form=tiffin_bill_forms.WorkingPlaceSeacrhELForms()
                form.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                context={
                    'time_form':time_form,
                    'form':form,
                    'notification':notification,
                }
            return render(request,'payroll/tiffin_bill/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')




# @login_required
# def tiffin_bill_submit_view(request):
#     user_permission_list = has_permissions(request)
#     if 'salary_sheet_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
#         branch_id=request.session['tiffin_bill_branch']
#         from_date=request.session['night_from_date'] 
#         to_date=request.session['night_to_date']

#         employee_list = request.POST.getlist('employee_id')
#         print('employee_list',employee_list)
#         for employee in employee_list:
#             log_obj=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),employee__branch__id=branch_id,log_deleted = False,employee__id=employee,out_time__time__gt=F('shift__tiffin_bill_time'))    


#             for log in log_obj:
#                 tiffin_bill_amount=0
#                 try:
#                     night_bonus=benefites_models.Benefits.objects.get(branch__id = branch_id,designation=log.employee.designation,benefit_type__name='night_bonus')
#                     tiffin_bill_amount=night_bonus.benefit_type.amount
#                 except:
#                     pass
#                 try:
#                     night_bonus_models.NightBill.objects.create(date=log.date,mother_organization=log.employee.mother_organization,sister_organization=log.employee.sister_organization,branch=log.employee.branch,employee=log.employee,log=log,night_time=log.shift.tiffin_bill_time,out_time=log.out_time.time(),night_rate=tiffin_bill_amount,created_user=request.user)
#                 except:
#                     pass
#         return HttpResponseRedirect(reverse('night-bonus-index'))
#     else:
#         return render(request, 'permission_app/permission_denied/index.html')