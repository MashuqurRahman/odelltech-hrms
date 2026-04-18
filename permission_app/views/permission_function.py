
from hr_app.models import designation_models
from django.core.exceptions import ObjectDoesNotExist
from permission_app.models import permission_models
from hr_app.models import employee_models


def has_permissions(request):
    permission_list = []
    designation_permission = False
    if designation_models.Designations.objects.exists():
        try:
            if employee_models.Employees.objects.filter(user=request.user).exists():
                employee=employee_models.Employees.objects.get(user=request.user)
                designation= employee.designation
                designation_permission = permission_models.DesignationPermission.objects.filter(designation=designation)
        except ObjectDoesNotExist:
            designation_permission = False
    try:
        user_permission = permission_models.UserPermissions.objects.filter(user=request.user)

    except ObjectDoesNotExist:
        user_permission = False
    if designation_permission is not False:
        for permission in designation_permission:
            permission_list.append(permission.permission)
    if user_permission is not False:
        for permission in user_permission:
            permission_list.append(permission.permission)
    
    return list(set(permission_list))