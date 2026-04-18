from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..forms import roaster_group_forms,global_forms,row_data_download_forms
from ..models import roaster_group_models
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from attendance_app .models import working_shift_setup_models,attendance_log_models
from hr_app.models import employee_models,department_models
from permission_app.views import permission_function
from django.http import HttpResponse
from payroll_app.models import payroll_models
from django.db import IntegrityError
import os
import pytz
utc = pytz.UTC
from django.http import FileResponse, HttpResponseBadRequest
from pathlib import Path
import stat
import datetime
import os
import pandas as pd
BASE_DIR = Path(__file__).resolve().parent.parent
# @login_required
# def row_data_download_view(request):
#     form=row_data_download_forms.BranchUserRowDataForm()
#     if request.method == 'POST':
#         form=row_data_download_forms.BranchUserRowDataForm(request.POST)
#         if form.is_valid():
#             branch=request.user.branch
#             device = form.cleaned_data['device_code']
#             from_date=form.cleaned_data['from_date']
#             to_date=form.cleaned_data['to_date']
#             row_data_list=attendance_log_models.EmployeePunchList.objects.filter(employee__branch=branch,punch_time__date__range=(from_date,to_date))
#             print('row_data_list',row_data_list)
#             # for row in row_data_list:
#             #     print('rw',row.employee)
#             for row in row_data_list:
#                 print('rw',row.employee)
#                 try:
#                     log_list=attendance_log_models.AttendanceLogs.objects.get(out_time__date=row.punch_time.strftime('%Y-%m-%d'),employee=row.employee)
#                 except:
#                     log_list=None
#                 if log_list:
#                     biometric_id = row.biometric_id
#                     if log_list.out_time.strftime('%Y-%m-%d %H:%M:%S') < row.punch_time.strftime('%Y-%m-%d %H:%M:%S'):
#                         timestamp = log_list.out_time.strftime('%Y-%m-%d %H:%M:%S')   # Get the current date and time
#                         print('teetetthjj')
#                     else:
#                         timestamp = row.punch_time.strftime('%Y-%m-%d %H:%M:%S') 
#                     device = device
#                     value_1 = 1
#                     biometric_id = row.biometric_id
#                     char_1 = "I"
#                     value_2 = 0
#                     value_3 = 1
#                 else:
#                     biometric_id = row.biometric_id
#                     timestamp = row.punch_time.strftime('%Y-%m-%d %H:%M:%S')  # Get the current date and time
#                     device = device
#                     value_1 = 1
#                     biometric_id = row.biometric_id
#                     char_1 = "I"
#                     value_2 = 0
#                     value_3 = 1
#                 # Create the dynamic data string
#                 data = f"{biometric_id}\t{timestamp}\t{device}\t{value_1}\t{biometric_id}\t{char_1}\t{value_2}\t{value_3}\n"
#                 # print('row',data)
#                 file_path = os.path.join(BASE_DIR, "row_data", f"{branch}"+'.txt')  # Example for Windows
#                 with open(file_path, "a") as file:
#                     file.write(data)

#             with open(file_path, 'rb') as file:
#                 response = HttpResponse(file.read(), content_type='text/plain')
#                 response['Content-Disposition'] = f'attachment; filename="{branch}.txt"'
#                 return response
#     context={
#         'form':form,
#     }
#     return render(request, 'attendance_app/row_data/create.html', context)  


# @login_required
# def row_data_download_view(request):
#     form = row_data_download_forms.BranchUserRowDataForm()

#     if request.method == 'POST':
#         form = row_data_download_forms.BranchUserRowDataForm(request.POST)

#         if form.is_valid():
#             branch = request.user.branch
#             device = form.cleaned_data['device_code']
#             from_date = form.cleaned_data['from_date']
#             to_date = form.cleaned_data['to_date']
#             employee = form.cleaned_data['employee']

#             if employee:
#                 row_data_list = attendance_log_models.EmployeePunchList.objects.filter(
#                     employee__branch=branch,
#                     punch_time__date__gte=from_date,
#                     punch_time__date__lte=to_date,
#                     employee=employee
#                 )
#             else:
#                 row_data_list = attendance_log_models.EmployeePunchList.objects.filter(
#                     employee__branch=branch,
#                     punch_time__date__gte=from_date,
#                     punch_time__date__lte=to_date
#                 )

#             # 📁 File path
#             file_path = os.path.join(BASE_DIR, "row_data", f"{branch}.txt")

#             # 🧹 clear old file
#             os.makedirs(os.path.dirname(file_path), exist_ok=True)
#             with open(file_path, "w"):
#                 pass

#             written_keys = set()  # 🔥 duplicate prevent

#             for row in row_data_list:
#                 unique_key = (row.employee_id, row.punch_time.date())

#                 # ⛔ already written
#                 if unique_key in written_keys:
#                     continue

#                 written_keys.add(unique_key)

#                 try:
#                     log = attendance_log_models.AttendanceLogs.objects.get(
#                         employee=row.employee,
#                         out_time__date=row.punch_time.date()
#                     )
#                     if log.actual_out_time.strftime('%Y-%m-%d %H:%M:%S') < row.punch_time.strftime('%Y-%m-%d %H:%M:%S'):
#                         timestamp = log.actual_out_time.strftime('%Y-%m-%d %H:%M:%S')
#                     else:
#                         timestamp = log.actual_in_time.strftime('%Y-%m-%d %H:%M:%S')
#                 except:
#                     timestamp = row.punch_time.strftime('%Y-%m-%d %H:%M:%S')

#                 data = (
#                     f"{row.biometric_id}\t"
#                     f"{timestamp}\t"
#                     f"{device}\t"
#                     f"1\t"
#                     f"{row.biometric_id}\t"
#                     f"I\t"
#                     f"0\t"
#                     f"1\n"
#                 )

#                 with open(file_path, "a") as file:
#                     file.write(data)

#             with open(file_path, 'rb') as file:
#                 response = HttpResponse(file.read(), content_type='text/plain')
#                 response['Content-Disposition'] = f'attachment; filename="{branch}.txt"'
#                 return response

#     return render(request, 'attendance_app/row_data/create.html', {'form': form})
@login_required
def row_data_download_view(request):
    form=row_data_download_forms.BranchUserRowDataForm()
    if request.method == 'POST':
        form=row_data_download_forms.BranchUserRowDataForm(request.POST)
        if form.is_valid():
            branch=request.user.branch
            device = form.cleaned_data['device_code']
            from_date=form.cleaned_data['from_date']
            to_date=form.cleaned_data['to_date']
            employee=form.cleaned_data['employee']

            if employee:
                row_data_list=attendance_log_models.EmployeePunchList.objects.filter(employee__branch=branch,punch_time__date__gte=from_date,punch_time__date__lte=to_date,employee__id=employee.id)
            else:
                row_data_list=attendance_log_models.EmployeePunchList.objects.filter(employee__branch=branch,punch_time__date__gte=from_date,punch_time__date__lte=to_date,)

            # for row in row_data_list:
            #     print('rw',row.employee)
            file_path = os.path.join(BASE_DIR, "row_data", f"{branch}"+'.txt')  # Example for Windows
            with open(file_path, "w") as file:
                pass

            for row in row_data_list:
                # print('rw',row.employee)
                try:
                    log_list=attendance_log_models.AttendanceLogs.objects.get(out_time__date=row.punch_time.strftime('%Y-%m-%d'),employee=row.employee)
                except:
                    log_list=None
                if log_list:
                    biometric_id = row.biometric_id
                    # print(log_list.out_time.strftime('%Y-%m-%d %H:%M:%S'))

                    if log_list.actual_out_time.strftime('%Y-%m-%d %H:%M:%S') > row.punch_time.strftime('%Y-%m-%d %H:%M:%S'):
                        timestamp = log_list.actual_out_time.strftime('%Y-%m-%d %H:%M:%S')   # Get the current date and time
                        # print(log_list.actual_out_time.strftime('%Y-%m-%d %H:%M:%S'),row.punch_time.strftime('%Y-%m-%d %H:%M:%S'))
                    else:
                        timestamp = row.punch_time.strftime('%Y-%m-%d %H:%M:%S') 

                    device = device
                    value_1 = 1
                    biometric_id = row.biometric_id
                    char_1 = "I"
                    value_2 = 0
                    value_3 = 1
                else:
                    biometric_id = row.biometric_id
                    timestamp = row.punch_time.strftime('%Y-%m-%d %H:%M:%S')  # Get the current date and time
                    device = device
                    value_1 = 1
                    biometric_id = row.biometric_id
                    char_1 = "I"
                    value_2 = 0
                    value_3 = 1
                # Create the dynamic data string
                data = f"{biometric_id}\t{timestamp}\t{device}\t{value_1}\t{biometric_id}\t{char_1}\t{value_2}\t{value_3}\n"
                # print('row',data)
                file_path = os.path.join(BASE_DIR, "row_data", f"{branch}"+'.txt')  # Example for Windows
                with open(file_path, "a") as file:
                    file.write(data)

            with open(file_path, 'rb') as file:
                response = HttpResponse(file.read(), content_type='text/plain')
                response['Content-Disposition'] = f'attachment; filename="{branch}.txt"'
                return response
    context={
        'form':form,
    }
    return render(request, 'attendance_app/row_data/create.html', context)  

@login_required
def row_data_download_dtt_view(request):
    form=row_data_download_forms.BranchUserRowDataForm()
    form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
    if request.method == 'POST':
        form=row_data_download_forms.BranchUserRowDataForm(request.POST)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
        if form.is_valid():
            branch=request.user.branch
            device = form.cleaned_data['device_code']
            from_date=form.cleaned_data['from_date']
            to_date=form.cleaned_data['to_date']
            employee=form.cleaned_data['employee']
            # all_records = attendance_log_models.EmployeePunchList.objects.filter(punch_time__date__gte=from_date,punch_time__date__lte=to_date,employee__branch=branch)
            # # Use a set to track unique records based on employee, biometric_id, and punch_time
            # unique_records = set()
            # # List to hold records to be deleted
            # records_to_delete = []
            # for record in all_records:
            #     # Create a tuple of the unique fields
            #     unique_key = (record.employee_id, record.biometric_id, record.punch_time)

            #     if unique_key in unique_records:
            #         # If the record is already in the set, mark it for deletion
            #         records_to_delete.append(record)
            #     else:
            #         # Otherwise, add the unique key to the set
            #         unique_records.add(unique_key)

            # # Delete duplicate records
            # for record in records_to_delete:
            #     print('record',record)
            #     record.delete()

            if from_date > to_date:
                context = {
                    'form': form,
                 
                }
                messages.error(request, 'Please from date greater than to date!!')
                return render(request, 'attendance_app/row_data/create.html', context)
            if employee:
                row_data_list=attendance_log_models.EmployeePunchList.objects.filter(punch_time__date__gte=from_date,punch_time__date__lte=to_date,employee=employee).order_by('employee__employee_code')
            else:
                row_data_list=attendance_log_models.EmployeePunchList.objects.filter(punch_time__date__gte=from_date,punch_time__date__lte=to_date,employee__branch=branch).order_by('employee__employee_code')
            # print('from_date',from_date,'to_date',to_date)
            # print('row_data_list',row_data_list)
            if len(row_data_list) == 0:
                context = {
                    'form': form,
                 
                }
                messages.error(request, 'This date no data!!')
                return render(request, 'attendance_app/row_data/create.html', context)
            data_list=[]
            for row in row_data_list:
                print('rw',row.employee.employee_code)
                if row.punch_time.time() > datetime.time(5,0,0) and row.punch_time.time() < datetime.time(7,0,0):
                    continue
                try:
                    log_list=attendance_log_models.AttendanceLogs.objects.get(date=row.punch_time.strftime('%Y-%m-%d'),employee=row.employee)
                except:
                    log_list=None
                if log_list:
                    biometric_id = row.biometric_id
                    # if log_list.out_time.strftime('%Y-%m-%d %H:%M:%S') < row.punch_time.strftime('%Y-%m-%d %H:%M:%S'):
                    #     timestamp = log_list.out_time.strftime('%Y-%m-%d %H:%M:%S')   # Get the current date and time
                    #     print('teetetthjj')
                    # else:
                    #     timestamp = row.punch_time.strftime('%Y-%m-%d %H:%M:%S') 
                    timestamp = row.punch_time.strftime('%Y-%m-%d %H:%M:%S') 
                    device = device
                    value_1 = 1
                    biometric_id = row.biometric_id
                    char_1 = "I"
                    value_2 = 0
                    value_3 = 1
                else:
                    biometric_id = row.biometric_id
                    timestamp = row.punch_time.strftime('%Y-%m-%d %H:%M:%S')  # Get the current date and time
                    device = device
                    value_1 = 1
                    biometric_id = row.biometric_id
                    char_1 = "I"
                    value_2 = 0
                    value_3 = 1
                data = f"{biometric_id}\t{timestamp}\t{device}\t{value_1}\t{biometric_id}\t{char_1}\t{value_2}\t{value_3}\n"
                data_list.append(data)
            file_path = os.path.join(BASE_DIR, "row_data", f"{branch}"+'.txt')  # Example for Windows
            file_path_pdf = os.path.join(BASE_DIR, "row_data", f"{branch}"+'.pdf')  # Example for Windows
            temp_list=[]
            with open(file_path, "w") as file:
                for data in data_list:
                    if data in temp_list:
                        continue
                    else:
                        file.write(data)
                        temp_list.append(data)

            txt_to_pdf(file_path, file_path_pdf)
            with open(file_path_pdf, 'rb') as file:
                response = HttpResponse(file.read(), content_type='text/plain')
                response['Content-Disposition'] = f'attachment; filename="{branch}.pdf"'
                return response
    context={
        'form':form,
    }
    return render(request, 'attendance_app/row_data/create.html', context)  

from fpdf import FPDF
def txt_to_pdf(txt_file, pdf_file):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Arial", size=12)
    with open(txt_file, "r") as file:
        for line in file:
            pdf.multi_cell(0, 10, line)
    pdf.output(pdf_file)



from io import BytesIO
@login_required
def row_data_download_excel_view(request):
    form = row_data_download_forms.BranchUserRowDataForm()
    form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)

    if request.method == 'POST':
        form = row_data_download_forms.BranchUserRowDataForm(request.POST)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)

        if form.is_valid():
            branch = request.user.branch
            device = form.cleaned_data['device_code']
            from_date = form.cleaned_data['from_date']
            to_date = form.cleaned_data['to_date']
            employee = form.cleaned_data['employee']

            if from_date > to_date:
                messages.error(request, 'From date must be earlier than to date!')
                return render(request, 'attendance_app/row_data/create.html', {'form': form})

            if employee:
                row_data_list = attendance_log_models.EmployeePunchList.objects.filter(
                    punch_time__date__gte=from_date,
                    punch_time__date__lte=to_date,
                    employee=employee
                ).order_by('employee__employee_code')
            else:
                row_data_list = attendance_log_models.EmployeePunchList.objects.filter(
                    punch_time__date__gte=from_date,
                    punch_time__date__lte=to_date,
                    employee__branch=branch
                ).order_by('employee__employee_code')

            if not row_data_list.exists():
                messages.error(request, 'No data found for the selected date range!')
                return render(request, 'attendance_app/row_data/create.html', {'form': form})

            # Prepare unique data for export
            unique_data = set()
            for row in row_data_list:
                if datetime.time(5, 0, 0) < row.punch_time.time() < datetime.time(7, 0, 0):
                    continue

                biometric_id = row.biometric_id
                timestamp = row.punch_time.strftime('%Y-%m-%d %H:%M:%S')
                employee_id = row.employee_id
                data_tuple = (employee_id, biometric_id, timestamp)

                unique_data.add(data_tuple)

            # Create a DataFrame for exporting to Excel
            df = pd.DataFrame(list(unique_data), columns=['Employee', 'Biometric', 'Time'])

            # Generate the Excel file in memory
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Row Data')

            # Return the Excel file as a response
            output.seek(0)
            response = HttpResponse(
                output,
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="{branch}_row_data.xlsx"'
            return response

    return render(request, 'attendance_app/row_data/create.html', {'form': form})


def attendance_row_data_upload_views(request):
    user_permission_list = permission_function.has_permissions(request)

    form = row_data_download_forms.BranchAdminUploadFileForm()

    if request.method == 'POST':
        form = row_data_download_forms.BranchAdminUploadFileForm(request.POST, request.FILES)
        
        if form.is_valid():
            file = form.cleaned_data['file']
            try:
                df = pd.read_excel(file, engine="openpyxl")
                for index, row in df.iterrows():
                    biometric_id = row["Biometric"]
                    punch_time = row["Time"]
                    employee_id=row["Employee"]
                    employee = employee_models.Employees.objects.filter(id=employee_id).first()
                    if biometric_id and punch_time and employee:
                        attendance_log_models.EmployeePunchList.objects.create(
                                employee=employee,
                                biometric_id=biometric_id,
                                punch_time=punch_time,
                            )
                messages.success(request, 'Success: Data uploaded successfully!!')
                return redirect('row-data-upload-excel')

            except Exception as e:
                messages.error(request, 'Sorry Please Import The File xlsx  Format or The File is Manipulated ')
                return redirect('row-data-upload-excel')

    context = {
        'form': form,
        'user_permission_list': user_permission_list,
    }
    return render(request, 'attendance_app/row_data/upload.html', context)