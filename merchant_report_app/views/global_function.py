from merchant_app.models import fabric_models, accessory_models, wash_models, embroidery_models, cm_models, commercial_and_other_models, accessory_unit_models, fabric_unit_models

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
    pre_cm_cost_list = cm_models.CMCosts.objects.filter(style__id=style_id)
    
    if pre_cm_cost_list:
        cm_cost_list = pre_cm_cost_list[0]
    
    else:
        cm_cost_list = ''
    
    grand_total_cm_cost = 0
    total_cm_cost = {}

    for cost in pre_cm_cost_list:
        grand_total_cm_cost += cost.total_cost_per_gmts

    total_cm_cost['grand_total_cm_cost'] = grand_total_cm_cost
    total_cost = grand_total_fabric_cost + grand_total_accessory_cost + grand_total_washing_cost + grand_total_embroidery_cost + grand_total_cm_cost
    
    try:
        commercial_and_other_cost = commercial_and_other_models.CommercialAndOtherCostings.objects.get(style__id=id)
    except:
        commercial_and_other_cost = None
    
    if commercial_and_other_cost:
        commercial_cost = (total_cost / 100) * commercial_and_other_cost.commercial_cost if commercial_and_other_cost.commercial_cost_is_percent else commercial_and_other_cost.commercial_cost
        profit_margin = ((commercial_cost + total_cost) / 100) * commercial_and_other_cost.profit_margin if commercial_and_other_cost.profit_margin_is_percent else commercial_and_other_cost.profit_margin
        agent_commission_1 = ((total_cost + commercial_cost + profit_margin) / 100) * commercial_and_other_cost.agent_commision1 if commercial_and_other_cost.agent_commision1_is_percent else commercial_and_other_cost.agent_commision1
        agent_commission_2 = ((total_cost + commercial_cost + profit_margin + agent_commission_1) / 100) * commercial_and_other_cost.agent_commision2 if commercial_and_other_cost.agent_commision2_is_percent else commercial_and_other_cost.agent_commision2
        fob = total_cost + commercial_cost + profit_margin + agent_commission_1 + agent_commission_2 + commercial_and_other_cost.others + grand_total_cm_cost
        cnf = fob + commercial_and_other_cost.freight
        cif = cnf + commercial_and_other_cost.insurance
        duty = (cif / 100)*commercial_and_other_cost.duty if commercial_and_other_cost.duty_is_percent else commercial_and_other_cost.duty
        landed_cost = cif + duty
        insurance=commercial_and_other_cost.insurance,
        freight= commercial_and_other_cost.freight,
        others=commercial_and_other_cost.others,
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
        'grand_total_accessory_cost' : grand_total_accessory_cost
    }

def accessory_unit_converion(value,from_unit, to_unit):  
    print(f"xxxx: {from_unit} {to_unit}") 
    coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=from_unit,to_unit=to_unit).co_efficient_multiply_factor
    return value * coefficient

def fabric_unit_conversion(from_unit, to_unit):    
    unit_coeffiecent = fabric_unit_models.FabricUnitConversion.objects.get(from_unit=from_unit,to_unit=to_unit).measurement
    print('unit_coeffiecent: ', unit_coeffiecent)
    return unit_coeffiecent

def fabric_unit_conversion(value,from_unit,to_unit):
    coeffiecient = fabric_unit_models.FabricUnitConversion.objects.get(from_unit= from_unit, to_unit = to_unit).measurement
    return value*coeffiecient