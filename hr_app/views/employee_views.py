from django.shortcuts import render,redirect, get_object_or_404
from ..models import employee_models, designation_models, attendance_device_models,department_models,working_place_models,skills_models
from attendance_app.models import working_shift_setup_models,attendance_log_models
from ..forms import employee_forms,global_forms
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.detail import DetailView
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from registration_app.models import user_models
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from . import global_function
from permission_app.views import permission_function
from datetime import datetime,date
import pandas as pd
from payroll_app.models import promotion_models,payroll_models
@login_required
def employee_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        notification=global_function.notifications(request)
        if request.method == 'POST':
            if request.user.is_superuser==True:

                basic_form = employee_forms.SuperUserEmployeeInformationForm(request.POST, request.FILES)
                biometric_formset = employee_forms.BiometricIdCreateFormset(request.POST,prefix='biometric')
                Skills_formset = employee_forms.EmployeeSkillsFormset(request.POST,prefix='skills')
                experience_formset = employee_forms.EmployeeExperienceFormset(request.POST,prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(request.POST,prefix='education')
                if  basic_form.is_valid() and education_formset.is_valid() and experience_formset.is_valid() and biometric_formset.is_valid() and Skills_formset.is_valid():
                    try:
                        f=basic_form.save()
                        employee = employee_models.Employees.objects.get(id=f.id)
                        all_attendance=request.POST.get('all_attendance_device')
                        all_attendance_biometric_ID=request.POST.get('biometric_ID')
                        for form in education_formset:
                            employee_education = form.save(commit=False)
                            if employee_education.degree is not None:
                                employee_education.employee = employee
                                employee_education.save()
                            else:
                                continue
                                  
                        for form in experience_formset:
                            employee_experience = form.save(commit=False)
                            if employee_experience.position is not None:
                                employee_experience.employee = employee
                                employee_experience.save()
                            
                            else:
                            
                                continue
                        for form in Skills_formset:
                            employee_skills=form.save(commit=False)
                            if employee_skills.comitted_production_per_hour is not None:
                                employee_skills.employee=employee
                                employee_skills.save()
                            else:
                                continue
                        if all_attendance !=None and all_attendance_biometric_ID !=None:
                            all_device=attendance_device_models.AttendanceDevices.objects.filter(branch = employee.branch).order_by('name_en')
                            for device in all_device:
                                try:
                                    employee_models.BiometricIDs.objects.create(employee=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,device=device,biometric_id=all_attendance_biometric_ID)
                                except:
                                    pass
                        for form in biometric_formset:
                            employee_biometric_id = form.save(commit=False)
                            employee_biometric_id.employee = employee
                            employee_biometric_id.mother_organization = employee.mother_organization
                            employee_biometric_id.sister_organization = employee.sister_organization
                            employee_biometric_id.branch = employee.branch
                            employee_biometric_id.save()
                        experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                        education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                        biometric_formset = employee_forms.BiometricIdCreateFormset(prefix='biometric')
                        Skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                    except:
                        messages.success(request, 'Employee created is not')
                    messages.success(request, 'Employee created')
                    return HttpResponseRedirect(reverse('employee-index'))
                    # return redirect('employee_index')
                else:
                

                    print('baisc form',basic_form.errors)
                    print('Emprience form',experience_formset.errors)
                    print('education form',education_formset.errors)
            elif request.user.user_type=='Mother_Organization_admin':
                basic_form = employee_forms.MotherUserEmployeeInformationForm(request.POST, request.FILES)
                biometric_formset = employee_forms.BiometricIdCreateFormset(request.POST,prefix='biometric')
                experience_formset = employee_forms.EmployeeExperienceFormset(request.POST,prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(request.POST,prefix='education')
                Skills_formset = employee_forms.EmployeeSkillsFormset(request.POST,prefix='skills')
                if  basic_form.is_valid() and education_formset.is_valid() and experience_formset.is_valid() and biometric_formset.is_valid() and Skills_formset.is_valid():
                    print(basic_form)
                    
                    basic_form.instance.mother_organization=request.user.mother_organization
                    f=basic_form.save()
                    employee = employee_models.Employees.objects.get(id=f.id)
                    all_attendance=request.POST.get('all_attendance_device')
                    all_attendance_biometric_ID=request.POST.get('biometric_ID')
                    for form in education_formset:
                        employee_education = form.save(commit=False)
                        if employee_education.degree is not None:
                            employee_education.employee = employee
                            employee_education.save()
                        else:
                            continue
                    for form in experience_formset:
                            employee_experience = form.save(commit=False)
                            if employee_experience.position is not None:
                                employee_experience.employee = employee
                                employee_experience.save()
                            
                            else:
                            
                                continue
                    for form in Skills_formset:
                        employee_skills=form.save(commit=False)
                        if employee_skills.comitted_production_per_hour is not None:
                            employee_skills.employee=employee
                            employee_skills.save()
                        else:
                            continue
                    if all_attendance !=None and all_attendance_biometric_ID !=None:
                        all_device=attendance_device_models.AttendanceDevices.objects.filter(branch = employee.branch).order_by('name_en')
                        for device in all_device:
                            try:
                                employee_models.BiometricIDs.objects.create(employee=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,device=device,biometric_id=all_attendance_biometric_ID)
                            except:
                                pass
                    for form in biometric_formset:
                        employee_biometric_id = form.save(commit=False)
                        employee_biometric_id.employee = employee
                        employee_biometric_id.mother_organization = employee.mother_organization
                        employee_biometric_id.sister_organization = employee.sister_organization
                        employee_biometric_id.branch = employee.branch
                        employee_biometric_id.save()
                    experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                    education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                    Skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                    biometric_formset = employee_forms.BiometricIdCreateFormset(prefix='biometric')
                    messages.success(request, 'Employee created')
                    return HttpResponseRedirect(reverse('employee-index'))
                    # return redirect('employee_index')
                else:
                    print('baisc form',basic_form.errors)
                    print('Emprience form',experience_formset.errors)
                    print('education form',education_formset.errors)
                    print('biometric_formset',biometric_formset)
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                
                basic_form = employee_forms.SisterUserEmployeeInformationForm(request.POST, request.FILES)
                print('dsc',basic_form.errors)
                biometric_formset = employee_forms.BiometricIdCreateFormset(request.POST,prefix='biometric')
                print('dsfd',biometric_formset)
                experience_formset = employee_forms.EmployeeExperienceFormset(request.POST,prefix='experience')
                notification=global_function.notifications(request)
                education_formset = employee_forms.EmployeeEduactionFormset(request.POST,prefix='education')
                print(basic_form.errors)
                Skills_formset = employee_forms.EmployeeSkillsFormset(request.POST,prefix='skills')
                if  basic_form.is_valid() and education_formset.is_valid() and experience_formset.is_valid() and biometric_formset.is_valid() and Skills_formset.is_valid():
                    basic_form.instance.mother_organization=request.user.mother_organization
                    basic_form.instance.sister_organization=request.user.sister_organization
                    f=basic_form.save()
                    employee = employee_models.Employees.objects.get(id=f.id)
                    all_attendance=request.POST.get('all_attendance_device')
                    all_attendance_biometric_ID=request.POST.get('biometric_ID')
                    for form in education_formset:
                        employee_education = form.save(commit=False)
                        if employee_education.degree is not None:
                            employee_education.employee = employee
                            employee_education.save()
                        else:
                            continue
                    for form in experience_formset:
                            employee_experience = form.save(commit=False)
                            if employee_experience.position is not None:
                                employee_experience.employee = employee
                                employee_experience.save()
                            
                            else:
                            
                                continue
                    for form in Skills_formset:
                        employee_skills=form.save(commit=False)
                        if employee_skills.comitted_production_per_hour is not None:
                            employee_skills.employee=employee
                            employee_skills.save()
                        else:
                            continue
                    if all_attendance !=None and all_attendance_biometric_ID !=None:
                        all_device=attendance_device_models.AttendanceDevices.objects.filter(branch = employee.branch).order_by('name_en')
                        for device in all_device:
                            try:
                                employee_models.BiometricIDs.objects.create(employee=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,device=device,biometric_id=all_attendance_biometric_ID)
                            except:
                                pass
                    for form in biometric_formset:
                        employee_biometric_id = form.save(commit=False)
                        employee_biometric_id.employee = employee
                        employee_biometric_id.mother_organization = employee.mother_organization
                        employee_biometric_id.sister_organization = employee.sister_organization
                        employee_biometric_id.branch = employee.branch
                        employee_biometric_id.save()
                    experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                    Skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                    education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                    biometric_formset = employee_forms.BiometricIdCreateFormset(prefix='biometric')
                    messages.success(request, 'Employee created')
                    return HttpResponseRedirect(reverse('employee-index'))
                    # return redirect('employee_index')
                else:

                    print("form invalid")

            else:
                basic_form = employee_forms.BranchUserEmployeeInformationForm(request.POST, request.FILES)
                biometric_formset = employee_forms.BiometricIdCreateFormset(request.POST,prefix='biometric')
                experience_formset = employee_forms.EmployeeExperienceFormset(request.POST,prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(request.POST,prefix='education')
                notification=global_function.notifications(request)
                Skills_formset = employee_forms.EmployeeSkillsFormset(request.POST,prefix='skills')
                print('a',basic_form.errors)
                print('b',education_formset.errors)
                print('c',experience_formset.errors)
                print('d',biometric_formset.errors)
                print('e',Skills_formset.errors)
                if  basic_form.is_valid() and education_formset.is_valid() and experience_formset.is_valid() and biometric_formset.is_valid() and Skills_formset.is_valid():
                    basic_form.instance.mother_organization=request.user.mother_organization
                    basic_form.instance.sister_organization=request.user.sister_organization
                    basic_form.instance.branch=request.user.branch
                    f=basic_form.save()
                    employee = employee_models.Employees.objects.get(id=f.id)
                    all_attendance=request.POST.get('all_attendance_device')
                    all_attendance_biometric_ID=request.POST.get('biometric_ID')
                    for form in education_formset:
                        employee_education = form.save(commit=False)
                        if employee_education.degree is not None:
                            employee_education.employee = employee
                            employee_education.save()
                        else:
                            continue
                    for form in experience_formset:
                            employee_experience = form.save(commit=False)
                            if employee_experience.position is not None:
                                employee_experience.employee = employee
                                employee_experience.save()
                            
                            else:
                            
                                continue
                    for form in Skills_formset:
                        employee_skills=form.save(commit=False)
                        if employee_skills.comitted_production_per_hour is not None:
                            employee_skills.employee=employee
                            employee_skills.save()
                        else:
                            continue
                    if all_attendance !=None and all_attendance_biometric_ID !=None:
                        all_device=attendance_device_models.AttendanceDevices.objects.filter(branch = employee.branch).order_by('name_en')
                        for device in all_device:
                            try:
                                employee_models.BiometricIDs.objects.create(employee=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,device=device,biometric_id=all_attendance_biometric_ID)
                            except:
                                pass
                    for form in biometric_formset:
                        employee_biometric_id = form.save(commit=False)
                        employee_biometric_id.employee = employee
                        employee_biometric_id.mother_organization = employee.mother_organization
                        employee_biometric_id.sister_organization = employee.sister_organization
                        employee_biometric_id.branch = employee.branch
                        employee_biometric_id.save()
                    experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                    Skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                    education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                    biometric_formset = employee_forms.BiometricIdCreateFormset(prefix='biometric')
                    messages.success(request, 'Employee created')
                    return HttpResponseRedirect(reverse('employee-index'))
                    # return redirect('employee_index')
                else:
                
                    print("form invalid")
        else:
            if request.user.is_superuser==True:
                basic_form = employee_forms.SuperUserEmployeeInformationForm()
                notification=global_function.notifications(request)
                biometric_formset = employee_forms.BiometricIdCreateFormset(prefix='biometric')
                experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                Skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                context = {
                'form':basic_form,
                'ExperienceFormFormset':experience_formset,
                'EducationFormset':education_formset,
                'biometric_formset':biometric_formset,
                'notification':notification,
                'Skills_formset':Skills_formset,
                'user_permission_list': user_permission_list,
                

                }
            elif request.user.user_type=='Mother_Organization_admin':
                basic_form = employee_forms.MotherUserEmployeeInformationForm()
                notification=global_function.notifications(request)
                basic_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                basic_form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization_id)
                basic_form.fields['leave_approver'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en') 
                basic_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__id = request.user.mother_organization_id)
                basic_form.fields['user'].queryset = user_models.Users.objects.filter(mother_organization__id = request.user.mother_organization_id)
                Skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                biometric_formset = employee_forms.BiometricIdCreateFormset(prefix='biometric')
                education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                context = {
                'form':basic_form,
                'ExperienceFormFormset':experience_formset,
                'EducationFormset':education_formset,
                'biometric_formset':biometric_formset,
                'notification':notification,
                'Skills_formset':Skills_formset,
                'user_permission_list': user_permission_list,
                }
            elif request.user.user_type=='Sister_Organization_admin':
                basic_form = employee_forms.SisterUserEmployeeInformationForm()
                notification=global_function.notifications(request)
                basic_form.fields['branch'].queryset=branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id)
                basic_form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id)
                basic_form.fields['leave_approver'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id).order_by('name_en') 
                basic_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id)
                basic_form.fields['user'].queryset = user_models.Users.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id)
                
                Skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                for skill_form in Skills_formset:
                    skill_form.fields['skills'].queryset = skills_models.Skills.objects.filter(sister_organization__id= request.user.sister_organization_id)
                    skill_form.fields['process'].queryset = skills_models.SkillProcess.objects.filter(sister_organization__id= request.user.sister_organization_id)
                biometric_formset = employee_forms.BiometricIdCreateFormset(prefix='biometric')
                print(biometric_formset.errors)
                experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                context = {
                'form':basic_form,
                'ExperienceFormFormset':experience_formset,
                'EducationFormset':education_formset,
                'biometric_formset':biometric_formset,
                'notification':notification,
                'Skills_formset':Skills_formset,
                'user_permission_list': user_permission_list,
                }
            else:
                notification=global_function.notifications(request)
                basic_form = employee_forms.BranchUserEmployeeInformationForm()
                basic_form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id,branch__id=request.user.branch_id)
                basic_form.fields['leave_approver'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id).order_by('name_en') 
                basic_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id)
                basic_form.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id)
                basic_form.fields['user'].queryset = user_models.Users.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id)
                Skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                for skill_form in Skills_formset:
                    skill_form.fields['skills'].queryset = skills_models.Skills.objects.filter(branch__id=request.user.branch_id)
                    skill_form.fields['process'].queryset = skills_models.SkillProcess.objects.filter(branch__id=request.user.branch_id)
                biometric_formset = employee_forms.BiometricIdCreateFormset(prefix='biometric')
                experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
            context = {
                'form':basic_form,
                'ExperienceFormFormset':experience_formset,
                'EducationFormset':education_formset,
                'biometric_formset':biometric_formset,
                'notification':notification,
                'Skills_formset':Skills_formset,
                'user_permission_list': user_permission_list,
                }
        context = {
                'form':basic_form,
                'ExperienceFormFormset':experience_formset,
                'EducationFormset':education_formset,
                'biometric_formset':biometric_formset,
                'notification':notification,
                'Skills_formset':Skills_formset,
                'user_permission_list': user_permission_list,
                }
        return render(request,'hr_app/employee/create.html',context)
    # else:
    #     return render(request, 'permission_denied/index.html')

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


def employee_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            employee_list = employee_models.Employees.objects.filter(branch__id=request.user.branch.id, emplyment_status='running').order_by('-id')
            page = request.GET.get('page', 1)
            paginator = Paginator(employee_list, 100)
            try:
                employees = paginator.page(page)
            except PageNotAnInteger:
                employees = paginator.page(1)
            except EmptyPage:
                employees = paginator.page(paginator.num_pages)
            context = {
                'employee_list': employees,
                'notification':notification,
                'user_permission_list': user_permission_list,

            }
            return render(request,'hr_app/employee/index.html',context)
        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = employee_forms.SisterAdminSearchEmployeeForms(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=request.user.sister_organization.id)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    request.session['emp_filter_branch'] = branch_id.id
                    return HttpResponseRedirect(reverse('employee-index'))
            # GET
            branch_filter = request.session.pop('emp_filter_branch', None)
            form = employee_forms.SisterAdminSearchEmployeeForms(initial={'branch': branch_filter} if branch_filter else {})
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=request.user.sister_organization.id)
            filter_labels = []
            if branch_filter:
                employee_list = employee_models.Employees.objects.filter(branch__id=branch_filter, emplyment_status='running').order_by('-id')
                branch_obj = branch_models.Branches.objects.filter(id=branch_filter).first()
                if branch_obj:
                    filter_labels.append('Branch: ' + str(branch_obj.name_en))
            else:
                employee_list = employee_models.Employees.objects.filter(sister_organization__id=request.user.sister_organization.id, emplyment_status='running').order_by('-id')
            page = request.GET.get('page', 1)
            paginator = Paginator(employee_list, 100)
            try:
                employee_list = paginator.page(page)
            except PageNotAnInteger:
                employee_list = paginator.page(1)
            except EmptyPage:
                employee_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'employee_list': employee_list,
                'filter_labels': filter_labels,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/employee/index.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = employee_forms.MotherAdminSearchEmployeeForms(request.POST)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    request.session['emp_filter_sister'] = sister_organization_id.id
                    request.session['emp_filter_branch'] = branch_id.id
                    return HttpResponseRedirect(reverse('employee-index'))
            # GET
            sister_filter = request.session.pop('emp_filter_sister', None)
            branch_filter = request.session.pop('emp_filter_branch', None)
            initial = {}
            if sister_filter:
                initial['sister_organization'] = sister_filter
            if branch_filter:
                initial['branch'] = branch_filter
            form = employee_forms.MotherAdminSearchEmployeeForms(initial=initial)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
            if sister_filter:
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_filter)
            filter_labels = []
            if sister_filter and branch_filter:
                employee_list = employee_models.Employees.objects.filter(mother_organization__id=request.user.mother_organization.id, sister_organization__id=sister_filter, branch__id=branch_filter, emplyment_status='running').order_by('-id')
                sister_obj = sister_organization_models.SisterOrganizations.objects.filter(id=sister_filter).first()
                branch_obj = branch_models.Branches.objects.filter(id=branch_filter).first()
                if sister_obj:
                    filter_labels.append('Sister Org: ' + str(sister_obj.name_en))
                if branch_obj:
                    filter_labels.append('Branch: ' + str(branch_obj.name_en))
            else:
                employee_list = employee_models.Employees.objects.filter(mother_organization__id=request.user.mother_organization.id, emplyment_status='running').order_by('-id')
            page = request.GET.get('page', 1)
            paginator = Paginator(employee_list, 100)
            try:
                employee_list = paginator.page(page)
            except PageNotAnInteger:
                employee_list = paginator.page(1)
            except EmptyPage:
                employee_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'employee_list': employee_list,
                'filter_labels': filter_labels,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/employee/index.html', context)

        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = employee_forms.SuperAdminSearchEmployeeForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    request.session['emp_filter_mother'] = mother_organization_id.id
                    request.session['emp_filter_sister'] = sister_organization_id.id
                    request.session['emp_filter_branch'] = branch_id.id
                    return HttpResponseRedirect(reverse('employee-index'))
            # GET
            mother_filter = request.session.pop('emp_filter_mother', None)
            sister_filter = request.session.pop('emp_filter_sister', None)
            branch_filter = request.session.pop('emp_filter_branch', None)
            initial = {}
            if mother_filter:
                initial['mother_organization'] = mother_filter
            if sister_filter:
                initial['sister_organization'] = sister_filter
            if branch_filter:
                initial['branch'] = branch_filter
            form = employee_forms.SuperAdminSearchEmployeeForms(initial=initial)
            form.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
            if mother_filter:
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_filter)
            if sister_filter:
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_filter)
            filter_labels = []
            if mother_filter and sister_filter and branch_filter:
                employee_list = employee_models.Employees.objects.filter(mother_organization__id=mother_filter, sister_organization__id=sister_filter, branch__id=branch_filter, emplyment_status='running').order_by('-id')
                mother_obj = mother_organization_models.MotherOrganizations.objects.filter(id=mother_filter).first()
                sister_obj = sister_organization_models.SisterOrganizations.objects.filter(id=sister_filter).first()
                branch_obj = branch_models.Branches.objects.filter(id=branch_filter).first()
                if mother_obj:
                    filter_labels.append('Mother Org: ' + str(mother_obj.name_en))
                if sister_obj:
                    filter_labels.append('Sister Org: ' + str(sister_obj.name_en))
                if branch_obj:
                    filter_labels.append('Branch: ' + str(branch_obj.name_en))
            else:
                employee_list = employee_models.Employees.objects.filter(emplyment_status='running').order_by('-id')
            page = request.GET.get('page', 1)
            paginator = Paginator(employee_list, 100)
            try:
                employee_list = paginator.page(page)
            except PageNotAnInteger:
                employee_list = paginator.page(1)
            except EmptyPage:
                employee_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'employee_list': employee_list,
                'filter_labels': filter_labels,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/employee/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


# @login_required
def single_employee_index_view(request):
    user=request.user
    employees = employee_models.Employees.objects.filter(user__id=user.id)
    if employees:
        for item in employees:
            id=item.id
        experiences = employee_models.EmployeeExperiences.objects.filter(employee__id =id)   
        educations = employee_models.EmployeeEducations.objects.filter(employee__id =id)  
        biometric_ids = employee_models.BiometricIDs.objects.filter(employee__id = id)
        context={
            'employees':employees,
            'experiences':experiences,
            'educations': educations,
            'biometric_ids':biometric_ids,
        }
        return render(request,'hr_app/employee/single_details.html', context)
    else:
        user_info=user_models.Users.objects.get(id=request.user.id)
        context={
            'user_info':user_info,
        }
        return render(request,'hr_app/employee/single_details_demo.html',context)




class employee_details_view(DetailView,LoginRequiredMixin):
    model = employee_models.Employees
    template_name = 'hr_app/employee/details.html'
    context_object_name= 'employee'
    user_permission_list=False
    
    def dispatch(self, request, *args, **kwargs):
        user_permission_list = permission_function.has_permissions(request)

        self.user_permission_list=user_permission_list

        if 'employee_view' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
            return super(employee_details_view, self).dispatch(request, *args, **kwargs)
        else:
            return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    
    def get_context_data(self, *args, **kwargs):
        context = super(employee_details_view,
             self).get_context_data(*args, **kwargs)
        # add extra field 
        context["experiences"] = employee_models.EmployeeExperiences.objects.filter(employee__id = kwargs['object'].id)      
        context["educations"] = employee_models.EmployeeEducations.objects.filter(employee__id = kwargs['object'].id) 
        context["biometric_ids"] = employee_models.BiometricIDs.objects.filter(employee__id = kwargs['object'].id)
        context["all_employee_skill"] = employee_models.EmployeeSkills.objects.filter(employee__id = kwargs['object'].id)
        try:
            context["leftee_employee"] = employee_models.LefteeSheet.objects.get(employee__id = kwargs['object'].id)
        except:
            pass
        context["user_permission_list"]=self.user_permission_list
        return context




def employee_update_view(request,pk):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        instance = employee_models.Employees.objects.get(id=pk)
       
        # print('employee device',attendance_device)
        if request.method == 'POST':
            if request.user.is_superuser==True:
                
                basic_form = employee_forms.SuperUserEmployeeInformationUpdateForm(request.POST, request.FILES,instance=instance)

                experience_formset = employee_forms.EmployeeExperienceUpdateFormset(request.POST,queryset=employee_models.EmployeeExperiences.objects.filter(employee__id=instance.id),prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(request.POST,queryset=employee_models.EmployeeEducations.objects.filter(employee__id=pk),prefix='education')  
                skills_formset = employee_forms.EmployeeSkillsFormset(request.POST,prefix='skills') 
                biometric_formset = employee_forms.BiometricIdCreateupdateFormset(request.POST,queryset=employee_models.BiometricIDs.objects.filter(employee__id=pk),prefix='biometric')   
                print("biometric_formset",biometric_formset.errors) 
                print("experience", experience_formset.errors) 
                print("education_formset",education_formset.errors)  
                print("basic_form",basic_form.errors) 
                if  basic_form.is_valid() and education_formset.is_valid() and experience_formset.is_valid() and biometric_formset.is_valid() and skills_formset.is_valid():
                    f=basic_form.save()
                    employee = employee_models.Employees.objects.get(id=f.id)
                    all_attendance=request.POST.get('all_attendance_device')
                    all_attendance_biometric_ID=request.POST.get('biometric_ID')
                    for form in education_formset:
                        employee_education = form.save(commit=False)
                        if employee_education.degree is not None:
                            employee_education.employee = employee
                            employee_education.save()
                            
                        else:
                            
                            employee_models.EmployeeEducations.objects.filter(id=employee_education.id).delete()                   
                        
                    for form in experience_formset:
                        employee_experience = form.save(commit=False)
                        if employee_experience.position is not None:
                            employee_experience.employee = employee
                            employee_experience.save()  
                        else:
                            
                            employee_models.EmployeeExperiences.objects.filter(id=employee_experience.id).delete()
                    for form in skills_formset:
                        employee_skills = form.save(commit=False)
                        if employee_skills.skills is not None:
                            employee_skills.employee = employee_models.Employees.objects.get(id=pk)
                            employee_skills.save()
                            
                        else:
                            employee_models.EmployeeSkills.objects.filter(id=employee_skills.id).delete()
                    if all_attendance !=None and all_attendance_biometric_ID !=None:
                        all_device=attendance_device_models.AttendanceDevices.objects.filter(branch = employee.branch).order_by('name_en')
                        for device in all_device:
                            try:
                                employee_models.BiometricIDs.objects.create(employee=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,device=device,biometric_id=all_attendance_biometric_ID)
                            except:
                                pass
                    for form in biometric_formset:
                        # employee_biometric =form.save(commit=False) 
                        # employee_biometric.employee=employee
                        # employee_biometric.mother_organization = employee.mother_organization
                        # employee_biometric.sister_organization = employee.sister_organization
                        # employee_biometric.branch = employee.branch
                        # employee_biometric.save()
                        try:
                            device_id=form.cleaned_data['device']
                            biometric_id=form.cleaned_data['biometric_id']
                        
                            biometric_device_created=employee_models.BiometricIDs.objects.get_or_create(employee=employee,device=device_id,biometric_id=biometric_id,mother_organization= employee.mother_organization,sister_organization = employee.sister_organization,branch = employee.branch)
                        except:
                            pass

                        # if not biometric_device_created:
                        #     employee_biometric =form.save(commit=False)
                        #     employee_biometric.employee=employee
                        #     employee_biometric.mother_organization = employee.mother_organization
                        #     employee_biometric.sister_organization = employee.sister_organization
                        #     employee_biometric.branch = employee.branch
                        #     employee_biometric.save()
                    experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                    education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                    biometric_formset = employee_forms.BiometricIdCreateupdateFormset(queryset=employee_models.BiometricIDs.objects.none(),prefix='biometric') 
                    messages.success(request, 'Employee Updated')
                    return HttpResponseRedirect(reverse('employee-index'))
                    
                else:
                    messages.success(request, basic_form.errors)
                    return redirect('employee_update', pk=instance.id)
            elif request.user.user_type=='Mother_Organization_admin':
                basic_form = employee_forms.MotherUserEmployeeInformationUpdateForm(request.POST, request.FILES,instance=instance)
                experience_formset = employee_forms.EmployeeExperienceUpdateFormset(request.POST,queryset=employee_models.EmployeeExperiences.objects.filter(employee__id=pk),prefix='experience')
                skills_formset = employee_forms.EmployeeSkillsFormset(request.POST,prefix='skills')
                biometric_formset = employee_forms.BiometricIdCreateupdateFormset(request.POST,queryset=employee_models.BiometricIDs.objects.filter(employee__id=pk),prefix='biometric')  
                education_formset = employee_forms.EmployeeEduactionFormset(request.POST,queryset=employee_models.EmployeeEducations.objects.filter(employee__id=pk),prefix='education')     
                # print('dvkn',biometric_formset) 
                # print("biometric_formset",biometric_formset.errors) 
                # print("experience", experience_formset.errors) 
                # print("education_formset",education_formset.errors)  
                # print("basic_form",basic_form.errors)       
                if  basic_form.is_valid() and education_formset.is_valid() and experience_formset.is_valid() and biometric_formset.is_valid() and skills_formset.is_valid():
                    f=basic_form.save()
                    employee = employee_models.Employees.objects.get(id=f.id)
                    all_attendance=request.POST.get('all_attendance_device')
                    all_attendance_biometric_ID=request.POST.get('biometric_ID')
                    for form in education_formset:
                        employee_education = form.save(commit=False)
                        if employee_education.degree is not None:
                            employee_education.employee = employee
                            employee_education.save()                           
                        else:
                            
                            employee_models.EmployeeEducations.objects.filter(id=employee_education.id).delete()
                    for form in experience_formset:
                        employee_experience = form.save(commit=False)
                        if employee_experience.position is not None:
                            employee_experience.employee = employee
                            employee_experience.save()
                            
                        else:
                            
                            employee_models.EmployeeExperiences.objects.filter(id=employee_experience.id).delete()
                    for form in skills_formset:
                        employee_skills = form.save(commit=False)
                        if employee_skills.skills is not None:
                            employee_skills.employee = employee_models.Employees.objects.get(id=pk)
                            employee_skills.save()
                            
                        else:
                            employee_models.EmployeeSkills.objects.filter(id=employee_skills.id).delete()
                    if all_attendance !=None and all_attendance_biometric_ID !=None:
                        all_device=attendance_device_models.AttendanceDevices.objects.filter(branch = employee.branch).order_by('name_en')
                        for device in all_device:
                            try:
                                employee_models.BiometricIDs.objects.create(employee=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,device=device,biometric_id=all_attendance_biometric_ID)
                            except:
                                pass
                    for form in biometric_formset:
                        employee_biometric =form.save(commit=False) 
                        employee_biometric.employee=employee
                        employee_biometric.mother_organization = employee.mother_organization
                        employee_biometric.sister_organization = employee.sister_organization
                        employee_biometric.branch = employee.branch
                        employee_biometric.save()
                    experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                    education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                    biometric_formset = employee_forms.BiometricIdCreateupdateFormset(queryset=employee_models.BiometricIDs.objects.none(),prefix='biometric') 
                    messages.success(request, 'Employee Updated')
                    return HttpResponseRedirect(reverse('employee-index'))
                    
                else:
                    messages.success(request, basic_form.errors)
                    return redirect('employee_update', pk=instance.id)
            elif request.user.user_type=='Sister_Organization_admin':
                basic_form = employee_forms.SisterUserEmployeeInformationUpdateForm(request.POST, request.FILES,instance=instance)
                biometric_formset = employee_forms.BiometricIdCreateupdateFormset(request.POST,queryset=employee_models.BiometricIDs.objects.filter(employee__id=pk),prefix='biometric')
                experience_formset = employee_forms.EmployeeExperienceUpdateFormset(request.POST,queryset=employee_models.EmployeeExperiences.objects.filter(employee__id=pk),prefix='experience')
                skills_formset = employee_forms.EmployeeSkillsFormset(request.POST,prefix='skills')
                education_formset = employee_forms.EmployeeEduactionFormset(request.POST,queryset=employee_models.EmployeeEducations.objects.filter(employee__id=pk),prefix='education')        
                print('a',basic_form.errors)
                print('b',education_formset.errors)
                print('c',experience_formset.errors)
                print('d',biometric_formset.errors)
                print('e',skills_formset.errors)  
                if  basic_form.is_valid() and education_formset.is_valid() and experience_formset.is_valid()and skills_formset.is_valid():
                    f=basic_form.save()
                    employee = employee_models.Employees.objects.get(id=f.id)
                    all_attendance=request.POST.get('all_attendance_device')
                    all_attendance_biometric_ID=request.POST.get('biometric_ID')
                    for form in education_formset:
                        employee_education = form.save(commit=False)
                        if employee_education.degree is not None:
                            employee_education.employee = employee
                            employee_education.save()                           
                        else:                          
                            employee_models.EmployeeEducations.objects.filter(id=employee_education.id).delete()
                    for form in experience_formset:
                        employee_experience = form.save(commit=False)
                        if employee_experience.position is not None:
                            employee_experience.employee = employee
                            employee_experience.save()
                            
                        else:
                            
                            employee_models.EmployeeExperiences.objects.filter(id=employee_experience.id).delete()
                    for form in skills_formset:
                        employee_skills = form.save(commit=False)
                        if employee_skills.skills is not None:
                            employee_skills.employee = employee_models.Employees.objects.get(id=pk)
                            employee_skills.save()
                        else:
                            employee_models.EmployeeSkills.objects.filter(id=employee_skills.id).delete()
                    if all_attendance !=None and all_attendance_biometric_ID !=None:
                        all_device=attendance_device_models.AttendanceDevices.objects.filter(branch = employee.branch).order_by('name_en')
                        for device in all_device:
                            try:
                                employee_models.BiometricIDs.objects.create(employee=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,device=device,biometric_id=all_attendance_biometric_ID)
                            except:
                                pass
                    for form in biometric_formset:
                        employee_biometric =form.save(commit=False) 
                        if employee_biometric.device is None and employee_biometric.biometric_id is not None :
                            pass
                        else:
                            employee_biometric.employee=employee
                            employee_biometric.mother_organization = employee.mother_organization
                            employee_biometric.sister_organization = employee.sister_organization
                            employee_biometric.branch = employee.branch
                            employee_biometric.save()
                    experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                    education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                    biometric_formset = employee_forms.BiometricIdCreateupdateFormset(queryset=employee_models.BiometricIDs.objects.none(),prefix='biometric')
                    messages.success(request, 'Employee Updated')
                    return HttpResponseRedirect(reverse('employee-index'))
                    
                else:
                    messages.success(request, basic_form.errors)
                    return redirect('employee_update', pk=instance.id)
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                basic_form = employee_forms.BranchUserUpdateEmployeeInformationForm(request.POST, request.FILES,instance=instance)
                print('basic_form',basic_form.errors)
                biometric_formset = employee_forms.BiometricIdCreateupdateFormset(request.POST,queryset=employee_models.BiometricIDs.objects.filter(employee__id=pk),prefix='biometric')
                print('biometric_formset',biometric_formset.errors)
                experience_formset = employee_forms.EmployeeExperienceUpdateFormset(request.POST,queryset=employee_models.EmployeeExperiences.objects.filter(employee__id=pk),prefix='experience')
                print('experience_formset',experience_formset.errors)
                skills_formset = employee_forms.EmployeeSkillsFormset(request.POST,prefix='skills')
                education_formset = employee_forms.EmployeeEduactionFormset(request.POST,queryset=employee_models.EmployeeEducations.objects.filter(employee__id=pk),prefix='education')
                
                print('education_formset',education_formset.errors)        
                if  basic_form.is_valid() and education_formset.is_valid() and experience_formset.is_valid()and skills_formset.is_valid():
                    f=basic_form.save()
                    employee = employee_models.Employees.objects.get(id=f.id)
                    all_attendance=request.POST.get('all_attendance_device')
                    all_attendance_biometric_ID=request.POST.get('biometric_ID')
                    for form in education_formset:
                        employee_education = form.save(commit=False)
                        if employee_education.degree is not None:
                            employee_education.employee = employee
                            employee_education.save()
                            
                        else:
                            
                            employee_models.EmployeeEducations.objects.filter(id=employee_education.id).delete()
                    for form in experience_formset:
                        employee_experience = form.save(commit=False)
                        if employee_experience.position is not None:
                            employee_experience.employee = employee
                            employee_experience.save()
                            
                        else:
                            
                            employee_models.EmployeeExperiences.objects.filter(id=employee_experience.id).delete()
                    for form in skills_formset:
                        employee_skills = form.save(commit=False)

                        if employee_skills.comitted_production_per_hour and employee_skills.efficiency:
                            employee_skills.employee = employee
                            employee_skills.save()
                        else:
                            employee_models.EmployeeSkills.objects.filter(id=employee_skills.id).delete()
                    if all_attendance !=None and all_attendance_biometric_ID !=None:
                        all_device=attendance_device_models.AttendanceDevices.objects.filter(branch = employee.branch).order_by('name_en')
                        for device in all_device:
                            try:
                                employee_models.BiometricIDs.objects.create(employee=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,device=device,biometric_id=all_attendance_biometric_ID)
                            except:
                                pass
                    for form in biometric_formset:
                        try:
                            employee_biometric =form.save(commit=False) 

                            if employee_biometric.device is None and employee_biometric.biometric_id is not None :
                                pass
                            else:
                                employee_biometric.employee=employee
                                employee_biometric.mother_organization = employee.mother_organization
                                employee_biometric.sister_organization = employee.sister_organization
                                employee_biometric.branch = employee.branch
                                employee_biometric.save()

                        except:
                            messages.error(request, 'Employee biometric Id Problem')
                            return HttpResponseRedirect(reverse('employee-index'))
                    experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.none(),prefix='experience')
                    education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.none(),prefix='education')
                    biometric_formset = employee_forms.BiometricIdCreateupdateFormset(queryset=employee_models.BiometricIDs.objects.none(),prefix='biometric')
                    messages.success(request, 'Employee Updated')
                    return HttpResponseRedirect(reverse('employee-index'))
                    
                else:
                    messages.success(request, basic_form.errors)
                    return redirect('employee_update', pk=instance.id)
                
        else:
            if request.user.is_superuser==True:
                basic_form = employee_forms.SuperUserEmployeeInformationUpdateForm(instance=instance)
                basic_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=instance.mother_organization.id)
                basic_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=instance.sister_organization.id)
                basic_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=instance.branch.id)
                basic_form.fields['leave_approver'].queryset = employee_models.Employees.objects.filter(branch__id=instance.branch.id)
                basic_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=instance.branch.id)
                experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.filter(employee__id=instance.id),prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.filter(employee__id=instance.id),prefix='education')
                biometric_formset = employee_forms.BiometricIdCreateupdateFormset(queryset=employee_models.BiometricIDs.objects.filter(employee__id=instance.id),prefix='biometric')
                skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                for skill_form in skills_formset:
                    skill_form.fields['skills'].queryset = skills_models.Skills.objects.filter(branch=instance.branch)
                    skill_form.fields['process'].queryset = skills_models.SkillProcess.objects.filter(branch=instance.branch)
                    
                # print('skills_formset',skills_formset)
                # for form in biometric_formset:
                #     form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch=instance.branch)
                all_employee_skill=employee_models.EmployeeSkills.objects.filter(employee__id=pk)

                context={'form':basic_form,'ExperienceFormFormset':experience_formset,'EducationFormset':education_formset,'biometric_formset':biometric_formset,'user_permission_list': user_permission_list,'skills_formset':skills_formset,'all_employee_skill':all_employee_skill} 
                
            elif request.user.user_type=='Mother_Organization_admin':
                basic_form = employee_forms.MotherUserEmployeeInformationUpdateForm(instance=instance)
                basic_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=instance.mother_organization.id)
                basic_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=instance.sister_organization.id)
                basic_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=instance.branch.id)
                basic_form.fields['designation'].queryset=designation_models.Designations.objects.filter(branch__id=instance.branch.id)
                basic_form.fields['leave_approver'].queryset = employee_models.Employees.objects.filter(branch__id=instance.branch.id)
                basic_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=instance.branch.id)
                experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.filter(employee__id=instance.id),prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.filter(employee__id=instance.id),prefix='education')
                skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                for skill_form in skills_formset:
                    skill_form.fields['skills'].queryset = skills_models.Skills.objects.filter(branch=instance.branch)
                    skill_form.fields['process'].queryset = skills_models.SkillProcess.objects.filter(branch=instance.branch)
                biometric_formset = employee_forms.BiometricIdCreateupdateFormset(queryset=employee_models.BiometricIDs.objects.filter(employee__id=instance.id),prefix='biometric')
                for form in biometric_formset:
                    form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch=instance.branch)
                all_employee_skill=employee_models.EmployeeSkills.objects.filter(employee__id=pk)
                context={'form':basic_form,'ExperienceFormFormset':experience_formset,'EducationFormset':education_formset,'biometric_formset':biometric_formset,'user_permission_list': user_permission_list,'skills_formset':skills_formset,'all_employee_skill':all_employee_skill}  
            elif request.user.user_type=='Sister_Organization_admin':
                basic_form = employee_forms.SisterUserEmployeeInformationUpdateForm(instance=instance)
                basic_form.fields['branch'].queryset=branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id)
                basic_form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id)
                basic_form.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=instance.branch.id)
                basic_form.fields['leave_approver'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id).order_by('name_en') 
                basic_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id)
                basic_form.fields['user'].queryset = user_models.Users.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id)

                experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.filter(employee__id=instance.id),prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.filter(employee__id=instance.id),prefix='education')
                skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                for skill_form in skills_formset:
                    skill_form.fields['skills'].queryset = skills_models.Skills.objects.filter(branch=instance.branch)
                    skill_form.fields['process'].queryset = skills_models.SkillProcess.objects.filter(branch=instance.branch)
                biometric_formset = employee_forms.BiometricIdCreateupdateFormset(queryset=employee_models.BiometricIDs.objects.filter(employee__id=instance.id),prefix='biometric')
                for form in biometric_formset:
                    form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch=instance.branch)
                all_employee_skill=employee_models.EmployeeSkills.objects.filter(employee__id=pk)
                context={'form':basic_form,'ExperienceFormFormset':experience_formset,'EducationFormset':education_formset,'biometric_formset':biometric_formset,'user_permission_list': user_permission_list,'skills_formset':skills_formset,'all_employee_skill':all_employee_skill} 
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                basic_form = employee_forms.BranchUserUpdateEmployeeInformationForm(instance=instance)
                basic_form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id,branch__id=request.user.branch_id)
                basic_form.fields['designation'].queryset = designation_models.Designations.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id,branch__id=request.user.branch_id)
                basic_form.fields['leave_approver'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id).order_by('name_en') 
                basic_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id)
                basic_form.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id)
                basic_form.fields['user'].queryset = user_models.Users.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id)
                experience_formset = employee_forms.EmployeeExperienceFormset(queryset=employee_models.EmployeeExperiences.objects.filter(employee__id=instance.id),prefix='experience')
                education_formset = employee_forms.EmployeeEduactionFormset(queryset=employee_models.EmployeeEducations.objects.filter(employee__id=instance.id),prefix='education')
                skills_formset = employee_forms.EmployeeSkillsFormset(prefix='skills')
                for skill_form in skills_formset:
                    skill_form.fields['skills'].queryset = skills_models.Skills.objects.filter(branch=instance.branch)
                    skill_form.fields['process'].queryset = skills_models.SkillProcess.objects.filter(branch=instance.branch)
                biometric_formset = employee_forms.BiometricIdCreateupdateFormset(queryset=employee_models.BiometricIDs.objects.filter(employee__id=instance.id,branch__id=instance.branch.id),prefix='biometric')
                for form in biometric_formset:
                    form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch=instance.branch)
                all_employee_skill=employee_models.EmployeeSkills.objects.filter(employee__id=pk)
                context={'form':basic_form,'ExperienceFormFormset':experience_formset,'EducationFormset':education_formset,'biometric_formset':biometric_formset,'user_permission_list': user_permission_list,'all_employee_skill':all_employee_skill} 

            employee_documents = employee_models.EmployeeDocument.objects.filter(employee__id=pk).order_by('-uploaded_at')
            context={'form':basic_form,'ExperienceFormFormset':experience_formset,'EducationFormset':education_formset,'biometric_formset':biometric_formset,'user_permission_list': user_permission_list,'skills_formset':skills_formset,'all_employee_skill':all_employee_skill,'employee_documents':employee_documents,'employee_pk':pk}
            return render(request,'hr_app/employee/update.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

# @login_required
def employee_delete_view(request,pk):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_employee = get_object_or_404(employee_models.Employees, id = pk)   
            selected_employee.delete()
            # return redirect('employee_index')
            messages.success(request, 'Delete successfully')
            return HttpResponseRedirect(reverse('employee-index'))
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('employee-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


def leftee_sheet_create_view(request):
    
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leftee_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            leftee_sheet_form = employee_forms.MotherAdminLefteeSheetCreateForm()
            leftee_sheet_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = employee_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            leftee_sheet_form = employee_forms.SisterAdminLefteeSheetCreateForm()
            leftee_sheet_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            leftee_sheet_form.fields['employee'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id)
            year_month_wise_form = employee_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            
            leftee_sheet_form = employee_forms.BranchAdminLefteeSheetCreateForm()
            leftee_sheet_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_month_wise_form = employee_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            leftee_sheet_form = employee_forms.SuperUserLefteeSheetCreateForm()
            year_month_wise_form = employee_forms.YearMonthWiseForm()
            
        if request.method == 'POST':


            if request.user.user_type == 'Mother_Organization_admin':
                leftee_sheet_form = employee_forms.MotherAdminLefteeSheetCreateForm(request.POST)
                leftee_sheet_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = employee_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                leftee_sheet_form = employee_forms.SisterAdminLefteeSheetCreateForm(request.POST)
                leftee_sheet_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = employee_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                leftee_sheet_form = employee_forms.BranchAdminLefteeSheetCreateForm(request.POST)
                leftee_sheet_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_month_wise_form = employee_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                leftee_sheet_form = employee_forms.SuperUserLefteeSheetCreateForm(request.POST)
                year_month_wise_form = employee_forms.YearMonthWiseForm(request.POST)
            print("Errors",year_month_wise_form.errors,leftee_sheet_form.errors)  
            if year_month_wise_form.is_valid() and leftee_sheet_form.is_valid():
                

                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = leftee_sheet_form.cleaned_data['sister_organization']
                    branch = leftee_sheet_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = leftee_sheet_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                department = leftee_sheet_form.cleaned_data['department']
                designation = leftee_sheet_form.cleaned_data['designation']
                employee = leftee_sheet_form.cleaned_data['employee']
                process = leftee_sheet_form.cleaned_data['process']
                number_of_days =leftee_sheet_form.cleaned_data['number_of_days']
                month = year_month_wise_form.cleaned_data['month']
                year = year_month_wise_form.cleaned_data['year']

                leftee_date = request.POST.getlist('left_date')
                
                employee_ids = request.POST.getlist('leftee_sheet')
                print("Emplouyeee IDS", employee_ids)
                
                # leftee_employee =[{'employee_ids': employee_ids[i],'leftee_date': leftee_date[i]} for i in range(len(employee_ids))]
                leftee_employee=[]
                for i in range(len(employee_ids)):
                   
                    if leftee_date[i]:
                        
                        temp={'employee_ids': employee_ids[i],'leftee_date': leftee_date[i]}
                        leftee_employee.append(temp)
                        #print('leftee_date',leftee_date[i])
                    #     tem={'employee_ids': employee_ids[i],'leftee_date': leftee_date[i]}
                    # else:
                    #     print('leftee_date',leftee_date[i])
                    #     temp={'employee_ids': employee_ids[i],'leftee_date': leftee_date[i]}
                    #     leftee_employee.append(temp)
                        
                
                if process == 'discrete':
                    if branch is not None and department is not None and designation is not None and employee is not None:
                        if leftee_employee:
                            for employee in leftee_employee:
                                
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )

                                except:
                                    pass
                                context = {
                                    'employee': get_employee,
                                    'leftee_sheet_form': leftee_sheet_form,
                                    'year_month_wise_form': year_month_wise_form,
                                    'user_permission_list': user_permission_list,
                                    }
                                return render(request,'hr_app/employee/leftee_sheet/create.html', context)
                        leftee_branch_id=branch.id
                        total_attendance = global_function.leftee_report_total_present(year,month,employee)
                        
                        if total_attendance is None:
                            total_attendance=0
                        total_working_days = global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                        if total_attendance <= number_of_days:
                            context = {
                                'employee': employee,
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'total_working_days': total_working_days,
                                'total_attendance': total_attendance,
                                'user_permission_list': user_permission_list
                                }
                            return render(request,'hr_app/employee/leftee_sheet/create.html', context)
                        
                    if branch is not None and department is not None and designation is not None and employee is None:
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                        employee_list = []
                        leftee_branch_id=branch.id
                        for employee in employees:
                            total_attendance = global_function.leftee_report_total_present(year,month,employee)
                            print('total_attendance',total_attendance)
                            if total_attendance is None:
                                total_attendance=0
                            total_working_days = global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            if total_attendance <= number_of_days:
                                employee_list.append({'employee':employee, 'attendance':total_attendance, 'working_days':total_working_days})
                                
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                
                                except:
                                    pass
                            context = {
                                'employee_list': employee_list,
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                            
                                
                        context = {
                            'employee_list': employee_list,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                        
                    if branch is not None and department is not None and designation is None and employee is None:
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                        employee_list = []
                        leftee_branch_id=branch.id
                        for employee in employees:
                            total_attendance = global_function.leftee_report_total_present(year,month,employee)
                            print('total_attendance',total_attendance)
                            if total_attendance is None:
                                total_attendance=0
                            total_working_days = global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            if total_attendance <= number_of_days:
                                employee_list.append({'employee':employee, 'attendance':total_attendance, 'working_days':total_working_days})
                                
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                except:
                                    pass
                            context = {
                                'employee_list': employee_list,
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                                
                        context = {
                            'employee_list': employee_list,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                
                    
                    
                    if branch is not None and department is None and designation is None and employee is None:
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                        employee_list = []
                        leftee_branch_id=branch.id
                        for employee in employees:
                            total_attendance = global_function.leftee_report_total_present(year,month,employee)
                            print('total_attendance',total_attendance)
                            if total_attendance is None:
                                total_attendance=0
                            total_working_days = global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            if total_attendance <= number_of_days:
                                employee_list.append({'employee':employee, 'attendance':total_attendance, 'working_days':total_working_days})
                                
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                except:
                                    pass
                            context = {
                                'employee_list': employee_list,
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                                
                        context = {
                            'employee_list': employee_list,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                    
                    
                if process == 'continuous':
                    print("Employee Test" )

                    if branch is not None and department is not None and designation is not None and employee is not None:
                        leftee_branch_id=branch.id
                        employee = employee_models.Employees.objects.get(id=employee.id)
                        
                        continue_absent_list = []
                        continue_employee = global_function.continue_present(year,month,employee,number_of_days)
                        total_working_days = global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                        total_attendance = global_function.leftee_report_total_present(year,month,employee)
                        if total_attendance is None:
                            total_attendance=0
                        if leftee_employee:
                            for employee in leftee_employee:
                                
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )

                                except:
                                    pass
                                context = {
                                    'leftee_sheet_form': leftee_sheet_form,
                                    'year_month_wise_form': year_month_wise_form,
                                    'user_permission_list': user_permission_list,
                                    }
                                return render(request,'hr_app/employee/leftee_sheet/create.html', context)
                        
                        
                        context = {
                            'employee': continue_employee,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'total_working_days': total_working_days,
                            'total_attendance': total_attendance,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'hr_app/employee/leftee_sheet/create.html', context)

                    
                    if branch is not None and department is not None and designation is not None and employee is None:
                        leftee_branch_id=branch.id
                        
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                        employee_list = []


                        for employee in employees:
                            print(employee)
                        

                        print("Number of days", number_of_days)

                        for employee in employees:
                            
                            continue_employee = global_function.continue_present(year,month,employee,number_of_days)
                            

                            if continue_employee is None:
                                continue
                            total_working_days = global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            
                            total_attendance = global_function.leftee_report_total_present(year,month,employee)
                            if total_attendance is None:
                                total_attendance=0
                            employee_list.append({'employee':continue_employee, 'attendance':total_attendance, 'working_days':total_working_days})
                        print('employee_list', employee_list)    
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                except:
                                    pass
                            context = {
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                        
                        
                        context = {
                            'employee_list': employee_list,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)


                    if branch is not None and department is not None and designation is None and employee is None:
                        leftee_branch_id=branch.id
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                        employee_list = []
                        for employee in employees:
                            continue_employee = global_function.continue_present(year,month,employee,number_of_days)
                            if continue_employee is None:
                                continue
                            total_working_days = global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            total_attendance = global_function.leftee_report_total_present(year,month,employee)
                            if total_attendance is None:
                                total_attendance=0
                            employee_list.append({'employee':continue_employee, 'attendance':total_attendance, 'working_days':total_working_days})
                        print('employee_list', employee_list)    
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                except:
                                    pass
                            context = {
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                        
                        
                        context = {
                            'employee_list': employee_list,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                    

                    
                    if branch is not None and department is None and designation is None and employee is None:
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                        employee_list = []
                        number=0
                        leftee_branch_id=branch.id
                        for employee in employees:
                            number+=1
                            continue_employee = global_function.continue_present(year,month,employee,number_of_days)
                            if continue_employee is None:
                                continue
                            total_working_days = global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            total_attendance = global_function.leftee_report_total_present(year,month,employee)
                            # print('total_attendance',total_attendance)
                            if total_attendance is None:
                                total_attendance=0
                            employee_list.append({'employee':continue_employee, 'attendance':total_attendance, 'working_days':total_working_days})
                        # print('odelltech',employee_list)    
                        # print('number',number)
                        if leftee_employee:
                            for employee in leftee_employee:
                                # print('employee',employee)
                                leftee_date = employee['leftee_date']
                                # print('leftee_date',leftee_date)
                                employee_id = int(employee['employee_ids'])
                                
                                get_employee = employee_models.Employees.objects.get(id=employee_id)
                            
                                employee_models.LefteeSheet.objects.create(
                                    employee = get_employee,
                                    department = get_employee.department,
                                    designation = get_employee.designation,
                                    mother_organization = get_employee.mother_organization,
                                    sister_organization = get_employee.sister_organization,
                                    branch = get_employee.branch,
                                    year = year, 
                                    month=month, 
                                    process = process,
                                    number_of_days = number_of_days,
                                    leftee_date = leftee_date
                                )

                            context = {
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                        
                        
                        context = {
                            'employee_list': employee_list,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request,'hr_app/employee/leftee_sheet/multiple_leftee_sheet.html', context)
                    
        context={
            'leftee_sheet_form': leftee_sheet_form,
            'year_month_wise_form': year_month_wise_form,
            'user_permission_list': user_permission_list,
        }
        return render(request,'hr_app/employee/leftee_sheet/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    


@login_required
def shift_name_load(request):
    branch_id = request.GET.get('branch')
    shifts = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_id).order_by('shift_name')
    return render(request, 'hr_app/employee/load_shift.html', {'shifts': shifts})

@login_required
def leave_approver_load(request):
    branch_id = request.GET.get('branch')
    leave_approver = employee_models.Employees.objects.filter(branch__id=branch_id)
    return render(request, 'hr_app/employee/load_leave_approver.html', {'leave_approver': leave_approver})

@login_required
def load_work_place(request):
    branch_id = request.GET.get('branch')
    work_place = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
    return render(request, 'hr_app/employee/work_place.html', {'work_place': work_place})

@login_required
def branch_attendance_device_load(request):
    branch_id = request.GET.get('branch')
    devices = attendance_device_models.AttendanceDevices.objects.filter(branch__id=branch_id).order_by('name_en')
    return render(request, 'hr_app/employee/load_device.html', {'devices': devices})



def search_employee_view(request):
    if request.user.is_superuser == True:
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee)
    elif request.user.user_type == 'Mother_Organization_admin':
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
        
    return render(request, 'hr_app/employee/search.html', {'employee_list': employee_list })


def load_districts(request):
    division_id = request.GET.get('division')
    districts = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
    return render(request, 'hr_app/employee/district_dropdown_list_options.html', {'districts': districts})

def load_thana(request):
    district_id = request.GET.get('district')
    thanas = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
    return render(request, 'hr_app/employee/thana_dropdown_list_options.html', {'thanas': thanas})

def load_designation(request):
    print('request.GET',request.GET.get('departmentID'))
    department_id = request.GET.get('departmentID')
    designation_list = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
    print('designation_list',designation_list)
    return render(request, 'hr_app/employee/designation_dropdown_list_options.html', {'designation_list': designation_list})


def load_employee(request):
    designation_id = request.GET.get('designationId')
    employee_list = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
    return render(request, 'hr_app/employee/ajax_load/employee_load_index.html', {'employee_list': employee_list})





def employee_resign_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_resign_create' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            employee_list = employee_models.Employees.objects.filter(branch__id=request.user.branch.id).order_by('-id')

            page = request.GET.get('page', 1)
            paginator = Paginator(employee_list, 100)
            try:
                employees = paginator.page(page)
            except PageNotAnInteger:
                employees = paginator.page(1)
            except EmptyPage:
                employees = paginator.page(paginator.num_pages)
            context = {
                'employee_list': employees,
                'notification':notification,
                'user_permission_list': user_permission_list,

            }
            return render(request,'hr_app/employee/resing/index.html',context)
        
        if request.user.user_type == 'Sister_Organization_admin':
            form = employee_forms.SisterAdminSearchEmployeeForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization.id)
            if request.method == 'POST':
                form = employee_forms.SisterAdminSearchEmployeeForms(request.POST)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    employee_list = employee_models.Employees.objects.filter(branch__id = branch_id.id).order_by('-id')
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization.id)
                    context = {
                        'employee_list': employee_list,
                        'form': form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'hr_app/employee/resing/index.html',context)
            else:
                form = employee_forms.SisterAdminSearchEmployeeForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization.id)
                employee_list = employee_models.Employees.objects.filter(sister_organization__id=request.user.sister_organization.id).order_by('-id')
                page = request.GET.get('page', 1)
                paginator = Paginator(employee_list, 100)
                try:
                    employee_list = paginator.page(page)
                except PageNotAnInteger:
                    employee_list = paginator.page(1)
                except EmptyPage:
                    employee_list = paginator.page(paginator.num_pages) 
            context = {
                'form': form,
                'employee_list': employee_list,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/employee/resing/index.html',context)

        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = form = employee_forms.MotherAdminSearchEmployeeForms(request.POST)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    employee_list = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).order_by('-id')
                    context = {
                        'employee_list': employee_list,
                        'form': form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'hr_app/employee/resing/index.html',context)
            else:
                form = employee_forms.MotherAdminSearchEmployeeForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization.id)
                employee_list = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization.id).order_by('-id')
                page = request.GET.get('page', 1)
                paginator = Paginator(employee_list, 100)
                try:
                    employee_list = paginator.page(page)
                except PageNotAnInteger:
                    employee_list = paginator.page(1)
                except EmptyPage:
                    employee_list = paginator.page(paginator.num_pages) 
                
            context = {
                'form': form,
                'employee_list': employee_list,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/employee/resing/index.html',context)

        
        if request.user.is_superuser == True:
            
            if request.method == 'POST':
                form = form = employee_forms.SuperAdminSearchEmployeeForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    employee_list = employee_models.Employees.objects.filter(mother_organization__id =mother_organization_id.id, sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).order_by('-id')
                    context = {
                        'employee_list': employee_list,
                        'form': form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'hr_app/employee/resing/index.html',context)
            else:
                form = employee_forms.SuperAdminSearchEmployeeForms()
                form.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
                employee_list = employee_models.Employees.objects.all().order_by('-id')
                page = request.GET.get('page', 1)
                paginator = Paginator(employee_list, 100)
                try:
                    employee_list= paginator.page(page)
                except PageNotAnInteger:
                    employee_list = paginator.page(1)
                except EmptyPage:
                    employee_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'employee_list':employee_list,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/employee/resing/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


def search_for_resing_employee_view(request):
    if request.user.is_superuser == True:
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee)
    elif request.user.user_type == 'Mother_Organization_admin':
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
        
    return render(request, 'hr_app/employee/resing/search.html', {'employee_list': employee_list })



def employee_update_for_resing_view(request,pk):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_resign_create' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        instance = employee_models.Employees.objects.get(id=pk)
        print("THis ViEW IS CALLING !")
        if request.method == 'POST':
            if request.user.is_superuser==True:
                
                basic_form = employee_forms.EmployeeResingStatus(request.POST)
                if  basic_form.is_valid():
                    employment_type = basic_form.cleaned_data['employment_type']
                    date = basic_form.cleaned_data['date']
                    application_date = basic_form.cleaned_data['application_date']
                    if employment_type=='inactiavte':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type)
                        messages.success(request, 'Employee Inactiavte')
                        return HttpResponseRedirect(reverse('employee-resing'))
                    elif employment_type=='resign':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type)
                        employee = employee_models.Employees.objects.get(id=pk)
                        if employee_models.LefteeSheet.objects.filter(employee=employee).exists():
                            employee_models.LefteeSheet.objects.filter(employee=employee).update(leftee_date=date)
                        else:
                            employee_models.LefteeSheet.objects.create(employee=employee,department=employee.department,designation=employee.designation,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,process='continuous',leftee_date=date,employee_type=employment_type,number_of_days=0,month=date.month,year=date.year,application_date=application_date)
                        messages.success(request, 'Employee Resing')
                        return HttpResponseRedirect(reverse('employee-resing'))
                    elif employment_type=='running':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type,joining_date=date)
                        employee = employee_models.Employees.objects.get(id=pk)
                        try:
                            selected_employee = get_object_or_404(employee_models.LefteeSheet,employee=employee)   
                            selected_employee.delete()
                            messages.success(request, 'Employee running')
                            return HttpResponseRedirect(reverse('employee-resing'))
                        except:
                            messages.error(request, 'Delete is not possible')
                            return HttpResponseRedirect(reverse('employee-resing'))
                    
                else:
                
                    print('Invalide')
            elif request.user.user_type=='Mother_Organization_admin':
                basic_form = employee_forms.EmployeeResingStatus(request.POST)
                if  basic_form.is_valid():
                    print('basic_form',basic_form)
                    employment_type = basic_form.cleaned_data['employment_type']
                    date = basic_form.cleaned_data['date']
                    application_date = basic_form.cleaned_data['application_date']
                    if employment_type=='inactiavte':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type)
                        messages.success(request, 'Employee Inactiavte')
                        return HttpResponseRedirect(reverse('employee-resing'))
                    elif employment_type=='resign':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type)
                        employee = employee_models.Employees.objects.get(id=pk)
                        employee_models.LefteeSheet.objects.create(employee=employee,department=employee.department,designation=employee.designation,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,process='continuous',leftee_date=date,employee_type=employment_type,number_of_days=0,month=date.month,year=date.year,application_date=application_date)
                        messages.success(request, 'Employee Resing')
                        return HttpResponseRedirect(reverse('employee-resing'))
                    elif employment_type=='running':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type,joining_date=date)
                        employee = employee_models.Employees.objects.get(id=pk)
                        try:
                            selected_employee = get_object_or_404(employee_models.LefteeSheet,employee=employee)   
                            selected_employee.delete()
                            messages.success(request, 'Employee running')
                            return HttpResponseRedirect(reverse('employee-resing'))
                        except:
                            messages.error(request, 'Delete is not possible')
                            return HttpResponseRedirect(reverse('employee-resing'))
                    
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                basic_form = employee_forms.EmployeeResingStatus(request.POST)
                if basic_form.is_valid():
                    print('basic_form',basic_form)
                    employment_type = basic_form.cleaned_data['employment_type']
                    date = basic_form.cleaned_data['date']
                    application_date = basic_form.cleaned_data['application_date']
                    if employment_type == 'inactiavte':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type)
                        messages.success(request, 'Employee Inactiavte')
                        return HttpResponseRedirect(reverse('employee-resing'))
                    elif employment_type=='resign':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type)
                        employee = employee_models.Employees.objects.get(id=pk)
                        employee_models.LefteeSheet.objects.create(employee=employee,department=employee.department,designation=employee.designation,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,process='continuous',leftee_date=date,employee_type=employment_type,number_of_days=0,month=date.month,year=date.year,application_date=application_date)
                        # print(employee)
                        messages.success(request, 'Employee Resing')
                        return HttpResponseRedirect(reverse('employee-resing'))
                    elif employment_type=='running':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type,joining_date=date)
                        employee = employee_models.Employees.objects.get(id=pk)
                        try:
                            selected_employee = get_object_or_404(employee_models.LefteeSheet,employee=employee)   
                            selected_employee.delete()
                            messages.success(request, 'Employee running')
                            return HttpResponseRedirect(reverse('employee-resing'))
                        except:
                            messages.error(request, 'Delete is not possible')
                            return HttpResponseRedirect(reverse('employee-resing'))
                else:
                
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                basic_form = employee_forms.EmployeeResingStatus(request.POST)
                if  basic_form.is_valid():
                    print('basic_form',basic_form)
                    employment_type = basic_form.cleaned_data['employment_type']
                    date = basic_form.cleaned_data['date']
                    application_date = basic_form.cleaned_data['application_date']
                    if employment_type == 'inactiavte':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type)
                        messages.success(request, 'Employee Inactiavte')
                        return HttpResponseRedirect(reverse('employee-resing'))
                    elif employment_type=='resign':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type)
                        employee = employee_models.Employees.objects.get(id=pk)
                        employee_models.LefteeSheet.objects.create(employee=employee,department=employee.department,designation=employee.designation,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,process='continuous',leftee_date=date,employee_type=employment_type,number_of_days=0,month=date.month,year=date.year,application_date=application_date)
                        messages.success(request, 'Employee Resign')
                        return HttpResponseRedirect(reverse('employee-resing'))
                    elif employment_type=='running':
                        employee_models.Employees.objects.filter(id=pk).update(emplyment_status=employment_type,joining_date=date)
                        employee = employee_models.Employees.objects.get(id=pk)
                        try:
                            selected_employee = get_object_or_404(employee_models.LefteeSheet,employee=employee)   
                            selected_employee.delete()
                            messages.success(request, 'Employee running')
                            return HttpResponseRedirect(reverse('employee-resing'))
                        except:
                            messages.error(request, 'Delete is not possible')
                            return HttpResponseRedirect(reverse('employee-resing'))
                else:
                
                    print("form invalid")
                
        else:
            if request.user.is_superuser==True or request.user.user_type=='Mother_Organization_admin' or  request.user.user_type == 'Branch' or request.user.user_type == 'Regular' or request.user.user_type=='Sister_Organization_admin':
                basic_form = employee_forms.EmployeeResingStatus()
               
                context={'form':basic_form,'user_permission_list': user_permission_list,}
            context={'form':basic_form,'user_permission_list': user_permission_list,} 
            return render(request,'hr_app/employee/resing/update.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



# def employee_biomerric_auto_add():



def search_for_increment_employee_view(request):
    if request.user.is_superuser == True:
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee)
    elif request.user.user_type == 'Mother_Organization_admin':
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee,mother_organization=request.user.mother_organization)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        search_employee= request.GET.get('search_employee')
        employee_list = employee_models.Employees.objects.filter(name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(department__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(designation__name_en__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(emplyment_status__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|employee_models.Employees.objects.filter(employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|employee_models.Employees.objects.filter(auto_employee_code__icontains=search_employee,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
        
    return render(request, 'hr_app/employee/increment_search.html', {'employee_list': employee_list })



@login_required
def employee_skills_process_delete_view(request,pk):
    try:
        selected_skills = get_object_or_404(employee_models.EmployeeSkills, id = pk)   
        selected_skills.delete()
        messages.success(request, 'Skills process Deleted is')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))



def NewDesignationEmployeeUpload(request):
    super_form=global_forms.SuperUserSearchForms()
    form=employee_forms.NewGradeUpload()
    if request.method == 'POST':
        form=employee_forms.NewGradeUpload(request.POST,request.FILES)
        super_form=global_forms.SuperUserSearchForms(request.POST)
        if form.is_valid() and super_form.is_valid():
            branch_id=super_form.cleaned_data['branch']
            dataframe=pd.read_excel(request.FILES['file'])
            for i in range(len(dataframe)):
                objects = dataframe.loc[i]
                employee_id = int(objects['ID'])
                old_designation_id = int(objects['Old Designation ID'])
                new_designation_id = int(objects['New Designation ID'])
                if old_designation_id != new_designation_id :
                    
                    employee=employee_models.Employees.objects.get(id=employee_id,branch_id=branch_id)
                    print(employee)
                    
                    if employee.leave_approver:
                        leave_approver=employee.leave_approver
                    else:
                        leave_approver=employee
                    print('new_designation_id',new_designation_id)
                    designation=designation_models.Designations.objects.get(id=new_designation_id)
                    promotion_models.Promotions.objects.create(employee=employee,old_leave_approver=leave_approver,new_leave_approver=leave_approver,new_designation=designation,old_designation=employee.designation,old_department=employee.department,new_department=employee.department,new_gross_salary=employee.gross_salary,previous_gross_salary=employee.gross_salary_18,joining_date=employee.joining_date,old_working_place=employee.working_place,new_working_place=employee.working_place,old_shift=employee.shift_name,new_shift=employee.shift_name,old_over_time=employee.over_time,new_over_time=employee.over_time,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,applicable_date=date.today(),renarks='Gazette 2023')
                    employee_models.Employees.objects.filter(id=employee_id,branch_id=branch_id).update(designation=designation)
            context={
            'form':form,
            'super_form':super_form,
            }
            return render(request,'hr_app/employee/gazette_designation_upload.html',context)
    context={
        'form':form,
        'super_form':super_form,
    }
    return render(request,'hr_app/employee/gazette_designation_upload.html',context)



def NewGradeEmployeeUpload(request):
    super_form=global_forms.SuperUserSearchForms()
    form=employee_forms.NewGradeUpload()
    if request.method == 'POST':
        form=employee_forms.NewGradeUpload(request.POST,request.FILES)
        super_form=global_forms.SuperUserSearchForms(request.POST)
        if form.is_valid() and super_form.is_valid():
            branch_id=super_form.cleaned_data['branch']
            sister_organization=super_form.cleaned_data['sister_organization']
            print('sister_organization',sister_organization)
            # employee_list=employee_models.Employees.objects.filter(sister_organization__id=sister_organization.id)
            employee_list=payroll_models.SalarySheets.objects.filter(month=11,year=2023)
            for item in employee_list:
                print(item.employee)
                employee_models.Employees.objects.filter(id=item.employee.id).update(gross_salary_18=item.gross_salary)
            # dataframe=pd.read_excel(request.FILES['file'])
            # # print('dataframe',dataframe)
            # for i in range(len(dataframe)):
            #     objects = dataframe.loc[i]
            #     employee_code = int(objects['Card No'])
            #     grade_18 = str(objects['Grade'])
            #     grade = str(objects['New Grade-2023'])
            #     print('grade',grade_18)
            #     # if grade != 'None':
            #     #     temp_grade=grade.split('-')
            #     #     grade=temp_grade[1]
            #     # else:
            #     #     grade=None
            #     gross_salary_18=int(objects['Gross'])
            #     gross_salary=int(objects['New Salary-2023'])
            #     # print('employee_code',employee_code, grade ,gross_salary)
            #     employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,employee_code=employee_code).update(grade_18=grade_18,gross_salary_18=gross_salary_18)
                # print('old g',employee_list.grade_18, 'excel g',grade_18, 'old gross',employee_list.gross_salary_18, 'excel gross',gross_salary_18)
            context={
            'form':form,
            'super_form':super_form,
            }
            return render(request,'hr_app/employee/grade_wise_upload.html',context)
    context={
        'form':form,
        'super_form':super_form,
    }
    return render(request,'hr_app/employee/grade_wise_upload.html',context)


def update_employee_skill(request, pk,id):
    skill_instance = get_object_or_404(employee_models.EmployeeSkills, pk=pk)
    
    if request.method == "POST":
        form = employee_forms.EmployeeUpdateSkillsForm(request.POST, instance=skill_instance)
        if form.is_valid():
            form.save()
            return redirect('employee_update', id) # Replace with your redirect view name
    else:
        form = employee_forms.EmployeeUpdateSkillsForm(instance=skill_instance)
    
    return render(request, 'hr_app/employee/skills_update.html', {'form': form})

def employee_document_add(request, pk):
    employee = get_object_or_404(employee_models.Employees, pk=pk)
    if request.method == 'POST' and request.FILES.get('document_file'):
        doc = employee_models.EmployeeDocument(
            employee=employee,
            document_name=request.POST.get('document_name', '').strip() or None,
            document_file=request.FILES['document_file'],
        )
        doc.save()
        filename = doc.document_file.name.split('/')[-1]
        return JsonResponse({
            'id': doc.id,
            'name': doc.document_name or filename,
            'url': doc.document_file.url,
            'filename': filename,
        })
    return JsonResponse({'error': 'Invalid request'}, status=400)


def employee_document_delete(request, doc_id):
    doc = get_object_or_404(employee_models.EmployeeDocument, pk=doc_id)
    if request.method == 'POST':
        try:
            doc.document_file.delete(save=False)
        except Exception:
            pass
        doc.delete()
        return JsonResponse({'success': True})
    return JsonResponse({'error': 'POST required'}, status=400)
