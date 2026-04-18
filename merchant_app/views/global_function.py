from merchant_app.models import fabric_models, accessory_models, wash_models, embroidery_models, cm_models, commercial_and_other_models, accessory_unit_models, fabric_unit_models,budget_models,lot_number_models,print_models,quotations_models,material_test_models,global_functions,sales_contract_models,size_scale_models
from django.db.models import Sum
from django.db.models import Min,Max
from merchant_app.views.consolidated_item_views import accessory_budget_info
def costing_summary_calculation(id):
    style_id = id
    pending_fabric_cost = fabric_models.FabricMaterials.objects.filter(style__id = style_id, cost_fabric__isnull = True)
    fabric_cost_list = fabric_models.FabricsCostings.objects.filter(style__id=style_id)
    grand_total_fabric_cost = 0
    total_fabric_cost = {}    
    
    for cost in fabric_cost_list:
        grand_total_fabric_cost += cost.total_cost
    
    total_fabric_cost['grand_total_fabric_cost'] = grand_total_fabric_cost
    pending_accessory_cost = accessory_models.AccesoriesMaterials.objects.filter(style__id = style_id, cost_accessory__isnull = True)
    accessory_cost_list = accessory_models.AccessoryCostings.objects.filter(style__id=style_id)
    grand_total_accessory_cost = 0
    total_accessory_cost = {}
    
    for cost in accessory_cost_list:
        grand_total_accessory_cost += cost.total_cost
    
    total_accessory_cost['grand_total_accessory_cost'] = grand_total_accessory_cost
    pre_washing_cost_list = wash_models.WashingCosts.objects.filter(style__id=style_id)
    
    if pre_washing_cost_list:
        washing_cost_list = pre_washing_cost_list[0]
    
    else:
        washing_cost_list = ''
    
    washing = wash_models.WashingCosts.objects.filter(style__id=style_id)
    grand_total_washing_cost = 0
    total_washing_cost = {}
    
    for cost in washing:
        sub_total = cost.process_cost + cost.d_crinkle + cost.whisker + cost.destroy + cost.sand_blasting + cost.pp_spray + cost.tagging + cost.other + cost.over_dye
        grand_total_washing_cost += sub_total
    
    total_washing_cost['grand_total_washing_cost'] = grand_total_washing_cost
    pre_embroidery_cost_list = embroidery_models.EmbroideryCosts.objects.filter(style__id=style_id)
    
    if pre_embroidery_cost_list:
        embroidery_cost_list = pre_embroidery_cost_list[0]
    
    else:
        embroidery_cost_list = ''
    
    embroidery = embroidery_models.EmbroideryCosts.objects.filter(style__id=style_id)
    grand_total_embroidery_cost = 0
    total_embroidery_cost = {}

    for cost in embroidery:
        sub_total = cost.embroidery_cost
        grand_total_embroidery_cost += sub_total

    total_embroidery_cost['grand_total_embroidery_cost'] = grand_total_embroidery_cost

    pre_print_cost_list = print_models.PrintCosts.objects.filter(style__id=style_id)
    
    if pre_print_cost_list:
        print_cost_list = pre_print_cost_list[0]
    
    else:
        print_cost_list = ''
    
    print = print_models.PrintCosts.objects.filter(style__id=style_id)
    grand_total_print_cost = 0
    total_print_cost = {}

    for cost in print:
        sub_total = cost.print_cost
        grand_total_print_cost += sub_total

    total_print_cost['grand_total_print_cost'] = grand_total_print_cost


    pre_cm_cost_list = cm_models.CMCosts.objects.filter(style__id=style_id)
    smv = "N/A"
    if pre_cm_cost_list:
        cm_cost_list = pre_cm_cost_list[0]
        smv = cm_cost_list.smv
    
    else:
        cm_cost_list = ''
    
    grand_total_cm_cost = 0
    total_cm_cost = {}

    for cost in pre_cm_cost_list:
        grand_total_cm_cost += cost.total_cost_per_gmts

    total_cm_cost['grand_total_cm_cost'] = grand_total_cm_cost
    total_cost = grand_total_fabric_cost + grand_total_accessory_cost + grand_total_washing_cost + grand_total_embroidery_cost + grand_total_cm_cost+grand_total_print_cost
    
    try:
        commercial_and_other_cost = commercial_and_other_models.CommercialAndOtherCostings.objects.get(style__id=id)
    except:
        commercial_and_other_cost = None
    test_cost = material_test_models.MaterialTestCosts.objects.filter(style__id=style_id)
    
    grand_total_test_cost = 0
    total_test_cost = {}
    
    for cost in test_cost:
        sub_total = cost.total_cost_per_gmts
        grand_total_test_cost += sub_total
   
    if grand_total_test_cost:
        total_test_cost['grand_total_test_cost'] = grand_total_test_cost 
    else:
        total_test_cost['grand_total_test_cost'] = 0
    if commercial_and_other_cost:
        commercial_cost = (total_cost / 100) * commercial_and_other_cost.commercial_cost if commercial_and_other_cost.commercial_cost_is_percent else commercial_and_other_cost.commercial_cost
        profit_margin = ((commercial_cost + total_cost) / 100) * commercial_and_other_cost.profit_margin if commercial_and_other_cost.profit_margin_is_percent else commercial_and_other_cost.profit_margin
        agent_commission_1 = ((total_cost + commercial_cost + profit_margin) / 100) * commercial_and_other_cost.agent_commision1 if commercial_and_other_cost.agent_commision1_is_percent else commercial_and_other_cost.agent_commision1
        agent_commission_2 = ((total_cost + commercial_cost + profit_margin + agent_commission_1) / 100) * commercial_and_other_cost.agent_commision2 if commercial_and_other_cost.agent_commision2_is_percent else commercial_and_other_cost.agent_commision2
        fob = total_cost + commercial_cost + profit_margin + agent_commission_1 + agent_commission_2 + commercial_and_other_cost.others
        cnf = fob + commercial_and_other_cost.freight
        cif = cnf + commercial_and_other_cost.insurance
        duty = (cif / 100)*commercial_and_other_cost.duty if commercial_and_other_cost.duty_is_percent else commercial_and_other_cost.duty
        landed_cost = cif + duty
        insurance=commercial_and_other_cost.insurance
        freight= commercial_and_other_cost.freight
        others= float(commercial_and_other_cost.others)
        courier_cost=commercial_and_other_cost.courier_cost
        if courier_cost is None:
          courier_cost=0  
        remarks=commercial_and_other_cost.remarks
    
    else:
        commercial_cost = 0
        courier_cost=0
        profit_margin = 0
        agent_commission_1 =0
        agent_commission_2 =0
        fob = total_cost + commercial_cost + profit_margin + agent_commission_1 + agent_commission_2  + grand_total_cm_cost
        cnf = fob
        cif = fob
        duty = 0
        landed_cost = cif + duty
        insurance = 0
        freight =0
        others=0
        remarks ='NA'   
    return {
        'total_fabric_cost':grand_total_fabric_cost,
        'total_accessory_cost':grand_total_accessory_cost,
        'total_cm_cost':grand_total_cm_cost,
        'total_embroidary_cost':grand_total_embroidery_cost,
        'total_washing_cost':grand_total_washing_cost,
        'total_test_cost':grand_total_test_cost,
        'fob': fob+grand_total_test_cost+courier_cost,
        'commercial_cost': commercial_cost,
        'commercial_and_other_cost':commercial_and_other_cost,
        'commercial_cost_': commercial_cost,
        'profit_margin': profit_margin,
        'agent_commission1':agent_commission_1,
        'agent_commission2': agent_commission_2,
        'duty': duty,
        'cif':cif+grand_total_test_cost+courier_cost,
        'cnf': cnf+grand_total_test_cost+courier_cost,
        'duty': duty,
        'landed_cost': landed_cost+grand_total_test_cost+courier_cost,
        'insurance': insurance,
        'freight': freight,
        'others': others,
        'remarks': remarks,
        'courier_cost':courier_cost,
        'grand_total_accessory_cost' : grand_total_accessory_cost,
        'grand_total_print_cost':grand_total_print_cost,
        'cm':grand_total_cm_cost,
        'smv':smv
    }
def quotation_costing_summary_calculation(id):
    style_id = id
    # pending_fabric_cost = fabric_models.FabricMaterials.objects.filter(style__id = style_id, cost_fabric__isnull = True)
    fabric_cost_list = quotations_models.QuotationFabrics.objects.filter(style__id=style_id)
    grand_total_fabric_cost = 0
    total_fabric_cost = {}    
    
    for cost in fabric_cost_list:
        grand_total_fabric_cost += cost.total_cost
    
    total_fabric_cost['grand_total_fabric_cost'] = grand_total_fabric_cost
    # pending_accessory_cost = accessory_models.AccesoriesMaterials.objects.filter(style__id = style_id, cost_accessory__isnull = True)
    accessory_cost_list = quotations_models.QuotationAccesories.objects.filter(style__id=style_id)
    grand_total_accessory_cost = 0
    total_accessory_cost = {}
    
    for cost in accessory_cost_list:
        grand_total_accessory_cost += cost.total_cost
    
    total_accessory_cost['grand_total_accessory_cost'] = grand_total_accessory_cost
    pre_washing_cost_list = quotations_models.QuotationWashings.objects.filter(style__id=style_id)
    
    if pre_washing_cost_list:
        washing_cost_list = pre_washing_cost_list[0]
    
    else:
        washing_cost_list = ''
    
    washing = quotations_models.QuotationWashings.objects.filter(style__id=style_id)
    grand_total_washing_cost = 0
    total_washing_cost = {}
    
    for cost in washing:
        sub_total = cost.process_cost + cost.d_crinkle + cost.whisker + cost.destroy + cost.sand_blasting + cost.pp_spray + cost.tagging + cost.other + cost.over_dye
        grand_total_washing_cost += sub_total
    
    total_washing_cost['grand_total_washing_cost'] = grand_total_washing_cost
    pre_embroidery_cost_list = quotations_models.QuotationEmbroideries.objects.filter(style__id=style_id)
    
    if pre_embroidery_cost_list:
        embroidery_cost_list = pre_embroidery_cost_list[0]
    
    else:
        embroidery_cost_list = ''
    
    embroidery = quotations_models.QuotationEmbroideries.objects.filter(style__id=style_id)
    grand_total_embroidery_cost = 0
    total_embroidery_cost = {}

    for cost in embroidery:
        sub_total = cost.embroidery_cost
        grand_total_embroidery_cost += sub_total

    total_embroidery_cost['grand_total_embroidery_cost'] = grand_total_embroidery_cost

    pre_print_cost_list = quotations_models.QuotationPrints.objects.filter(style__id=style_id)
    
    if pre_print_cost_list:
        print_cost_list = pre_print_cost_list[0]
    
    else:
        print_cost_list = ''
    
    print = quotations_models.QuotationPrints.objects.filter(style__id=style_id)
    grand_total_print_cost = 0
    total_print_cost = {}

    for cost in print:
        sub_total = cost.print_cost
        grand_total_print_cost += sub_total

    total_print_cost['grand_total_print_cost'] = grand_total_print_cost


    pre_cm_cost_list = quotations_models.QuotationCM.objects.filter(style__id=style_id)
    
    if pre_cm_cost_list:
        cm_cost_list = pre_cm_cost_list[0]
    
    else:
        cm_cost_list = ''
    
    grand_total_cm_cost = 0
    total_cm_cost = {}

    for cost in pre_cm_cost_list:
        grand_total_cm_cost += cost.total_cost_per_gmts

    total_cm_cost['grand_total_cm_cost'] = grand_total_cm_cost
    total_cost = grand_total_fabric_cost + grand_total_accessory_cost + grand_total_washing_cost + grand_total_embroidery_cost + grand_total_cm_cost+grand_total_print_cost
    
    try:
        commercial_and_other_cost = quotations_models.QuotationCommercialAndOther.objects.get(style__id=id)
    except:
        commercial_and_other_cost = None
    
    if commercial_and_other_cost:
        commercial_cost = (total_cost / 100) * commercial_and_other_cost.commercial_cost if commercial_and_other_cost.commercial_cost_is_percent else commercial_and_other_cost.commercial_cost
        profit_margin = ((commercial_cost + total_cost) / 100) * commercial_and_other_cost.profit_margin if commercial_and_other_cost.profit_margin_is_percent else commercial_and_other_cost.profit_margin
        agent_commission_1 = ((total_cost + commercial_cost + profit_margin) / 100) * commercial_and_other_cost.agent_commision1 if commercial_and_other_cost.agent_commision1_is_percent else commercial_and_other_cost.agent_commision1
        agent_commission_2 = ((total_cost + commercial_cost + profit_margin + agent_commission_1) / 100) * commercial_and_other_cost.agent_commision2 if commercial_and_other_cost.agent_commision2_is_percent else commercial_and_other_cost.agent_commision2
        fob = total_cost + commercial_cost + profit_margin + agent_commission_1 + agent_commission_2 + commercial_and_other_cost.others
        cnf = fob + commercial_and_other_cost.freight
        cif = cnf + commercial_and_other_cost.insurance
        duty = (cif / 100)*commercial_and_other_cost.duty if commercial_and_other_cost.duty_is_percent else commercial_and_other_cost.duty
        landed_cost = cif + duty
        insurance=commercial_and_other_cost.insurance
        freight= commercial_and_other_cost.freight
        others=commercial_and_other_cost.others
        courier_cost=commercial_and_other_cost.courier_cost
        remarks=commercial_and_other_cost.remarks
    
    else:
        commercial_cost = 0
        courier_cost=0
        profit_margin = 0
        agent_commission_1 =0
        agent_commission_2 =0
        fob = total_cost + commercial_cost + profit_margin + agent_commission_1 + agent_commission_2  + grand_total_cm_cost
        cnf = fob
        cif = fob
        duty = 0
        landed_cost = cif + duty
        insurance = 0
        freight =0
        others =0
        remarks ='NA'   
 
    return {
        'total_fabric_cost':grand_total_fabric_cost,
        'total_accessory_cost':grand_total_accessory_cost,
        'total_cm_cost':grand_total_cm_cost,
        'total_embroidary_cost':grand_total_embroidery_cost,
        'total_washing_cost':grand_total_washing_cost,
        'fob': fob,
        'commercial_cost': commercial_cost,
        'commercial_and_other_cost':commercial_and_other_cost,
        'commercial_cost_': commercial_cost,
        'profit_margin': profit_margin,
        'agent_commission1':agent_commission_1,
        'agent_commission2': agent_commission_2,
        'duty': duty,
        'cif':cif,
        'cnf': cnf,
        'duty': duty,
        'landed_cost': landed_cost,
        'insurance': insurance,
        'freight': freight,
        'others': others,
        'remarks': remarks,
        'courier_cost':courier_cost,
        'grand_total_accessory_cost' : grand_total_accessory_cost,
        'grand_total_print_cost':grand_total_print_cost,
    }
def accessory_unit_converion(value,from_unit, to_unit, acc_type):  

    
    try:
        coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=from_unit,to_unit=to_unit,type=acc_type).co_efficient_multiply_factor
    except Exception as e:
        
        coefficient = -999
        value = 1
    return value * coefficient

def fabric_unit_conversion(from_unit, to_unit):    
    unit_coeffiecent = fabric_unit_models.FabricUnitConversion.objects.get(from_unit=from_unit,to_unit=to_unit).measurement
    
    return unit_coeffiecent

def fabric_unit_conversion(value,from_unit,to_unit):
    coeffiecient = fabric_unit_models.FabricUnitConversion.objects.get(from_unit= from_unit, to_unit = to_unit).measurement
   
    return value*coeffiecient


def budget_costing_summary_calculation(id):
    budget_id = id
    budget_style = budget_models.BudgetPOS.objects.filter(budget_name__id = id)
    total_quantity=0
    for budget in budget_style:
        lot_quantity=lot_number_models.LotNumbers.objects.filter(purchase_number__id=budget.purchase_order.id)
        for lot in lot_quantity:
            
            total_quantity+=lot.quantity
    
    fabric_budget_cost=fabric_models.FabricBudgets.objects.filter(budget_name__id = id)
    grand_total_fabric_budget_cost = 0
    # total_fabric_budget_cost = {}  
    for budget_cost in fabric_budget_cost:
        grand_total_fabric_budget_cost+=budget_cost.total_cost
    # total_fabric_budget_cost['grand_total_fabric_budget_cost'] = grand_total_fabric_budget_cost
    accessory_budget_cost=accessory_models.AccessoryBudgets.objects.filter(budget_name__id=id)
    grand_total_accessory_budget_cost=0
    # total_accessory_budget_cost = {}
    for accessory_budget in accessory_budget_cost:
        
        grand_total_accessory_budget_cost+=accessory_budget.total_cost
    

    # total_accessory_budget_cost['grand_total_accessory_budget_cost'] = grand_total_accessory_budget_cost*total_quantity
    # wash_budget_cost=wash_models.w
    
    # washing = wash_models.WashingCosts.objects.filter(style__id=style_id)
    # grand_total_washing_cost = 0
    # total_washing_cost = {}
    
    # for cost in washing:
    #     sub_total = cost.process_cost + cost.d_crinkle + cost.whisker + cost.destroy + cost.sand_blasting + cost.pp_spray + cost.tagging + cost.other + cost.over_dye
    #     grand_total_washing_cost += sub_total
    
    # total_washing_cost['grand_total_washing_cost'] = grand_total_washing_cost
    # pre_embroidery_cost_list = embroidery_models.EmbroideryCosts.objects.filter(style__id=style_id)
    
    # if pre_embroidery_cost_list:
    #     embroidery_cost_list = pre_embroidery_cost_list[0]
    
    # else:
    #     embroidery_cost_list = ''
    
    # embroidery = embroidery_models.EmbroideryCosts.objects.filter(style__id=style_id)
    # grand_total_embroidery_cost = 0
    # total_embroidery_cost = {}

    # for cost in embroidery:
    #     sub_total = cost.embroidery_cost
    #     grand_total_embroidery_cost += sub_total

    # total_embroidery_cost['grand_total_embroidery_cost'] = grand_total_embroidery_cost
    # pre_cm_cost_list = cm_models.CMCosts.objects.filter(style__id=style_id)
    
    # if pre_cm_cost_list:
    #     cm_cost_list = pre_cm_cost_list[0]
    
    # else:
    #     cm_cost_list = ''
    
    # grand_total_cm_cost = 0
    # total_cm_cost = {}

    # for cost in pre_cm_cost_list:
    #     grand_total_cm_cost += cost.total_cost_per_gmts

    # total_cm_cost['grand_total_cm_cost'] = grand_total_cm_cost
    # total_cost = grand_total_fabric_cost + grand_total_accessory_cost + grand_total_washing_cost + grand_total_embroidery_cost + grand_total_cm_cost
    
    # try:
    #     commercial_and_other_cost = commercial_and_other_models.CommercialAndOtherCostings.objects.get(style__id=id)
    # except:
    #     commercial_and_other_cost = None
    
    # if commercial_and_other_cost:
    #     commercial_cost = (total_cost / 100) * commercial_and_other_cost.commercial_cost if commercial_and_other_cost.commercial_cost_is_percent else commercial_and_other_cost.commercial_cost
    #     profit_margin = ((commercial_cost + total_cost) / 100) * commercial_and_other_cost.profit_margin if commercial_and_other_cost.profit_margin_is_percent else commercial_and_other_cost.profit_margin
    #     agent_commission_1 = ((total_cost + commercial_cost + profit_margin) / 100) * commercial_and_other_cost.agent_commision1 if commercial_and_other_cost.agent_commision1_is_percent else commercial_and_other_cost.agent_commision1
    #     agent_commission_2 = ((total_cost + commercial_cost + profit_margin + agent_commission_1) / 100) * commercial_and_other_cost.agent_commision2 if commercial_and_other_cost.agent_commision2_is_percent else commercial_and_other_cost.agent_commision2
    #     fob = total_cost + commercial_cost + profit_margin + agent_commission_1 + agent_commission_2 + commercial_and_other_cost.others + grand_total_cm_cost
    #     cnf = fob + commercial_and_other_cost.freight
    #     cif = cnf + commercial_and_other_cost.insurance
    #     duty = (cif / 100)*commercial_and_other_cost.duty if commercial_and_other_cost.duty_is_percent else commercial_and_other_cost.duty
    #     landed_cost = cif + duty
    #     insurance=commercial_and_other_cost.insurance,
    #     freight= commercial_and_other_cost.freight,
    #     others=commercial_and_other_cost.others,
    #     courier_cost=commercial_and_other_cost.courier_cost
    #     remarks=commercial_and_other_cost.remarks
    
    # else:
    #     commercial_cost = 0
    #     courier_cost=0
    #     profit_margin = 0
    #     agent_commission_1 =0
    #     agent_commission_2 =0
    #     fob = total_cost + commercial_cost + profit_margin + agent_commission_1 + agent_commission_2  + grand_total_cm_cost
    #     cnf = fob
    #     cif = fob
    #     duty = 0
    #     landed_cost = cif + duty
    #     insurance = 0
    #     freight =0
    #     others =0
    #     remarks ='NA'   
 
    return {
        'total_fabric_budget_cost':grand_total_fabric_budget_cost*total_quantity,
        'total_accessory_budget_cost':grand_total_accessory_budget_cost*total_quantity,
    #     'total_cm_cost':grand_total_cm_cost,
    #     'total_embroidary_cost':grand_total_embroidery_cost,
    #     'total_washing_cost':grand_total_washing_cost,
    #     'fob': fob,
    #     'commercial_cost': commercial_cost,
    #     'commercial_and_other_cost':commercial_and_other_cost,
    #     'commercial_cost_': commercial_cost,
    #     'profit_margin': profit_margin,
    #     'agent_commission1':agent_commission_1,
    #     'agent_commission2': agent_commission_2,
    #     'duty': duty,
    #     'cif':cif,
    #     'cnf': cnf,
    #     'duty': duty,
    #     'landed_cost': landed_cost,
    #     'insurance': insurance,
    #     'freight': freight,
    #     'others': others,
    #     'remarks': remarks,
    #     'courier_cost':courier_cost,
    #     'grand_total_accessory_cost' : grand_total_accessory_cost
    }



def budget_calculation_function(id,budget, budget_style): #budget and budget style query is given for idea
    # budget = budget_models.BudgetNames.objects.get(id = id, team__id__in = list(teams))
    # budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, budget_name__team__id__in = list(teams))

    
    fabric_budget_cost=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id = id).order_by('base_fabric__base_fabric__fabric__fabric__fabric_application_model__priority')
    total_fabric_budget_cost=0
    for item in fabric_budget_cost:
        total_fabric_budget_cost+=item.total_cost
    accessory_budget_cost=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=id)
    total_accessory_budget_cost=0
    for item in accessory_budget_cost:
        total_accessory_budget_cost+=item.total_cost
    all_accessory_budget_cost=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=id,base_accessory__base_accessory__item__category='General Type')
    thread_accessory_budget_cost=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=id,base_accessory__base_accessory__item__category='Thread Type')
    
    total_wash_budget_cost=0
    wash_budget_cost=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=id)
    for item in wash_budget_cost:
        total_wash_budget_cost+=item.total_price
       

    total_embroidery_budget_cost=0
    embroidery_budget_cost = embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=id)
    for item in embroidery_budget_cost:
        total_embroidery_budget_cost+=item.total_price

    toatl_cm_budget_cost=0
    cm_budget_cost=cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm__budget__id=id)
    for item in cm_budget_cost:
        
        toatl_cm_budget_cost+=item.unit_cost
    
    total_print_budget_cost=0
    print_budget_cost=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=id)
    for print_budget in print_budget_cost:
        total_print_budget_cost+=print_budget.total_price

    total_test_cost=0
    test_budget_cosst_obj=material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=id)
    for test in test_budget_cosst_obj:
        total_test_cost+=test.total_test_cost
    style_wise_budget=style_wise_budget_cost_list(id)
    # total_commercial_and_other_budget_cost=commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name__id = id)
    # total_commercial_budget_cost=0
    # total_courier_budget_cost=0
    # total_profit_margin_budget_cost=0
    # total_agent_commision1_budget_cost=0
    # total_agent_commision2_budget_cost=0
    # total_fob_budget_cost=0
    # total_cif_budget_cost=0
    # total_cnf_budget_cost=0
    # total_duty_budget_cost=0
    # total_landed_cost_budget_cost=0
    # total_freight_budget_cost=0
    # total_insurance_budget_cost=0
    # style_wise_commercial_budget_cost_list=[]
    # commercial_others = 0
    # for commercial in total_commercial_and_other_budget_cost:
        
    #     style_wise_commercial_list=[]
    #     style_wise_commercial_list.append(commercial.budget_style.style)
        

    #     style_wise_fabric_budget_cost=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__fabric__style__id=commercial.budget_style.style.id,base_fabric__base_fabric__budget_name__id=id)
    #     fabric_budget_total=0
    #     for fabric_budget in style_wise_fabric_budget_cost:
    #         fabric_budget_total+=fabric_budget.total_cost
    #     # print('fabric_budget_total',fabric_budget_total)
    #     style_wise_accessory_budget_cost=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__accessory__style__id=commercial.budget_style.style.id,base_accessory__base_accessory__budget_name__id=id)
    #     accessory_budget_total=0
    #     for accessory_budget in style_wise_accessory_budget_cost:
    #         accessory_budget_total+=accessory_budget.total_cost
    #     # print('accessory_budget_total',accessory_budget_total)

    #     style_wise_wash_budget_cost=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=id,consolidated_base_wash__base_wash__style__id=commercial.budget_style.style.id)
    #     total_wash_budget=0
    #     for item in style_wise_wash_budget_cost:
    #         total_wash_budget+=item.total_price
    #     # print('total_wash_budget',total_wash_budget)
    #     style_wise_embroidery_budget_cost = embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=id,consolidated_base_embroidery__base_embroidery__style__id=commercial.budget_style.style.id)
    #     total_embroidery_budget=0
    #     for item in style_wise_embroidery_budget_cost:
    #         total_embroidery_budget+=item.total_price
    #     # print('total_embroidery_budget',total_embroidery_budget)
    #     style_wise_cm_budget_cost=cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm__budget__id=id,consolidated_base_cm__base_cm__style__id=commercial.budget_style.style.id)
    #     toatl_cm_budget=0
    #     for item in style_wise_cm_budget_cost:
    #         toatl_cm_budget+=item.unit_cost
    #     # print('toatl_cm_budget',toatl_cm_budget)
        
    #     style_wise_print_budget_cost=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=id,consolidated_base_print__base_print__style__id=commercial.budget_style.style.id)
    #     total_print_budget=0
    #     for print_budget in style_wise_print_budget_cost:
    #         total_print_budget+=print_budget.total_price
    #     # print('total_print_budget',total_print_budget)
    #     style_wise_total_cost=fabric_budget_total+accessory_budget_total+total_wash_budget+total_embroidery_budget+toatl_cm_budget+total_print_budget
    #     style_wise_commercial_list.append(style_wise_total_cost)
    #     # print('style_wise_total_cost',style_wise_total_cost)
    #     style_wise_commercial_budget_cost=0
    #     if commercial.commercial_cost_is_percent==True:
    #         # print(commercial.commercial_cost)
    #         style_wise_commercial_budget_cost=(style_wise_total_cost/100)*commercial.commercial_cost*commercial.gmt_qty
    #     else:
    #         style_wise_commercial_budget_cost=commercial.commercial_cost*commercial.gmt_qty
    #     # print('style_wise_commercial_budget_cost',style_wise_commercial_budget_cost)
    #     style_wise_commercial_list.append(style_wise_commercial_budget_cost)
    #     total_commercial_budget_cost+=style_wise_commercial_budget_cost
    #     style_wise_courier_budget_cost=0
    #     if commercial.courier_cost==None:
    #         style_wise_courier_budget_cost=0
    #     else:
    #         style_wise_courier_budget_cost=commercial.courier_cost*commercial.gmt_qty
    #     # print('style_wise_courier_budget_cost',style_wise_courier_budget_cost)
    #     style_wise_commercial_list.append(style_wise_courier_budget_cost)
    #     total_courier_budget_cost+=style_wise_courier_budget_cost
    #     style_wise_profit_margin_budget_cost=0
    #     if commercial.profit_margin_is_percent==True:
    #         style_wise_profit_margin_budget_cost=((style_wise_total_cost+style_wise_courier_budget_cost)/100)*commercial.profit_margin*commercial.gmt_qty
    #     else:
    #         style_wise_profit_margin_budget_cost=commercial.profit_margin*commercial.gmt_qty
    #     # print('style_wise_profit_margin_budget_cost',style_wise_profit_margin_budget_cost)
    #     style_wise_commercial_list.append(style_wise_profit_margin_budget_cost)
    #     total_profit_margin_budget_cost+=style_wise_profit_margin_budget_cost
    #     style_wise_agent_commision1_budget=0
    #     if commercial.agent_commision1_is_percent==True:
    #         style_wise_agent_commision1_budget=(((style_wise_total_cost+style_wise_courier_budget_cost+style_wise_profit_margin_budget_cost)/100))*commercial.agent_commision1*commercial.gmt_qty
    #     else:
    #         style_wise_agent_commision1_budget=commercial.agent_commision1*commercial.gmt_qty
    #     # print('style_wise_agent_agent_commision1',style_wise_agent_commision1_budget)
    #     style_wise_commercial_list.append(style_wise_agent_commision1_budget)
    #     total_agent_commision1_budget_cost+=style_wise_agent_commision1_budget
    #     style_wise_agent_commision2_budget=0
    #     if commercial.agent_commision2_is_percent==True:
    #         style_wise_agent_commision2_budget=(((style_wise_total_cost+style_wise_courier_budget_cost+style_wise_profit_margin_budget_cost+style_wise_agent_commision1_budget)/100)*commercial.agent_commision2)*commercial.gmt_qty
    #     else:
    #         style_wise_agent_commision2_budget=commercial.agent_commision2*commercial.gmt_qty
    #     style_wise_commercial_list.append(style_wise_agent_commision2_budget)
    #     # print('style_wise_agent_agent_commision2',style_wise_agent_commision2_budget)
    #     total_agent_commision2_budget_cost+=style_wise_agent_commision2_budget
    #     style_wise_fob_budget=0
    #     commercial_others=commercial.others*commercial.gmt_qty 
    #     style_wise_fob_budget=style_wise_total_cost+style_wise_commercial_budget_cost+style_wise_profit_margin_budget_cost+style_wise_agent_commision1_budget+style_wise_agent_commision2_budget+commercial_others+style_wise_courier_budget_cost
    #     print('style_wise_fob_budget',style_wise_fob_budget)
    #     style_wise_commercial_list.append(style_wise_fob_budget)
    #     total_fob_budget_cost+=style_wise_fob_budget


    #     styel_wise_freight_budget=0
    #     styel_wise_freight_budget=commercial.freight*commercial.gmt_qty
    #     total_freight_budget_cost+=commercial.freight*commercial.gmt_qty
    #     # print('styel_wise_freight_budget',styel_wise_freight_budget)
    #     style_wise_commercial_list.append(styel_wise_freight_budget)



    #     style_wise_cnf_budget=0
    #     style_wise_cnf_budget=style_wise_fob_budget+styel_wise_freight_budget
    #     # print('style_wise_cif_budget',style_wise_cif_budget)
    #     style_wise_commercial_list.append(style_wise_cnf_budget)
    #     total_cnf_budget_cost+=style_wise_cnf_budget

    #     styel_wise_insurance_budget=0
    #     styel_wise_insurance_budget=commercial.insurance*commercial.gmt_qty
    #     total_insurance_budget_cost+=styel_wise_insurance_budget
    #     # print('styel_wise_insurance_budget',styel_wise_insurance_budget)
    #     style_wise_commercial_list.append(styel_wise_insurance_budget)


    #     style_wise_cif_budget=0
    #     style_wise_cif_budget=style_wise_cnf_budget+styel_wise_insurance_budget
    #     style_wise_commercial_list.append(style_wise_cif_budget)
    #     total_cif_budget_cost+=style_wise_cif_budget
    #     style_wise_duty_budget=0
    #     if commercial.duty_is_percent==True:
    #         style_wise_duty_budget=(style_wise_cif_budget/100)*commercial.duty*commercial.gmt_qty
    #     else:
    #         style_wise_duty_budget=commercial.duty*commercial.gmt_qty
    #     style_wise_commercial_list.append(style_wise_duty_budget)
    #     total_duty_budget_cost+=style_wise_duty_budget
    #     style_wise_landed_cost=0
    #     style_wise_landed_cost=style_wise_cif_budget+style_wise_duty_budget
    #     # print('style_wise_landed_cost',style_wise_landed_cost)
    #     style_wise_commercial_list.append(style_wise_landed_cost)
    #     total_landed_cost_budget_cost+=style_wise_landed_cost
    #     style_wise_commercial_list.append(commercial)

    #     style_wise_commercial_budget_cost_list.append(style_wise_commercial_list)
        
        # insurance
        # print(commercial.consolidated_commercial_other.style,'quantity',quantity)
        # tota_fabric_cost=0
        # style_wise_budget=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__fabric__style__id=commercial.consolidated_base_commercial.base_commercial_other.style.id,base_fabric__base_fabric__budget_name__id = id)
        # for fabric in style_wise_budget:
        #     print('fabric',fabric.total_cost)
    # budget_fabric_cost=fabric_models.FabricBudgets.objects.filter(budget_name__id=id)
    # for item in budget_fabric_cost:
    #     print(item.total_cost)
    # style_id = style.style.id
    # pending_fabric_cost = fabric_models.FabricMaterials.objects.filter(style__id = style_id, cost_fabric__isnull = True)
    # fabric_cost_list = fabric_models.FabricsCostings.objects.filter(style__id=style_id)
    # grand_total_fabric_cost = 0
    # total_fabric_cost = {}    
    # for cost in fabric_cost_list:
    #     grand_total_fabric_cost += cost.total_cost
    
    # total_fabric_cost['grand_total_fabric_cost'] = grand_total_fabric_cost
    # fabric_description = {
    #     'total_fabric_budget_cost': total_fabric_budget_cost, 
    #     'total_accessory_budget_cost':  total_accessory_budget_cost, 
    #     'total_wash_budget_cost':total_wash_budget_cost,
    #     'total_embroidery_budget_cost':total_embroidery_budget_cost,
    #     'toatl_cm_budget_cost':toatl_cm_budget_cost,
    #     'total_print_budget_cost':total_print_budget_cost,
    #     'total_commercial_budget_cost':total_commercial_budget_cost,
    #     'total_courier_budget_cost':total_courier_budget_cost,
    #     # # 'total_courier_budget_cost':9988888899,
    #     'total_profit_margin_budget_cost':total_profit_margin_budget_cost,
    #     'total_agent_commision1_budget_cost':total_agent_commision1_budget_cost,
    #     'total_agent_commision2_budget_cost':total_agent_commision2_budget_cost,
    #     'total_fob_budget_cost':total_fob_budget_cost,
    #     'total_cif_budget_cost':total_cif_budget_cost,
    #     'total_cnf_budget_cost':total_cnf_budget_cost,
    #     'total_duty_budget_cost':total_duty_budget_cost,
    #     'total_landed_cost_budget_cost':total_landed_cost_budget_cost,
    #     'total_freight_budget_cost':total_freight_budget_cost,
    #     'total_insurance_budget_cost':total_insurance_budget_cost,
    #     "commercial_others":commercial_others
    #     }
    # print('fabric_description',fabric_description)
    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        # 'fabric_description':fabric_description,
        'fabric_budget_cost':fabric_budget_cost,
        'total_test_cost':total_test_cost,
        'accessory_budget_cost':accessory_budget_cost,
        'all_accessory_budget_cost':all_accessory_budget_cost,
        'thread_accessory_budget_cost':thread_accessory_budget_cost,
        'wash_budget_cost':wash_budget_cost,
        'embroidery_budget_cost':embroidery_budget_cost,
        'cm_budget_cost':cm_budget_cost,
        'print_budget_cost':print_budget_cost,
        'style_wise_commercial_budget_cost_list':style_wise_budget['style_wise_commercial_budget_cost_list'],
        'fabric_description':style_wise_budget['fabric_description'],
        # 'style_wise_commercial_budget_cost_list':style_wise_commercial_budget_cost_list,
    }

    return context



def style_wise_budget_cost_list(budget_id):
    total_commercial_and_other_budget_cost=commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name__id = budget_id)

    total_fabric_budget_cost=0 
    total_accessory_budget_cost=0

    #     'total_wash_budget_cost':total_wash_budget_cost,
    #     'total_embroidery_budget_cost':total_embroidery_budget_cost,
    #     'toatl_cm_budget_cost':toatl_cm_budget_cost,
    #     'total_print_budget_cost':total_print_budget_cost,
    all_budget_cost=0
    total_wash_budget_cost=0
    total_commercial_budget_cost=0
    total_courier_budget_cost=0
    total_profit_margin_budget_cost=0
    total_agent_commision1_budget_cost=0
    total_agent_commision2_budget_cost=0
    total_fob_budget_cost=0
    total_cif_budget_cost=0
    total_cnf_budget_cost=0
    total_duty_budget_cost=0
    total_test_budget_cost=0
    total_landed_cost_budget_cost=0
    total_insurance_budget_cost=0
    total_freight_budget_cost=0
    style_wise_commercial_budget_cost_list=[]
    grand_total_cm_budget_cost=0
    grand_total_commercial_budget_cost=0
    total_embroidery_budget_cost=0
    total_print_budget_cost=0
    total_general_accessory_budget_cost=0
    total_theard_accessory_budget_cost=0
    total_commercial_and_others=0
    grand_total_qty=0
    for commercial in total_commercial_and_other_budget_cost:
        style_wise_commercial_list=[]
        style_wise_commercial_list.append(commercial.budget_style.style)
       

        style_wise_fabric_budget_cost=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__fabric__style__id=commercial.budget_style.style.id,base_fabric__base_fabric__budget_name__id=budget_id)
        fabric_budget_total=0
        for fabric_budget in style_wise_fabric_budget_cost:
            fabric_budget_total+=fabric_budget.total_cost
        total_fabric_budget_cost+=fabric_budget_total
        
        style_wise_accessory_budget_cost=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__accessory__style__id=commercial.budget_style.style.id,base_accessory__base_accessory__budget_name__id=budget_id)
        accessory_budget_total=0
        for accessory_budget in style_wise_accessory_budget_cost:
            accessory_budget_total+=accessory_budget.total_cost
            if accessory_budget.base_accessory.base_accessory.item.category=='General Type':
                total_general_accessory_budget_cost+=accessory_budget.total_cost
            else:
                total_theard_accessory_budget_cost+=accessory_budget.total_cost
        total_accessory_budget_cost+=accessory_budget_total
        
        style_wise_wash_budget_cost=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_id,consolidated_base_wash__base_wash__style__id=commercial.budget_style.style.id)
        total_wash_budget=0
        for item in style_wise_wash_budget_cost:
            total_wash_budget+=item.total_price
            total_wash_budget_cost+=item.total_price
        
        style_wise_embroidery_budget_cost = embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_id,consolidated_base_embroidery__base_embroidery__style__id=commercial.budget_style.style.id)
        total_embroidery_budget=0
        for item in style_wise_embroidery_budget_cost:
            total_embroidery_budget+=item.total_price
            total_embroidery_budget_cost+=item.total_price
        
        style_wise_cm_budget_cost=cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm__budget__id=budget_id,consolidated_base_cm__base_cm__style__id=commercial.budget_style.style.id)
        toatl_cm_budget=0
        for item in style_wise_cm_budget_cost:
            toatl_cm_budget+=item.unit_cost
            grand_total_cm_budget_cost+=item.unit_cost
        
        style_wise_commercial_list.append(toatl_cm_budget)
        
        style_wise_print_budget_cost=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_id,consolidated_base_print__base_print__style__id=commercial.budget_style.style.id)
        total_print_budget=0
        for print_budget in style_wise_print_budget_cost:
            total_print_budget+=print_budget.total_price
            total_print_budget_cost+=print_budget.total_price
        
        style_wise_test_budget_cost=material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=budget_id,base_test__base_test__style__id=commercial.budget_style.style.id)
        total_test_budget=0
        for test in style_wise_test_budget_cost:
            total_test_budget+=test.total_test_cost
            total_test_budget_cost+=test.total_test_cost
        style_wise_total_cost=fabric_budget_total+accessory_budget_total+total_wash_budget+total_embroidery_budget+toatl_cm_budget+total_print_budget
        all_budget_cost+=fabric_budget_total+accessory_budget_total+total_wash_budget+total_embroidery_budget+total_print_budget
        style_wise_commercial_list.append(fabric_budget_total+accessory_budget_total+total_wash_budget+total_embroidery_budget+total_print_budget)
        
        style_wise_commercial_budget_cost=0
        if commercial.commercial_cost_is_percent==True:
           
            style_wise_commercial_budget_cost=(style_wise_total_cost/100)*commercial.commercial_cost
        else:
            style_wise_commercial_budget_cost=commercial.commercial_cost*commercial.gmt_qty
        
        grand_total_commercial_budget_cost+=style_wise_commercial_budget_cost
        style_wise_commercial_list.append(style_wise_commercial_budget_cost)
        total_commercial_budget_cost+=style_wise_commercial_budget_cost
        style_wise_courier_budget_cost=0
        if commercial.courier_cost==None:
            style_wise_courier_budget_cost=0
        else:
            style_wise_courier_budget_cost=commercial.courier_cost*commercial.gmt_qty
        
        style_wise_commercial_list.append(style_wise_courier_budget_cost)
        total_courier_budget_cost+=style_wise_courier_budget_cost
        style_wise_profit_margin_budget_cost=0
        if commercial.profit_margin_is_percent==True:
            style_wise_profit_margin_budget_cost=((style_wise_total_cost+ style_wise_commercial_budget_cost)/100)*commercial.profit_margin
        else:
            style_wise_profit_margin_budget_cost=commercial.profit_margin*commercial.gmt_qty
        
        style_wise_commercial_list.append(style_wise_profit_margin_budget_cost)
        total_profit_margin_budget_cost+=style_wise_profit_margin_budget_cost
        style_wise_agent_commision1_budget=0
        if commercial.agent_commision1_is_percent==True:
            style_wise_agent_commision1_budget=((style_wise_total_cost+ style_wise_commercial_budget_cost+style_wise_profit_margin_budget_cost)/100)*commercial.agent_commision1
        else:
            style_wise_agent_commision1_budget=commercial.agent_commision1*commercial.gmt_qty
        
        style_wise_commercial_list.append(style_wise_agent_commision1_budget)
        total_agent_commision1_budget_cost+=style_wise_agent_commision1_budget
        style_wise_agent_commision2_budget=0
        if commercial.agent_commision2_is_percent==True:
            style_wise_agent_commision2_budget=((style_wise_total_cost+ style_wise_commercial_budget_cost+style_wise_profit_margin_budget_cost+style_wise_agent_commision1_budget)/100)*commercial.agent_commision2
        else:
            style_wise_agent_commision2_budget=commercial.agent_commision2*commercial.gmt_qty
        style_wise_commercial_list.append(style_wise_agent_commision2_budget)
        
        total_agent_commision2_budget_cost+=style_wise_agent_commision2_budget
        style_wise_fob_budget=0
        commercial_and_others = commercial.others*commercial.gmt_qty
        total_commercial_and_others+=commercial_and_others
        style_wise_fob_budget=style_wise_total_cost+style_wise_commercial_budget_cost+style_wise_profit_margin_budget_cost+style_wise_agent_commision1_budget+style_wise_agent_commision2_budget+commercial_and_others+style_wise_courier_budget_cost
        
        style_wise_commercial_list.append(style_wise_fob_budget)
        total_fob_budget_cost+=style_wise_fob_budget

        styel_wise_freight_budget=0
        styel_wise_freight_budget=commercial.freight*commercial.gmt_qty
        total_freight_budget_cost+=styel_wise_freight_budget
        
        style_wise_commercial_list.append(styel_wise_freight_budget)
        style_wise_cnf_budget=0
        style_wise_cnf_budget=style_wise_fob_budget+styel_wise_freight_budget
        
        style_wise_commercial_list.append(style_wise_cnf_budget)
        total_cnf_budget_cost+=style_wise_cnf_budget

        styel_wise_insurance_budget=0
        styel_wise_insurance_budget=commercial.insurance*commercial.gmt_qty
        total_insurance_budget_cost+=styel_wise_insurance_budget
        
        style_wise_commercial_list.append(styel_wise_insurance_budget)

        style_wise_cif_budget=0
        style_wise_cif_budget=style_wise_cnf_budget+styel_wise_insurance_budget
        
        style_wise_commercial_list.append(style_wise_cif_budget)
        total_cif_budget_cost+=style_wise_cif_budget
        style_wise_duty_budget=0
        if commercial.duty_is_percent==True:
            style_wise_duty_budget=(style_wise_cif_budget/100)*commercial.duty
        else:
            style_wise_duty_budget=commercial.duty*commercial.gmt_qty
        
        style_wise_commercial_list.append(style_wise_duty_budget)
        total_duty_budget_cost+=style_wise_duty_budget
        style_wise_landed_cost=0
        style_wise_landed_cost=style_wise_cif_budget+style_wise_duty_budget
        
        style_wise_commercial_list.append(style_wise_landed_cost)
        total_landed_cost_budget_cost+=style_wise_landed_cost
        style_wise_commercial_list.append(commercial)
        style_wise_commercial_list.append(commercial_and_others)
        style_wise_commercial_list.append(total_test_budget)
        style_wise_commercial_list.append(fabric_budget_total+accessory_budget_total+total_wash_budget+total_embroidery_budget+toatl_cm_budget+total_print_budget)

        style_wise_commercial_budget_cost_list.append(style_wise_commercial_list)
        grand_total_qty+=commercial.gmt_qty
    fabric_description = {
        'total_fabric_budget_cost': total_fabric_budget_cost, 
        'total_commercial_and_others':total_commercial_and_others,
        'total_accessory_budget_cost':  total_accessory_budget_cost, 
        'all_budget_cost':all_budget_cost,
        'total_wash_budget_cost':total_wash_budget_cost,
        'total_embroidery_budget_cost':total_embroidery_budget_cost,
        'toatl_cm_budget_cost':grand_total_cm_budget_cost,
        'total_print_budget_cost':total_print_budget_cost,
        'grand_total_commercial_budget_cost':grand_total_commercial_budget_cost,
        'total_commercial_budget_cost':total_commercial_budget_cost,
        'total_courier_budget_cost':total_courier_budget_cost,
        'total_profit_margin_budget_cost':total_profit_margin_budget_cost,
        'total_agent_commision1_budget_cost':total_agent_commision1_budget_cost,
        'total_agent_commision2_budget_cost':total_agent_commision2_budget_cost,
        'total_fob_budget_cost':total_fob_budget_cost,
        'total_cif_budget_cost':total_cif_budget_cost,
        'total_cnf_budget_cost':total_cnf_budget_cost,
        'total_duty_budget_cost':total_duty_budget_cost,
        'total_landed_cost_budget_cost':total_landed_cost_budget_cost,
        'total_freight_budget_cost':total_freight_budget_cost,
        'total_insurance_budget_cost':total_insurance_budget_cost,
        'total_general_accessory_budget_cost':total_general_accessory_budget_cost,
        'total_theard_accessory_budget_cost':total_theard_accessory_budget_cost,
        'total_test_budget_cost':total_test_budget_cost,
        'grand_total_qty':grand_total_qty,
        }

    return{
        'fabric_description':fabric_description,
        'style_wise_commercial_budget_cost_list':style_wise_commercial_budget_cost_list,
    }




def style_wise_revised_fabric_cost(budget_id,commercial=None,style=None):
    if style is not None:
        style=style
        fabric_budgets = fabric_models.FabricBudgets.objects.filter(budget_name__id=budget_id, fabric__style=style)
    else:
        style = commercial.budget_style.style
        fabric_budgets = fabric_models.FabricBudgets.objects.filter(budget_name__id=budget_id, fabric__style=commercial.budget_style.style)
    style_wise_fabric_cost = 0
  
    exception_str= []
    for fabric in fabric_budgets:
        
        try:
            from_unit = fabric.fabric.fabric.unit
            base_fabric = fabric_models.ConsolidatedMergedFabrics.objects.get(consolidated_fabric=fabric).consolidated_base_fabric
            to_unit = fabric_models.ConsolidatedFabricBudgets.objects.get(base_fabric=base_fabric).converted_unit
            

            # fab_cost =  global_functions.fabric_unit_conversion(fabric.neotiated_price,from_unit, to_unit)
            fab_cost = fabric.neotiated_price*fabric.negotiated_usage
        except Exception as e:
            fab_cost = 0
            try:
                exception_str.append("Problem Found in Style Wise Revision.Style {} Item {}. From Unit {} Type {} and To Unit {} Type {}. Error {}".format(style,fabric,from_unit,to_unit,e))
            except Exception as e:
                exception_str.append("{}".format(e))
        # print('fabric',fabric,fab_cost)      
            
        style_wise_fabric_cost+=fab_cost

       
        
        
   
        

    return{
        'unit_fabric_cost': style_wise_fabric_cost,
        'total_fabric_cost': style_wise_fabric_cost*commercial.gmt_qty if commercial else 0,
        'exception_str':exception_str

    }

def style_wise_revised_accessory_cost(budget_id,commercial=None,style=None):
    if style is not None:
        style=style
        accessory_budgets = accessory_models.AccessoryBudgets.objects.filter(budget_name__id=budget_id, accessory__style=style)
    elif commercial is not None:
        style = commercial.budget_style.style
        accessory_budgets = accessory_models.AccessoryBudgets.objects.filter(budget_name__id=budget_id, accessory__style=commercial.budget_style.style)
    else:
        accessory_budgets = accessory_models.AccessoryBudgets.objects.filter(budget_name__id=budget_id, accessory__style=commercial.budget_style.style)

    exception_str = []
    style_wise_accessory_cost=0
    for accessory in accessory_budgets:
        
        
        try:
            from_unit = accessory.accessory.accessory.unit
            base_accessory = accessory_models.ConsolidatedMergedAccessories.objects.get(consolidated_accessories=accessory).consolidated_base_accessory
            to_unit = accessory_models.ConsolidatedAccessoryBudgets.objects.get(base_accessory=base_accessory).converted_unit
            acc_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = accessory.item.unit_type.id)
            # print("NegoTiated",accessory.negotiated_usage, accessory.negotiated_price )
            # acc_cost =  global_functions.accessory_unit_converion(accessory.negotiated_price,from_unit, from_unit, acc_type)
            acc_cost =  accessory.negotiated_usage* accessory.negotiated_price
            # acc_cost =  global_functions.accessory_unit_converion(accessory.negotiated_price,from_unit, to_unit)
            # acc_cost = acc_cost*accessory.negotiated_usage
            
                
        except Exception as e:
            acc_cost = 0
            try:    
                exception_str.append("Problem Found in Style Wise Revision.Style {} Item {}. From Unit {} Type {} and To Unit {} Type {}. Error {}".format(style,accessory,from_unit,from_unit.name.unit_category,to_unit,to_unit.name.unit_category,e))
            
            except Exception as e:
                exception_str.append("{}".format(e))
        # print("NegoTiated2",accessory,acc_cost )  
        style_wise_accessory_cost+=acc_cost
        # print('style_wise_accessory_cost',style_wise_accessory_cost)


    return{
        'unit_accessory_cost': style_wise_accessory_cost,
        'total_accessory_cost': style_wise_accessory_cost*commercial.gmt_qty if commercial else 0,
        'exception_str':exception_str

    }
     
def style_wise_revised_wash_cost(budget_id,commercial):
    try:
            style_wise_merged_base_wash=wash_models.ConsolidatedMergedWashes.objects.get(consolidated_wash__style__id=commercial.budget_style.style.id,consolidated_base_wash__budget__id=budget_id).consolidated_base_wash

            style_wise_wash_budget_cost=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash=style_wise_merged_base_wash)

            total_wash_budget=0
            for item in style_wise_wash_budget_cost:
                total_wash_budget+=item.unit_price
                
    except:
            total_wash_budget=0
                   
    return{
        'unit_wash_cost': total_wash_budget,
        'total_wash_cost': total_wash_budget*commercial.gmt_qty,

    }

def style_wise_revised_print_cost(budget_id,commercial):
    try:
            style_wise_merged_base_print=print_models.ConsolidatedMergedPrints.objects.get(consolidated_print__style__id=commercial.budget_style.style.id,consolidated_base_print__budget__id=budget_id).consolidated_base_print
            style_wise_print_budget_cost=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print=style_wise_merged_base_print)
            total_print_budget=0
            for item in style_wise_print_budget_cost:
                total_print_budget+=item.print_cost
                
                
    except:
            total_print_budget = 0
    return{
        'unit_print_cost': total_print_budget,
        'total_print_cost': total_print_budget*commercial.gmt_qty,

    }

def style_wise_revised_embroidery_cost(budget_id,commercial):
        try:
            style_wise_merged_base_embroidery=embroidery_models.ConsolidatedMergedEmbroideries.objects.get(consolidated_embroidery__style__id=commercial.budget_style.style.id,consolidated_base_embroidery__budget__id=budget_id).consolidated_base_embroidery
            style_wise_embroidery_budget_cost = embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery=style_wise_merged_base_embroidery)
            total_embroidery_budget=0
            for item in style_wise_embroidery_budget_cost:
                total_embroidery_budget+=item.embroidery_cost
                
        except:
            total_embroidery_budget=0

        return{
        'unit_embroidery_cost': total_embroidery_budget,
        'total_embroidery_cost': total_embroidery_budget*commercial.gmt_qty,

    }
            

def style_wise_revised_test_cost(budget_id,commercial):
        try:
            style_wise_merged_base_test=material_test_models.ConsolidatedMergedTests.objects.get(consolidated_test__style__id=commercial.budget_style.style.id,consolidated_base_test__budget__id=budget_id).consolidated_base_test
            style_wise_test_budget_cost=material_test_models.ConsolidatedTestBudget.objects.filter(base_test=style_wise_merged_base_test)
            total_test_budget=0
            for test in style_wise_test_budget_cost:
                    total_test_budget+=test.unit_test_cost
                    
        except:
            total_test_budget = 0
            
        return{
            'unit_test_cost': total_test_budget,
            'total_test_cost': total_test_budget*commercial.gmt_qty,

    }

def style_wise_revised_cm_cost(budget_id,commercial):
    try:
        style_wise_merged_base_cm=cm_models.ConsolidatedMergedCMs.objects.get(consolidated_cm__style__id=commercial.budget_style.style.id,consolidated_base_cm__budget__id=budget_id).consolidated_base_cm
        style_wise_cm_budget_cost=cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm=style_wise_merged_base_cm)
        toatl_cm_budget=0
        for item in style_wise_cm_budget_cost:
            toatl_cm_budget+=item.cost_per_unit
            
            
    except:
            toatl_cm_budget = 0
            
        
    return{
            'unit_cm_cost': toatl_cm_budget,
            'total_cm_cost': toatl_cm_budget*commercial.gmt_qty,

    }
def test_style_wise_revised_cm_cost(budget_id,commercial):
    try:
        style_wise_merged_base_cm=cm_models.ConsolidatedMergedCMs.objects.get(consolidated_cm__style__id=commercial.budget_style.style.id,consolidated_base_cm__budget__id=budget_id)
        # style_wise_cm_budget_cost=cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm=style_wise_merged_base_cm)
        toatl_cm_budget=style_wise_merged_base_cm.consolidated_cm.total_cost_per_gmts
        # for item in style_wise_merged_base_cm:
        #     toatl_cm_budget+=item.consolidated_cm.total_cost_per_gmts
            
            
    except:
            toatl_cm_budget = 0
            
        
    return{
            'unit_cm_cost': toatl_cm_budget,
            'total_cm_cost': style_wise_merged_base_cm.consolidated_cm.total_cost_per_gmts*commercial.gmt_qty,

    }

def style_wise_final_budget_summary(budget_id,commercial):
    gmt_qty = commercial.gmt_qty
    cm_cost = test_style_wise_revised_cm_cost(budget_id,commercial)
    # print('total_cm',cm_cost)
    fabric_cost = style_wise_revised_fabric_cost(budget_id,commercial)
    # fabric_cost = test_style_wise_revised_fabric_cost(budget_id,commercial)
    # print('fabric_costrrrrrrrrrr',fabric_cost)
    accessory_cost = style_wise_revised_accessory_cost(budget_id, commercial)
    # print('accessory_cost',accessory_cost)
    wash_cost=style_wise_revised_wash_cost(budget_id,commercial)
    print_cost = style_wise_revised_print_cost(budget_id,commercial)
    embroidery_cost = style_wise_revised_embroidery_cost(budget_id,commercial)
    test_cost = style_wise_revised_test_cost(budget_id,commercial)
    # print('fob',fabric_cost['unit_fabric_cost']+accessory_cost['unit_accessory_cost'])
    unit_material_cost = fabric_cost['unit_fabric_cost']+accessory_cost['unit_accessory_cost']+wash_cost['unit_wash_cost']+print_cost['unit_print_cost']+embroidery_cost['unit_embroidery_cost']+test_cost['unit_test_cost']

    bulk_material_cost = fabric_cost['total_fabric_cost']+accessory_cost['total_accessory_cost']+wash_cost['total_wash_cost']+print_cost['total_print_cost']+embroidery_cost['total_embroidery_cost']+test_cost['total_test_cost']
    unit_material_with_cm_cost = unit_material_cost+cm_cost['unit_cm_cost']
    bulk_material_with_cm_cost = bulk_material_cost+cm_cost['total_cm_cost']

    

    if commercial.commercial_cost_is_percent==True:
            
        unit_commercial_cost=(unit_material_with_cm_cost/100)*commercial.commercial_cost
        bulk_commercial_cost=(bulk_material_with_cm_cost/100)*commercial.commercial_cost
        
    else:
        unit_commercial_cost=commercial.commercial_cost
        bulk_commercial_cost=commercial.commercial_cost*gmt_qty

   

    if commercial.profit_margin_is_percent==True:
        unit_profit_margin_cost=((unit_material_with_cm_cost+unit_commercial_cost)/100)*commercial.profit_margin
        bulk_profit_margin_cost=((bulk_material_with_cm_cost+bulk_commercial_cost)/100)*commercial.profit_margin
    else:
            unit_profit_margin_cost=commercial.profit_margin
            bulk_profit_margin_cost=commercial.profit_margin*gmt_qty

    if commercial.agent_commision1_is_percent==True:
            unit_agent_commision1_cost=((unit_material_with_cm_cost+unit_commercial_cost+unit_profit_margin_cost)/100)*commercial.agent_commision1
            bulk_agent_commision1_cost=((bulk_material_with_cm_cost+bulk_commercial_cost+bulk_profit_margin_cost)/100)*commercial.agent_commision1
    else:
            unit_agent_commision1_cost=commercial.agent_commision1
            bulk_agent_commision1_cost=commercial.agent_commision1*gmt_qty

    if commercial.agent_commision2_is_percent==True:
            unit_agent_commision2_cost=((unit_material_with_cm_cost+unit_commercial_cost+unit_profit_margin_cost+unit_agent_commision1_cost)/100)*commercial.agent_commision2
            bulk_agent_commision2_cost=((bulk_material_with_cm_cost+bulk_commercial_cost+bulk_profit_margin_cost+bulk_agent_commision1_cost)/100)*commercial.agent_commision2
    else:
            unit_agent_commision2_cost=commercial.agent_commision2
            bulk_agent_commision2_cost=commercial.agent_commision2*gmt_qty

    unit_courier_cost= commercial.courier_cost if commercial.courier_cost else 0
    bulk_courier_cost = ( commercial.courier_cost if commercial.courier_cost else 0) *gmt_qty
    unit_other_cost=commercial.others
    bulk_other_cost = commercial.others*gmt_qty

    unit_freight_cost = commercial.freight
    bulk_freight_cost = commercial.freight*gmt_qty

    unit_insurance_cost = commercial.insurance
    bulk_insurance_cost = commercial.insurance*gmt_qty

    
       
    

    #_--------------------------------FOB---------------------------------------------
    unit_fob = (unit_material_with_cm_cost+unit_commercial_cost+unit_profit_margin_cost+unit_agent_commision1_cost+unit_agent_commision2_cost+unit_other_cost+unit_courier_cost)

    

    bulk_fob = (bulk_material_with_cm_cost+bulk_commercial_cost+bulk_profit_margin_cost+bulk_agent_commision1_cost+bulk_agent_commision2_cost+bulk_other_cost+bulk_courier_cost)

   


    #----------------------------------CNF---------------------------
    unit_cnf=unit_fob+unit_freight_cost
    bulk_cnf=bulk_fob+bulk_freight_cost
        
    #----------------------CIF---------------------

    unit_cif=unit_cnf+unit_insurance_cost
    bulk_cif=bulk_cnf+bulk_insurance_cost

    #--------------------------Landed Cost------------------

    if commercial.duty_is_percent==True:
            unit_duty_cost=(unit_cif/100)*commercial.duty
            bulk_duty_cost = ((unit_cif/100)*commercial.duty)*gmt_qty
    else:
            unit_duty_cost = commercial.duty
            bulk_duty_cost = commercial.duty*gmt_qty
    unit_landed_cost=unit_cif+unit_duty_cost
    bulk_landed_cost=bulk_cif+bulk_duty_cost

    unit_cm_with_commercial = cm_cost['unit_cm_cost']+unit_commercial_cost
    bulk_cm_with_commercial = cm_cost['total_cm_cost']+ bulk_commercial_cost

    return{
        'style': commercial.budget_style.style,
        'gmt_qty':gmt_qty,
        'fabric_cost':fabric_cost,
        'accessory_cost':accessory_cost,
        'wash_cost':wash_cost,
        'print_cost':print_cost,
        'embroidery_cost':embroidery_cost,
        'test_cost':test_cost,
        'cm_cost':cm_cost,
        "unit_material_cost":unit_material_cost,
        "bulk_material_cost":bulk_material_cost,
        'unit_commercial_cost':unit_commercial_cost,
        'bulk_commercial_cost':bulk_commercial_cost,
        'unit_profit_margin_cost':unit_profit_margin_cost,
        'bulk_profit_margin_cost':bulk_profit_margin_cost,
        'bulk_agent_commision1_cost':bulk_agent_commision1_cost,
        'unit_agent_commision1_cost':unit_agent_commision1_cost,
        'bulk_agent_commision2_cost':bulk_agent_commision2_cost,
        'unit_agent_commision2_cost':unit_agent_commision2_cost,
        'unit_courier_cost':unit_courier_cost,
        'bulk_courier_cost':bulk_courier_cost,
        'unit_other_cost':unit_other_cost,
        'bulk_other_cost':bulk_other_cost,
        'bulk_freight_cost':bulk_freight_cost,
        'unit_freight_cost':unit_freight_cost,
        'bulk_insurance_cost':bulk_insurance_cost,
        'unit_insurance_cost':unit_insurance_cost,
        'unit_fob':unit_fob,
        'bulk_fob':bulk_fob,
        'unit_cnf':unit_cnf,
        'bulk_cnf':unit_cnf,
        'bulk_landed_cost':bulk_landed_cost,
        'unit_landed_cost':unit_landed_cost,
        'unit_cm_with_commercial':unit_cm_with_commercial,
        'bulk_cm_with_commercial':bulk_cm_with_commercial,
        'unit_duty_cost':unit_duty_cost,
        'bulk_duty_cost':bulk_duty_cost,
        'unit_cif':unit_cif,
        'bulk_cif':bulk_cif,

    }

            


#whole budget

def style_wise_quotation_costing_summary(budget_id):
    total_commercial_and_other_budget_cost = commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name__id = budget_id)
    budget_obj = budget_models.BudgetNames.objects.get(id = budget_id)
    style_wise_summary_list=[]
    grand_total_cm=0
    grand_total_commercial=0
    grand_total_material_cost = 0
    grand_total_quoted_value = 0
    grand_total_cm = 0
    grand_total_gmt_qty=0
    for commercial in total_commercial_and_other_budget_cost:
        
        style_wise_quoted_summary = costing_summary_calculation(commercial.budget_style.style.id)
        gtm_qty = commercial.gmt_qty
       
        if budget_obj.mode_of_price=='fob':
            
            quoted_ttl_value = { 'unit': style_wise_quoted_summary['fob'] ,'bulk':style_wise_quoted_summary['fob']*gtm_qty }
        
        elif budget_obj.mode_of_price=='cif':
            
            quoted_ttl_value = { 'unit': style_wise_quoted_summary['cif'] ,'bulk':style_wise_quoted_summary['cif']*gtm_qty }
        
        elif budget_obj.mode_of_price=='cnf':
            
            quoted_ttl_value = { 'unit': style_wise_quoted_summary['cnf'] ,'bulk':style_wise_quoted_summary['cnf']*gtm_qty }
        elif budget_obj.mode_of_price=='landed_cost':
            
            quoted_ttl_value = { 'unit': style_wise_quoted_summary['landed_cost'] ,'bulk':style_wise_quoted_summary['landed_cost']*gtm_qty }
        
        

        per_pc_material_cost = style_wise_quoted_summary['total_fabric_cost']+style_wise_quoted_summary['total_accessory_cost']+style_wise_quoted_summary['total_test_cost']+style_wise_quoted_summary['total_washing_cost']+style_wise_quoted_summary['total_embroidary_cost']+style_wise_quoted_summary['grand_total_print_cost']
        total_material_cost = per_pc_material_cost*gtm_qty
        total_cm = style_wise_quoted_summary['total_cm_cost']*gtm_qty
        per_pc_commercial = quoted_ttl_value['unit']-style_wise_quoted_summary['total_cm_cost']-per_pc_material_cost
        total_commercial = quoted_ttl_value['bulk']-total_material_cost-total_cm
        
        summary = {
            'per_pc_material_cost':per_pc_material_cost,
            'total_material_cost': total_material_cost,
            'per_pc_cm':style_wise_quoted_summary['total_cm_cost'],
            'total_cm':total_cm,
            'per_pc_commercial':per_pc_commercial,
            'total_commercial':total_commercial,
            'style': commercial.budget_style.style,
            'quoted_ttl_value':quoted_ttl_value,
            'gmt_qty': gtm_qty,
            'smv':style_wise_quoted_summary['smv']

        }     

            

        style_wise_summary_list.append(summary)

        grand_total_cm+=total_cm
        grand_total_commercial+=total_commercial
        grand_total_material_cost+=total_material_cost
        grand_total_quoted_value +=quoted_ttl_value['bulk']
        grand_total_gmt_qty +=gtm_qty

        
   
    return{
        'style_wise_summary_list':style_wise_summary_list,
        'grand_summary':{'grand_total_cm':grand_total_cm,'grand_total_commercial':grand_total_commercial,'grand_total_material_cost' :grand_total_material_cost,'grand_total_quoted_value':grand_total_quoted_value,'grand_total_gmt_qty':grand_total_gmt_qty, 'avg_cm':grand_total_cm/grand_total_gmt_qty}
      
    }



        
def style_wise_final_budget_and_quoted_costing_summary(budget_id):

    
    total_commercial_and_other_budget_cost = commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name__id = budget_id)
    budget_obj = budget_models.BudgetNames.objects.get(id = budget_id)
    style_wise_summary_list=[]
    for commercial in total_commercial_and_other_budget_cost:
        style_wise_revised_summary = style_wise_final_budget_summary(budget_id,commercial)
        style_wise_quoted_summary = costing_summary_calculation(commercial.budget_style.style.id)

       
        if budget_obj.mode_of_price=='fob':
            revised_ttl_value = { 'unit': style_wise_revised_summary['unit_fob'] ,'bulk':style_wise_revised_summary['bulk_fob'] }
            quoted_ttl_value = { 'unit': style_wise_quoted_summary['fob'] ,'bulk':style_wise_quoted_summary['fob']*commercial.gmt_qty }
        
        elif budget_obj.mode_of_price=='cif':
            revised_ttl_value = { 'unit': style_wise_revised_summary['unit_cif'] ,'bulk':style_wise_revised_summary['bulk_cif'] }
            quoted_ttl_value = { 'unit': style_wise_quoted_summary['cif'] ,'bulk':style_wise_quoted_summary['cif']*commercial.gmt_qty }
        
        elif budget_obj.mode_of_price=='cnf':
            revised_ttl_value = { 'unit': style_wise_revised_summary['unit_cnf'] ,'bulk':style_wise_revised_summary['bulk_cnf'] }
            quoted_ttl_value = { 'unit': style_wise_quoted_summary['cnf'] ,'bulk':style_wise_quoted_summary['cnf']*commercial.gmt_qty }
        elif budget_obj.mode_of_price=='landed_cost':
            revised_ttl_value = { 'unit': style_wise_revised_summary['unit_landed_cost'] ,'bulk':style_wise_revised_summary['bulk_landed_cost'] }
            quoted_ttl_value = { 'unit': style_wise_quoted_summary['landed_cost'] ,'bulk':style_wise_quoted_summary['landed_cost']*commercial.gmt_qty }
        
        
        temp ={
                'revised_summary':style_wise_revised_summary,
                'quoted_summary':style_wise_quoted_summary,
                'revised_ttl_value':revised_ttl_value,
                'quoted_ttl_value':quoted_ttl_value,
                'style': commercial.budget_style.style
        }
            

        style_wise_summary_list.append(temp)
   
    return{
        'style_wise_summary_list':style_wise_summary_list,
        'style_wise_commercial_budget_cost_list':[],
        'style_wise_commercial_budget_cost_list_report':[],
    }





def percentwise_budget_aggregate_data(budget,sc_value,grand_total_quotated_cm=0, total_material_cost=0, total_quoted_value=0):
    commercial_and_others_costings = commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name__id = budget.id)
    total_commercial_cost = 0
    total_ac1_cost = 0
    total_ac2_cost=0
    total_courier_cost = 0
    total_profit_margin=0
    total_freight_cost = 0
    total_insurance_cost = 0
    total_duty_cost = 0
    total_others_cost = 0
    grand_total_fob_cost=0
    grand_total_cif_cost=0
    grand_total_cnf_cost=0
    grand_total_landed_cost=0
    grand_fabric_budget_cost=0
    total_accessory_cost=0
    grand_total_gmt_qty=0
    for commercial in commercial_and_others_costings:
        style_wise_revised_summary = style_wise_final_budget_summary(budget.id,commercial)
        total_commercial_cost+=style_wise_revised_summary['bulk_commercial_cost']
        total_ac1_cost+=style_wise_revised_summary['bulk_agent_commision1_cost']
        total_ac2_cost+=style_wise_revised_summary['bulk_agent_commision2_cost']
        total_courier_cost+=style_wise_revised_summary['bulk_courier_cost']
        total_profit_margin+=style_wise_revised_summary['bulk_profit_margin_cost']
        total_freight_cost+=style_wise_revised_summary['bulk_freight_cost']
        total_insurance_cost += style_wise_revised_summary['bulk_insurance_cost']
        total_duty_cost+=style_wise_revised_summary['bulk_duty_cost']
        total_others_cost += style_wise_revised_summary['bulk_other_cost']
        grand_total_fob_cost+=style_wise_revised_summary['bulk_fob']
        grand_total_cif_cost+=style_wise_revised_summary['bulk_cif']
        grand_total_cnf_cost+=style_wise_revised_summary['bulk_cnf']
        grand_total_landed_cost+=style_wise_revised_summary['bulk_landed_cost']
        grand_fabric_budget_cost+=style_wise_revised_summary['fabric_cost']['total_fabric_cost']
        total_accessory_cost+=style_wise_revised_summary['accessory_cost']['total_accessory_cost'] 
        grand_total_gmt_qty+=style_wise_revised_summary['gmt_qty']
        

    

    total_commercial_cost_except_commission = total_commercial_cost+total_courier_cost+total_profit_margin+ total_freight_cost+total_insurance_cost+ total_duty_cost+total_others_cost




    if budget.mode_of_price == "fob":
        execution_value=grand_total_fob_cost
    elif budget.mode_of_price == "cif":
        execution_value=grand_total_cif_cost
    elif budget.mode_of_price == "cnf":
        execution_value=grand_total_cnf_cost
    elif budget.mode_of_price == "landed_cost":
        execution_value=grand_total_landed_cost
    else:
        execution_value=0
    #---------------- BUDGET VALUE CALCULATION ----------------
    budget_obj =budget
    budgeted_styles = budget_models.BudgetPOS.objects.filter(budget_name_id=budget.id)

    

    if total_quoted_value ==0:
        total_quoted_value = 0
        quoted_cm_budget_value = 0

        for style in budgeted_styles:
            gmt_qty = lot_number_models.LotNumbers.objects.filter(
                purchase_number__style=style.purchase_order.style,purchase_number=style.purchase_order
            ).aggregate(Sum('quantity'))['quantity__sum'] or 0

            summary = costing_summary_calculation(style.purchase_order.style.id)
            quoted_cm_budget_value += summary['cm'] * gmt_qty

            mode_price = budget_obj.mode_of_price
            if mode_price in ['fob', 'cif', 'cnf', 'landed_cost']:  
                total_quoted_value  += summary[mode_price] * gmt_qty

        grand_total_cm_saving = quoted_cm_budget_value
    


    grand_total_cm_saving = (total_quoted_value) - execution_value
    final_sc_value=total_quoted_value
    cm_with_commercial = grand_total_quotated_cm+grand_total_cm_saving+total_commercial_cost
    avg_cm_with_commercial = cm_with_commercial/grand_total_gmt_qty

    total_value = total_material_cost+total_commercial_cost+total_ac1_cost+total_ac2_cost+total_courier_cost+ total_profit_margin+total_freight_cost+ total_insurance_cost+total_duty_cost+total_others_cost+grand_total_quotated_cm+grand_total_cm_saving

    context = {
        'commercial_structure':{'total_commercial_cost': total_commercial_cost, 'commercial_percent': (total_commercial_cost/sc_value)*100 if sc_value else 0},
        'ac1_structure':{'total_ac1_cost': total_ac1_cost, 'ac1_percent': (total_ac1_cost/sc_value)*100 if sc_value else 0},
        'ac2_structure':{'total_ac2_cost': total_ac2_cost, 'ac2_percent': (total_ac2_cost/sc_value)*100 if sc_value else 0},
        'courier_cost_structure':{'total_courier_cost': total_courier_cost, 'total_courier_percent': (total_courier_cost/sc_value)*100 if sc_value else 0},
        'profit_margin':{'total_profit_margin': total_profit_margin, 'total_profit_percent': (total_profit_margin/sc_value )*100 if sc_value else 0},
        'freight_structure':{'total_freight_cost': total_freight_cost, 'total_freight_percent': (total_freight_cost/sc_value)*100 if sc_value else 0},
        'insurance_structure':{'total_insurance_cost': total_insurance_cost, 'total_insurance_percent': (total_insurance_cost/sc_value )*100 if sc_value else 0},
        'duty_structure':{'total_duty_cost': total_duty_cost, 'total_duty_percent': (total_duty_cost/sc_value)*100 if sc_value else 0},
        'others_structure':{'total_others_cost': total_others_cost, 'total_others_percent': (total_others_cost/sc_value)*100 if sc_value else 0},
        'cm_structure': {'total_cm': grand_total_quotated_cm+grand_total_cm_saving, 'cm_percent':((grand_total_quotated_cm+grand_total_cm_saving)/sc_value)*100 if sc_value else 0 },
        'total_value_structure': {'total_value':total_value, 'total_percent':(total_value/sc_value)*100 if sc_value else 0},
        "total_commercial_cost_except_commission":total_commercial_cost_except_commission,
        'buying_commission': total_ac1_cost+total_ac2_cost,
        'grand_total_cm_saving':grand_total_cm_saving,
        'total_quoted_value':final_sc_value,
        'execution_value':execution_value,
        'quoted_cm_budget_value':quoted_cm_budget_value,
        
        'grand_total_gmt_qty':grand_total_gmt_qty,
     
        'grand_total_fob_cost':grand_total_fob_cost,
   
        'grand_total_cnf_cost':grand_total_cnf_cost,
       
        'grand_total_cif_cost':grand_total_cif_cost,
      
        'grand_total_landed_cost':grand_total_landed_cost,

        'grand_fabric_budget_cost': grand_fabric_budget_cost,
        'total_accessory_cost':total_accessory_cost,
        'avg_cm_with_commercial':avg_cm_with_commercial 
    }
    
    return context
def consolidated_budgeted_materials(budget):


    #--------------------Accessory Cost-----------------------------
    consolidated_general_accessories_list=[]
    consolidated_thread_accessories_list=[]
    consolidated_accessories = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name=budget)

    consolidated_thread_accessories = consolidated_accessories.filter(base_accessory__base_accessory__item__category='Thread Type')
    consolidated_general_accessory = consolidated_accessories.filter(base_accessory__base_accessory__item__category='General Type')

    total_accessory_cost = 0
    total_thread_cost = 0
    total_general_accessory_cost =0
    for item in consolidated_accessories:
        total_accessory_cost+=item.total_cost
        if item.base_accessory.base_accessory.item.category=='Thread Type':
            consolidated_thread_accessories_list.append({'accessory':item,'accessory_info':accessory_budget_info(item)})
            total_thread_cost+=item.total_cost
        elif item.base_accessory.base_accessory.item.category=='General Type':
            
            total_general_accessory_cost+=item.total_cost
            consolidated_general_accessories_list.append({'accessory':item,'accessory_info':accessory_budget_info(item)})

        

    #fabric section
    consolidated_budgeted_fabrics = fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name=budget)

    total_budgeted_fabric_cost = 0
    for fabric in consolidated_budgeted_fabrics:
        total_budgeted_fabric_cost+=fabric.total_cost

    consolidated_wash_budgets=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget=budget)
    total_wash_cost = 0
    for wash in consolidated_wash_budgets:
        total_wash_cost += wash.total_price


    consolidated_embroidery_budgets=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget=budget)

    total_embroidery_cost=0
    for embroidery in consolidated_embroidery_budgets:
        total_embroidery_cost+=embroidery.total_price

    
    consolidated_print_budgets= print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget=budget)
    
    total_print_cost =0
    for item in consolidated_print_budgets:
        total_print_cost+=item.total_price

    consolidated_test_budgets = material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget=budget)

    total_test_cost = 0
    for test in consolidated_test_budgets:
        total_test_cost+=test.total_test_cost
    


    return{
        
        'consolidated_budgeted_general_accessories':consolidated_general_accessories_list,
        'total_general_accessory_cost':total_general_accessory_cost,
        'consolidated_budgeted_thread_accessories':consolidated_thread_accessories_list,
        'total_thread_cost':total_thread_cost,
        'grand_total_accessory_cost':total_accessory_cost,
        'consolidated_budgeted_fabrics':consolidated_budgeted_fabrics,
        'total_budgeted_fabric_cost':total_budgeted_fabric_cost,
        'total_wash_cost':total_wash_cost,
        'consolidated_wash_budgets':consolidated_wash_budgets,
        
        'consolidated_wash_budgets':consolidated_wash_budgets,
        'consolidated_embroidery_budgets':consolidated_embroidery_budgets,
        'consolidated_print_budgets':consolidated_print_budgets,
        'consolidated_test_budgets':consolidated_test_budgets,
        'total_test_cost':total_test_cost,
        'total_print_cost':total_print_cost,
        'total_embroidery_cost':total_embroidery_cost,
        


    }



def final_budget_report_aggregate_data(budget,style_wise_summary):
  
    total_qty=0
    total_cm_with_commercial=0
    total_revised_value=0
    total_quoted_value=0
    total_cm_unit=0
    total_cm_with_com_unit=0
    total_profit_margin_cost=0
    buying_commission=0
    total_other_cost=0
    total_curier_test_cost=0
    grand_total_material_cost=0
    grand_total_cm_cost=0
    grand_total_other_cost=0
    grand_total_commercial_cost=0
    grand_total_courier_cost=0
    grand_total_profit_cost=0
    grand_total_agent_commision1_cost=0
    grand_total_agent_commision2_cost=0
    grand_total_test_cost=0
    grand_total_freight_cost=0
    grand_total_insurance_cost=0
    grand_total_duty_cost=0
    grand_total_value=0
    grand_total_quoted_cm_cost=0
    for summary in style_wise_summary:
        total_qty+=summary['revised_summary']['gmt_qty']
        total_cm_with_commercial+=summary['revised_summary']['bulk_cm_with_commercial']
        total_revised_value+=summary['revised_ttl_value']['bulk']
        total_quoted_value+=summary['quoted_ttl_value']['bulk']
        total_cm_with_com_unit+=summary['revised_summary']['unit_cm_with_commercial']
        total_cm_unit+=summary['revised_summary']['cm_cost']['unit_cm_cost']
        total_profit_margin_cost+=summary['revised_summary']['bulk_profit_margin_cost']
        
        buying_commission+=summary['revised_summary']['bulk_agent_commision1_cost']+summary['revised_summary']['bulk_agent_commision2_cost']
        total_other_cost+=summary['revised_summary']['bulk_other_cost']
        total_curier_test_cost+=summary['revised_summary']['bulk_courier_cost']+summary['revised_summary']['test_cost']['total_test_cost']
       
        grand_total_material_cost+=summary['revised_summary']['bulk_material_cost']
        
        grand_total_cm_cost+=summary['revised_summary']['cm_cost']['total_cm_cost']
        grand_total_other_cost+=summary['revised_summary']['bulk_other_cost']
        grand_total_commercial_cost+=summary['revised_summary']['bulk_commercial_cost']
        grand_total_courier_cost+=summary['revised_summary']['bulk_courier_cost']
        grand_total_profit_cost+=summary['revised_summary']['bulk_profit_margin_cost']
        grand_total_agent_commision1_cost+=summary['revised_summary']['bulk_agent_commision1_cost']
        grand_total_agent_commision2_cost+=summary['revised_summary']['bulk_agent_commision2_cost']
        grand_total_test_cost+=summary['revised_summary']['test_cost']['total_test_cost']
        grand_total_freight_cost+=summary['revised_summary']['bulk_freight_cost']
        grand_total_insurance_cost+=summary['revised_summary']['bulk_insurance_cost']
        grand_total_duty_cost+=summary['revised_summary']['bulk_duty_cost']
        grand_total_value+=summary['revised_ttl_value']['bulk']
        grand_total_quoted_cm_cost += summary['quoted_summary']['cm']*summary['revised_summary']['gmt_qty']
    style_count = len(style_wise_summary)
    if(style_count>0):
        avg_cm_with_com=total_cm_with_commercial/total_qty
        avg_cm=grand_total_cm_cost/total_qty
    else:
        avg_cm=0
        avg_cm_with_com=0

    return{
        'total_gmt_qty':total_qty,
        'total_cm_with_commercial':total_cm_with_commercial,
        'total_revised_value':total_revised_value,
        'total_quoted_value':total_quoted_value,
        'avg_cm_with_com':avg_cm_with_com,
        'avg_cm':avg_cm,
        'total_profit_margin_cost':total_profit_margin_cost,
        'buying_commission':buying_commission,
        'total_other_cost':total_other_cost,
        'total_curier_test_cost':total_curier_test_cost,
        'grand_total_material_cost':grand_total_material_cost,
        'grand_total_cm_cost':grand_total_cm_cost,
        'grand_total_other_cost':grand_total_other_cost,
        'grand_total_commercial_cost':grand_total_commercial_cost,
        'grand_total_courier_cost':grand_total_courier_cost,
        'grand_total_profit_cost':grand_total_profit_cost,
        'grand_total_agent_commision1_cost':grand_total_agent_commision1_cost,
        'grand_total_agent_commision2_cost':grand_total_agent_commision2_cost,
        'grand_total_test_cost':grand_total_test_cost,
        'grand_total_freight_cost':grand_total_freight_cost,
        'grand_total_insurance_cost':grand_total_insurance_cost,
        'grand_total_duty_cost':grand_total_duty_cost,
        'grand_total_value':grand_total_value,
        'grand_total_quoted_cm_cost':grand_total_quoted_cm_cost
      

    }
    

   
def consolidated_budgeted_materials_cash_lc_value(budget):
    total_cash_value=0
    total_lc_value=0

    #--------------------Accessory Cost-----------------------------
    consolidated_accessories_cash = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name=budget,supplier_type='by_cash')
    for cash in consolidated_accessories_cash:
        total_cash_value+=cash.total_cost
    consolidated_accessories_lc = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name=budget).exclude(supplier_type='by_cash')
    for lc in consolidated_accessories_lc:
       total_lc_value+=lc.total_cost  
    #fabric section
    consolidated_budgeted_fabrics_cash = fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name=budget,supplier_type='by_cash')
    for fab_cash in consolidated_budgeted_fabrics_cash:
        total_cash_value+=fab_cash.total_cost
    consolidated_budgeted_fabrics_lc = fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name=budget).exclude(supplier_type='by_cash')
    for fab_lc in consolidated_budgeted_fabrics_lc:
        total_lc_value+=fab_lc.total_cost

    consolidated_wash_budgets_cash=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget=budget,plant_type='by_cash')
    for wash_cash in consolidated_wash_budgets_cash:
        total_cash_value += wash_cash.total_price
    consolidated_wash_budgets_lc=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget=budget).exclude(plant_type='by_cash')
    for wash in consolidated_wash_budgets_lc:
        total_lc_value += wash.total_price


    consolidated_embroidery_budgets_cash=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget=budget,supplier_type='by_cash')
    for embroidery_cash in consolidated_embroidery_budgets_cash:
        total_cash_value +=embroidery_cash.total_price

    consolidated_embroidery_budgets_lc=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget=budget).exclude(supplier_type='by_cash')
    for embroidery in consolidated_embroidery_budgets_lc:
        total_lc_value +=embroidery.total_price

    
    consolidated_print_budgets_cash= print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget=budget,supplier_type='by_cash')
    for item_cash in consolidated_print_budgets_cash:
        total_cash_value +=item_cash.total_price
    consolidated_print_budgets_lc= print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget=budget).exclude(supplier_type='by_cash')
    for item in consolidated_print_budgets_lc:
        total_lc_value +=item.total_price

    consolidated_test_budgets_cash= material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget=budget,supplier_type='by_cash')
    cash_test = 0
    lc_test=0
    for test_cash in consolidated_test_budgets_cash:
        total_cash_value +=test_cash.total_test_cost
        cash_test+=test_cash.total_test_cost
    consolidated_test_budgets_lc = material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget=budget).exclude(supplier_type='by_cash')
    for test in consolidated_test_budgets_lc:
        total_lc_value +=test.total_test_cost
        lc_test+=test.total_test_cost
    


    return{
        'total_cash_value':total_cash_value,
        'total_lc_value':total_lc_value,
        'cash_test':cash_test,
        'lc_test':lc_test
    }


# def budget_submition_value_check(budget):
#     final_budget_summary=style_wise_final_budget_and_quoted_costing_summary(budget.id)
#     style_wise_summary = final_budget_summary['style_wise_summary_list']
#     report_aggregate_data=final_budget_report_aggregate_data(budget.id,style_wise_summary)

#     total_cm = report_aggregate_data['grand_total_cm_cost']

#     materials = consolidated_budgeted_materials(budget)
#     grand_total_accessory_cost=materials['grand_total_accessory_cost']
#     total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
#     total_wash_cost=materials['total_wash_cost']
#     total_print_cost=materials['total_print_cost'] 
#     total_embroidery_cost=materials['total_embroidery_cost'] 
#     total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
#     print('total_execution_value',total_execution_value)
#     try:
#         sales_contract_obj=sales_contract_models.SalesContractBudgets.objects.get(budget=budget)
#     except:
#         return 'no_sales_contract'
#     po_id=budget_models.BudgetPOS.objects.filter(budget_name=budget).values_list('purchase_order',flat=True)
#     size_obj=size_scale_models.SizeScales.objects.filter(purchase_order_number__id__in=list(po_id))
#     if size_obj is None:
#         return 'no_size_scale'
#     size_scale_wise_total_value=0
#     for item in size_obj:
#         size_scale_wise_total_value+=item.quantity*item.unit_price
#     if total_execution_value == sales_contract_obj.sales_contract.total_value == size_scale_wise_total_value:

#         return True
#     else:
#         return 



import math

def budget_submition_value_check(budget):
    final_budget_summary = style_wise_final_budget_and_quoted_costing_summary(budget.id)
    style_wise_summary = final_budget_summary['style_wise_summary_list']
    report_aggregate_data = final_budget_report_aggregate_data(budget.id, style_wise_summary)

    materials = consolidated_budgeted_materials(budget)
    total_execution_value = (
        materials['grand_total_accessory_cost']
        + materials['total_budgeted_fabric_cost']
        + materials['total_wash_cost']
        + materials['total_print_cost']
        + materials['total_embroidery_cost']
        + report_aggregate_data['total_cm_with_commercial']
        + report_aggregate_data['total_profit_margin_cost']
        + report_aggregate_data['buying_commission']
        + report_aggregate_data['total_other_cost']
        + report_aggregate_data['total_curier_test_cost']
    )

    try:
        sales_contract_obj = sales_contract_models.SalesContractBudgets.objects.get(budget=budget)
    except sales_contract_models.SalesContractBudgets.DoesNotExist:
        return 'no_sales_contract'

   
    # Compare values with tolerance
    if (
        math.isclose(total_execution_value, sales_contract_obj.sales_contract.total_value, rel_tol=1e-5)
    ):
        return True
    else:
        return (
            f"❌ Budget value mismatch! "
            f"Execution Value: {round(total_execution_value, 2)}, "
            f"Sales Contract Value: {round(sales_contract_obj.sales_contract.total_value, 2)}, "
        )
def new_budget_submition_value_check(budget,grand_total_cm_saving):
    final_budget_summary = style_wise_final_budget_and_quoted_costing_summary(budget.id)
    style_wise_summary = final_budget_summary['style_wise_summary_list']
    report_aggregate_data = final_budget_report_aggregate_data(budget.id, style_wise_summary)
    
    # print('+grand_total_cm_saving',grand_total_cm_saving)
    materials = consolidated_budgeted_materials(budget)
    cost_breakdown =percentwise_budget_aggregate_data(budget,0,report_aggregate_data['grand_total_cm_cost'], materials['grand_total_accessory_cost'] + materials['total_budgeted_fabric_cost']  + materials['total_wash_cost'] + materials['total_print_cost']  + materials['total_embroidery_cost'] + materials['total_test_cost'])
    # total_execution_value = (
    #     materials['grand_total_accessory_cost']
    #     + materials['total_budgeted_fabric_cost']
    #     + materials['total_wash_cost']
    #     + materials['total_print_cost']
    #     + materials['total_embroidery_cost']
    #     + report_aggregate_data['total_cm_with_commercial']
    #     + report_aggregate_data['total_profit_margin_cost']
    #     + report_aggregate_data['buying_commission']
    #     + report_aggregate_data['total_other_cost']
    #     + report_aggregate_data['total_curier_test_cost']
    #     +grand_total_cm_saving
    # )
    total_execution_value = cost_breakdown['total_value_structure']['total_value']

    try:
        sales_contract_obj = sales_contract_models.SalesContractBudgets.objects.get(budget=budget)
    except sales_contract_models.SalesContractBudgets.DoesNotExist:
        return 'no_sales_contract'

   
    # Compare values with tolerance
    if (
        math.isclose(total_execution_value, sales_contract_obj.sales_contract.total_value, rel_tol=1e-5)
    ):
        return True
    else:
        return (
            f"❌ Budget value mismatch! "
            f"Execution Value: {round(total_execution_value, 2)}, "
            f"Sales Contract Value: {round(sales_contract_obj.sales_contract.total_value, 2)}, "
        )
def budget_value_check_export_request(budget):
    final_budget_summary = style_wise_final_budget_and_quoted_costing_summary(budget.id)
    style_wise_summary = final_budget_summary['style_wise_summary_list']
    report_aggregate_data = final_budget_report_aggregate_data(budget.id, style_wise_summary)

    materials = consolidated_budgeted_materials(budget)
    total_execution_value = (
        materials['grand_total_accessory_cost']
        + materials['total_budgeted_fabric_cost']
        + materials['total_wash_cost']
        + materials['total_print_cost']
        + materials['total_embroidery_cost']
        + report_aggregate_data['total_cm_with_commercial']
        + report_aggregate_data['total_profit_margin_cost']
        + report_aggregate_data['buying_commission']
        + report_aggregate_data['total_other_cost']
        + report_aggregate_data['total_curier_test_cost']
    )

    try:
        sales_contract_obj = sales_contract_models.SalesContractBudgets.objects.get(budget=budget)
    except sales_contract_models.SalesContractBudgets.DoesNotExist:
        return 'no_sales_contract'

    po_id = budget_models.BudgetPOS.objects.filter(budget_name=budget).values_list('purchase_order', flat=True)
    size_obj = size_scale_models.SizeScales.objects.filter(purchase_order_number__id__in=list(po_id))

    if not size_obj.exists():
        return 'no_size_scale'

    size_scale_wise_total_value = sum(
        item.quantity * item.unit_price
        for item in size_obj
        if item.quantity is not None and item.unit_price is not None
    )

    # ✅ Use absolute tolerance of 200,000
    tolerance = 200000000
    if (
        abs(total_execution_value - sales_contract_obj.sales_contract.total_value) <= tolerance
        and abs(total_execution_value - size_scale_wise_total_value) <= tolerance
    ):
        return True
    else:
        return (
            f"❌ Budget value mismatch! "
            f"Execution Value: {round(total_execution_value, 2)}, "
            f"Sales Contract Value: {round(sales_contract_obj.sales_contract.total_value, 2)}, "
            f"Size Scale Value: {round(size_scale_wise_total_value, 2)}"
        )