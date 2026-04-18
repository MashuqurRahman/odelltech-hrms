
from django.shortcuts import redirect, render, get_list_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models, IntegrityError
from collections import defaultdict
from datetime import datetime
from django.db.models import Sum,Q,F
from django.http import JsonResponse
from ..models import choices
from ..models import back_to_back_models,files_models
from merchant_app.models import budget_models, lot_number_models,sales_contract_models,btb_opening_request_models
from ..forms import report_forms,file_forms
from accounts_app.models import f_nd_b_user_models

from django.db.models import Sum, F, Case, When, DecimalField
from collections import defaultdict
from collections import defaultdict
from merchant_app.models import export_request_models
from commercial_app.models import export_models
from f_nd_b_app.models import bill_realisation_models, f_nd_b_export_request_models,btb_settlement_models


def individual_order_report_function(file_id,order_id):

    file = files_models.Files.objects.get(id=file_id)
    order_no = files_models.BacklogBudgets.objects.get(id=order_id)

    budget_extra_info = files_models.BudgetExtraInfo.objects.filter(order=order_no)
    try:
        cm_savings = order_no.budget.cm_saving
    except:
        cm_savings=0

    costing_queryset = files_models.BacklogBudgetCosting.objects.filter(
        parent_file=file,
        order_no__id=order_id
    )

    grouped_data = defaultdict(list)
    group_totals = defaultdict(lambda: {
        'costing_total': 0,
        'pi_total': 0,
        'balance_total': 0
    })

    grand_total_costing = 0
    grand_pi_value = 0
    grand_balance = 0
    actual_balance=0
    btb_budget= 0
    for costing in costing_queryset:
        material_type = ['fabrics','accessories','wash','embroidery','print','material_test']
        if order_no.budget is None:
            if costing.material_type in material_type:
                btb_budget += costing.cost_per_unit*costing.booking_quantity
        else:
            if costing.original_material_type in material_type:
                btb_budget += costing.cost_per_unit*costing.booking_quantity
       

        pi_qs =pi_obj_obj= files_models.BacklogPIBreakdown.objects.filter(
            backlog_budget_costing=costing
        )


        pi_total = sum(pi.pi_value for pi in pi_obj_obj)

        # Calculate balance
        balance = costing.costing_value - pi_total
        # material_type = costing.material_type
        material_type = costing.original_material_type
        

        # Store costing + related PI queryset
        grouped_data[material_type].append({
            'costing': costing,
            'pi_qs': pi_qs,        # Store queryset for template
            'pi_value': pi_total,  # Sum of PI values
            'balance': balance,
            'item_value_in_pi':pi_obj_obj.first()
           
        })

        # Update group totals
        group_totals[material_type]['costing_total'] += costing.costing_value
        group_totals[material_type]['pi_total'] += pi_total
        group_totals[material_type]['balance_total'] += balance

        # Update grand totals
        grand_total_costing += costing.costing_value
        grand_pi_value += pi_total
        grand_balance += balance

        # Actual BTB total
        

    grand_total_actual_financed_qs = files_models.BacklogPI.objects.filter(
        order_no=order_no,management_status='Approved'
    )

    grand_total_actual_financed = sum(pi.pi_value for pi in grand_total_actual_financed_qs)

    actual_balance = grand_total_costing - grand_total_actual_financed

    order_extra_info = files_models.BudgetExtraInfo.objects.filter(order=order_no)
   
    try:
        cm = order_extra_info.get(heading='cm').heading_value
    except:
        cm = 0
    try:
        profit_margin = order_extra_info.get(heading='profit_margin').heading_value
    except:
        profit_margin = 0
    try:
        gmt_qty = order_extra_info.get(heading='gmt_qty').heading_value
    except:
        gmt_qty = 0


    total_budget_value=grand_total_costing+cm+profit_margin+cm_savings

    context = {
        'file': file,
        'order_no': order_no,
        'grouped_data': dict(grouped_data),
        'group_totals': dict(group_totals),
        'grand_total_costing': grand_total_costing,
        'grand_pi_value': grand_pi_value,
        'grand_balance': grand_balance,
        'actual_balance': actual_balance,
        'budget_extra_info':budget_extra_info,
        'grand_total_actual_financed':grand_total_actual_financed,
        'actual_balance': actual_balance,
        'cm':cm+cm_savings,
        'profit_margin':profit_margin,
        'gmt_qty':gmt_qty,
        'total_budget_value':total_budget_value,
        'btb_budget':btb_budget

    }
    return context



from django.db.models import Min, Max


def orderwise_financial_summary(order):
    if order.budget:
        budget = budget_models.BudgetNames.objects.get(id=order.budget.id)
        order_summary = individual_order_report_function(order.file.id, order.id)

        submitted_export_req_value = export_request_models.ExportSizewiseQuantity.objects.filter(export_request__budget=budget,export_request__com_submission='submitted').aggregate(export_value=Sum('export_value'))['export_value'] or 0

        invoiced_value_obj = export_models.CommercialExportRequests.objects.filter(export_request__budget=budget)
        invoiced_value=0
        export_qty=0
        for item in invoiced_value_obj:
            invoiced_value+=item.shipped_value
            export_qty+=item.actual_total_qty

        # invoiced_value = export_models.InvoiceSizewiseQuantity.objects.filter(export_request__budget=budget).aggregate(invoice_value=Sum('com_value'))['invoice_value'] or 0
        # extra_invoiced_value = export_models.InvoiceExtraCost.objects.filter(export_request__budget=budget).aggregate(invoice_extra_cost=Sum('cost'))['invoice_extra_cost'] or 0
        budget_style_list=budget_models.Budgets.objects.filter(budget_name=budget).values_list('style',flat=True)
        shipment_start_date, shipment_end_date = lot_number_models.LotNumbers.objects.filter(
            purchase_number__style__id__in=list(budget_style_list)
        ).aggregate(
            Min('shipment_date'),
            Max('shipment_date')
        ).values()
        if not shipment_start_date or not shipment_end_date:
            shipment_start_date = None
            shipment_end_date = None
        f_nd_b_request_ids = f_nd_b_export_request_models.BillOfExchange.objects.filter(com_request__export_request__budget=budget).values_list('f_nd_b_request',flat=True).distinct()
        bill_of_exchange = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(id__in=list(f_nd_b_request_ids)).aggregate(bill_of_exchange_value=Sum('bill_submitted_value'))['bill_of_exchange_value'] or 0

        realized_bill_qs= bill_realisation_models.BillsRealisation.objects.filter(bill_collcation__export_request__budget=budget)

        realized_bill= sum(obj.realised_value for obj in realized_bill_qs)

        balance = order_summary['total_budget_value']-float(realized_bill)

        btb_payment_request_qs=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi__parent_order=order,payment_request__manager_approval_status='Approved')
        total_payment_requested = sum(obj.consignment_value for obj in btb_payment_request_qs)

        total_paid_against_request = btb_settlement_models.BTBSettlementPI.objects.filter(payment_pi_breakdown__pi_breakdown__pi__parent_order=order).aggregate(total_paid=Sum('payment_value'))['total_paid'] or 0
        total_btb_open=back_to_back_models.LCOpenedRequests.objects.filter(old_parent_budget=order).aggregate(total_btb=Sum('value'))['total_btb'] or 0
        # total_btb_open = sum(

        #     c.pi_value
        #     for c in files_models.BacklogPI.objects.filter(order_no=order,management_status="Approved",payment_type='btb',btb_lc_file_old_pi__isnull=False)
        # )
        context = {
        'file':order_summary['file'],
        'order_no':order_summary['order_no'],
        'order_value':order_summary['total_budget_value'],
        'gmt_qty':order_summary['gmt_qty'],
        'submitted_export_request': submitted_export_req_value,
        'invoiced_value': invoiced_value,
        'bill_of_exchange': bill_of_exchange,
        'realization':realized_bill,
        'balance': balance,
        'btb_budget':order_summary['btb_budget'],
        'total_document_requested': total_payment_requested,
        'paid_amount': total_paid_against_request,
        'total_btb_open':total_btb_open,
        'shipment_start_date':shipment_start_date,
        'shipment_end_date':shipment_end_date,
        'export_qty':export_qty,


        }
    else:

        order_summary = individual_order_report_function(order.file.id, order.id)
        btb_payment_request_qs=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi__parent_order=order)
        # btb_payment_request_qs=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(id=1188)
        # print('ashraf',btb_payment_request_qs)
        total_payment_requested = sum(obj.consignment_value for obj in btb_payment_request_qs)
        total_paid_against_request = btb_settlement_models.BTBSettlementPI.objects.filter(payment_pi_breakdown__pi_breakdown__pi__parent_order=order).aggregate(total_paid=Sum('payment_value'))['total_paid'] or 0
        total_btb_open=back_to_back_models.LCOpenedRequests.objects.filter(old_finance_budget=order).aggregate(total_btb=Sum('value'))['total_btb'] or 0
        context = {
        'file':order_summary['file'],
        'order_no':order_summary['order_no'],
        'order_value':order_summary['total_budget_value'],
        'gmt_qty':order_summary['gmt_qty'],
        'submitted_export_request': 0,
        'invoiced_value': 0,
        'bill_of_exchange': 0,
        'realization':0,
        'balance': 0,
        'btb_budget':order_summary['btb_budget'],
        'total_document_requested': total_payment_requested,
        'paid_amount': total_paid_against_request,
        'total_btb_open':total_btb_open,
        'export_qty':0,


    }

    return context
    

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



from django.db.models import Sum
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
    lc_opened_list =[]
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
                # print("req",req,"PI", req.old_request.id)
                lc_opened_list.append(req.old_request.id)
                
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
        
        'grand_finance_total': 0,
        'grand_finance_total_balance': 0,
        'grand_total_budgeted_fab_acc_total':0,
        'grand_total_budgeted_fab_acc_total_percent':0,
        'grand_total_fabric_expense': 0,
        'grand_total_accessories_expense': 0,
        'grand_total_commercial_expense': 0,
        'grand_total_expense': 0,
        'grand_total_expense_balance': 0,
        'grand_fabric_accessories_btb_open':0,
        'grand_fabric_accessories_btb_open_left':0,
        'grand_fabric_accessories_btb_open_left_with_cash':0


    }

    # Defined types to avoid repeated lists inside loop
    commercial_types = {'other','commercial','profit_margin','a_c_1','a_c_2','freight','insurance','duty','courier'}
    accessories_types = {'accessories','wash','embroidery','print','material_test'}
    grand_total_budgeted_fab_acc_total=0
    grand_total_acc_fab_btb_open=0
    for order in orders:

        costings = order.backlogBudgetCosting_order_no.all()
        extras = order.budget_extra_info_order.all()
        

        # ==== COSTING TOTALS ====

        if order.order_no != 1001:
            total_costing = sum(c.costing_value for c in costings)
            total_fabric = sum(c.costing_value for c in costings if c.original_material_type == 'fabrics' or c.original_material_type == None)
            total_accessories = sum(c.costing_value for c in costings if c.original_material_type in accessories_types)
        else:
            total_costing =0
            total_fabric =0
            total_accessories =0
        # total_costing = sum(c.costing_value for c in costings)
        total_commercial = sum(c.costing_value for c in costings if c.original_material_type in commercial_types)
        # print('order',order.id,total_commercial)
        total_material = total_costing - total_commercial
        grand_total_budgeted_fab_acc_total +=(total_fabric+total_accessories)
     

        total_fabric_expense = sum(
           
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(parent_order=order,manager_approval_status="Approved",payment_type='btb') if c.material_type == 'fabrics'
        )
        total_accessories_expense = sum(
           
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(parent_order=order,manager_approval_status="Approved",payment_type='btb') if c.material_type in accessories_types
        )

        total_commercial_expense = sum(
           
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(parent_order=order,manager_approval_status="Approved",payment_type='btb') if c.material_type in commercial_types
        )

        total_expense = total_fabric_expense+total_accessories_expense+total_commercial_expense
        expense_balance = total_costing-total_expense
        
        


        pi_total_fabric = sum(
           
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(order_no=order,management_status="Approved",payment_type='btb') if c.material_type == 'fabrics'
        )
        total_fabric_btb_open = sum(
           
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(order_no=order,management_status="Approved",payment_type='btb',btb_lc_file_old_pi__isnull=False) if c.material_type == 'fabrics'
        )
  
        total_accessories_btb_open = sum(
            
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(order_no=order,management_status="Approved",payment_type='btb',btb_lc_file_old_pi__isnull=False) if c.material_type in accessories_types
            
        )
        total_cash_open = sum(
            
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(order_no=order,management_status="Approved",cash_payment_old_pi__isnull=False).exclude(payment_type='btb')
            
        )
        pi_total_accessories = sum(
            
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(order_no=order,management_status="Approved",payment_type='btb') if c.material_type in accessories_types
            
        )
        # pi__order_no__id=order.id,pi__management_status="Approved"
        pi_total_commercial = sum(
      
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(order_no=order,management_status="Approved",payment_type='btb') if c.material_type in commercial_types
        )
        # ==== EXTRA INFO ====
        total_extra_value = sum(e.heading_value for e in extras if e.heading != 'gmt_qty')
        gmt_qty = sum(e.heading_value for e in extras if e.heading == 'gmt_qty')
        total_cm = sum(e.heading_value for e in extras if e.heading == 'cm')
        costings_obj=costings.first()
        cm_saving = costings_obj.budget.cm_saving if costings_obj.budget else 0
        grand_total_extra_value = total_costing + total_extra_value+cm_saving
        total_extra_value=total_extra_value+cm_saving
       
        total_acc_fab_btb_open= float(total_fabric_btb_open+total_accessories_btb_open)

        grand_total_acc_fab_btb_open+=total_acc_fab_btb_open
        total_btb_left_balance = float(
            (total_fabric + total_accessories) - total_acc_fab_btb_open
        )
        total_btb_left_balance_with = (float(
            (total_fabric + total_accessories) - total_acc_fab_btb_open
        ))-total_cash_open

        lend_to_other_order_pis = files_models.BacklogPI.objects.filter(order_no=order,management_status='Approved').exclude(parent_order=order,management_status='Approved')
        total_lending = sum(pi.pi_value for pi in lend_to_other_order_pis )
        summary_list.append({
            'total_fabric_accessories_btb_open':total_acc_fab_btb_open,
            'total_fabric_accessories_btb_open_percent':(
                    ((total_acc_fab_btb_open) / grand_total_extra_value) * 100
                    if grand_total_extra_value not in [0, None]
                    else 0
                ),
            'total_btb_left':total_btb_left_balance,
            'total_btb_left_with_cash':total_btb_left_balance_with,
            'order': order,
            'total_sc_value': grand_total_extra_value,
            'gmt_qty': gmt_qty,
            'total_cm': total_extra_value,
            'total_commercial_other_cost': total_commercial,
            'total_material': total_material,
            'pi_total_fabric': pi_total_fabric,
            'pi_total_accessories': pi_total_accessories,
            'pi_total_commercial': pi_total_commercial,
            'total_fabric_expense':total_fabric_expense,
            'total_accessories_expense':total_accessories_expense,
            'total_commercial_expense':total_commercial_expense,
            'total_expense':total_expense,
            'expense_balance':expense_balance,
           
            'total_fabric': total_fabric,
            'total_accessories': total_accessories,
            'total_fianice':pi_total_fabric + pi_total_accessories + pi_total_commercial,
            'fianice_balance':total_costing - (pi_total_fabric + pi_total_accessories + pi_total_commercial),
            'total_lending':total_lending,
            'budgeted_fab_acc_total':total_fabric+total_accessories,
            # 'budgeted_fab_acc_total_percent':((total_fabric+total_accessories)/grand_total_extra_value)*100,
            'budgeted_fab_acc_total_percent': (
                    ((total_fabric + total_accessories) / grand_total_extra_value) * 100
                    if grand_total_extra_value not in [0, None]
                    else 0
                )
            
        })
        # print((pi_total_fabric + pi_total_accessories + pi_total_commercial),)
        # ==== GRAND TOTALS ====
        grand_totals['grand_total_sc_value'] += grand_total_extra_value
        grand_totals['grand_total_cm'] += total_extra_value
        grand_totals['grand_gmt_gty'] += gmt_qty
        grand_totals['grand_total_commercial_other_cost'] += total_commercial
        grand_totals['grand_total_material'] += total_material
        grand_totals['grand_total_fabric'] += total_fabric
        grand_totals['grand_total_accessories'] += total_accessories
        grand_totals['grand_total_fabric_btb_open'] += pi_total_fabric
        grand_totals['grand_total_accessories_btb_open'] += pi_total_accessories
        grand_totals['grand_finance_total'] += pi_total_accessories+pi_total_fabric+pi_total_commercial
        grand_totals['grand_total_commercial_other_btb_open'] += pi_total_commercial
        
        grand_totals['grand_total_budgeted_fab_acc_total'] = grand_total_budgeted_fab_acc_total

        # grand_totals['grand_total_budgeted_fab_acc_total_percent'] = (grand_total_budgeted_fab_acc_total/grand_totals['grand_total_sc_value'])*100
        if grand_totals['grand_total_sc_value'] != 0:
            grand_totals['grand_total_budgeted_fab_acc_total_percent'] = (
                grand_total_budgeted_fab_acc_total / grand_totals['grand_total_sc_value']
            ) * 100
            grand_totals['grand_total_acc_fab_btb_open'] = (grand_total_acc_fab_btb_open/grand_totals['grand_total_sc_value'])*100
        else:
            grand_totals['grand_total_budgeted_fab_acc_total_percent'] = 0
            grand_totals['grand_total_acc_fab_btb_open'] = 0



        grand_totals['grand_total_fabric_expense']+=total_fabric_expense
        grand_totals['grand_total_accessories_expense']+=total_accessories_expense
        grand_totals['grand_total_commercial_expense']+=total_commercial_expense
        grand_totals['grand_total_expense']+=total_expense
        grand_totals['grand_total_expense_balance']+=expense_balance
        # print('order.is_trackless',order.is_trackless)
        
        grand_totals['grand_fabric_accessories_btb_open']+=total_acc_fab_btb_open
        if order.is_trackless == False:
            grand_totals['grand_finance_total_balance'] += total_costing-(pi_total_accessories+pi_total_fabric+pi_total_commercial)
            grand_totals['grand_fabric_accessories_btb_open_left']+=total_btb_left_balance
            grand_totals['grand_fabric_accessories_btb_open_left_with_cash']+=total_btb_left_balance_with



 
   
    return summary_list, grand_totals



def file_wise_order_report(file_id):
    file = files_models.Files.objects.get(id=file_id.id)
    orders = files_models.BacklogBudgets.objects.filter(file=file).order_by('order_no')

    final_result = {}

    for order_no in orders:

        budget_extra_info = files_models.BudgetExtraInfo.objects.filter(order=order_no)

        costing_queryset = files_models.BacklogBudgetCosting.objects.filter(
            parent_file=file,
            order_no=order_no
        )

        grouped_data = defaultdict(list)
        # grouped_data = []
        group_totals = defaultdict(lambda: {
            'costing_total': 0,
            'pi_total': 0,
            'balance_total': 0,
            'rowspan': 1
        })

        grand_total_costing = 0
        grand_pi_value = 0
        grand_balance = 0




            # pi_row_count

            # if mtype not in grouped_data:
            #     grouped_data[mtype] = {
            #         "rowspan": 0,         # initialized once
            #         "items": []
            #     }

            # grouped_data[mtype]["rowspan"] += pi_row_count
        # Build grouped structure
        for costing in costing_queryset:
            pi_qs = files_models.BacklogPIBreakdown.objects.filter(
                backlog_budget_costing=costing,pi__manager_approval_status="Approved"
            )

            pi_total = sum(pi.pi_value for pi in pi_qs)
            balance = costing.costing_value - pi_total
            material_type = costing.original_material_type if costing.original_material_type  else "fabrics" 

            grouped_data[material_type].append({
                'costing': costing,
                'pi_qs': pi_qs,
                'pi_value': pi_total,
                'balance': balance,
            })
            group_totals[material_type]['rowspan'] +=len(pi_qs) if len(pi_qs) else 1
            group_totals[material_type]['costing_total'] += costing.costing_value
            group_totals[material_type]['pi_total'] += pi_total
            group_totals[material_type]['balance_total'] += balance

            grand_total_costing += costing.costing_value
            grand_pi_value += pi_total
            grand_balance += balance

      

        cm = budget_extra_info.filter(heading='cm').first()
        cm = cm.heading_value if cm else 0

        pm = budget_extra_info.filter(heading='profit_margin').first()
        pm = pm.heading_value if pm else 0

        gmt = budget_extra_info.filter(heading='gmt_qty').first()
        gmt = gmt.heading_value if gmt else 0

        total_budget_value = grand_total_costing + cm + pm
        lend_to_other_order_pis = files_models.BacklogPI.objects.filter(order_no=order_no,management_status='Approved').exclude(parent_order=order_no,management_status='Approved')
        total_lending = sum(pi.pi_value for pi in lend_to_other_order_pis )
        final_result[order_no.id] = {
            'file': file,
            'order_no': order_no,
            'grouped_data': dict(grouped_data),
            'group_totals': dict(group_totals),
            'grand_total_costing': grand_total_costing,
            'grand_pi_value': grand_pi_value,
            'grand_balance': grand_balance,
            # 'actual_balance': actual_balance,
            # 'grand_total_actual_financed': grand_total_actual_financed,
            'cm': cm,
            'profit_margin': pm,
            'gmt_qty': gmt,
            'total_budget_value': total_budget_value,
            'total_lending':total_lending,
           
        }

    return final_result




def Lend_to_Others_details(request,pk):
    lend_to_other_order_pis = files_models.BacklogPI.objects.filter(order_no__id=pk,management_status='Approved').exclude(parent_order__id=pk,management_status='Approved')
    total_lending = sum(pi.pi_value for pi in lend_to_other_order_pis )
    context={
        'lend_to_other_order_pis':lend_to_other_order_pis,
        'total_lending':total_lending,
        'order_no':files_models.BacklogBudgets.objects.get(id=pk)
    }
    return render(request, 'f_nd_b_app/report/Lend_to_Others.html', context)
def order_that_lend_to_other_orders(order_id):
    lend_to_other_order_pis = files_models.BacklogPI.objects.filter(order_no__id=order_id,management_status='Approved').exclude(parent_order__id=order_id,management_status='Approved')
    total_lending = sum(pi.pi_value for pi in lend_to_other_order_pis )
    return { 'lend_to_other_order_pis':lend_to_other_order_pis,'total_lending':total_lending}






    

        

    

        





