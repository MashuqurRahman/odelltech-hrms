from django.db import models
from django.shortcuts import render,redirect, get_object_or_404
from hr_app.models import department_models, employee_models,movement_models
from mother_organization_app.models import branch_models, sister_organization_models
from ..forms import movement_forms
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Count, Q
from collections import defaultdict
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from registration_app.models import user_models
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse
from django.core.serializers import serialize
from datetime import datetime
from django.db.models import Sum
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from ..forms import department_forms, global_forms,leave_forms
from django.http import HttpResponse
# from ..views import global_function
from ..views import global_function
from django.contrib.auth.mixins import LoginRequiredMixin
from permission_app.views.permission_function import has_permissions
from datetime import datetime,date, timedelta
def movement_create_view(request):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if 'movement_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = movement_forms.SuperUserMovementForm(request.POST)

                if form.is_valid():
                    employee=form.cleaned_data['employee']
                    form.employee=employee
                    approver=employee.leave_approver
                    movement_application = form.save(commit=False)
                    if approver is not None:
                        movement_application.approver=approver
                        movement_application.application_user=request.user
                        movement_application.save()
                        messages.success(request, 'Success: Applications submit')
                    else:
                        messages.error(request, 'This Employee approver not define!!')
                    return HttpResponseRedirect(reverse('movement_index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = movement_forms.MotherUserMovementForm(request.POST)
                print(form.errors)
                if form.is_valid():
                    if form.cleaned_data['employee']:
                        employee=form.cleaned_data['employee']
                        employee=employee_models.Employees.objects.get(id=form.cleaned_data['employee'].id)
                    else:
                        employee=employee_models.Employees.objects.get(user=request.user)
                    form.instance.employee=employee
                    form.instance.mother_organization=request.user.mother_organization
                    form.instance.sister_organization=form.cleaned_data['sister_organization']
                    form.instance.branch=form.cleaned_data['branch']
                    form.instance.approver=employee.leave_approver
                    form.instance.application_user=request.user
                    # post = form.save(commit=False)
                    form.save()
                    
                    messages.success(request, 'Success: Applications submit')
                    return HttpResponseRedirect(reverse('movement_index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = movement_forms.SisterUserMovementForm(request.POST)

                if form.is_valid():
                    if form.cleaned_data['employee']:
                        employee=form.cleaned_data['employee']
                        employee=employee_models.Employees.objects.get(id=form.cleaned_data['employee'].id)
                    else:
                        employee=employee_models.Employees.objects.get(user=request.user)
                    in_time = form.cleaned_data['intime']
                    out_time = form.cleaned_data['outtime']
                    if out_time>in_time:
                        messages.error(request, 'Invalid Time Entry')
                        return HttpResponseRedirect(reverse('movement_create'))
                    form.instance.employee=employee
                    form.instance.mother_organization=request.user.mother_organization
                    form.instance.sister_organization=request.user.sister_organization
                    form.instance.branch=form.cleaned_data['branch']
                    form.instance.approver=employee.leave_approver
                    form.instance.application_user=request.user
                    # post = form.save(commit=False)
                    form.save()
                    
                    messages.success(request, 'Success: Applications submit')
                    return HttpResponseRedirect(reverse('movement_index'))
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                if request.user.user_type == 'Branch':
                    form = movement_forms.BranchUserMovementForm(request.POST)
                    # UserMovementForm
                elif request.user.user_type == 'Regular':
                    form = movement_forms.UserMovementForm(request.POST)
                if form.is_valid():
                    if request.user.user_type == 'Branch':
                        employee=form.cleaned_data['employee']
                        employee=employee_models.Employees.objects.get(id=form.cleaned_data['employee'].id)
                    elif request.user.user_type == 'Regular':
                        employee=employee_models.Employees.objects.get(user=request.user)
                    print(request.POST)
                    in_time = form.cleaned_data['intime']
                    out_time = form.cleaned_data['outtime']
                    if out_time>in_time:
                        messages.error(request, 'Invalid Time Entry')
                        return HttpResponseRedirect(reverse('movement_create'))
                    form.instance.employee=employee
                    form.instance.mother_organization=request.user.mother_organization
                    form.instance.sister_organization=request.user.sister_organization
                    form.instance.branch=request.user.branch
                    form.instance.approver=employee.leave_approver
                    form.instance.application_user=request.user
                    # post = form.save(commit=False)
                    form.save()
                    
                    messages.success(request, 'Success: Applications submit')
                    return HttpResponseRedirect(reverse('movement_index'))
                else:
                    print("form invalid")
        else:
            if request.user.is_superuser==True:
                form = movement_forms.SuperUserMovementForm()
                # form.fields['employee'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'form': form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = movement_forms.MotherUserMovementForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'form': form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = movement_forms.SisterUserMovementForm()
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                form.fields['branch'].queryset=branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                context = {'form': form}
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                #form = movement_forms.BranchUserMovementForm()
                if request.user.user_type == 'Branch':
                    form = movement_forms.BranchUserMovementForm()
                    form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch = request.user.branch).order_by('name_en')
                elif request.user.user_type == 'Regular':
                    form = movement_forms.UserMovementForm()
                
                context = {'form': form,'notification':notification,'user_permission_list': user_permission_list}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'notification':notification,'user_permission_list': user_permission_list}
            return render(request, 'hr_app/movement/create.html', context)
        else:            
            context = {'form': form,'user_permission_list': user_permission_list}
            return render(request, 'hr_app/movement/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')




    

def movement_update_view(request,pk):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if 'movement_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        movement_list = movement_models.Movements.objects.get(id=pk)
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = movement_forms.SuperUserMovementForm(request.POST,instance = movement_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'movement updated')
                    return HttpResponseRedirect(reverse('movement_index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = movement_forms.MotherUserMovementForm(request.POST,instance = movement_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'movement updated')
                    return HttpResponseRedirect(reverse('movement_index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = movement_forms.SisterUserMovementForm(request.POST,instance = movement_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'movement updated')
                    return HttpResponseRedirect(reverse('movement_index'))
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = movement_forms.BranchUserMovementForm(request.POST,instance = movement_list)
                if request.user.user_type == 'Regular':
                    form = movement_forms.UserMovementForm(request.POST,instance = movement_list)
                

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'movement updated')
                    return HttpResponseRedirect(reverse('movement_index'))
                else:
                    print("form invalid")
            
        else:
            if request.user.is_superuser==True:
                form = movement_forms.SuperUserMovementForm(instance=movement_list)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=movement_list.mother_organization.id)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=movement_list.sister_organization.id)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=movement_list.branch.id)
                context = {'form': form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = movement_forms.MotherUserMovementForm(instance=movement_list)
                context = {'form': form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = movement_forms.SisterUserMovementForm(instance=movement_list)
                context = {'form': form}
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                form = movement_forms.BranchUserMovementForm(instance=movement_list)
                if request.user.user_type == 'Regular':
                    form = movement_forms.UserMovementForm(instance = movement_list)
                
                context = {'form': form,'notification':notification,'user_permission_list': user_permission_list}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'notification':notification,'user_permission_list': user_permission_list}   
        
            return render(request,'hr_app/movement/updzate.html',context) 
        else:
            context={
                'form':form,
                'user_permission_list': user_permission_list
            }
            return render(request,'hr_app/movement/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')



def movement_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if 'movement_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        selected_movement = get_object_or_404(movement_models.Movements, id = pk)
        selected_movement.delete()
        return redirect('movement_index')
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def employee_movement_index_view(request):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if 'movement_view' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:

            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    movement = movement_models.Movements.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).select_related('employee', 'application_user')
                    page = request.GET.get('page', 1)
                    paginator = Paginator(movement, 50)
                    try:
                        movement = paginator.page(page)
                    except PageNotAnInteger:
                        movement = paginator.page(1)
                    except EmptyPage:
                        movement = paginator.page(paginator.num_pages)
                    context = {
                        'movement': movement,
                        'form': form,
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'hr_app/movement/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                movement = movement_models.Movements.objects.all().select_related('employee', 'application_user')
                page = request.GET.get('page', 1)
                paginator = Paginator(movement, 50)
                try:
                    movement = paginator.page(page)
                except PageNotAnInteger:
                    movement = paginator.page(1)
                except EmptyPage:
                    movement = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'movement': movement,
                    'user_permission_list': user_permission_list,
                    'notification': notification
                }
            return render(request,'hr_app/movement/index.html',context)
        elif request.user.user_type=='Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    movement = movement_models.Movements.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).select_related('employee', 'application_user')
                    page = request.GET.get('page', 1)
                    paginator = Paginator(movement, 50)
                    try:
                        movement = paginator.page(page)
                    except PageNotAnInteger:
                        movement = paginator.page(1)
                    except EmptyPage:
                        movement = paginator.page(paginator.num_pages)
                    context = {
                        'movement': movement,
                        'form': form,
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'hr_app/movement/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                movement = movement_models.Movements.objects.filter(mother_organization=request.user.mother_organization).select_related('employee', 'application_user')
                page = request.GET.get('page', 1)
                paginator = Paginator(movement, 50)
                try:
                    movement = paginator.page(page)
                except PageNotAnInteger:
                    movement = paginator.page(1)
                except EmptyPage:
                    movement = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'movement': movement,
                    'user_permission_list': user_permission_list,
                    'notification': notification
                }
            return render(request,'hr_app/movement/index.html',context)
        elif request.user.user_type=='Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']

                    movement = movement_models.Movements.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).select_related('employee', 'application_user')
                    page = request.GET.get('page', 1)
                    paginator = Paginator(movement, 50)
                    try:
                        movement = paginator.page(page)
                    except PageNotAnInteger:
                        movement = paginator.page(1)
                    except EmptyPage:
                        movement = paginator.page(paginator.num_pages)
                    context = {
                        'movement': movement,
                        'form': form,
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'hr_app/movement/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')

                movement = movement_models.Movements.objects.filter(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization).select_related('employee', 'application_user')
                page = request.GET.get('page', 1)
                paginator = Paginator(movement, 50)
                try:
                    movement = paginator.page(page)
                except PageNotAnInteger:
                    movement = paginator.page(1)
                except EmptyPage:
                    movement = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'movement': movement,
                    'user_permission_list': user_permission_list,
                    'notification': notification
                }
            return render(request,'hr_app/movement/index.html',context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            filter_form=movement_forms.MovementApplicationManageForm(data=request.POST or None)
            status='Pending'

            if filter_form.is_valid():
                status=filter_form.cleaned_data['action']

            if request.user.user_type == 'Branch':
                if status =='Approved' or status =='Rejected':
                    movement = movement_models.Movements.objects.filter(mother_organization=request.user.mother_organization, sister_organization=request.user.sister_organization, branch=request.user.branch, status=status).select_related('employee', 'application_user')
                else:
                    movement = movement_models.Movements.objects.filter(
                        Q(mother_organization=request.user.mother_organization, sister_organization=request.user.sister_organization, branch=request.user.branch, status=status)|
                        Q(mother_organization=request.user.mother_organization, sister_organization=request.user.sister_organization, branch=request.user.branch, status='date_expired')
                    ).select_related('employee', 'application_user').distinct()
            elif request.user.user_type == 'Regular':
                employee=employee_models.Employees.objects.get(user__id=request.user.id)
                if status =='Approved' or status =='Rejected':
                    movement = movement_models.Movements.objects.filter(mother_organization=request.user.mother_organization, sister_organization=request.user.sister_organization, branch=request.user.branch, employee__id=employee.id, status=status).select_related('employee', 'application_user')
                else:
                    movement = movement_models.Movements.objects.filter(
                        Q(mother_organization=request.user.mother_organization, sister_organization=request.user.sister_organization, branch=request.user.branch, employee__id=employee.id, status=status)|
                        Q(mother_organization=request.user.mother_organization, sister_organization=request.user.sister_organization, branch=request.user.branch, employee__id=employee.id, status='date_expired')
                    ).select_related('employee', 'application_user').distinct()

            page = request.GET.get('page', 1)
            paginator = Paginator(movement, 50)
            try:
                movement = paginator.page(page)
            except PageNotAnInteger:
                movement = paginator.page(1)
            except EmptyPage:
                movement = paginator.page(paginator.num_pages)

            context={
                'movement': movement,
                'notification': notification,
                'user_permission_list': user_permission_list,
                'filter_form': filter_form,
            }
            return render(request,'hr_app/movement/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    
   
@login_required
def movement_manage_index_view(request):
    user_permission_list = has_permissions(request)
    if 'Movement_Approvals' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        notification=global_function.notifications(request)
        form=movement_forms.MovementApplicationManageForm(data=request.POST or None)
        status='Pending'

        if form.is_valid():
            status=form.cleaned_data['action']

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            try:
                user=request.user
                approver= employee_models.Employees.objects.get(user=user)

                if status =='Approved' or status =='Rejected':
                    movement_pending=movement_models.Movements.objects.filter(approver=approver,status=status).select_related('employee', 'approver')
                else:
                    if request.user.user_type == 'Branch':
                        movement_pending=movement_models.Movements.objects.filter(
                            Q(approver=approver, status=status, branch__id=request.user.branch.id)|
                            Q(status=status, branch__id=request.user.branch.id)|
                            Q(status='date_expired', branch__id=request.user.branch.id)
                        ).select_related('employee', 'approver').distinct()
                    elif request.user.user_type == 'Regular':
                        movement_pending=movement_models.Movements.objects.filter(approver=approver,status=status).select_related('employee', 'approver')

                page = request.GET.get('page', 1)
                paginator = Paginator(movement_pending, 50)
                try:
                    movement_pending = paginator.page(page)
                except PageNotAnInteger:
                    movement_pending = paginator.page(1)
                except EmptyPage:
                    movement_pending = paginator.page(paginator.num_pages)

                context = {
                    'movement_pending': movement_pending,
                    'form': form,
                    'user_permission_list': user_permission_list,
                    'notification': notification,
                    'current_status': status
                }
                return render(request,'hr_app/movement/manage/index.html', context)
            except:
                return render(request,'hr_app/movement/manage/index.html',{'form':form,'notification':notification,'user_permission_list': user_permission_list})
        elif request.user.is_superuser == True:
            if status =='Approved' or status =='Rejected':
                movement_pending=movement_models.Movements.objects.filter(status=status).select_related('employee', 'approver')
            else:
                movement_pending=movement_models.Movements.objects.filter(
                    Q(status=status)|
                    Q(status='date_expired')
                ).select_related('employee', 'approver').distinct()

            page = request.GET.get('page', 1)
            paginator = Paginator(movement_pending, 50)
            try:
                movement_pending = paginator.page(page)
            except PageNotAnInteger:
                movement_pending = paginator.page(1)
            except EmptyPage:
                movement_pending = paginator.page(paginator.num_pages)

            context = {
                'movement_pending': movement_pending,
                'form': form,
                'user_permission_list': user_permission_list,
                'notification': notification,
                'current_status': status
            }
            return render(request,'hr_app/movement/manage/index.html', context)
        elif request.user.user_type == 'Mother_Organization_admin':
            if status =='Approved' or status =='Rejected':
                movement_pending=movement_models.Movements.objects.filter(mother_organization__id=request.user.mother_organization.id,status=status).select_related('employee', 'approver')
            else:
                movement_pending=movement_models.Movements.objects.filter(
                    Q(status=status, mother_organization__id=request.user.mother_organization.id)|
                    Q(status='date_expired', mother_organization__id=request.user.mother_organization.id)
                ).select_related('employee', 'approver').distinct()

            page = request.GET.get('page', 1)
            paginator = Paginator(movement_pending, 50)
            try:
                movement_pending = paginator.page(page)
            except PageNotAnInteger:
                movement_pending = paginator.page(1)
            except EmptyPage:
                movement_pending = paginator.page(paginator.num_pages)

            return render(request,'hr_app/movement/manage/index.html',{'movement_pending': movement_pending,'form':form,'user_permission_list': user_permission_list,'notification':notification,})
        elif request.user.user_type == 'Sister_Organization_admin':
            try:
                user=request.user
                try:
                    approver= employee_models.Employees.objects.get(user=user)
                except:
                    approver=None

                if status =='Approved' or status =='Rejected':
                    if approver:
                        movement_pending=movement_models.Movements.objects.filter(
                            Q(sister_organization__id=request.user.sister_organization.id, approver=approver, status=status)|
                            Q(sister_organization__id=request.user.sister_organization.id, status=status)
                        ).select_related('employee', 'approver').distinct()
                    else:
                        movement_pending=movement_models.Movements.objects.filter(sister_organization__id=request.user.sister_organization.id,status=status).select_related('employee', 'approver')
                else:
                    movement_pending=movement_models.Movements.objects.filter(
                        Q(status=status, sister_organization__id=request.user.sister_organization.id)|
                        Q(status='date_expired', sister_organization__id=request.user.sister_organization.id)
                    ).select_related('employee', 'approver').distinct()

                page = request.GET.get('page', 1)
                paginator = Paginator(movement_pending, 50)
                try:
                    movement_pending = paginator.page(page)
                except PageNotAnInteger:
                    movement_pending = paginator.page(1)
                except EmptyPage:
                    movement_pending = paginator.page(paginator.num_pages)

                context = {
                    'movement_pending': movement_pending,
                    'form': form,
                    'user_permission_list': user_permission_list,
                    'notification': notification,
                    'current_status': status
                }
                return render(request,'hr_app/movement/manage/index.html', context)
            except:
                return render(request,'hr_app/movement/manage/index.html',{'form':form,'notification':notification,'user_permission_list': user_permission_list})
    else:
        return render(request, 'permission_app/permission_denied/index.html')

        

@login_required
def movement_manage_details_index_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'Movement_Application_Details' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method=='POST':
            status=request.POST['action']
            if status == 'Rejected' and request.POST['comment']== '':
                messages.warning(request, 'warning: For Rejetion Remarks is Mandatory!! Please Fillup Remarks Field')
                return redirect('movement_manage_details',pk)
            else:
                movement_approver=movement_models.Movements.objects.filter(id=pk).update(comment=request.POST['comment'],status=request.POST['action'],approved_by=request.user.first_name)  
                return redirect('movement_manage')
        form=movement_forms.MovementManageForm()
        movement_approver=movement_models.Movements.objects.filter(id=pk)
        for item in movement_approver:
            emp_id=item.employee.id
        aplicant_image=employee_models.Employees.objects.get(id=emp_id)
        return render(request,'hr_app/movement/manage/details.html',{'movement_approver':movement_approver,'form':form,'aplicant_image':aplicant_image,'user_permission_list': user_permission_list})
    else:
        return render(request, 'permission_app/permission_denied/index.html')
@login_required
def movement_manage_approved_details_index_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'Movement_Approved_Details' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        movement_Approved=movement_models.Movements.objects.filter(id=pk,status='Approved')

        return render(request,'hr_app/movement/manage/approved_details.html',{'movement_Approved':movement_Approved,})
    else:
        return render(request, 'permission_app/permission_denied/index.html')

# @login_required
def movement_manage_reject_details_index_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'Movement_reject_Details' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        movement_Reject=movement_models.Movements.objects.filter(id=pk,status='Rejected')
        return render(request,'hr_app/movement/manage/reject_details.html',{'movement_Reject':movement_Reject})
    else:
        return render(request, 'permission_app/permission_denied/index.html')



def search_Movement_view(request):
    if request.user.is_superuser == True:
        search_movement= request.GET.get('search_movement')
        movement  = movement_models.Movements.objects.filter(employee__name_en__icontains=search_movement)|movement_models.Movements.objects.filter(status__icontains=search_movement)
    elif request.user.user_type == 'Mother_Organization_admin':
        search_movement= request.GET.get('search_movement')
        movement  = movement_models.Movements.objects.filter(employee__name_en__icontains=search_movement,mother_organization=request.user.mother_organization)|movement_models.Movements.objects.filter(status__icontains=search_movement,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        search_movement= request.GET.get('search_movement')
        movement  = movement_models.Movements.objects.filter(employee__name_en__icontains=search_movement,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|movement_models.Movements.objects.filter(status__icontains=search_movement,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        search_movement= request.GET.get('search_movement')
        movement  = movement_models.Movements.objects.filter(employee__name_en__icontains=search_movement,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)| movement_models.Movements.objects.filter(status__icontains=search_movement,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'hr_app/movement/search.html', {'movement': movement  })