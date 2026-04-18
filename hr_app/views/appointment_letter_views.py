from django.shortcuts import render,redirect, get_object_or_404
from ..models import employee_models, designation_models, attendance_device_models,department_models
from attendance_app.models import working_shift_setup_models
from ..forms import employee_forms,appointment_forms
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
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
from ..views import global_function
from permission_app.views import permission_function

def employee_apointment_letter_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_apointment_litter_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            if request.method == 'POST':
                notification=global_function.notifications(request)
                form = appointment_forms.SuperUserEmployeeApointmentForm(request.POST)
                user_form=appointment_forms.AppointmentSelectForm(request.POST)
                if form.is_valid() and user_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    department_id=form.cleaned_data['department']
                    employee_id=form.cleaned_data['employee']
                    apointment_letter=user_form.cleaned_data['Appointment']
                    employee_list = employee_models.Employees.objects.get(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,id=employee_id.id)
                    print(employee_list)
                    context = {
                        'form': form,
                        'user_form':user_form,
                        'employee_list':employee_list,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    if apointment_letter:
                        if apointment_letter == 'Letter_of_Commitment':
                            return render(request,'hr_app/apointment_letter/Letter_of_Commitment.html',context)
                        elif apointment_letter == 'Certificate_of_age_and_ability':
                            return render(request, 'hr_app/apointment_letter/Certificate_of_age_and_ability.html',context)
                        elif apointment_letter == 'Application_for_the_job':
                            return render(request,'hr_app/apointment_letter/Application_for_the_job.html',context)
                        elif apointment_letter == 'Appointment_letter':
                            return render(request, 'hr_app/apointment_letter/Appointment_letter.html',context)
                        elif apointment_letter == 'Back_report_and_job_check_report':
                            return render(request,'hr_app/apointment_letter/Back_report_and_job_check_report.html',context)
                        elif apointment_letter == 'Nominee_form':
                            return render(request, 'hr_app/apointment_letter/Nominee_form.html',context)
                        elif apointment_letter == 'Consent_to_work_night_shifts':
                            return render(request,'hr_app/apointment_letter/Consent_to_work_night_shifts.html',context)
                    else:
                        return render(request,'hr_app/apointment_letter/index.html',context)
            else:
                form =  appointment_forms.SuperUserEmployeeApointmentForm()
                user_form=appointment_forms.AppointmentSelectForm()
                notification=global_function.notifications(request)
                context={
                    'form': form,
                    'user_form':user_form,
                    'notification':notification,
                }
            return render(request,'hr_app/apointment_letter/index.html',context)
        elif request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                notification=global_function.notifications(request)
                form = appointment_forms.MotherUserEmployeeApointmentForm(request.POST)
                user_form=appointment_forms.AppointmentSelectForm(request.POST)
                if form.is_valid()  and user_form.is_valid():
                    mother_organization_id = request.user.mother_organization_id
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    department_id=form.cleaned_data['department']
                    employee_id=form.cleaned_data['employee']
                    apointment_letter=user_form.cleaned_data['Appointment']
                    employee_list = employee_models.Employees.objects.get(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,id=employee_id.id)
                    print(employee_list)
                    context = {
                        'form': form,
                        'user_form':user_form,
                        'employee_list':employee_list,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    if apointment_letter:
                        if apointment_letter == 'Letter_of_Commitment':
                            return render(request,'hr_app/apointment_letter/Letter_of_Commitment.html',context)
                        elif apointment_letter == 'Certificate_of_age_and_ability':
                            return render(request, 'hr_app/apointment_letter/Certificate_of_age_and_ability.html',context)
                        elif apointment_letter == 'Application_for_the_job':
                            return render(request,'hr_app/apointment_letter/Application_for_the_job.html',context)
                        elif apointment_letter == 'Appointment_letter':
                            return render(request, 'hr_app/apointment_letter/Appointment_letter.html',context)
                        elif apointment_letter == 'Back_report_and_job_check_report':
                            return render(request,'hr_app/apointment_letter/Back_report_and_job_check_report.html',context)
                        elif apointment_letter == 'Nominee_form':
                            return render(request, 'hr_app/apointment_letter/Nominee_form.html',context)
                        elif apointment_letter == 'Consent_to_work_night_shifts':
                            return render(request,'hr_app/apointment_letter/Consent_to_work_night_shifts.html',context)
                    else:
                        return render(request,'hr_app/apointment_letter/index.html',context)
            else:
                form =  appointment_forms.MotherUserEmployeeApointmentForm()
                notification=global_function.notifications(request)
                user_form=appointment_forms.AppointmentSelectForm()
                context={
                    'form': form,
                    'notification':notification,
                    'user_form':user_form,
                }
            return render(request,'hr_app/apointment_letter/index.html',context)
        elif request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                notification=global_function.notifications(request)
                form = appointment_forms.SisterUserEmployeeApointmentForm(request.POST)
                user_form=appointment_forms.AppointmentSelectForm(request.POST)
                if form.is_valid() and user_form.is_valid():
                    mother_organization_id = request.user.mother_organization_id
                    sister_organization_id = request.user.sister_organization_id
                    branch_id = form.cleaned_data['branch']
                    department_id=form.cleaned_data['department']
                    employee_id=form.cleaned_data['employee']
                    apointment_letter=user_form.cleaned_data['Appointment']
                    employee_list = employee_models.Employees.objects.get(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id.id,id=employee_id.id)
                    print(employee_list)
                    context = {
                        'form': form,
                        'employee_list':employee_list,
                        'user_form':user_form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    if apointment_letter:
                        if apointment_letter == 'Letter_of_Commitment':
                            return render(request,'hr_app/apointment_letter/Letter_of_Commitment.html',context)
                        elif apointment_letter == 'Certificate_of_age_and_ability':
                            return render(request, 'hr_app/apointment_letter/Certificate_of_age_and_ability.html',context)
                        elif apointment_letter == 'Application_for_the_job':
                            return render(request,'hr_app/apointment_letter/Application_for_the_job.html',context)
                        elif apointment_letter == 'Appointment_letter':
                            return render(request, 'hr_app/apointment_letter/Appointment_letter.html',context)
                        elif apointment_letter == 'Back_report_and_job_check_report':
                            return render(request,'hr_app/apointment_letter/Back_report_and_job_check_report.html',context)
                        elif apointment_letter == 'Nominee_form':
                            return render(request, 'hr_app/apointment_letter/Nominee_form.html',context)
                        elif apointment_letter == 'Consent_to_work_night_shifts':
                            return render(request,'hr_app/apointment_letter/Consent_to_work_night_shifts.html',context)
                    else:
                        return render(request,'hr_app/apointment_letter/index.html',context)
            else:
                form =  appointment_forms.SisterUserEmployeeApointmentForm()
                notification=global_function.notifications(request)
                user_form=appointment_forms.AppointmentSelectForm()
                context={
                    'form': form,
                    'user_form':user_form,
                    'notification':notification,
                }
            return render(request,'hr_app/apointment_letter/index.html',context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            if request.method == 'POST':
                notification=global_function.notifications(request)
                form = appointment_forms.BranchAdminSingleEmployeeWiseForms(request.POST)
                user_form=appointment_forms.AppointmentSelectForm(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id= request.user.branch_id).order_by('name_en')
                if form.is_valid() and user_form.is_valid():
                    mother_organization_id = request.user.mother_organization_id
                    sister_organization_id = request.user.sister_organization_id
                    branch_id = request.user.branch_id
                    department_id=form.cleaned_data['department']
                    employee_id=form.cleaned_data['employee']
                    apointment_letter=user_form.cleaned_data['Appointment']
                    employee_list = employee_models.Employees.objects.get(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id,id=employee_id.id)
                    # print(employee_list)
                    food=0
                    conveyance=0
                    medical=0
                    basic=0
                    house_rent=0
                    try:
                        food=global_function.food_allowance(employee_id)
                        conveyance=global_function.conveyance_allowance(employee_id)
                        medical=global_function.medical_allowance(employee_id)
                        basic=global_function.basic_calculation(employee_id)
                        house_rent=global_function.house_rent(employee_id)
                        over_time_rate=basic/104
                    except:
                        pass


                    context = {
                        'form': form,
                        'employee_list':employee_list,
                        'user_form':user_form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'house_rent':round(house_rent),
                        'food':food,
                        'basic':round(basic),
                        'medical':medical,
                        'conveyance':conveyance,
                        'over_time_rate':over_time_rate,

                    }
                    if apointment_letter:
                        if apointment_letter == 'Letter_of_Commitment':
                            return render(request,'hr_app/apointment_letter/Letter_of_Commitment.html',context)
                        elif apointment_letter == 'Certificate_of_age_and_ability':
                            return render(request, 'hr_app/apointment_letter/Certificate_of_age_and_ability.html',context)
                        elif apointment_letter == 'Application_for_the_job':
                            return render(request,'hr_app/apointment_letter/Application_for_the_job.html',context)
                        elif apointment_letter == 'Appointment_letter':
                            return render(request, 'hr_app/apointment_letter/Appointment_letter.html',context)
                        elif apointment_letter == 'Back_report_and_job_check_report':
                            return render(request,'hr_app/apointment_letter/Back_report_and_job_check_report.html',context)
                        elif apointment_letter == 'Nominee_form':
                            return render(request, 'hr_app/apointment_letter/Nominee_form.html',context)
                        elif apointment_letter == 'Consent_to_work_night_shifts':
                            return render(request,'hr_app/apointment_letter/Consent_to_work_night_shifts.html',context)
                    else:
                        return render(request,'hr_app/apointment_letter/index.html',context)
            else:
                form =  appointment_forms.BranchAdminSingleEmployeeWiseForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id= request.user.branch_id).order_by('name_en')
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
                notification=global_function.notifications(request)
                user_form=appointment_forms.AppointmentSelectForm()
                context={
                    'form': form,
                    'user_form':user_form,
                    'notification':notification,
                }
            return render(request,'hr_app/apointment_letter/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
