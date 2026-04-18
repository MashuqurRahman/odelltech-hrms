from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..forms import roaster_group_forms,global_forms,roaster_plan_forms
from ..models import roaster_group_models,roaster_plan_models,working_shift_setup_models,attendance_log_models
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.forms import formset_factory
from datetime import date, timedelta
from django.http import HttpResponseRedirect
from django.db import IntegrityError
@login_required
def roaster_plan_create_view(request):
    if request.user.user_type == 'Mother_Organization_admin':
        form = roaster_plan_forms.MotherUserRoasterPlanCreateForm()
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        extra_form=formset_factory(roaster_plan_forms.ExtraHolidayaddForm,extra=1)
        extra_form_set=extra_form(prefix='extra_holiday')
    elif request.user.user_type == 'Sister_Organization_admin':
        form = roaster_plan_forms.SisterUserRoasterPlanCreateForm()
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
        extra_form=formset_factory(roaster_plan_forms.ExtraHolidayaddForm,extra=1)
        extra_form_set=extra_form(prefix='extra_holiday')
    elif request.user.user_type == 'Branch':
        form = roaster_plan_forms.BranchUserRoasterPlanCreateForm()
        form.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.filter(branch__id =request.user.branch.id)
        form.fields['shift'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id =request.user.branch.id)
        extra_form=formset_factory(roaster_plan_forms.ExtraHolidayaddForm,extra=1)
        extra_form_set=extra_form(prefix='extra_holiday')
        
    elif request.user.is_superuser == True:
        form = roaster_plan_forms.SupperUserRoasterPlanCreateForm()
        extra_form=formset_factory(roaster_plan_forms.ExtraHolidayaddForm,extra=1)
        extra_form_set=extra_form(prefix='extra_holiday')
    if request.method == 'POST':
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = roaster_plan_forms.MotherUserRoasterPlanCreateForm(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            extra_form_set=extra_form(request.POST,prefix='extra_holiday')
            if form.is_valid() and extra_form_set.is_valid() :
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                branch_id=form.cleaned_data['branch']
                sister_organization_id=form.cleaned_data['sister_organization']
                extra_date_list=[]
                for date_form in extra_form_set:
                    print('ss',date_form.cleaned_data.get('date'))
                    if date_form.cleaned_data.get('date') is None:
                        continue
                    extra_date_list.append(date_form.cleaned_data.get('date'))
                    if not (from_date <= date_form.cleaned_data.get('date') <= to_date):
                        messages.error(request, 'Extra holiday Date Must be in from date to date date range')
                        return redirect('roaster-plan-index')
                if from_date > to_date:
                    messages.error(request, 'From date Must be Less then To date')
                    return redirect('roaster-plan-index')
                date_range = [from_date + timedelta(days=i) for i in range((to_date - from_date).days + 1)]
                holiday_reason=None
                type=None
                try:
                    for date_form in extra_form_set:
                        extra_date=date_form.cleaned_data.get('date')
                        extra_reason=date_form.cleaned_data.get('reason')
                        if extra_date:
                            roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=extra_reason,type='holiday',date=extra_date)
                            group_employee_boj=roaster_group_models.EmployeeGroups.objects.filter(group=form.cleaned_data['group'])
                            for employee in group_employee_boj:
                                roaster_plan_models.EmployeeGroupHistories.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,date=extra_date,employee=employee.employee,group=form.cleaned_data['group'],group_plan=roaster_obj)
                    for date in date_range:
                        if date in extra_date_list:
                            continue
                        elif date.strftime("%A") in list(form.cleaned_data['weekly_holiday']):
                            holiday_reason='weekly-holiday-' + form.cleaned_data['weekly_holiday'][0]
                            type='holiday'
                            roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=request.user.mother_organization,sister_organization=sister_organization_id,branch=branch_id,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=holiday_reason,type=type,date=date)
                        else:
                            roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=request.user.mother_organization,sister_organization=sister_organization_id,branch=branch_id,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=None,type='weekday',date=date)
                        group_employee_boj=roaster_group_models.EmployeeGroups.objects.filter(group=form.cleaned_data['group'])
                        for employee in group_employee_boj:
                            roaster_plan_models.EmployeeGroupHistories.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,date=date,employee=employee.employee,group=form.cleaned_data['group'],group_plan=roaster_obj)
                    messages.success(request, 'Success: Roster Plan is Created!!')
                    return redirect('roaster-plan-index')
                except IntegrityError:
                    messages.error(request, "A Roster plan for this group on the selected date already exists. Please choose a different date or update the existing plan.")
                    return redirect('roaster-plan-index')
        elif request.user.user_type == 'Sister_Organization_admin':
            form = roaster_plan_forms.SisterUserRoasterPlanCreateForm(request.POST)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            extra_form_set=extra_form(request.POST,prefix='extra_holiday')
            if form.is_valid() and extra_form_set.is_valid() :
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                branch_id=form.cleaned_data['branch']
                extra_date_list=[]
                for date_form in extra_form_set:
                    print('ss',date_form.cleaned_data.get('date'))
                    if date_form.cleaned_data.get('date') is None:
                        continue
                    extra_date_list.append(date_form.cleaned_data.get('date'))
                    if not (from_date <= date_form.cleaned_data.get('date') <= to_date):
                        messages.error(request, 'Extra holiday Date Must be in from date to date date range')
                        return redirect('roaster-plan-index')
                if from_date > to_date:
                    messages.error(request, 'From date Must be Less then To date')
                    return redirect('roaster-plan-index')
                date_range = [from_date + timedelta(days=i) for i in range((to_date - from_date).days + 1)]
                holiday_reason=None
                type=None
                try:
                    for date_form in extra_form_set:
                        extra_date=date_form.cleaned_data.get('date')
                        extra_reason=date_form.cleaned_data.get('reason')
                        if extra_date:
                            roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=extra_reason,type='holiday',date=extra_date)
                            group_employee_boj=roaster_group_models.EmployeeGroups.objects.filter(group=form.cleaned_data['group'])
                            for employee in group_employee_boj:
                                roaster_plan_models.EmployeeGroupHistories.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,date=extra_date,employee=employee.employee,group=form.cleaned_data['group'],group_plan=roaster_obj)
                    for date in date_range:
                        if date in extra_date_list:
                            continue
                        elif date.strftime("%A") in list(form.cleaned_data['weekly_holiday']):
                            holiday_reason='weekly-holiday-' + form.cleaned_data['weekly_holiday'][0]
                            type='holiday'
                            roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=branch_id,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=holiday_reason,type=type,date=date)
                        else:
                            roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=branch_id,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=None,type='weekday',date=date)
                        group_employee_boj=roaster_group_models.EmployeeGroups.objects.filter(group=form.cleaned_data['group'])
                        for employee in group_employee_boj:
                            roaster_plan_models.EmployeeGroupHistories.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,date=date,employee=employee.employee,group=form.cleaned_data['group'],group_plan=roaster_obj)
                    messages.success(request, 'Success: Roster Plan is Created!!')
                    return redirect('roaster-plan-index')
                except IntegrityError:
                    messages.error(request, "A Roster plan for this group on the selected date already exists. Please choose a different date or update the existing plan.")
                    return redirect('roaster-plan-index')
        elif request.user.user_type == 'Branch':
            form = roaster_plan_forms.BranchUserRoasterPlanCreateForm(request.POST)
            extra_form_set=extra_form(request.POST,prefix='extra_holiday')
            if form.is_valid() and extra_form_set.is_valid() :
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                extra_date_list=[]
                for date_form in extra_form_set:
                    # print('ss',date_form.cleaned_data.get('date'))
                    if date_form.cleaned_data.get('date') is None:
                        continue
                    extra_date_list.append(date_form.cleaned_data.get('date'))
                    if not (from_date <= date_form.cleaned_data.get('date') <= to_date):
                        messages.error(request, 'Extra holiday Date Must be in from date to date date range')
                        return redirect('roaster-plan-index')
                if from_date > to_date:
                    messages.error(request, 'From date Must be Less then To date')
                    return redirect('roaster-plan-index')
                date_range = [from_date + timedelta(days=i) for i in range((to_date - from_date).days + 1)]
                holiday_reason=None
                type=None
                try:
                    for date_form in extra_form_set:
                        extra_date=date_form.cleaned_data.get('date')
                        extra_reason=date_form.cleaned_data.get('reason')
                        if extra_date:
                            roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=extra_reason,type='holiday',date=extra_date)
                            if roaster_obj:
                                group_employee_boj=roaster_group_models.EmployeeGroups.objects.filter(group=form.cleaned_data['group'])
                                for employee in group_employee_boj:
                                    roaster_plan_models.EmployeeGroupHistories.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,date=extra_date,employee=employee.employee,group=form.cleaned_data['group'],group_plan=roaster_obj)
                    for date in date_range:
                        if date in extra_date_list:
                            continue
                        elif date.strftime("%A") in list(form.cleaned_data['weekly_holiday']):
                            holiday_reason='weekly-holiday-' + form.cleaned_data['weekly_holiday'][0]
                            type='holiday'
                            roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=holiday_reason,type=type,date=date)
                        else:
                            roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=None,type='weekday',date=date)
                        group_employee_boj=roaster_group_models.EmployeeGroups.objects.filter(group=form.cleaned_data['group'])
                        for employee in group_employee_boj:
                            roaster_plan_models.EmployeeGroupHistories.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,create_by_user=request.user,date=date,employee=employee.employee,group=form.cleaned_data['group'],group_plan=roaster_obj)
                    messages.success(request, 'Success: Roster Plan is Created!!')
                    return redirect('roaster-plan-index')
                except IntegrityError:
                    messages.error(request, "A Roster plan for this group on the selected date already exists. Please choose a different date or update the existing plan.")       
                    return redirect('roaster-plan-index')   
        elif request.user.is_superuser == True:
            form = roaster_plan_forms.SupperUserRoasterPlanCreateForm(request.POST)
            extra_form_set=extra_form(request.POST,prefix='extra_holiday')
            if form.is_valid() and extra_form_set.is_valid() :
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                branch_id=form.cleaned_data['branch']
                sister_organization_id=form.cleaned_data['sister_organization']
                mother_organization_id=form.cleaned_data['mother_organization']
                extra_date_list=[]
                for date_form in extra_form_set:
                    print('ss',date_form.cleaned_data.get('date'))
                    if date_form.cleaned_data.get('date') is None:
                        continue
                    extra_date_list.append(date_form.cleaned_data.get('date'))
                    if not (from_date <= date_form.cleaned_data.get('date') <= to_date):
                        messages.error(request, 'Extra holiday Date Must be in from date to date date range')
                        return redirect('roaster-plan-index')
                if from_date > to_date:
                    messages.error(request, 'From date Must be Less then To date')
                    return redirect('roaster-plan-index')
                date_range = [from_date + timedelta(days=i) for i in range((to_date - from_date).days + 1)]
                holiday_reason=None
                type=None
                # try:
                for date_form in extra_form_set:
                    extra_date=date_form.cleaned_data.get('date')
                    extra_reason=date_form.cleaned_data.get('reason')
                    if extra_date:
                        roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=extra_reason,type='holiday',date=extra_date)
                        group_employee_boj=roaster_group_models.EmployeeGroups.objects.filter(group=form.cleaned_data['group'])
                        for employee in group_employee_boj:
                            roaster_plan_models.EmployeeGroupHistories.objects.create(mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,create_by_user=request.user,date=extra_date,employee=employee.employee,group=form.cleaned_data['group'],group_plan=roaster_obj)
                for date in date_range:
                    if date in extra_date_list:
                        continue
                    elif date.strftime("%A") in list(form.cleaned_data['weekly_holiday']):
                        holiday_reason='weekly-holiday-' + form.cleaned_data['weekly_holiday'][0]
                        type='holiday'
                        roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=holiday_reason,type=type,date=date)
                    else:
                        roaster_obj=roaster_plan_models.RoastingPlans.objects.create(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,create_by_user=request.user,group=form.cleaned_data['group'],shift=form.cleaned_data['shift'],holiday_reason=None,type='weekday',date=date)
                    group_employee_boj=roaster_group_models.EmployeeGroups.objects.filter(group=form.cleaned_data['group'])
                    for employee in group_employee_boj:
                        roaster_plan_models.EmployeeGroupHistories.objects.create(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,create_by_user=request.user,date=date,employee=employee.employee,group=form.cleaned_data['group'],group_plan=roaster_obj)
                messages.success(request, 'Success: Roster Plan is Created!!')
                return redirect('roaster-plan-index')
                # except IntegrityError:
                #     messages.error(request, "A Roster plan for this group on the selected date already exists. Please choose a different date or update the existing plan.")       
                #     return redirect('roaster-plan-index')   
    context = {
        'form':form,
        'extra_form_set':extra_form_set
    }
    return render(request,'attendance_app/roaster_plan/create.html',context)



@login_required
def roaster_plan_index_view(request):
    current_date=date.today()
    if request.user.user_type == 'Mother_Organization_admin':
        form = global_forms.MotherAdminRoasterSearchForms()
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
    elif request.user.user_type == 'Sister_Organization_admin':
        form = global_forms.SisterAdminRoasterSearchForms()
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

    elif request.user.user_type == 'Branch':
        roaster_plan_list = roaster_plan_models.RoastingPlans.objects.filter(branch__id = request.user.branch.id)
        page = request.GET.get('page', 1)
        paginator = Paginator(roaster_plan_list, 100)
        try:
            roaster_plan_list = paginator.page(page)
        except PageNotAnInteger:
            roaster_plan_list = paginator.page(1)
        except EmptyPage:
            roaster_plan_list = paginator.page(paginator.num_pages)
        context = {
            'roaster_plan_list':roaster_plan_list,
            'current_date':current_date,
        }
        return render(request,'attendance_app/roaster_plan/index.html',context)

    elif request.user.is_superuser == True:
        form = global_forms.SuperUserRoasterSearchForms()
    elif request.user.is_superuser == 'Regular':
        return render(request, 'permission_app/permission_denied/index.html',)
    if request.method == 'POST':
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = global_forms.MotherAdminRoasterSearchForms(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            form = global_forms.SisterAdminRoasterSearchForms(request.POST)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

        elif request.user.is_superuser == True:
            form = global_forms.SuperUserRoasterSearchForms(request.POST)

        if form.is_valid():
            if request.user.user_type == 'Sister_Organization_admin':
                branch_id=form.cleaned_data['branch']
                roaster_plan_list = roaster_plan_models.RoastingPlans.objects.filter(branch__id = branch_id.id)
            elif request.user.user_type == 'Mother_Organization_admin':
                branch_id=form.cleaned_data['branch']
                print('branch_id',branch_id)
                roaster_plan_list = roaster_plan_models.RoastingPlans.objects.filter(branch__id = branch_id.id)
            elif request.user.is_superuser == True:
                branch_id=form.cleaned_data['branch']
                roaster_plan_list = roaster_plan_models.RoastingPlans.objects.filter(branch__id = branch_id.id)
            print('roaster_plan_list',roaster_plan_list)
            page = request.GET.get('page', 1)
            paginator = Paginator(roaster_plan_list, 100)
            try:
                roaster_plan_list = paginator.page(page)
            except PageNotAnInteger:
                roaster_plan_list = paginator.page(1)
            except EmptyPage:
                roaster_plan_list = paginator.page(paginator.num_pages)
            context = {
                'roaster_plan_list':roaster_plan_list,
                'form':form,
                'current_date':current_date,
            }
            return render(request,'attendance_app/roaster_plan/index.html',context)

    context = {
        'form':form,

    }
    return render(request,'attendance_app/roaster_plan/index.html',context)



@login_required
def roaster_plan_delete_view(request,pk):
    try:
        selected_employee_history=roaster_plan_models.EmployeeGroupHistories.objects.filter(group_plan__id=pk).delete()
        selected_roaster_employee_group = get_object_or_404(roaster_plan_models.RoastingPlans, id = pk)   
        selected_roaster_employee_group.delete()
        messages.success(request, 'Success: Roster Plan is Deleted!!')
        return redirect('roaster-plan-index')
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('roaster-plan-index'))
    


# Ajax Call
@login_required
def search_roaster_plan_view(request):
    if request.user.is_superuser == True:
        dept_name= request.GET.get('dept_name')
        roaster_plan_list = roaster_plan_models.RoastingPlans.objects.filter(group__name__icontains=dept_name)|roaster_plan_models.RoastingPlans.objects.filter(date__icontains=dept_name)
    elif request.user.user_type == 'Mother_Organization_admin':
        
        dept_name= request.GET.get('dept_name')
        roaster_plan_list = roaster_plan_models.RoastingPlans.objects.filter(group__name__icontains=dept_name,mother_organization=request.user.mother_organization)|roaster_plan_models.RoastingPlans.objects.filter(date__icontains=dept_name,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        dept_name= request.GET.get('dept_name')
        roaster_plan_list = roaster_plan_models.RoastingPlans.objects.filter(group__name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|roaster_plan_models.RoastingPlans.objects.filter(date__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch':
        dept_name= request.GET.get('dept_name')
        roaster_plan_list = roaster_plan_models.RoastingPlans.objects.filter(group__name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|roaster_plan_models.RoastingPlans.objects.filter(date__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'attendance_app/roaster_plan/search.html', {'roaster_plan_list': roaster_plan_list })


@login_required
def roaster_plan_multiple_delete_view(request):
    if request.user.user_type == 'Branch':
        form = roaster_plan_forms.BranchUserRoasterPlanDeleteForm()
        form.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.filter(branch__id =request.user.branch.id)
        if request.method == 'POST':
            form = roaster_plan_forms.BranchUserRoasterPlanDeleteForm(request.POST)
            if form.is_valid():
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                group=form.cleaned_data['group']
                if from_date >= to_date:
                    messages.error(request, 'From date Must be Less then To date')
                    return redirect('roaster-plan-index')
                # date_range = [from_date + timedelta(days=i) for i in range((to_date - from_date).days + 1)]
                # for date in date_range:
                roaster_plan_models.EmployeeGroupHistories.objects.filter(date__range=(from_date,to_date),group=group,branch__id=request.user.branch.id).delete()
                roaster_plan_models.RoastingPlans.objects.filter(date__range=(from_date,to_date),group=group,branch__id=request.user.branch.id).delete()
                messages.success(request, 'Success: Roster Plan is Deleted!!')
                return redirect('roaster-plan-index')
        context = {
            'form':form,
        }
        return render(request,'attendance_app/roaster_plan/delete.html',context)
    elif request.user.user_type == 'Sister_Organization_admin':
        form = roaster_plan_forms.SisterUserRoasterPlanDeleteForm()
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
        if request.method == 'POST':
            form = roaster_plan_forms.SisterUserRoasterPlanDeleteForm(request.POST)
            if form.is_valid():
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                group=form.cleaned_data['group']
                branch_id=form.cleaned_data['branch']
                if from_date >= to_date:
                    messages.error(request, 'From date Must be Less then To date')
                    return redirect('roaster-plan-index')
                # date_range = [from_date + timedelta(days=i) for i in range((to_date - from_date).days + 1)]
                # for date in date_range:
                roaster_plan_models.EmployeeGroupHistories.objects.filter(date__range=(from_date,to_date),group=group,branch__id=branch_id.id).delete()
                roaster_plan_models.RoastingPlans.objects.filter(date__range=(from_date,to_date),group=group,branch__id=branch_id.id).delete()
                messages.success(request, 'Success: Roster Plan is Deleted!!')
                return redirect('roaster-plan-index')
        context = {
            'form':form,
        }
        return render(request,'attendance_app/roaster_plan/delete.html',context)

    elif request.user.user_type == 'Mother_Organization_admin':
        form = roaster_plan_forms.MotherUserRoasterPlanDeleteForm()
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        if request.method == 'POST':
            form = roaster_plan_forms.MotherUserRoasterPlanDeleteForm(request.POST)
            if form.is_valid():
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                group=form.cleaned_data['group']
                branch_id=form.cleaned_data['branch']
                if from_date >= to_date:
                    messages.error(request, 'From date Must be Less then To date')
                    return redirect('roaster-plan-index')
                # date_range = [from_date + timedelta(days=i) for i in range((to_date - from_date).days + 1)]
                # for date in date_range:
                roaster_plan_models.EmployeeGroupHistories.objects.filter(date__range=(from_date,to_date),group=group,branch__id=branch_id.id).delete()
                roaster_plan_models.RoastingPlans.objects.filter(date__range=(from_date,to_date),group=group,branch__id=branch_id.id).delete()
                messages.success(request, 'Success: Roaster Plan is Deleted!!')
                return redirect('roaster-plan-index')
        context = {
            'form':form,
        }
        return render(request,'attendance_app/roaster_plan/delete.html',context)
    elif request.user.is_superuser == True:
        form = roaster_plan_forms.SupperUserRoasterPlanDeleteForm()
        if request.method == 'POST':
            form = roaster_plan_forms.SupperUserRoasterPlanDeleteForm(request.POST)
            if form.is_valid():
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                group=form.cleaned_data['group']
                branch_id=form.cleaned_data['branch']
                status=form.cleaned_data['log_delete']
                if from_date >= to_date:
                    messages.error(request, 'From date Must be Less then To date')
                    return redirect('roaster-plan-index')
                # date_range = [from_date + timedelta(days=i) for i in range((to_date - from_date).days + 1)]
                # for date in date_range:
                if status == False:
                    roaster_plan_models.EmployeeGroupHistories.objects.filter(date__range=(from_date,to_date),group=group,branch__id=branch_id.id).delete()
                    roaster_plan_models.RoastingPlans.objects.filter(date__range=(from_date,to_date),group=group,branch__id=branch_id.id).delete()
                    messages.success(request, 'Success: Roster Plan is Deleted!!')
                    return redirect('roaster-plan-index')
                elif status == True:
                    roaster_plan_models.EmployeeGroupHistories.objects.filter(date__range=(from_date,to_date),group=group,branch__id=branch_id.id).delete()
                    roaster_plan_models.RoastingPlans.objects.filter(date__range=(from_date,to_date),group=group,branch__id=branch_id.id).delete()
                    group_employee_obj=roaster_group_models.EmployeeGroups.objects.filter(group=group)
                    for item in group_employee_obj:
                        print('eployee',item.employee)
                        attendance_log_models.AttendanceLogs.objects.filter(employee=item.employee,date__range=(from_date,to_date)).delete()
                    messages.success(request, 'Success: Roster Plan is Deleted!!')
                    return redirect('roaster-plan-index')
        context = {
            'form':form,
        }
        return render(request,'attendance_app/roaster_plan/delete.html',context)