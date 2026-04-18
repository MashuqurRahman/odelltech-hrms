import pandas 
from django.shortcuts import render
from ..forms import attedance_general_report_forms, global_forms,employee_skill_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models,skills_models
from attendance_app.models import attendance_log_models
from . import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse

from permission_app.views import permission_function

from django.contrib import messages
from django.http import HttpResponseRedirect

from datetime import datetime

@login_required
def employee_skill_reports_index(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_general_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            form = employee_skill_report_forms.MotherUserSearchLineSkillForms()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)

        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            form = employee_skill_report_forms.SisterUserSearchLineSkillForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            form = employee_skill_report_forms.BranchUserSearchLineSkillForms()
            form.fields['skill'].queryset = skills_models.Skills.objects.filter(branch__id =request.user.branch.id)
            form.fields['skill_process'].queryset =  skills_models.SkillProcess.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            form = employee_skill_report_forms.SuperUserSearchLineSkillForms()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = employee_skill_report_forms.MotherUserSearchLineSkillForms(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            elif request.user.user_type == 'Sister_Organization_admin':
                form = employee_skill_report_forms.SisterUserSearchLineSkillForms(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                form.fields['skill'].queryset = skills_models.Skills.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                form.fields['skill_process'].queryset =  skills_models.SkillProcess.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = employee_skill_report_forms.BranchUserSearchLineSkillForms(request.POST)
                form.fields['skill'].queryset = skills_models.Skills.objects.filter(branch__id =request.user.branch.id)
                form.fields['skill_process'].queryset =  skills_models.SkillProcess.objects.filter(branch__id =request.user.branch.id)
            
            elif request.user.is_superuser == True:
                form = employee_skill_report_forms.SuperUserSearchLineSkillForms(request.POST)
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch_name = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                skill_name = form.cleaned_data['skill']
                skill_process=form.cleaned_data['skill_process']

                

                if branch_name is not None and skill_name is  None and skill_process is not None:
                    employees = employee_models.EmployeeSkills.objects.filter(process__id=skill_process.id)
                    context = {
                        'employees': employees,
                        'form': form,
                        'branch': branch_name,
                        'sister_organization':sister_organization,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        }
                    return render(request, 'report_app/employee_skill/index.html', context)
            
                elif branch_name is not None and skill_name is not None and skill_process is  None:
                    employees = employee_models.EmployeeSkills.objects.filter(skills=skill_name)
                    context = {
                        'employees': employees,
                        'form': form,
                        'branch': branch_name,
                        'sister_organization':sister_organization,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        }
                    return render(request, 'report_app/employee_skill/index.html', context)
        context = {
        
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/employee_skill/index.html', context)

    context = {
    
        'form': form,
        'notification':notification,
        'user_permission_list': user_permission_list,
        }
    return render(request, 'permission_app/permission_denied/index.html', context)


@login_required
def report_skill_process_load(request):
    skill_id=request.GET.get('skill_process')
    print('skill_id',skill_id)
    skill_process=skills_models.SkillProcess.objects.filter(Skills__id=skill_id)
    print('skill_process',skill_process)
    return render(request, 'report_app/employee_skill/ajax_skill_process.html', {'skill_process': skill_process})

