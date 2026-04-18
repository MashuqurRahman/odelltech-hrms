from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from buyer_app.views.payroll_app import global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
from datetime import datetime
from permission_app.views import permission_function
from payroll_app.forms import payroll_forms,increment_entry_forms
def increment_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    notification=global_function.notifications(request)
    if 'increment_entry_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = increment_entry_forms.SuperUserIncrementForms(request.POST)
                month_form=increment_entry_forms.YearMonthWiseForm(request.POST)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    print(mother_organization_id)
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year'] 
                request.session['increment_mother'] = int(mother_organization_id.id)
                request.session['increment_sister'] = int(sister_organization_id.id)
                request.session['increment_branch'] = int(branch_id.id)
                request.session['increment_month'] = int(month)
                request.session['increment_year'] = int(year)
                return redirect('increment-index')
            elif request.user.user_type=='Mother_Organization_admin':
                form = increment_entry_forms.MotherAdminIncrementForms(request.POST)
                month_form=increment_entry_forms.YearMonthWiseForm(request.POST)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=form.cleaned_data['sister_organization']
                    branch_id=form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year'] 
               
                request.session['increment_mother'] = int(mother_organization_id.id)
                request.session['increment_sister'] = int(sister_organization_id.id)
                request.session['increment_branch'] = int(branch_id.id)
                request.session['increment_month'] = int(month)
                request.session['increment_year'] = int(year)
                return redirect('increment-index')
            elif request.user.user_type=='Sister_Organization_admin':
                form = increment_entry_forms.SisterAdminIncrementForms(request.POST)
                month_form=increment_entry_forms.YearMonthWiseForm(request.POST)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=request.user.sister_organization
                    branch_id=form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year'] 
               
                request.session['increment_mother'] = int(mother_organization_id.id)
                request.session['increment_sister'] = int(sister_organization_id.id)
                request.session['increment_branch'] = int(branch_id.id)
                request.session['increment_month'] = int(month)
                request.session['increment_year'] = int(year)
                return redirect('increment-index')
     
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                if request.user.user_type == 'Branch':
                    month_form=increment_entry_forms.YearMonthWiseForm(request.POST)
                    # UserMovementForm
                elif request.user.user_type == 'Regular':
                    month_form=increment_entry_forms.YearMonthWiseForm(request.POST)
                if month_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=request.user.sister_organization
                    branch_id=request.user.branch
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year'] 
               
                request.session['increment_mother'] = int(mother_organization_id.id)
                request.session['increment_sister'] = int(sister_organization_id.id)
                request.session['increment_branch'] = int(branch_id.id)
                request.session['increment_month'] = int(month)
                request.session['increment_year'] = int(year)
                return redirect('increment-index')
        else:
            if request.user.is_superuser==True:
                form = increment_entry_forms.SuperUserIncrementForms()
                month_form=increment_entry_forms.YearMonthWiseForm()
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = increment_entry_forms.MotherAdminIncrementForms()
                month_form=increment_entry_forms.YearMonthWiseForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = increment_entry_forms.SisterAdminIncrementForms()
                month_form=increment_entry_forms.YearMonthWiseForm()
                form.fields['branch'].queryset=branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                #form = movement_forms.BranchUserMovementForm()
                if request.user.user_type == 'Branch':
                    month_form=increment_entry_forms.YearMonthWiseForm()
                elif request.user.user_type == 'Regular':
                    month_form=increment_entry_forms.YearMonthWiseForm()
                
                context = {'month_form': month_form,'notification':notification,'user_permission_list': user_permission_list}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'month_form': month_form,'notification':notification,'user_permission_list': user_permission_list}
            return render(request, 'buyer_app/payroll_app/increment/create.html', context)
        else:            
            context = {'form': form,'user_permission_list': user_permission_list,'month_form':month_form}
            return render(request, 'buyer_app/payroll_app/increment/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html',{'user_permission_list':user_permission_list})



def increment_index_views(request):
    mother_organization_id=request.session['increment_mother']
    sister_organization_id=request.session['increment_sister']
    branch_id=request.session['increment_branch']
    month=request.session['increment_month'] 
    year=request.session['increment_year'] 
    if request.user.is_superuser==True:
        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',employee_increment__isnull=True,joining_date__year__lt=year)
        context = {
        'employee_list':employee_list,
        }
        return render(request,'buyer_app/payroll_app/increment/index.html',context)
    elif request.user.user_type=='Mother_Organization_admin':
        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',employee_increment__isnull=True,joining_date__year__lt=year)
        context = {
        'employee_list':employee_list,
        }
        return render(request,'buyer_app/payroll_app/increment/index.html',context)
    elif request.user.user_type=='Sister_Organization_admin':
        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',employee_increment__isnull=True,joining_date__year__lt=year)
        context = {
        'employee_list':employee_list,
        }
        return render(request,'buyer_app/payroll_app/increment/index.html',context)  
    elif request.user.user_type == 'Branch':
        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',employee_increment__isnull=True,joining_date__year__lt=year)
        context = {
        'employee_list':employee_list,
        }
        return render(request,'buyer_app/payroll_app/increment/index.html',context)  
         
def employe_wise_increment_entry_views(request,id):
    user_permission_list = permission_function.has_permissions(request)
    notification=global_function.notifications(request)
    if 'increment_entry' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        month=request.session['increment_month'] 
        year=request.session['increment_year']  
        if request.user.is_superuser==True or  request.user.user_type=='Mother_Organization_admin' or request.user.user_type=='Sister_Organization_admin' or request.user.user_type == 'Branch' :
            employee=employee_models.Employees.objects.get(id=id)
            experiences= employee_models.EmployeeExperiences.objects.filter(employee__id =id)
            educations = employee_models.EmployeeEducations.objects.filter(employee__id = id) 
            biometric_ids = employee_models.BiometricIDs.objects.filter(employee__id = id)
            form = increment_entry_forms.IncrementCreateForm()
            if request.method == 'POST':
                form = increment_entry_forms.IncrementCreateForm(request.POST)
                if form.is_valid():
                    increment_amount=form.cleaned_data['increment_amount']
                    increment_form = form.save(commit=False)
                    increment_form.mother_organization = employee.mother_organization
                    increment_form.sister_organization = employee.sister_organization
                    increment_form.branch = employee.branch
                    increment_form.month=month
                    increment_form.year=year
                    increment_form.employee=employee
                    increment_form.created_user=request.user
                    increment_form.previous_gross=employee.gross_salary
                    gross=employee.gross_salary+increment_amount
                    increment_form.gross=employee.gross_salary+increment_amount
                    # print('ashrfaul')
                    increment_form.save()
                    employee_increment=employee_models.Employees.objects.filter(id=id).update(gross_salary=gross)
                    messages.success(request, 'Success: increment created!!')
                    return redirect('increment-index')
            context = {
                'form': form,
                'employee':employee, 
                'experiences':experiences,
                'educations':educations,
                'biometric_ids':biometric_ids,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'buyer_app/payroll_app/increment/increment_create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html',{'user_permission_list':user_permission_list})