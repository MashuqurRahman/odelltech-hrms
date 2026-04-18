from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import budget_models, merchant_team_models, style_models, purchase_order_models, accessory_models, fabric_models, lot_number_models, fabric_unit_models, accessory_unit_models,wash_models,embroidery_models,cm_models,print_models,commercial_and_other_models,merchant_team_user_models, supplier_models,material_test_models
from merchant_app.forms import budget_forms,accessory_forms
from merchant_app.forms import budget_forms
from datetime import date
import random
from django.contrib import messages
from django.forms import modelformset_factory
from django.db.models import Sum
from merchant_app.views import global_function
from django.db import IntegrityError
from django.db.models import Q
from registration_app.models import user_models
from django.forms import inlineformset_factory
from django.db import transaction

@login_required
def summarized_budget_report_views(request, id):
    budget = budget_models.BudgetNames.objects.get(id=id)


    #stylewise details
    prices = budget_models.CMPTWStylewisePrices.objects.filter(budget=budget)
    style_details_list = []
    prices_total_gmt = 0
    total_cm =0
    for item in prices:
        try:
            cm =budget_models.CMPTW_CMS.objects.get(budget__id=id,style=item.style).price
        except:
            cm = 0
        gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = list(budget_models.BudgetPOS.objects.filter(budget_name__id=id,purchase_order__style=item.style).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))['quantity__sum'] or 0
        
        prices_total_gmt+=gmt_qty
        cm=cm*gmt_qty
        total_cm +=cm
        temp = {
            'price_obj': item,
            'style': item.style,
            'gmt_qty':gmt_qty,
            'cm_pc':cm,
            'cm':cm ,

            
        }
        style_details_list.append(temp)

    #details_grand_total
    total_budgeted_prices={}
    quoted_price =0
    commercial =0
    agent = 0
    profit =0
    other = 0
    total_price = 0
    
    for item in prices:
        quoted_price+=item.total_quoted_price
        commercial+=item.commercial
        agent += item.agent_commission
        profit += item.profit_margin
        other += item.other
        total_price += item.total_price or 0
       

    total_budgeted_prices['quoted_price']=quoted_price or 0
    total_budgeted_prices['commercial']=commercial or 0
    total_budgeted_prices['agent']=agent or 0
    total_budgeted_prices['profit']=profit or 0
    total_budgeted_prices['other']=other or 0
    total_budgeted_prices['total_price']=total_price or 0
    total_budgeted_prices['gmt_qty']= prices_total_gmt or 0
    total_budgeted_prices['total_cm']= total_cm or 0
    total_budgeted_prices['avg_cm']= total_cm/prices_total_gmt









    fabric_budget = budget_models.CMPTW_Materials.objects.filter(budget__id=id, type='fabrics').order_by('description')
    total_fabric_cost = fabric_budget.aggregate(Sum('price'))['price__sum'] or 0
  
   

    materials_budget = budget_models.CMPTW_Materials.objects.filter(budget__id=id).order_by('type').order_by('id').exclude(type='fabrics')
    materials_budget = materials_budget.exclude(type='wash')
    total_gmt_qty =  lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = list(budget_models.BudgetPOS.objects.filter(budget_name__id=id).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))
    total_material_cost = materials_budget.aggregate(Sum('price')) or 0

    wash_budget = budget_models.CMPTW_Materials.objects.filter(budget__id=id, type='wash')
    total_wash_cost  = wash_budget.aggregate(Sum('price'))['price__sum'] or 0

    cm_queryset = budget_models.CMPTW_CMS.objects.filter(budget__id=id).order_by('-id')
    
    cm_list =[]
    total_cm = 0
    total_unit_cm = 0
    for item in cm_queryset:
        gmt = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = list(budget_models.BudgetPOS.objects.filter(budget_name__id=id,purchase_order__style=item.style).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))['quantity__sum'] or 0
        total_cm += item.price * gmt
        total_unit_cm+=item.price

        cm_list.append([item,gmt])


    #budget_summary
    budget_summary = {}
    budget_summary['total_gmt'] = total_gmt_qty['quantity__sum']
    budget_summary['fob_pc'] = total_budgeted_prices['total_price']/total_gmt_qty['quantity__sum']
    budget_summary['total_fob']=total_budgeted_prices['total_price']
    budget_summary['total_fob_75percent']=total_budgeted_prices['total_price']*(75/100)
    budget_summary['total_fob_25percent']=total_budgeted_prices['total_price']*(25/100)
    budget_summary['commercial'] = total_budgeted_prices['commercial']
    budget_summary['commercial_percent']= (total_budgeted_prices['commercial']/total_budgeted_prices['total_price'])*100
    budget_summary['agent_comm'] = total_budgeted_prices['agent']
    budget_summary['agent_comm_percent'] = (total_budgeted_prices['agent']/total_budgeted_prices['total_price'])*100
    budget_summary['fab_cost'] = total_fabric_cost
    budget_summary['fab_cost_percent'] = (total_fabric_cost/total_budgeted_prices['total_price'])*100
    budget_summary['total_material_cost'] = total_material_cost['price__sum']
    budget_summary['total_material_cost_percent'] = (budget_summary['total_material_cost']/total_budgeted_prices['total_price'])*100
    budget_summary['total_btb']=  budget_models.CMPTW_Materials.objects.filter(budget__id=id, payment_system='btb').aggregate(Sum('price'))['price__sum'] or 0
    budget_summary['total_btb_buyer_nominated']=  budget_models.CMPTW_Materials.objects.filter(budget__id=id, payment_system='btb',supplier_type='nominated').aggregate(Sum('price'))['price__sum'] or 0
    budget_summary['total_btb_own_source']=  budget_models.CMPTW_Materials.objects.filter(budget__id=id, payment_system='btb',supplier_type='own_source').aggregate(Sum('price'))['price__sum'] or 0
    budget_summary['total_cash']=  budget_models.CMPTW_Materials.objects.filter(budget__id=id, payment_system='cash').aggregate(Sum('price'))['price__sum'] or 0

    print(budget_models.CMPTW_Materials.objects.filter(budget__id=id, payment_system='btb',supplier_type='nominated'))






    print("total_wash_cost",total_wash_cost)









    context = {
        'materials_budget':materials_budget,
        'id': id,
        'budget':budget,
        "total_gmt_qty":total_gmt_qty,
        'total_cm':total_cm,
        'materials_budget':materials_budget,
        'cm_list':cm_list,
        "total_unit_cm":total_unit_cm,
        'style_details_list':style_details_list,
        "total_budgeted_prices":total_budgeted_prices,
        'fabric_budget':fabric_budget,
        'total_fabric_cost':total_fabric_cost,
        'total_wash_cost':total_wash_cost,
        'budget_summary':budget_summary,
        'wash_budget':wash_budget
       

    }
    return render(request, 'merchant_app/budget_report/summarized_budget.html', context )