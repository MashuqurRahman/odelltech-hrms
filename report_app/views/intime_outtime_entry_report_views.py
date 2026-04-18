from django.shortcuts import render
from ..forms import global_forms,intime_outtime_missing_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
from datetime import datetime
from django.db.models import F
from django.http import HttpResponse
from datetime import datetime, timedelta
import datetime

@login_required
def intime_outtime_entry_report(request):
    if request.method == "POST":
        if request.user.is_superuser==True:
            form=global_forms.SuperUserSearchForms(request.POST)
            date_form = global_forms.YearMonthWiseForm(request.POST)
            if form.is_valid() and date_form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization'].id
                sister_organization_id = form.cleaned_data['sister_organization'].id
                branch_id = form.cleaned_data['branch'].id
                month=date_form.cleaned_data['month']
                year=date_form.cleaned_data['year']
                designation_id=form.cleaned_data['designation']
                department_id=form.cleaned_data['department']
            #context = {'form': form,'date_form':date_form}
        #
        #     form = global_forms.MotherAdminSearchForms(request.POST)
        #     date_form=intime_outtime_missing_report_forms.IntimeOuttimeMissingForm(request.POST)
        #     if form.is_valid() and date_form.is_valid():
                if branch_id is not None and  department_id is None and designation_id is None:
                    attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date__month = month,date__year=year,employee__branch__id=branch_id,log_deleted=False).exclude(input_method='Machine').filter(date__month = month,date__year=year,employee__branch__id=branch_id,log_deleted=False).exclude(input_method='excel').filter(date__month = month,date__year=year,employee__branch__id=branch_id,log_deleted=False).exclude(input_method='movement_entry')
                elif branch_id is not None and  department_id is not None and designation_id is None:
                    attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,log_deleted=False).exclude(input_method='Machine').filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,log_deleted=False).exclude(input_method='excel').filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,log_deleted=False).exclude(input_method='movement_entry')
                elif branch_id is not None and  department_id is not None and designation_id is not None:
                    attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted=False).exclude(input_method='Machine').filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted=False).exclude(input_method='excel').filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted=False).exclude(input_method='movement_entry')
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,id=branch_id)
                context = {'form': form,'date_form':date_form,'attendance_log':attendance_log,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),'year': year,}
            return render(request, 'payroll/intime_outtime_missing/intime_out_time_entry_report.html', context)
        elif request.user.user_type=='Mother_Organization_admin': 
            date_form = global_forms.YearMonthWiseForm(request.POST)
            form=global_forms.MotherAdminSearchForms(request.POST)
            if form.is_valid() and date_form.is_valid():
                mother_organization_id = request.user.mother_organization.id
                sister_organization_id = form.cleaned_data['sister_organization'].id
                branch_id = form.cleaned_data['branch'].id
                month=date_form.cleaned_data['month']
                year=date_form.cleaned_data['year']
                designation_id=form.cleaned_data['designation']
                department_id=form.cleaned_data['department']
                #attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date__month = month,date__year=year,employee__branch__id=branch_id,log_deleted=False).exclude(input_method='Machine').filter(date__month = month,date__year=year,employee__branch__id=branch_id,log_deleted=False).exclude(input_method='excel').filter(date__month = month,date__year=year,employee__branch__id=branch_id,log_deleted=False).exclude(input_method='movement_entry')
                if branch_id is not None and  department_id is None and designation_id is None:
                    attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date__month = month,date__year=year,employee__branch__id=branch_id,log_deleted=False).exclude(input_method='Machine').filter(date__month = month,date__year=year,employee__branch__id=branch_id,log_deleted=False).exclude(input_method='excel').filter(date__month = month,date__year=year,employee__branch__id=branch_id,log_deleted=False).exclude(input_method='movement_entry')
                elif branch_id is not None and  department_id is not None and designation_id is None:
                    attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,log_deleted=False).exclude(input_method='Machine').filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,log_deleted=False).exclude(input_method='excel').filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,log_deleted=False).exclude(input_method='movement_entry')
                elif branch_id is not None and  department_id is not None and designation_id is not None:
                    attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted=False).exclude(input_method='Machine').filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted=False).exclude(input_method='excel').filter(date__month = month,date__year=year,employee__branch__id=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id,log_deleted=False).exclude(input_method='movement_entry')
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,id=branch_id)
                context = {'form': form,'date_form':date_form,'attendance_log':attendance_log,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),'year': year,}
            return render(request, 'payroll/intime_outtime_missing/intime_out_time_entry_report.html', context)
    else:
        if request.user.is_superuser==True:
                date_form = global_forms.YearMonthWiseForm()
                form=global_forms.SuperUserSearchForms()
                context = {'form': form,'date_form':date_form}
        elif request.user.user_type=='Mother_Organization_admin':
                date_form = global_forms.YearMonthWiseForm()
                form=global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                context = {'form': form,'date_form':date_form}
        return render(request, 'payroll/intime_outtime_missing/intime_out_time_entry_report.html', context)   
        



@login_required
def intime_outtime_entry_summary_report(request):
    if request.method == "POST":
        if request.user.is_superuser==True:
            form=intime_outtime_missing_report_forms.SuperUserSearchForms(request.POST)
            date_form = global_forms.YearMonthWiseForm(request.POST)
            if form.is_valid() and date_form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization'].id
                sister_organization_id = form.cleaned_data['sister_organization'].id
                branch_id = form.cleaned_data['branch'].id
                month=date_form.cleaned_data['month']
                year=date_form.cleaned_data['year']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id)
                total=0
                department_temp=[]
                for department in department_list:
                    department_wise=[]
                    attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date__month = month,date__year=year,employee__department__id=department.id,log_deleted=False).exclude(input_method='Machine').filter(date__month = month,date__year=year,employee__department__id=department.id,log_deleted=False).exclude(input_method='excel').filter(date__month = month,date__year=year,employee__department__id=department.id,log_deleted=False).exclude(input_method='movement_entry')
                    department_wise.append(department)
                    department_wise.append(len(attendance_log))
                    department_temp.append(department_wise)
                    total+=len(attendance_log)
                print('intime_list',department_temp)

                
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,id=branch_id)
                context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),'year': year,'total':total}
            return render(request, 'payroll/intime_outtime_missing/intime_out_time_entry_report_summary.html', context) 
        elif request.user.user_type=='Mother_Organization_admin':
            date_form = global_forms.YearMonthWiseForm( request.POST)
            form=intime_outtime_missing_report_forms.MotherAdminSearchForms(request.POST)
            if form.is_valid() and date_form.is_valid():
                sister_organization_id = form.cleaned_data['sister_organization'].id
                branch_id = form.cleaned_data['branch'].id
                month=date_form.cleaned_data['month']
                year=date_form.cleaned_data['year']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id)
                total=0
                department_temp=[]
                for department in department_list:
                    department_wise=[]
                    attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date__month = month,date__year=year,employee__department__id=department.id,log_deleted=False).exclude(input_method='Machine').filter(date__month = month,date__year=year,employee__department__id=department.id,log_deleted=False).exclude(input_method='excel').filter(date__month = month,date__year=year,employee__department__id=department.id,log_deleted=False).exclude(input_method='movement_entry')
                    department_wise.append(department)
                    department_wise.append(len(attendance_log))
                    department_temp.append(department_wise)
                    total+=len(attendance_log)
                print('intime_list',department_temp)

                
                company_info=branch_models.Branches.objects.get(sister_organization__id=sister_organization_id,id=branch_id)
                context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),'year': year,'total':total}
            return render(request, 'payroll/intime_outtime_missing/intime_out_time_entry_report_summary.html', context) 
        # return HttpResponse("testing the view")

    else:
        if request.user.is_superuser==True:
            date_form = global_forms.YearMonthWiseForm()
            form=intime_outtime_missing_report_forms.SuperUserSearchForms()
            context = {'form': form,'date_form':date_form}
        elif request.user.user_type=='Mother_Organization_admin':
            date_form = global_forms.YearMonthWiseForm()
            form=intime_outtime_missing_report_forms.MotherAdminSearchForms()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
            context = {'form': form,'date_form':date_form}
        return render(request, 'payroll/intime_outtime_missing/intime_out_time_entry_report_summary.html', context)  