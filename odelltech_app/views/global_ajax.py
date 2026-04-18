from django.shortcuts import redirect, render, get_object_or_404
from django.core.paginator import Page, PageNotAnInteger, Paginator, EmptyPage
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import date, timedelta
from odelltech_app.models import development_planning_models, accounts_models
from odelltech_app.forms import development_planning_forms

def load_submodules_from__modules(request):
    module_id = request.GET.get('moduleID')
    sub_modules = development_planning_models.SubModule.objects.filter(module__id=module_id)
    context = {
        'sub_modules' : sub_modules
    }

    return render(request, 'odelltech_app/global_ajax/load_submodule_from_module.html', context)

def load_submodules_from__modules_except_brs_is_done(request):
    module_id = request.GET.get('moduleID')
    sub_modules = development_planning_models.SubModule.objects.filter(module__id=module_id,BRS_SubModule__isnull=True)
    context = {
        'sub_modules' : sub_modules
    }

    return render(request, 'odelltech_app/global_ajax/load_submodule_from_module.html', context)


def load_budget_date_and_month_wise(request):
    month = request.GET.get('month')
    year = request.GET.get('year')

    if request.user.is_superuser:
        obj_list = accounts_models.ExpenseBudget.objects.filter(month=month, year=year)
    else:
        obj_list = accounts_models.ExpenseBudget.objects.filter(month=month, year=year, created_by__username=request.user)

    context = {
        'obj_list': obj_list
    }
    return render(request, 'odelltech_app/global_ajax/load_expense_budget.html', context)