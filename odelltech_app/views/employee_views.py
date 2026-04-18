from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models

@login_required
def employee_list_view(request):
    employee_list = employee_models.Employees.objects.filter(branch_id=18)
    context = {
        'employee_list': employee_list
    }
    return render(request, 'odelltech_app/id_card/employee.html', context)

@login_required
def employee_id_card_view(request, pk):
    get_id = employee_models.Employees.objects.get(id=pk)
    context = {
        'employee': get_id
    }
    return render(request, 'odelltech_app/id_card/id_card.html', context)