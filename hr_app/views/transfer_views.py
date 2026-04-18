from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models
from payroll_app.models import benefites_models,promotion_models,el_payment_models
from attendance_app.models import working_shift_setup_models
from payroll_app.forms import benefit_forms,promotion_forms,global_forms
from hr_app.forms import transfer_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from hr_app.models import employee_models,department_models,designation_models,working_place_models,transfer_models
from permission_app.views import permission_function
from payroll_app.views import global_function

    # user_permission_list = permission_function.has_permissions(request)
    # if 'employee_add' in user_permission_list
@login_required 
def transfer_create_view(request):
    # print('request.user.hrm_permissions',request.user.hrm_permissions)
    notification=global_function.notifications(request)
    user_permission_list = permission_function.has_permissions(request)
    if request.method == "POST":
        if request.user.is_superuser==True or 'hr_employee_transfer' in request.user.hrm_permissions:
            form = global_forms.SuperUserpromotionSingleIndexForms(request.POST)
            if form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization']
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']
                employee=form.cleaned_data['employee']
            request.session['transfer_mother'] = int(mother_organization_id.id)
            request.session['transfer_sister'] = int(sister_organization_id.id)
            request.session['transfer_branch'] = int(branch_id.id)
            request.session['transfer_employee'] = int(employee.id)
            return redirect('transfer-index')

        elif request.user.user_type == 'Branch':

            form=global_forms.BranchAdminSingleEmployeeWiseForms(request.POST)
            if form.is_valid():
                mother_organization_id=request.user.mother_organization
                sister_organization_id=request.user.sister_organization
                branch_id=request.user.branch
                employee=form.cleaned_data['employee']
            
            request.session['transfer_mother'] = int(mother_organization_id.id)
            request.session['transfer_sister'] = int(sister_organization_id.id)
            request.session['transfer_branch'] = int(branch_id.id)
            request.session['transfer_employee'] = int(employee.id)
            return redirect('transfer-index')
        elif request.user.user_type == 'Sister_Organization_admin':
            form=global_forms.SisterAdminpromotionSingleIndexForms(request.POST)
            print('print',form.errors)
            if form.is_valid():
                mother_organization_id=request.user.mother_organization
                sister_organization_id=request.user.sister_organization
                branch_id=form.cleaned_data['branch']
                employee=form.cleaned_data['employee']
            
            request.session['transfer_mother'] = int(mother_organization_id.id)
            request.session['transfer_sister'] = int(sister_organization_id.id)
            request.session['transfer_branch'] = int(branch_id.id)
            request.session['transfer_employee'] = int(employee.id)
            return redirect('transfer-index')
            
    else:
        
        if request.user.is_superuser==True or 'hr_employee_transfer' in request.user.hrm_permissions :
            form = global_forms.SuperUserpromotionSingleIndexForms()
            context = {'form': form,'user_permission_list':user_permission_list,}
            return render(request, 'hr_app/transfer/create.html', context)
        elif request.user.user_type == 'Branch':
            notification=global_function.notifications(request)
            if request.user.user_type == 'Branch':
                form=global_forms.BranchAdminSingleEmployeeWiseForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id,branch__id=request.user.branch_id)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
            context = {'form': form,'notification':notification,'user_permission_list':user_permission_list,}
        elif request.user.user_type == 'Sister_Organization_admin':
            form = global_forms.SisterAdminpromotionSingleIndexForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=request.user.sister_organization_id)

            context = {'form': form,'user_permission_list':user_permission_list,}
    if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        context = {'form': form,'notification':notification,'user_permission_list':user_permission_list,}
        return render(request, 'hr_app/transfer/create.html', context)
    else:            
        context = {'form': form,'user_permission_list':user_permission_list,}
        return render(request, 'hr_app/transfer/create.html', context)
    # else:
    #     return render(request, 'permission_app/permission_denied/index.html')

def transfer_create_index_views(request):
    user_permission_list = permission_function.has_permissions(request)
    mother_organization_id=request.session['transfer_mother']
    sister_organization_id=request.session['transfer_sister']
    branch_id=request.session['transfer_branch']
    employee=request.session['transfer_employee'] 
    if request.user.is_superuser==True or 'hr_employee_transfer' in request.user.hrm_permissions:
        employees=employee_models.Employees.objects.get(id=employee)
        employee_instance=employee_models.Employees.objects.get(id=employee)
        form=transfer_forms.SuperUserUpdateEmployeeInformationForm(instance=employee_instance)
        if request.method == "POST":
            form=transfer_forms.SuperUserUpdateEmployeeInformationForm(request.POST,instance=employee_instance)
            print('form',form.errors)
            if form.is_valid():
                mother_organization_id=employees.mother_organization
                sister_organization_id=employees.sister_organization
                branch_id=employees.branch
                old_shift_name=employees.shift_name
                old_leave_approver=employees.leave_approver
                old_working_place=employees.working_place
                old_gross_salary=employees.gross_salary
                old_over_time=employees.over_time
                old_department=employees.department
                old_designation=employees.designation
                new_shift_name=form.cleaned_data['shift_name']
                new_leave_approver=form.cleaned_data['leave_approver']
                new_working_place=form.cleaned_data['working_place']
                new_over_time=form.cleaned_data['over_time']
                new_gross_salary=employees.gross_salary
                new_branch=form.cleaned_data['branch']
                new_sister_organization=form.cleaned_data['sister_organization']
                new_department=form.cleaned_data['department']
                new_designation=form.cleaned_data['designation']
                applicable_date=form.cleaned_data['applicable_date']
                el_payment_list=el_payment_models.ELPayment.objects.filter(employee__id=employee)
                if el_payment_list:
                    el_payment_list.update(branch=new_branch,sister_organization=new_sister_organization)

                transfer_models.Transfers.objects.create(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,employee=employee_instance,new_leave_approver=new_leave_approver,old_leave_approver=old_leave_approver,old_designation=old_designation,new_designation=new_designation,old_department=old_department,new_department=new_department,new_gross_salary=new_gross_salary,previous_gross_salary=old_gross_salary,old_working_place=old_working_place,new_working_place=new_working_place,old_shift=old_shift_name,new_shift=new_shift_name,old_over_time=old_over_time,new_over_time=new_over_time,applicable_date=applicable_date,joining_date=employee_instance.joining_date)
                employee_update=employee_models.Employees.objects.filter(id=employee).update(leave_approver=new_leave_approver,designation=new_designation,gross_salary=new_gross_salary,department=new_department,working_place=new_working_place,shift_name=new_shift_name,over_time=new_over_time,branch=new_branch,sister_organization=new_sister_organization)
                return redirect('transfer-index-list')
        context = {
        'form':form,
        'user_permission_list':user_permission_list
        }
        return render(request,'hr_app/transfer/transfer.html',context)  

    elif request.user.user_type == 'Sister_Organization_admin':
        employees=employee_models.Employees.objects.get(id=employee)
        employee_instance=employee_models.Employees.objects.get(id=employee)
        form=transfer_forms.SisterAdminUpdateEmployeeInformationForm(instance=employee_instance)
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=request.user.sister_organization_id)
        form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id)
        form.fields['leave_approver'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id).order_by('name_en') 
        form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id)
        form.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id)
        form.fields['designation'].queryset = designation_models.Designations.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id)
        if request.method == "POST":
            form=transfer_forms.SisterAdminUpdateEmployeeInformationForm(request.POST,instance=employee_instance)
            print('form',form.errors)
            if form.is_valid():
                mother_organization_id=employees.mother_organization
                sister_organization_id=employees.sister_organization
                branch_id=employees.branch
                old_shift_name=employees.shift_name
                if employees.leave_approver:
                    old_leave_approver=employees.leave_approver
                else:
                     old_leave_approver=employees
                old_working_place=employees.working_place
                old_gross_salary=employees.gross_salary
                old_over_time=employees.over_time
                old_department=employees.department
                old_designation=employees.designation
                new_shift_name=form.cleaned_data['shift_name']
                new_leave_approver=form.cleaned_data['leave_approver']
                new_working_place=form.cleaned_data['working_place']
                new_over_time=form.cleaned_data['over_time']
                new_gross_salary=employees.gross_salary
                new_branch=form.cleaned_data['branch']
                new_sister_organization = employees.sister_organization
                new_department=form.cleaned_data['department']
                new_designation=form.cleaned_data['designation']
                applicable_date=form.cleaned_data['applicable_date']
                el_payment_list=el_payment_models.ELPayment.objects.filter(employee__id=employee)
                if el_payment_list:
                    el_payment_list.update(branch=new_branch,sister_organization=new_sister_organization)
                transfer_models.Transfers.objects.create(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,employee=employee_instance,new_leave_approver=new_leave_approver,old_leave_approver=old_leave_approver,old_designation=old_designation,new_designation=new_designation,old_department=old_department,new_department=new_department,new_gross_salary=new_gross_salary,previous_gross_salary=old_gross_salary,old_working_place=old_working_place,new_working_place=new_working_place,old_shift=old_shift_name,new_shift=new_shift_name,old_over_time=old_over_time,new_over_time=new_over_time,applicable_date=applicable_date,joining_date=employee_instance.joining_date)
                employee_update=employee_models.Employees.objects.filter(id=employee).update(leave_approver=new_leave_approver,designation=new_designation,gross_salary=new_gross_salary,department=new_department,working_place=new_working_place,shift_name=new_shift_name,over_time=new_over_time,branch=new_branch,sister_organization=new_sister_organization)
                return redirect('transfer-index-list')
        context = {
        'form':form,
        'user_permission_list':user_permission_list,
        }
        return render(request,'hr_app/transfer/transfer.html',context)  
    elif request.user.user_type == 'Branch':
        employees=employee_models.Employees.objects.get(id=employee)
        employee_instance=employee_models.Employees.objects.get(id=employee)
        
        form=transfer_forms.BranchUserUpdateEmployeeInformationForm(instance=employee_instance)
        form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id,branch__id=request.user.branch_id)
        form.fields['leave_approver'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id).order_by('name_en') 
        form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id)
        form.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id)
        form.fields['designation'].queryset = designation_models.Designations.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id,branch__id=request.user.branch_id)
        if request.method == "POST":
            form=transfer_forms.BranchUserUpdateEmployeeInformationForm(request.POST,instance=employee_instance)
            # print('form',form.errors)
            if form.is_valid():
                mother_organization_id=employees.mother_organization
                sister_organization_id=employees.sister_organization
                branch_id=employees.branch
                old_shift_name=employees.shift_name
                old_leave_approver=employees.leave_approver
                old_working_place=employees.working_place
                old_gross_salary=employees.gross_salary
                old_over_time=employees.over_time
                old_department=employees.department
                old_designation=employees.designation
                new_shift_name=form.cleaned_data['shift_name']
                new_leave_approver=form.cleaned_data['leave_approver']
                new_working_place=form.cleaned_data['working_place']
                new_over_time=form.cleaned_data['over_time']
                new_gross_salary=employees.gross_salary
                new_department=form.cleaned_data['department']
                new_designation=form.cleaned_data['designation']
                applicable_date=form.cleaned_data['applicable_date']
                transfer_models.Transfers.objects.create(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,employee=employee_instance,new_leave_approver=new_leave_approver,old_leave_approver=old_leave_approver,old_designation=old_designation,new_designation=new_designation,old_department=old_department,new_department=new_department,new_gross_salary=new_gross_salary,previous_gross_salary=old_gross_salary,old_working_place=old_working_place,new_working_place=new_working_place,old_shift=old_shift_name,new_shift=new_shift_name,old_over_time=old_over_time,new_over_time=new_over_time,applicable_date=applicable_date,joining_date=employee_instance.joining_date,new_sister_organization=sister_organization_id,new_branch=branch_id)
                employee_update=employee_models.Employees.objects.filter(id=employee).update(leave_approver=new_leave_approver,designation=new_designation,gross_salary=new_gross_salary,department=new_department,working_place=new_working_place,shift_name=new_shift_name,over_time=new_over_time,sister_organization=sister_organization_id,branch=branch_id)
                return redirect('transfer-index-list')
        context = {
        'form':form,
        'user_permission_list':user_permission_list,
        }
        return render(request,'hr_app/transfer/transfer.html',context)  

@login_required
def transfer_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if request.user.is_superuser == True or 'hr_employee_transfer' in request.user.hrm_permissions:
        if request.method == 'POST':
            form = global_forms.SuperUserSearchForms(request.POST)
            if form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization']
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']

                transfer_list = transfer_models.Transfers.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                
                context = {
                    'transfer_list':transfer_list,
                    'form': form,
                    'user_permission_list':user_permission_list
                }
                return render(request,'hr_app/transfer/index.html',context)
        else:
            form = global_forms.SuperUserSearchForms()
            transfer_list = transfer_models.Transfers.objects.all()
            page = request.GET.get('page', 1)
            paginator = Paginator(transfer_list, 100)
            try:
                transfer_list = paginator.page(page)
            except PageNotAnInteger:
                transfer_list = paginator.page(1)
            except EmptyPage:
                transfer_list = paginator.page(paginator.num_pages)
            
        context = {
            'form': form,
            'transfer_list':transfer_list,
            
        }
        return render(request,'hr_app/transfer/index.html',context)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        notification=global_function.notifications(request)
        transfer_list = transfer_models.Transfers.objects.filter(branch__id = request.user.branch.id)
        page = request.GET.get('page', 1)
        paginator = Paginator(transfer_list, 100)
        try:
            transfer_list = paginator.page(page)
        except PageNotAnInteger:
            transfer_list = paginator.page(1)
        except EmptyPage:
            transfer_list = paginator.page(paginator.num_pages)
        context = {
            'transfer_list':transfer_list,
            'notification':notification,
            'user_permission_list':user_permission_list,
        }
        return render(request,'hr_app/transfer/index.html',context)
    elif request.user.user_type == 'Sister_Organization_admin':
        if request.method == 'POST':
            form = global_forms.SisterAdminSearchForms(request.POST)
            if form.is_valid():
                # mother_organization_id = form.cleaned_data['mother_organization']
                # sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']

                transfer_list = transfer_models.Transfers.objects.filter( branch__id = branch_id.id)
                
                context = {
                    'transfer_list':transfer_list,
                    'form': form
                }
                return render(request,'hr_app/transfer/index.html',context)
        else:
            form = global_forms.SisterAdminSearchForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=request.user.sister_organization_id)
            transfer_list = transfer_models.Transfers.objects.filter(sister_organization__id=request.user.sister_organization_id)
            page = request.GET.get('page', 1)
            paginator = Paginator(transfer_list, 100)
            try:
                transfer_list = paginator.page(page)
            except PageNotAnInteger:
                transfer_list = paginator.page(1)
            except EmptyPage:
                transfer_list = paginator.page(paginator.num_pages)
            
        context = {
            'form': form,
            'transfer_list':transfer_list,
            
        }
        return render(request,'hr_app/transfer/index.html',context)
        
@login_required
def load_employee(request):
    branch_id = request.GET.get('branch')
    employee = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
    return render(request, 'payroll/promotion/load_employee.html', {'employees': employee})
