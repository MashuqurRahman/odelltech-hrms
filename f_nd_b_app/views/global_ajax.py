
from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import files_models,f_nb_b_teams_models,back_to_back_models
from ..forms import file_forms, pi_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count, Sum
from collections import defaultdict
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
# from ..views import global_function
from permission_app.views.permission_function import has_permissions
from hr_app.models import department_models
from accounts_app.models import organization_models,f_nd_b_user_models
from datetime import datetime 
from merchant_app.models import budget_models,btb_opening_request_models,purchase_order_models
from merchant_app.forms import pi_upload_forms
from django.db import transaction
from django.http import JsonResponse
from django.conf import settings
from accounts_app.models import f_nd_b_user_models
from merchant_app.models import sales_contract_models
from ..forms import back_to_back_forms
from django.forms import modelformset_factory
from merchant_app.models import btb_opening_request_models
from django.forms import formset_factory, Form, ModelChoiceField, DecimalField
from django import forms
from ..views import global_functions
@login_required
def ajax_team_load_from_department(request):
    department_id= request.GET.get('deptId')
    teams = f_nb_b_teams_models.F_nb_B_Teams.objects.filter(department__id=department_id)
    return render(request, 'f_nd_b_app/ajax/team_load_from_dept.html', {'teams': teams })

@login_required
def ajax_budget_load_from_file(request):
    file_id = request.GET.get('fileID')
    budgets = files_models.FileBudgets.objects.filter(file__id=file_id)
    return render(request, 'f_nd_b_app/ajax/budget_load_form_file.html', {'budgets': budgets })
@login_required
def ajax_main_budget_load_from_file(request):
    file_id = request.GET.get('fileID')
    print('file_id',file_id)
    budgets_id = files_models.FileBudgets.objects.filter(file__id=file_id).values_list('budget',flat=True)
    budgets=budget_models.BudgetNames.objects.filter(id__in=list(budgets_id)).order_by('-id')
    print('budgets',budgets)
    return render(request, 'f_nd_b_app/ajax/budget_load_form_file.html', {'budgets': budgets })
@login_required
def ajax_revision_budget_load_from_file(request):
    file_id = request.GET.get('fileID')
    budgets_id = files_models.FileBudgets.objects.filter(file__id=file_id).values_list('budget',flat=True)
    budgets=budget_models.BudgetNames.objects.filter(id__in=list(budgets_id),management_budget_submit_status="Approved",file_backlog_budget_merchant__isnull=False,unlock_status=True).order_by('-id')
    return render(request, 'f_nd_b_app/ajax/budget_load_form_file.html', {'budgets': budgets })

@login_required
def ajax_salescontract_load_from_file_budget(request):
    file_id = request.GET.get('fileBudgetId')
    budget = files_models.FileBudgets.objects.get(id=file_id).budget
    sales_contracts = sales_contract_models.SalesContractBudgets.objects.filter(budget=budget)
    print("Sales", sales_contracts)
    return render(request, 'f_nd_b_app/ajax/sales_contracts_load_form_file_budget.html', {'sales_contracts': sales_contracts })


@login_required
def bank_branch_load(request):
    bank_id = request.GET.get('bank')
    bank_list = organization_models.BankBranches.objects.filter(bank__id=bank_id)
    return render(request, 'accounts_app/bank/branch/load_bank_branch.html', {'bank_list': bank_list})

@login_required
def ajax_budget_from_projected_beneficiary_company_load(request):
    benificiary_id = request.GET.get('benificiaryID')
    print("beneficiary id", benificiary_id)
    budget_list=budget_models.BudgetNames.objects.filter(finance_company__id=benificiary_id,management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True)
    return render(request, 'f_nd_b_app/ajax/ajax_budget_from_projected_beneficiary_company.html',{'budget_list':budget_list})

@login_required
def ajax_opening_request_load_from_btb_lc_supplier(request):
    btb_lc_id = request.GET.get('btbID')
    btb_lc = back_to_back_models.BTBLCs.objects.get(id=btb_lc_id)
    supplier = btb_lc.supplier

    if request.user.is_superuser==True:
        all_opening_request = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True,pi__supplier=supplier)
        opening_request_ids = [obj.id for obj in all_opening_request if obj.file_name != 'No file' ]
        btb_opening_requests = btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=opening_request_ids)

    else:

        try:
            user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            if user_obj.user_type == 'dept_admin':
                all_opening_request = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True,pi__supplier=supplier)
                opening_request_ids = [obj.id for obj in all_opening_request if obj.file_name != 'No file' and obj.file_name.department == user_obj.department]
                btb_opening_requests = btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=opening_request_ids)

            else:
                btb_opening_requests=[]
        except:
            btb_opening_requests=[]
        
    
       

    
    return render(request, 'f_nd_b_app/ajax/ajax_opening_request_load_from_btb_lc_supplier.html',{'btb_opening_requests':btb_opening_requests})

@login_required
def load_sales_contract_from_file(request):
    fileID=request.GET.get('fileID')
    sales_contracts=files_models.FilesSalesContracts.objects.filter(file__id=fileID)
    return render(request, 'f_nd_b_app/ajax/load_sales_contract_from_file.html',{'sales_contracts':sales_contracts})

# MDR sales contract load

@login_required
def load_mdr_sales_contract_from_budget(request):
    budgetId = request.GET.get('budgetId')
    mdr_sales_contracts = sales_contract_models.SalesContractBudgets.objects.filter(budget__id=budgetId)
   
    return render(request, 'f_nd_b_app/ajax/load_mdr_sales_contract.html', {'mdr_sales_contracts': mdr_sales_contracts})

@login_required
def ajax_lc_opened_request_form_load(request):
    supplier_id=request.GET.get('supplierID')
    parent_file_id = request.GET.get('parentFileID')
    finance_file_id = request.GET.getlist('financeFileID[]')
    print('finance_file_id',finance_file_id)
    LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=5)
    lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
    parent_budget_queryset=files_models.FileBudgets.objects.filter(file__id=parent_file_id)
    finance_budget_queryset=files_models.FileBudgets.objects.filter(file__id__in=finance_file_id)
    old_parent_order_queryset=files_models.BacklogBudgets.objects.filter(file__id=parent_file_id)
    old_finance_order_queryset=files_models.BacklogBudgets.objects.filter(file__id__in=finance_file_id)
    pi_requests=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=supplier_id,Lcs_opening_request__isnull=True)
    parent_file_pi_list=[]
    for pi_request in pi_requests:
        if pi_request.file_name != 'No file':
            if pi_request.file_name.id == int(parent_file_id):
                parent_file_pi_list.append(pi_request.id)
    pi_request_obj=btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=parent_file_pi_list)
    old_pi_obj=files_models.BacklogPI.objects.filter(parent_file__id__in=finance_file_id,btb_lc_file_old_pi__isnull=True,supplier__id=supplier_id, f_nd_b_submission='submitted')

    for form in lc_opened_request_formset:
        form.fields['new_parent_budget'].queryset = parent_budget_queryset
        form.fields['new_finance_budget'].queryset = finance_budget_queryset
        form.fields['request'].queryset=pi_request_obj
        form.fields['old_request'].queryset=old_pi_obj
        form.fields['old_parent_budget'].queryset=old_parent_order_queryset
        form.fields['old_finance_budget'].queryset=old_parent_order_queryset
    context = {
        'LC_OpenedRequestFormset':lc_opened_request_formset,
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_lc/lc_openedrequest_form_load.html', context)
@login_required
def ajax_lc_opened_request_update_form_load(request):
    supplier_id=request.GET.get('supplierID')
    parent_file_id = request.GET.get('parentFileID')
    finance_file_id = request.GET.get('financeFileID')
    LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=5)
    lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
    parent_budget_queryset=files_models.FileBudgets.objects.filter(file__id=parent_file_id)
    finance_budget_queryset=files_models.FileBudgets.objects.filter(file__id=finance_file_id)
    old_parent_order_queryset=files_models.BacklogBudgets.objects.filter(file__id=parent_file_id)
    old_finance_order_queryset=files_models.BacklogBudgets.objects.filter(file__id=finance_file_id)
    pi_requests=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=supplier_id,Lcs_opening_request__isnull=True)
    parent_file_pi_list=[]
    for pi_request in pi_requests:
        if pi_request.file_name != 'No file':
            if pi_request.file_name.id == int(parent_file_id):
                parent_file_pi_list.append(pi_request.id)
    pi_request_obj=btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=parent_file_pi_list)
    old_pi_obj=files_models.BacklogPI.objects.filter(btb_lc_file_old_pi__isnull=True,supplier__id=supplier_id)

    for form in lc_opened_request_formset:
        form.fields['new_parent_budget'].queryset = parent_budget_queryset
        form.fields['new_finance_budget'].queryset = finance_budget_queryset
        form.fields['request'].queryset=pi_request_obj
        form.fields['old_request'].queryset=old_pi_obj
        form.fields['old_parent_budget'].queryset=old_parent_order_queryset
        form.fields['old_finance_budget'].queryset=old_parent_order_queryset
    context = {
        'LC_OpenedRequestFormset':lc_opened_request_formset,
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_lc/lc_openedrequest_form_load.html', context)
@login_required
def ajax_lc_amendment_request_form_load(request):
    btb_lc_id=request.GET.get('btb_lcID')
    
    btb_lc_obj=back_to_back_models.BTBLCs.objects.get(id=int(btb_lc_id))
    if btb_lc_obj:
        parent_file_id = btb_lc_obj.parent_file.id
        finance_file_id = btb_lc_obj.finance_file.id
        supplier_id=btb_lc_obj.supplier.id

    LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=5)
    lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
    parent_budget_queryset=files_models.FileBudgets.objects.all()
    finance_budget_queryset=files_models.FileBudgets.objects.all()
    old_parent_order_queryset=files_models.BacklogBudgets.objects.all()
    old_finance_order_queryset=files_models.BacklogBudgets.objects.all()
    pi_requests=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=supplier_id)
    parent_file_pi_list=[]
    for pi_request in pi_requests:
        if pi_request.file_name != 'No file':
            # if pi_request.file_name.id== int(parent_file_id) or  pi_request.file_name.id== int(finance_file_id):
                parent_file_pi_list.append(pi_request.id)
    pi_request_obj=btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=parent_file_pi_list)
    old_pi_obj=files_models.BacklogPI.objects.filter(btb_lc_file_old_pi__isnull=True,supplier__id=supplier_id)
    for form in lc_opened_request_formset:
        form.fields['new_parent_budget'].queryset = parent_budget_queryset
        form.fields['new_finance_budget'].queryset = finance_budget_queryset
        form.fields['request'].queryset=pi_request_obj
        form.fields['old_request'].queryset=old_pi_obj
        form.fields['old_parent_budget'].queryset=old_parent_order_queryset
        form.fields['old_finance_budget'].queryset=old_finance_order_queryset


    context = {
        'LC_OpenedRequestFormset':lc_opened_request_formset,
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_lc/lc_openedrequest_form_load.html', context)

# Backlog Budget Costing
@login_required
def ajax_order_load_from_parent_file(request):
    parent_file_id = request.GET.get('parent_file_id')
    obj_list = files_models.BacklogBudgets.objects.filter(file=parent_file_id)

    return render(request, 'f_nd_b_app/ajax/load_parent_file_to_order_no.html', {'obj_list': obj_list})
@login_required
def ajax_order_load_file(request):
    file_id = request.GET.getlist('file_id')
    print('file_id',file_id)
    obj_list = files_models.BacklogBudgets.objects.filter(file__id__in=file_id)
    return render(request, 'f_nd_b_app/ajax/com_ajax_load_order.html', {'obj_list': obj_list})

   

# @login_required
# def ajax_order_load_to_costing(request):
#     order_no = request.GET.get('order_no')
#     obj_list = files_models.BacklogBudgetCosting.objects.filter(order_no=order_no)
#     print("obj_list", obj_list)
#     return render(request, 'f_nd_b_app/ajax/load_order_no.html', {'obj_list': obj_list})

# Backlog PI
@login_required
def ajax_backlog_budget_costing_load_from_parent_order(request):
    parent_order_id = request.GET.get('parent_order_id')
    obj_list = files_models.BacklogBudgetCosting.objects.filter(order_no=parent_order_id)
    print("backlog_budget", obj_list)
    return render(request, 'f_nd_b_app/ajax/load_backlog_budget_costing.html', {'obj_list': obj_list})



@login_required
def ajax_pi_form_load(request):
    material_order = {
        'fabrics': 0,
        'accessories': 1,
        'wash': 2,
        'embroidery': 3,
        'print': 4,
        'material_test': 5,
    }

    budget_id = request.GET.getlist('BudgetID')
  
    BacklogPOFormFormset = modelformset_factory(budget_models.BudgetPOS, form=pi_upload_forms.BacklogPOForm,extra=0)
    BacklogPOFormSet_formset = BacklogPOFormFormset(queryset=budget_models.BudgetPOS.objects.filter(budget_name__id__in=budget_id ).order_by('purchase_order__style'),prefix='po_formset')

    PIMaterialMaFormset = modelformset_factory(files_models.BacklogBudgetCosting, form=pi_forms.BacklogBudgetCostingPIForm,extra=0)
    budget_costings = files_models.BacklogBudgetCosting.objects.filter(budget__id__in=budget_id )

    pi_material_formset =PIMaterialMaFormset(queryset= budget_costings,prefix='material_formset')
    pi_material_formset.forms.sort(key=lambda form: material_order.get(form.instance.material_type, 6))

   
    
    context = {
        'LC_OpenedRequestFormset':BacklogPOFormSet_formset,
        'pi_material_formset':pi_material_formset
    }
    return render(request, 'merchant_app/pi/form_load.html', context)
@login_required
def ajax_pi_old_form_load(request):
    material_order = {
        'fabrics': 0,
        'accessories': 1,
        'wash': 2,
        'embroidery': 3,
        'print': 4,
        'material_test': 5,
    }

    order_no_id = request.GET.get('parent_order_id')    
    PIMaterialMaFormset = modelformset_factory(files_models.BacklogBudgetCosting, form=pi_forms.OldBacklogBudgetCostingPIForm,extra=0)
    budget_costings = files_models.BacklogBudgetCosting.objects.filter(order_no=order_no_id ).order_by('material_type')

    pi_material_formset =PIMaterialMaFormset(queryset= budget_costings,prefix='material_formset')
    pi_material_formset.forms.sort(key=lambda form: material_order.get(form.instance.material_type, 6))
    
    context = {
        'pi_material_formset':pi_material_formset
    }
    return render(request, 'merchant_app/pi/old_pi_form.html', context)


@login_required
def load_costing_report_from_order_no(request):
    order_no_id = request.GET.get('order_no_id')  
    order = files_models.BacklogBudgets.objects.get(id=order_no_id)
    costing_queryset = files_models.BacklogBudgetCosting.objects.filter(order_no=order_no_id)
    grouped_data = defaultdict(list)
    group_totals = defaultdict(lambda: {'costing_total': 0, 'pi_total': 0, 'balance_total': 0})

    grand_total_costing = 0
    grand_pi_value = 0
    grand_balance = 0  

    for costing in costing_queryset:
        pi_obj=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing).values_list('pi',flat=True).distinct()
        pi_qs = files_models.BacklogPI.objects.filter(id__in=list(pi_obj))
        pi_obj_qs=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing)
        pi_total = sum(pi.pi_value for pi in pi_obj_qs)

        balance = costing.costing_value - pi_total
        material_type = costing.material_type

        grouped_data[material_type].append({
            'costing': costing,
            'pi_value': pi_total,
            'balance': balance,
        })

        group_totals[material_type]['costing_total'] += costing.costing_value
        group_totals[material_type]['pi_total'] += pi_total
        group_totals[material_type]['balance_total'] += balance

        grand_total_costing += costing.costing_value
        grand_pi_value += pi_total
        grand_balance += balance
    grand_total_actual_btb=back_to_back_models.LCOpenedRequests.objects.filter(old_finance_budget=order_no_id).aggregate(total_value=Sum('value'))['total_value'] or 0
    total_cash_payment_obj=files_models.BacklogPI.objects.filter(order_no=order_no_id,cash_payment_old_pi__isnull=False,payment_type='cash',)
    grand_total_cash_payment=0
    for cash_payment in total_cash_payment_obj:
        grand_total_cash_payment+=cash_payment.pi_value
    actual_balance=grand_total_costing-(grand_total_actual_btb+grand_total_cash_payment)

    finance_order_details = global_functions.individual_order_report_function(order.file.id,order.id)
    finance_lending_details = global_functions.order_that_lend_to_other_orders(order.id)

    context = {
        'grouped_data': dict(grouped_data),
        'group_totals': dict(group_totals),
        'grand_total_costing': grand_total_costing,
        'grand_pi_value': grand_pi_value,
        'grand_balance': grand_balance,
        'actual_balance':actual_balance,
        'costing_queryset': costing_queryset,
        'finance_order_gmt_qty':finance_order_details ['gmt_qty'],
        'finance_total_budget_value':finance_order_details ['total_budget_value'],
        # 'used_costing_ids': used_costing_ids
    }
    return render(request, 'f_nd_b_app/back_log_pi/load_report.html', context)



@login_required
def ajax_file_budget_forward_create_form_load(request):
    file_id = request.GET.get('file_id')
    budget_id = request.GET.get('budget_id')
    print('budget_id',budget_id)
    # MDR contracts IDs based on selected budget
    mdr_sales_obj_ids = sales_contract_models.SalesContractBudgets.objects.filter(
        budget=int(budget_id)
    ).values_list('sales_contract', flat=True)
    print('mdr_sales_obj_ids',mdr_sales_obj_ids)
    # ModelFormSet definition
    CombinedSalesContractsFormSet = modelformset_factory(
        files_models.MDRSalesContracts,
        form=file_forms.CombinedSalesContractsForm,
        extra=1,
        can_delete=True,
        validate_min=True,
    )

    # Instantiate formset with file_id and mdr_sales_obj_ids
    formset = CombinedSalesContractsFormSet(
        queryset=files_models.MDRSalesContracts.objects.none(),
        form_kwargs={
            'file_id': file_id,
            'mdr_sales_obj': list(mdr_sales_obj_ids)
        },
        prefix='formset'
    )

    context = {
        'formset': formset,
    }
    return render(request, 'f_nd_b_app/file_budget/load_file_budget_forward_form.html', context)




from django.template.loader import render_to_string
from django.http import JsonResponse
def salesContractmdrSalesContract(request):
    sales_contract_id = request.GET.get('sales_contract_id')
    mdr_contract_id = request.GET.get('mdr_contract_id')

    sales_obj = None
    mdr_sales_obj = None
    sales_queryset = []
    mdr_sales_queryset = []
    total_sales_contract_value = 0
    total_mdr_contract_value = 0
    mdr_sales_document_queryset=[]
    if sales_contract_id:
        try:
            sales_obj = files_models.FilesSalesContracts.objects.get(id=sales_contract_id)
        except files_models.FilesSalesContracts.DoesNotExist:
            sales_obj = None
        sales_queryset = files_models.MDRSalesContracts.objects.filter(sales_contract=sales_contract_id)
        total_sales_contract_value = sum(item.replaced_value for item in sales_queryset)

    if mdr_contract_id:
        try:
            mdr_sales_obj = sales_contract_models.BuyerSalesContracts.objects.get(id=mdr_contract_id)
        except sales_contract_models.BuyerSalesContracts.DoesNotExist:
            mdr_sales_obj = None
        mdr_sales_document_queryset = sales_contract_models.SalesContractDocuments.objects.filter(sales_contract=mdr_contract_id)
        mdr_sales_queryset = files_models.MDRSalesContracts.objects.filter(mdr_sales_contract=mdr_contract_id)
        total_mdr_contract_value = sum(item.replaced_value for item in mdr_sales_queryset)

    context = {
        'sales_contract_id': sales_contract_id,
        'mdr_contract_id': mdr_contract_id,
        'sales_obj': sales_obj,
        'mdr_sales_obj': mdr_sales_obj,
        'sales_queryset': sales_queryset,
        'mdr_sales_queryset': mdr_sales_queryset,
        'mdr_sales_document_queryset':mdr_sales_document_queryset,
        'sales_contract_value': total_sales_contract_value,
        'total_mdr_contract_value': total_mdr_contract_value,
        'sales_contract_balance': (
        sales_obj.revised_value['sc_value'] - total_sales_contract_value
        if sales_obj and sales_obj.revised_value else 0
            ),
        'mdr_sales_contract_balance': (
            mdr_sales_obj.total_value - total_mdr_contract_value
            if mdr_sales_obj and mdr_sales_obj.total_value else 0
        ),
    }

    html = render_to_string('f_nd_b_app/file_budget/contract_detail_modal_content.html', context)
    return JsonResponse({'html': html})

# SHOW BTB DETAILS CLICK BUTTON
@login_required
def ajax_load_btb_lc_details_button(request):
    btb_lc_id = request.GET.get('btb_lcID')
    return render(request, 'f_nd_b_app/ajax/load_btb_lc_info.html', {'btb_lc_id': btb_lc_id})

@login_required
def ajax_load_sales_contract_form_file(request):
    parent_file_id = request.GET.get('parent_file_id')
    obj_list = files_models.FilesSalesContracts.objects.filter(file_id=parent_file_id)
    print(obj_list)
    return render(request, 'f_nd_b_app/ajax/load_sales_contract.html', {'obj_list': obj_list})


from django.db.models import Sum, F, Case, When, DecimalField
from collections import defaultdict

def calculate_lc_values(file):
    qs = back_to_back_models.BTBLCs.objects.filter(parent_file=file)

    # Annotate each BTB LC with its total LC value directly in SQL
    qs = qs.annotate(
        total_lc_value_db=Sum('lcOpenedRequest_btb_lc__value', output_field=DecimalField())
    )

    # Compute grand totals using one aggregation pass
    total_lc_value_sum = qs.aggregate(
        total=Sum('total_lc_value_db')
    )['total'] or 0

    # Compute local (office) LCs in one more pass
    total_lc_value_local_sum = qs.filter(finance_file=file, lc_type='office').aggregate(
        total=Sum('total_lc_value_db')
    )['total'] or 0

    return float(total_lc_value_sum), float(total_lc_value_local_sum)


def calculate_btb_allowed_values(file):
    """Calculate allowed BTB LC value split into fabric and accessories."""
    file_btb_lc_allowed_value = (
        (((file.value) - ((file.value / 100) * 2)) / 100) * file.allowed_btb_lc_percent
    )
    fabric_lc_value = (file_btb_lc_allowed_value / 100) * 70
    acc_lc_value = (file_btb_lc_allowed_value / 100) * 30
    return file_btb_lc_allowed_value, fabric_lc_value, acc_lc_value




from collections import defaultdict
from django.db.models import Q, Prefetch

def calculate_order_wise_data(file):
    """Optimized version when both pi_value and costing_value are @property."""
    totals = defaultdict(float)

    # === 1️⃣ Prefetch all required data in bulk ===
    orders = list(
        files_models.BacklogBudgets.objects.filter(file=file)
        .only('id', 'order_no', 'file')
    )

    # --- Prefetch all PIs (single query) ---
    pi_qs = (
        files_models.BacklogPI.objects.filter(
            file=file,
            cash_payment_old_pi__isnull=False,
            payment_type='cash',
        )
        .select_related('order_no')
    )
    pi_list = list(pi_qs)  # Evaluate once

    # --- Prefetch all LC requests (single query) ---
    lc_requests = list(
        back_to_back_models.LCOpenedRequests.objects.filter(
            old_finance_budget__in=orders
        ).select_related(
            'old_request__parent_order',
            'old_parent_budget__file',
            'btb_lc',
            'old_finance_budget__file'
        )
    )

    # --- Prefetch all Costings (single query) ---
    costing_qs = files_models.BacklogBudgetCosting.objects.filter(
        order_no__in=orders
    ).select_related('order_no')
    costing_list = list(costing_qs)

    # === 2️⃣ Compute grand totals and group data ===
    totals['grand_total_cash_payment'] = sum(pi.pi_value for pi in pi_list)

    order_cash_map = defaultdict(float)
    for pi in pi_list:
        if pi.order_no_id:
            order_cash_map[pi.order_no_id] += pi.pi_value

    order_costing_map = defaultdict(float)
    for c in costing_list:
        if c.order_no_id:
            order_costing_map[c.order_no_id] += c.costing_value

    order_lc_map = defaultdict(lambda: {
        'self_costing': 0,
        'lend_same_file': 0,
        'lend_other_file': 0,
        'fabric_financed': 0,
        'acc_financed': 0,
    })

    for req in lc_requests:
        order = req.old_finance_budget
        if not order:
            continue

        parent_order = getattr(req.old_request, 'parent_order', None)
        parent_file = getattr(req.old_parent_budget, 'file', None)
        order_file = order.file

        if parent_order == order:
            order_lc_map[order.id]['self_costing'] += req.value
        elif parent_file == order_file:
            order_lc_map[order.id]['lend_same_file'] += req.value
        else:
            order_lc_map[order.id]['lend_other_file'] += req.value

        if req.btb_lc:
            if req.btb_lc.goods_type == 'fabric':
                order_lc_map[order.id]['fabric_financed'] += req.value
            else:
                order_lc_map[order.id]['acc_financed'] += req.value

    # === 3️⃣ Compute final totals ===
    for order in orders:
        lc_data = order_lc_map[order.id]
        self_cost = lc_data['self_costing']
        lend_same = lc_data['lend_same_file']
        lend_other = lc_data['lend_other_file']
        fabric_fin = lc_data['fabric_financed']
        acc_fin = lc_data['acc_financed']

        total_cost = order_costing_map.get(order.id, 0)
        order_cash = order_cash_map.get(order.id, 0)

        balance = total_cost - (self_cost + lend_same + lend_other + order_cash)

        totals['grand_order_wise_self_costing_value'] += self_cost
        totals['grand_lend_to_other_order_same'] += lend_same
        totals['grand_lend_to_other_file'] += lend_other
        totals['grand_order_wise_btb_financed_fabric'] += fabric_fin
        totals['grand_order_wise_btb_financed_acc'] += acc_fin
        totals['grand_total_balance'] += balance

    return totals

from django.db.models import Sum

def calculate_order_summary(file):
    # Prefetch all related data upfront to avoid N+1 queries
    orders = (
        files_models.BacklogBudgets.objects
        .filter(file=file)
        .order_by('order_no')
        .prefetch_related(
            'backlogBudgetCosting_order_no__backlog_pi_budget_costing_breakdown',  
            'budget_extra_info_order'
        )
    )

    summary_list = []

    grand_totals = {
        'grand_total_sc_value': 0,
        'grand_total_cm': 0,
        'grand_gmt_gty': 0,
        'grand_total_commercial_other_cost': 0,
        'grand_total_material': 0,
        'grand_total_fabric': 0,
        'grand_total_accessories': 0,
        'grand_total_fabric_btb_open': 0,
        'grand_total_accessories_btb_open': 0,
        'grand_total_commercial_other_btb_open': 0,
        'grand_expense_balance': 0,

    }

    # Defined types to avoid repeated lists inside loop
    commercial_types = {'other','commercial','profit_margin','a_c_1','a_c_2','freight','insurance','duty'}
    accessories_types = {'accessories','wash','embroidery','print','material_test','courier'}

    for order in orders:

        costings = order.backlogBudgetCosting_order_no.all()
        extras = order.budget_extra_info_order.all()

        # ==== COSTING TOTALS ====
        total_costing = sum(c.costing_value for c in costings)

        total_commercial = sum(c.costing_value for c in costings if c.original_material_type in commercial_types)
        total_fabric = sum(c.costing_value for c in costings if c.original_material_type == 'fabrics')
        total_accessories = sum(c.costing_value for c in costings if c.original_material_type in accessories_types)

        total_material = total_costing - total_commercial

        # ==== PI TOTALS ====
        pi_total_fabric = sum(
            pi.pi_value
            for c in costings if c.original_material_type == 'fabrics'
            for pi in c.backlog_pi_budget_costing_breakdown.all()
        )

        pi_total_accessories = sum(
            pi.pi_value
            for c in costings if c.original_material_type in accessories_types
            for pi in c.backlog_pi_budget_costing_breakdown.all()
        )

        pi_total_commercial = sum(
            pi.pi_value
            for c in costings if c.original_material_type in commercial_types
            for pi in c.backlog_pi_budget_costing_breakdown.all()
        )

        # ==== EXTRA INFO ====
        total_extra_value = sum(e.heading_value for e in extras if e.heading != 'gmt_qty')
        gmt_qty = sum(e.heading_value for e in extras if e.heading == 'gmt_qty')
        total_cm = sum(e.heading_value for e in extras if e.heading == 'cm')

        grand_total_extra_value = total_costing + total_extra_value

        summary_list.append({
            'order': order,
            'total_sc_value': grand_total_extra_value,
            'gmt_qty': gmt_qty,
            'total_cm': total_cm,
            'total_commercial_other_cost': total_commercial,
            'total_material': total_material,
            'pi_total_fabric': pi_total_fabric,
            'pi_total_accessories': pi_total_accessories,
            'pi_total_commercial': pi_total_commercial,
            'total_fabric': total_fabric,
            'total_accessories': total_accessories,
            'expense_balance': total_costing - (pi_total_fabric + pi_total_accessories + pi_total_commercial),
        })

        # ==== GRAND TOTALS ====
        grand_totals['grand_total_sc_value'] += grand_total_extra_value
        grand_totals['grand_total_cm'] += total_cm
        grand_totals['grand_gmt_gty'] += gmt_qty
        grand_totals['grand_total_commercial_other_cost'] += total_commercial
        grand_totals['grand_total_material'] += total_material
        grand_totals['grand_total_fabric'] += total_fabric
        grand_totals['grand_total_accessories'] += total_accessories
        grand_totals['grand_total_fabric_btb_open'] += pi_total_fabric
        grand_totals['grand_total_accessories_btb_open'] += pi_total_accessories
        grand_totals['grand_total_accessories_btb_open'] += pi_total_accessories
        grand_totals['grand_total_commercial_other_btb_open'] += pi_total_commercial
        grand_totals['grand_expense_balance'] += total_costing - (pi_total_fabric + pi_total_accessories + pi_total_commercial)

    return summary_list, grand_totals




def get_expense_data(request, order_id):
    order = files_models.BacklogBudgets.objects.get(id=order_id)
   
    commercial_types = {'other','commercial','profit_margin','a_c_1','a_c_2','freight','insurance','duty'}
    accessories_types = {'accessories','wash','embroidery','print','material_test','courier'}
    costings = files_models.BacklogBudgetCosting.objects.filter(order_no__id=order.id)
    extras = files_models.BudgetExtraInfo.objects.filter(order__id=order.id)

    # ==== COSTING TOTALS ====
    total_costing = sum(c.costing_value for c in costings)

    total_commercial = sum(c.costing_value for c in costings if c.original_material_type in commercial_types)
    total_fabric = sum(c.costing_value for c in costings if c.original_material_type == 'fabrics')
    total_accessories = sum(c.costing_value for c in costings if c.original_material_type in accessories_types)

    total_material = total_costing - total_commercial

    total_extra_value = sum(e.heading_value for e in extras if e.heading != 'gmt_qty')
    gmt_qty = sum(e.heading_value for e in extras if e.heading == 'gmt_qty')
    total_cm = sum(e.heading_value for e in extras if e.heading == 'cm')
    grand_total_extra_value = total_costing + total_extra_value
    total_profit=sum(e.heading_value for e in extras if e.heading == 'profit_margin')


    """pi value """

    pi_obj= files_models.BacklogPIBreakdown.objects.filter(pi__parent_order__id=order.id,pi__manager_approval_status="Approved")
    # print('pi_obj',pi_obj)
    total_fabric_pi_value=0
    total_accessories_pi_value=0
    total_commercial_pi_value=0
    for pi in pi_obj:
        if pi.pi.material_type == "fabrics":
            total_fabric_pi_value +=pi.pi_value
        elif pi.pi.material_type in accessories_types:
            total_accessories_pi_value +=pi.pi_value
        elif pi.pi.material_type in commercial_types:
            total_commercial_pi_value +=pi.pi_value
    # print('total_fabric_pi_value',total_fabric_pi_value)

    financing_pi_obj= files_models.BacklogPIBreakdown.objects.filter(pi__parent_order__id=order.id,pi__order_no=order,pi__management_status="Approved")
    financing_total_fabric_pi_value=0
    financing_total_accessories_pi_value=0
    financing_total_commercial_pi_value=0
    for pi in financing_pi_obj:
        if pi.pi.material_type == "fabrics":
            financing_total_fabric_pi_value +=pi.pi_value
        elif pi.pi.material_type in accessories_types:
            financing_total_accessories_pi_value +=pi.pi_value
        elif pi.pi.material_type in commercial_types:
            financing_total_commercial_pi_value +=pi.pi_value
    all_over_pi_obj=files_models.BacklogPIBreakdown.objects.filter(pi__order_no__id=order.id,pi__management_status="Approved")
    all_over_financing_total_fabric_pi_value=0
    all_over_financing_total_accessories_pi_value=0
    all_over_financing_total_commercial_pi_value=0
    for pi in all_over_pi_obj:
        if pi.pi.material_type == "fabrics":
            all_over_financing_total_fabric_pi_value +=pi.pi_value
        elif pi.pi.material_type in accessories_types:
            all_over_financing_total_accessories_pi_value +=pi.pi_value
        elif pi.pi.material_type in commercial_types:
            all_over_financing_total_commercial_pi_value +=pi.pi_value
    to_other_order_same_file=files_models.BacklogPIBreakdown.objects.filter(~Q(pi__parent_order__id=order.id),pi__order_no__id=order.id,pi__parent_file=order.file,pi__management_status="Approved").aggregate(Sum('pi_value'))['pi_value__sum'] or 0
    from_other_order_some_file=files_models.BacklogPIBreakdown.objects.filter(Q(pi__parent_order__id=order.id),~Q(pi__order_no__id=order.id),pi__file=order.file,pi__management_status="Approved").aggregate(Sum('pi_value'))['pi_value__sum'] or 0

    to_other_order_other_file=files_models.BacklogPIBreakdown.objects.filter(~Q(pi__parent_order__id=order.id),Q(pi__file=order.file),~Q(pi__parent_file=order.file),pi__order_no__id=order.id,pi__management_status="Approved").aggregate(Sum('pi_value'))['pi_value__sum'] or 0

    from_other_order_other_file=files_models.BacklogPIBreakdown.objects.filter(Q(pi__parent_order__id=order.id),~Q(pi__file=order.file),~Q(pi__order_no__id=order.id),pi__management_status="Approved").aggregate(Sum('pi_value'))['pi_value__sum'] or 0


    # print('from_other_order_other_file',from_other_order_other_file)



    total_cash_payment=files_models.BacklogPIBreakdown.objects.filter(pi__order_no__id=order.id,pi__management_status="Approved",pi__cash_payment_old_pi__isnull=False).exclude(pi__payment_type='btb').aggregate(Sum('pi_value'))['pi_value__sum'] or 0
    total_btb_payment=files_models.BacklogPIBreakdown.objects.filter(pi__order_no__id=order.id,pi__management_status="Approved",pi__payment_type='btb',pi__btb_lc_file_old_pi__isnull=False).aggregate(Sum('pi_value'))['pi_value__sum'] or 0
    total_payment=files_models.BacklogPIBreakdown.objects.filter(pi__order_no__id=order.id,pi__management_status="Approved").aggregate(Sum('pi_value'))['pi_value__sum'] or 0
    return render(request, 'f_nd_b_app/report/expense_details.html', {
        "order": order,
        'total_sc_value': grand_total_extra_value,
        'gmt_qty': gmt_qty,
        'total_cm': total_cm,
        'total_commercial_other_cost': total_commercial,
        'total_material': total_material,
        'total_fabric': total_fabric,
        'total_accessories': total_accessories,
        'total_profit':total_profit,
        'total_fabric_pi_value':total_fabric_pi_value,
        'total_accessories_pi_value':total_accessories_pi_value,
        'total_commercial_pi_value':total_commercial_pi_value,
        'total_expense':total_commercial_pi_value+total_accessories_pi_value+total_fabric_pi_value,
        'balance':(total_commercial+total_material)-(total_commercial_pi_value+total_accessories_pi_value+total_fabric_pi_value),
        'financing_total_fabric_pi_value':financing_total_fabric_pi_value,
        'financing_total_accessories_pi_value':financing_total_accessories_pi_value,
        'financing_total_commercial_pi_value':financing_total_commercial_pi_value,
        'financing_total':financing_total_fabric_pi_value+financing_total_accessories_pi_value+financing_total_commercial_pi_value,
        'financing_balance':(total_commercial+total_material)-(financing_total_accessories_pi_value+financing_total_fabric_pi_value+financing_total_commercial_pi_value),
        'all_over_financing_total_fabric_pi_value':all_over_financing_total_fabric_pi_value,
        'all_over_financing_total_accessories_pi_value':all_over_financing_total_accessories_pi_value,
        'all_over_financing_total_commercial_pi_value':all_over_financing_total_commercial_pi_value,
        'total_all_over_financing_pi_value':all_over_financing_total_commercial_pi_value+all_over_financing_total_accessories_pi_value+all_over_financing_total_fabric_pi_value,
        'to_other_order_same_file':to_other_order_same_file,
        'from_other_order_some_file':from_other_order_some_file,
        'to_other_order_other_file':to_other_order_other_file,
        'from_other_order_other_file':from_other_order_other_file,
        'total_cash_payment':total_cash_payment,
        'total_btb_payment':total_btb_payment,
        'total_balance':(total_commercial+total_material)-total_payment
    # all_over_financing_total_commercial_pi_value=0
    })

from ..models import financial_calculation_models
@login_required
def file_calculation_report_pi_approval_modal_load(request,id):
    file_id = id
    file = files_models.Files.objects.get(id=file_id) 
    data_list = []
    total_lc_value_sum, total_lc_value_local_sum = global_functions.calculate_lc_values(file)
    file_btb_lc_allowed_value, fabric_lc_value, acc_lc_value = global_functions.calculate_btb_allowed_values(file)
    totals = global_functions.calculate_order_wise_data(file)
    replaced_surplus_gap=0
    # === Final summary calculations ===
    file_value = file.value if file.value else 0
    summary_list, grand_totals = global_functions.calculate_order_summary(file)

    total_replaced = file.replacement_details['total_replaced']
    total_budget = file.total_budget_info_file['total_budget']

    tolerance = 0.5
    values_equal = abs(total_replaced - total_budget) <= tolerance

    # print('summary_list',summary_list)
    if file_value:

        per_2 = (
            (totals['grand_order_wise_btb_financed_acc'] +
                totals['grand_order_wise_btb_financed_fabric'] +
                totals['grand_total_cash_payment']) /
            ((file_value) - ((file_value / 100) * 2))
        ) * 100
        per = (
            (totals['grand_order_wise_btb_financed_acc'] +
                totals['grand_order_wise_btb_financed_fabric']) /
            ((file_value) - ((file_value / 100) * 2))
        ) * 100
        per_3=(
            (grand_totals['grand_finance_total']) /
            ((file_value) - ((file_value / 100) * 2))
        ) * 100
        # print('per_3',per_3)
    else:
        per = per_2 = per_3= 0

    pi_list = files_models.BacklogPI.objects.filter(
        file = file,
        cash_payment_old_pi__isnull=False,
        payment_type='cash',
        
    )
    total_pi_value = sum(obj.pi_value for obj in pi_list if obj.pi_value)
    
    # === Single consolidated list ===
    data_list.append({
        'file': file,
        'file_value': file_value,
        'commission_2_percent': (file_value / 100) * 2,
        'actual_file_value': (file_value - ((file_value / 100) * 2)),
        'file_btb_lc_allowed_value': file_btb_lc_allowed_value,
        'fabric_lc_value': fabric_lc_value,
        'acc_lc_value': acc_lc_value,
        'total_lc_value_local_sum': total_lc_value_local_sum,
        'total_btb_opened': total_lc_value_sum,
        'total_expense': total_lc_value_sum + totals['grand_total_cash_payment'],
        'btb_balance': file_btb_lc_allowed_value - (total_lc_value_sum + totals['grand_total_cash_payment']),
        'grand_total_cash_payment': totals['grand_total_cash_payment'],
        'grand_order_wise_btb_financed_fabric': totals['grand_order_wise_btb_financed_fabric'],
        'grand_order_wise_btb_financed_acc': totals['grand_order_wise_btb_financed_acc'],
        'grand_order_wise_self_costing_value': totals['grand_order_wise_self_costing_value'],
        'grand_lend_to_other_order_same': totals['grand_lend_to_other_order_same'],
        'grand_lend_to_other_file': totals['grand_lend_to_other_file'],
        'grand_total_balance': totals['grand_total_balance'],
        'per': per,
        'per_2': per_2,
        'per_3':per_3,
        'values_equal': values_equal,
        # 'avl_bal_allowed_btb_total_expense_costing_balance':(file_btb_lc_allowed_value-(total_lc_value_sum+totals['grand_total_cash_payment']))-totals['grand_total_balance'],
        'order_wise_grand_total_balance':totals['grand_total_balance'],
        'grand_total_order_wise_btb_open_this_file':totals['grand_order_wise_self_costing_value']+totals['grand_lend_to_other_order_same']+totals['grand_lend_to_other_file'],
    })
    
    file_order_list=global_functions.file_wise_order_report(file)
    
    grand_pi_value=0
    grand_expense_balance=0
    
    avaiable_balance=data_list[0]['file_btb_lc_allowed_value']- grand_totals['grand_finance_total']
    
    total_budget_under_file = data_list[0]['file'].total_budget_info_file['total_budget']
    budgeted_fab_and_acc = (grand_totals['grand_total_fabric']+grand_totals['grand_total_accessories'])
    budget_fab_and_acc_percent_upon_75per_value = (budgeted_fab_and_acc /data_list[0]['file_btb_lc_allowed_value'] )*100

    surplus =data_list[0]['file_btb_lc_allowed_value']- budgeted_fab_and_acc 

    btb_lc_for_item_type_check_fabirc=back_to_back_models.LCOpenedRequests.objects.filter(Q(btb_lc__goods_type='fabric',old_request__file=file),~Q(old_request__material_type="fabrics"))

    btb_lc_for_item_type_check_accessories=back_to_back_models.LCOpenedRequests.objects.filter(~Q(btb_lc__goods_type='fabric'),Q(old_request__material_type="fabrics",old_request__file=file))
    ecc_pcc_value_obj=financial_calculation_models.FinancialCalculations.objects.filter(file=file)
    grand_total_ecc_pcc_value=0
    for ecc_pcc in ecc_pcc_value_obj:
        grand_total_ecc_pcc_value+=ecc_pcc.value_dollar

    current_file_status=grand_totals['grand_total_sc_value'] -(grand_totals['grand_finance_total']+grand_total_ecc_pcc_value)
    total_budget_under_file_value = (data_list[0]['file'].total_budget_info_file['total_budget'])-(data_list[0]['file'].total_budget_info_file['total_budget']/100)*2
    budget_under_file_value=(total_budget_under_file_value/100)*file.allowed_btb_lc_percent
    replaced_surplus_gap=budget_under_file_value-budgeted_fab_and_acc
    surplus_gap_situation=surplus-data_list[0]['total_lc_value_local_sum']
    # print('data_list',data_list[0]['total_lc_value_local_sum'])
    print("avaiable_balance",avaiable_balance)
    context = {
        
        'data_list':data_list,
        'file': file,
        'pi_list': pi_list,
        'total_pi_value': total_pi_value,
        'summary_list':summary_list,
        'grand_totals':grand_totals,
        'final_result':file_order_list,
        'grand_pi_value':grand_pi_value,
        'grand_expense_balance':grand_expense_balance,
        'available_balance':avaiable_balance,
        # 'financial_position':avaiable_balance - grand_expense_balance,
        'required_file_value':grand_expense_balance+grand_totals['grand_finance_total'],
        'lien_contract_vs_total_budget_value': data_list[0]['file_value']-total_budget_under_file,
        'total_budget_under_file':total_budget_under_file,
        'surplus':surplus,
        'budgeted_fab_and_acc': budgeted_fab_and_acc,
        'budget_fab_and_acc_percent_upon_75per_value':budget_fab_and_acc_percent_upon_75per_value,
        'btb_lc_for_item_type_check_fabirc':btb_lc_for_item_type_check_fabirc,
        'btb_lc_for_item_type_check_accessories':btb_lc_for_item_type_check_accessories,
        'budgeted_fab_acc_total_percent': grand_totals['grand_total_budgeted_fab_acc_total_percent'],
        'budgeted_fab_acc_total': grand_totals['grand_total_budgeted_fab_acc_total'],
        'grand_total_ecc_pcc_value':grand_total_ecc_pcc_value,
        'current_file_status':current_file_status,
        'replaced_surplus_gap':replaced_surplus_gap,
        'surplus_gap_situation':surplus_gap_situation

    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'f_nd_b_app/ajax/file_calculation_modal_load.html', context)