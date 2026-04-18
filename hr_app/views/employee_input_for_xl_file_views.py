

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from hr_app.models import employee_models,attendance_device_models,department_models,designation_models,working_place_models
from attendance_app.models import working_shift_setup_models
import pandas as pd
from django.contrib import messages
from hr_app.forms import employee_input_file_for_xl_forms
 
import datetime
import math
# Create your views here.
@login_required
def employee_import_file_views(request):
    if request.user.is_superuser == True:
        form = employee_input_file_for_xl_forms.SuperUserUploadFileForm()
        if request.method == 'POST':
            form = employee_input_file_for_xl_forms.SuperUserUploadFileForm(request.POST, request.FILES)
            if form.is_valid():
                # print(request.FILES)
                mother_organization = form.cleaned_data['mother_organization']
                sister_organization=form.cleaned_data['sister_organization']     
                branch = form.cleaned_data['branch']
                dataframe=pd.read_excel(request.FILES['file'])

                columns_list = []
                for col in dataframe.columns:
                    columns_list.append(col)
                code=0
                for i in range(len(dataframe)):
                    code +=1
                    objects = dataframe.loc[i]
                    mother_organization = mother_organization
                    sister_organization = sister_organization
                    branch = branch
                    employee_code=objects['ID']
                    name = objects['Name']
                    department = objects['Department']
                    # print('department',department)
                    designation = objects['Designation']
                    mobile=objects['Mobile']
                    # print('designation',designation)
                    grade=objects['Grade']
                    joining_date = objects['Joining']
                    gross_salary = objects['Gross']
                    rocket_number=objects['Rocket  A/C']
                    bank_ac=objects['Bank A/C']
                    work_place=objects['Line']
                    gender = objects['Gender']
                    nationality = 'Bangladeshi'
                    employee_status = 'running'
                    over_time=objects['OT']
                    if over_time == 'Y':
                        over_time='Eligible'
                    else:
                        over_time='Ineligible'
                    try:
                        temp_depart=department_models.Departments.objects.get(name_en=department,branch=branch,sister_organization=sister_organization)
                    except:
                        temp_depart=None
                    if temp_depart is None:
                        department_list=department_models.Departments.objects.create(name_en=department,code=code,short_name=department,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,name_bn=department)
                        designation_list=designation_models.Designations.objects.create(name_en=designation,code=code,department=department_list,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,name_bn=designation)
                    else:
                        department_list=department_models.Departments.objects.get(name_en=department,branch=branch,sister_organization=sister_organization)
                        try:
                            temp_desig=designation_models.Designations.objects.get(name_en=designation,department=department_list,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch)
                        except:
                            temp_desig=None
                        if temp_desig is None:
                            designation_list=designation_models.Designations.objects.create(name_en=designation,code=code,department=department_list,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,name_bn=designation)
                        else:
                            designation_list=designation_models.Designations.objects.get(name_en=designation,department=department_list,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch)
                    shift=working_shift_setup_models.WorkingShiftSetup.objects.get(mother_organization = mother_organization,sister_organization = sister_organization,branch = branch)
                    try:
                        temp_line=working_place_models.WorkingPlace.objects.get(working_place=work_place,mother_organization = mother_organization,sister_organization = sister_organization,branch = branch) 
                    except:
                        temp_line=None
                    if temp_line is None:
                        temp_line=working_place_models.WorkingPlace.objects.create(working_place=work_place,mother_organization = mother_organization,sister_organization = sister_organization,branch = branch) 
                    entry_dept=department_models.Departments.objects.get(id=department_list.id)
                    entry_desing=designation_models.Designations.objects.get(id=designation_list.id)
                    # print('department_list',department_list.id)
                    # print('designation_list',designation_list.id)
                    employee=employee_models.Employees.objects.create(
                        mother_organization = mother_organization,
                        sister_organization = sister_organization,
                        branch = branch,
                        department = entry_dept,
                        designation = entry_desing,
                        name_en = name,
                        gender = gender,
                        nationality = nationality,
                        emplyment_status = employee_status,
                        joining_date = joining_date,
                        gross_salary = gross_salary,
                        grade=grade,
                        employee_code=employee_code,

                        work_place=work_place,
                        over_time = over_time,
                        shift_name=shift,
                        mobile=mobile,
                        rocket_number=rocket_number,
                        bank_ac=bank_ac,
                        working_place=temp_line,
                    )
                    device_id=attendance_device_models.AttendanceDevices.objects.filter(mother_organization = mother_organization,sister_organization = sister_organization,branch = branch)
                    for item in device_id:
                        device_biometric=employee_models.BiometricIDs.objects.create(
                            mother_organization = mother_organization,
                            sister_organization = sister_organization,
                            branch = branch, 
                            employee_id=employee.id,
                            device=item,
                            biometric_id=employee_code

                        )
                        print('object created',employee.id)


                    
                context = {
                    'form': form,
                }
                return render(request, 'hr_app/employee/employee_import_for_xl_file/import_file.html', context)
                  

        context = {
            'form': form,
        }
        return render(request, 'hr_app/employee/employee_import_for_xl_file/import_file.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html')



login_required
def employee_import_diana_file_views(request):
    if request.user.is_superuser == True:
        form = employee_input_file_for_xl_forms.SuperUserUploadFileForm()
        if request.method == 'POST':
            form = employee_input_file_for_xl_forms.SuperUserUploadFileForm(request.POST, request.FILES)
            if form.is_valid():
                # print(request.FILES)
                mother_organization = form.cleaned_data['mother_organization']
                sister_organization=form.cleaned_data['sister_organization']     
                branch = form.cleaned_data['branch']
                dataframe=pd.read_excel(request.FILES['file'])

                columns_list = []
                for col in dataframe.columns:
                    columns_list.append(col)
                code=0
                for i in range(len(dataframe)):
                    code +=1
                    objects = dataframe.loc[i]
                    mother_organization = mother_organization
                    sister_organization = sister_organization
                    branch = branch
                    employee_code=objects['ID']
                    name = objects['Name']
                    department = objects['Department']
                    # print('department',department)
                    designation = objects['Designation']
                    mobile=objects['Mobile']
                    # print('designation',designation)
                    grade=objects['Grade']
                    joining_date = objects['Joining']
                    print('joining_date',joining_date)
                    datetime_str =datetime.datetime.strptime(joining_date,'%d/%m/%Y').strftime("%Y-%m-%d")
                    print('joining_date',datetime_str)
                    joining_date=datetime_str
                    gross_salary = objects['Gross']
                    rocket_number=objects['Rocket  A/C']
                    bank_ac=objects['Bank A/C']
                    work_place=objects['Line']
                    gender = objects['Gender']
                    nationality = 'Bangladeshi'
                    employee_status = 'running'
                    over_time=objects['OT']
                    if over_time == 'Y':
                        over_time='Eligible'
                    else:
                        over_time='Ineligible'
                    try:
                        temp_depart=department_models.Departments.objects.get(name_en=department,branch=branch,sister_organization=sister_organization)
                    except:
                        temp_depart=None
                    if temp_depart is None:
                        department_list=department_models.Departments.objects.create(name_en=department,code=code,short_name=department,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,name_bn=department)
                        designation_list=designation_models.Designations.objects.create(name_en=designation,code=code,department=department_list,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,name_bn=designation)
                    else:
                        department_list=department_models.Departments.objects.get(name_en=department,branch=branch,sister_organization=sister_organization)
                        try:
                            temp_desig=designation_models.Designations.objects.get(name_en=designation,department=department_list,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch)
                        except:
                            temp_desig=None
                        if temp_desig is None:
                            designation_list=designation_models.Designations.objects.create(name_en=designation,code=code,department=department_list,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,name_bn=designation)
                        else:
                            designation_list=designation_models.Designations.objects.get(name_en=designation,department=department_list,mother_organization=mother_organization,sister_organization=sister_organization,branch=branch)
                    shift=working_shift_setup_models.WorkingShiftSetup.objects.get(mother_organization = mother_organization,sister_organization = sister_organization,branch = branch)
                    try:
                        temp_line=working_place_models.WorkingPlace.objects.get(working_place=work_place,mother_organization = mother_organization,sister_organization = sister_organization,branch = branch) 
                    except:
                        temp_line=None
                    if temp_line is None:
                        temp_line=working_place_models.WorkingPlace.objects.create(working_place=work_place,mother_organization = mother_organization,sister_organization = sister_organization,branch = branch) 
                    entry_dept=department_models.Departments.objects.get(id=department_list.id)
                    entry_desing=designation_models.Designations.objects.get(id=designation_list.id)
                    # print('department_list',department_list.id)
                    # print('designation_list',designation_list.id)
                    employee=employee_models.Employees.objects.create(
                        mother_organization = mother_organization,
                        sister_organization = sister_organization,
                        branch = branch,
                        department = entry_dept,
                        designation = entry_desing,
                        name_en = name,
                        gender = gender,
                        nationality = nationality,
                        emplyment_status = employee_status,
                        joining_date = joining_date,
                        gross_salary = gross_salary,
                        grade=grade,
                        employee_code=employee_code,

                        work_place=work_place,
                        over_time = over_time,
                        shift_name=shift,
                        mobile=mobile,
                        rocket_number=rocket_number,
                        bank_ac=bank_ac,
                        working_place=temp_line,
                    )
                    device_id=attendance_device_models.AttendanceDevices.objects.filter(mother_organization = mother_organization,sister_organization = sister_organization,branch = branch)
                    for item in device_id:
                        device_biometric=employee_models.BiometricIDs.objects.create(
                            mother_organization = mother_organization,
                            sister_organization = sister_organization,
                            branch = branch, 
                            employee_id=employee.id,
                            device=item,
                            biometric_id=employee_code

                        )
                        print('object created',employee.id)


                    
                context = {
                    'form': form,
                }
                return render(request, 'hr_app/employee/employee_import_for_xl_file/import_file.html', context)
                  

        context = {
            'form': form,
        }
        return render(request, 'hr_app/employee/employee_import_for_xl_file/import_file.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html')



@login_required
def employee_import_bank_ac_file_views(request):
    if request.user.is_superuser == True:
        form = employee_input_file_for_xl_forms.SuperUserUploadFileForm()
        if request.method == 'POST':
            form = employee_input_file_for_xl_forms.SuperUserUploadFileForm(request.POST, request.FILES)
            if form.is_valid():
                # print(request.FILES)
                mother_organization = form.cleaned_data['mother_organization']
                sister_organization=form.cleaned_data['sister_organization']     
                branch = form.cleaned_data['branch']
                dataframe=pd.read_excel(request.FILES['file'])

                columns_list = []
                for col in dataframe.columns:
                    columns_list.append(col)
                code=0
                for i in range(len(dataframe)):
                    code +=1
                    objects = dataframe.loc[i]
                    mother_organization = mother_organization
                    sister_organization = sister_organization
                    branch = branch
                    employee_code=objects['ID']
                   
                    rocket_number=objects['Mobile A/C No']
                    bank_ac=objects['Bank A/C No']
                    print(type(rocket_number))
                    if math.isnan(rocket_number):
                        rocket_number=rocket_number
                    else:
                        rocket_number=int(rocket_number)
                    # print('employee_code',employee_code)
                    employee=employee_models.Employees.objects.filter(employee_code=employee_code,branch=branch)
                    if employee:
                        employee=employee_models.Employees.objects.filter(employee_code=employee_code,branch=branch).update(bank_ac=bank_ac,rocket_number=rocket_number)
                    
                context = {
                    'form': form,
                }
                return render(request, 'hr_app/employee/employee_import_for_xl_file/bank_ac.html', context)
                  

        context = {
            'form': form,
        }
        return render(request, 'hr_app/employee/employee_import_for_xl_file/bank_ac.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html')
