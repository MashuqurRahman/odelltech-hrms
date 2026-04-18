from django.shortcuts import redirect, render, get_list_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models, IntegrityError
from collections import defaultdict
from datetime import datetime
from django.db.models import Sum,Q,F
from django.http import JsonResponse
from ..models import choices

from ..models import back_to_back_models,files_models,bill_realisation_models,btb_settlement_models



from merchant_app.models import budget_models, lot_number_models,sales_contract_models,btb_opening_request_models
from ..forms import report_forms,file_forms
from accounts_app.models import f_nd_b_user_models
from commercial_app.models import export_models

from f_nd_b_app.models import f_nd_b_export_request_models,financial_calculation_models,btb_settlement_models
from ..views import global_functions
from merchant_app.models import commercial_and_other_models

from collections import defaultdict
from django.db.models import Sum
import math
from django.db.models import Sum, F, Case, When, DecimalField

from merchant_app.views import global_function as merchant_global_function

@login_required
def consignment_report_views(request):
    if request.user.is_superuser == True:
        form = report_forms.ConsignmentForm()
        file_budget_id=files_models.FileBudgets.objects.all().values_list('file',flat=True)
        form.fields['file'].queryset=files_models.Files.objects.all()
        if request.method == "POST":
            form = report_forms.ConsignmentForm(request.POST)
            file_budget_id=files_models.FileBudgets.objects.all().values_list('file',flat=True)
            form.fields['file'].queryset=files_models.Files.objects.all()
            if form.is_valid():
                file = form.cleaned_data['file']

                budget_id = files_models.FileBudgets.objects.filter(file__name=file).values_list('budget_id', flat=True)
                budget_obj = files_models.FileBudgets.objects.filter(file__name=file)
                buyer_name_list=[]
                for obj in budget_obj:
                    buyer_name_list.append(obj.budget.buyer_name)


                sale_contract_obj=sales_contract_models.SalesContractBudgets.objects.filter(budget__id__in=list(budget_id))
                contract_lc_no=[]
                lc_count_value=0
                # bank_com_2=0
                # lc_value_75=0
                # for obj in sale_contract_obj:
                #     contract_lc_no.append(obj.sales_contract.sales_contract_no)
                #     lc_count_value+=obj.sales_contract.total_value
                bank_com_2=(file.value/100)*2
                lc_value_75=((file.value-bank_com_2)/100)*file.allowed_btb_lc_percent
                po_id = budget_models.BudgetPOS.objects.filter(budget_name__id__in=list(budget_id)).values_list('purchase_order_id', flat=True)
                total_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(po_id)).values_list('quantity', flat=True).aggregate(total_qnty=Sum('quantity'))['total_qnty'] or 0

                report_lists = []
                btb_lcs = back_to_back_models.LCOpenedRequests.objects.filter(file=file).values_list('btb_lc', flat=True)
                payment_lists = back_to_back_models.BTBPayments.objects.filter(btb_lc__id__in=list(btb_lcs))
                temp_btb_lc_id = back_to_back_models.BTBPayments.objects.filter(btb_lc__id__in=list(btb_lcs)).values_list('btb_lc', flat=True)

                total_lc_value =  back_to_back_models.LCOpenedRequests.objects.filter(file=file).aggregate(total_value=Sum('value'))['total_value'] or 0
                # grand_total_lc_value =  back_to_back_models.LCOpenedRequests.objects.filter(file=file,btb_lc__id__in=list(temp_btb_lc_id)).aggregate(total_value=Sum('value'))['total_value'] or 0
                grand_total_lc_obj =  back_to_back_models.BTBLCs.objects.filter(parent_file=file,id__in=list(temp_btb_lc_id))
                grand_total_lc_value=0
                for btb_lc in grand_total_lc_obj:
                    grand_total_lc_value+=btb_lc.lc_value['total_lc_value']
                #     total_lc_value+=lc_value.btb_lc.value
                # total_lc_value = payment_lists.aggregate(total_value=Sum('btb_lc__value'))['total_value'] or 0
                total_consignment_value = payment_lists.aggregate(total_consignment=Sum('payment_request__consignment_value'))['total_consignment'] or 0
                old_consignment_value = payment_lists.aggregate(total_consignment=Sum('rcv_con_value'))['total_consignment'] or 0
                total_request_value = payment_lists.aggregate(total_request_value=Sum('payment_request__requested_value'))['total_request_value'] or 0
                total_acceptance_value = payment_lists.aggregate(acceptance_value=Sum('acceptance_value'))['acceptance_value'] or 0
                total_maturity_value = payment_lists.aggregate(maturity_value=Sum('maturity_value'))['maturity_value'] or 0
                tatal_payment_value = payment_lists.aggregate(payment_value=Sum('payment_value'))['payment_value'] or 0
                total_value = total_acceptance_value
                balance_75=lc_value_75-total_lc_value
                for payment in payment_lists:
                    report_lists.append(payment)

                lot_number_obj = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(po_id))
                equipment_date_list = [lot.shipment_date for lot in lot_number_obj if lot.shipment_date]
                if equipment_date_list:
                    min_date = min(equipment_date_list)
                    max_date = max(equipment_date_list)
                else:
                    min_date = None  # Or set a default value
                    max_date = None  # Or set a default value
                context = {
                    'form': form, 
                    'report_list': payment_lists,
                    'grand_total_lc_value':grand_total_lc_value,
                    'total_lc_value': total_lc_value,
                    'total_consignment_value': total_consignment_value+old_consignment_value,
                    'total_request_value': total_request_value,
                    'total_acceptance_value': total_acceptance_value,
                    'total_maturity_value': total_maturity_value,
                    'tatal_payment_value': tatal_payment_value,
                    'total_value': total_value,
                    'file': file,
                    'total_qty': total_qty,
                    'buyer_name_list':buyer_name_list,
                    'contract_lc_no':contract_lc_no,
                    'lc_count_value':lc_count_value,
                    'bank_com_2':bank_com_2,
                    'lc_value_75':lc_value_75,
                    'balance_75':balance_75,
                    'min_date':min_date,
                    'max_date':max_date
                }
                return render(request, 'f_nd_b_app/report/consignment_report.html', context)
        context = {'form':form}
        return render(request, 'f_nd_b_app/report/consignment_report.html', context)
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')

    if user_obj.user_type == "dept_admin":
        form = report_forms.ConsignmentForm()
        file_budget_id=files_models.FileBudgets.objects.filter(file__department=user_obj.department).values_list('file',flat=True)
        form.fields['file'].queryset=files_models.Files.objects.filter(department=user_obj.department)
        if request.method == "POST":
            form = report_forms.ConsignmentForm(request.POST)
            file_budget_id=files_models.FileBudgets.objects.filter(file__department=user_obj.department).values_list('file',flat=True)
            form.fields['file'].queryset=files_models.Files.objects.filter(department=user_obj.department)
            if form.is_valid():
                file = form.cleaned_data['file']

                budget_id = files_models.FileBudgets.objects.filter(file__name=file).values_list('budget_id', flat=True)
                budget_obj = files_models.FileBudgets.objects.filter(file__name=file)
                buyer_name_list=[]
                for obj in budget_obj:
                    buyer_name_list.append(obj.budget.buyer_name)


                sale_contract_obj=sales_contract_models.SalesContractBudgets.objects.filter(budget__id__in=list(budget_id))
                contract_lc_no=[]
                lc_count_value=0
                # bank_com_2=0
                # lc_value_75=0
                # for obj in sale_contract_obj:
                #     contract_lc_no.append(obj.sales_contract.sales_contract_no)
                #     lc_count_value+=obj.sales_contract.total_value
                bank_com_2=(file.value/100)*2
                lc_value_75=((file.value-bank_com_2)/100)*75
                po_id = budget_models.BudgetPOS.objects.filter(budget_name__id__in=list(budget_id)).values_list('purchase_order_id', flat=True)
                total_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(po_id)).values_list('quantity', flat=True).aggregate(total_qnty=Sum('quantity'))['total_qnty'] or 0

                report_lists = []
                btb_lcs = back_to_back_models.LCOpenedRequests.objects.filter(file=file).values_list('btb_lc', flat=True)
                payment_lists = back_to_back_models.BTBPayments.objects.filter(btb_lc__id__in=list(btb_lcs))
                temp_btb_lc_id = back_to_back_models.BTBPayments.objects.filter(btb_lc__id__in=list(btb_lcs)).values_list('btb_lc', flat=True)

                total_lc_value =  back_to_back_models.LCOpenedRequests.objects.filter(file=file).aggregate(total_value=Sum('value'))['total_value'] or 0
                # grand_total_lc_value =  back_to_back_models.LCOpenedRequests.objects.filter(file=file,btb_lc__id__in=list(temp_btb_lc_id)).aggregate(total_value=Sum('value'))['total_value'] or 0
                grand_total_lc_obj =  back_to_back_models.BTBLCs.objects.filter(parent_file=file,id__in=list(temp_btb_lc_id))
                grand_total_lc_value=0
                for btb_lc in grand_total_lc_obj:
                    grand_total_lc_value+=btb_lc.lc_value['total_lc_value']
                #     total_lc_value+=lc_value.btb_lc.value
                # total_lc_value = payment_lists.aggregate(total_value=Sum('btb_lc__value'))['total_value'] or 0
                total_consignment_value = payment_lists.aggregate(total_consignment=Sum('payment_request__consignment_value'))['total_consignment'] or 0
                old_consignment_value = payment_lists.aggregate(total_consignment=Sum('rcv_con_value'))['total_consignment'] or 0
                total_request_value = payment_lists.aggregate(total_request_value=Sum('payment_request__requested_value'))['total_request_value'] or 0
                total_acceptance_value = payment_lists.aggregate(acceptance_value=Sum('acceptance_value'))['acceptance_value'] or 0
                total_maturity_value = payment_lists.aggregate(maturity_value=Sum('maturity_value'))['maturity_value'] or 0
                tatal_payment_value = payment_lists.aggregate(payment_value=Sum('payment_value'))['payment_value'] or 0
                total_value =  total_acceptance_value 
                balance_75=lc_value_75-total_lc_value
                for payment in payment_lists:
                    report_lists.append(payment)

                lot_number_obj = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(po_id))
                equipment_date_list = [lot.shipment_date for lot in lot_number_obj if lot.shipment_date]
                if equipment_date_list:
                    min_date = min(equipment_date_list)
                    max_date = max(equipment_date_list)
                else:
                    min_date = None  # Or set a default value
                    max_date = None  # Or set a default value
                context = {
                    'form': form, 
                    'report_list': payment_lists,
                    'grand_total_lc_value':grand_total_lc_value,
                    'total_lc_value': total_lc_value,
                    'total_consignment_value': total_consignment_value+old_consignment_value,
                    'total_request_value': total_request_value,
                    'total_acceptance_value': total_acceptance_value,
                    'total_maturity_value': total_maturity_value,
                    'tatal_payment_value': tatal_payment_value,
                    'total_value': total_value,
                    'file': file,
                    'total_qty': total_qty,
                    'buyer_name_list':buyer_name_list,
                    'contract_lc_no':contract_lc_no,
                    'lc_count_value':lc_count_value,
                    'bank_com_2':bank_com_2,
                    'lc_value_75':lc_value_75,
                    'balance_75':balance_75,
                    'min_date':min_date,
                    'max_date':max_date
                }
                return render(request, 'f_nd_b_app/report/consignment_report.html', context)
        context = {'form':form}
        return render(request, 'f_nd_b_app/report/consignment_report.html', context)
from collections import defaultdict
from operator import attrgetter  
@login_required
def calculation_report_views(request):
    
        form = report_forms.ConsignmentForm()
        if request.user.is_superuser == True:
            form.fields['file'].queryset=files_models.Files.objects.all()
        else:
            try:
                user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
                form.fields['file'].queryset=files_models.Files.objects.filter(department=user_obj.department)

            except:
                return render(request, 'permission_app/permission_denied/account_index.html')
                
    

        if request.method == "POST":
            form = report_forms.ConsignmentForm(request.POST)
            form.fields['file'].queryset=files_models.Files.objects.all()
            if form.is_valid():
                file = form.cleaned_data['file']
                fabric_group = defaultdict(list)
                accessories_group = defaultdict(list)
                wash_group = defaultdict(list)
                embroidery_group = defaultdict(list)
                print_group = defaultdict(list)
                material_test_group = defaultdict(list)

                total_fabric_costing, total_accessories_costing, total_embroidery_costing, total_wash_costing, total_print_costing, material_test_costing = 0, 0, 0, 0, 0, 0
                total_fabric_pi_value, total_accessories_pi_value, total_embroidery_pi_value, total_wash_pi_value, total_print_pi_value, total_material_pi_value = 0, 0, 0, 0, 0, 0
                total_fabric_btb_value, total_accessories_btb_value, total_embroidery_btb_value, total_wash_btb_value, total_print_btb_value, total_material_btb_value = 0, 0, 0, 0, 0, 0

                total_fabric_btb_opened, total_accessories_btb_opened, total_embroidery_btb_opened, total_wash_btb_opened, total_print_btb_opened, total_material_btb_opened = 0, 0, 0, 0, 0, 0
                total_fabric_btb_balance, total_accessories_btb_balance, total_embroidery_btb_balance, total_wash_btb_balance, total_print_btb_balance, total_material_btb_balance = 0, 0, 0, 0, 0, 0


                backlog_costing_obj = files_models.BacklogBudgetCosting.objects.filter(parent_file=file).order_by('order_no__order_no')
                temp_total_btb_open=0
                for backlog_costing in backlog_costing_obj:
                    pi_obj=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=backlog_costing).values_list('pi',flat=True).distinct()
                    backlog_pis = files_models.BacklogPI.objects.filter(
                        id__in=list(pi_obj)
                    ).select_related('parent_order', 'supplier',)
                    backlog_pis_id = files_models.BacklogPI.objects.filter(
                        id__in=list(pi_obj)
                    ).values_list('id',flat=True)
                    btb_lc_relation_obj = back_to_back_models.LCOpenedRequests.objects.filter(
                            old_request__id__in=list(backlog_pis_id)
                        )
                    total_btb_value=0
                    for btb_value in btb_lc_relation_obj:
                        total_btb_value+=btb_value.value

                    material_type = str(backlog_costing.material_type)
                    if material_type == '1' or material_type == 'fabrics':
                        total_fabric_costing += backlog_costing.costing_value
                        total_fabric_btb_balance += backlog_costing.costing_value-total_btb_value
                    elif material_type == 'accessories' or material_type == 'material_test':
                        total_accessories_costing += backlog_costing.costing_value
                        total_accessories_btb_balance += backlog_costing.costing_value-total_btb_value
                    elif material_type == 'wash':
                        total_wash_costing += backlog_costing.costing_value
                        total_wash_btb_balance += backlog_costing.costing_value-total_btb_value
                    elif material_type == 'embroidery':
                        total_embroidery_costing += backlog_costing.costing_value
                        total_embroidery_btb_balance += backlog_costing.costing_value-total_btb_value
                    elif material_type == 'print':
                        total_print_costing += backlog_costing.costing_value
                        total_print_btb_balance += backlog_costing.costing_value-total_btb_value
                    if not backlog_pis.exists():
                        row = {
                            'costing': backlog_costing,
                            'backlog_pi': None,
                            'btb_lc': None,
                            'cash_payment': None,
                            'btb_value': 0,
                            'balance': backlog_costing.costing_value,
                            'pi_btb_balance': 0
                        }

                        parent_order = backlog_costing.order_no  # Or any placeholder if needed
                        if material_type == '1' or material_type == 'fabrics':
                            fabric_group[parent_order].append(row)
                        elif material_type == 'accessories' or material_type == 'material_test':
                            accessories_group[parent_order].append(row)
                        elif material_type == 'wash':
                            wash_group[parent_order].append(row)
                        elif material_type == 'embroidery':
                            embroidery_group[parent_order].append(row)
                        elif material_type == 'print':
                            print_group[parent_order].append(row)
                        continue  # Skip the rest of the loop for this item
                    backlog_pis_id = files_models.BacklogPI.objects.filter(
                        id__in=list(pi_obj)
                    ).values_list('id',flat=True)
                    btb_lc_relation_obj = back_to_back_models.LCOpenedRequests.objects.filter(
                            old_request__id__in=list(backlog_pis_id)
                        )
             
                    total_btb_value=0
                    for btb_value in btb_lc_relation_obj:
                        total_btb_value+=btb_value.value
                    
                    for backlog_pi in backlog_pis:
                        btb_lc_relation = back_to_back_models.LCOpenedRequests.objects.filter(
                            old_request=backlog_pi
                        ).select_related('btb_lc').first()
                        #total_btb_opened += btb_lc_relation.value
                        #total_btb_balance = btb_lc_relation.value-btb_lc_relation.old_request.pi_value
                        cash_payment_obj=None
                        if backlog_pi.payment_type == "cash":
                            
                            cash_payment_obj=back_to_back_models.CashPaymentPI.objects.filter(pi=backlog_pi).first()
                        btb_status=False
                        other_btb_status=False
                        btb_value = btb_lc_relation.value if btb_lc_relation else 0
                        if btb_lc_relation and btb_lc_relation.btb_lc:
                            
                            btb_lc_relation_temp = back_to_back_models.LCOpenedRequests.objects.filter(
                                btb_lc=btb_lc_relation.btb_lc
                            )
                            
                            for temp in btb_lc_relation_temp:
                                if temp.old_request and temp.old_request.parent_file != file:
                                    other_btb_status=True
                                    btb_value = btb_lc_relation.btb_lc.lc_value['total_lc_value']
                                    continue
                            
                            if btb_lc_relation.btb_lc.parent_file != file:
                                btb_status = True
                                # temp_total_btb_open+=btb_lc_relation.btb_lc.lc_value['total_lc_value']
                        # btb_value = btb_lc_relation.value if btb_lc_relation else 0
                        pi_btb_balance = btb_lc_relation.value - btb_lc_relation.old_request.pi_value if btb_lc_relation and btb_lc_relation.old_request else 0
                        row = {
                            'costing': backlog_costing,
                            'backlog_pi': backlog_pi,
                            'btb_lc': btb_lc_relation,
                            'cash_payment': cash_payment_obj,
                            'btb_value': btb_value,
                            'balance': backlog_costing.costing_value-total_btb_value,
                            'pi_btb_balance': pi_btb_balance,
                            'btb_status':btb_status,
                            'other_btb_status':other_btb_status
                        }

                        material_type = str(backlog_pi.material_type)
                        parent_order = backlog_pi.parent_order

                        if material_type == '1' or material_type == 'fabrics':
                            fabric_group[parent_order].append(row)
                            
                            total_fabric_pi_value += backlog_pi.pi_value
                            total_fabric_btb_value += btb_value
                            if btb_lc_relation:
                                if btb_lc_relation.btb_lc.parent_file == file:
                                    total_fabric_btb_opened +=btb_value
                           
                        elif material_type == 'accessories' or material_type == 'material_test':
                            accessories_group[parent_order].append(row)
                            #total_accessories_costing += backlog_costing.costing_value
                            total_accessories_pi_value += backlog_pi.pi_value
                            total_accessories_btb_value += btb_value
                            if btb_lc_relation:
                                if btb_lc_relation.btb_lc.parent_file == file:
                                    total_accessories_btb_opened += btb_value
                            
                        elif material_type == 'wash':
                            wash_group[parent_order].append(row)
                            #total_wash_costing += backlog_costing.costing_value
                            total_wash_pi_value += backlog_pi.pi_value
                            total_wash_btb_value += btb_value
                            if btb_lc_relation:
                                total_wash_btb_opened += btb_lc_relation.value if btb_lc_relation else 0
                            
                        elif material_type == 'embroidery':
                            embroidery_group[parent_order].append(row)
                            #total_embroidery_costing += backlog_costing.costing_value
                            total_embroidery_pi_value += backlog_pi.pi_value
                            total_embroidery_btb_value += btb_value
                            total_embroidery_btb_opened += btb_lc_relation.value if btb_lc_relation else 0
                            
                        elif material_type == 'print':
                            print_group[parent_order].append(row)
                            #total_print_costing += backlog_costing.costing_value
                            total_print_pi_value += backlog_pi.pi_value
                            total_print_btb_value += btb_value

                            total_print_btb_opened += btb_lc_relation.value if btb_lc_relation else 0
                        
                form_object = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file).exclude(old_request__parent_file = file)
                total_form_costing_value, total_form_pi_value, total_form_btb_value = 0, 0, 0
                total_form_balance, total_form_btb_opened ,form_balance= 0, 0,0
                for object in form_object:

#                     form_balance = object.old_request.backlog_budget_costing['costing_value'] - object.value

                    if object.old_request and object.old_request.backlog_budget_costing:
                        form_balance = object.old_request.backlog_budget_costing['costing_value'] - object.value
                    else:
                        form_balance=0

                    total_form_balance += form_balance
                    total_form_btb_opened += object.value
                    if object.old_request and object.old_request.backlog_budget_costing:
                        total_form_costing_value += object.old_request.backlog_budget_costing['costing_value']
                    if object.old_request:
                        total_form_pi_value += object.old_request.pi_value
                    total_form_btb_value += object.btb_lc.value
                

                backlog_budget_items = files_models.BacklogBudgetCosting.objects.filter(parent_file=file)
                unique_orders = backlog_budget_items.values('order_no').distinct().count()
                # total_costing = files_models.BacklogBudgetCosting.objects.filter(parent_file=file).aggregate(total=Sum('costing_value'))['total']
               
                # fabric_total = files_models.BacklogBudgetCosting.objects.filter(material_type='fabrics',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                # accessories_total = files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                # wash_total = files_models.BacklogBudgetCosting.objects.filter(material_type='wash',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                # print_total = files_models.BacklogBudgetCosting.objects.filter(material_type='print',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                # embroidery_total = files_models.BacklogBudgetCosting.objects.filter(material_type='embroidery',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                total_costing = sum(c.costing_value for c in files_models.BacklogBudgetCosting.objects.filter(parent_file=file))
                qs = files_models.BacklogBudgetCosting.objects.filter(parent_file=file)

                fabric_total = sum(x.costing_value for x in qs if x.material_type == 'fabrics')
                accessories_total = sum(x.costing_value for x in qs if x.material_type == 'accessories')
                wash_total = sum(x.costing_value for x in qs if x.material_type == 'wash')
                print_total = sum(x.costing_value for x in qs if x.material_type == 'print')
                embroidery_total = sum(x.costing_value for x in qs if x.material_type == 'embroidery')
                total_lc_value_sum_other=back_to_back_models.LCOpenedRequests.objects.filter(old_request__parent_file=file).exclude(btb_lc__parent_file=file,btb_lc__finance_file=file,).aggregate(total=Sum('value'))['total']
                total_lc_value_sum = sum(btb.lc_value['total_lc_value'] for btb in back_to_back_models.BTBLCs.objects.filter(parent_file=file))

                wrong_pis_obj=back_to_back_models.LCOpenedRequests.objects.filter(~Q(btb_lc__parent_file=F('old_finance_budget__file')),)
                total_lc_value_local_sum = sum(btb.lc_value['total_lc_value'] for btb in back_to_back_models.BTBLCs.objects.filter(parent_file=file,finance_file=file,lc_type='office'))
                total_lc_value_sum_for=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file,btb_lc__finance_file=file,old_request__parent_file=file).aggregate(total=Sum('value'))['total']
                total_lc_value_fabric_btb=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file,btb_lc__finance_file=file,old_request__parent_file=file,btb_lc__goods_type='fabric').exclude(btb_lc__lc_type='office').aggregate(total=Sum('value'))['total'] or 0
                total_lc_value_acc_btb=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file,btb_lc__finance_file=file,old_request__parent_file=file,btb_lc__goods_type='accessories').aggregate(total=Sum('value'))['total'] or 0
                total_lc_value_sum_form=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file,).exclude(old_request__parent_file=file).aggregate(total=Sum('value'))['total']
                file_btb_lc_allowed_value=((((file.value)-((file.value/100)*2)))/100)*file.allowed_btb_lc_percent
                fabric_lc_value= (file_btb_lc_allowed_value/100)*70
                acc_lc_value= (file_btb_lc_allowed_value/100)*30
                data = defaultdict(lambda: {
                        'costing_value': 0,
                        'fabrics_value': 0,
                        'accessories_value': 0,
                        'total_btb_opened': 0,
                        'btb_balance':0
                        
                    })
                grand_lend_to_other_order_same=0
                grand_lend_to_from_order_same=0
                grand_lend_to_other_file=0
                grand_lend_from_other_file=0
                grand_order_wise_self_costing_value=0
                fabric_total_costing=0
                accessories_total_costing=0
                total_fabric_btb_opened_value=0
                total_accessories_btb_opened_value=0
                grand_total_balance=0
                grand_order_wise_btb_financed_fabric=0
                grand_order_wise_btb_financed_acc=0
                order_obj=files_models.BacklogBudgets.objects.filter(file=file).order_by('order_no')

                total_cash_payment_obj=files_models.BacklogPI.objects.filter(file=file,cash_payment_old_pi__isnull=False,payment_type='cash',)
                grand_total_cash_payment=0
                for cash_payment in total_cash_payment_obj:
                    grand_total_cash_payment+=cash_payment.pi_value
                summary_data =[]
                for order in order_obj:
                    order_wise_btb_obj_self_costing = back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order),Q(old_finance_budget=order)) 
                    order_wise_self_costing_value=0
                    for order_wise_costnig in order_wise_btb_obj_self_costing:
                        order_wise_self_costing_value+=order_wise_costnig.value
                    grand_order_wise_self_costing_value+=order_wise_self_costing_value
                    order_wise_btb_obj_for = back_to_back_models.LCOpenedRequests.objects.filter(~Q(old_request__parent_order=order),Q(old_finance_budget=order),Q(old_parent_budget__file = order.file) )
                    order_wise_value=0
                    # print('order_wise_btb_obj_for',len(order_wise_btb_obj_for),order.order_no)
                    for order_wise in order_wise_btb_obj_for:
                        order_wise_value+=order_wise.value
                    grand_lend_to_other_order_same+=order_wise_value

                    order_wise_btb_financed_obj=back_to_back_models.LCOpenedRequests.objects.filter(Q(old_finance_budget=order))
                    order_wise_btb_financed_fabric=order_wise_btb_financed_obj.filter(btb_lc__goods_type='fabric').aggregate(total_value=Sum('value'))['total_value'] or 0
                    grand_order_wise_btb_financed_fabric+=order_wise_btb_financed_fabric
                    order_wise_btb_financed_acc=order_wise_btb_financed_obj.filter(~Q(btb_lc__goods_type='fabric')).aggregate(total_value=Sum('value'))['total_value'] or 0
                    grand_order_wise_btb_financed_acc+=order_wise_btb_financed_acc
                    total_order_wise_btb_financed=order_wise_btb_financed_acc+order_wise_btb_financed_fabric
                    order_wise_btb_obj_from = back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order),~Q(old_finance_budget=order),Q(old_finance_budget__file = order.file) )
                    order_wise_value_from=0
                    for order_wise_form in order_wise_btb_obj_from:
                        order_wise_value_from+=order_wise_form.value
                    
                    grand_lend_to_from_order_same+=order_wise_value_from
                    order_wise_btb_other_file_obj_for= back_to_back_models.LCOpenedRequests.objects.filter(~Q(old_request__parent_order=order),Q(old_finance_budget=order),~Q(old_parent_budget__file = order.file),)
                    order_wise_value_other_file=0
                    # print('order_wise_btb_other_file_obj_for',order_wise_btb_other_file_obj_for)
                    for order_wise_file_obj_for in order_wise_btb_other_file_obj_for:
                        order_wise_value_other_file+=order_wise_file_obj_for.value
                    grand_lend_to_other_file+=order_wise_value_other_file
                    order_wise_btb_other_file_obj_form=back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order),~Q(old_finance_budget=order),~Q(old_finance_budget__file = order.file) )
                    order_wise_value_other_file_form=0
                    for order_wise_file_obj_form in order_wise_btb_other_file_obj_form:
                        order_wise_value_other_file_form+=order_wise_file_obj_form.value
                    grand_lend_from_other_file+=order_wise_value_other_file_form
                    # total_costing_value=files_models.BacklogBudgetCosting.objects.filter(order_no=order).aggregate(total=Sum('costing_value'))['total'] or 0
                    total_costing_value = sum(obj.costing_value for obj in files_models.BacklogBudgetCosting.objects.filter(order_no=order))
                    cash_payment_obj=files_models.BacklogPI.objects.filter(file=file,cash_payment_old_pi__isnull=False,payment_type='cash',order_no=order)
                    order_wise_total_payment=0
                    for obj in cash_payment_obj:
                        order_wise_total_payment+=obj.pi_value
                    balance= total_costing_value - (order_wise_self_costing_value+order_wise_value+order_wise_value_other_file+ order_wise_total_payment)
                    
                    grand_total_balance+=balance
                    all_costings = files_models.BacklogBudgetCosting.objects.filter(order_no=order)
                    if len(all_costings) == 0:
                        order_key = order.order_no
                        if order_key not in data:
                            data[order_key] = {
                                'order_no': order,
                                'costing_value': 0,
                                'fabrics_value': 0,
                                'fabrics_btb_value': 0,
                                'accessories_value': 0,
                                'accessories_btb_value': 0,
                                'order_wise_btb_financed_fabric':order_wise_btb_financed_fabric,
                                'order_wise_btb_financed_acc':order_wise_btb_financed_acc,
                                'order_wise_btb_financed':order_wise_btb_financed_acc+order_wise_btb_financed_fabric,
                                'balance': balance,
                                'order_wise_total_payment': order_wise_total_payment,
                                'order_wise_total_btb_opened':0,
                                'order_wise_lend':order_wise_value,
                                'order_wise_lend_from':order_wise_value_from,
                                'order_wise_value_other_file':order_wise_value_other_file,
                                'order_wise_value_other_file_form':order_wise_value_other_file_form,
                                'order_wise_self_costing_value':order_wise_self_costing_value,
                            }
                        data[order_key]['order_no'] = order
                    btb_lc_list_all=[]
                    for costing in all_costings:
                        pi_obj=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing).values_list('pi',flat=True).distinct()
                        order_key = order.order_no
                        if order_key not in data:
                            data[order_key] = {
                                'order_no': order,
                                'costing_value': 0,
                                'fabrics_value': 0,
                                'fabrics_btb_value': 0,
                                'balance': 0,
                                'order_wise_total_payment': 0,
                                'accessories_value': 0,
                                'accessories_btb_value': 0,
                                'order_wise_total_btb_opened':0,
                                'order_wise_btb_financed_fabric':0,
                                'order_wise_btb_financed_acc':0,
                                'order_wise_btb_financed':0,
                                'order_wise_lend':0,
                                'order_wise_lend_from':0,
                                'order_wise_value_other_file':0,
                                'order_wise_value_other_file_form':0,
                            }
                        data[order_key]['order_no'] = order
                    

                        # print('balance',balance)
                        data[order_key]['costing_value'] += costing.costing_value
                        pi_id_list=files_models.BacklogPI.objects.filter(id__in=list(pi_obj)).values_list('id',flat=True)
                        btb_lc_obj = back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(pi_id_list))
                        total=0
                        for btb_lc in btb_lc_obj:
                            # total+=btb_lc.btb_lc.lc_value['total_lc_value']
                            if btb_lc.btb_lc_id not in btb_lc_list_all: 

                                total+=btb_lc.value
                                btb_lc_list_all.append(btb_lc.btb_lc_id)
                        if costing.material_type == 'fabrics':
                            data[order_key]['fabrics_value'] += costing.costing_value
                            data[order_key]['fabrics_btb_value'] += total
                            fabric_total_costing += costing.costing_value
                            total_fabric_btb_opened_value+=total
                        elif costing.material_type == 'accessories' or costing.material_type == 'wash':
                            data[order_key]['accessories_value'] += costing.costing_value
                            data[order_key]['accessories_btb_value'] += total
                            total_accessories_btb_opened_value+=total
                            accessories_total_costing += costing.costing_value
                        data[order_key]['order_wise_btb_financed']=total_order_wise_btb_financed
                        data[order_key]['order_wise_btb_financed_acc']=order_wise_btb_financed_acc
                        data[order_key]['order_wise_btb_financed_fabric']=order_wise_btb_financed_fabric
                        data[order_key]['balance']=balance
                        data[order_key]['order_wise_total_payment']=order_wise_total_payment
                        data[order_key]['order_wise_lend']=order_wise_value
                        data[order_key]['order_wise_lend_from']=order_wise_value_from
                        data[order_key]['order_wise_value_other_file']=order_wise_value_other_file
                        data[order_key]['order_wise_value_other_file_form']=order_wise_value_other_file_form
                        data[order_key]['order_wise_self_costing_value']=order_wise_self_costing_value
                        data[order_key]['order_wise_total_btb_opened']+=total
                        data[order_key]['order_wise_balance'] = data[order_key]['costing_value'] - data[order_key]['order_wise_total_btb_opened']
                        data[order_key]['total_btb_opened']=total_lc_value_sum
                        data[order_key]['total_expense']=total_lc_value_sum+grand_total_cash_payment
                        data[order_key]['btb_balance']=file_btb_lc_allowed_value-(total_lc_value_sum+grand_total_cash_payment)
                        data[order_key]['total_lc_value_sum_for']=total_lc_value_sum_for
                        data[order_key]['total_lc_value_sum_form']=total_lc_value_sum_form
                        data[order_key]['total_lc_value_sum_other']=total_lc_value_sum_other
                        # data[order_key]['per']=per
                        data[order_key]['total_lc_value_local_sum']=total_lc_value_local_sum
                        data[order_key]['file_btb_lc_allowed_value']=file_btb_lc_allowed_value
                        data[order_key]['fabric_lc_value']=fabric_lc_value
                        data[order_key]['acc_lc_value']=acc_lc_value
                        data[order_key]['total_lc_value_fabric_btb']=total_lc_value_fabric_btb
                        data[order_key]['total_lc_value_acc_btb']=total_lc_value_acc_btb
                    summary_data = list(data.values())

                if file.value:
                    per_2 = (( (grand_order_wise_btb_financed_acc or 0) + (grand_order_wise_btb_financed_fabric or 0) + grand_total_cash_payment)  / ((file.value)-((file.value/100)*2))) * 100
                    per = (( (grand_order_wise_btb_financed_acc or 0) + (grand_order_wise_btb_financed_fabric or 0))  / ((file.value)-((file.value/100)*2))) * 100
                else:
                    per=0
                    per_2=0
                # print('fabric_group',fabric_group)  
                context = {
                    'grand_total_cash_payment':grand_total_cash_payment,
                    'file_value':file.value,
                    'per_2':per_2,
                    'commission_2_percent':(file.value/100)*2,
                    'actual_file_value':((file.value)-((file.value/100)*2)),
                    'grand_order_wise_btb_financed_fabric':grand_order_wise_btb_financed_fabric,
                    'grand_order_wise_btb_financed_acc':grand_order_wise_btb_financed_acc,
                    'grand_order_wise_btb_financed':grand_order_wise_btb_financed_acc+grand_order_wise_btb_financed_fabric,
                    'wrong_pis_obj':wrong_pis_obj,
                    'grand_total_order_wise_btb_open_this_file':grand_order_wise_self_costing_value+grand_lend_to_other_order_same+grand_lend_to_other_file,
                    'order_wise_grand_total_balance':grand_total_balance,
                    'grand_total_btb_opend':total_fabric_btb_opened_value+total_accessories_btb_opened_value,
                    'grand_lend_to_other_order_same':grand_lend_to_other_order_same,
                    'grand_lend_to_from_order_same':grand_lend_to_from_order_same,
                    'grand_lend_to_other_file':grand_lend_to_other_file,
                    'grand_lend_from_other_file':grand_lend_from_other_file,
                    'grand_order_wise_self_costing_value':grand_order_wise_self_costing_value,
                    'summary_data':summary_data,
                    'total_fabric_btb_opened_value':total_fabric_btb_opened_value,
                    'total_accessories_btb_opened_value':total_accessories_btb_opened_value,
                    'total_costing':total_costing,
                    'grand_order_wise_balance':total_costing-(total_fabric_btb_opened_value+total_accessories_btb_opened_value),
                    'fabric_total_costing':fabric_total_costing,
                    'accessories_total_costing':accessories_total_costing,
                    'fabric_total':fabric_total,
                    'accessories_total':accessories_total,
                    'wash_total':wash_total,
                    'print_total':print_total,
                    'embroidery_total':embroidery_total,
                    'total_lc_value_sum':total_lc_value_sum,
                    'total_lc_value_sum_for':total_lc_value_sum_for,
                    'total_lc_value_sum_form':total_lc_value_sum_form,
                    'unique_orders':unique_orders,
                    'per':per,
                    'form': form,
                    'file': file,
                    'fabric_group': fabric_group.items(),
                    'accessories_group': accessories_group.items(),
                    'wash_group': wash_group.items(),
                    'embroidery_group': embroidery_group.items(),
                    'print_group': print_group.items(),
                    'total_fabric_costing': total_fabric_costing,
                    'total_accessories_costing': total_accessories_costing,
                    'total_embroidery_costing': total_embroidery_costing,
                    'total_wash_costing': total_wash_costing,
                    'total_print_costing': total_print_costing,
                    'material_test_costing': material_test_costing,
                    'total_fabric_pi_value': total_fabric_pi_value,
                    'total_accessories_pi_value': total_accessories_pi_value,
                    'total_wash_pi_value': total_wash_pi_value,
                    'total_print_pi_value': total_print_pi_value,
                    'total_embroidery_pi_value': total_embroidery_pi_value,
                    'total_material_pi_value': total_material_pi_value,
                    'total_fabric_btb_value': total_fabric_btb_value,
                    'total_accessories_btb_value': total_accessories_btb_value,
                    'total_wash_btb_value': total_wash_btb_value,
                    'total_print_btb_value': total_print_btb_value,
                    'total_embroidery_btb_value': total_embroidery_btb_value,
                    'total_material_btb_value': total_material_btb_value,
                    'total_form_costing_value': total_form_costing_value,
                    'total_form_pi_value': total_form_pi_value,
                    'total_form_btb_value': total_form_btb_value,
                    'grand_total_costing_value': total_fabric_costing + total_accessories_costing + total_wash_costing + total_embroidery_costing + total_print_costing + total_form_costing_value,
                    'grand_total_balance': total_form_balance + total_fabric_btb_balance + total_accessories_btb_balance + total_wash_btb_balance + total_embroidery_btb_balance + total_print_btb_balance,
                    'grand_total_btb_opened': total_fabric_btb_opened + total_accessories_btb_opened + total_wash_btb_opened + total_embroidery_btb_opened + total_print_btb_opened + total_form_btb_opened,
                    # 'grand_total_btb_opened':(total_fabric_btb_value + total_accessories_btb_value + total_wash_btb_value + total_embroidery_btb_value + total_print_btb_value + total_form_btb_value) -temp_total_btb_open,
                    'grand_total_pi_value': total_fabric_pi_value + total_accessories_pi_value + total_wash_pi_value + total_embroidery_pi_value + total_print_pi_value + total_form_pi_value,
                    'grand_total_btb_value': total_fabric_btb_value + total_accessories_btb_value + total_wash_btb_value + total_embroidery_btb_value + total_print_btb_value + total_form_btb_value,
                    'form_object':form_object,
                    'form_balance': form_balance,
                    'total_form_balance': total_form_balance,
                    'total_form_btb_opened': total_form_btb_opened,
                    'total_fabric_btb_opened': total_fabric_btb_opened,
                    'total_accessories_btb_opened': total_accessories_btb_opened,
                    'total_wash_btb_opened': total_wash_btb_opened,
                    'total_embroidery_btb_opened': total_embroidery_btb_opened,
                    'total_print_btb_opened': total_print_btb_opened,
                    'total_fabric_btb_balance': total_fabric_btb_balance,
                    'total_accessories_btb_balance': total_accessories_btb_balance,
                    'total_wash_btb_balance': total_wash_btb_balance,
                    'total_embroidery_btb_balance': total_embroidery_btb_balance,
                    'total_print_btb_balance': total_print_btb_balance,
                    'avl_bal_allowed_btb_total_expense_costing_balance':summary_data[0]['btb_balance']-grand_total_balance
                    
                }
                return render(request, 'f_nd_b_app/report/calculation_report.html', context)

        return render(request, 'f_nd_b_app/report/calculation_report.html', {'form': form})
    
    # if user_obj.user_type == "dept_admin":
        form = report_forms.ConsignmentForm()
        if request.method == "POST":
            form = report_forms.ConsignmentForm(request.POST)
            form.fields['file'].queryset=files_models.Files.objects.filter(department=user_obj.department)
            
            if form.is_valid():
                file = form.cleaned_data['file']
                fabric_group = defaultdict(list)
                accessories_group = defaultdict(list)
                wash_group = defaultdict(list)
                embroidery_group = defaultdict(list)
                print_group = defaultdict(list)
                material_test_group = defaultdict(list)

                total_fabric_costing, total_accessories_costing, total_embroidery_costing, total_wash_costing, total_print_costing, material_test_costing = 0, 0, 0, 0, 0, 0
                total_fabric_pi_value, total_accessories_pi_value, total_embroidery_pi_value, total_wash_pi_value, total_print_pi_value, total_material_pi_value = 0, 0, 0, 0, 0, 0
                total_fabric_btb_value, total_accessories_btb_value, total_embroidery_btb_value, total_wash_btb_value, total_print_btb_value, total_material_btb_value = 0, 0, 0, 0, 0, 0

                total_fabric_btb_opened, total_accessories_btb_opened, total_embroidery_btb_opened, total_wash_btb_opened, total_print_btb_opened, total_material_btb_opened = 0, 0, 0, 0, 0, 0
                total_fabric_btb_balance, total_accessories_btb_balance, total_embroidery_btb_balance, total_wash_btb_balance, total_print_btb_balance, total_material_btb_balance = 0, 0, 0, 0, 0, 0


                backlog_costing_obj = files_models.BacklogBudgetCosting.objects.filter(parent_file=file).order_by('order_no__order_no')
                temp_total_btb_open=0
                for backlog_costing in backlog_costing_obj:
                    pi_obj=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=backlog_costing).values_list('pi',flat=True).distinct()
                    backlog_pis = files_models.BacklogPI.objects.filter(
                        id__in=list(pi_obj)
                    ).select_related('parent_order', 'supplier',)
                    backlog_pis_id = files_models.BacklogPI.objects.filter(
                        id__in=list(pi_obj)
                    ).values_list('id',flat=True)
                    btb_lc_relation_obj = back_to_back_models.LCOpenedRequests.objects.filter(
                            old_request__id__in=list(backlog_pis_id)
                        )
                    total_btb_value=0
                    for btb_value in btb_lc_relation_obj:
                        total_btb_value+=btb_value.value

                    material_type = str(backlog_costing.material_type)
                    if material_type == '1' or material_type == 'fabrics':
                        total_fabric_costing += backlog_costing.costing_value
                        total_fabric_btb_balance += backlog_costing.costing_value-total_btb_value
                    elif material_type == 'accessories' or material_type == 'material_test':
                        total_accessories_costing += backlog_costing.costing_value
                        total_accessories_btb_balance += backlog_costing.costing_value-total_btb_value
                    elif material_type == 'wash':
                        total_wash_costing += backlog_costing.costing_value
                        total_wash_btb_balance += backlog_costing.costing_value-total_btb_value
                    elif material_type == 'embroidery':
                        total_embroidery_costing += backlog_costing.costing_value
                        total_embroidery_btb_balance += backlog_costing.costing_value-total_btb_value
                    elif material_type == 'print':
                        total_print_costing += backlog_costing.costing_value
                        total_print_btb_balance += backlog_costing.costing_value-total_btb_value
                    if not backlog_pis.exists():
                        row = {
                            'costing': backlog_costing,
                            'backlog_pi': None,
                            'btb_lc': None,
                            'cash_payment': None,
                            'btb_value': 0,
                            'balance': backlog_costing.costing_value,
                            'pi_btb_balance': 0
                        }

                        parent_order = backlog_costing.order_no  # Or any placeholder if needed
                        if material_type == '1' or material_type == 'fabrics':
                            fabric_group[parent_order].append(row)
                        elif material_type == 'accessories' or material_type == 'material_test':
                            accessories_group[parent_order].append(row)
                        elif material_type == 'wash':
                            wash_group[parent_order].append(row)
                        elif material_type == 'embroidery':
                            embroidery_group[parent_order].append(row)
                        elif material_type == 'print':
                            print_group[parent_order].append(row)
                        continue  # Skip the rest of the loop for this item
                    backlog_pis_id = files_models.BacklogPI.objects.filter(
                        id__in=list(pi_obj)
                    ).values_list('id',flat=True)
                    btb_lc_relation_obj = back_to_back_models.LCOpenedRequests.objects.filter(
                            old_request__id__in=list(backlog_pis_id)
                        )
             
                    total_btb_value=0
                    for btb_value in btb_lc_relation_obj:
                        total_btb_value+=btb_value.value
                    
                    for backlog_pi in backlog_pis:
                        btb_lc_relation = back_to_back_models.LCOpenedRequests.objects.filter(
                            old_request=backlog_pi
                        ).select_related('btb_lc').first()
                        #total_btb_opened += btb_lc_relation.value
                        #total_btb_balance = btb_lc_relation.value-btb_lc_relation.old_request.pi_value
                        cash_payment_obj=None
                        if backlog_pi.payment_type == "cash":
                            
                            cash_payment_obj=back_to_back_models.CashPaymentPI.objects.filter(pi=backlog_pi).first()
                        btb_status=False
                        other_btb_status=False
                        btb_value = btb_lc_relation.value if btb_lc_relation else 0
                        if btb_lc_relation and btb_lc_relation.btb_lc:
                            
                            btb_lc_relation_temp = back_to_back_models.LCOpenedRequests.objects.filter(
                                btb_lc=btb_lc_relation.btb_lc
                            )
                            
                            for temp in btb_lc_relation_temp:
                                if temp.old_request and temp.old_request.parent_file != file:
                                    other_btb_status=True
                                    btb_value = btb_lc_relation.btb_lc.lc_value['total_lc_value']
                                    continue
                            
                            if btb_lc_relation.btb_lc.parent_file != file:
                                btb_status = True
                                # temp_total_btb_open+=btb_lc_relation.btb_lc.lc_value['total_lc_value']
                        # btb_value = btb_lc_relation.value if btb_lc_relation else 0
                        pi_btb_balance = btb_lc_relation.value - btb_lc_relation.old_request.pi_value if btb_lc_relation and btb_lc_relation.old_request else 0
                        row = {
                            'costing': backlog_costing,
                            'backlog_pi': backlog_pi,
                            'btb_lc': btb_lc_relation,
                            'cash_payment': cash_payment_obj,
                            'btb_value': btb_value,
                            'balance': backlog_costing.costing_value-total_btb_value,
                            'pi_btb_balance': pi_btb_balance,
                            'btb_status':btb_status,
                            'other_btb_status':other_btb_status
                        }

                        material_type = str(backlog_pi.material_type)
                        parent_order = backlog_pi.parent_order

                        if material_type == '1' or material_type == 'fabrics':
                            fabric_group[parent_order].append(row)
                            total_fabric_pi_value += backlog_pi.pi_value
                            total_fabric_btb_value += btb_value
                            if btb_lc_relation:
                                if btb_lc_relation.btb_lc.parent_file == file:
                                    total_fabric_btb_opened +=btb_value
                           
                        elif material_type == 'accessories' or material_type == 'material_test':
                            accessories_group[parent_order].append(row)
                            #total_accessories_costing += backlog_costing.costing_value
                            total_accessories_pi_value += backlog_pi.pi_value
                            total_accessories_btb_value += btb_value
                            if btb_lc_relation:
                                if btb_lc_relation.btb_lc.parent_file == file:
                                    total_accessories_btb_opened += btb_value
                            
                        elif material_type == 'wash':
                            wash_group[parent_order].append(row)
                            #total_wash_costing += backlog_costing.costing_value
                            total_wash_pi_value += backlog_pi.pi_value
                            total_wash_btb_value += btb_value
                            if btb_lc_relation:
                                total_wash_btb_opened += btb_lc_relation.value if btb_lc_relation else 0
                            
                        elif material_type == 'embroidery':
                            embroidery_group[parent_order].append(row)
                            #total_embroidery_costing += backlog_costing.costing_value
                            total_embroidery_pi_value += backlog_pi.pi_value
                            total_embroidery_btb_value += btb_value
                            total_embroidery_btb_opened += btb_lc_relation.value if btb_lc_relation else 0
                            
                        elif material_type == 'print':
                            print_group[parent_order].append(row)
                            #total_print_costing += backlog_costing.costing_value
                            total_print_pi_value += backlog_pi.pi_value
                            total_print_btb_value += btb_value

                            total_print_btb_opened += btb_lc_relation.value if btb_lc_relation else 0
                        
                form_object = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file).exclude(old_request__parent_file = file)
                total_form_costing_value, total_form_pi_value, total_form_btb_value = 0, 0, 0
                total_form_balance, total_form_btb_opened ,form_balance= 0, 0,0
                for object in form_object:

#                     form_balance = object.old_request.backlog_budget_costing['costing_value'] - object.value

                    if object.old_request and object.old_request.backlog_budget_costing:
                        form_balance = object.old_request.backlog_budget_costing['costing_value'] - object.value
                    else:
                        form_balance=0

                    total_form_balance += form_balance
                    total_form_btb_opened += object.value
                    if object.old_request and object.old_request.backlog_budget_costing:
                        total_form_costing_value += object.old_request.backlog_budget_costing['costing_value']
                    if object.old_request:
                        total_form_pi_value += object.old_request.pi_value
                    total_form_btb_value += object.btb_lc.value
                

                backlog_budget_items = files_models.BacklogBudgetCosting.objects.filter(parent_file=file)
                unique_orders = backlog_budget_items.values('order_no').distinct().count()
                # total_costing = files_models.BacklogBudgetCosting.objects.filter(parent_file=file).aggregate(total=Sum('costing_value'))['total']
               
                # fabric_total = files_models.BacklogBudgetCosting.objects.filter(material_type='fabrics',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                # accessories_total = files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                # wash_total = files_models.BacklogBudgetCosting.objects.filter(material_type='wash',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                # print_total = files_models.BacklogBudgetCosting.objects.filter(material_type='print',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                # embroidery_total = files_models.BacklogBudgetCosting.objects.filter(material_type='embroidery',parent_file=file).aggregate(total=Sum('costing_value'))['total']
                total_costing = sum(c.costing_value for c in files_models.BacklogBudgetCosting.objects.filter(parent_file=file))
                qs = files_models.BacklogBudgetCosting.objects.filter(parent_file=file)

                fabric_total = sum(x.costing_value for x in qs if x.material_type == 'fabrics')
                accessories_total = sum(x.costing_value for x in qs if x.material_type == 'accessories')
                wash_total = sum(x.costing_value for x in qs if x.material_type == 'wash')
                print_total = sum(x.costing_value for x in qs if x.material_type == 'print')
                embroidery_total = sum(x.costing_value for x in qs if x.material_type == 'embroidery')
                total_lc_value_sum_other=back_to_back_models.LCOpenedRequests.objects.filter(old_request__parent_file=file).exclude(btb_lc__parent_file=file,btb_lc__finance_file=file,).aggregate(total=Sum('value'))['total']
                total_lc_value_sum = sum(btb.lc_value['total_lc_value'] for btb in back_to_back_models.BTBLCs.objects.filter(parent_file=file))

                wrong_pis_obj=back_to_back_models.LCOpenedRequests.objects.filter(~Q(btb_lc__parent_file=F('old_finance_budget__file')),)
                total_lc_value_local_sum = sum(btb.lc_value['total_lc_value'] for btb in back_to_back_models.BTBLCs.objects.filter(parent_file=file,finance_file=file,lc_type='office'))
                total_lc_value_sum_for=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file,btb_lc__finance_file=file,old_request__parent_file=file).aggregate(total=Sum('value'))['total']
                total_lc_value_fabric_btb=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file,btb_lc__finance_file=file,old_request__parent_file=file,btb_lc__goods_type='fabric').exclude(btb_lc__lc_type='office').aggregate(total=Sum('value'))['total'] or 0
                total_lc_value_acc_btb=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file,btb_lc__finance_file=file,old_request__parent_file=file,btb_lc__goods_type='accessories').aggregate(total=Sum('value'))['total'] or 0
                total_lc_value_sum_form=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc__parent_file=file,).exclude(old_request__parent_file=file).aggregate(total=Sum('value'))['total']
                file_btb_lc_allowed_value=((((file.value)-((file.value/100)*2)))/100)*file.allowed_btb_lc_percent
                fabric_lc_value= (file_btb_lc_allowed_value/100)*70
                acc_lc_value= (file_btb_lc_allowed_value/100)*30
                data = defaultdict(lambda: {
                        'costing_value': 0,
                        'fabrics_value': 0,
                        'accessories_value': 0,
                        'total_btb_opened': 0,
                        'btb_balance':0
                        
                    })
                grand_lend_to_other_order_same=0
                grand_lend_to_from_order_same=0
                grand_lend_to_other_file=0
                grand_lend_from_other_file=0
                grand_order_wise_self_costing_value=0
                fabric_total_costing=0
                accessories_total_costing=0
                total_fabric_btb_opened_value=0
                total_accessories_btb_opened_value=0
                grand_total_balance=0
                grand_order_wise_btb_financed_fabric=0
                grand_order_wise_btb_financed_acc=0
                order_obj=files_models.BacklogBudgets.objects.filter(file=file).order_by('order_no')

                total_cash_payment_obj=files_models.BacklogPI.objects.filter(file=file,cash_payment_old_pi__isnull=False,payment_type='cash',)
                grand_total_cash_payment=0
                for cash_payment in total_cash_payment_obj:
                    grand_total_cash_payment+=cash_payment.pi_value
                summary_data =[]
                for order in order_obj:
                    order_wise_btb_obj_self_costing = back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order),Q(old_finance_budget=order)) 
                    order_wise_self_costing_value=0
                    for order_wise_costnig in order_wise_btb_obj_self_costing:
                        order_wise_self_costing_value+=order_wise_costnig.value
                    grand_order_wise_self_costing_value+=order_wise_self_costing_value
                    order_wise_btb_obj_for = back_to_back_models.LCOpenedRequests.objects.filter(~Q(old_request__parent_order=order),Q(old_finance_budget=order),Q(old_parent_budget__file = order.file) )
                    order_wise_value=0
                    # print('order_wise_btb_obj_for',len(order_wise_btb_obj_for),order.order_no)
                    for order_wise in order_wise_btb_obj_for:
                        order_wise_value+=order_wise.value
                    grand_lend_to_other_order_same+=order_wise_value

                    order_wise_btb_financed_obj=back_to_back_models.LCOpenedRequests.objects.filter(Q(old_finance_budget=order))
                    order_wise_btb_financed_fabric=order_wise_btb_financed_obj.filter(btb_lc__goods_type='fabric').aggregate(total_value=Sum('value'))['total_value'] or 0
                    grand_order_wise_btb_financed_fabric+=order_wise_btb_financed_fabric
                    order_wise_btb_financed_acc=order_wise_btb_financed_obj.filter(~Q(btb_lc__goods_type='fabric')).aggregate(total_value=Sum('value'))['total_value'] or 0
                    grand_order_wise_btb_financed_acc+=order_wise_btb_financed_acc
                    total_order_wise_btb_financed=order_wise_btb_financed_acc+order_wise_btb_financed_fabric
                    order_wise_btb_obj_from = back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order),~Q(old_finance_budget=order),Q(old_finance_budget__file = order.file) )
                    order_wise_value_from=0
                    for order_wise_form in order_wise_btb_obj_from:
                        order_wise_value_from+=order_wise_form.value
                    
                    grand_lend_to_from_order_same+=order_wise_value_from
                    order_wise_btb_other_file_obj_for= back_to_back_models.LCOpenedRequests.objects.filter(~Q(old_request__parent_order=order),Q(old_finance_budget=order),~Q(old_parent_budget__file = order.file),)
                    order_wise_value_other_file=0
                    # print('order_wise_btb_other_file_obj_for',order_wise_btb_other_file_obj_for)
                    for order_wise_file_obj_for in order_wise_btb_other_file_obj_for:
                        order_wise_value_other_file+=order_wise_file_obj_for.value
                    grand_lend_to_other_file+=order_wise_value_other_file
                    order_wise_btb_other_file_obj_form=back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order),~Q(old_finance_budget=order),~Q(old_finance_budget__file = order.file) )
                    order_wise_value_other_file_form=0
                    for order_wise_file_obj_form in order_wise_btb_other_file_obj_form:
                        order_wise_value_other_file_form+=order_wise_file_obj_form.value
                    grand_lend_from_other_file+=order_wise_value_other_file_form
                    # total_costing_value=files_models.BacklogBudgetCosting.objects.filter(order_no=order).aggregate(total=Sum('costing_value'))['total'] or 0
                    total_costing_value = sum(obj.costing_value for obj in files_models.BacklogBudgetCosting.objects.filter(order_no=order))
                    cash_payment_obj=files_models.BacklogPI.objects.filter(file=file,cash_payment_old_pi__isnull=False,payment_type='cash',order_no=order)
                    order_wise_total_payment=0
                    for obj in cash_payment_obj:
                        order_wise_total_payment+=obj.pi_value
                    balance= total_costing_value - (order_wise_self_costing_value+order_wise_value+order_wise_value_other_file+ order_wise_total_payment)
                    
                    grand_total_balance+=balance
                    all_costings = files_models.BacklogBudgetCosting.objects.filter(order_no=order)
                    if len(all_costings) == 0:
                        order_key = order.order_no
                        if order_key not in data:
                            data[order_key] = {
                                'order_no': order,
                                'costing_value': 0,
                                'fabrics_value': 0,
                                'fabrics_btb_value': 0,
                                'accessories_value': 0,
                                'accessories_btb_value': 0,
                                'order_wise_btb_financed_fabric':order_wise_btb_financed_fabric,
                                'order_wise_btb_financed_acc':order_wise_btb_financed_acc,
                                'order_wise_btb_financed':order_wise_btb_financed_acc+order_wise_btb_financed_fabric,
                                'balance': balance,
                                'order_wise_total_payment': order_wise_total_payment,
                                'order_wise_total_btb_opened':0,
                                'order_wise_lend':order_wise_value,
                                'order_wise_lend_from':order_wise_value_from,
                                'order_wise_value_other_file':order_wise_value_other_file,
                                'order_wise_value_other_file_form':order_wise_value_other_file_form,
                                'order_wise_self_costing_value':order_wise_self_costing_value,
                            }
                        data[order_key]['order_no'] = order
                    btb_lc_list_all=[]
                    for costing in all_costings:
                        pi_obj=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing).values_list('pi',flat=True).distinct()
                        order_key = order.order_no
                        if order_key not in data:
                            data[order_key] = {
                                'order_no': order,
                                'costing_value': 0,
                                'fabrics_value': 0,
                                'fabrics_btb_value': 0,
                                'balance': 0,
                                'order_wise_total_payment': 0,
                                'accessories_value': 0,
                                'accessories_btb_value': 0,
                                'order_wise_total_btb_opened':0,
                                'order_wise_btb_financed_fabric':0,
                                'order_wise_btb_financed_acc':0,
                                'order_wise_btb_financed':0,
                                'order_wise_lend':0,
                                'order_wise_lend_from':0,
                                'order_wise_value_other_file':0,
                                'order_wise_value_other_file_form':0,
                            }
                        data[order_key]['order_no'] = order
                    

                        # print('balance',balance)
                        data[order_key]['costing_value'] += costing.costing_value
                        pi_id_list=files_models.BacklogPI.objects.filter(id__in=list(pi_obj)).values_list('id',flat=True)
                        btb_lc_obj = back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(pi_id_list))
                        total=0
                        for btb_lc in btb_lc_obj:
                            # total+=btb_lc.btb_lc.lc_value['total_lc_value']
                            if btb_lc.btb_lc_id not in btb_lc_list_all: 

                                total+=btb_lc.value
                                btb_lc_list_all.append(btb_lc.btb_lc_id)
                        if costing.material_type == 'fabrics':
                            data[order_key]['fabrics_value'] += costing.costing_value
                            data[order_key]['fabrics_btb_value'] += total
                            fabric_total_costing += costing.costing_value
                            total_fabric_btb_opened_value+=total
                        elif costing.material_type == 'accessories' or costing.material_type == 'wash':
                            data[order_key]['accessories_value'] += costing.costing_value
                            data[order_key]['accessories_btb_value'] += total
                            total_accessories_btb_opened_value+=total
                            accessories_total_costing += costing.costing_value
                        data[order_key]['order_wise_btb_financed']=total_order_wise_btb_financed
                        data[order_key]['order_wise_btb_financed_acc']=order_wise_btb_financed_acc
                        data[order_key]['order_wise_btb_financed_fabric']=order_wise_btb_financed_fabric
                        data[order_key]['balance']=balance
                        data[order_key]['order_wise_total_payment']=order_wise_total_payment
                        data[order_key]['order_wise_lend']=order_wise_value
                        data[order_key]['order_wise_lend_from']=order_wise_value_from
                        data[order_key]['order_wise_value_other_file']=order_wise_value_other_file
                        data[order_key]['order_wise_value_other_file_form']=order_wise_value_other_file_form
                        data[order_key]['order_wise_self_costing_value']=order_wise_self_costing_value
                        data[order_key]['order_wise_total_btb_opened']+=total
                        data[order_key]['order_wise_balance'] = data[order_key]['costing_value'] - data[order_key]['order_wise_total_btb_opened']
                        data[order_key]['total_btb_opened']=total_lc_value_sum
                        data[order_key]['total_expense']=total_lc_value_sum+grand_total_cash_payment
                        data[order_key]['btb_balance']=file_btb_lc_allowed_value-(total_lc_value_sum+grand_total_cash_payment)
                        data[order_key]['total_lc_value_sum_for']=total_lc_value_sum_for
                        data[order_key]['total_lc_value_sum_form']=total_lc_value_sum_form
                        data[order_key]['total_lc_value_sum_other']=total_lc_value_sum_other
                        # data[order_key]['per']=per
                        data[order_key]['total_lc_value_local_sum']=total_lc_value_local_sum
                        data[order_key]['file_btb_lc_allowed_value']=file_btb_lc_allowed_value
                        data[order_key]['fabric_lc_value']=fabric_lc_value
                        data[order_key]['acc_lc_value']=acc_lc_value
                        data[order_key]['total_lc_value_fabric_btb']=total_lc_value_fabric_btb
                        data[order_key]['total_lc_value_acc_btb']=total_lc_value_acc_btb
                    summary_data = list(data.values())

                if file.value:
                    per_2 = (( (grand_order_wise_btb_financed_acc or 0) + (grand_order_wise_btb_financed_fabric or 0) + grand_total_cash_payment)  / ((file.value)-((file.value/100)*2))) * 100
                    per = (( (grand_order_wise_btb_financed_acc or 0) + (grand_order_wise_btb_financed_fabric or 0))  / ((file.value)-((file.value/100)*2))) * 100
                else:
                    per=0
                    per_2=0
                context = {
                    'grand_total_cash_payment':grand_total_cash_payment,
                    'file_value':file.value,
                    'per_2':per_2,
                    'commission_2_percent':(file.value/100)*2,
                    'actual_file_value':((file.value)-((file.value/100)*2)),
                    'grand_order_wise_btb_financed_fabric':grand_order_wise_btb_financed_fabric,
                    'grand_order_wise_btb_financed_acc':grand_order_wise_btb_financed_acc,
                    'grand_order_wise_btb_financed':grand_order_wise_btb_financed_acc+grand_order_wise_btb_financed_fabric,
                    'wrong_pis_obj':wrong_pis_obj,
                    'grand_total_order_wise_btb_open_this_file':grand_order_wise_self_costing_value+grand_lend_to_other_order_same+grand_lend_to_other_file,
                    'order_wise_grand_total_balance':grand_total_balance,
                    'grand_total_btb_opend':total_fabric_btb_opened_value+total_accessories_btb_opened_value,
                    'grand_lend_to_other_order_same':grand_lend_to_other_order_same,
                    'grand_lend_to_from_order_same':grand_lend_to_from_order_same,
                    'grand_lend_to_other_file':grand_lend_to_other_file,
                    'grand_lend_from_other_file':grand_lend_from_other_file,
                    'grand_order_wise_self_costing_value':grand_order_wise_self_costing_value,
                    'summary_data':summary_data,
                    'total_fabric_btb_opened_value':total_fabric_btb_opened_value,
                    'total_accessories_btb_opened_value':total_accessories_btb_opened_value,
                    'total_costing':total_costing,
                    'grand_order_wise_balance':total_costing-(total_fabric_btb_opened_value+total_accessories_btb_opened_value),
                    'fabric_total_costing':fabric_total_costing,
                    'accessories_total_costing':accessories_total_costing,
                    'fabric_total':fabric_total,
                    'accessories_total':accessories_total,
                    'wash_total':wash_total,
                    'print_total':print_total,
                    'embroidery_total':embroidery_total,
                    'total_lc_value_sum':total_lc_value_sum,
                    'total_lc_value_sum_for':total_lc_value_sum_for,
                    'total_lc_value_sum_form':total_lc_value_sum_form,
                    'unique_orders':unique_orders,
                    'per':per,
                    'form': form,
                    'file': file,
                    'fabric_group': fabric_group.items(),
                    'accessories_group': accessories_group.items(),
                    'wash_group': wash_group.items(),
                    'embroidery_group': embroidery_group.items(),
                    'print_group': print_group.items(),
                    'total_fabric_costing': total_fabric_costing,
                    'total_accessories_costing': total_accessories_costing,
                    'total_embroidery_costing': total_embroidery_costing,
                    'total_wash_costing': total_wash_costing,
                    'total_print_costing': total_print_costing,
                    'material_test_costing': material_test_costing,
                    'total_fabric_pi_value': total_fabric_pi_value,
                    'total_accessories_pi_value': total_accessories_pi_value,
                    'total_wash_pi_value': total_wash_pi_value,
                    'total_print_pi_value': total_print_pi_value,
                    'total_embroidery_pi_value': total_embroidery_pi_value,
                    'total_material_pi_value': total_material_pi_value,
                    'total_fabric_btb_value': total_fabric_btb_value,
                    'total_accessories_btb_value': total_accessories_btb_value,
                    'total_wash_btb_value': total_wash_btb_value,
                    'total_print_btb_value': total_print_btb_value,
                    'total_embroidery_btb_value': total_embroidery_btb_value,
                    'total_material_btb_value': total_material_btb_value,
                    'total_form_costing_value': total_form_costing_value,
                    'total_form_pi_value': total_form_pi_value,
                    'total_form_btb_value': total_form_btb_value,
                    'grand_total_costing_value': total_fabric_costing + total_accessories_costing + total_wash_costing + total_embroidery_costing + total_print_costing + total_form_costing_value,
                    'grand_total_balance': total_form_balance + total_fabric_btb_balance + total_accessories_btb_balance + total_wash_btb_balance + total_embroidery_btb_balance + total_print_btb_balance,
                    'grand_total_btb_opened': total_fabric_btb_opened + total_accessories_btb_opened + total_wash_btb_opened + total_embroidery_btb_opened + total_print_btb_opened + total_form_btb_opened,
                    # 'grand_total_btb_opened':(total_fabric_btb_value + total_accessories_btb_value + total_wash_btb_value + total_embroidery_btb_value + total_print_btb_value + total_form_btb_value) -temp_total_btb_open,
                    'grand_total_pi_value': total_fabric_pi_value + total_accessories_pi_value + total_wash_pi_value + total_embroidery_pi_value + total_print_pi_value + total_form_pi_value,
                    'grand_total_btb_value': total_fabric_btb_value + total_accessories_btb_value + total_wash_btb_value + total_embroidery_btb_value + total_print_btb_value + total_form_btb_value,
                    'form_object':form_object,
                    'form_balance': form_balance,
                    'total_form_balance': total_form_balance,
                    'total_form_btb_opened': total_form_btb_opened,
                    'total_fabric_btb_opened': total_fabric_btb_opened,
                    'total_accessories_btb_opened': total_accessories_btb_opened,
                    'total_wash_btb_opened': total_wash_btb_opened,
                    'total_embroidery_btb_opened': total_embroidery_btb_opened,
                    'total_print_btb_opened': total_print_btb_opened,
                    'total_fabric_btb_balance': total_fabric_btb_balance,
                    'total_accessories_btb_balance': total_accessories_btb_balance,
                    'total_wash_btb_balance': total_wash_btb_balance,
                    'total_embroidery_btb_balance': total_embroidery_btb_balance,
                    'total_print_btb_balance': total_print_btb_balance,
                    
                }
                return render(request, 'f_nd_b_app/report/calculation_report.html', context)

        return render(request, 'f_nd_b_app/report/calculation_report.html', {'form': form})
    


def old_budget_costing_report_views(request):
    # Determine user and filter queryset accordingly
    if request.user.is_superuser:
        files_qs = files_models.Files.objects.all()
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except f_nd_b_user_models.AccountAllUsers.DoesNotExist:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            files_qs = files_models.Files.objects.filter(department=user_obj.department)
        else:
            # For other user types, you can define your logic or deny access
            return render(request, 'permission_app/permission_denied/account_index.html')

    # Bind form with POST if available
    if request.method == "POST":
        form = report_forms.OldBudgetCostingForm(request.POST)
    else:
        form = report_forms.OldBudgetCostingForm()

    # Set queryset for parent_file field depending on user
    form.fields['parent_file'].queryset = files_qs

    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data['parent_file']
        order_no = form.cleaned_data['order_no']
        costing_queryset = files_models.BacklogBudgetCosting.objects.filter(parent_file=file, order_no=order_no)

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
        grand_total_actual_btb=back_to_back_models.LCOpenedRequests.objects.filter(old_finance_budget=order_no).aggregate(total_value=Sum('value'))['total_value'] or 0
        total_cash_payment_obj=files_models.BacklogPI.objects.filter(file=file,cash_payment_old_pi__isnull=False,payment_type='cash',)
        grand_total_cash_payment=0
        for cash_payment in total_cash_payment_obj:
            grand_total_cash_payment+=cash_payment.pi_value
        actual_balance=grand_total_costing-(grand_total_actual_btb+grand_total_cash_payment)
        context = {
            'form': form,
            'file': file,
            'order_no': order_no,
            'grouped_data': dict(grouped_data),
            'group_totals': dict(group_totals),
            'grand_total_costing': grand_total_costing,
            'grand_pi_value': grand_pi_value,
            'grand_balance': grand_balance,
            'actual_balance':actual_balance,
        }
        return render(request, 'f_nd_b_app/report/old_budget_report.html', context)

    return render(request, 'f_nd_b_app/report/old_budget_report.html', {'form': form})


def old_budget_order_wise_financed_report_views(request):
    if request.user.is_superuser:
        files_qs = files_models.Files.objects.all()
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except f_nd_b_user_models.AccountAllUsers.DoesNotExist:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            files_qs = files_models.Files.objects.filter(department=user_obj.department)
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    if request.method == "POST":
        form = report_forms.OldBudgetCostingForm(request.POST)
    else:
        form = report_forms.OldBudgetCostingForm()
    form.fields['parent_file'].queryset = files_qs

    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data['parent_file']
        order_no = form.cleaned_data['order_no']
        grand_total_btb_value = back_to_back_models.LCOpenedRequests.objects.filter(
            Q(old_finance_budget=order_no)
        ).aggregate(total_value=Sum('value'))['total_value'] or 0
        qs = back_to_back_models.LCOpenedRequests.objects.filter(
            Q(old_finance_budget=order_no)
        )
        grouped_data = defaultdict(list)
        subtotals = {}

        for item in qs:
            group_key = item.btb_lc.goods_type
            grouped_data[group_key].append(item)

        for key, items in grouped_data.items():
            subtotals[key] = sum(item.value or 0 for item in items)
        print('subtotals',subtotals)
        context = {
            'form': form,
            'file': file,
            'order_no': order_no,
            'grouped_data': grouped_data.items(),  # [('fabric', [...]), ('accessories', [...])]
            'subtotals': subtotals,
            'grand_total_btb_value':grand_total_btb_value
           
        }
        return render(request, 'f_nd_b_app/report/old_order_wise_financed.html', context)

    return render(request, 'f_nd_b_app/report/old_order_wise_financed.html', {'form': form})




def old_budget_order_wise_lend_report_views(request):
    if request.user.is_superuser:
        files_qs = files_models.Files.objects.all()
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except f_nd_b_user_models.AccountAllUsers.DoesNotExist:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            files_qs = files_models.Files.objects.filter(department=user_obj.department)
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    if request.method == "POST":
        form = report_forms.OldBudgetLendCostingForm(request.POST)
    else:
        form = report_forms.OldBudgetLendCostingForm()
    form.fields['parent_file'].queryset = files_qs

    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data['parent_file']
        order_no = form.cleaned_data['order_no']
        goods_type = form.cleaned_data['type']
        if goods_type:
            order_wise_btb_obj_for_same = back_to_back_models.LCOpenedRequests.objects.filter(~Q(old_request__parent_order=order_no),Q(old_finance_budget=order_no),Q(old_parent_budget__file = order_no.file),btb_lc__goods_type=goods_type )
            grand_total_order_wise_btb_obj_for_same=0
            for order_wise in order_wise_btb_obj_for_same:
                grand_total_order_wise_btb_obj_for_same+=order_wise.value

            order_wise_btb_obj_from_same = back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order_no),~Q(old_finance_budget=order_no),Q(old_finance_budget__file = order_no.file),btb_lc__goods_type=goods_type )
            grand_total_order_wise_btb_obj_from_same=0
            for order_wise_form in order_wise_btb_obj_from_same:
                grand_total_order_wise_btb_obj_from_same+=order_wise_form.value
            
            order_wise_btb_other_file_obj_for= back_to_back_models.LCOpenedRequests.objects.filter(~Q(old_request__parent_order=order_no),Q(old_finance_budget=order_no),~Q(old_parent_budget__file = order_no.file),btb_lc__goods_type=goods_type)
            grand_lend_to_other_file=0
            for order_wise_file_obj_for in order_wise_btb_other_file_obj_for:
                grand_lend_to_other_file+=order_wise_file_obj_for.value

            order_wise_btb_other_file_obj_form=back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order_no),~Q(old_finance_budget=order_no),~Q(old_finance_budget__file = order_no.file),btb_lc__goods_type=goods_type )
            grand_lend_from_other_file=0
            for order_wise_file_obj_form in order_wise_btb_other_file_obj_form:
                grand_lend_from_other_file+=order_wise_file_obj_form.value
        else:
            order_wise_btb_obj_for_same = back_to_back_models.LCOpenedRequests.objects.filter(~Q(old_request__parent_order=order_no),Q(old_finance_budget=order_no),Q(old_parent_budget__file = order_no.file) )
            grand_total_order_wise_btb_obj_for_same=0
            for order_wise in order_wise_btb_obj_for_same:
                grand_total_order_wise_btb_obj_for_same+=order_wise.value

            order_wise_btb_obj_from_same = back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order_no),~Q(old_finance_budget=order_no),Q(old_finance_budget__file = order_no.file) )
            grand_total_order_wise_btb_obj_from_same=0
            for order_wise_form in order_wise_btb_obj_from_same:
                grand_total_order_wise_btb_obj_from_same+=order_wise_form.value
            
            order_wise_btb_other_file_obj_for= back_to_back_models.LCOpenedRequests.objects.filter(~Q(old_request__parent_order=order_no),Q(old_finance_budget=order_no),~Q(old_parent_budget__file = order_no.file),)
            grand_lend_to_other_file=0
            for order_wise_file_obj_for in order_wise_btb_other_file_obj_for:
                grand_lend_to_other_file+=order_wise_file_obj_for.value

            order_wise_btb_other_file_obj_form=back_to_back_models.LCOpenedRequests.objects.filter(Q(old_request__parent_order=order_no),~Q(old_finance_budget=order_no),~Q(old_finance_budget__file = order_no.file) )
            grand_lend_from_other_file=0
            for order_wise_file_obj_form in order_wise_btb_other_file_obj_form:
                grand_lend_from_other_file+=order_wise_file_obj_form.value
        context = {
            'form': form,
            'file': file,
            'order_no': order_no,
            'order_wise_btb_obj_for_same':order_wise_btb_obj_for_same,
            'grand_total_order_wise_btb_obj_for_same':grand_total_order_wise_btb_obj_for_same,
            'order_wise_btb_obj_from_same':order_wise_btb_obj_from_same,
            'grand_total_order_wise_btb_obj_from_same':grand_total_order_wise_btb_obj_from_same,
            'order_wise_btb_other_file_obj_for':order_wise_btb_other_file_obj_for,
            'grand_lend_to_other_file':grand_lend_to_other_file,
            'order_wise_btb_other_file_obj_form':order_wise_btb_other_file_obj_form,
            'grand_lend_from_other_file':grand_lend_from_other_file,

        }
        return render(request, 'f_nd_b_app/report/old_order_wise_lend.html', context)

    return render(request, 'f_nd_b_app/report/old_order_wise_lend.html', {'form': form})

from . import global_functions
@login_required
def old_budget_costing_and_old_pi_update_views(request,pk,id):
    order_details = global_functions.individual_order_report_function(pk,id)
    
    context = {
        'file': order_details['file'],
        'order_no': order_details['order_no'],
        'grouped_data': dict(order_details['grouped_data']),
        'group_totals': dict(order_details['group_totals']),
        'grand_total_costing': order_details['grand_total_costing'],
        'grand_pi_value': order_details['grand_pi_value'],
        'grand_balance': order_details['grand_balance'],
        'actual_balance': order_details['actual_balance'],
        'budget_extra_info':order_details['budget_extra_info'],
        'grand_total_actual_financed':order_details['grand_total_actual_financed'],
        'actual_balance': order_details['actual_balance'],
        'cm':order_details['cm'],
        'profit_margin':order_details['profit_margin'],
        'gmt_qty':order_details['gmt_qty'],

        'total_budget_value':order_details['total_budget_value'],
        'extra_costing':files_models.BudgetExtraInfo.objects.filter(order__id=id)

        
    }
    return render(request, 'f_nd_b_app/back_log_costing/update.html', context)




def old_budget_costing_update(request,pk):
    budget_obj=files_models.BacklogBudgetCosting.objects.get(id=pk)
    form=file_forms.UpdateBacklogBudgetCostingForm(instance=budget_obj)
    form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=budget_obj.parent_file)
    if request.method == "POST":
        form = file_forms.UpdateBacklogBudgetCostingForm(request.POST, instance=budget_obj)
        if form.is_valid():

            type=form.cleaned_data['material_type']
            form=form.save(commit=False)
            form.original_material_type=type

            form.save()
            return redirect('old-budget-update', pk=budget_obj.parent_file.id, id=budget_obj.order_no.id)  # Change to your redirect URL
    context={
      'form':form  
    }
    return render(request, 'f_nd_b_app/back_log_costing/budget_costing_update.html', context)
def old_budget_costing_fnb_create(request,pk,id):
    form=file_forms.FnbCreateBacklogBudgetCostingForm()
    if request.method == "POST":
        form = file_forms.FnbCreateBacklogBudgetCostingForm(request.POST,)
        if form.is_valid():

            type=form.cleaned_data['material_type']
            form=form.save(commit=False)
            form.parent_file=files_models.Files.objects.get(id=pk)
            form.order_no=files_models.BacklogBudgets.objects.get(id=id)
            form.original_material_type=type

            form.save()
            return redirect('old-budget-update', pk=pk, id=id)  # Change to your redirect URL
    context={
      'form':form  
    }
    return render(request, 'f_nd_b_app/back_log_costing/budget_costing_create.html', context)

def old_budget_extra_info_fnb_create(request,pk,id):
    form=file_forms.FnbCreateBacklogBudgetextraCostingForm()
    if request.method == "POST":
        form = file_forms.FnbCreateBacklogBudgetextraCostingForm(request.POST,)
        if form.is_valid():
            form=form.save(commit=False)
            form.order=files_models.BacklogBudgets.objects.get(id=id)
            form.save()
            return redirect('old-budget-update', pk=pk, id=id)  # Change to your redirect URL
    context={
      'form':form  
    }
    return render(request, 'f_nd_b_app/back_log_costing/extra_costing_create.html', context)
def old_budget_extra_info_fnb_update(request,pk,id,obj_id):
    instance = get_object_or_404(files_models.BudgetExtraInfo, id=obj_id)
    form=file_forms.FnbCreateBacklogBudgetextraCostingForm(instance=instance)
    if request.method == "POST":
        form = file_forms.FnbCreateBacklogBudgetextraCostingForm(request.POST,instance=instance)
        if form.is_valid():
            form=form.save(commit=False)
            form.order=files_models.BacklogBudgets.objects.get(id=id)
            form.save()
            return redirect('old-budget-update', pk=pk, id=id)  # Change to your redirect URL
    context={
      'form':form  
    }
    return render(request, 'f_nd_b_app/back_log_costing/extra_costing_create.html', context)

def old_budget_extra_info_fnb_delete(request, pk, id, obj_id):
    obj = get_object_or_404(files_models.BudgetExtraInfo, id=obj_id)
    obj.delete()
    return redirect('old-budget-update', pk=pk, id=id)


@login_required
def old_budget_costing_pi_upload_details_views(request,pk):
    pi_object = files_models.BacklogPI.objects.get(id=pk)
    pi_document_obj = files_models.BacklogPIDocument.objects.filter(backlog_pi=pi_object.id)
    pi_pos = files_models.BacklogPO.objects.filter(pi=pi_object)
    pi_breakdowns = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object)
    grand_total_pi_value = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object).aggregate(total=Sum('pi_value'))['total'] or 0  
    
    context={
        'pi_obj':pi_object,
        'pi_pos':pi_pos,
        'pi_breakdowns':pi_breakdowns,
        'grand_total_pi_value':grand_total_pi_value,
        'pi_document_obj': pi_document_obj
    }
    return render(request, 'f_nd_b_app/back_log_costing/back_log_pi_details.html', context)
from django.shortcuts import get_object_or_404, redirect, render
from django.forms import modelformset_factory, inlineformset_factory
from f_nd_b_app.forms import pi_forms
@login_required
def new_fnb_backlog_pi_create_views(request, pk, id):
    material_order = {
        'fabrics': 0,
        'accessories': 1,
        'wash': 2,
        'embroidery': 3,
        'print': 4,
        'material_test': 5,
    }
    file_obj = get_object_or_404(files_models.Files, id=pk)
    order_obj = get_object_or_404(files_models.BacklogBudgets, id=id)
    PIMaterialMaFormset = modelformset_factory(files_models.BacklogBudgetCosting, form=pi_forms.OldBacklogBudgetCostingPIForm,extra=0)
    if request.method == "POST":
        form = file_forms.FnbNewBacklogPIForm(request.POST, request.FILES)
        pi_material_formset =PIMaterialMaFormset(request.POST,prefix='material_formset')
        pi_material_formset.forms.sort(key=lambda form: material_order.get(form.instance.material_type, 6))
        
        if form.is_valid() and pi_material_formset.is_valid():
            if not any(
                form.cleaned_data.get('pi_value') is not None and
                form.cleaned_data.get('pi_qty') is not None and
                form.cleaned_data.get('hs_code')
                for form in pi_material_formset.forms
            ):
                messages.warning(request, "Please added at least one item in PI")
            else:

                documents = request.POST.getlist('document')
                
                backlog_pi = form.save(commit=False)
                backlog_pi.parent_file = file_obj
                backlog_pi.parent_order = order_obj
                backlog_pi.manager_approval_status='Approved'
                backlog_pi.f_nd_b_submission = 'submitted'
                # backlog_pi.f_nd_b_approval_status='Approved'
                # backlog_pi.management_status='Approved'
                backlog_pi.save()
                for document in documents:
                    files_models.BacklogPIDocument.objects.create(
                        backlog_pi = backlog_pi,
                        document = document
                    )
                for form in pi_material_formset:
                    if form.cleaned_data['pi_value'] is not None and form.cleaned_data['pi_qty'] is not None and form.cleaned_data['hs_code']:
                        files_models.BacklogPIBreakdown.objects.create(pi=backlog_pi, backlog_budget_costing=form.cleaned_data['id'],pi_value=form.cleaned_data['pi_value'],qty=form.cleaned_data['pi_qty'],hs_code =  form.cleaned_data['hs_code'])

                messages.success(request, "Backlog PI Created Successfully!!!")
                return redirect('old-budget-update', pk=pk, id=id)  
        else:
            return render(request, 'f_nd_b_app/back_log_costing/back_log_pi_create.html', {
                'form': form,
                'pi_material_formset': pi_material_formset
            })
    else:
        form = file_forms.FnbNewBacklogPIForm(initial={
            'file': file_obj,
            'order_no': order_obj
        })
        form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file__id=pk)
    context = {
        'form': form
    }
    return render(request, 'f_nd_b_app/back_log_costing/back_log_pi_create.html', context)

@login_required
def new_calculation_report_views(request):
        # cost_obj=files_models.BacklogBudgetCosting.objects.all()
        # for cost in cost_obj:
        #     print('cost.original_material_type',cost.original_material_type)
        #     if cost.original_material_type == None:
        #         cost.original_material_type=cost.material_type
        #         cost.save()

        # lc_open_obj=back_to_back_models.LCOpenedRequests.objects.all()
        # for lc in lc_open_obj:
        #     if files_models.BacklogPI.objects.filter(id=lc.old_request.id).exists():
        #         pi_obj=files_models.BacklogPI.objects.get(id=lc.old_request.id)
        #         pi_obj.order_no=lc.old_finance_budget
        #         pi_obj.file=lc.old_finance_budget.file
        #         pi_obj.save()
        form = report_forms.ConsignmentForm()
        if request.user.is_superuser == True:
            form.fields['file'].queryset=files_models.Files.objects.all()
        else:
            try:
                user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
                form.fields['file'].queryset=files_models.Files.objects.filter(department=user_obj.department)

            except:
                return render(request, 'permission_app/permission_denied/account_index.html')
                
        if request.method == "POST":

            form = report_forms.ConsignmentForm(request.POST)
            form.fields['file'].queryset=files_models.Files.objects.all()
            if form.is_valid():
                file = form.cleaned_data['file']
                data_list = []
                total_lc_value_sum, total_lc_value_local_sum = global_functions.calculate_lc_values(file)
                file_btb_lc_allowed_value, fabric_lc_value, acc_lc_value = global_functions.calculate_btb_allowed_values(file)
                totals = global_functions.calculate_order_wise_data(file)
                replaced_surplus_gap=0

                try:
                    file_salescontract_obj=files_models.FilesSalesContracts.objects.get(file=file)
                except:
                    file_salescontract_obj=None

                # === Final summary calculations ===
                file_value = file.value if file.value else 0
                summary_list, grand_totals = global_functions.calculate_order_summary(file)

                total_replaced = file.replacement_details['total_replaced']
                # total_budget = file.total_budget_info_file['total_budget']
                total_budget = grand_totals['grand_total_sc_value']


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

                    'file_salescontract_obj':file_salescontract_obj,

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
                    'total_budget':total_budget,

                    # 'avl_bal_allowed_btb_total_expense_costing_balance':(file_btb_lc_allowed_value-(total_lc_value_sum+totals['grand_total_cash_payment']))-totals['grand_total_balance'],
                    'order_wise_grand_total_balance':totals['grand_total_balance'],
                    'grand_total_order_wise_btb_open_this_file':totals['grand_order_wise_self_costing_value']+totals['grand_lend_to_other_order_same']+totals['grand_lend_to_other_file'],
                })
                # summary_list = global_ajax.calculate_order_summary(file)
                
                # print('summary_list',summary_list)
                file_order_list=global_functions.file_wise_order_report(file)
                # print('file_order_list',file_order_list[332]['order_no'])
                # print('file_order_list',file_order_list[332])
                grand_pi_value=0
                grand_expense_balance=0
                # for summary in summary_list:
                #     # print('summary4',summary['order'].id)
                #     if summary['order']== file_order_list[summary['order'].id]['order_no']:
                #         # print(file_order_list[summary['order'].id]['grand_pi_value'])

                #         total_expense=(summary['total_sc_value']-summary['total_cm'])-file_order_list[summary['order'].id]['grand_pi_value']
                        
                #         grand_pi_value+=file_order_list[summary['order'].id]['grand_pi_value']
                #         grand_expense_balance+=total_expense if total_expense > 0 else 0
                    #     print('summary',summary)
                # #     file_order_list
                # print('file_order_list',file_order_list)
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

                context = {
                    'form': form,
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

                    # 'lien_contract_vs_total_budget_value': data_list[0]['file_value']-total_budget_under_file,
                    'lien_contract_vs_total_budget_value': data_list[0]['file_value']-grand_totals['grand_total_sc_value'],
                    'total_budget_under_file':grand_totals['grand_total_sc_value'],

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
                return render(request, 'f_nd_b_app/report/new_calculation_report.html', context)

        return render(request, 'f_nd_b_app/report/new_calculation_report.html', {'form': form})

@login_required
def new_consignment_report(request):
    payment_breakdown_obj,total_fabric,total_accessories,total_commercial, pi_total_commercial,pi_total_fabric,pi_total_accessories,commercial_types,accessories_types,grand_totals, min_date, max_date,old_consignment_value,total_shipped_value, bank_com_2,lc_value_75, balance_75,total_qty, grand_total_lc_value,total_lc_value, total_consignment_value,total_acceptance_value,total_maturity_value,total_payment_value, payment_done_consignment_value, total_request_value, lc_count_value, buyer_name_list, contract_lc_no, report_lists, doc_acceptance_obj, sale_contract_obj,get_file, total_replaced_value, received_value, file_value_list, payment_terms, budget_obj= [],0,0,0,0,0,0,{}, {}, (), None, None, 0,0,0,0,0,0,0,0,0,0,0, 0, 0, 0, 0, [], [], [], [],[],[],0, 0, [],[],[]
    file = None
    total_lc_value_sum=0

    grand_total_payment_balance=0

    form = report_forms.ConsignmentForm()
    if request.method == "POST":
        form = report_forms.ConsignmentForm(request.POST)

        if form.is_valid():
            try:
                file = form.cleaned_data.get('file')
                filter_type = form.cleaned_data.get('type')
                from_date = form.cleaned_data.get('from_date')
                to_date = form.cleaned_data.get('to_date')
                supplier = form.cleaned_data.get('supplier')
                btb_lc = form.cleaned_data.get('btb_lc')
                status = form.cleaned_data.get('status')
                order_no=form.cleaned_data.get('order_no')
                form.fields['btb_lc'].queryset=back_to_back_models.BTBLCs.objects.filter(parent_file__id=file.id)
                form.fields['order_no'].queryset=files_models.BacklogBudgets.objects.filter(file=file.id)
                if from_date and to_date:
                    if from_date > to_date:
                        messages.error(request, "From Date cannot be greater than To Date")
                        return redirect('new_consignment_report')
                doc_acceptance_obj = (
                    back_to_back_models.BTBPayments.objects.filter(btb_lc__finance_file=file)|
                    back_to_back_models.BTBPayments.objects.filter(Q(payment_request__f_nd_b_submission='submitted_for_doc_approvals') |Q(payment_request__f_nd_b_submission='submitted_from_merchant') |Q(payment_request__f_nd_b_submission='received_by_f_nd_b') | Q(payment_request__f_nd_b_submission='back_to_f_nd_b'), btb_lc__finance_file=file)
                ).order_by('-id')

                if supplier:
                    doc_acceptance_obj = doc_acceptance_obj.filter(
                        btb_lc__supplier=supplier
                    )

                if btb_lc:
                    doc_acceptance_obj = doc_acceptance_obj.filter(
                        btb_lc=btb_lc
                    )
                if filter_type and from_date and to_date:
                    
                    if filter_type == 'opening_date':
                        doc_acceptance_obj = doc_acceptance_obj.filter(
                            **{f"btb_lc__{filter_type}__range": (from_date, to_date)}
                        )
                    elif filter_type == 'maturity_value' or filter_type == 'payment_value':
                        print('maturity_value',filter_type)
                    else:
                        doc_acceptance_obj = doc_acceptance_obj.filter(
                            **{f"{filter_type}__range": (from_date, to_date)}
                        )

                if filter_type and status:
                    if filter_type != 'opening_date':
                        if status == 'completed':
                            doc_acceptance_obj = doc_acceptance_obj.filter(**{f"{filter_type}__isnull":False})
                        else:
                            doc_acceptance_obj = doc_acceptance_obj.filter(**{f"{filter_type}__isnull":True})
                if order_no:
                    filtered_ids = []

                    for obj in doc_acceptance_obj:
                        if obj.order_no_obj == order_no:
                            filtered_ids.append(obj.id)

                
                    doc_acceptance_obj = back_to_back_models.BTBPayments.objects.filter(id__in=filtered_ids)
                budget_obj = files_models.BacklogBudgets.objects.filter(file=file)
                budget_id = budget_obj.values_list('budget_id', flat=True)


                commercial_types = {'other','commercial','profit_margin','a_c_1','a_c_2','freight','insurance','duty'}
                accessories_types = {'accessories','wash','embroidery','print','material_test','courier'}
   
                for order in budget_obj:
                    pi_total_fabric = sum(
                        c.pi_value
                        for c in files_models.BacklogPI.objects.filter(
                            order_no=order, management_status="Approved", material_type="fabrics"
                        )
                    )
                    total_fabric += pi_total_fabric

                    pi_total_accessories = sum(
                        c.pi_value
                        for c in files_models.BacklogPI.objects.filter(
                            order_no=order, management_status="Approved", material_type__in=accessories_types
                        )
                    )
                    total_accessories += pi_total_accessories

                    pi_total_commercial = sum(
                        c.pi_value
                        for c in files_models.BacklogPI.objects.filter(
                            order_no=order, management_status="Approved", material_type__in=commercial_types
                        )
                    )
                    total_commercial += pi_total_commercial
                

                btb_lc_ids = doc_acceptance_obj.values_list('btb_lc__id', flat=True)
                btb_lcs = back_to_back_models.LCOpenedRequests.objects.filter(file=file).values_list('btb_lc', flat=True)
                payment_lists = back_to_back_models.BTBPayments.objects.filter(btb_lc__id__in=list(btb_lcs))
                grand_total_lc_obj =  back_to_back_models.BTBLCs.objects.filter(id__in=list(btb_lc_ids))
                try:
                    sale_contract_obj=files_models.FilesSalesContracts.objects.get(file=file)
                except:
                    pass
                po_id = budget_models.BudgetPOS.objects.filter(budget_name__id__in=list(budget_id)).values_list('purchase_order_id', flat=True)
                total_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(po_id)).values_list('quantity', flat=True).aggregate(total_qnty=Sum('quantity'))['total_qnty'] or 0
                total_lc_value =  back_to_back_models.LCOpenedRequests.objects.filter(file=file).aggregate(total_value=Sum('value'))['total_value'] or 0
                get_file = files_models.FileBudgets.objects.filter(file=file)
                total_replaced_value = files_models.MDRSalesContracts.objects.filter(budget__id__in=get_file).aggregate(total=Sum('replaced_value'))['total'] or 0
                export_obj = export_models.CommercialExportRequests.objects.filter(export_request__budget__id__in=list(budget_id), shipping_bill_no__isnull=False)
                # f_nd_b_obj = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(export_request__budget__id__in=list(budget_id))
                # btb_payment_obj = back_to_back_models.BTBPayments.objects.filter(btb_lc__finance_file=file, payment_request__f_nd_b_submission='doc_approved_management', is_payment_done=True).values_list('payment_request', flat=True)

                # payment_done_consignment_value = doc_acceptance_obj.filter(is_payment_done=True).aggregate(total=Sum('payment_value'))['total'] or 0
                payment_ids=doc_acceptance_obj.values_list('id',flat=True)
                payment_done_consignment_value=btb_settlement_models.BTBSettlementPI.objects.filter(btb_setelment__btb_payment_request__id__in=list(payment_ids)).aggregate(total=Sum('payment_value'))['total'] or 0

                obj_list_for_pi = doc_acceptance_obj.values_list('payment_request', flat=True)
                file_pi_obj = btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request__id__in=list(obj_list_for_pi))
                payment_terms = sales_contract_models.BuyerSalesContracts.objects.filter(mdr_sales_contract__budget__file=file)

                payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.filter(id__in=list(obj_list_for_pi)).values_list('id', flat=True)
                # print("obj", payment_request_obj)
                payment_breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request__id__in=list(payment_request_obj))

                total_acceptance_value = doc_acceptance_obj.aggregate(total_acceptance_value=Sum('acceptance_value'))['total_acceptance_value'] or 0

                for btb_lc in grand_total_lc_obj.distinct():
                    grand_total_lc_value += btb_lc.value

                if sale_contract_obj:
                    bank_com_2 = (sale_contract_obj.revised_value['sc_value'] / 100) * 2
                    lc_value_75 = ((sale_contract_obj.revised_value['sc_value'] - bank_com_2)/100) * file.allowed_btb_lc_percent
                    balance_75 = lc_value_75 - total_acceptance_value

                for pi in file_pi_obj:
                    if pi.pi.parent_file == file:
                        file_value_list.append(pi.pi.parent_order.order_no)
                    else:
                        file_value_list.append(pi.pi.parent_file.name)


                for payment in payment_lists:
                    report_lists.append(payment)

                lot_number_obj = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(po_id))
                equipment_date_list = [lot.shipment_date for lot in lot_number_obj if lot.shipment_date]
                if equipment_date_list:
                    min_date = min(equipment_date_list)
                    max_date = max(equipment_date_list)
                else:
                    min_date = None
                    max_date = None  

                for obj in budget_obj:
                    if obj.budget is not None:
                        buyer_name_list.append(obj.budget.buyer_name)

                total_shipped_value = sum(obj.consignment_shipped_value for obj in export_obj if obj.consignment_shipped_value)
                total_consignment_value = sum(obj.payment_request.payment_consignment_value for obj in doc_acceptance_obj if obj.payment_request)
              
                # total_request_value = sum(obj.balance for obj in doc_acceptance_obj if obj.balance)
                total_request_value = 0
                seen = set()

                for obj in doc_acceptance_obj:

                    grand_total_payment_balance +=obj.report_balance

                    if obj.btb_lc_id not in seen:
                        total_request_value += obj.balance or 0
                        seen.add(obj.btb_lc_id)
                received_value_obj = bill_realisation_models.BillsRealisation.objects.filter(file=file)
                received_value=0
                for temp in received_value_obj:
                    received_value+=temp.realised_value
                
                
                old_consignment_value = payment_lists.aggregate(total_consignment=Sum('rcv_con_value'))['total_consignment'] or 0
                total_maturity_value = doc_acceptance_obj.aggregate(total_maturity_value=Sum('maturity_value'))['total_maturity_value'] or 0
                total_payment_value = doc_acceptance_obj.aggregate(total_payment_value=Sum('payment_value'))['total_payment_value'] or 0



                qs = back_to_back_models.BTBLCs.objects.filter(parent_file=file)
                # Annotate each BTB LC with its total LC value directly in SQL
                qs = qs.annotate(
                    total_lc_value_db=Sum('lcOpenedRequest_btb_lc__value', output_field=DecimalField())
                )

                # Compute grand totals using one aggregation pass
                total_lc_value_sum = qs.aggregate(
                    total=Sum('total_lc_value_db')
                )['total'] or 0

            except Exception as e:
                messages.error(request, f"Error occured: {str(e)}")
            
    context = {
        'form': form,
        'file': file,
        'total_qty': total_qty,
        'bank_com_2': bank_com_2,
        'lc_value_75': lc_value_75,
        'balance_75': balance_75,
        'min_date': min_date,
        'max_date': max_date,
        'budget_obj': budget_obj,
        'btb_open_value': total_lc_value_sum,
        'lc_count_value': lc_count_value,
        'total_replaced_value': total_replaced_value,
        'total_shipped_value': total_shipped_value,
        'received_value': received_value,
        'payment_terms': payment_terms,
        'payment_done_consignment_value': payment_done_consignment_value,
        'balance': total_replaced_value - total_shipped_value,
        'payment_due': total_shipped_value - float(received_value),
        'payment_allowed': float((received_value/100))* file.allowed_btb_lc_percent if file else 0,
        'balance_amount': (float((received_value/100))*75) - payment_done_consignment_value,
        'buyer_name_list': set(buyer_name_list),
        'contract_lc_no': set(contract_lc_no),
        'grand_total_lc_value': grand_total_lc_value,
        'total_consignment_value': total_consignment_value + old_consignment_value,
        'total_request_value': total_request_value,
        'total_lc_value': total_lc_value,
        'total_acceptance_value': total_acceptance_value,
        'total_maturity_value': total_maturity_value,
        'total_payment_value': total_payment_value,
        'doc_acceptance_obj': doc_acceptance_obj,
        'sale_contract_obj': sale_contract_obj,
        'payment_breakdown_obj': set(payment_breakdown_obj),

        'file_value_list': set(file_value_list),
        'grand_total_payment_balance':grand_total_payment_balance,
        'abp_due':total_maturity_value-payment_done_consignment_value
    }
    return render(request, 'f_nd_b_app/report/new_consignment_report.html', context)




def file_performance_view(request):

    # data = FilePerformance.objects.all().order_by("sl_no")
    form=report_forms.CompanyFileFilterForm()
    data=None
    totals=None
    if request.method == "POST":
        form = report_forms.CompanyFileFilterForm(request.POST)
        if form.is_valid():
            company = form.cleaned_data.get("company")
            ids=[]
            for item in company:
                ids.append(item.id)
            file = form.cleaned_data.get("file")
            action = request.POST.get("action")
            if ids:
                form.fields["file"].queryset=files_models.Files.objects.filter(beneficiary_company__id__in=ids,is_active=True)
            # print('company',company)
            # print('file',file)
            if action == "load":
                update_file_performance_data(company, file)
                data=files_models.FilePerformance.objects.all()
                if company:
                    data=data.filter(file_no__beneficiary_company__in=company)
                if file:
                    data=data=data.filter(file_no__in=file)

                    
            else:   
                data=files_models.FilePerformance.objects.all()
                if company:
                    data=data.filter(file_no__beneficiary_company__in=company)
                if file:
                    data=data=data.filter(file_no__in=file)
            totals = data.aggregate(
                total_fob=Sum("fob_value"),
                total_actual=Sum("actual_value"),
                total_commission=Sum("commission_interest"),
                total_net_fob=Sum("net_fob"),

                total_declared_value=Sum("declared_to_bank_value"),
                total_costing_value=Sum("as_per_costing_value"),
                total_balance=Sum("balance_value"),

                total_exported=Sum("already_exported"),
                total_to_export=Sum("to_be_exported"),
                total_export=Sum("total_export"),

                total_realised=Sum("realised"),
                total_unrealised=Sum("unrealised"),

                total_btb_opened=Sum("btb_opened"),
                total_btb_to_open=Sum("btb_to_be_opened"),
                total_extra_btb=Sum("extra_btb_opened"),
                total_btb=Sum("total_btb"),
                total_btb_payment=Sum("btb_payment_value"),
                total_btb_due=Sum("btb_due_value"),
                total_ecc_bills=Sum("ecc_against_bills_nego"),
                total_ecc_salary=Sum("ecc_against_salary"),
                total_special_ecc=Sum("special_ecc"),
                total_revolving_ecc=Sum("revolving_ecc"),
                total_ecc_adjustment=Sum("ecc_adjustment"),
                total_ecc_others=Sum("ecc_others"),
                total_ecc_force_loan=Sum("ecc_force_loan"),
                total_ecc=Sum("ecc_total"),
                total_pcc=Sum("pcc_against_salary"),

                total_balance_assets=Sum("balance_assets_liability"),
            )   
    context = {
        "data_list": data,
        "form": form,
        "totals":totals,
    }

    return render(request, "f_nd_b_app/report/file_performance.html", context)


def update_file_performance_data(company=None, file=None):
    files = files_models.Files.objects.filter(is_active=True)

    if company:
        files = files.filter(beneficiary_company__in=company)
    if file:
        # files = files.filter(id=file.id)
        files = files.filter(id__in=[temp.id for temp in file])
    for f in files:
        # ===== FOBC value calculation =====
        try:
            file_fob = files_models.FilesSalesContracts.objects.get(file=f)
            file_fob_value = file_fob.total_value or 0
        except files_models.FilesSalesContracts.DoesNotExist:
            file_fob_value = 0

        after_2_percent_value = (file_fob_value / 100 * 2) if file_fob_value else 0
        declared_to_bank_value = ((file_fob_value - after_2_percent_value) / 100) * f.allowed_btb_lc_percent

        # ===== Commission & Bill of Exchange =====
        commission_interest = file_wise_commission_data(f)
        total_commission = round(commission_interest.get('total_commission', 0), 2)
        total_bill_of_exchange = round(commission_interest.get('total_bill_of_exchange', 0), 2)
        realised = round(commission_interest.get('total_realized_bill', 0), 2)
        unrealised=round(total_bill_of_exchange-float(realised),2)
        payment_done=round(commission_interest.get('total_paid_against_request', 0), 2)
        # ===== Summary & Grand Totals =====
        summary_list, grand_totals = global_functions.calculate_order_summary(f)
        as_per_costing_percent = round(grand_totals.get('grand_total_budgeted_fab_acc_total_percent', 0), 2)
        as_per_costing_value = round(grand_totals.get('grand_total_budgeted_fab_acc_total', 0), 2)
        # qs = back_to_back_models.BTBLCs.objects.filter(parent_file=f)
        # qs = qs.annotate(
        #     total_lc_value_db=Sum('lcOpenedRequest_btb_lc__value', output_field=DecimalField())
        # )
        # total_lc_value_sum = qs.aggregate(
        #     total=Sum('total_lc_value_db')
        # )['total'] or 0
        total_lc_value_sum=grand_totals['grand_fabric_accessories_btb_open']
        # pi_qs = (
        #     files_models.BacklogPI.objects.filter(
        #         file=f,
        #         cash_payment_old_pi__isnull=False,
        #         payment_type='cash',
        #     )
        #     .select_related('order_no')
        # )
        # pi_list = list(pi_qs)  # Evaluate once

        # grand_total_cash_payment = sum(pi.pi_value for pi in pi_list)
        total_btb_open=round(float(total_lc_value_sum) ,2)
        extra_btb_open_obj= files_models.BacklogPI.objects.filter(
                file=f,
                order_no__budget__isnull=True,
                btb_lc_file_old_pi__isnull=False
            )
        extra_btb_value=sum(pi.pi_value for pi in extra_btb_open_obj if pi.parent_order.order_no == 1001)
        # ===== Budget / Total values =====
        # total_budget = round(f.total_budget_info_file.get('total_budget', 0), 2)
        total_budget = round(grand_totals.get('grand_total_sc_value', 0), 2)

        # ===== Calculations =====
        balance_value = round(declared_to_bank_value - as_per_costing_value, 2)
        to_be_exported = round(total_budget - total_bill_of_exchange, 2)
        total_export = round(total_bill_of_exchange + to_be_exported, 2)
        btb_to_be_opened=round(as_per_costing_value-(total_btb_open-extra_btb_value),2)
        total_btb=round((total_btb_open-extra_btb_value)+btb_to_be_opened+extra_btb_value,2)
        btb_due_value=round(total_btb-payment_done,2)
        ecc_salary=0
        special_ecc=0
        revolving_ecc=0
        ecc_adjustment=0
        ecc_others=0
        ecc_force_loan=0
        total_ecc=0
        pcc_salary=0
        ecc_against_bills_nego=0
        ecc_salary_obj=financial_calculation_models.FinancialCalculations.objects.filter(file=f)
        for obj in ecc_salary_obj:
            value = obj.value_dollar or 0   # safe value
            if obj.head == 'ecc':
                
                total_ecc += value   # 🔥 only once here
                if obj.purpose == 'salary':
                    ecc_salary += value
                elif obj.purpose == 'special_ecc':
                    special_ecc += value
                elif obj.purpose == 'revolving_ecc':
                    revolving_ecc += value
                elif obj.purpose == 'ecc_adjustment':
                    ecc_adjustment += value
                elif obj.purpose == 'others':
                    ecc_others += value
                elif obj.purpose == 'bp_nego':
                    ecc_against_bills_nego += value
                elif obj.purpose == 'force_loan':
                    ecc_force_loan += value

            elif obj.head == 'pcc':
                pcc_salary += value
        # ===== Update or Create FilePerformance =====
        obj, created = files_models.FilePerformance.objects.update_or_create(
            file_no=f,
            defaults={
                "first_date_of_lien": f.bank_lien_date,
                "buyer_name": f.file_wise_buyer_info.get('buyer', ''),
                "bank_sl_no": f.bank_sl_no if f.bank_sl_no is not None else "N/A",
                "fob_value": file_fob_value,
                "actual_value": total_budget,
                "commission_interest": total_commission,
                "net_fob": total_budget - total_commission,
                "declared_to_bank_percent": f.allowed_btb_lc_percent,
                "declared_to_bank_value": round(declared_to_bank_value, 2),
                "as_per_costing_percent": as_per_costing_percent,
                "as_per_costing_value": as_per_costing_value,
                "balance_value": balance_value,
                "already_exported": total_bill_of_exchange,
                "to_be_exported": to_be_exported,
                "total_export": total_export,
                "realised":realised,
                "unrealised":unrealised,
                "btb_opened":total_btb_open-extra_btb_value,
                "extra_btb_opened":extra_btb_value,
                "btb_to_be_opened":btb_to_be_opened,
                "total_btb":total_btb,
                "btb_payment_value":payment_done,
                "btb_due_value":btb_due_value,
                "ecc_against_salary":round(ecc_salary,2),
                "ecc_total":round(total_ecc,2),
                "special_ecc":round(special_ecc,2),
                "revolving_ecc":round(revolving_ecc,2),
                "ecc_adjustment":round(ecc_adjustment,2),
                "ecc_others":round(ecc_others,2),
                "ecc_against_bills_nego":round(ecc_against_bills_nego,2),
                "pcc_against_salary":round(pcc_salary,2),
                "ecc_force_loan":round(ecc_force_loan,2),
            }
        )

        if created:
            print("Created:", f)
        else:
            print("Updated:", f)

def file_wise_commission_data(file):
    orders = files_models.BacklogBudgets.objects.filter(file=file).only('id', 'order_no', 'file', 'budget')
    
    total_commission = 0
    total_bill_of_exchange = 0
    total_realized_bill = 0
    total_paid_against_request=0
    for item in orders:
        if not item.budget:
            total_paid_against_request += btb_settlement_models.BTBSettlementPI.objects.filter(payment_pi_breakdown__pi_breakdown__pi__parent_order=item).aggregate(total_paid=Sum('payment_value'))['total_paid'] or 0
            # print('total_paid_against_request',total_paid_against_request)
            continue
       
        total_paid_against_request += btb_settlement_models.BTBSettlementPI.objects.filter(payment_pi_breakdown__pi_breakdown__pi__parent_order=item).aggregate(total_paid=Sum('payment_value'))['total_paid'] or 0
        # print('total_paid_against_request1',total_paid_against_request)

        # ConsolidatedCommercialBudgets for this budget
        commercial_costings = commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(
            budget_style__budget_name__id=item.budget.id
        )

        total_ac1_cost = total_ac2_cost = 0
        total_commercial_cost = 0

        for commercial in commercial_costings:
            summary = merchant_global_function.style_wise_final_budget_summary(item.budget.id, commercial)
            total_commercial_cost += summary.get('bulk_commercial_cost', 0)
            total_ac1_cost += summary.get('bulk_agent_commision1_cost', 0)
            total_ac2_cost += summary.get('bulk_agent_commision2_cost', 0)

        # Add commission if payment mode is bank_deduction
        if item.budget.agent_commission1_payment_mode == 'bank_deduction':
            total_commission += total_ac1_cost
        if item.budget.agent_commission2_payment_mode == 'bank_deduction':
            total_commission += total_ac2_cost

        # Bill of exchange related
        f_nd_b_request_ids = f_nd_b_export_request_models.BillOfExchange.objects.filter(
            com_request__export_request__budget=item.budget
        ).values_list('f_nd_b_request', flat=True).distinct()

        bill_of_exchange = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(
            id__in=list(f_nd_b_request_ids)
        ).aggregate(bill_of_exchange_value=Sum('bill_submitted_value'))['bill_of_exchange_value'] or 0

        total_bill_of_exchange += bill_of_exchange

        # Realized bill
        realized_bill_qs = bill_realisation_models.BillsRealisation.objects.filter(
            bill_collcation__id__in=list(f_nd_b_request_ids)
        )
        realized_bill = sum(obj.realised_value for obj in realized_bill_qs)
        total_realized_bill += realized_bill
        # total_paid_against_request += btb_settlement_models.BTBSettlementPI.objects.filter(payment_pi_breakdown__pi_breakdown__pi__parent_order=item).aggregate(total_paid=Sum('payment_value'))['total_paid'] or 0
        

    return {
        "total_commission": total_commission,
        "total_bill_of_exchange": total_bill_of_exchange,
        "total_realized_bill": total_realized_bill,  # optional, include if needed,
        "total_paid_against_request":total_paid_against_request
    }



def liability_status_report_view(request):

    form=report_forms.LoanFilterForm()
    data_list=None
    totals=None
    if request.method == "POST":
        form = report_forms.LoanFilterForm(request.POST)
        if form.is_valid():
            company = form.cleaned_data.get("company")
            ids=[]
            for item in company:
                ids.append(item.id)
            file = form.cleaned_data.get("file")
            purpose = form.cleaned_data.get("purpose")
            if ids:
                form.fields["file"].queryset=files_models.Files.objects.filter(beneficiary_company__id__in=ids,is_active=True)
            data_list=financial_calculation_models.FinancialCalculations.objects.filter(is_settlement_done=False,file__is_active=True)
            if company:
                data_list=data_list.filter(finance_company__in=company)
            if file:
                data_list=data_list.filter(file__in=file)
            if purpose:
                data_list=data_list.filter(purpose=purpose)
            total_value_tk = 0
            total_remaining = 0
            total_interest = 0
            total_dollar = 0

            for obj in data_list:
                total_value_tk += obj.value_tk or 0
                total_remaining += obj.remaining_principle or 0
                total_interest += obj.due_interest or 0
                total_dollar += obj.value_dollar or 0

            totals = {
                "value_tk": total_value_tk,
                "remaining": total_remaining,
                "interest": total_interest,
                "dollar": total_dollar
            }

    context = {
        "form": form,
        'data_list':data_list,
        "totals": totals
    }
    return render(request, "f_nd_b_app/report/liability_status.html", context)