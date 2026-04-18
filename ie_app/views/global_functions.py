from django.core.exceptions import ValidationError
from django.forms import Form
from ..models import machine_models, user_management_models
from hr_app.models import holiday_setup_models, leave_models, department_models,designation_models,employee_projection_models,employee_models
def add_validation_errors_to_form(form: Form, e: ValidationError):
    """
    Adds ValidationError details to the appropriate form fields.
    """
    for field, errors in e.message_dict.items():
        if field in form.fields:
            for error in errors:
                form.add_error(field, error)
        else:
            for error in errors:
                form.add_error(None, error)



def get_department_data(departments, branch_id=None,designation_filter=None):
    department_data = []
    grand_total = 0

    for department in departments:
        if designation_filter:
            print('designation_filter',designation_filter['productivity'],branch_id)
            print('designation_filter_Ot',designation_filter['ot_type'],branch_id)
            designation_list = designation_models.Designations.objects.filter(
            department=department,
            branch_id=branch_id if branch_id else department.branch.id,
            productivity=designation_filter['productivity'],
            ot_type=designation_filter['ot_type'],
             ).order_by('priority')
        else:
            designation_list = designation_models.Designations.objects.filter(
            department=department,
            branch_id=branch_id if branch_id else department.branch.id
        ).order_by('priority')

        designation_data = []

        for designation in designation_list:
            try:
                projection = employee_projection_models.EmployeeProjection.objects.get(
                    designation=designation,
                    branch_id=branch_id if branch_id else None
                )
                Authorization = projection.manpower
            except employee_projection_models.EmployeeProjection.DoesNotExist:
                Authorization = 0

            employee_list = employee_models.Employees.objects.filter(
                designation=designation,
                emplyment_status='running',
                branch_id=branch_id if branch_id else None
            ).order_by('employee_code')

            if not employee_list:
                continue

            sub_total = employee_list.count()
            grand_total += sub_total
            total_gross_salary = sum(emp.gross_salary for emp in employee_list)
            average_gross_salary = total_gross_salary / sub_total

            employees = [{
                "name": emp.name_en,
                "designation": emp.designation.name_en,
                "joining_date": emp.joining_date,
                "gross_salary": emp.gross_salary,
                "over_time": emp.over_time,
            } for emp in employee_list]

            designation_data.append({
                "designation_name": designation.name_en,
                "authorization": Authorization,
                "actual": sub_total,
                "difference": sub_total - Authorization,
                "average_salary": round(average_gross_salary, 2),
                "employees": employees
            })

        if designation_data:
            department_data.append({
                "department_name": department.name_en,
                "designations": designation_data
            })

    return department_data, grand_total
# def central_get_department_data(departments, branch_id=None,designation_filter=None):
#     department_data = []
#     grand_total = 0

#     for department in departments:
#         if designation_filter:
#             designation_list = designation_models.Designations.objects.filter(
#             department=department,
#             branch_id=branch_id if branch_id else department.branch.id,
#             ot_type=designation_filter['ot_type'],
#              ).order_by('priority')
#         else:
#             designation_list = designation_models.Designations.objects.filter(
#             department=department,
#             branch_id=branch_id if branch_id else department.branch.id
#         ).order_by('priority')

#         designation_data = []

#         for designation in designation_list:
#             try:
#                 projection = employee_projection_models.EmployeeProjection.objects.get(
#                     designation=designation,
#                     branch_id=branch_id if branch_id else None
#                 )
#                 Authorization = projection.manpower
#             except employee_projection_models.EmployeeProjection.DoesNotExist:
#                 Authorization = 0

#             employee_list = employee_models.Employees.objects.filter(
#                 designation=designation,
#                 emplyment_status='running',
#                 branch_id=branch_id if branch_id else None
#             ).order_by('employee_code')

#             if not employee_list:
#                 continue

#             sub_total = employee_list.count()
#             grand_total += sub_total
#             total_gross_salary = sum(emp.gross_salary for emp in employee_list)
#             average_gross_salary = total_gross_salary / sub_total

#             employees = [{
#                 "name": emp.name_en,
#                 "designation": emp.designation.name_en,
#                 "joining_date": emp.joining_date,
#                 "gross_salary": emp.gross_salary,
#                 "over_time": emp.over_time,
#             } for emp in employee_list]

#             designation_data.append({
#                 "designation_name": designation.name_en,
#                 "authorization": Authorization,
#                 "actual": sub_total,
#                 "difference": sub_total - Authorization,
#                 "average_salary": round(average_gross_salary, 2),
#                 "employees": employees
#             })

#         if designation_data:
#             department_data.append({
#                 "department_name": department.name_en,
#                 "designations": designation_data
#             })

#     return department_data, grand_total


def central_get_department_data(departments, branch_id=None, designation_filter=None):
    department_data = []
    grand_total = 0

    for department in departments:
        if designation_filter:
            designation_list = designation_models.Designations.objects.filter(
                department=department,
                branch_id=branch_id if branch_id else department.branch.id,
                ot_type=designation_filter['ot_type'],
            ).order_by('priority')
        else:
            designation_list = designation_models.Designations.objects.filter(
                department=department,
                branch_id=branch_id if branch_id else department.branch.id
            ).order_by('priority')

        designation_data = []

        for designation in designation_list:
            try:
                projection = employee_projection_models.EmployeeProjection.objects.get(
                    designation=designation,
                    branch_id=branch_id if branch_id else None
                )
                Authorization = projection.manpower
            except employee_projection_models.EmployeeProjection.DoesNotExist:
                Authorization = 0

            employee_list = employee_models.Employees.objects.filter(
                designation=designation,
                emplyment_status='running',
                branch_id=branch_id if branch_id else None
            ).order_by('employee_code')

            if not employee_list:
                continue

            sub_total = employee_list.count()
            grand_total += sub_total
            total_gross_salary = sum(emp.gross_salary for emp in employee_list)
            average_gross_salary = total_gross_salary / sub_total

            employees = [{
                "name": emp.name_en,
                "designation": emp.designation.name_en,
                "joining_date": emp.joining_date,
                "gross_salary": emp.gross_salary,
                "over_time": emp.over_time,
            } for emp in employee_list]

            designation_data.append({
                "designation_name": designation.name_en,
                "authorization": Authorization,
                "actual": sub_total,
                "difference": sub_total - Authorization,
                "average_salary": round(average_gross_salary, 2),
                "employees": employees
            })

        if designation_data:
            department_data.append({
                "department_name": department.name_en,
                "designations": designation_data
            })

    return department_data, grand_total
