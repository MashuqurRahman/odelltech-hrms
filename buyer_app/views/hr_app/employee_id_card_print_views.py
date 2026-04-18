from django.shortcuts import render,redirect, get_object_or_404
from hr_app.models import employee_models, designation_models, attendance_device_models,department_models
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.detail import DetailView
from registration_app.models import user_models
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from mother_organization_app.models import branch_models, mother_organization_models,sister_organization_models
from permission_app.views import permission_function
from datetime import datetime
from hr_app.forms import employee_id_card_print_forms

@login_required
def employee_id_card_print_view(request):
    if request.user.is_superuser == True:
        if request.method == 'POST':
            input_form = employee_id_card_print_forms.SuperUserIdCardGeneratorForm(request.POST)
            id_card_validity_form = employee_id_card_print_forms.DateWiseForm(request.POST)
            if input_form.is_valid() and id_card_validity_form.is_valid():
                designation_id = input_form.cleaned_data['designation']
                employee = input_form.cleaned_data['employee']
                card_validity = id_card_validity_form.cleaned_data['id_card_validity']
                employees = list(employee)
                if len(employees)==0:
                    employee_object = employee_models.Employees.objects.filter(designation__id = designation_id.id)
                    employee_info=[]
                    for employee in employee_object:
                        employee_info.append(employee)
                  
                    context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form,
                    'employee_info':employee_info,
                    'card_validity':card_validity
                    }
                    return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
                else:
                    employee_info=[]
                    for employee in employees:
                        employee_info.append(employee)
                    context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form,
                    'employee_info':employee_info,
                    'card_validity':card_validity
                    }
                    return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
        else:
            input_form = employee_id_card_print_forms.SuperUserIdCardGeneratorForm()
            id_card_validity_form = employee_id_card_print_forms.DateWiseForm()
            context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form
            }
            return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
    elif request.user.user_type == 'Mother_Organization_admin':
        if request.method == 'POST':
            input_form = employee_id_card_print_forms.MotherUserIdCardGeneratorForm(request.POST)
            id_card_validity_form = employee_id_card_print_forms.DateWiseForm(request.POST)
            if input_form.is_valid() and id_card_validity_form.is_valid():
                designation_id = input_form.cleaned_data['designation']
                employee = input_form.cleaned_data['employee']
                card_validity = id_card_validity_form.cleaned_data['id_card_validity']
                employees = list(employee)
                if len(employees)==0:
                    employee_object = employee_models.Employees.objects.filter(designation__id = designation_id.id)
                    employee_info=[]
                    for employee in employee_object:
                        employee_info.append(employee)
                  
                    context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form,
                    'employee_info':employee_info,
                    'card_validity':card_validity
                    }
                    return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
                else:
                    employee_info=[]
                    for employee in employees:
                        employee_info.append(employee)
                    context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form,
                    'employee_info':employee_info,
                    'card_validity':card_validity
                    }
                    return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
        else:
            input_form = employee_id_card_print_forms.MotherUserIdCardGeneratorForm()
            id_card_validity_form = employee_id_card_print_forms.DateWiseForm()
            context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form
            }
            return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
    elif request.user.user_type == 'Sister_Organization_admin':
        if request.method == 'POST':
            input_form.fields['branch'].queryset=branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id)
            input_form = employee_id_card_print_forms.SisterUserIdCardGeneratorForm(request.POST)
            id_card_validity_form = employee_id_card_print_forms.DateWiseForm(request.POST)
            if input_form.is_valid() and id_card_validity_form.is_valid():
                designation_id = input_form.cleaned_data['designation']
                employee = input_form.cleaned_data['employee']
                card_validity = id_card_validity_form.cleaned_data['id_card_validity']
                employees = list(employee)
                if len(employees)==0:
                    employee_object = employee_models.Employees.objects.filter(designation__id = designation_id.id)
                    employee_info=[]
                    for employee in employee_object:
                        employee_info.append(employee)
                  
                    context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form,
                    'employee_info':employee_info,
                    'card_validity':card_validity
                    }
                    return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
                else:
                    employee_info=[]
                    for employee in employees:
                        employee_info.append(employee)
                    context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form,
                    'employee_info':employee_info,
                    'card_validity':card_validity
                    }
                    return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
        else:
            input_form = employee_id_card_print_forms.SisterUserIdCardGeneratorForm()
            id_card_validity_form = employee_id_card_print_forms.DateWiseForm()
            input_form.fields['branch'].queryset=branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id)
            context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form
            }
            return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
    elif request.user.user_type == 'Branch':
        if request.method == 'POST':
            input_form = employee_id_card_print_forms.BranchUserIdCardGeneratorForm(request.POST)
            id_card_validity_form = employee_id_card_print_forms.DateWiseForm(request.POST)
            input_form.fields['employee'].queryset =employee_models.Employees.objects.filter(branch__id=request.user.branch_id)
            input_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=request.user.branch_id)
            if input_form.is_valid() and id_card_validity_form.is_valid():
                designation_id = input_form.cleaned_data['designation']
                employee = input_form.cleaned_data['employee']
                card_validity = id_card_validity_form.cleaned_data['id_card_validity']
                employees = list(employee)
                if designation_id is not None:
                    employee_object = employee_models.Employees.objects.filter(designation__id = designation_id.id)
                    employee_info=[]
                    for employee in employee_object:
                        employee_info.append(employee)
                  
                    context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form,
                    'employee_info':employee_info,
                    'card_validity':card_validity
                    }
                    return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
                else:
                    employee_info=[]
                    for employee in employees:
                        employee_info.append(employee)
                    context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form,
                    'employee_info':employee_info,
                    'card_validity':card_validity
                    }
                    return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)
        else:
            input_form = employee_id_card_print_forms.BranchUserIdCardGeneratorForm()
            id_card_validity_form = employee_id_card_print_forms.DateWiseForm()
            input_form.fields['employee'].queryset =employee_models.Employees.objects.filter(branch__id=request.user.branch_id)
            input_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=request.user.branch_id)
            context = {
                    'input_form' : input_form,
                    'id_card_validity_form' : id_card_validity_form
            }
            return render(request,'buyer_app/hr_app/employee/id_card/index.html',context)