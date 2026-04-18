from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
from datetime import datetime,date
from permission_app.views import permission_function
from payroll_app.forms import payroll_forms,increment_entry_forms
from payroll_app.models import increment_models
from django.http import HttpResponseRedirect
from django.urls import reverse
def increment_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    notification=global_function.notifications(request)
    if 'increment_entry_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = increment_entry_forms.SuperUserIncrementForms(request.POST)
                month_form=increment_entry_forms.YearMonthWiseStatusForm(request.POST)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    print(mother_organization_id)
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year'] 
                    status=month_form.cleaned_data['status'] 
                request.session['increment_mother'] = int(mother_organization_id.id)
                request.session['increment_sister'] = int(sister_organization_id.id)
                request.session['increment_branch'] = int(branch_id.id)
                request.session['increment_month'] = int(month)
                request.session['increment_year'] = int(year)
                request.session['increment_status']=status
                return redirect('increment-index')
            elif request.user.user_type=='Mother_Organization_admin':
                form = increment_entry_forms.MotherAdminIncrementForms(request.POST)
                month_form=increment_entry_forms.YearMonthWiseStatusForm(request.POST)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=form.cleaned_data['sister_organization']
                    branch_id=form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year'] 
                    status=month_form.cleaned_data['status'] 
               
                request.session['increment_mother'] = int(mother_organization_id.id)
                request.session['increment_sister'] = int(sister_organization_id.id)
                request.session['increment_branch'] = int(branch_id.id)
                request.session['increment_month'] = int(month)
                request.session['increment_year'] = int(year)
                request.session['increment_status']=status
                return redirect('increment-index')
            elif request.user.user_type=='Sister_Organization_admin':
                form = increment_entry_forms.SisterAdminIncrementForms(request.POST)
                month_form=increment_entry_forms.YearMonthWiseStatusForm(request.POST)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=request.user.sister_organization
                    branch_id=form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year'] 
                    status=month_form.cleaned_data['status'] 
                request.session['increment_mother'] = int(mother_organization_id.id)
                request.session['increment_sister'] = int(sister_organization_id.id)
                request.session['increment_branch'] = int(branch_id.id)
                request.session['increment_month'] = int(month)
                request.session['increment_year'] = int(year)
                request.session['increment_status']=status
                return redirect('increment-index')
     
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                if request.user.user_type == 'Branch':
                    month_form=increment_entry_forms.YearMonthWiseStatusForm(request.POST)
                    # UserMovementForm
                elif request.user.user_type == 'Regular':
                    month_form=increment_entry_forms.YearMonthWiseStatusForm(request.POST)
                if month_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=request.user.sister_organization
                    branch_id=request.user.branch
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year'] 
                    status=month_form.cleaned_data['status'] 
                request.session['increment_mother'] = int(mother_organization_id.id)
                request.session['increment_sister'] = int(sister_organization_id.id)
                request.session['increment_branch'] = int(branch_id.id)
                request.session['increment_month'] = int(month)
                request.session['increment_year'] = int(year)
                request.session['increment_status']=status
                return redirect('increment-index')
        else:
            if request.user.is_superuser==True:
                form = increment_entry_forms.SuperUserIncrementForms()
                month_form=increment_entry_forms.YearMonthWiseStatusForm()
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = increment_entry_forms.MotherAdminIncrementForms()
                month_form=increment_entry_forms.YearMonthWiseStatusForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = increment_entry_forms.SisterAdminIncrementForms()
                month_form=increment_entry_forms.YearMonthWiseStatusForm()
                form.fields['branch'].queryset=branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                #form = movement_forms.BranchUserMovementForm()
                if request.user.user_type == 'Branch':
                    month_form=increment_entry_forms.YearMonthWiseStatusForm()
                elif request.user.user_type == 'Regular':
                    month_form=increment_entry_forms.YearMonthWiseStatusForm()
                
                context = {'month_form': month_form,'notification':notification,'user_permission_list': user_permission_list}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'month_form': month_form,'notification':notification,'user_permission_list': user_permission_list}
            return render(request, 'payroll/increment/create.html', context)
        else:            
            context = {'form': form,'user_permission_list': user_permission_list,'month_form':month_form}
            return render(request, 'payroll/increment/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


from django.db.models import OuterRef, Subquery
def increment_index_views(request):
    mother_organization_id=request.session['increment_mother']
    sister_organization_id=request.session['increment_sister']
    branch_id=request.session['increment_branch']
    month=request.session['increment_month'] 
    year=request.session['increment_year'] 
    status=request.session['increment_status']
    if request.user.is_superuser==True:
        if status == 'regular':
            exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id).values_list('employee',flat=True)
            if int(month) == 12:
                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,emplyment_status = 'running',joining_date__lte=date(2023, 12, 31)).exclude(grade=None)|employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31),grade=None).exclude(id__in=list(exclude_id))
            else:
                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(id__in=list(exclude_id)).exclude(grade=None)
            context = {
            'employee_list':employee_list,
            'special':0
            }
            return render(request,'payroll/increment/index.html',context)
        else:
            exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id).values_list('employee',flat=True)
            latest_increments_employee_ids = increment_models.Increments.objects.filter(branch__id=branch_id,month=month,year__lt=year,status='approved',employee__grade=None,id=Subquery(increment_models.Increments.objects.filter(employee=OuterRef('employee')).order_by('-year', '-month', '-created_date').values('id')[:1])).values_list('employee',flat=True)

            emloyee_who_got_at_least_one_inc = increment_models.Increments.objects.filter(status='approved',employee__emplyment_status='running',employee__grade=None).values_list('employee',flat=True)

            employee_ids=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year,grade=None).values_list('id',flat=True).exclude(id__in=list(emloyee_who_got_at_least_one_inc))

            new_list=list(employee_ids)+list(latest_increments_employee_ids)
            employee_list=employee_models.Employees.objects.filter(id__in=list(new_list)).exclude(id__in=list(exclude_id))
            context = {
            'employee_list':employee_list,
            'special':0
            }
            return render(request,'payroll/increment/index.html',context)
    elif request.user.user_type=='Mother_Organization_admin':
        exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id).values_list('employee',flat=True)
        if int(month) == 12:
            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,emplyment_status = 'running',joining_date__lte=date(2023, 12, 31)).exclude(grade=None)|employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31),grade=None).exclude(id__in=list(exclude_id))
        else:
            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31),grade=None).exclude(id__in=list(exclude_id))
        context = {
        'employee_list':employee_list,
        'special':0
        }
        return render(request,'payroll/increment/index.html',context)
    elif request.user.user_type=='Sister_Organization_admin':
        exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id).values_list('employee',flat=True)
        if int(month) == 12:
            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,emplyment_status = 'running',joining_date__lte=date(2023, 12, 31)).exclude(grade=None)|employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31),grade=None).exclude(id__in=list(exclude_id))
        else:
            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31),grade=None).exclude(id__in=list(exclude_id))
        context = {
        'employee_list':employee_list,
        'special':0
        }
        return render(request,'payroll/increment/index.html',context)  
    elif request.user.user_type == 'Branch':
        # print('month',month,'year',year)
        exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id).values_list('employee',flat=True)
        # print('exclude_id',len(exclude_id))
        if status == 'regular':
            if int(month) == 12:
                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,emplyment_status = 'running',joining_date__lte=date(2023, 12, 31)).exclude(grade=None)|employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(grade=None)
                employee_list=employee_list.exclude(id__in=list(exclude_id))
                # print('jkhkjhdkdsj')
            else:
                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(id__in=list(exclude_id)).exclude(grade=None)
                employee_list=employee_list.exclude(id__in=list(exclude_id))
            context = {
            'employee_list':employee_list,
            'special':0
            }
            return render(request,'payroll/increment/index.html',context)  
        else:
            
            exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id).values_list('employee',flat=True)
            latest_increments_employee_ids = increment_models.Increments.objects.filter(branch__id=branch_id,month=month,year__lt=year,status='approved',employee__grade=None,id=Subquery(increment_models.Increments.objects.filter(employee=OuterRef('employee')).order_by('-year', '-month', '-created_date').values('id')[:1])).values_list('employee',flat=True)

            emloyee_who_got_at_least_one_inc = increment_models.Increments.objects.filter(status='approved',employee__emplyment_status='running',employee__grade=None).values_list('employee',flat=True)
         
            employee_ids=employee_models.Employees.objects.filter(branch__id=branch_id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year,grade=None).values_list('id',flat=True).exclude(id__in=list(emloyee_who_got_at_least_one_inc))

            new_list=list(employee_ids)+list(latest_increments_employee_ids)
            employee_list=employee_models.Employees.objects.filter(id__in=list(new_list)).exclude(id__in=list(exclude_id))
            employee_list=employee_list.exclude(id__in=list(exclude_id))
            context = {
            'employee_list':employee_list,
            'special':0
            }
            return render(request,'payroll/increment/index.html',context)
    
def increment_index_views_befor_entry(request):
 
    
    if request.user.user_type == 'Branch':
        employee_list=increment_models.Increments.objects.filter(branch=request.user.branch).order_by('-id')
        context = {
        'employee_list':employee_list,
        }
        return render(request,'payroll/increment/all_index.html',context)  
    elif request.user.user_type=='Sister_Organization_admin':   
        employee_list=increment_models.Increments.objects.filter( sister_organization_id=request.user.sister_organization).order_by('-id')
        context = {
        'employee_list':employee_list,
        }
        return render(request,'payroll/increment/all_index.html',context)    
@login_required
def increment_delete_view(request,pk):
    try:
        selected_increment = get_object_or_404(increment_models.Increments, id = pk)  
        if selected_increment.status=='approved': 
            employee_models.Employees.objects.filter(id=selected_increment.employee.id).update(gross_salary=selected_increment.previous_gross)
        selected_increment.delete()
        messages.success(request, 'Increment is Deleted')
        return redirect('all-increment-index')
    except Exception as e:
        messages.error(request, 'Delete is not possible. {}'.format(e))
        return HttpResponseRedirect(reverse('all-increment-index'))

       
def employe_wise_increment_entry_views(request,id,special=0):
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
            if employee.grade==None:
                form.fields['increment_amount'].initial=round((employee.gross_salary-2450)*(3.5/100))
            else:
                
                    form.fields['increment_amount'].initial=round((employee.gross_salary-2450)*(9/100))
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
                    if special == 0:
                        if employee.grade != None:
                            increment_form.increment_type='regular'
                        else:
                            increment_form.increment_type='staff'
                        increment_form.save()
                        # employee_increment=employee_models.Employees.objects.filter(id=id).update(gross_salary=gross)
                        messages.success(request, 'Success: increment created!!')
                        return redirect('increment-index')

                    else:
                        increment_form.increment_type='special'
                        # print('ashrfaul')
                        increment_form.save()
                        # employee_increment=employee_models.Employees.objects.filter(id=id).update(gross_salary=gross)
                        messages.success(request, 'Success: increment created!!')
                        return redirect('special-increment-index')
            context = {
                'form': form,
                'employee':employee, 
                'experiences':experiences,
                'educations':educations,
                'biometric_ids':biometric_ids,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'payroll/increment/increment_create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


def special_increment_index_views(request):
    mother_organization_id=request.session['increment_mother']
    sister_organization_id=request.session['increment_sister']
    branch_id=request.session['increment_branch']
    month=request.session['increment_month'] 
    year=request.session['increment_year'] 
    status=request.session['increment_status'] 
    if request.user.is_superuser==True:
        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,emplyment_status = 'running')
        context = {
        'employee_list':employee_list,
        'special':1
        }
        return render(request,'payroll/increment/index.html',context)
    elif request.user.user_type=='Mother_Organization_admin':
        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,emplyment_status = 'running')
        context = {
        'employee_list':employee_list,
        'special':1
        }
        return render(request,'payroll/increment/index.html',context)
    elif request.user.user_type=='Sister_Organization_admin':
        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,emplyment_status = 'running')
        context = {
        'employee_list':employee_list,
        'special':1
        }
        return render(request,'payroll/increment/index.html',context)  
    elif request.user.user_type == 'Branch':
        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id,emplyment_status = 'running')
        context = {
        'employee_list':employee_list,
        'special':1
        }
        return render(request,'payroll/increment/index.html',context)  


def special_increment_create_view(request):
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
                request.session['increment_status']='special'
                return redirect('special-increment-index')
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
                request.session['increment_status']='special'

                return redirect('special-increment-index')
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
                request.session['increment_status']='special'

                return redirect('special-increment-index')
     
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
                request.session['increment_status']='special'

                return redirect('special-increment-index')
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
            return render(request, 'payroll/increment/spacial_create.html', context)
        else:            
            context = {'form': form,'user_permission_list': user_permission_list,'month_form':month_form}
            return render(request, 'payroll/increment/spacial_create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    
@login_required
def increment_approval_create(request):
    if request.user.is_superuser==True:
        if request.method == 'POST':
            form = increment_entry_forms.IncreamentApprovalLevelForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Increment Approval Level is Created Successfully')
                return redirect('increment_approval_index')
        else:
            form = increment_entry_forms.IncreamentApprovalLevelForm()
        return render(request, 'payroll/increment/approval_level/create.html', {'form': form})
    else:
        return render(request, 'permission_app/permission_denied/index.html')
@login_required
def increment_approval_index(request):
    if request.user.is_superuser == True:
        levels = increment_models.IncreamentApprovalLevel.objects.all()
        context={'level_list': levels}
        return render(request, 'payroll/increment/approval_level/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def increment_approval_update(request, pk):
    if request.user.is_superuser == True:

        level = get_object_or_404(increment_models.IncreamentApprovalLevel, pk=pk)
        if request.method == 'POST':
            form = increment_entry_forms.IncreamentApprovalLevelUpdateForm(request.POST, instance=level)
            if form.is_valid():
                form.save()
                messages.success(request, 'Increment Approval Level is Updated Successfully')

                return redirect('increment_approval_index')
        else:
            form = increment_entry_forms.IncreamentApprovalLevelUpdateForm(instance=level)
        return render(request, 'payroll/increment/approval_level/update.html', {'form': form})
    else:
        return render(request, 'permission_app/permission_denied/index.html')   
    

@login_required
def increment_approval_delete(request,pk):
    try:
        selected_increment_approval = get_object_or_404(increment_models.IncreamentApprovalLevel, id = pk)   
        selected_increment_approval.delete()
        messages.success(request, 'Increment Approval Level is Deleted Successfully')
        return redirect('increment_approval_index')
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('increment_approval_index'))


@login_required
def increment_approval_users_create(request):
    if request.user.is_superuser==True:
        if request.method == 'POST':
            form = increment_entry_forms.IncrementApprovalUsersForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'increment approval user created')
                return redirect('increment_approval_user_index')
        else:
            form = increment_entry_forms.IncrementApprovalUsersForm()
        return render(request, 'payroll/increment/approval_user/create.html', {'form': form})
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    

@login_required
def increment_approval_users_index(request):
    if request.user.is_superuser == True:
        level_user = increment_models.IncrementApprovalUsers.objects.all()
        context={'level_user_list': level_user}
        return render(request, 'payroll/increment/approval_user/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    

@login_required
def increment_approval_users_update(request, pk):
    if request.user.is_superuser == True:

        level_user = get_object_or_404(increment_models.IncrementApprovalUsers, pk=pk)
        if request.method == 'POST':
            form = increment_entry_forms.IncrementApprovalUsersUpdateForm(request.POST, instance=level_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'increment approval user updated')

                return redirect('increment_approval_user_index')
        else:
            form = increment_entry_forms.IncrementApprovalUsersUpdateForm(instance=level_user)
        return render(request, 'payroll/increment/approval_user/update.html', {'form': form})
    else:
        return render(request, 'permission_app/permission_denied/index.html')   
    

@login_required
def increment_approval_user_delete(request,pk):
    try:
        selected_increment_approval_user = get_object_or_404(increment_models.IncrementApprovalUsers, id = pk)   
        selected_increment_approval_user.delete()
        messages.success(request, 'increment approval user Deleted is')
        return redirect('increment_approval_user_index')
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('increment_approval_user_index'))



@login_required
def increment_requests_view(request,pk):
    current_month = datetime.now().month
    current_year = datetime.now().year
    month = current_month
    year = current_year
    month_form = increment_entry_forms.YearMonthWiseForm(initial={'month': current_month, 'year': current_year})
    if request.method == "POST":
        month_form = increment_entry_forms.YearMonthWiseForm(request.POST)
        if month_form.is_valid():
            month = month_form.cleaned_data.get('month')
            year = month_form.cleaned_data.get('year')

    try:
        user_level_obj=increment_models.IncrementApprovalUsers.objects.get(user=request.user)
        user_level=user_level_obj.approval_level
    except:
        user_level_obj=None
    if user_level_obj is None:
        if request.user.user_type == 'Regular':
            return render(request, 'permission_app/permission_denied/index.html') 
        central_level_id=increment_models.IncreamentSisterOrganizationEnlistment.objects.filter(sister_organization=request.user.sister_organization).values_list('approval_level',flat=True)
        # approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True,id__in=list(central_level_id)).values_list('id',flat=True)
        approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True,id__in=list(central_level_id)).values_list('id',flat=True)
        approval_levels_management_id = increment_models.IncreamentApprovalLevel.objects.filter(is_management=True,is_active=True).values_list('id',flat=True)
        approval_levels_ids = increment_models.IncreamentApprovalLevel.objects.filter(branch=request.user.branch,is_active=True).values_list('id',flat=True)
        all_id=set(list(approval_levels_central_id)+list(approval_levels_management_id)+list(approval_levels_ids))
        approval_levels = increment_models.IncreamentApprovalLevel.objects.filter(id__in=list(all_id)).order_by('order')
        increment_requests=increment_models.Increments.objects.filter(branch=request.user.branch,status='pending',month=month,year=year)
    elif request.user.is_superuser == True:
        sister=sister_organization_models.SisterOrganizations.objects.get(id=pk).id
        central_level_id=increment_models.IncreamentSisterOrganizationEnlistment.objects.filter(sister_organization__id=sister).values_list('approval_level',flat=True)
        # approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True,id__in=list(central_level_id)).values_list('id',flat=True)
        approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True,id__in=list(central_level_id)).values_list('id',flat=True)
        approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True).values_list('id',flat=True)
        approval_levels_management_id = increment_models.IncreamentApprovalLevel.objects.filter(is_management=True,is_active=True).values_list('id',flat=True)

        approval_levels_ids = increment_models.IncreamentApprovalLevel.objects.filter(sister_organization__id=sister,is_active=True).values_list('id',flat=True)
        all_id=set(list(approval_levels_central_id)+list(approval_levels_management_id)+list(approval_levels_ids))
        approval_levels = increment_models.IncreamentApprovalLevel.objects.filter(id__in=list(all_id)).order_by('order')
        increment_requests=increment_models.Increments.objects.filter(sister_organization__id=sister,status='pending',month=month,year=year)
    elif user_level_obj.approval_level.is_central_user == False:
        central_level_id=increment_models.IncreamentSisterOrganizationEnlistment.objects.filter(sister_organization=request.user.sister_organization).values_list('approval_level',flat=True)
        # approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True,id__in=list(central_level_id)).values_list('id',flat=True)
        approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True,id__in=list(central_level_id)).values_list('id',flat=True)
        approval_levels_management_id = increment_models.IncreamentApprovalLevel.objects.filter(is_management=True,is_active=True).values_list('id',flat=True)

        approval_levels_ids = increment_models.IncreamentApprovalLevel.objects.filter(branch=request.user.branch,is_active=True).values_list('id',flat=True)
        all_id=set(list(approval_levels_central_id)+list(approval_levels_management_id)+list(approval_levels_ids))
        approval_levels = increment_models.IncreamentApprovalLevel.objects.filter(id__in=list(all_id)).order_by('order')
        increment_requests=increment_models.Increments.objects.filter(branch=request.user.branch,status='pending',month=month,year=year)
    else:
        sister=sister_organization_models.SisterOrganizations.objects.get(id=pk).id

        central_level_id=increment_models.IncreamentSisterOrganizationEnlistment.objects.filter(sister_organization__id=sister).values_list('approval_level',flat=True)
        # approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True,id__in=list(central_level_id)).values_list('id',flat=True)
        approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True,id__in=list(central_level_id)).values_list('id',flat=True)
        approval_levels_management_id = increment_models.IncreamentApprovalLevel.objects.filter(is_management=True,is_active=True).values_list('id',flat=True)

        approval_levels_ids = increment_models.IncreamentApprovalLevel.objects.filter(sister_organization__id=sister,is_active=True).values_list('id',flat=True)
        all_id=set(list(approval_levels_central_id)+list(approval_levels_management_id)+list(approval_levels_ids))
        approval_levels = increment_models.IncreamentApprovalLevel.objects.filter(id__in=list(all_id)).order_by('order')
        increment_requests=increment_models.Increments.objects.filter(sister_organization__id=sister,status='pending',month=month,year=year)

    if request.method == "POST":
        approval_ids = request.POST.getlist("approval_ids[]")  # Get selected approval IDs
        if approval_ids:
            for approval_id in approval_ids:
                approval_instance = increment_models.IncrementApprovalStatus.objects.get(id=approval_id)
                approved_amount = request.POST.get(f"approved_amount_{approval_id}")
                approval_instance.approved_by = request.user
                approval_instance.approved_at = datetime.now()
                if approved_amount != 0:
                    approval_instance.status = "approved"
                    approval_instance.approved_amount = approved_amount
                    if approval_instance.level.is_management == True:
                        employee_gross=float(approval_instance.request.previous_gross)+ float(approved_amount)
                        employee_models.Employees.objects.filter(id=approval_instance.request.employee.id).update(gross_salary=employee_gross)
                        increment_models.Increments.objects.filter(id=approval_instance.request.id).update(status='approved',increment_amount=float(approved_amount),gross=employee_gross)
                else:
                    
                    if approval_instance.level.is_management == True:
                        approval_instance.request.status='rejected'
                        approval_instance.request.save()

                    approval_instance.status = "rejected"
                    approval_instance.approved_amount = 0
                approval_instance.save()
            messages.success(request, 'Increment Approved Successfully') 
            if len(increment_requests)>0:
                return redirect("increment_approval_request_index", pk) 
            else:
                return redirect("approval-entry-index")
             
    requests_data={
    "special": [],
        "staff": [],
        "regular": []
    }
    for req in increment_requests:
        # approvals_dict = {ap.level.id: ap for ap in req.approvals.all()}
        approvals_dict={}
        for ap in req.approvals.all():
            temp={}
            temp['ap_status']=ap
            if request.user.is_superuser == True or user_level_obj is None:
                # messages.error(request, 'You are not authorized to access this page.')
                print('P')
            elif ap.level==user_level:
                if ap.status == "pending":
                    temp['is_form']=True

                    if user_level.is_central_user:
                        temp_level = user_level.previous_level
                        temp_flag=False
                        while temp_level != None:
                            if temp_level is not None:
                                
                                if increment_models.IncrementApprovalStatus.objects.filter(level=temp_level,status="approved",request=req):
                                    previous_level=temp_level
                                    temp_flag=True
                                    break
                                else:
                                    temp_level=temp_level.previous_level
                        if temp_level is None:
                            previous_level = increment_models.IncreamentApprovalLevel.objects.filter(branch=req.branch, is_active=True, is_central_user=False).order_by('-order').first()
                    else:
                        previous_level = ap.level.previous_level
                    previous_level_flag=False
                    while previous_level != None:
                        try:
                            temp['initial']=increment_models.IncrementApprovalStatus.objects.get(level=previous_level,status="approved",request=req).approved_amount
                            previous_level_flag=True
                            break
                        except:
                            previous_level=previous_level.previous_level
                    if previous_level_flag == False:
                        temp['initial']=req.increment_amount
            else:
                temp['is_form']=False
            approvals_dict[ap.level.id]=temp
        if req.increment_type in requests_data:
            requests_data[req.increment_type].append({"request": req, "approvals": approvals_dict})
    context={
    'requests_data':requests_data,
    "approval_levels": approval_levels,
    'month':datetime(1900, int(month), 1).strftime('%B'),
    'year':year,
    'month_form':month_form,
    }
    return render(request, "payroll/increment/increment_requests.html",context)
   



@login_required
def incremant_approvals_entry_views(request,pk):
    if request.method == 'POST':
        month_form = increment_entry_forms.YearMonthWiseForm(request.POST,None)
        print('month_form',month_form.errors)
        if month_form.is_valid():
            branch_id=request.user.branch
            month=month_form.cleaned_data['month']
            year=month_form.cleaned_data['year'] 
            if request.user.is_superuser == False:
                request.session['increment_approval_branch'] = int(branch_id.id)
            request.session['increment_approval_sister'] = int(pk)
            request.session['increment_approval_month'] = int(month)
            request.session['increment_approval_year'] = int(year)
            return redirect('increment_approval_request_index')
    month_form = increment_entry_forms.YearMonthWiseForm()
    context={
        'month_form':month_form
    }
    return render(request, "payroll/increment/increment_requests_entry.html",context)
@login_required
def approval_level_load(request):
    branch_id = request.GET.get('branch')
    approval_level_list = increment_models.IncreamentApprovalLevel.objects.filter(branch__id=branch_id)
    return render(request, 'payroll/increment/load_approval_level.html', {'approval_level_list': approval_level_list})



@login_required
def increment_approvals_index_view(request):
    current_month = datetime.now().month
    current_year = datetime.now().year
    month = current_month
    year = current_year
    sister_id_list=increment_models.IncreamentSisterOrganizationEnlistment.objects.filter(user=request.user).values_list('sister_organization',flat=True)
    if request.user.is_superuser == True:
        sister_organization_increments = [
            {
                'organization': sister,
                'total_increment': increment_models.Increments.objects.filter(sister_organization=sister,status='pending',month=month,year=year).count()
            }
            for sister in sister_organization_models.SisterOrganizations.objects.all()
        ]

        return render(request, "payroll/increment/increment_requests_index.html", {
            'sister_organization_increment': sister_organization_increments
        })
    else:
        user_level_obj = increment_models.IncrementApprovalUsers.objects.filter(user=request.user).first()
        
        if not user_level_obj or not user_level_obj.approval_level.is_central_user:

            return redirect('increment_approval_request_index',request.user.sister_organization.id)

        sister_organization_increments = [
            {
                'organization': sister,
                'total_increment': increment_models.Increments.objects.filter(sister_organization=sister,status='pending',month=month,year=year).count()
            }
            for sister in sister_organization_models.SisterOrganizations.objects.filter(id__in=list(sister_id_list))
        ]

        return render(request, "payroll/increment/increment_requests_index.html", {
            'sister_organization_increment': sister_organization_increments
        })

@login_required
def increment_level_wise_update(request,pk):
    try:
        user_level_obj=increment_models.IncrementApprovalUsers.objects.get(user=request.user)
        user_level=user_level_obj.approval_level
    except:
        return render(request, 'permission_app/permission_denied/index.html')
    if increment_models.IncrementApprovalStatus.objects.filter(level=user_level_obj.approval_level,status="approved",request__id=pk).exists():
        instance=increment_models.IncrementApprovalStatus.objects.get(level=user_level_obj.approval_level,status="approved",request__id=pk)

        form=increment_entry_forms.ApprovalForm(instance=instance)
        if request.method == 'POST':
            form=increment_entry_forms.ApprovalForm(request.POST,instance=instance,)
            if form.is_valid():
                form.save()
                messages.success(request, 'Increment Updated Successfully')

                return redirect('increment_approval_request_index',instance.request.sister_organization.id)
        context={
            'form':form
        }
        return render(request, "payroll/increment/level_wise_update.html",context)
    return render(request, 'permission_app/permission_denied/index.html')


@login_required
def increment_approval_user_sister_create(request):
    if request.user.is_superuser==True:
        if request.method == 'POST':
            form = increment_entry_forms.IncrementApprovalUsersSisterForm(request.POST)
            print(form.errors)
            if form.is_valid():
                form.save()
                messages.success(request, 'Increment Approval Sister Organization Enlistment is Created Successfully')
                return redirect('approval-sister-enlistment-index')
            else:
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f"{error}")
        else:
            form = increment_entry_forms.IncrementApprovalUsersSisterForm()
        return render(request, 'payroll/increment/enlistment-sister/create.html', {'form': form})
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    



@login_required
def increment_approval_user_sister_index(request):
    if request.user.is_superuser == True:
        user_sister = increment_models.IncreamentSisterOrganizationEnlistment.objects.all()
        context={'user_sister_list': user_sister}
        return render(request, 'payroll/increment/enlistment-sister/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    

@login_required
def increment_approval_user_sister_update(request, pk):
    if request.user.is_superuser == True:

        level_user = get_object_or_404(increment_models.IncreamentSisterOrganizationEnlistment, pk=pk)
        if request.method == 'POST':
            form = increment_entry_forms.IncrementApprovalUsersSisterUpdateForm(request.POST, instance=level_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Increment Approval Sister Organization Enlistment is Updated Successfully')

                return redirect('approval-sister-enlistment-index')
            else:
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f"{error}")
        else:
            form = increment_entry_forms.IncrementApprovalUsersSisterUpdateForm(instance=level_user)
        return render(request, 'payroll/increment/enlistment-sister/update.html', {'form': form})
    else:
        return render(request, 'permission_app/permission_denied/index.html')   
    

@login_required
def increment_approval_user_sister_delete(request,pk):
    try:
        selected_increment_approval_user = get_object_or_404(increment_models.IncreamentSisterOrganizationEnlistment, id = pk)   
        selected_increment_approval_user.delete()
        messages.success(request, 'Increment Approval Sister Organization Enlistment is Deleted Successfully')
        return redirect('approval-sister-enlistment-index')
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('approval-sister-enlistment-index'))

