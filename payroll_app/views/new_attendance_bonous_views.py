from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from ..models import attendance_bonous_models
from ..forms import new_attendance_bonus_forms
from django.contrib import messages
from hr_app.models import designation_models,department_models
@login_required
def attendance_bonous_index_view(request):
    attendance_bonous_query = attendance_bonous_models.AttendanceBonousModes.objects.all()
    context = {
        'attendance_bonous_query' : attendance_bonous_query
    }
    return render(request, 'payroll/attendance_bonous_new/attendance_bonous_mode/index.html', context)

@login_required
def attendance_bonous_create_view(request):
    attendance_bonus_form = new_attendance_bonus_forms.SuperUserAttendanceBonusModeCreate()
    if request.method == "POST":
        attendance_bonus_form = new_attendance_bonus_forms.SuperUserAttendanceBonusModeCreate(request.POST)
        if attendance_bonus_form.is_valid():
            messages.success(request, 'Success: Attendance Bonous Mode is created!!')
            attendance_bonus_form.save()
            return redirect('attendance_bonous_mode')        
    context = {
            'attendance_bonus_form' : attendance_bonus_form
        }
    return render(request, 'payroll/attendance_bonous_new/attendance_bonous_mode/create.html', context) 

@login_required
def attendance_bonous_update_view(request, id):
    attendance_bonous_instance = attendance_bonous_models.AttendanceBonousModes.objects.get(id = id)
    attendance_bonus_form = new_attendance_bonus_forms.SuperUserAttendanceBonusModeUpdate(instance = attendance_bonous_instance)
    if request.method == "POST":
        attendance_bonus_form = new_attendance_bonus_forms.SuperUserAttendanceBonusModeUpdate(request.POST, instance = attendance_bonous_instance)
        if attendance_bonus_form.is_valid():
            form = attendance_bonus_form.save(commit=False)
            messages.success(request, 'Success: Attendance Bonous Mode is updated!!')
            form.save()
            return redirect('attendance_bonous_mode')
    context = {
        'attendance_bonus_form' : attendance_bonus_form
    }
    return render(request, 'payroll/attendance_bonous_new/attendance_bonous_mode/update.html', context)

@login_required
def attendance_bonous_delete_view(request, id):
    attendance_bonous_instance = attendance_bonous_models.AttendanceBonousModes.objects.get(id = id)
    attendance_bonous_instance.delete()
    messages.success(request, 'Success: Attendance Bonous Mode is deleted!!')
    return redirect('attendance_bonous_mode')

@login_required
def attendance_bonous_range_index_view(request):
    attendance_bonous_query = attendance_bonous_models.AttendanceBonusRanges.objects.all()
    context = {
        'attendance_bonous_query' : attendance_bonous_query
    }
    return render(request, 'payroll/attendance_bonous_new/attendance_bonous_range/index.html', context)

@login_required
def attendance_bonous_range_create_view(request):
    attendance_bonus_form = new_attendance_bonus_forms.SuperUserAttendanceBonusRangeCreate()
    if request.method == "POST":
        attendance_bonus_form = new_attendance_bonus_forms.SuperUserAttendanceBonusRangeCreate(request.POST)
        if attendance_bonus_form.is_valid():
            messages.success(request, 'Success: Attendance Bonous Range is created!!')
            attendance_bonus_form.save()
            return redirect('attendance_bonus_range_index')        
    context = {
            'attendance_bonus_form' : attendance_bonus_form
        }
    return render(request, 'payroll/attendance_bonous_new/attendance_bonous_range/create.html', context)

@login_required
def attendance_bonous_range_update_view(request, id):
    attendance_bonous_instance = attendance_bonous_models.AttendanceBonusRanges.objects.get(id = id)
    attendance_bonus_form = new_attendance_bonus_forms.SuperUserAttendanceBonusRangeUpdate(instance = attendance_bonous_instance)
    if request.method == "POST":
        attendance_bonus_form = new_attendance_bonus_forms.SuperUserAttendanceBonusRangeUpdate(request.POST, instance = attendance_bonous_instance)
        if attendance_bonus_form.is_valid():
            form = attendance_bonus_form.save(commit=False)
            messages.success(request, 'Success: Attendance Bonous Range is updated!!')
            form.save()
            return redirect('attendance_bonus_range_index')
    context = {
        'attendance_bonus_form' : attendance_bonus_form
    }
    return render(request, 'payroll/attendance_bonous_new/attendance_bonous_range/update.html', context)

@login_required
def attendance_bonous_range_delete_view(request, id):
    attendance_bonous_instance = attendance_bonous_models.AttendanceBonusRanges.objects.get(id = id)
    attendance_bonous_instance.delete()
    messages.success(request, 'Success: Attendance Bonous Range is deleted!!')
    return redirect('attendance_bonus_range_index')

@login_required
def salarywise_designation_index_view(request):
    attendance_bonous_query = attendance_bonous_models.SalarywiseDesignition.objects.all()
    context = {
        'attendance_bonous_query' : attendance_bonous_query
    }
    return render(request, 'payroll/attendance_bonous_new/salarywise_designation/index.html', context)

@login_required
def salarywise_designation_create_view(request):
    attendance_bonus_form = new_attendance_bonus_forms.SuperUserSalaryWiseDesignationCreate()
    if request.method == "POST":
        attendance_bonus_form = new_attendance_bonus_forms.SuperUserSalaryWiseDesignationCreate(request.POST)
        if attendance_bonus_form.is_valid():
            # branch_id = attendance_bonus_form.cleaned_data['branch']
            # print('branch',branch_id)
            # department_id = attendance_bonus_form.cleaned_data['department']
            # print('branch',department_id)
            # designation_id= attendance_bonus_form.cleaned_data['designation']
            # if branch_id is not None and department_id is None and  designation_id is None:
            #     designations=designation_models.Designations.objects.filter(branch__name_en=branch_id)
            #     for designation in designations:
            #         branch=designation.branch
            #         department=designation.department
            #         designation=designation
            #         attendance_bonous_models.SalarywiseDesignition.objects.create(branch = branch.id, department = department.id, designation = designation.id)
            #     messages.success(request, 'Success: Salary Wise Designation is created!!')
            #     return redirect('salarywise_designation_index')
            # elif branch_id is not None and department_id is not None and designation_id is None:
            #     designations=designation_models.Designations.objects.filter(department__id = department_id.id)
            #     for designation in designations:
            #         branch=designation.branch
            #         department=designation.department
            #         designation=designation
            #         attendance_bonous_models.SalarywiseDesignition.objects.create(branch = branch.id, department = department.id, designation = designation.id)
            #     messages.success(request, 'Success: Salary Wise Designation is created!!')
            #     return redirect('salarywise_designation_index')
            # elif branch_id is not None and department_id is not None and designation_id is not None:              
            attendance_bonus_form.save()
            messages.success(request, 'Success: Salary Wise Designation is created!!')
            return redirect('salarywise_designation_index')
                        
    context = {
            'attendance_bonus_form' : attendance_bonus_form
        }
    return render(request, 'payroll/attendance_bonous_new/salarywise_designation/create.html', context)

@login_required
def salarywise_designation_update_view(request, id):
    attendance_bonous_instance = attendance_bonous_models.SalarywiseDesignition.objects.get(id = id)
    attendance_bonus_form = new_attendance_bonus_forms.SuperUserSalaryWiseDesignationUpdate(instance = attendance_bonous_instance)
    if request.method == "POST":
        attendance_bonus_form = new_attendance_bonus_forms.SuperUserSalaryWiseDesignationUpdate(request.POST, instance = attendance_bonous_instance)
        if attendance_bonus_form.is_valid():
            form = attendance_bonus_form.save(commit=False)
            messages.success(request, 'Success: Salary Wise Designation is updated!!')
            form.save()
            return redirect('salarywise_designation_index')
    context = {
        'attendance_bonus_form' : attendance_bonus_form
    }
    return render(request, 'payroll/attendance_bonous_new/salarywise_designation/update.html', context)

@login_required
def salarywise_designation_delete_view(request, id):
    attendance_bonous_instance = attendance_bonous_models.SalarywiseDesignition.objects.get(id = id)
    attendance_bonous_instance.delete()
    messages.success(request, 'Success: Salary Wise Designation is deleted!!')
    return redirect('salarywise_designation_index')