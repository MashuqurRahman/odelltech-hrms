from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .. views import user_global_function
from django.contrib import messages
from ..models import export_models,user_managaement_models
from merchant_app.models import export_request_models,buyer_info_models
from django.db.models import Q
from commercial_app.forms import commercial_export_forms
from f_nd_b_app.models import advance_payment_receiving_models,f_nd_b_export_request_models,files_models
from commercial_app.models import export_models
from django.db import IntegrityError
@login_required
def new_order_index_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        new_order_obj=files_models.BacklogBudgets.running_objects.filter(com_budget__isnull=True).order_by('-id')
        archive_order_obj=files_models.BacklogBudgets.running_objects.filter(com_budget__isnull=False).order_by('-id').distinct()
        context = {
            'user_module_list': user_module_list,
            'new_order_obj':new_order_obj,
            'archive_order_obj':archive_order_obj
        }
        return render(request, 'commercial_app/new_order/index.html', context)
    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.role == 'admin':
        new_order_obj=files_models.BacklogBudgets.running_objects.filter(com_budget__isnull=True).order_by('-id')
        archive_order_obj=files_models.BacklogBudgets.running_objects.filter(com_budget__isnull=False).order_by('-id').distinct()
        context = {
            'user_module_list': user_module_list,
            'new_order_obj':new_order_obj,
            'archive_order_obj':archive_order_obj
        }
        return render(request, 'commercial_app/new_order/index.html', context)
   
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
@login_required
def commercial_employee_align_view(request,pk):
    user_module_list = user_global_function.com_user_permission_check(request)
    budget = files_models.BacklogBudgets.running_objects.get(id=pk)
    employee_list=export_models.BudgetAlignCommercialUser.objects.filter(budget=budget)
    if request.method == "POST":
        form = commercial_export_forms.BudgetAlignComUserForm(request.POST)
        if form.is_valid():
            employees = form.cleaned_data['commercial_employee']
            try:
                for emp in employees:
                    export_models.BudgetAlignCommercialUser.objects.get_or_create(
                        budget=budget,
                        commercial_employee=emp
                    )
                messages.success(request, '✅ Success: Employee aligned to budget!')
                return redirect("new_order_list")
            except IntegrityError:
                messages.error(request, '⚠️ This employee is already aligned with this budget.')
                return redirect("new_order_list")
    else:
        form = commercial_export_forms.BudgetAlignComUserForm()
    context = {
        'user_module_list': user_module_list,
        'form':form,
        'employee_list':employee_list,
    }
    return render(request, 'commercial_app/new_order/employee_align.html', context)


@login_required
def delete_budget_align_employee(request, pk):
    obj = get_object_or_404(export_models.BudgetAlignCommercialUser, pk=pk)
    obj.delete()
    messages.success(request, f"Employee alignment removed successfully.")
    return redirect("new_order_list")  # change this to your redirect page
