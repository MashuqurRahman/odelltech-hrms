from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import files_models
from ..forms import file_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
# from ..views import global_function
from permission_app.views.permission_function import has_permissions
from hr_app.models import department_models
from accounts_app.models import organization_models,f_nd_b_user_models
from datetime import datetime 
from merchant_app.models import budget_models,style_models,procurement_models,purchase_order_models

@login_required

def sale_purchase_order_load_views(request):
    style_id = request.GET.getlist('style[]')
    purchase_orders = purchase_order_models.PurchaseOrders.objects.filter(style__id__in=list(style_id))
    for item in purchase_orders:
        print(f'po number {item} style {item.style}')
    
    return render(request, 'merchant_app/budget/purchase_order_load.html', {'purchase_orders': purchase_orders})


@login_required
def file_load(request):
    file_id = request.GET.get('file')
    file_list = files_models.FileBudgets.objects.filter(file__id=file_id)
    return render(request, 'f_nd_b_app/sale_contract/load_file.html', {'file_list': file_list})


@login_required
def sales_contract_file_load(request):
    file_id = request.GET.get('file')
    file_list = files_models.Files.objects.filter(branch=file_id)
    return render(request, 'f_nd_b_app/sale_contract/file_load_sale.html', {'file_list': file_list})

@login_required
def file_budget_load(request):
    file_id = request.GET.get('file')
    print('file_id',file_id)
    file_obj=files_models.Files.objects.get(id=file_id)
    file_list = files_models.FileBudgets.objects.filter(file__id=file_obj.id).values_list('budget_id',flat=True)
    print('file_list',file_list)
    budget_obj=budget_models.Budgets.objects.filter(budget_name__id__in=list(file_list)).values_list('style_id',flat=True)
    print('print',budget_obj)
    style_list=style_models.Styles.objects.filter(id__in=list(budget_obj))
    return render(request, 'f_nd_b_app/sale_contract/load_style.html', {'style_list': style_list})
