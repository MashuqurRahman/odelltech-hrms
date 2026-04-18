from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..forms import back_to_back_forms,f_nd_b_report_forms
from ..models import files_models,back_to_back_models,dummy_sales_contract_models
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponseRedirect
# from ..views import global_function
from permission_app.views.permission_function import has_permissions
from hr_app.models import department_models
from accounts_app.models import organization_models,f_nd_b_user_models
from datetime import datetime 
from merchant_app.models import budget_models,style_models,procurement_models,purchase_order_models,supplier_models,fabric_models, merchant_team_user_models, btb_opening_request_models
from django.db.models import Sum,F
from itertools import groupby
@login_required
def f_nd_b_dashboard_index(request):
    budget_list=budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True)
    # print('budget_list',budget_list)
    btb_request_list=procurement_models.Bookings.objects.filter(is_submitted_to_account=True,btb_booking__isnull=True)
    context={
        'total_budget':len(budget_list),
        'btb_request_list':len(btb_request_list)
    }
    return render(request, 'f_nd_b_app/dashboard/dashboard.html',context)


def dashboard_budget_index(request):
    budgets=budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True)
    budget_list = [] 
    for budget in budgets:
        temp = []
        file_object = None
        po_list = budget_models.BudgetPOS.objects.filter(budget_name__id = budget.id)
        po_string = ""
        style_string = ''
        style_list = budget_models.Budgets.objects.filter(budget_name=budget)
        
        for style in style_list:
            style_string += style.style.style_number + ", "
        
        for po in po_list:
            po_string += po.purchase_order.purchase_order_number + ", "        

        po_string = po_string[:len(po_string) - 2]
        style_string = style_string[:len(style_string) - 2]
        if budget.team:
            team = budget.team.team
        else:
            team=None
        temp.append(budget)
        temp.append(po_string)
        temp.append(style_string)
        temp.append(team)
        temp.append(budget.finance_company)
        temp.append(budget)
        temp.append(file_object)
        budget_list.append(temp)
        
    context = {
        'budgets_list': budget_list,
    }
    return render(request, 'f_nd_b_app/dashboard/budget_index.html',context)

@login_required
def dashboard_btb_payment_request_index(request):
    object_list = btb_opening_request_models.BtbPaymentRequests.objects.filter(btb_payment_req__isnull=True, f_nd_b_submission='submitted').order_by('-id')
    page = request.GET.get('page', 1)
    paginator = Paginator(object_list, 100)
    try:
        objects = paginator.page(page)
    except PageNotAnInteger:
        objects = paginator.page(1)
    except EmptyPage:
        objects = paginator.page(paginator.num_pages)

    context = {
        'object_list': objects
    }

    return render(request, 'f_nd_b_app/dashboard_btb_payment_request/payment_request_index.html', context)


@login_required
def dashboard_btb_opening_request_index(request):
    object_list = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True).order_by('-id')
    page = request.GET.get('page', 1)
    paginator = Paginator(object_list, 100)
    try:
        object = paginator.page(page)
    except PageNotAnInteger:
        object = paginator.page(1)
    except EmptyPage:
        object = paginator.page(paginator.num_pages)
    
    context = {
        'object_list': object
    }

    return render(request, 'f_nd_b_app/dashboard_btb_payment_request/btb_opening_request_index.html', context)

@login_required
def dashboard_pi_upload_index_view(request):
   
    total_submitted_pi = files_models.BacklogPI.objects.filter(f_nd_b_submission='submitted',btb_lc_file_old_pi__isnull=True)

    if request.method=="POST":
       btb_opening_pis=request.POST.getlist('btb_opening_pis')
       print(btb_opening_pis)
       btb_opening_pis = ",".join(btb_opening_pis)
       return redirect('forward_btb_lc_create',btb_opening_pis)



    page = request.GET.get('page', 1)
    paginator = Paginator(total_submitted_pi, 100)
    try:
        object = paginator.page(page)
    except PageNotAnInteger:
        object = paginator.page(1)
    except EmptyPage:
        object = paginator.page(paginator.num_pages)
    
    context = {
        'object_list': object
    }
    return render(request, 'f_nd_b_app/dashboard_btb_payment_request/pi_upload_index.html', context)

# Search
def ajax_btb_opening_request_search(request):
    search_value = request.GET.get('search_value')
    print("search_value", search_value)
    object_list = (
        btb_opening_request_models.BtbOpeningRequests.objects.filter(
            pi_value__icontains=search_value, 
            Lcs_opening_request__isnull=True
        )|
        btb_opening_request_models.BtbOpeningRequests.objects.filter(
            supplier__supplier_name__icontains=search_value,
            Lcs_opening_request__isnull=True
        )|
        btb_opening_request_models.BtbOpeningRequests.objects.filter(
            pi__pi_no__icontains=search_value, 
            Lcs_opening_request__isnull=True
        )|
        btb_opening_request_models.BtbOpeningRequests.objects.filter(
            btb_value__icontains=search_value, 
            Lcs_opening_request__isnull=True
        )|
        btb_opening_request_models.BtbOpeningRequests.objects.filter(
            supplier_type__icontains=search_value, 
            Lcs_opening_request__isnull=True
        )|
        btb_opening_request_models.BtbOpeningRequests.objects.filter(
            tenor__days_need__icontains=search_value, 
            Lcs_opening_request__isnull=True
        )|
        btb_opening_request_models.BtbOpeningRequests.objects.filter(
            sales_contract__sales_contract_no__icontains=search_value, 
            Lcs_opening_request__isnull=True
        )
    )
    print('data', object_list)
    return render(request, 'f_nd_b_app/dashboard_btb_payment_request/ajax_btb_opening_request_search.html', {'object_list': object_list})

def ajax_btb_payment_request_search(request):
    search_value = request.GET.get('search_value')
    print("search_value", search_value)
    object_list = (
            btb_opening_request_models.BtbPaymentRequests.objects.filter(pi__supplier__supplier_name__icontains=search_value) | 
            btb_opening_request_models.BtbPaymentRequests.objects.filter(pi__pi_no__icontains=search_value)|
            btb_opening_request_models.BtbPaymentRequests.objects.filter(pi__pi_no__icontains=search_value)
        )
    print('data', object_list)
    return render(request, 'f_nd_b_app/dashboard_btb_payment_request/ajax_btb_payment_request_search.html', {'object_list': object_list})

def ajax_pi_upload_index_search(request):
    search_item = request.GET.get('search_value')
    if search_item == "Submitted":
        search_item = "submitted"
    print("search_value", search_item)
    object_list = (
        files_models.BacklogPI.objects.filter(pi_no__icontains=search_item, f_nd_b_submission='submitted', btb_lc_file_old_pi__isnull=True)|
        files_models.BacklogPI.objects.filter(supplier__supplier_name__icontains=search_item, f_nd_b_submission='submitted', btb_lc_file_old_pi__isnull=True)|
        files_models.BacklogPI.objects.filter(budget__name__icontains=search_item, f_nd_b_submission='submitted', btb_lc_file_old_pi__isnull=True)|
        files_models.BacklogPI.objects.filter(parent_file__name__icontains=search_item, f_nd_b_submission='submitted', btb_lc_file_old_pi__isnull=True)|
        files_models.BacklogPI.objects.filter(f_nd_b_submission=search_item, btb_lc_file_old_pi__isnull=True)
        )
    print('data', object_list)
    return render(request, 'f_nd_b_app/dashboard_btb_payment_request/ajax_pi_upload_search.html', {'object_list': object_list})