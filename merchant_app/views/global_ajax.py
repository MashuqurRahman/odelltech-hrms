from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import accessory_models, accessory_unit_models, budget_models, purchase_order_models, lot_number_models, fabric_models, production_request_models,style_models, sales_contract_models, terms_condition_models, buyer_info_models, size_scale_models, btb_opening_request_models
from merchant_app.forms import accessory_forms,accessory_unit_conversion_forms, export_request_forms, purchase_order_forms
from django.contrib import messages
from django.db import IntegrityError
from django.db.models import Sum, OuterRef, Exists
from django.http import JsonResponse
from django.forms import modelformset_factory
from f_nd_b_app.models import files_models
from ..forms import btb_opening_request_forms
from merchant_app.views import global_function

@login_required
def unit_load_ajax_view(request):
   
    accessory_id = request.GET.get('accessoryId')
    
    accessory = accessory_models.Accesories.objects.get(id = accessory_id)
    units = accessory_unit_models.AccessoryUnits.objects.filter(type__id = accessory.unit_type.id)

    context = {
        'units' : units
    }

    return render(request, 'merchant_app/query/materials/accessories/material_accessories/load_unit.html', context)

@login_required
def btb_payment_request_material_load(request):
    # pi_id = request.GET.get('piID')
    pi_ids = request.GET.getlist('piID[]') 
    PaymentRequestBreakdownFormset = modelformset_factory(files_models.BacklogPIBreakdown, form=btb_opening_request_forms.PaymentRequestBreakdownForm,extra=0)
    
    pi_material_formset = PaymentRequestBreakdownFormset(queryset= files_models.BacklogPIBreakdown.objects.filter(pi__id__in=pi_ids),prefix='pi_material_formset')
    context = {
        
        'pi_material_formset':pi_material_formset
    }
    return render(request, 'merchant_app/pi/pi_material_form_load.html', context)


@login_required
def btb_payment_request_material_add_form_load(request):
    pi_ids = request.GET.getlist('piID[]') 
    request_id = request.GET.get('request_id')
    PaymentRequestBreakdownFormset = modelformset_factory(files_models.BacklogPIBreakdown, form=btb_opening_request_forms.PaymentRequestBreakdownForm,extra=0)
    used_breakdown_ids = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(
        pi_breakdown__pi__id__in=pi_ids, payment_request__id=request_id
    ).values_list('pi_breakdown_id', flat=True)
    
    pi_material_formset = PaymentRequestBreakdownFormset(queryset= files_models.BacklogPIBreakdown.objects.filter(pi__id__in=pi_ids).exclude(id__in=used_breakdown_ids), prefix='pi_material_formset')
    context = {
        'pi_material_formset':pi_material_formset
    }
    return render(request, 'merchant_app/pi/add_pi_material_form.html', context)


@login_required
def ajax_load_style_from_budget(request):
    budget_id = request.GET.get('budget_id')
    obj_list = budget_models.Budgets.objects.filter(budget_name__id=budget_id)
    return render(request, 'merchant_app/production_request/ajax/load_style.html', {'obj_list': obj_list})

@login_required
def ajax_load_pos_from_style(request):
    style_id = request.GET.get('style_id')
    budget = get_object_or_404(budget_models.Budgets, id=style_id)
    all_pos = purchase_order_models.PurchaseOrders.objects.filter(style=budget.style)

    valid_pos = []
    for po in all_pos:
        lots = lot_number_models.LotNumbers.objects.filter(purchase_number=po)
        lot_ids = lots.values_list('id', flat=True)
        used_lot_ids = production_request_models.ProductionRequestLots.objects.filter(lot_number__in=lot_ids).values_list('lot_number', flat=True).distinct()
        if set(lot_ids) - set(used_lot_ids):
            valid_pos.append(po)
    return render(request, 'merchant_app/production_request/ajax/load_style.html', {'obj_list': valid_pos})

@login_required
def ajax_load_lotno_from_pos(request):
    pos_ids = request.GET.getlist('pos_ids[]')
    obj_list = lot_number_models.LotNumbers.objects.filter(purchase_number_id__in=pos_ids, production_request_lot_no__isnull=True)
    return render(request, 'merchant_app/production_request/ajax/load_style.html', {'obj_list': obj_list})

@login_required
def ajax_load_lotno_from_style(request):
    style_id = request.GET.get('style_id')
    style = get_object_or_404(budget_models.Budgets, id=style_id)
    obj_list = lot_number_models.LotNumbers.objects.filter(purchase_number__style=style.style, production_request_lot_no__isnull=True)
    return render(request, 'merchant_app/production_request/ajax/load_style.html', {'obj_list': obj_list})

@login_required
def ajax_load_ttl_from_pos(request):
    lots_ids = request.GET.getlist('lots_ids[]')
    ttl_value = lot_number_models.LotNumbers.objects.filter(id__in=lots_ids).aggregate(total_value=Sum('quantity'))['total_value'] or 0
    total_value = 0
    total_cost = 0
    if lots_ids:
        first_lot = lot_number_models.LotNumbers.objects.filter(id=lots_ids[0]).select_related('purchase_number__style').first()
        if first_lot:
            style_obj = first_lot.purchase_number.style
            cost_summary = global_function.costing_summary_calculation(style_obj.id)
            if style_obj.mode_of_price=='FOB':
                total_cost = cost_summary['fob']

    total_value = total_cost * ttl_value
    item_data = {
        'ttl': ttl_value,
        'total_value': round(total_value, 4)
    }
    return JsonResponse({'item_obj': item_data})

# LOAD READ ONLY FIELD DATA
@login_required
def ajax_load_read_only_data_from_style(request):
    style_id = request.GET.get('style_id')
    obj_list = budget_models.Budgets.objects.get(id=style_id)
    style_obj = obj_list.style
    cost_summary = global_function.costing_summary_calculation(style_obj.id)
    if style_obj.mode_of_price=='FOB':
        total_cost = cost_summary['fob']
    
    style = get_object_or_404(budget_models.Budgets, id=style_id)
    total_quantity = lot_number_models.LotNumbers.objects.filter(purchase_number__style=style.style).aggregate(total_qty=Sum('quantity'))['total_qty'] or 0

    fabric_compositions = fabric_models.FabricMaterials.objects.filter(style=style_obj).select_related('fabric').values_list('fabric__composition', flat=True)
    fabrication = ','.join(filter(None, fabric_compositions))

    item_data = {
        'items': obj_list.style.style_description,
        'smv': obj_list.style.cost_cm_style.smv,
        'fob': round(total_cost, 4),
        'gmt': total_quantity,
        'fabrication': fabrication
    }
    return JsonResponse({'item_obj': item_data})


# @login_required
# def ajax_pi_form_load(request):
#     budget_id = request.GET.getlist('BudgetID')
  
#     BacklogPOFormFormset = modelformset_factory(budget_models.BudgetPOS, form=pi_upload_forms.BacklogPOForm,extra=0)
#     BacklogPOFormSet_formset = BacklogPOFormFormset(queryset=budget_models.BudgetPOS.objects.filter(budget_name__id__in=budget_id ).order_by('purchase_order__style'),prefix='po_formset')

#     PIMaterialMaFormset = modelformset_factory(files_models.BacklogBudgetCosting, form=pi_forms.BacklogBudgetCostingPIForm,extra=0)
#     budget_costings = files_models.BacklogBudgetCosting.objects.filter(budget__id__in=budget_id ).order_by('material_type')

#     pi_material_formset =PIMaterialMaFormset(queryset= budget_costings,prefix='material_formset')
    
#     context = {
#         'LC_OpenedRequestFormset':BacklogPOFormSet_formset,
#         'pi_material_formset':pi_material_formset
#     }
#     return render(request, 'merchant_app/pi/form_load.html', context)

@login_required
def get_unit_balance(request):
    costing_id = request.GET.get('costing_id')
    try:
        costing = files_models.BacklogBudgetCosting.objects.get(id=costing_id)
        unit = str(costing.unit) if costing.unit else ''
        data = {
            'unit': unit,
            'balance': round(costing.balance,3) or 0,
            'costing': round(costing.costing_value,3) or 0,
            'cost_per_unit': costing.cost_per_unit or 0
        }
    except files_models.BacklogBudgetCosting.DoesNotExist:
        data = {'unit': '', 'balance': 0}
    return JsonResponse(data)

@login_required
def ajax_load_style_export_budget(request):
    budget_id = request.GET.get('budget_id')
    obj_budget_list = budget_models.Budgets.objects.filter(budget_name__id=budget_id).values_list('style',flat=True)
    obj_list=style_models.Styles.objects.filter(id__in=list(obj_budget_list))
    return render(request, 'merchant_app/export/load_style.html', {'obj_list': obj_list})


@login_required
def ajax_load_style_to_lot_number(request):
    style_ids=request.GET.getlist('style[]')
    all_pos = purchase_order_models.PurchaseOrders.objects.filter(style__id__in=list(style_ids)).values_list('id',flat=True)
    obj_list=lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(all_pos))
    return render(request, 'merchant_app/export/load_lot_number.html', {'obj_list': obj_list})





@login_required
def load_buyer_from_budget(request):
    budget_id = request.GET.get('budget_id')
    budget_obj = budget_models.BudgetNames.objects.filter(id=budget_id).values_list("buyer_name", flat=True)
    obj_list = buyer_info_models.BuyerBanks.objects.filter(buyer__id__in=list(budget_obj))
    return render(request, 'merchant_app/production_request/ajax/load_buyer.html', {'obj_list': obj_list})
  
  
@login_required
def ajax_load_sales_contract_info(request):
    budget_id = request.GET.get('budget_id')
    obj_list = sales_contract_models.SalesContractBudgets.objects.filter(budget_id=budget_id).first()

    if obj_list.sales_contract.payment_terms and obj_list.sales_contract.payment_terms.terms == 'at_sight':
        terms = obj_list.sales_contract.payment_terms.terms.replace('_', ' ')
        payment_terms = f"{terms.capitalize()}"
    elif obj_list.sales_contract.payment_terms:
        terms = obj_list.sales_contract.payment_terms.terms.replace('_', ' ')
        payment_terms = f"{obj_list.sales_contract.payment_terms.days_need} days of {terms.capitalize()}"
    else:
        payment_terms = "N/A"

    data_list = {
        'delivery_terms': obj_list.sales_contract.delivery_terms.capitalize() if obj_list.sales_contract.delivery_terms else "N/A",
        'payment_terms': payment_terms,
        'lc_ship_date': obj_list.sales_contract.lc_ship_date if obj_list.sales_contract.lc_ship_date else "N/A",
        'lc_experty_date': obj_list.sales_contract.lc_experty_date if obj_list.sales_contract.lc_experty_date else "N/A",
        'sales_contract_no': obj_list.sales_contract.sales_contract_no if obj_list.sales_contract.sales_contract_no else "N/A",
    }

    return JsonResponse(data_list)

@login_required
def ajax_load_buyer_name_from_budget(request):
    budget_id = int(request.GET.get('budget_id'))
    budget_obj = budget_models.BudgetNames.objects.filter(id=budget_id).values_list("buyer_name", flat=True)
    obj_list = buyer_info_models.Buyers.objects.filter(id__in=list(budget_obj)).first()
    data_list = {
        'buyer_name': obj_list.name if obj_list else "N/A"
    }
    return JsonResponse(data_list)

@login_required
def ajax_load_po_from_style(request):
    style_id = request.GET.get('style_id')
    po_list = purchase_order_models.PurchaseOrders.objects.filter(style__id=style_id)
    return render(request, 'merchant_app/sizewise_quantity/ajax/load_po_from_style.html', {'po_list': po_list})

@login_required
def ajax_load_lot_no_from_po(request):
    po_id = request.GET.get('po_id')
    lot_no_list = lot_number_models.LotNumbers.objects.filter(purchase_number__id=po_id)
    return render(request, 'merchant_app/sizewise_quantity/ajax/load_lot_no_from_po.html', {'lot_no_list': lot_no_list})

@login_required
def ajax_load_readonly_field_from_lot_no(request):
    lot_no_id = request.GET.get('lot_no_id')
    obj_list = lot_number_models.LotNumbers.objects.get(id=lot_no_id)
    data_list = {
        'lot_no': obj_list.lot_number if obj_list.lot_number else "N/A",
        'fri_date': obj_list.fri_date if obj_list.fri_date else "N/A",
        'shipment_date': obj_list.shipment_date if obj_list.shipment_date else "N/A",
        'quantity': obj_list.quantity if obj_list.quantity else "N/A"
    }
    return JsonResponse(data_list)

@login_required
def ajax_load_size_scale_fromset(request):
    lot_no_id = request.GET.get('lot_no_id')
    formset_obj = size_scale_models.SizeScales.objects.filter(lot_number__id=lot_no_id).order_by('style_number')
    remaining_balance = 0
    for obj in formset_obj:
        remaining_balance += obj.balance
    SizeScaleFormset = modelformset_factory(size_scale_models.SizeScales, form=purchase_order_forms.LotDivisionSizeScaleForm, extra=0)
    formset = SizeScaleFormset(queryset=formset_obj)
    return render(request, 'merchant_app/purchase_orders/load_sizescale_formset.html', {'formset': formset, 'remaining_balance': remaining_balance})

@login_required
def ajax_load_item_from_pi(request):
    pi_id = request.GET.get('pi_id')
    item_obj = files_models.BacklogPIBreakdown.objects.filter(pi__id=pi_id)
    return render(request, 'merchant_app/btb_payment/load_item_from_pi.html', {'item_obj': item_obj})

@login_required
def ajax_load_po_from_style_in_lot_segregation(request):
    style_id = request.GET.get('style_id')
    budget_id = budget_models.Budgets.objects.filter(style__id=style_id).values_list('budget_name', flat=True)
    pos_id = budget_models.BudgetPOS.objects.filter(budget_name__id__in=list(budget_id)).values_list('purchase_order', flat=True)
    lot_id = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(pos_id)).values_list('purchase_number', flat=True)
    po_list = purchase_order_models.PurchaseOrders.objects.filter(id__in=list(lot_id), style=style_id)
    return render(request, 'merchant_app/sizewise_quantity/ajax/load_po_from_style.html', {'po_list': po_list})

@login_required
def ajax_load_new_po_from_style_in_lot_segregation(request):
    style_id = request.GET.get('style_id')
    budget_id = budget_models.Budgets.objects.filter(style__id=style_id).values_list('budget_name', flat=True)
    pos_id = budget_models.BudgetPOS.objects.filter(budget_name__id__in=list(budget_id)).values_list('purchase_order', flat=True)
    lot_id = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(pos_id)).values_list('purchase_number', flat=True)
    po_list = purchase_order_models.PurchaseOrders.objects.filter(style=style_id).exclude(id__in=list(lot_id))
    return render(request, 'merchant_app/sizewise_quantity/ajax/load_po_from_style.html', {'po_list': po_list})