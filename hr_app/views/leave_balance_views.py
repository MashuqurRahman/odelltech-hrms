from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models
from ..models import department_models,leave_models,employee_models,designation_models,movement_models
from ..forms import department_forms, global_forms,leave_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from datetime import datetime,date, timedelta
from django.db.models import Sum
from ..views import global_function
from permission_app.views.permission_function import has_permissions



def leave_balance_index_view(request):
    notification=global_function.notifications(request)
    user_permission_list = has_permissions(request)
    if 'leave_balance_view' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        year=datetime.now().year
        forloop_iterator=[]
        for i in range(year-10,year+1):
            forloop_iterator.append(i)

        if request.method=='POST':
            year=int(request.POST['year'])
            user=request.user
            try:
                employee= employee_models.Employees.objects.get(user=user)
                
                total_leave=leave_models.LeaveAllocations.objects.filter(designation=employee.designation,year=year)
                leave_balance=[]
                for item in total_leave:
                    temp=[]
                    # name=item.employee
                    # temp.append(name)
                    leave_type=item.leave_type
                    temp.append(leave_type)
                    total_leave=item.allocated
                    temp.append(total_leave)
                    year=item.year
                    temp.append(year)
                    spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type=item.leave_type,to_date__year=item.year,employee=employee).aggregate(Sum('allocated_day'))
                    spent_leave=spent_leave['allocated_day__sum']

                    if spent_leave is None: 
                        spent_leave=0  
                    temp.append(spent_leave)
                    balance=total_leave-spent_leave
                    temp.append(balance)
                    leave_balance.append(temp)
                print(leave_balance)
                
            except Exception as e:
                pass
            
            return render(request,'hr_app/leave_balance/index.html',{'leave_balance':leave_balance,'forloop_iterator':forloop_iterator,'notification':notification,'user_permission_list': user_permission_list})
            
        else:
            user=request.user
            leave_balance=[]
        
            try:
                employee= employee_models.Employees.objects.get(user=user)
                total_leave=leave_models.LeaveAllocations.objects.filter(designation=employee.designation,year=year)
                
                leave_balance=[]
                for item in total_leave:
                    temp=[]
                    # name=item.employee
                    # temp.append(name)
                    leave_type=item.leave_type
                    temp.append(leave_type)
                    total_leave=item.allocated
                    temp.append(total_leave)
                    year=item.year
                    temp.append(year)
                    spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type=item.leave_type,to_date__year=item.year,employee=employee).aggregate(Sum('allocated_day'))
                    spent_leave=spent_leave['allocated_day__sum']

                    if spent_leave is None: 
                        spent_leave=0  
                    temp.append(spent_leave)
                    balance=total_leave-spent_leave
                    temp.append(balance)
                    leave_balance.append(temp)
                print(leave_balance)
            except:
                pass
        
            return render(request,'hr_app/leave_balance/index.html',{'leave_balance':leave_balance,'forloop_iterator':forloop_iterator,'notification':notification,'user_permission_list': user_permission_list})
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required       
def leave_manage_index_view(request):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if 'leave_Approvals' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form=leave_forms.LeaveApplicationStatusManageForm()
            notification=global_function.notifications(request)
            try:
                user=request.user
                approver= employee_models.Employees.objects.get(user=user)
                form=leave_forms.LeaveApplicationStatusManageForm(data=request.POST or None)
                status='Pending'
                if form.is_valid():
                    status=form.cleaned_data['action']
                    print('status',status)
                if status =='Approved'or status =='Rejected':
                    if request.user.user_type == 'Branch':
                        leave_approver=leave_models.LeaveAplications.objects.filter(status=status,branch__id=request.user.branch.id)
                    elif request.user.user_type == 'Regular':
                        leave_approver=leave_models.LeaveAplications.objects.filter(status=status,branch__id=request.user.branch.id,approver=approver)
                else:
                    if request.user.user_type == 'Branch':
                        leave_approver=leave_models.LeaveAplications.objects.filter(approver=approver,status=status,branch__id=request.user.branch.id)|leave_models.LeaveAplications.objects.filter(status=status,branch__id=request.user.branch.id)|leave_models.LeaveAplications.objects.filter(status='date_expired',branch__id=request.user.branch.id)
                    elif request.user.user_type == 'Regular':
                        leave_approver=leave_models.LeaveAplications.objects.filter(approver=approver,status=status)
 
                return render(request,'hr_app/leave_manage/index.html',{'leave_approver':leave_approver,'form':form,'notification':notification,'user_permission_list': user_permission_list})
            except:
                form=leave_forms.LeaveApplicationStatusManageForm(data=request.POST or None)
                return render(request,'hr_app/leave_manage/index.html',{'form':form,'notification':notification,'user_permission_list': user_permission_list})
        elif request.user.is_superuser == True:
            leave_approver=leave_models.LeaveAplications.objects.filter(status='Pending')
            print('leave_approver',leave_approver)
            form=leave_forms.LeaveApplicationStatusManageForm()
            notification=global_function.notifications(request)
            try:
                
                form=leave_forms.LeaveApplicationStatusManageForm(data=request.POST or None)
                status='Pending'
                if form.is_valid():
                    status=form.cleaned_data['action']
                leave_approver=leave_models.LeaveAplications.objects.filter(status=status)|leave_models.LeaveAplications.objects.filter(status='date_expired')
                return render(request,'hr_app/leave_manage/index.html',{'leave_approver':leave_approver,'form':form,'notification':notification})
            except:
                form=leave_forms.LeaveApplicationStatusManageForm(data=request.POST or None)
                return render(request,'hr_app/leave_manage/index.html',{'form':form,'notification':notification})
        elif request.user.user_type == 'Mother_Organization_admin':
            form=leave_forms.LeaveApplicationStatusManageForm()
            
            notification=global_function.notifications(request)
            try:
                user=request.user
                try:
                    approver= employee_models.Employees.objects.get(user=user)
                except:
                    approver=None
                form=leave_forms.LeaveApplicationStatusManageForm(data=request.POST or None)
                status='Pending'
                if form.is_valid():
                    status=form.cleaned_data['action']
                if status =='Approved'or status =='Rejected':
                    leave_approver=leave_models.LeaveAplications.objects.filter(approver=approver,status=status,mother_organization__id=request.user.mother_organization.id)
                else:
                    leave_approver=leave_models.LeaveAplications.objects.filter(mother_organization__id=request.user.mother_organization.id,status=status)|leave_models.LeaveAplications.objects.filter(mother_organization__id=request.user.mother_organization.id,status='date_expired')
                return render(request,'hr_app/leave_manage/index.html',{'leave_approver':leave_approver,'form':form,'notification':notification})
            except:
                form=leave_forms.LeaveApplicationStatusManageForm(data=request.POST or None)
                return render(request,'hr_app/leave_manage/index.html',{'form':form,'notification':notification})
        elif request.user.user_type == 'Sister_Organization_admin':
            form=leave_forms.LeaveApplicationStatusManageForm()
            notification=global_function.notifications(request)
            try:
                user=request.user
                print(user)
                try:
                    approver= employee_models.Employees.objects.get(user=user)
                except:
                    approver=None
                form=leave_forms.LeaveApplicationStatusManageForm(data=request.POST or None)
                status='Pending'
                if form.is_valid():
                    status=form.cleaned_data['action']
                if status =='Approved'or status =='Rejected':
                    leave_approver=leave_models.LeaveAplications.objects.filter(sister_organization__id=request.user.sister_organization.id,status=status)|leave_models.LeaveAplications.objects.filter(sister_organization__id=request.user.sister_organization.id,status=status,approver=approver)
                else:
                    leave_approver=leave_models.LeaveAplications.objects.filter(status=status,sister_organization__id=request.user.sister_organization.id)|leave_models.LeaveAplications.objects.filter(sister_organization__id=request.user.sister_organization.id, status='date_expired')
                    print('df',leave_approver)
                return render(request,'hr_app/leave_manage/index.html',{'leave_approver':leave_approver,'form':form,'notification':notification})
            except:
                form=leave_forms.LeaveApplicationStatusManageForm(data=request.POST or None)
                return render(request,'hr_app/leave_manage/index.html',{'form':form,'notification':notification})
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def leave_manage_details_index_view(request,pk):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if 'leave_Application_Details' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method=='POST':
            status=request.POST['action']
            if status != '--SELECT--' :
                if status == 'Rejected' and request.POST['comment']== '':
                    messages.warning(request, 'warning: For Rejetion Remarks is mandatory!! Please Fillup Remarks Field')
                    return redirect('leave_manage_details_index',pk)
                else:
                    leave_approver=leave_models.LeaveAplications.objects.filter(id=pk).update(comment=request.POST['comment'],status=request.POST['action'],approved_by=request.user.first_name) 
                    return redirect('leave-manage-index')
        form=leave_forms.LeaveManageForm()
        leave_approver=leave_models.LeaveAplications.objects.filter(id=pk)
        
        for item in leave_approver:
            emp_id=item.employee.id
        aplicant_image=employee_models.Employees.objects.get(id=emp_id)
        return render(request,'hr_app/leave_manage/details.html',{'leave_approver':leave_approver,'form':form,'aplicant_image':aplicant_image,'notification':notification,'user_permission_list': user_permission_list})  
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required      
def leave_manage_approved_details_index_view(request,pk):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if 'leave_Approved_Details' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        leave_approver_Approved=leave_models.LeaveAplications.objects.filter(id=pk,status='Approved')
        return render(request,'hr_app/leave_manage/leave_approved_details.html',{'leave_approver_Approved':leave_approver_Approved,'notification':notification,'user_permission_list': user_permission_list})
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required
def leave_manage_reject_details_index_view(request,pk):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if 'leave_reject_Details' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        leave_approver_Reject=leave_models.LeaveAplications.objects.filter(id=pk,status='Rejected')
        return render(request,'hr_app/leave_manage/leave_reject_details.html',{'leave_approver_Reject':leave_approver_Reject,'notification':notification,'user_permission_list': user_permission_list})  
    else:
        return render(request, 'permission_app/permission_denied/index.html')


