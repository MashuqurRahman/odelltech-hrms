from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..forms import back_to_back_forms,f_nd_b_report_forms,report_forms
from ..models import files_models,back_to_back_models,dummy_sales_contract_models,financial_calculation_models
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Sum
from django.db import models
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.db import IntegrityError
from django.contrib import messages
from django.http import JsonResponse
from permission_app.views.permission_function import has_permissions
from datetime import datetime 
from merchant_app.models import budget_models,btb_opening_request_models,procurement_models,purchase_order_models,supplier_models,fabric_models, pi_upload_models,sales_contract_models,lot_number_models
from django.db import transaction
from merchant_app.views import global_function
from django.db.models import Sum
from django.db.models import Min,Max
from accounts_app.models import f_nd_b_user_models
from django.utils.formats import number_format
@login_required
def file_performance_summary_report_views(request):
      return render(request, 'f_nd_b_app/report/file_performance_summary_report.html')


@login_required
def file_performance_summary_report_views(request):
      return render(request, 'f_nd_b_app/report/file_performance_summary_report.html')


@login_required
def file_performance_report_views(request):
    form = report_forms.FilePerformanceReportForm()
    if request.user.is_superuser == True:
        file_budget_id=files_models.FilesSalesContracts.objects.all().values_list('file',flat=True)
        form.fields['file'].queryset=files_models.Files.objects.filter(id__in=list(file_budget_id))
    else:
        try:
            temp_user=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        if temp_user.user_type == 'dept_admin':
            file_budget_id=files_models.FilesSalesContracts.objects.all().values_list('file',flat=True)
            form.fields['file'].queryset=files_models.Files.objects.filter(id__in=list(file_budget_id),department=temp_user.department)
    if request.method == "POST":
        form = report_forms.FilePerformanceReportForm(request.POST)
        if request.user.is_superuser == True:
            file_budget_id=files_models.FilesSalesContracts.objects.all().values_list('file',flat=True)
            form.fields['file'].queryset=files_models.Files.objects.filter(id__in=list(file_budget_id))
        else:
            try:
                temp_user=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            except:
                return render(request, 'permission_app/permission_denied/account_index.html')
            if temp_user.user_type == 'dept_admin':
                file_budget_id=files_models.FilesSalesContracts.objects.all().values_list('file',flat=True)
                form.fields['file'].queryset=files_models.Files.objects.filter(id__in=list(file_budget_id),department=temp_user.department)
        if form.is_valid():
            file = form.cleaned_data['file']
            file_salesContracts_obj=files_models.FilesSalesContracts.objects.filter(file=file).first()
            if file_salesContracts_obj:
                contract_value=file_salesContracts_obj.total_value
            else:
                contract_value=0
            # for temp in file_salesContracts_obj:
            #     print('temp.total_value',temp.total_value)
            #     contract_value=temp.total_value
            budget_id = files_models.FileBudgets.objects.filter(file__name=file).values_list('budget_id', flat=True)
            budget_obj = files_models.FileBudgets.objects.filter(file__name=file)
            back_to_back_obj=back_to_back_models.BTBLCs.objects.filter(finance_file=file)
            other_file_value=0
            for temp in back_to_back_obj:
                if temp.parent_file != temp.finance_file:
                    other_file_value+=temp.lc_value['total_lc_value']
            total_btb_value,request_btb_value = 0,0
            btb_obj = back_to_back_models.LCOpenedRequests.objects.filter(file=file)
            for obj in btb_obj:
                total_btb_value += obj.btb_lc.value
                request_btb_value += obj.request.btb_value
            
            # print('budget_obj',budget_obj)
            buyer_name_list=[]
            for obj in budget_obj:
                buyer_name_list.append(obj.budget.buyer_name)
            total_actual_value=0
            for item in budget_obj:
                materials = global_function.consolidated_budgeted_materials(item.budget.id)
                grand_total_accessory_cost=materials['grand_total_accessory_cost']    
                total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
                total_wash_cost=materials['total_wash_cost']
                total_print_cost=materials['total_print_cost']  
                total_embroidery_cost=materials['total_embroidery_cost'] 
                final_budget_summary=global_function.style_wise_final_budget_and_quoted_costing_summary(item.budget.id)
                style_wise_summary = final_budget_summary['style_wise_summary_list']
                report_aggregate_data=global_function.final_budget_report_aggregate_data(item.budget.id,style_wise_summary)
            #     budget_cost_total=global_function.style_wise_final_budget_cost_list(item.budget.id)
            # #      print('budget_cost_total',budget_cost_total['style_wise_commercial_budget_cost_list_report'][0][6])
                total_actual_value+=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
            btb_lcs = back_to_back_models.LCOpenedRequests.objects.filter(file=file).values_list('btb_lc', flat=True)
            payment_lists = back_to_back_models.BTBPayments.objects.filter(btb_lc__id__in=list(btb_lcs))
            total_lc_value = payment_lists.aggregate(total_value=Sum('btb_lc__value'))['total_value'] or 0
            ecc_negotiate = financial_calculation_models.FinancialCalculations.objects.filter(head='ecc', purpose='negotiation',file=file).aggregate(value_tk=Sum('value_tk'))['value_tk'] or 0
            ecc_negotiate_obj = financial_calculation_models.FinancialCalculations.objects.filter(head='ecc', purpose='negotiation',file=file)
            ecc_negotiate_dollar=0
            for item in ecc_negotiate_obj:
                ecc_negotiate_dollar+=item.value_dollar
            ecc_salary = financial_calculation_models.FinancialCalculations.objects.filter(head='ecc', purpose='salary',file=file).aggregate(value_tk=Sum('value_tk'))['value_tk'] or 0
            ecc_salary_obj = financial_calculation_models.FinancialCalculations.objects.filter(head='ecc', purpose='salary',file=file)
            ecc_salary_dollar=0
            for temp in ecc_salary_obj:
                ecc_salary_dollar+=temp.value_dollar
            pcc_salary = financial_calculation_models.FinancialCalculations.objects.filter(head='pcc', purpose='salary',file=file).aggregate(value_tk=Sum('value_tk'))['value_tk'] or 0
            pcc_salary_obj = financial_calculation_models.FinancialCalculations.objects.filter(head='pcc', purpose='salary',file=file)
            pcc_salary_dollar=0
            for pcc in pcc_salary_obj:
                pcc_salary_dollar+=pcc.value_dollar
            adj_ecc_for_pcc=ecc_salary-pcc_salary
            remain_ecc_salary_tk = pcc_salary

            adj_ecc_for_pcc_dollar=ecc_salary_dollar-pcc_salary_dollar
            remain_ecc_salary_dollar = pcc_salary_dollar

            total_sales_contract_value=0
            sales_contract_list = []
            file_lists = files_models.FilesSalesContracts.objects.filter(file=file)
            sales_contracts = files_models.ReplacedSalesContracts.objects.filter(budget__file=file).values_list('budget', flat=True)
            sales_contracts_budget = files_models.FileBudgets.objects.filter(id__in=list(sales_contracts), file__name=file)

            for obj in file_lists:
                sales_contract_list.append(obj)
                total_sales_contract_value+=obj.revised_value['sc_value']
            grand_total_gmt_qty=0
            grand_total_actual_value=0
            grand_total_lc_value=0
            grand_buying_commission=0
            grand_total_cm_cost=0
            grand_btb_value=0
            for obj in sales_contracts_budget:
                final_budget_summary=global_function.style_wise_final_budget_and_quoted_costing_summary(obj.budget.id)
                style_wise_summary = final_budget_summary['style_wise_summary_list']
                buying_commission=0
                for summary in style_wise_summary:
                    buying_commission+=summary['revised_summary']['bulk_agent_commision1_cost']+summary['revised_summary']['bulk_agent_commision2_cost']
                print('buying_commission',buying_commission)
                grand_buying_commission+=buying_commission
                budget_pos = budget_models.BudgetPOS.objects.filter(budget_name__id = obj.budget.id,).values_list('purchase_order',flat=True)
                SHIP_DATE_START=lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(budget_pos)).aggregate(min_shipment_date=Min('shipment_date'))['min_shipment_date']
                SHIP_DATE_LAST = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(budget_pos)).aggregate(Max('shipment_date'))['shipment_date__max']
                materials = global_function.consolidated_budgeted_materials(obj.budget.id)
                grand_total_accessory_cost=materials['grand_total_accessory_cost']           
                total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
                total_wash_cost=materials['total_wash_cost']
                total_print_cost=materials['total_print_cost']  
                total_embroidery_cost=materials['total_embroidery_cost'] 
                final_budget_summary=global_function.style_wise_final_budget_and_quoted_costing_summary(obj.budget.id)
                style_wise_summary = final_budget_summary['style_wise_summary_list']
                report_aggregate_data=global_function.final_budget_report_aggregate_data(obj.budget.id,style_wise_summary)
                grand_total_gmt_qty+=report_aggregate_data['total_gmt_qty']
                grand_total_cm_cost+=report_aggregate_data['grand_total_cm_cost']
                total_actual_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
                grand_total_actual_value+=total_actual_value
                lc_cash_value=global_function.consolidated_budgeted_materials_cash_lc_value(obj.budget.id)
                grand_total_lc_value+=lc_cash_value['total_lc_value']
                sales_contract_list.append({
                    'obj': obj,
                    'budget_cost':report_aggregate_data,
                    'total_actual_value':total_actual_value,
                    'buying_commission':buying_commission,
                    'total_btb_value':lc_cash_value['total_lc_value']+buying_commission,
                    'SHIP_DATE_START':SHIP_DATE_START,
                    'SHIP_DATE_LAST':SHIP_DATE_LAST,
                    'lc_value':lc_cash_value['total_lc_value'],


                })  
            context={
            'form':form,
            'file':file,
            'buyer_name_list':buyer_name_list,
            'total_actual_value':total_actual_value,
            'total_lc_value':total_lc_value,
            'ecc_negotiate':ecc_negotiate,
            'ecc_salary':ecc_salary,
            'adj_ecc_for_pcc':adj_ecc_for_pcc,
            'sales_contract_list': sales_contract_list,
            # 'budget_cost_total': budget_cost_total,
            'total_btb_value': total_btb_value,
            'request_btb_value': request_btb_value,
            'contract_value':contract_value,
            'other_file_value':other_file_value,
            'ecc_negotiate_dollar':ecc_negotiate_dollar,
            'ecc_salary_dollar':ecc_salary_dollar,
            'remain_ecc_salary_tk': remain_ecc_salary_tk,
            'adj_ecc_for_pcc_dollar':adj_ecc_for_pcc_dollar,
            'remain_ecc_salary_dollar': remain_ecc_salary_dollar,
            'total_sales_contract_value':total_sales_contract_value,
            'grand_total_gmt_qty':grand_total_gmt_qty,
            'grand_total_actual_value':grand_total_actual_value,
            'grand_total_lc_value': grand_total_lc_value,
            'grand_buying_commission':grand_buying_commission,
            'grand_btb_value':grand_total_lc_value+grand_buying_commission,
            'grand_total_cm_cost':grand_total_cm_cost,
            }
            return render(request, 'f_nd_b_app/report/file_performance_report.html',context)
    context={
        'form':form
    }
    return render(request, 'f_nd_b_app/report/file_performance_report.html',context)