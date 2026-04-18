
from django.shortcuts import redirect, render, get_list_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models, IntegrityError
from collections import defaultdict
from datetime import datetime
from django.db.models import Sum,Q,F
from django.http import JsonResponse
from f_nd_b_app.models import back_to_back_models,files_models
from merchant_app.models import budget_models, lot_number_models,sales_contract_models,btb_opening_request_models,merchant_team_user_models
from f_nd_b_app.forms import report_forms,file_forms
from accounts_app.models import f_nd_b_user_models

@login_required
def merchant_ajax_order_load_from_parent_file(request):
    parent_file_id = request.GET.get('parent_file_id')
    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin' :
        obj_list = files_models.BacklogBudgets.objects.filter(file=parent_file_id)
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        obj_list = files_models.BacklogBudgets.objects.filter(file=parent_file_id,budget__team__id__in=list(teams))
    return render(request, 'f_nd_b_app/ajax/load_parent_file_to_order_no.html', {'obj_list': obj_list})

def budget_costing_report_views(request):
    files_qs = files_models.Files.objects.all()
    if request.method == "POST":
        form = report_forms.OldBudgetCostingForm(request.POST)
    else:
        form = report_forms.OldBudgetCostingForm()
    form.fields['parent_file'].queryset = files_qs
    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data['parent_file']
        order_no = form.cleaned_data['order_no']
        file_order_list=file_wise_order_report(file,order_no)
        summary_list, grand_totals = calculate_order_summary(file,order_no)
        # print('grand_totals',grand_totals)
        context = {
            'form': form,
            'file': file,
            'order_no': order_no,
            'final_result':file_order_list,
            'grand_totals':grand_totals
        }
        return render(request, 'merchant_report_app/budget_costing_report.html', context)

    return render(request, 'merchant_report_app/budget_costing_report.html', {'form': form})


def file_wise_order_report(file_id,order_no):
    file = files_models.Files.objects.get(id=file_id.id)
    orders = files_models.BacklogBudgets.objects.filter(id=order_no.id).order_by('order_no')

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

        for costing in costing_queryset:
            pi_qs = files_models.BacklogPIBreakdown.objects.filter(
                backlog_budget_costing=costing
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

        # ✅ Compute correct rowspan for each material type
        # new_grouped = {}
        # print('grouped_data',group_totals)
        # for material_type, entries in grouped_data.items():

        #     total_pi_rows = 0
        #     no_pi_count = 0

        #     for e in entries:
        #         if e['pi_qs']:
        #             total_pi_rows += e['pi_qs'].count()
        #         else:
        #             no_pi_count += 1

        #     rowspan = total_pi_rows + no_pi_count + 1
            
            # new_grouped[material_type] = {
            #     # "rowspan": len(grouped_data[material_type])+1,
            #     "items": entries
            # }

        # Total financed (approved PI)
        # financed_qs = files_models.BacklogPI.objects.filter(
        #     order_no=order_no, management_status='Approved'
        # )
        # grand_total_actual_financed = sum(pi.pi_value for pi in financed_qs)
        # actual_balance = grand_total_costing - grand_total_actual_financed

        cm = budget_extra_info.filter(heading='cm').first()
        cm = cm.heading_value if cm else 0

        pm = budget_extra_info.filter(heading='profit_margin').first()
        pm = pm.heading_value if pm else 0

        gmt = budget_extra_info.filter(heading='gmt_qty').first()
        gmt = gmt.heading_value if gmt else 0
        cm_saving = order_no.budget.cm_saving if order_no.budget else 0
        total_budget_value = grand_total_costing + cm + pm +cm_saving
        lend_to_other_order_pis = files_models.BacklogPI.objects.filter(order_no=order_no).exclude(parent_order=order_no,management_status='Approved')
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
            'cm_saving':cm_saving,
           
        }

    return final_result




def calculate_order_summary(file,order_no):
    # Prefetch all related data upfront to avoid N+1 queries
    orders = (
        files_models.BacklogBudgets.objects
        .filter(file=file,id=order_no.id)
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


    }

    # Defined types to avoid repeated lists inside loop
    commercial_types = {'other','commercial','profit_margin','a_c_1','a_c_2','freight','insurance','duty','material_test','courier'}
    accessories_types = {'accessories','wash','embroidery','print',}
    grand_total_budgeted_fab_acc_total=0
    for order in orders:
        # print('order',order.id)
        costings = order.backlogBudgetCosting_order_no.all()
        extras = order.budget_extra_info_order.all()

        # ==== COSTING TOTALS ====
        total_costing = sum(c.costing_value for c in costings)

        total_commercial = sum(c.costing_value for c in costings if c.original_material_type in commercial_types)
        total_fabric = sum(c.costing_value for c in costings if c.original_material_type == 'fabrics' or c.original_material_type == None)
        total_accessories = sum(c.costing_value for c in costings if c.original_material_type in accessories_types)

        total_material = total_costing - total_commercial

        grand_total_budgeted_fab_acc_total +=(total_fabric+total_accessories)

        total_fabric_expense = sum(
           
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(parent_order=order,) if c.material_type == 'fabrics'
        )
        total_accessories_expense = sum(
           
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(parent_order=order) if c.material_type in accessories_types
        )

        total_commercial_expense = sum(
           
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(parent_order=order) if c.material_type in commercial_types
        )

        total_expense = total_fabric_expense+total_accessories_expense+total_commercial_expense
        expense_balance = total_costing-total_expense
        
        


        pi_total_fabric = sum(
           
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(order_no=order) if c.material_type == 'fabrics'
        )
  
        pi_total_accessories = sum(
            
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(order_no=order) if c.material_type in accessories_types
            
        )
        # pi__order_no__id=order.id,pi__management_status="Approved"
        pi_total_commercial = sum(
      
            c.pi_value
            for c in files_models.BacklogPI.objects.filter(order_no=order) if c.material_type in commercial_types
        )
        # ==== EXTRA INFO ====
        total_extra_value = sum(e.heading_value for e in extras if e.heading != 'gmt_qty')
        gmt_qty = sum(e.heading_value for e in extras if e.heading == 'gmt_qty')
        total_cm = sum(e.heading_value for e in extras if e.heading == 'cm')
        costings_obj=costings.first()
        cm_saving = costings_obj.budget.cm_saving if costings_obj.budget else 0
        grand_total_extra_value = total_costing + total_extra_value+cm_saving
        total_extra_value=total_extra_value+cm_saving
        

        summary_list.append({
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
        grand_totals['grand_finance_total_balance'] += total_costing-(pi_total_accessories+pi_total_fabric+pi_total_commercial)
        grand_totals['grand_total_commercial_other_btb_open'] += pi_total_commercial
        
        grand_totals['grand_total_budgeted_fab_acc_total'] = grand_total_budgeted_fab_acc_total
        grand_totals['grand_total_budgeted_fab_acc_total_percent'] = (grand_total_budgeted_fab_acc_total/grand_totals['grand_total_sc_value'])*100



        grand_totals['grand_total_fabric_expense']+=total_fabric_expense
        grand_totals['grand_total_accessories_expense']+=total_accessories_expense
        grand_totals['grand_total_commercial_expense']+=total_commercial_expense
        grand_totals['grand_total_expense']+=total_expense
        grand_totals['grand_total_expense_balance']+=expense_balance



 
   
    return summary_list, grand_totals
