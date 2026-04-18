from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import budget_models, merchant_team_models, accessory_models, supplier_models, lot_number_models, accessory_unit_models, fabric_models, fabric_unit_models, wash_models, cm_models
from merchant_app.models import budget_models, merchant_team_models, accessory_models, supplier_models, lot_number_models, accessory_unit_models, fabric_models, fabric_unit_models, wash_models, cm_models, commercial_and_other_models,embroidery_models,print_models,merchant_team_user_models,material_test_models,style_models,sales_contract_models
from merchant_app.views import global_function
from merchant_app.forms import budget_forms
from datetime import date
import random
from django.contrib import messages
from django.forms import modelformset_factory,TextInput
from django.db.models import Sum
from django.http import JsonResponse
from accounts_app.models import organization_models,f_nd_b_user_models
from ..forms import commercial_and_others_forms
from django.db.models import Sum
from django.db.models import Min,Max
from registration_app.models import user_models
from datetime import datetime
from f_nd_b_app.models import files_models
from django.db.models import ProtectedError
from django.utils import timezone

def base_unit_info(base_accessory):
    
    try:
        base_unit = accessory_unit_models.AccessoryUnitTypes.objects.get(id = base_accessory.base_accessory.item.unit_type.id)
    
    except:
        base_unit = 0
        pass

    return base_unit

def required_qty_info(base_accessory):

    accessory_list = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base_accessory)
    consumption = 0
    wastage = 0
    gmt_qty = 0
    for item in accessory_list:
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=base_accessory.base_accessory.budget_name.id,purchase_order__style__id=item.consolidated_accessories.accessory.style.id)
        for lot in budget_lot:
            gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum']
            if gmt_qty is None:
                gmt_qty =  0
            from_unit = item.consolidated_accessories.accessory.accessory.unit        
            to_unit = item.consolidated_accessories.item.unit_type.base_unit
            acc_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = item.consolidated_accessories.item.unit_type.id)
            print("GMT QTY", gmt_qty, "(item.consolidated_accessories.negotiated_wastage/100)" ,(item.consolidated_accessories.negotiated_wastage/100),"item.consolidated_accessories.negotiated_consumption",item.consolidated_accessories.negotiated_consumption )
            wastage += global_function.accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(item.consolidated_accessories.negotiated_wastage/100)*gmt_qty),from_unit,to_unit,acc_type)
            consumption += global_function.accessory_unit_converion(item.consolidated_accessories.negotiated_consumption*gmt_qty,from_unit,to_unit,acc_type)

            
    return {
        'required':consumption + wastage,
        'consumption':consumption,
        'wastage': wastage
    }

def gmt_qty_info(base_accessory):
    accessory_list = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base_accessory)

    gmt_qty = 0
    marged_accessories=accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base_accessory)
    for accessory in marged_accessories:
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=base_accessory.base_accessory.budget_name.id,purchase_order__style__id=accessory.consolidated_accessories.accessory.style.id)
        for item in budget_lot:
            temp = lot_number_models.LotNumbers.objects.filter(purchase_number__id=item.purchase_order.id,purchase_number__style=item.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum']
            if temp is None:
                temp = 0
            gmt_qty +=  temp
    
    return gmt_qty

def casting_unit_info(base_accessory):
    casting_unit = accessory_unit_models.AccessoryUnits.objects.filter(type= base_accessory.base_accessory.item.unit_type)
    return casting_unit

def consumption_info(base_accessory):

    accessory_list = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base_accessory)
    consumption = 0
    gmt_qty = 0
    for item in accessory_list:
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=base_accessory.base_accessory.budget_name.id,purchase_order__style__id=item.consolidated_accessories.accessory.style.id)
        for lot in budget_lot:
            gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum'] or 0
            from_unit = item.consolidated_accessories.accessory.accessory.unit            
            to_unit = item.consolidated_accessories.item.unit_type.base_unit
            acc_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = item.consolidated_accessories.item.unit_type.id)
            consumption += global_function.accessory_unit_converion(item.consolidated_accessories.negotiated_consumption*gmt_qty,from_unit,to_unit,acc_type)
    return consumption 

def wastage_info(base_accessory):
    accessory_list = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base_accessory)
    gmt_qty = 0
    wastage = 0

    for item in accessory_list:
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=base_accessory.base_accessory.budget_name.id,purchase_order__style__id=item.consolidated_accessories.accessory.style.id)
        for lot in budget_lot:
            gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum'] or 0
            from_unit = item.consolidated_accessories.accessory.accessory.unit            
            to_unit = item.consolidated_accessories.item.unit_type.base_unit
            acc_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = item.consolidated_accessories.item.unit_type.id)
            wastage += global_function.accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(item.consolidated_accessories.negotiated_wastage/100)*gmt_qty),from_unit,to_unit,acc_type)

    return wastage

def accessory_budget_info(budgetted_accessory):
    
    garment_qty = gmt_qty_info(budgetted_accessory.base_accessory)
    consumption = consumption_info(budgetted_accessory.base_accessory)
    wastage = wastage_info(budgetted_accessory.base_accessory)
    acc_type = budgetted_accessory.base_accessory.base_accessory.item.unit_type
    consumption = global_function.accessory_unit_converion(consumption, budgetted_accessory.base_accessory.accessory_base_unit, budgetted_accessory.converted_unit,acc_type)
    wastage = global_function.accessory_unit_converion(wastage, budgetted_accessory.base_accessory.accessory_base_unit, budgetted_accessory.converted_unit,acc_type)
    cost_per_unit=budgetted_accessory.cost_per_unit
    return {
        'consumption':consumption,
        'unit': budgetted_accessory.converted_unit,
        'wastage': wastage,
        'required': consumption+wastage,
        'garment_qty':garment_qty,
        'cost_per_unit':cost_per_unit
    }



# def consolidated_budget_test_cost_function(request, budget_id):


def consolidated_budget_accessories_function(request,budget_id): #not a view, view suporting function
    
        
    accessory_budget_list = []
    
    if request.method =='POST' and 'acc_submit' in request.POST:
    
        for key in request.POST.keys():
            
            if 'accessory' in key:
                accessory_budget_list = request.POST.getlist(key)
                
                if accessory_budget_list[2]:           
                    accessory_id = accessory_budget_list[0].split('-')[0]
                    unit_id = accessory_budget_list[0].split('-')[1]
                    del accessory_budget_list[0]
                 
                    accessory_budget_list = [accessory_id, unit_id]+accessory_budget_list
                    
                    return_value =accessory_models.ConsolidatedAccessoryBudgets.objects.create(
                        base_accessory_id = accessory_budget_list[0],
                        converted_unit_id = accessory_budget_list[1],
                        booking_quantity = accessory_budget_list[2],
                        cost_per_unit = accessory_budget_list[3],
                        supplier_id = accessory_budget_list[4],                
                        supplier_type = accessory_budget_list[5]                 
                    )

                    merged_accessory = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory__id = accessory_budget_list[0])

                    for item in merged_accessory:
                        accessory_budget = accessory_models.AccessoryBudgets.objects.get(id = item.consolidated_accessories.id)
                        accessory_budget.negotiated_price = accessory_budget_list[3]
                        accessory_budget.save()     



    consolidated_accessories_objects = accessory_models.ConsolidatedBaseAccessories.objects.filter(base_accessory__budget_name__id = budget_id, consolidated_budget_base_accessories__isnull=True)
    accessory_list = []
    supplier = supplier_models.Suppliers.objects.filter(supplier_type = 'accessories')|supplier_models.Suppliers.objects.filter(supplier_type = 'all')

    for accessory in consolidated_accessories_objects:
        accessory_info = {}
        accessory_info = required_qty_info(accessory)
        accessory_info['consumption_info'] = accessory_info['consumption']
        accessory_info['base_unit_info'] = base_unit_info(accessory)
        accessory_info['gmt_qty_info'] = gmt_qty_info(accessory)
        accessory_info['casting_unit_info'] = casting_unit_info(accessory)
        accessory_info['wastage_info'] = accessory_info['wastage']
        accessory_info['required_qty_info'] = accessory_info['required']
        # accessory_info['toatl_cost'] = accessory_info['required']*gmt_qty_info(accessory)
        accessory_info['supplier'] = supplier
        accessory_list.append([accessory, accessory_info])                     
    # accessory_models.Accesories.objects.all().update(category='General Type')
    consolidated_budgeted_accessories = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id = budget_id)
    # consolidated_budgeted_accessories = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id = budget_id)
    accessories_budget_info_list = []

    for accessory in consolidated_budgeted_accessories:
        accessory_budget_info_dict = {}
        accessory_budget_info_dict['info'] = accessory_budget_info(accessory)
        accessories_budget_info_list.append([accessory, accessory_budget_info_dict])

    # consolidated_budgeted_accessories_thread = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id = budget_id,base_accessory__base_accessory__item__category='Thread Type')
    consolidated_budgeted_accessories_thread = []   #No need of this
    accessories_thread_budget_info_list = []

    for accessory in consolidated_budgeted_accessories_thread:
        accessory_thread_budget_info_dict = {}
        accessory_thread_budget_info_dict['info'] = accessory_budget_info(accessory)
        accessories_thread_budget_info_list.append([accessory, accessory_thread_budget_info_dict])
                    
    return ({
        "consolidated_budgeted_accessories" : accessories_budget_info_list,
        "consolidated_budgeted_accessories_thread" : accessories_thread_budget_info_list,
        "consolidated_accessories":accessory_list
    })

def consolidated_budget_details_accessories_function(request,budget_id): #not a view, view suporting function
    
        
    accessory_budget_list = []
    
    if request.method =='POST':
    
        for key in request.POST.keys():
            
            if 'accessory' in key:
                accessory_budget_list = request.POST.getlist(key)
                
                if accessory_budget_list[2]:           
                    accessory_id = accessory_budget_list[0].split('-')[0]
                    unit_id = accessory_budget_list[0].split('-')[1]
                    del accessory_budget_list[0]
                 
                    accessory_budget_list = [accessory_id, unit_id]+accessory_budget_list
                    
                    return_value =accessory_models.ConsolidatedAccessoryBudgets.objects.create(
                        base_accessory_id = accessory_budget_list[0],
                        converted_unit_id = accessory_budget_list[1],
                        booking_quantity = accessory_budget_list[2],
                        cost_per_unit = accessory_budget_list[3],
                        supplier_id = accessory_budget_list[4]                 
                    )

                    merged_accessory = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory__id = accessory_budget_list[0])

                    for item in merged_accessory:
                        accessory_budget = accessory_models.AccessoryBudgets.objects.get(id = item.consolidated_accessories.id)
                        accessory_budget.negotiated_price = accessory_budget_list[3]
                        accessory_budget.save()     



    consolidated_accessories_objects = accessory_models.ConsolidatedBaseAccessories.objects.filter(base_accessory__budget_name__id = budget_id, consolidated_budget_base_accessories__isnull=True)
    accessory_list = []
    supplier = supplier_models.Suppliers.objects.filter(supplier_type = 'accessories')|supplier_models.Suppliers.objects.filter(supplier_type = 'all')

    for accessory in consolidated_accessories_objects:
        accessory_info = {}
        accessory_info = required_qty_info(accessory)
        accessory_info['consumption_info'] = accessory_info['consumption']
        accessory_info['base_unit_info'] = base_unit_info(accessory)
        accessory_info['gmt_qty_info'] = gmt_qty_info(accessory)
        accessory_info['casting_unit_info'] = casting_unit_info(accessory)
        accessory_info['wastage_info'] = accessory_info['wastage']
        accessory_info['required_qty_info'] = accessory_info['required']
        # accessory_info['toatl_cost'] = accessory_info['required']*gmt_qty_info(accessory)
        accessory_info['supplier'] = supplier
        accessory_list.append([accessory, accessory_info])                     

    consolidated_budgeted_accessories = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id = budget_id).order_by('supplier')
    accessories_budget_info_list = []
    accessory_budget_cost_total=0
    for accessory in consolidated_budgeted_accessories:
        accessory_budget_cost=0
        accessory_budget_info_dict = {}
        accessory_budget_info_dict['info'] = accessory_budget_info(accessory)
        accessories_budget_info_list.append([accessory, accessory_budget_info_dict])
        
        accessory_budget_cost+=accessory.total_cost       
        accessory_budget_cost_total+= accessory_budget_cost
    print('accessories_budget_info_list',accessories_budget_info_list)
    return ({
        "consolidated_budgeted_accessories" : accessories_budget_info_list,
        "consolidated_accessories":accessory_list,
        'accessory_budget_cost_total':accessory_budget_cost_total,
    })


def fabric_info(base_fabric):
    fabric_list = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric = base_fabric)
    consumption = 0
    gmt_qty = 0
    wastage = 0
    casting_unit = fabric_unit_models.FabricUnits.objects.all()
    base_unit = fabric_unit_models.FabricUnits.objects.get(is_base_unit=True)
 
    for item in fabric_list:
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=base_fabric.base_fabric.budget_name.id,purchase_order__style__id=item.consolidated_fabric.fabric.style.id)
        for lot in budget_lot:
            temp = lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum']  
            if temp is None:
                temp = 0

            gmt_qty += temp
    
    for item in fabric_list:
        #gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_fabric.fabric.style).aggregate(Sum('quantity'))['quantity__sum']    
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=base_fabric.base_fabric.budget_name.id,purchase_order__style__id=item.consolidated_fabric.fabric.style.id)
        for lot in budget_lot:
            gmt_qty_con = lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum'] 
            if  gmt_qty_con is None:
                gmt_qty_con=0
            from_unit = item.consolidated_fabric.fabric.fabric.unit
            wastage += global_function.fabric_unit_conversion((item.consolidated_fabric.negotiated_consumption*(item.consolidated_fabric.negotiated_wastage/100))*gmt_qty_con,from_unit,base_unit)
            consumption += global_function.fabric_unit_conversion(item.consolidated_fabric.negotiated_consumption*gmt_qty_con,from_unit,base_unit)

     

    return {
        'consumption':consumption,
        'base_unit':base_unit,
        'gmt_qty':gmt_qty,
        'casting_unit':casting_unit,
        'wastage':wastage,
        'required_qty':consumption+wastage
    }

def fabric_budget_info(fabric_budget):
    fabric_base_info = fabric_info(fabric_budget.base_fabric)
    consumption = global_function.fabric_unit_conversion(fabric_base_info['consumption'], fabric_base_info['base_unit'], fabric_budget.converted_unit)
    wastage = global_function.fabric_unit_conversion(fabric_base_info['wastage'], fabric_base_info['base_unit'], fabric_budget.converted_unit)
    total_price = fabric_budget.cost_per_unit*fabric_budget.booking_quantity
    
    return {
        'consumption':consumption,
        'base_unit': fabric_unit_models.FabricUnits.objects.get(is_base_unit=True),
        'wastage': wastage,
        'required': consumption+wastage,
        'total_price':total_price,
        'fabric_base_info' : fabric_base_info
    }

def consolidated_budget_fabric_function(request,budget_id): #not a view, view suporting function
    

    fabric_budget_list = []
    if request.method =='POST' and 'fab_submit' in request.POST:
        print("Request POST",request.POST)
        
        for key in request.POST.keys():

            if 'fabric' in key:
                fabric_budget_list = request.POST.getlist(key)
             
                
               

                if fabric_budget_list[2]:           
                    fabric_id = fabric_budget_list[0].split('-')[0]
                    unit_id = fabric_budget_list[0].split('-')[1]
                    del fabric_budget_list[0]                 
                    fabric_budget_list = [fabric_id, unit_id]+fabric_budget_list
                    print("Fabr Budget List", fabric_budget_list)

                    return_value =fabric_models.ConsolidatedFabricBudgets.objects.create(
                        base_fabric_id = fabric_budget_list[0],
                        converted_unit_id = fabric_budget_list[1],
                     
                        booking_quantity = fabric_budget_list[2],
                        cost_per_unit = fabric_budget_list[3],
                        supplier_id = fabric_budget_list[4], 
                        supplier_type=fabric_budget_list[5]                      
                    )

                    print("return value", return_value.converted_unit)

                    merged_fabric = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric__id = fabric_budget_list[0])

                    for item in merged_fabric:
                        fabric_budget = fabric_models.FabricBudgets.objects.get(id = item.consolidated_fabric.id)
                        fabric_budget.neotiated_price = fabric_budget_list[3]
                        fabric_budget.save()  

    consolidated_fabrics_objects = fabric_models.ConsolidatedBaseFabrics.objects.filter(base_fabric__budget_name__id = budget_id, consolidated_budget_base_fabric__isnull=True)
    consolidated_fabrics_list = []
    supplier = supplier_models.Suppliers.objects.filter(supplier_type='fabrics')|supplier_models.Suppliers.objects.filter(supplier_type='all')
    for fabric in consolidated_fabrics_objects:
        consolidated_fabrics_list.append([fabric, fabric_info(fabric), supplier])                    
    consolidated_budgeted_fabrics = fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id = budget_id).order_by('base_fabric__base_fabric__fabric__fabric__fabric_application_model')
    consolidated_fabrics_budget_list = []
    for item in consolidated_budgeted_fabrics:
        fabric_budget_info_dict = {}
        fabric_budget_info_dict['info'] = fabric_budget_info(item)
        consolidated_fabrics_budget_list.append([item, fabric_budget_info_dict])
 

    return ({
        "consolidated_budgeted_fabrics":consolidated_fabrics_budget_list,
        "consolidated_fabrics":consolidated_fabrics_list
    })

def consolidated_details_budget_fabric_function(request,budget_id): #not a view, view suporting function
    

    fabric_budget_list = []
    if request.method =='POST' and 'fab_submit' in request.POST:
        
        for key in request.POST.keys():

            if 'fabric_submit' in key:
                
                fabric_budget_list = request.POST.getlist(key)
               
        

                if fabric_budget_list[2]:           
                    fabric_id = fabric_budget_list[0].split('-')[0]
                    unit_id = fabric_budget_list[0].split('-')[1]
                    del fabric_budget_list[0]                 
                    fabric_budget_list = [fabric_id, unit_id]+fabric_budget_list

                    return_value =fabric_models.ConsolidatedFabricBudgets.objects.create(
                        base_fabric_id = fabric_budget_list[0],
                        converted_unit_id = fabric_budget_list[1],
                        booking_quantity = fabric_budget_list[2],
                        cost_per_unit = fabric_budget_list[3],
                        supplier_id = fabric_budget_list[4],                       
                    )

                    merged_fabric = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric__id = fabric_budget_list[0])

                    for item in merged_fabric:
                        fabric_budget = fabric_models.FabricBudgets.objects.get(id = item.consolidated_fabric.id)
                        fabric_budget.neotiated_price = fabric_budget_list[3]
                        fabric_budget.save()  

    consolidated_fabrics_objects = fabric_models.ConsolidatedBaseFabrics.objects.filter(base_fabric__budget_name__id = budget_id, consolidated_budget_base_fabric__isnull=True).order_by('base_fabric__supplier')
    consolidated_fabrics_list = []
    supplier = supplier_models.Suppliers.objects.filter(supplier_type='fabrics')|supplier_models.Suppliers.objects.filter(supplier_type='all')
    print('supplier',supplier)
    for fabric in consolidated_fabrics_objects:
        consolidated_fabrics_list.append([fabric, fabric_info(fabric), supplier])                    
    consolidated_budgeted_fabrics = fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id = budget_id)
    consolidated_fabrics_budget_list = []
    fabric_budget_cos_total=0
    for item in consolidated_budgeted_fabrics:
        fabric_budget_total=0
        fabric_budget_info_dict = {}
        fabric_budget_info_dict['info'] = fabric_budget_info(item)
        consolidated_fabrics_budget_list.append([item, fabric_budget_info_dict])
        fabric_budget_total+=item.total_cost
        fabric_budget_cos_total+=fabric_budget_total
    # print('total_fabric_budget_cost',total_fabric_budget_cost)
                    
    return ({
        "consolidated_budgeted_fabrics":consolidated_fabrics_budget_list,
        "consolidated_fabrics":consolidated_fabrics_list,
        'fabric_budget_cos_total':fabric_budget_cos_total,
    })
def consolidated_budget_wash_function(request, budget_id):    
    consolidated_wash = wash_models.ConsolidatedBaseWashes.objects.filter(budget__id = budget_id,budget_consolidated_base_wash__isnull=True)
    
    if request.method =="POST" and 'was_submit' in request.POST:
        print("REQUEST POST", request.POST.keys())
       
        for key in request.POST.keys():

            if 'wash[' in key:
                print("KEY", key)
                wash_budget_cost_list = request.POST.getlist(key)                
                test_imply_list = wash_budget_cost_list[2:]

                if  wash_budget_cost_list[1] == '' and  wash_budget_cost_list[2] == '':
                     messages.error(request, "Process Details and plant  is mandatory")
                     break
                
                for item in test_imply_list:
                    flag = 0

                    if item !='':
                        flag =1
                        break

                if flag==1:              
                    
                    wash_models.ConsolidatedWashBudgets.objects.create(
                        consolidated_base_wash_id = wash_budget_cost_list[0] if wash_budget_cost_list[0] != '' else None,
                        process_details = wash_budget_cost_list[1] if wash_budget_cost_list[1] != '' else None,
                        plant_id =  wash_budget_cost_list[2]  if wash_budget_cost_list[2] != '' else None,
                        plant_type =  wash_budget_cost_list[3]  if wash_budget_cost_list[3] != '' else None,
                        process_cost= wash_budget_cost_list[4]  if wash_budget_cost_list[4] != '' else 0,
                        d_crinkle = wash_budget_cost_list[5]  if wash_budget_cost_list[5] != '' else 0,
                        whisker =  wash_budget_cost_list[6]  if wash_budget_cost_list[6] != '' else 0,
                        tagging= wash_budget_cost_list[7]  if wash_budget_cost_list[7] != '' else 0,
                        destroy= wash_budget_cost_list[8]  if wash_budget_cost_list[8] != '' else 0,
                        over_dye= wash_budget_cost_list[9]  if wash_budget_cost_list[9] != '' else 0,
                        sand_blasting= wash_budget_cost_list[10]  if wash_budget_cost_list[10] != '' else 0,
                        pp_spray= wash_budget_cost_list[11]  if wash_budget_cost_list[11] != '' else 0,                            
                        other= wash_budget_cost_list[12]  if wash_budget_cost_list[12] != '' else 0 
                    )

    consolidated_budgeted_wash = wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_id)

    return {
        'consolidated_wash':consolidated_wash,
        'consolidated_budgeted_wash':consolidated_budgeted_wash,
    }

def consolidated_budget_cm_function(request, budget_id):    
    consolidated_cm = cm_models.ConsolidatedBaseCMs.objects.filter(
        budget__id=budget_id, consolidated_base_cm_budget__isnull=True
    )
    print('consolidated_cm:', consolidated_cm)

    if request.method == "POST" and 'cm_submit' in request.POST:
        for key in request.POST.keys():
            if 'cm[' in key:
                cm_budget_cost_list = request.POST.getlist(key)
                if cm_budget_cost_list[7] != '':  # Check if 'others' is not empty

                    # Avoid duplicates: Check if this data already exists
                    existing_budget = cm_models.ConsolidatedCMBudgets.objects.filter(
                        consolidated_base_cm_id=cm_budget_cost_list[0] if cm_budget_cost_list[0] != '' else None,
                        smv=cm_budget_cost_list[1] if cm_budget_cost_list[1] != '' else 0,
                        efficiency=cm_budget_cost_list[2] if cm_budget_cost_list[2] != '' else 0,
                        number_of_machine=cm_budget_cost_list[3] if cm_budget_cost_list[3] != '' else 0,
                        man_power=cm_budget_cost_list[4] if cm_budget_cost_list[4] != '' else 0,
                        target_production_per_minute=cm_budget_cost_list[5] if cm_budget_cost_list[5] != '' else 0,
                        machine_cost_per_minute=cm_budget_cost_list[6] if cm_budget_cost_list[6] != '' else 0,
                        others=cm_budget_cost_list[7] if cm_budget_cost_list[7] != '' else 0,
                    ).exists()

                    if not existing_budget:  # Only save if the record doesn't exist
                        cm_models.ConsolidatedCMBudgets.objects.create(
                            consolidated_base_cm_id=cm_budget_cost_list[0] if cm_budget_cost_list[0] != '' else None,
                            smv=cm_budget_cost_list[1] if cm_budget_cost_list[1] != '' else 0,
                            efficiency=cm_budget_cost_list[2] if cm_budget_cost_list[2] != '' else 0,
                            number_of_machine=cm_budget_cost_list[3] if cm_budget_cost_list[3] != '' else 0,
                            man_power=cm_budget_cost_list[4] if cm_budget_cost_list[4] != '' else 0,
                            target_production_per_minute=cm_budget_cost_list[5] if cm_budget_cost_list[5] != '' else 0,
                            machine_cost_per_minute=cm_budget_cost_list[6] if cm_budget_cost_list[6] != '' else 0,
                            others=cm_budget_cost_list[7] if cm_budget_cost_list[7] != '' else 0,
                        )

    consolidated_budgeted_cm = cm_models.ConsolidatedCMBudgets.objects.filter(
        consolidated_base_cm__budget__id=budget_id
    )

    return {
        'consolidated_cm': consolidated_cm,
        'consolidated_budgeted_cm': consolidated_budgeted_cm,
    }

# def consolidated_budget_cm_function(request, budget_id):    
#     consolidated_cm = cm_models.ConsolidatedBaseCMs.objects.filter(budget__id = budget_id,consolidated_base_cm_budget__isnull = True)
#     print('consolidated_cm ',consolidated_cm )
#     if request.method =="POST" and 'cm_submit' in request.POST:
      
#         for key in request.POST.keys():
            
#             if 'cm[' in key:
#                 cm_budget_cost_list = request.POST.getlist(key)
#                 if cm_budget_cost_list[7] != '' :
                    
#                     cm_models.ConsolidatedCMBudgets.objects.create(
#                         consolidated_base_cm_id = cm_budget_cost_list[0] if cm_budget_cost_list[0] != '' else None,
#                         smv = cm_budget_cost_list[1] if cm_budget_cost_list[1] != '' else 0,
#                         efficiency =  cm_budget_cost_list[2]  if cm_budget_cost_list[2] != '' else 0,
#                         number_of_machine= cm_budget_cost_list[3]  if cm_budget_cost_list[3] != '' else 0,
#                         man_power = cm_budget_cost_list[4]  if cm_budget_cost_list[4] != '' else 0,
#                         target_production_per_minute =  cm_budget_cost_list[5]  if cm_budget_cost_list[5] != '' else 0,
#                         machine_cost_per_minute= cm_budget_cost_list[6]  if cm_budget_cost_list[6] != '' else 0,
#                         others= cm_budget_cost_list[7]  if cm_budget_cost_list[7] != '' else 0,
#                         )
    
#     consolidated_budgeted_cm = cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm__budget__id=budget_id)

#     return {
#         'consolidated_cm':consolidated_cm,
#         'consolidated_budgeted_cm':consolidated_budgeted_cm,
#     }

def ajax_fabric_unit_conversion(request):
    fabric_id = int(request.GET.get('fabric_id'))
    unit_id = int(request.GET.get('unit_id'))
    consumption = float(request.GET.get('consumption'))
    wastage = float(request.GET.get('wastage'))
    required = float(request.GET.get('required'))    
    fabric_object = fabric_models.ConsolidatedBaseFabrics.objects.get(id=fabric_id)
    base_unit = fabric_object.fabric_info['base_unit']
    to_unit = fabric_unit_models.FabricUnits.objects.get(id=unit_id)
    converted_consumption = fabric_unit_models. FabricUnitConversion.objects.get(from_unit = base_unit, to_unit = to_unit).measurement * consumption    
    converted_wastage = fabric_unit_models. FabricUnitConversion.objects.get(from_unit = base_unit, to_unit = to_unit).measurement * wastage
    converted_required = converted_wastage + converted_consumption 
    return JsonResponse({'converted_consumption':converted_consumption,'to_unit':to_unit.name, 'converted_wastage':converted_wastage, "converted_required": converted_required})

def ajax_fabric_modal_info_load(request):    
    fabric_id = int(request.GET.get('fabric_id'))    
    budgeted_fabric = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric__id= fabric_id)

    context={
        'budgeted_fabric':budgeted_fabric
    }

    return render(request, 'merchant_app/budget/consolidated/ajax_fabric_modal_info.html',context )

def ajax_accessory_unit_conversion(request):
    accessory_id = int(request.GET.get('accessory_id'))
    unit_id = int(request.GET.get('unit_id'))
    consumption = float(request.GET.get('consumption'))
    
    wastage = float(request.GET.get('wastage'))
    required = float(request.GET.get('required'))    
    accessory_object = accessory_models.ConsolidatedBaseAccessories.objects.get(id=accessory_id)
    base_unit = accessory_object.accessory_base_unit
    to_unit = accessory_unit_models.AccessoryUnits.objects.get(id=unit_id)
    converted_consumption = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit = base_unit, to_unit = to_unit).co_efficient_multiply_factor * consumption    
    converted_wastage = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit = base_unit, to_unit = to_unit).co_efficient_multiply_factor * wastage
    converted_required = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit = base_unit, to_unit = to_unit).co_efficient_multiply_factor * required
    return JsonResponse({'converted_consumption':converted_consumption,'to_unit':to_unit.name.name, 'converted_wastage':converted_wastage, "converted_required": converted_required})

def ajax_fabric_consumption_modal_info_load(request):
    fabric_id = int(request.GET.get('fabric_id'))    
    fabric_list = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric__id = fabric_id)
    consumption = 0
    gmt_qty = 0
    wastage = 0
    casting_unit = fabric_unit_models.FabricUnits.objects.all()
    base_unit = fabric_unit_models.FabricUnits.objects.get(is_base_unit=True)

    for item in fabric_list:
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=item.consolidated_fabric.budget_name.id,purchase_order__style__id=item.consolidated_fabric.fabric.style.id)
        for lot in budget_lot:
            gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum']  
    fabric_consumption_list = []
    
    for item in fabric_list:
        style = item.consolidated_fabric.fabric.style
        #gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__style=style).aggregate(Sum('quantity'))['quantity__sum']     
        
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=item.consolidated_fabric.budget_name.id,purchase_order__style__id=item.consolidated_fabric.fabric.style.id)
        for lot in budget_lot:
            gmt_qty_con = lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum']
        
     
            from_unit = item.consolidated_fabric.fabric.fabric.unit
            wastage += global_function.fabric_unit_conversion((item.consolidated_fabric.negotiated_consumption*(1+item.consolidated_fabric.negotiated_wastage/100))*gmt_qty,from_unit,base_unit)
            consumption += global_function.fabric_unit_conversion(item.consolidated_fabric.negotiated_consumption*gmt_qty,from_unit,base_unit)
            fabric_consumption_list.append([item,style,gmt_qty_con,item.consolidated_fabric.negotiated_consumption,from_unit.name,consumption,base_unit.name])

    context={
        'fabric_consumption_list':fabric_consumption_list
    }

    return render(request, 'merchant_app/budget/consolidated/ajax_fabric_cnsumption_modal_info.html',context )

def ajax_accessories_modal_info_load(request):
    accessories_id = int(request.GET.get('accessory_id'))    
    budgeted_accessories = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory__id= accessories_id)

    context={
        'budgeted_accessories':budgeted_accessories
    }

    return render(request, 'merchant_app/budget/consolidated/ajax_accessory.html',context )

def ajax_accessories_consumption_modal_info_load(request):
    base_accessory = int(request.GET.get('accessory_id'))
    accessory_list = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base_accessory)
    print('accessory_list',len(accessory_list))

    accessory_consumption_list = []
    for item in accessory_list:
        consumption = 0
        gmt_qty = 0
        wastage = 0
        style = item.consolidated_accessories.accessory.style
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=item.consolidated_base_accessory.base_accessory.budget_name.id,purchase_order__style__id=item.consolidated_accessories.accessory.style.id)
        for lot in budget_lot:
            gmt_qty+= lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum']
            from_unit = item.consolidated_accessories.accessory.accessory.unit        
            to_unit = item.consolidated_accessories.item.unit_type.base_unit
            acc_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = item.consolidated_accessories.item.unit_type.id)
            wastage += global_function.accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(item.consolidated_accessories.negotiated_wastage/100)*gmt_qty),from_unit,to_unit,acc_type)
            consumption = global_function.accessory_unit_converion(item.consolidated_accessories.negotiated_consumption,from_unit,to_unit,acc_type)
        accessory_consumption_list.append([item,style,gmt_qty,item.consolidated_accessories.negotiated_consumption*gmt_qty,from_unit.name,consumption,to_unit.name])

    # for item in accessory_list:
    #     style = item.consolidated_accessories.accessory.style
    #     gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=style).aggregate(Sum('quantity'))['quantity__sum']
    #     from_unit = item.consolidated_accessories.accessory.accessory.unit            
    #     to_unit = item.consolidated_accessories.item.unit_type.base_unit
    #     wastage += global_function.accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(item.consolidated_accessories.negotiated_wastage/100))*gmt_qty,from_unit,to_unit)
    #     consumption += global_function.accessory_unit_converion(item.consolidated_accessories.negotiated_consumption*gmt_qty,from_unit,to_unit)
        
    
    context={
        'accessory_consumption_list':accessory_consumption_list
    }

    return render(request,'merchant_app/budget/consolidated/ajax_accessory_cnsumption_modal_info.html',context)



def accessory_dependency_check(budget_id):
    #Base Unit Check
    #Other Unit To base Unit
    accessory_list = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory__base_accessory__budget_name__id=budget_id)
    error_list = []
    
    for item in accessory_list:
        
       
        try: 
            from_unit=None
    
            to_unit = None
        
            coefficient = None   
            base_unit =None
            from_unit = item.consolidated_accessories.accessory.accessory.unit        
            to_unit =base_unit= item.consolidated_accessories.item.unit_type.base_unit
            
            coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=from_unit,to_unit=to_unit).co_efficient_multiply_factor
        except:
          

            error_list.append([item,from_unit,to_unit,coefficient])

        #Base to Other Unit
        if base_unit:
            accessory_units = accessory_unit_models.AccessoryUnits.objects.filter(type = item.consolidated_accessories.accessory.accessory.accesory.unit_type)
            for unit in accessory_units:
                coefficient = None
                try:
                    coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=base_unit,to_unit=unit).co_efficient_multiply_factor
                except:
                    error_list.append(['Base To Other. Item : {}'.format(item.consolidated_accessories.accessory.accessory.accesory),from_unit,to_unit,coefficient])




            

    return error_list
                


def fabric_dependency_check(budget_id):
    
    #from Other Unit To Base Unit
    fabric_list = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric__base_fabric__budget_name__id = budget_id)

    base_unit = None
    
    error_list =[]
    try:
    
        base_unit = fabric_unit_models.FabricUnits.objects.get(is_base_unit=True)
    except:       
        error_list.append(['No ITEM', "No From Unit", "Error in Base", "No Coefficient","Base Problem"])
        return error_list  
    
    for item in fabric_list:
        from_unit=None
        coefficient = None
        try:
        
            from_unit = item.consolidated_fabric.fabric.fabric.unit
            coefficient = fabric_unit_models.FabricUnitConversion.objects.get(from_unit=from_unit,to_unit=base_unit).measurement
        except:
           
            error_list.append([item,from_unit,base_unit,coefficient])

    
    if base_unit:
        fabric_units = fabric_unit_models.FabricUnits.objects.all()
        for unit in fabric_units:
            coefficient=None
            try:
                coefficient = fabric_unit_models.FabricUnitConversion.objects.get(from_unit=base_unit,to_unit=unit)
            except:
                error_list.append(['Base Unit to Other Unit',base_unit,unit,coefficient])




    
    return error_list


   
@login_required
def budget_dependancy_check(request,budget_id):
    accessory_error_list = accessory_dependency_check(budget_id)
    fabric_error_list = fabric_dependency_check(budget_id)
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    if len(accessory_error_list)>0 or len(fabric_error_list)>0 :
        context = {
        'accessory_error_list':accessory_error_list,
        'fabric_error_list':fabric_error_list,
        'budget':budget,
        'budget_style':budget_style 
        }
        return render(request, 'merchant_app/budget/error_checklist.html',context)





@login_required

def consolidated_budget(request,budget_id):
   

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')

    scrollID = False 
    if request.method =='POST' and 'acc_submit' in request.POST:
        scrollID = '#accessoryScroll'
    elif request.method =='POST' and 'fab_submit' in request.POST:
        scrollID = '#fabricScroll'
    elif request.method =="POST" and 'was_submit' in request.POST:
        scrollID='#washScroll'
    elif request.method =="POST" and 'cm_submit' in request.POST:
        scrollID='#cmScroll'
    elif request.method =="POST" and 'commercial_submit' in request.POST:
        scrollID = '#commercialScroll'
    elif request.method =="POST" and 'embroidery_submit' in request.POST:
        scrollID = '#embroideryScroll'

    elif request.method =="POST" and 'print_submit' in request.POST:
        scrollID = '#printScroll'
    elif request.method =="POST" and "test_submit" in request.POST:
        scrollID = '#testScroll'

    

    

    

        


    #check Dependencies:
    #Accessory
    
    
        
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_budget_accessories_function_return = consolidated_budget_accessories_function(request, budget_id)
    consolidated_accessories= consolidated_budget_accessories_function_return['consolidated_accessories']
    consolidated_budgeted_accessories=consolidated_budget_accessories_function_return['consolidated_budgeted_accessories']
    consolidated_budget_fabric_function_return = consolidated_budget_fabric_function(request, budget_id)
    consolidated_fabrics= consolidated_budget_fabric_function_return['consolidated_fabrics']
    consolidated_budgeted_fabrics=consolidated_budget_fabric_function_return['consolidated_budgeted_fabrics']
    consolidated_wash_function_return = consolidated_budget_wash_function(request, budget_id)
    consolidated_wash = consolidated_wash_function_return['consolidated_wash']
    consolidated_budgeted_wash =consolidated_wash_function_return['consolidated_budgeted_wash']
    consolidated_cm_return = consolidated_budget_cm_function(request,budget_id)
    consolidated_cm= consolidated_cm_return['consolidated_cm']    
    consolidated_budgeted_cm = consolidated_cm_return['consolidated_budgeted_cm']  
        

    # consolidated_cm_return = consolidated_budget_cm_function(request,budget_id)
    # consolidated_cm= consolidated_cm_return['consolidated_cm']    
    # consolidated_budgeted_cm = consolidated_cm_return['consolidated_budgeted_cm']  

    #Commercial
    consolidated_commercial_function_return = consolidated_budget_commercial_function(request, budget_id)
    consolidated_commercial = consolidated_commercial_function_return['consolidated_commercial']
    consolidated_budgeted_commercial =consolidated_commercial_function_return['consolidated_budgeted_commercial']
    consolidated_embroidery_function_return = consolidated_budget_embroidery_function(request, budget_id)
    consolidated_embroidery = consolidated_embroidery_function_return['consolidated_embroidery']
    consolidated_budgeted_embroidery =consolidated_embroidery_function_return['consolidated_budgeted_embroidery']
    
    consolidated_print_function_return = consolidated_budget_print_function(request, budget_id)
    consolidated_print = consolidated_print_function_return['consolidated_print']
    consolidated_budgeted_print =consolidated_print_function_return['consolidated_budgeted_print']

    consolidated_test_function_return = consolidated_budget_test_function(request, budget_id)
    consolidated_test = consolidated_test_function_return['consolidated_test']
    print("Consolidated Test", consolidated_test)
    consolidated_budgeted_test =consolidated_test_function_return['consolidated_budgeted_test']
    context={
        'budget_style' : budget_style,
        'budget':budget,
        'id':budget_id,
        'budget_object':budget,
        "consolidated_accessories":consolidated_accessories,
        'consolidated_budgeted_accessories': consolidated_budgeted_accessories,
        'consolidated_fabric':consolidated_fabrics,
        'consolidated_budgeted_fabrics':consolidated_budgeted_fabrics,
        "consolidated_wash":consolidated_wash,
        "consolidated_budgeted_wash":consolidated_budgeted_wash,
        "consolidated_cm":consolidated_cm,
        "consolidated_budgeted_cm":consolidated_budgeted_cm,
        "consolidated_budgeted_cm":consolidated_budgeted_cm,
        "consolidated_commercial":consolidated_commercial,
        "consolidated_budgeted_commercial":consolidated_budgeted_commercial,
        "consolidated_embroidery":consolidated_embroidery,
        "consolidated_budgeted_embroidery":consolidated_budgeted_embroidery,
        "consolidated_print":consolidated_print,
        "consolidated_budgeted_print":consolidated_budgeted_print,
        "consolidated_test":consolidated_test,
        "consolidated_budgeted_test":consolidated_budgeted_test,
        'scrollID':scrollID

    }
    
    return render(request,'merchant_app/budget/consolidated/index.html',context)


@login_required

def consolidated_budget_report(request,budget_id):
    if request.user.is_superuser == True:        
        
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        # teams = merchant_team_models.MerchantTeams.objects.filter(user = request.user).values_list('team', flat= True)


        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        # style_list = style_models.Styles.objects.get(id=id, team__id__in=list(teams))

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    if request.user.account_user_type == True:
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        user_obj=None
    if user_obj: 
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_budget_accessories_function_return = consolidated_budget_accessories_function(request, budget_id)
    consolidated_accessories= consolidated_budget_accessories_function_return['consolidated_accessories']
    consolidated_budgeted_accessories=consolidated_budget_accessories_function_return['consolidated_budgeted_accessories']
    consolidated_budgeted_accessories_thread=consolidated_budget_accessories_function_return['consolidated_budgeted_accessories_thread']
    consolidated_budget_fabric_function_return = consolidated_budget_fabric_function(request, budget_id)
    consolidated_fabrics= consolidated_budget_fabric_function_return['consolidated_fabrics']
    consolidated_budgeted_fabrics=consolidated_budget_fabric_function_return['consolidated_budgeted_fabrics']
    consolidated_wash_function_return = consolidated_budget_wash_function(request, budget_id)
    consolidated_wash = consolidated_wash_function_return['consolidated_wash']
    consolidated_budgeted_wash =consolidated_wash_function_return['consolidated_budgeted_wash']
    consolidated_cm_return = consolidated_budget_cm_function(request,budget_id)
    consolidated_cm= consolidated_cm_return['consolidated_cm']    
    consolidated_budgeted_cm = consolidated_cm_return['consolidated_budgeted_cm']  
        
    #Commercial
    consolidated_commercial_function_return = consolidated_budget_commercial_function(request, budget_id)
    consolidated_commercial = consolidated_commercial_function_return['consolidated_commercial']
    consolidated_budgeted_commercial =consolidated_commercial_function_return['consolidated_budgeted_commercial']
    consolidated_embroidery_function_return = consolidated_budget_embroidery_function(request, budget_id)
    consolidated_embroidery = consolidated_embroidery_function_return['consolidated_embroidery']
    consolidated_budgeted_embroidery =consolidated_embroidery_function_return['consolidated_budgeted_embroidery']
    
    consolidated_print_function_return = consolidated_budget_print_function(request, budget_id)
    consolidated_print = consolidated_print_function_return['consolidated_print']
    consolidated_budgeted_print =consolidated_print_function_return['consolidated_budgeted_print']
    style_wise_budget=global_function.style_wise_budget_cost_list(budget_id)

    print('style_wise_budget',style_wise_budget)
    # fabric_description = {
    #     'total_fabric_budget_cost': total_fabric_budget_cost, 
    #     'total_accessory_budget_cost':  total_accessory_budget_cost, 
    #     'all_budget_cost':all_budget_cost,
    #     'total_wash_budget_cost':total_wash_budget_cost,
    #     'total_embroidery_budget_cost':total_embroidery_budget_cost,
    #     'toatl_cm_budget_cost':grand_total_cm_budget_cost,
    #     'total_print_budget_cost':total_print_budget_cost,
    #     'grand_total_commercial_budget_cost':grand_total_commercial_budget_cost,
    #     'total_commercial_budget_cost':total_commercial_budget_cost,
    #     'total_courier_budget_cost':total_courier_budget_cost,
    #     'total_profit_margin_budget_cost':total_profit_margin_budget_cost,
    #     'total_agent_commision1_budget_cost':total_agent_commision1_budget_cost,
    #     'total_agent_commision2_budget_cost':total_agent_commision2_budget_cost,
    #     'total_fob_budget_cost':total_fob_budget_cost,
    #     'total_cif_budget_cost':total_cif_budget_cost,
    #     'total_cnf_budget_cost':total_cnf_budget_cost,
    #     'total_duty_budget_cost':total_duty_budget_cost,
    #     'total_landed_cost_budget_cost':total_landed_cost_budget_cost,
    #     'total_freight_budget_cost':total_freight_budget_cost,
    #     'total_insurance_budget_cost':total_insurance_budget_cost
    #     }
    context={
        'budget_style' : budget_style,
        'budget':budget_id,
        'budget_info':budget,
        "consolidated_accessories":consolidated_accessories,
        'consolidated_budgeted_accessories': consolidated_budgeted_accessories,
        'consolidated_budgeted_accessories_thread': consolidated_budgeted_accessories_thread,
        'consolidated_fabric':consolidated_fabrics,
        'consolidated_budgeted_fabrics':consolidated_budgeted_fabrics,
        "consolidated_wash":consolidated_wash,
        "consolidated_budgeted_wash":consolidated_budgeted_wash,
        "consolidated_cm":consolidated_cm,
        "consolidated_budgeted_cm":consolidated_budgeted_cm,
        "consolidated_budgeted_cm":consolidated_budgeted_cm,
        "consolidated_commercial":consolidated_commercial,
        "consolidated_budgeted_commercial":consolidated_budgeted_commercial,
        "consolidated_embroidery":consolidated_embroidery,
        "consolidated_budgeted_embroidery":consolidated_budgeted_embroidery,
        "consolidated_print":consolidated_print,
        "consolidated_budgeted_print":consolidated_budgeted_print,
        'style_wise_commercial_budget_cost_list':style_wise_budget['style_wise_commercial_budget_cost_list'],
        'fabric_description':style_wise_budget['fabric_description'],
    }
    # csolidated_budget=consolidated_budget_report_global(request,budget_id)
    # # print('solidated_budget',csolidated_budget['context'])
    # budget_report=csolidated_budget['context']
    # context={
    #     'budget_report':budget_report,
    #     'budget_info':budget,
    # }
    return render(request,'merchant_app/budget/consolidated/index_report.html',context)




@login_required
def consolidated_budget_approval_report(request,budget_id,approvals=0):
    id=budget_id
    
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
       
    except:
        user_obj=None
    if user_obj: 
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    elif request.user.is_superuser == True:        

        
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        # teams = merchant_team_models.MerchantTeams.objects.filter(user = request.user).values_list('team', flat= True)


        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        # style_list = style_models.Styles.objects.get(id=id, team__id__in=list(teams))

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    elif request.user.account_user_type == True:
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    #-----------------------------------APPROVER-FORM----------------------------------
    
    management_user=None
    try:
        management_user=user_models.ManagementUsers.objects.get(user=request.user)
    except:
        pass
    budget_status_form=budget_forms.UserBudgetCostApprovalStatusForm()
    budget_remark=budget_forms.BudgetCostingCommentForm()
    mangement_budget_status_form=budget_forms.ManagementUserBudgetCostApprovalStatusForm()
    mangement_budget_remark=budget_forms.ManagementBudgetCostingCommentForm()
    if request.method == 'POST':
        budget_status_form=budget_forms.UserBudgetCostApprovalStatusForm(request.POST)
        # print('budget_status_form',budget_status_form)
        budget_remark=budget_forms.BudgetCostingCommentForm(request.POST)
        mangement_budget_status_form=budget_forms.ManagementUserBudgetCostApprovalStatusForm(request.POST)
        mangement_budget_remark=budget_forms.ManagementBudgetCostingCommentForm(request.POST)
        if mangement_budget_remark.is_valid() and mangement_budget_status_form.is_valid():
            mangement_status=mangement_budget_status_form.cleaned_data['management_submit_status']
            comment=mangement_budget_remark.cleaned_data['management_comment']
            if mangement_status == 'Rejected':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(management_budget_submit_status=mangement_status,management_comment=comment,budget_submit_status='Pending')
                    messages.warning(request, 'Success: Budget is Rejected !!')
                    return redirect('consolidated_budget_approval_report', id,1) 
                else:
                    messages.warning(request, 'Warning: please insert a Comment')
                    return redirect('consolidated_budget_approval_report', id,1)
            elif mangement_status == 'Approved':
                budget = budget_models.BudgetNames.objects.filter(id = id).update(management_comment=comment,management_budget_submit_status=mangement_status,management_user=request.user,management_approval_time = timezone.now())
                messages.success(request, 'Success:Budget is Approved !!')
                return redirect('consolidated_budget_approval_report', id,1)
            elif mangement_status == 'not_submit':
                if comment:
                    budget = budget_models.BudgetNames.objects.get(id = id)
                    budget.budget_submit_status='Pending'
                    budget.management_comment=comment
                    budget.management_budget_submit_status=mangement_status
                    budget.save()
                    # .update(budget_submit_status='Pending',management_comment=comment,management_budget_submit_status=mangement_status)
                    messages.success(request, 'Success: Budget  is Returned !!')
                    return redirect('consolidated_budget_approval_report', id,1)
                else:
                    messages.warning(request, 'Warning: Please Tell Me in the comment box, why you are sending me back? ')
                    return redirect('consolidated_budget_approval_report', id,1)
            elif mangement_status == 'change_with_tracking':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status='not_submit',management_comment=comment,management_budget_submit_status=mangement_status)
                    messages.success(request, 'Success: Budget  is Returned !!')
                    return redirect('consolidated_budget_approval_report', id,1)
                else:
                    messages.warning(request, 'Warning: Please Tell Me in the comment box, why you are sending me back? ')
                    return redirect('consolidated_budget_approval_report', id)
        if budget_remark.is_valid() and budget_status_form.is_valid():
            status=budget_status_form.cleaned_data['approval_is_budget_submit_status']
            comment=budget_remark.cleaned_data['costing_rejection_comment']
            if status == 'Rejected':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status=status,comment=comment)
                    messages.warning(request, 'Success: Budget is Rejected !!')
                    return redirect('consolidated_budget_approval_report', id,1)
                else:
                    messages.warning(request, 'Warning: please insert a Comment')
                    return redirect('consolidated_budget_approval_report', id,1)
            elif status == 'Approved':
                budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status=status,comment=comment,management_budget_submit_status='Pending',approved_by_user=request.user,budget_submit_time=datetime.now())
                messages.success(request, 'Success:Budget is Approved !!')
                return redirect('consolidated_budget_approval_report', id,1)
            elif status == 'not_submit':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status=status,comment=comment)
                    messages.success(request, 'Success: Budget  is Returned !!')
                    return redirect('consolidated_budget_approval_report', id,1)
                else:
                    messages.warning(request, 'Warning: Please Tell Me in the comment box, why you are sending me back? ')
                    return redirect('consolidated_budget_approval_report', id,1)
        else:
            print("budget_remark",budget_remark.errors)
            print("budget_status_form",budget_status_form.errors)

    #-----------------------------------APPROVER-FORM----------------------------------




    #attachments and sc
    style_id_list = budget_models.Budgets.objects.filter(budget_name__id = id).values_list('style',flat=True)
    style_objects=style_models.Styles.objects.filter(id__in=list(style_id_list))
    buyer_sales_contracts = sales_contract_models.SalesContractBudgets.objects.filter(budget__id=id).values_list('sales_contract',flat=True)
    if buyer_sales_contracts.exists():
        sc_value = sales_contract_models.BuyerSalesContracts.objects.get(id=buyer_sales_contracts[0]).total_value
    else:
        sc_value=0

    sales_contract_doucuments = sales_contract_models.SalesContractDocuments.objects.filter(sales_contract__id__in=list(buyer_sales_contracts))
    style_list = []
    for style in style_objects:
        temp = {}
        temp['style']=style
        temp['pos']=budget_models.BudgetPOS.objects.filter(budget_name__id=id,purchase_order__style=style)
        style_list.append(temp)


    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    #_________________________MATERIAL SECTION_________________________
    materials = global_function.consolidated_budgeted_materials(budget)
    consolidated_budgeted_general_accessories = materials['consolidated_budgeted_general_accessories']
    total_general_accessory_cost= materials['total_general_accessory_cost']
    consolidated_budgeted_thread_accessories = materials['consolidated_budgeted_thread_accessories']
    grand_total_accessory_cost=materials['grand_total_accessory_cost']
    total_thread_cost = materials['total_thread_cost']
                            
    total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
    consolidated_budgeted_fabrics=materials['consolidated_budgeted_fabrics']

    total_wash_cost=materials['total_wash_cost']
    consolidated_wash_budgets=materials['consolidated_wash_budgets']
    consolidated_embroidery_budgets=materials['consolidated_embroidery_budgets']
    consolidated_print_budgets=materials['consolidated_print_budgets']
    consolidated_test_budgets=materials['consolidated_test_budgets']
    total_test_cost=materials['total_test_cost'] 
    total_print_cost=materials['total_print_cost']  
    total_embroidery_cost=materials['total_embroidery_cost'] 
    #______________________Style Wise Budget and Quoted Quotation Section___________________
    quotation_costing_summary = global_function.style_wise_quotation_costing_summary(budget_id)
    style_wise_quotation_summary = quotation_costing_summary['style_wise_summary_list']
    grand_quotation_summary = quotation_costing_summary['grand_summary']


    #.........................Percentwise Cost Structure....................
    grand_total_material_cost = grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_embroidery_cost+total_print_cost+total_test_cost
    cost_structure_and_fob_breakdown = global_function.percentwise_budget_aggregate_data(budget,sc_value, grand_quotation_summary['grand_total_cm'],grand_total_material_cost)

    # ..................Sales Contract and Payment Breakdown.............
    bank_deduction_buying_commission=0
    lc_buying_commission=0
    cash_buying_commission=0
    
    if budget.agent_commission1_payment_mode=='bank_deduction':
        bank_deduction_buying_commission += cost_structure_and_fob_breakdown['ac1_structure']['total_ac1_cost']
    elif budget.agent_commission1_payment_mode=='btb_lc':
        lc_buying_commission += cost_structure_and_fob_breakdown['ac1_structure']['total_ac1_cost']
    elif budget.agent_commission1_payment_mode=='cash':
        cash_buying_commission += cost_structure_and_fob_breakdown['ac1_structure']['total_ac1_cost']

    
    if budget.agent_commission2_payment_mode=='bank_deduction':
       bank_deduction_buying_commission += cost_structure_and_fob_breakdown['ac2_structure']['total_ac2_cost']
    elif budget.agent_commission2_payment_mode=='btb_lc':
            lc_buying_commission += cost_structure_and_fob_breakdown['ac2_structure']['total_ac2_cost']
    elif budget.agent_commission2_payment_mode=='cash':
        cash_buying_commission += cost_structure_and_fob_breakdown['ac2_structure']['total_ac2_cost']
    
    payment_receivable = sc_value-bank_deduction_buying_commission

    lc_cash_value=global_function.consolidated_budgeted_materials_cash_lc_value(budget_id)
    lc_value =lc_cash_value['total_lc_value']+lc_buying_commission

    cash_value = lc_cash_value['total_cash_value']+cash_buying_commission
    # total_commercial_cost_except_commission= cost_structure_and_fob_breakdown['total_commercial_cost_except_commission']
    
    try:   #For Bypass the commercial division by zero error
        avg_unit_price=sc_value/grand_quotation_summary['grand_total_gmt_qty']
       
    except Exception as e:
        messages.error(request,"Add Commercial Cost First. Error :{}".format(e))

    budget_style= budget_models.Budgets.objects.filter(budget_name=budget)
       











    



  
    context = {
        # 'SalesContracts':sales_contract_doucuments,
        # Approval Forms Start
        'is_approval_page':int(approvals),
        'management_user':management_user,
        'budget_remark':budget_remark,
        'budget_status_form':budget_status_form,
        'mangement_budget_status_form':mangement_budget_status_form,
        'mangement_budget_remark':mangement_budget_remark,

        # Approval Forms End

        'budget':budget_id,
        'budget_info':budget,
        # 'budget_style': budget_style,
        'style_wise_quotation_summary':style_wise_quotation_summary,
        'grand_quotation_summary':grand_quotation_summary,
        'budget_style': budget_style,

        'consolidated_budgeted_general_accessories':consolidated_budgeted_general_accessories,
        'consolidated_budgeted_thread_accessories':consolidated_budgeted_thread_accessories,
        'consolidated_budgeted_fabrics':consolidated_budgeted_fabrics,
        'total_budgeted_fabric_cost':total_budgeted_fabric_cost,
        'total_general_accessory_cost':total_general_accessory_cost,
        'total_thread_cost':total_thread_cost,
        'grand_total_accessory_cost':grand_total_accessory_cost,
        'consolidated_wash_budgets':consolidated_wash_budgets,
        'total_wash_cost':total_wash_cost,
        'consolidated_embroidery_budgets':consolidated_embroidery_budgets,
        'total_embroidery_cost':total_embroidery_cost,
        'consolidated_print_budgets':consolidated_print_budgets,
        'total_print_cost':total_print_cost,
        'grand_total_material_cost':grand_total_material_cost,
        'consolidated_test_budgets':consolidated_test_budgets,
        'total_test_cost':total_test_cost,
        'cost_structure_and_fob_breakdown':cost_structure_and_fob_breakdown,



        'SalesContracts': sales_contract_doucuments,
        'style_obj': style_list,
        'sc_value':sc_value,
        'bank_deduction_buying_commission':bank_deduction_buying_commission,
        'payment_receivable':payment_receivable,
        'lc_value':lc_value,
        'cash_value':cash_value,
        'avg_unit_price':avg_unit_price,
        'avg_final_cm':cost_structure_and_fob_breakdown['cm_structure']['total_cm']/grand_quotation_summary['grand_total_gmt_qty'],
        'total_commercial_cost_except_commission': cost_structure_and_fob_breakdown["total_commercial_cost_except_commission"],
        'balance':payment_receivable-lc_value-cash_value-cost_structure_and_fob_breakdown["total_commercial_cost_except_commission"]-cost_structure_and_fob_breakdown['cm_structure']['total_cm'],
        'cash_test':lc_cash_value['cash_test'],
        'lc_test':lc_cash_value['lc_test'],
        'avg_cm_with_commercial':cost_structure_and_fob_breakdown['avg_cm_with_commercial'],
        #percent
        'material_percent':(grand_total_material_cost/sc_value )*100 if sc_value else 0,
        'fabric_percent':(total_budgeted_fabric_cost/sc_value )*100 if sc_value else 0,
        'accessory_percent':(grand_total_accessory_cost/sc_value )*100 if sc_value else 0,
        'wash_percent':(total_wash_cost/sc_value )*100 if sc_value else 0,
        'print_percent':(total_print_cost/sc_value )*100 if sc_value else 0,
        'embroidery_percent':(total_embroidery_cost/sc_value )*100 if sc_value else 0,
        'test_percent':(total_test_cost/sc_value )*100 if sc_value else 0,




        

    }
    return render(request,'merchant_app/budget/consolidated/consolidated_budget_approval_report.html',context)
            

@login_required
def consolidated_budget_final_report(request,budget_id,approvals=0):

    
    id=budget_id
    
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
       
    except:
        user_obj=None
    if user_obj: 
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    elif request.user.is_superuser == True:        

        
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        # teams = merchant_team_models.MerchantTeams.objects.filter(user = request.user).values_list('team', flat= True)


        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        # style_list = style_models.Styles.objects.get(id=id, team__id__in=list(teams))

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    elif request.user.account_user_type == True:
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    #-----------------------------------APPROVER-FORM----------------------------------
    
    management_user=None
    try:
        management_user=user_models.ManagementUsers.objects.get(user=request.user)
    except:
        pass
    budget_status_form=budget_forms.UserBudgetCostApprovalStatusForm()
    budget_remark=budget_forms.BudgetCostingCommentForm()
    mangement_budget_status_form=budget_forms.ManagementUserBudgetCostApprovalStatusForm()
    mangement_budget_remark=budget_forms.ManagementBudgetCostingCommentForm()
    if request.method == 'POST':
        budget_status_form=budget_forms.UserBudgetCostApprovalStatusForm(request.POST)
        # print('budget_status_form',budget_status_form)
        budget_remark=budget_forms.BudgetCostingCommentForm(request.POST)
        mangement_budget_status_form=budget_forms.ManagementUserBudgetCostApprovalStatusForm(request.POST)
        mangement_budget_remark=budget_forms.ManagementBudgetCostingCommentForm(request.POST)
        if mangement_budget_remark.is_valid() and mangement_budget_status_form.is_valid():
            mangement_status=mangement_budget_status_form.cleaned_data['management_submit_status']
            comment=mangement_budget_remark.cleaned_data['management_comment']
            if mangement_status == 'Rejected':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(management_budget_submit_status=mangement_status,management_comment=comment,budget_submit_status='Pending')
                    messages.warning(request, 'Success: Budget is Rejected !!')
                    return redirect('consolidated_budget_report_final_approval', id,1)
                else:
                    messages.warning(request, 'Warning: please insert a Comment')
                    return redirect('consolidated_budget_report_final_approval', id,1)
            elif mangement_status == 'Approved':
                budget = budget_models.BudgetNames.objects.filter(id = id).update(management_comment=comment,management_budget_submit_status=mangement_status,management_user=request.user)
                messages.success(request, 'Success:Budget is Approved !!')
                return redirect('consolidated_budget_report_final_approval', id,1)
            elif mangement_status == 'not_submit':
                if comment:
                    budget = budget_models.BudgetNames.objects.get(id = id)
                    budget.budget_submit_status='Pending'
                    budget.management_comment=comment
                    budget.management_budget_submit_status=mangement_status
                    budget.save()
                    # .update(budget_submit_status='Pending',management_comment=comment,management_budget_submit_status=mangement_status)
                    messages.success(request, 'Success: Budget  is Returned !!')
                    return redirect('consolidated_budget_report_final_approval', id,1)
                else:
                    messages.warning(request, 'Warning: Please Tell Me in the comment box, why you are sending me back? ')
                    return redirect('consolidated_budget_report_final_approval', id,1)
            elif mangement_status == 'change_with_tracking':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status='not_submit',management_comment=comment,management_budget_submit_status=mangement_status)
                    messages.success(request, 'Success: Budget  is Returned !!')
                    return redirect('consolidated_budget_report_final_approval', id,1)
                else:
                    messages.warning(request, 'Warning: Please Tell Me in the comment box, why you are sending me back? ')
                    return redirect('consolidated_budget_report_final_approval', id)
        if budget_remark.is_valid() and budget_status_form.is_valid():
            status=budget_status_form.cleaned_data['approval_is_budget_submit_status']
            comment=budget_remark.cleaned_data['costing_rejection_comment']
            if status == 'Rejected':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status=status,comment=comment)
                    messages.warning(request, 'Success: Budget is Rejected !!')
                    return redirect('consolidated_budget_report_final_approval', id,1)
                else:
                    messages.warning(request, 'Warning: please insert a Comment')
                    return redirect('consolidated_budget_report_final_approval', id,1)
            elif status == 'Approved':
                budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status=status,comment=comment,management_budget_submit_status='Pending',approved_by_user=request.user,budget_submit_time=datetime.now())
                messages.success(request, 'Success:Budget is Approved !!')
                return redirect('consolidated_budget_report_final_approval', id,1)
            elif status == 'not_submit':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status=status,comment=comment)
                    messages.success(request, 'Success: Budget  is Returned !!')
                    return redirect('consolidated_budget_report_final_approval', id,1)
                else:
                    messages.warning(request, 'Warning: Please Tell Me in the comment box, why you are sending me back? ')
                    return redirect('consolidated_budget_report_final_approval', id,1)
        else:
            print("budget_remark",budget_remark.errors)
            print("budget_status_form",budget_status_form.errors)

    #-----------------------------------APPROVER-FORM----------------------------------
            
    # budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    #_________________________MATERIAL SECTION_________________________
    materials = global_function.consolidated_budgeted_materials(budget)
    consolidated_budgeted_general_accessories = materials['consolidated_budgeted_general_accessories']
    total_general_accessory_cost= materials['total_general_accessory_cost']
    consolidated_budgeted_thread_accessories = materials['consolidated_budgeted_thread_accessories']
    grand_total_accessory_cost=materials['grand_total_accessory_cost']
    total_thread_cost = materials['total_thread_cost']
                            
    total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
    consolidated_budgeted_fabrics=materials['consolidated_budgeted_fabrics']

    total_wash_cost=materials['total_wash_cost']
    consolidated_wash_budgets=materials['consolidated_wash_budgets']
    consolidated_embroidery_budgets=materials['consolidated_embroidery_budgets']
    consolidated_print_budgets=materials['consolidated_print_budgets']
    consolidated_test_budgets=materials['consolidated_test_budgets']
    total_test_cost=materials['total_test_cost'] 
    total_print_cost=materials['total_print_cost']  
    total_embroidery_cost=materials['total_embroidery_cost'] 
     




    #______________________Style Wise Budget and Quoted Quotation Section___________________
    final_budget_summary=global_function.style_wise_final_budget_and_quoted_costing_summary(budget_id)
    style_wise_summary = final_budget_summary['style_wise_summary_list']




     
    report_aggregate_data=global_function.final_budget_report_aggregate_data(budget_id,style_wise_summary)
    total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']



    budget_pos = budget_models.BudgetPOS.objects.filter(budget_name__id = budget_id,).values_list('purchase_order',flat=True)
    SHIP_DATE_START=lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(budget_pos)).aggregate(min_shipment_date=Min('shipment_date'))['min_shipment_date']
    SHIP_DATE_LAST = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(budget_pos)).aggregate(Max('shipment_date'))['shipment_date__max']

    grand_total_quoted_cm_cost =  report_aggregate_data['grand_total_quoted_cm_cost']
    savings=total_execution_value-report_aggregate_data['total_quoted_value']

    try:   #For Bypass the commercial division by zero error
        avg_unit_price=total_execution_value/report_aggregate_data['total_gmt_qty']
        actual_lc_value=total_execution_value-report_aggregate_data['buying_commission']
        value_75=(actual_lc_value/100)*75

        
    except Exception as e:
        messages.error(request,"Add Commercial Cost First. Error :{}".format(e))
        avg_unit_price=0,
        actual_lc_value=0,
        value_75=0,
    
    lc_cash_value=global_function.consolidated_budgeted_materials_cash_lc_value(budget_id)
    budget_style= budget_models.Budgets.objects.filter(budget_name=budget)

    # percentage calculation

    percent_of_material_cost_booking = ((grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+total_test_cost)/total_execution_value)*100
    percent_of_material_cost_by_revision = (report_aggregate_data['grand_total_material_cost']/total_execution_value)*100
    cm_percent = (report_aggregate_data['grand_total_cm_cost']/total_execution_value)*100
    other_percent = (report_aggregate_data['grand_total_other_cost']/total_execution_value)*100
    commercial_percent = (report_aggregate_data['grand_total_commercial_cost']/total_execution_value)*100
    courier_percent = (report_aggregate_data['grand_total_courier_cost']/total_execution_value)*100
    profit_margin_percent = (report_aggregate_data['grand_total_profit_cost']/total_execution_value)*100
    agent_comm1_percent =  (report_aggregate_data['grand_total_agent_commision1_cost']/total_execution_value)*100
    agent_comm2_percent = (report_aggregate_data['grand_total_agent_commision2_cost']/total_execution_value)*100
    test_cost_percent = (report_aggregate_data['grand_total_test_cost']/total_execution_value)*100
    freight_percent = (report_aggregate_data['grand_total_freight_cost']/total_execution_value)*100
    insurence_percent = (report_aggregate_data['grand_total_insurance_cost']/total_execution_value )*100
    duty_percent = (report_aggregate_data['grand_total_duty_cost']/total_execution_value)*100
    booking_revision_percent = ((report_aggregate_data['grand_total_value']/total_execution_value)*100)


    style_id_list = budget_models.Budgets.objects.filter(budget_name__id = id).values_list('style',flat=True)
    style_objects=style_models.Styles.objects.filter(id__in=list(style_id_list))
    buyer_sales_contracts = sales_contract_models.SalesContractBudgets.objects.filter(budget__id=id).values_list('sales_contract',flat=True)
    sales_contract_doucuments = sales_contract_models.SalesContractDocuments.objects.filter(sales_contract__id__in=list(buyer_sales_contracts))
    style_list = []
    for style in style_objects:
        temp = {}
        temp['style']=style
        temp['pos']=budget_models.BudgetPOS.objects.filter(budget_name__id=id,purchase_order__style=style)
        style_list.append(temp)

        
    context={
        'style_obj':style_list,
        'SalesContracts':sales_contract_doucuments,
        # Approval Forms Start
        'is_approval_page':int(approvals),
        'management_user':management_user,
        'budget_remark':budget_remark,
        'budget_status_form':budget_status_form,
        'mangement_budget_status_form':mangement_budget_status_form,
        'mangement_budget_remark':mangement_budget_remark,

        # Approval Forms End

        'budget':budget_id,
        'budget_info':budget,
        'budget_style': budget_style,
        'style_wise_summary':style_wise_summary,
        'consolidated_budgeted_general_accessories': consolidated_budgeted_general_accessories,
        'total_general_accessory_cost':total_general_accessory_cost,
        'consolidated_budgeted_thread_accessories':consolidated_budgeted_thread_accessories,
        'total_thread_cost':total_thread_cost,
        'grand_total_accessory_cost':grand_total_accessory_cost,
        'total_budgeted_fabric_cost':total_budgeted_fabric_cost,
        'total_fab_accessory_cost':grand_total_accessory_cost+total_budgeted_fabric_cost,
        'total_fab_accessory_wash_cost':grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost,
        'total_fab_accessory_wash_print_cost':grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost,
        'total_fab_accessory_wash_print_emb_cost':grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost,
        'total_fab_accessory_wash_print_emb_test_cost':grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+total_test_cost,
        'consolidated_budgeted_fabrics':consolidated_budgeted_fabrics,
        'total_wash_cost':total_wash_cost,
        'consolidated_wash_budgets':consolidated_wash_budgets,
        'total_wash_cost':total_wash_cost,
        'consolidated_wash_budgets':consolidated_wash_budgets,
        'consolidated_embroidery_budgets':consolidated_embroidery_budgets,
        'consolidated_print_budgets':consolidated_print_budgets,
        'consolidated_test_budgets':consolidated_test_budgets,
        'total_test_cost':total_test_cost,
        'total_print_cost':total_print_cost,
        'total_embroidery_cost':total_embroidery_cost,
        'total_execution_value':total_execution_value,
        'SHIP_DATE_START':SHIP_DATE_START,
        'SHIP_DATE_LAST':SHIP_DATE_LAST,
        'total_gmt_qty':report_aggregate_data['total_gmt_qty'],
        'total_cm_with_commercial':report_aggregate_data['total_cm_with_commercial'],
        'total_revised_value':report_aggregate_data['total_revised_value'],
        'total_quoted_value':report_aggregate_data['total_quoted_value'],
        'avg_cm_with_com':report_aggregate_data['avg_cm_with_com'],
        'avg_cm':report_aggregate_data['avg_cm'],
        'buying_commission':report_aggregate_data['buying_commission'],
        'grand_total_material_cost':report_aggregate_data['grand_total_material_cost'],
        'grand_total_cm_cost':report_aggregate_data['grand_total_cm_cost'],
        'grand_total_other_cost':report_aggregate_data['grand_total_other_cost'],
        'grand_total_commercial_cost':report_aggregate_data['grand_total_commercial_cost'],
        'grand_total_courier_cost':report_aggregate_data['grand_total_courier_cost'],
        'grand_total_profit_cost':report_aggregate_data['grand_total_profit_cost'],
        'grand_total_agent_commision1_cost':report_aggregate_data['grand_total_agent_commision1_cost'],
        'grand_total_agent_commision2_cost':report_aggregate_data['grand_total_agent_commision2_cost'],
        'grand_total_test_cost':report_aggregate_data['grand_total_test_cost'],
        'grand_total_freight_cost':report_aggregate_data['grand_total_freight_cost'],
        'grand_total_insurance_cost':report_aggregate_data['grand_total_insurance_cost'],
        'grand_total_duty_cost':report_aggregate_data['grand_total_duty_cost'],
        'grand_total_value':report_aggregate_data['grand_total_value'],
        
        'avg_unit_price':avg_unit_price,
        'actual_lc_value':actual_lc_value,
        'value_75':value_75,
        'cash_value':lc_cash_value['total_cash_value'],
        'lc_value':lc_cash_value['total_lc_value'],
        'saveings':savings,
        'grand_total_quoted_cm_cost':grand_total_quoted_cm_cost,
        'cm_savings': report_aggregate_data['grand_total_cm_cost']-grand_total_quoted_cm_cost,

        'percent_of_material_cost_booking':percent_of_material_cost_booking ,
        'percent_of_material_cost_by_revision':percent_of_material_cost_by_revision,
        'cm_percent':cm_percent,
        'other_percent':other_percent ,
        'commercial_percent':commercial_percent,
        'courier_percent':courier_percent,
        'profit_margin_percent':profit_margin_percent,
        'agent_comm1_percent':agent_comm1_percent,
        'agent_comm2_percent':agent_comm2_percent,
        'test_cost_percent':test_cost_percent,
        'freight_percent':freight_percent,
        'insurence_percent':insurence_percent,
        'duty_percent':duty_percent,
        'booking_revision_percent':booking_revision_percent
 
        
    }
    return render(request,'merchant_app/budget/consolidated/index_report_final.html',context)

@login_required
def details_costing_budget_report(request,budget_id):
    # accessory_models.Accesories.objects.all().update(category='General Type')
    if request.user.is_superuser == True:        
        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_models.MerchantTeams.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_budget_accessories_function_return = consolidated_budget_details_accessories_function(request, budget_id)
    consolidated_accessories= consolidated_budget_accessories_function_return['consolidated_accessories']
    consolidated_budgeted_accessories=consolidated_budget_accessories_function_return['consolidated_budgeted_accessories']
    accessory_budget_cost_total=consolidated_budget_accessories_function_return['accessory_budget_cost_total']

    consolidated_budget_fabric_function_return = consolidated_details_budget_fabric_function(request, budget_id)
    consolidated_fabrics= consolidated_budget_fabric_function_return['consolidated_fabrics']
    fabric_budget_cos_total=consolidated_budget_fabric_function_return['fabric_budget_cos_total']

    consolidated_budgeted_fabrics=consolidated_budget_fabric_function_return['consolidated_budgeted_fabrics']
    consolidated_wash_function_return = consolidated_budget_wash_function(request, budget_id)
    consolidated_wash = consolidated_wash_function_return['consolidated_wash']
    consolidated_budgeted_wash =consolidated_wash_function_return['consolidated_budgeted_wash']
    consolidated_cm_return = consolidated_budget_cm_function(request,budget_id)
    consolidated_cm= consolidated_cm_return['consolidated_cm']    
    consolidated_budgeted_cm = consolidated_cm_return['consolidated_budgeted_cm']  
        
    #Commercial
    consolidated_commercial_function_return = consolidated_budget_commercial_function(request, budget_id)
    consolidated_commercial = consolidated_commercial_function_return['consolidated_commercial']
    consolidated_budgeted_commercial =consolidated_commercial_function_return['consolidated_budgeted_commercial']
    consolidated_embroidery_function_return = consolidated_budget_embroidery_function(request, budget_id)
    consolidated_embroidery = consolidated_embroidery_function_return['consolidated_embroidery']
    consolidated_budgeted_embroidery =consolidated_embroidery_function_return['consolidated_budgeted_embroidery']
    
    consolidated_print_function_return = consolidated_budget_print_function(request, budget_id)
    consolidated_print = consolidated_print_function_return['consolidated_print']
    consolidated_budgeted_print =consolidated_print_function_return['consolidated_budgeted_print']

    total_commercial_and_other_budget_cost=commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name__id = budget_id)

    total_fabric_budget_cost=0 
    total_accessory_budget_cost=0

    #     'total_wash_budget_cost':total_wash_budget_cost,
    #     'total_embroidery_budget_cost':total_embroidery_budget_cost,
    #     'toatl_cm_budget_cost':toatl_cm_budget_cost,
    #     'total_print_budget_cost':total_print_budget_cost,
    all_budget_cost=0
    total_commercial_budget_cost=0
    total_courier_budget_cost=0
    total_profit_margin_budget_cost=0
    total_agent_commision1_budget_cost=0
    total_agent_commision2_budget_cost=0
    total_fob_budget_cost=0
    total_cif_budget_cost=0
    total_cnf_budget_cost=0
    total_duty_budget_cost=0
    total_landed_cost_budget_cost=0
    total_insurance_budget_cost=0
    total_freight_budget_cost=0
    style_wise_commercial_budget_cost_list=[]
    for commercial in total_commercial_and_other_budget_cost:
        style_wise_commercial_list=[]
        style_wise_commercial_list.append(commercial.budget_style.style)
        # print('commercial.budget_style.style',commercial.budget_style.style)

        style_wise_fabric_budget_cost=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__fabric__style__id=commercial.budget_style.style.id,base_fabric__base_fabric__budget_name__id=budget_id)
        # print('style_wise_fabric_budget_cost',style_wise_fabric_budget_cost)
        fabric_budget_total=0
        for fabric_budget in style_wise_fabric_budget_cost:
            fabric_budget_total+=fabric_budget.total_cost
        total_fabric_budget_cost+=fabric_budget_total
        # print('fabric_budget_total',fabric_budget_total)
        style_wise_accessory_budget_cost=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__accessory__style__id=commercial.budget_style.style.id,base_accessory__base_accessory__budget_name__id=budget_id)
        accessory_budget_total=0
        for accessory_budget in style_wise_accessory_budget_cost:
            accessory_budget_total+=accessory_budget.total_cost
        total_accessory_budget_cost+=accessory_budget_total
        # print('accessory_budget_total',accessory_budget_total)
        style_wise_wash_budget_cost=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_id,consolidated_base_wash__base_wash__style__id=commercial.budget_style.style.id)
        total_wash_budget=0
        for item in style_wise_wash_budget_cost:
            total_wash_budget+=item.total_price
        # print('total_wash_budget',total_wash_budget)
        style_wise_embroidery_budget_cost = embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_id,consolidated_base_embroidery__base_embroidery__style__id=commercial.budget_style.style.id)
        total_embroidery_budget=0
        for item in style_wise_embroidery_budget_cost:
            total_embroidery_budget+=item.total_price
        # print('total_embroidery_budget',total_embroidery_budget)
        style_wise_cm_budget_cost=cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm__budget__id=budget_id,consolidated_base_cm__base_cm__style__id=commercial.budget_style.style.id)
        toatl_cm_budget=0
        for item in style_wise_cm_budget_cost:
            toatl_cm_budget+=item.unit_cost
        # print('toatl_cm_budget',toatl_cm_budget)
        
        style_wise_print_budget_cost=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_id,consolidated_base_print__base_print__style__id=commercial.budget_style.style.id)
        total_print_budget=0
        for print_budget in style_wise_print_budget_cost:
            total_print_budget+=print_budget.total_price
        # print('total_print_budget',total_print_budget)
        style_wise_total_cost=fabric_budget_total+accessory_budget_total+total_wash_budget+total_embroidery_budget+toatl_cm_budget+total_print_budget
        all_budget_cost+=style_wise_total_cost
        style_wise_commercial_list.append(style_wise_total_cost)
        # print('style_wise_total_cost',style_wise_total_cost)
        style_wise_commercial_budget_cost=0
        if commercial.commercial_cost_is_percent==True:
            # print(commercial.commercial_cost)
            style_wise_commercial_budget_cost=(style_wise_total_cost/100)*commercial.commercial_cost
        else:
            style_wise_commercial_budget_cost=commercial.commercial_cost
        # print('style_wise_commercial_budget_cost',style_wise_commercial_budget_cost)
        style_wise_commercial_list.append(style_wise_commercial_budget_cost)
        total_commercial_budget_cost+=style_wise_commercial_budget_cost
        style_wise_courier_budget_cost=0
        if commercial.courier_cost==None:
            style_wise_courier_budget_cost=0
        else:
            style_wise_courier_budget_cost=commercial.courier_cost
        # print('style_wise_courier_budget_cost',style_wise_courier_budget_cost)
        style_wise_commercial_list.append(style_wise_courier_budget_cost)
        total_courier_budget_cost+=style_wise_courier_budget_cost
        style_wise_profit_margin_budget_cost=0
        if commercial.profit_margin_is_percent==True:
            style_wise_profit_margin_budget_cost=((style_wise_total_cost+style_wise_courier_budget_cost)/100)*commercial.profit_margin
        else:
            style_wise_profit_margin_budget_cost=commercial.profit_margin
        # print('style_wise_profit_margin_budget_cost',style_wise_profit_margin_budget_cost)
        style_wise_commercial_list.append(style_wise_profit_margin_budget_cost)
        total_profit_margin_budget_cost+=style_wise_profit_margin_budget_cost
        style_wise_agent_commision1_budget=0
        if commercial.agent_commision1_is_percent==True:
            style_wise_agent_commision1_budget=((style_wise_total_cost+style_wise_courier_budget_cost+style_wise_profit_margin_budget_cost)/100)*commercial.agent_commision1
        else:
            style_wise_agent_commision1_budget=commercial.agent_commision1
        # print('style_wise_agent_agent_commision1',style_wise_agent_commision1_budget)
        style_wise_commercial_list.append(style_wise_agent_commision1_budget)
        total_agent_commision1_budget_cost+=style_wise_agent_commision1_budget
        style_wise_agent_commision2_budget=0
        if commercial.agent_commision2_is_percent==True:
            style_wise_agent_commision2_budget=((style_wise_total_cost+style_wise_courier_budget_cost+style_wise_profit_margin_budget_cost+style_wise_agent_commision1_budget)/100)*commercial.agent_commision2
        else:
            style_wise_agent_commision2_budget=commercial.agent_commision2
        style_wise_commercial_list.append(style_wise_agent_commision2_budget)
        # print('style_wise_agent_agent_commision2',style_wise_agent_commision2_budget)
        total_agent_commision2_budget_cost+=style_wise_agent_commision2_budget
        style_wise_fob_budget=0
        style_wise_fob_budget=style_wise_total_cost+style_wise_commercial_budget_cost+style_wise_profit_margin_budget_cost+style_wise_agent_commision1_budget+style_wise_agent_commision2_budget+commercial.others+style_wise_courier_budget_cost
        # print('style_wise_fob_budget',style_wise_fob_budget)
        style_wise_commercial_list.append(style_wise_fob_budget)
        total_fob_budget_cost+=style_wise_fob_budget

        styel_wise_freight_budget=0
        styel_wise_freight_budget=commercial.freight
        total_freight_budget_cost+=styel_wise_freight_budget
        # print('styel_wise_freight_budget',styel_wise_freight_budget)
        style_wise_commercial_list.append(styel_wise_freight_budget)
        style_wise_cnf_budget=0
        style_wise_cnf_budget=style_wise_fob_budget+styel_wise_freight_budget
        # print('style_wise_cif_budget',style_wise_cif_budget)
        style_wise_commercial_list.append(style_wise_cnf_budget)
        total_cnf_budget_cost+=style_wise_cnf_budget

        styel_wise_insurance_budget=0
        styel_wise_insurance_budget=commercial.insurance
        total_insurance_budget_cost+=styel_wise_insurance_budget
        # print('styel_wise_insurance_budget',styel_wise_insurance_budget)
        style_wise_commercial_list.append(styel_wise_insurance_budget)

        style_wise_cif_budget=0
        style_wise_cif_budget=style_wise_cnf_budget+styel_wise_insurance_budget
        # print('style_wise_cif_budget',style_wise_cif_budget)
        style_wise_commercial_list.append(style_wise_cif_budget)
        total_cif_budget_cost+=style_wise_cif_budget
        style_wise_duty_budget=0
        if commercial.duty_is_percent==True:
            style_wise_duty_budget=(style_wise_cif_budget/100)*commercial.duty
        else:
            style_wise_duty_budget=commercial.duty
        # print('style_wise_duty_budget',style_wise_duty_budget)
        style_wise_commercial_list.append(style_wise_duty_budget)
        total_duty_budget_cost+=style_wise_duty_budget
        style_wise_landed_cost=0
        style_wise_landed_cost=style_wise_cif_budget+style_wise_duty_budget
        # print('style_wise_landed_cost',style_wise_landed_cost)
        style_wise_commercial_list.append(style_wise_landed_cost)
        total_landed_cost_budget_cost+=style_wise_landed_cost
        style_wise_commercial_budget_cost_list.append(style_wise_commercial_list)

    fabric_description = {
        'total_fabric_budget_cost': total_fabric_budget_cost, 
        'fabric_budget_cos_total':fabric_budget_cos_total,
        'total_accessory_budget_cost':  total_accessory_budget_cost, 
        'accessory_budget_cost_total':accessory_budget_cost_total,
        'all_budget_cost':all_budget_cost,
        # 'total_wash_budget_cost':total_wash_budget_cost,
        # 'total_embroidery_budget_cost':total_embroidery_budget_cost,
        # 'toatl_cm_budget_cost':toatl_cm_budget_cost,
        # 'total_print_budget_cost':total_print_budget_cost,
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
        'total_insurance_budget_cost':total_insurance_budget_cost
        }
    context={
        'budget_style' : budget_style,
        'budget':budget_id,
        'budget_info':budget,
        "consolidated_accessories":consolidated_accessories,
        'consolidated_budgeted_accessories': consolidated_budgeted_accessories,
        'consolidated_fabric':consolidated_fabrics,
        'consolidated_budgeted_fabrics':consolidated_budgeted_fabrics,
        "consolidated_wash":consolidated_wash,
        "consolidated_budgeted_wash":consolidated_budgeted_wash,
        "consolidated_cm":consolidated_cm,
        "consolidated_budgeted_cm":consolidated_budgeted_cm,
        "consolidated_budgeted_cm":consolidated_budgeted_cm,
        "consolidated_commercial":consolidated_commercial,
        "consolidated_budgeted_commercial":consolidated_budgeted_commercial,
        "consolidated_embroidery":consolidated_embroidery,
        "consolidated_budgeted_embroidery":consolidated_budgeted_embroidery,
        "consolidated_print":consolidated_print,
        "consolidated_budgeted_print":consolidated_budgeted_print,
        'style_wise_commercial_budget_cost_list':style_wise_commercial_budget_cost_list,
        'fabric_description':fabric_description,
    }
    
    return render(request,'merchant_app/budget/consolidated/details_cost_budget_report.html',context)


@login_required

def consolidated_fabric_budgets_delete_view(request,fabric_id):
    selected_fabric_budget=get_object_or_404(fabric_models.ConsolidatedFabricBudgets, id = fabric_id)
    budget_id=selected_fabric_budget.base_fabric.base_fabric.budget_name.id
    try:
        selected_fabric_budget_item=files_models.BacklogBudgetCosting.objects.filter(item=int(fabric_id),budget=budget_id).delete()
    except ProtectedError as e:
        messages.error(request, "Cannot delete this budget item because it's being used in a PI breakdown.")
        return redirect('consolidated_budget', budget_id)
    merged_budgeted_fabrics = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric=selected_fabric_budget.base_fabric)
    for item in merged_budgeted_fabrics:
        item.consolidated_fabric.neotiated_price=0
        item.consolidated_fabric.save()



    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    selected_fabric_budget.delete()
    messages.success(request, "Fabric Budgets is deleted!!")
    return redirect('consolidated_budget', budget_id)

@login_required

def consolidated_accessories_budgets_delete_view(request, accessories_id):
    selected_accessories_budget=get_object_or_404(accessory_models.ConsolidatedAccessoryBudgets, id = accessories_id)
    budget_id=selected_accessories_budget.base_accessory.base_accessory.budget_name.id
    try:
        selected_accessories_budget_item=files_models.BacklogBudgetCosting.objects.filter(item=int(accessories_id),budget=budget_id).delete()
    except ProtectedError as e:
        messages.error(request, "Cannot delete this budget item because it's being used in a PI breakdown.")
        return redirect('consolidated_budget', budget_id)
    merged_budgeted_accessories = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=selected_accessories_budget.base_accessory)
    for item in merged_budgeted_accessories:
        item.consolidated_accessories.negotiated_price=0
        item.consolidated_accessories.save()
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_accessories_budget.delete()
    messages.success(request, "Accessories Budgets is deleted!!")
    return redirect('consolidated_budget', budget_id)

@login_required

def consolidated_cm_budgets_delete_view(request, cm_id, budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_cm_budget=get_object_or_404(cm_models.ConsolidatedCMBudgets, id = cm_id)





    selected_cm_budget.delete()
    messages.success(request, "CM Budgets is deleted!!")
    return redirect('consolidated_budget', budget_id)
@login_required

def consolidated_cm_budget_delete_view(request, cm_id, budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_cm_budget=get_object_or_404(cm_models.ConsolidatedCMBudgets, id = cm_id)
    selected_cm_budget.delete()
    messages.success(request, "CM Budgets is deleted!!")
    return redirect('merchant_budget_details', budget_id)

@login_required

def consolidated_wash_budget_delete_view(request,wash_id, budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_wash_budget = get_object_or_404(wash_models.ConsolidatedWashBudgets, id = wash_id)
    selected_wash_budget.delete()
    messages.success(request, "Wash Budget is deleted!!")
    return redirect('consolidated_budget', budget_id)

def consolidated_budget_fabrics(request,budget_id):
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_budget_fabric_function_return = consolidated_budget_fabric_function(request, budget_id)
    consolidated_fabrics= consolidated_budget_fabric_function_return['consolidated_fabrics']
    consolidated_budgeted_fabrics=consolidated_budget_fabric_function_return['consolidated_budgeted_fabrics']  

    if request.method == "POST":
        return redirect('consolidated_budget_fabrics', budget_id)
    
    print("consolidated_budgeted_fabrics",consolidated_budgeted_fabrics)
    
    context={
        'budget_style' : budget_style,
        'budget':budget_id,
        'consolidated_fabric':consolidated_fabrics,
        'consolidated_budgeted_fabrics':consolidated_budgeted_fabrics
    }
    
    return render(request,'merchant_app/budget/consolidated/fabrics/index.html',context)

@login_required

def consolidated_fabric_budget_delete_individual(request,fabric_id, budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_fabric_budget=get_object_or_404(fabric_models.ConsolidatedFabricBudgets, id = fabric_id)
    budget_id=selected_fabric_budget.base_fabric.base_fabric.budget_name.id    
    selected_fabric_budget.delete()
    messages.success(request, "Fabric Budgets is deleted!!")
    return redirect('consolidated_budget', budget_id)

@login_required

def consolidated_budget_accessories(request,budget_id):
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_budget_accessories_function_return = consolidated_budget_accessories_function(request, budget_id)
    consolidated_accessories= consolidated_budget_accessories_function_return['consolidated_accessories']
    consolidated_budgeted_accessories=consolidated_budget_accessories_function_return['consolidated_budgeted_accessories']

    if request.method == "POST":
        return redirect('consolidated_budget_accessories', budget_id)
    
    context={
        'budget_style' : budget_style,
        'budget':budget_id,
        "consolidated_accessories":consolidated_accessories,
        'consolidated_budgeted_accessories': consolidated_budgeted_accessories
    }
    
    return render(request,'merchant_app/budget/consolidated/accessory/index.html',context)

@login_required

def consolidated_accessories_budget_delete_individual(request, accessories_id, budget_id):

    
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_accessories_budget=get_object_or_404(accessory_models.ConsolidatedAccessoryBudgets, id = accessories_id)
    budget_id=selected_accessories_budget.base_accessory.base_accessory.budget_name.id
    selected_accessories_budget.delete()
    messages.success(request, "Accessories Budgets is deleted!!")
    return redirect('consolidated_budget', budget_id)

@login_required

def consolidated_budget_wash(request,budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_wash_function_return = consolidated_budget_wash_function(request, budget_id)
    consolidated_wash = consolidated_wash_function_return['consolidated_wash']
    consolidated_budgeted_wash =consolidated_wash_function_return['consolidated_budgeted_wash']   
    
    context={
        'budget_style' : budget_style,
        'budget':budget_id,
        "consolidated_wash":consolidated_wash,
        "consolidated_budgeted_wash":consolidated_budgeted_wash
    }
    
    return render(request,'merchant_app/budget/consolidated/wash/index.html',context)

@login_required

def consolidated_wash_budget_delete_individual(request,wash_id, budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_wash_budget = get_object_or_404(wash_models.ConsolidatedWashBudgets, id = wash_id)
    selected_wash_budget.delete()
    messages.success(request, "Wash Budget is deleted!!")
    return redirect('consolidated_budget', budget_id)

@login_required

def consolidated_budget_cm(request,budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_cm_return = consolidated_budget_cm_function(request,budget_id)
    consolidated_cm= consolidated_cm_return['consolidated_cm']    
    consolidated_budgeted_cm = consolidated_cm_return['consolidated_budgeted_cm']  
    
    context={
        'budget_style' : budget_style,
        'budget':budget_id,
        "consolidated_cm":consolidated_cm,
        "consolidated_budgeted_cm":consolidated_budgeted_cm
    }
    
    return render(request,'merchant_app/budget/consolidated/cm/index.html',context)

@login_required

def consolidated_cm_budget_delete_individual(request, cm_id, budget_id):
    
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_cm_budget=get_object_or_404(cm_models.ConsolidatedCMBudgets, id = cm_id)
    selected_cm_budget.delete()
    messages.success(request, "CM Budgets is deleted!!")
    return redirect('consolidated_budget', budget_id)





#....................Consolidated Commercial...............

def consolidated_budget_commercial_function(request, budget_id):    
    # consolidated_commercial = commercial_and_other_models.ConsolidatedBaseCommercialOther.objects.filter(budget__id = budget_id,budget_consolidated_base_commercial__isnull=True)
    consolidated_commercial = commercial_and_other_models.ConsolidatedBaseCommercialOther.objects.filter(budget__id = budget_id,budget_consolidated_base_commercial__isnull = True)
    
    if request.method =="POST" and 'commercial_submit' in request.POST:
       
        for key in request.POST.keys():

            if 'commercial[' in key:
                commercial_budget_cost_list = request.POST.getlist(key)  
            
                test_imply_list = commercial_budget_cost_list[2:]
                flag=0

                if  commercial_budget_cost_list[5] == '':
                     messages.error(request, "Commercial Cost is Manadatory")
                     break
                
                for item in test_imply_list:
                    flag = 0

                    if item !='':
                        flag =1
                        break

                if flag==1:              
                    
                    commercial_and_other_models.ConsolidatedCommercialBudgets.objects.create(
                        consolidated_base_commercial_id = commercial_budget_cost_list[0],
                        agent_commision1 = commercial_budget_cost_list[1] if commercial_budget_cost_list[1] != '' else 0,
                        agent_commision1_is_percent =  True  if commercial_budget_cost_list[2] != '0' else False,
                        agent_commision2= commercial_budget_cost_list[3]  if commercial_budget_cost_list[3] != '' else 0,
                        agent_commision2_is_percent =True if commercial_budget_cost_list[4] != '0' else False,
                        commercial_cost =  commercial_budget_cost_list[5]  if commercial_budget_cost_list[5] != '' else 0,
                        commercial_cost_is_percent = True  if commercial_budget_cost_list[6] != '0' else False,

                        profit_margin = commercial_budget_cost_list[7]  if commercial_budget_cost_list[7] != '' else 0,
                        profit_margin_is_percent = True  if commercial_budget_cost_list[8] != '0' else False,

                        freight= commercial_budget_cost_list[9]  if commercial_budget_cost_list[9] != '' else 0,
                        insurance = commercial_budget_cost_list[10]  if commercial_budget_cost_list[10] != '' else 0,  

                        duty = commercial_budget_cost_list[11]  if commercial_budget_cost_list[11] != '' else 0 ,
                        duty_is_percent = commercial_budget_cost_list[12]  if commercial_budget_cost_list[11] != '' else 0,
                        courier_cost = commercial_budget_cost_list[13]  if commercial_budget_cost_list[11] != '' else 0,
                        others = commercial_budget_cost_list[14]  if commercial_budget_cost_list[11] != '' else 0 ,
                        remarks = commercial_budget_cost_list[11]  if commercial_budget_cost_list[11] != '' else 0 
                    )

    consolidated_budgeted_commercial = commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(consolidated_base_commercial__budget__id=budget_id)
    

    return {
        'consolidated_commercial':consolidated_commercial,
        'consolidated_budgeted_commercial':consolidated_budgeted_commercial,
    }















@login_required

def consolidated_budget_commercial(request,budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_commercial_function_return = consolidated_budget_commercial_function(request, budget_id)
    consolidated_commercial = consolidated_commercial_function_return['consolidated_commercial']
    consolidated_budgeted_commercial = consolidated_commercial_function_return['consolidated_budgeted_commercial']   
    
    context={
        'budget_style' : budget_style,
        'budget':budget_id,
        "consolidated_commercial":consolidated_commercial,
        "consolidated_budgeted_commercial":consolidated_budgeted_commercial
    }
    
    return render(request,'merchant_app/budget/consolidated/commercial/index.html',context)



@login_required

def consolidated_commercial_budget_delete_individual(request,commercial_id, budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_commercial_budget = get_object_or_404(commercial_and_other_models.ConsolidatedCommercialBudgets, id = commercial_id)
    selected_commercial_budget.delete()
    messages.success(request, "Commercial Budget is deleted!!")
    return redirect('consolidated_budget', budget_id)








def consolidated_budget_embroidery_function(request, budget_id):    
   
    consolidated_embroidery = embroidery_models.ConsolidatedBaseEmbroideries.objects.filter(budget__id = budget_id,budget_consolidated_base_embroidery__isnull = True)
    
    if request.method =="POST" and 'embroidery_submit' in request.POST:
       
        for key in request.POST.keys():

            if 'embroidery[' in key:
                embroidery_budget_cost_list = request.POST.getlist(key)  
                test_imply_list = embroidery_budget_cost_list[1:]
                flag=0
                        


                if  embroidery_budget_cost_list[1] == '':
                     messages.error(request, "Please Insert The Embroidery Cost")
                     break
                
                for item in test_imply_list:
                    flag = 0

                    if item !='':
                        flag =1
                        break

                if flag==1:              
                    
                        embroidery_models.ConsolidatedEmbroideryBudgets.objects.create(
                        consolidated_base_embroidery_id = embroidery_budget_cost_list[0],
                        embroidery_cost = embroidery_budget_cost_list[1] if embroidery_budget_cost_list[1] != '' else 0,
                       
                    )

    consolidated_budgeted_embroidery = embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_id)
    

    return {
        'consolidated_embroidery':consolidated_embroidery,
        'consolidated_budgeted_embroidery':consolidated_budgeted_embroidery,
    }















@login_required

def consolidated_budget_embroidery(request,budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_embroidery_function_return = consolidated_budget_embroidery_function(request, budget_id)
    consolidated_embroidery = consolidated_embroidery_function_return['consolidated_embroidery']
    consolidated_budgeted_embroidery = consolidated_embroidery_function_return['consolidated_budgeted_embroidery']   
    
    context={
        'budget_style' : budget_style,
        'budget':budget_id,
        "consolidated_embroidery":consolidated_embroidery,
        "consolidated_budgeted_embroidery":consolidated_budgeted_embroidery
    }
    
    return render(request,'merchant_app/budget/consolidated/embroidery/index.html',context)



@login_required

def consolidated_embroidery_budget_delete_individual(request,embroidery_id, budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_embroidery_budget = get_object_or_404(embroidery_models.ConsolidatedEmbroideryBudgets, id = embroidery_id)
    selected_embroidery_budget.delete()
    messages.success(request, "embroidery Budget is deleted!!")
    return redirect('consolidated_budget', budget_id)



def consolidated_budget_print_function(request, budget_id):    
   
    consolidated_print = print_models.ConsolidatedBasePrints.objects.filter(budget__id = budget_id,budget_consolidated_base_print__isnull = True)
    
    if request.method =="POST" and 'print_submit' in request.POST:
       
        for key in request.POST.keys():

            if 'print[' in key:
                print_budget_cost_list = request.POST.getlist(key)  
                             
                test_imply_list = print_budget_cost_list[1:]
                flag=0

                if  print_budget_cost_list[1] == '' :
                     messages.error(request, "Process Details and plant  is mandatory")
                     break
                
                for item in test_imply_list:
                    flag = 0

                    if item !='':
                        flag =1
                        break

                if flag==1:              
                    
                        print_models.ConsolidatedPrintBudget.objects.create(
                        consolidated_base_print_id = print_budget_cost_list[0],
                        print_cost = print_budget_cost_list[1] if print_budget_cost_list[1] != '' else 0,
                       
                    )

    consolidated_budgeted_print = print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_id)
    

    return {
        'consolidated_print':consolidated_print,
        'consolidated_budgeted_print':consolidated_budgeted_print,
    }


def consolidated_budget_test_function(request, budget_id): 
   
    
    consolidated_test = material_test_models.ConsolidatedBaseTests.objects.filter(budget__id = budget_id,consolidated_base_budget_test__isnull = True)

    
    formset_data = []

   

    for item in consolidated_test:

        formset_data.append({
            'base_object': item,
            'form': budget_forms.TestBudgetForm(initial={'object_id': item.pk}),
        }
        )
    consolidated_budgeted_test = material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=budget_id)

    if request.method =="POST" and "test_submit" in request.POST:
        if 'test_submit' in request.POST:
            object_list = list(request.POST.getlist('object_id'))
            fabric_description = list(request.POST.getlist('fabric_test_description'))
            fabric_cost = list(request.POST.getlist('fabric_test_cost'))
            trim_description = list(request.POST.getlist('trim_test_description'))
            trim_cost = list(request.POST.getlist('trim_test_cost'))
            wash_description = list(request.POST.getlist('wash_test_description'))
            wash_cost = list(request.POST.getlist('wash_test_cost'))
            thread_description = list(request.POST.getlist('thread_test_description'))
            thread_cost = list(request.POST.getlist('thread_test_cost'))
            print_description = list(request.POST.getlist('print_test_description'))
            print_cost = list(request.POST.getlist('print_test_cost'))
            embroidery_description = list(request.POST.getlist('embroidery_test_description'))
            embroidery_cost = list(request.POST.getlist('embroidery_test_cost'))
            
        
            index=0
            for item  in object_list:
                if fabric_description[index] != '' or fabric_cost[index] != '' or trim_description[index] != '' or trim_cost[index] != '' or wash_description[index] != '' or wash_cost[index] != '' or thread_description[index] != '' or thread_cost[index] != '' or print_description[index] != '' or print_cost[index] != '' or embroidery_description[index] != ''  or embroidery_cost[index] != '' :
            

                        material_test_models.ConsolidatedTestBudget.objects.create(
                        base_test_id = item,
                        fabric_test_description=fabric_description[index] if fabric_description[index]!='' else "Not Applicable",
                        fabric_test_cost=fabric_cost[index] if fabric_cost[index]!='' else 0,
                        trim_test_description=trim_description[index] if trim_description[index] !='' else "Not Applicable",
                        trim_test_cost = trim_cost[index] if trim_cost[index] !='' else 0 ,
                        thread_test_description=thread_description[index] if thread_description[index] !='' else "Not Applicable" ,
                        thread_test_cost=thread_cost[index] if thread_cost[index] !='' else 0,
                        wash_test_description = wash_description[index] if wash_description[index] !='' else "Not Applicable",
                        wash_test_cost = wash_cost[index] if wash_cost[index] !='' else 0,
                        print_test_description = print_description[index] if print_description[index] !='' else "Not Applicable" ,
                        print_test_cost = print_cost[index]  if print_cost[index]  !='' else 0 ,
                        embroidery_test_description = embroidery_description[index] if embroidery_description[index]  !='' else "Not Applicable" ,
                        embroidery_test_cost = embroidery_cost[index] if embroidery_cost[index]  !='' else 0 ,
                        create_by_user = request.user

                        )
                        index+=1
            consolidated_test = material_test_models.ConsolidatedBaseTests.objects.filter(budget__id = budget_id,consolidated_base_budget_test__isnull = True)


            formset_data = []

   

            for item in consolidated_test:

                formset_data.append({
                    'base_object': item,
                    'form': budget_forms.TestBudgetForm(initial={'object_id': item.pk}),
                }
                )
            consolidated_budgeted_test = material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=budget_id)
                
            return {
                'consolidated_test':formset_data,
                'consolidated_budgeted_test':consolidated_budgeted_test,
            }
           
            



  
    

    return {
        'consolidated_test':formset_data,
        'consolidated_budgeted_test':consolidated_budgeted_test,
    }

@login_required
def consolidated_test_budget_delete(request,budget_id, id):
    test_budget = material_test_models.ConsolidatedTestBudget.objects.filter(id=id).delete()
    messages.success(request,"Item Deleted !!")
    return redirect('consolidated_budget', budget_id)
    











@login_required

def consolidated_budget_print(request,budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    consolidated_print_function_return = consolidated_budget_print_function(request, budget_id)
    consolidated_print = consolidated_print_function_return['consolidated_print']
    consolidated_budgeted_print = consolidated_print_function_return['consolidated_budgeted_print']   
    
    context={
        'budget_style' : budget_style,
        'budget':budget_id,
        "consolidated_print":consolidated_print,
        "consolidated_budgeted_print":consolidated_budgeted_print
    }
    
    return render(request,'merchant_app/budget/consolidated/print/index.html',context)



@login_required

def consolidated_print_budget_delete_individual(request,print_id, budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_print_budget = get_object_or_404(print_models.ConsolidatedPrintBudget, id = print_id)
    selected_print_budget.delete()
    messages.success(request, "print Budget is deleted!!")
    return redirect('consolidated_budget', budget_id)




#test cost budgeting


# @login_required
# def test_budget(request, budget_id):
#     budget =  budget_models.BudgetNames.objects.get(id = budget_id)
#     style_list = list(budget_models.Budgets.objects.filter(budget_name=budget,budget_style__isnull=True).values_list('style',flat=True))
#     print("STYLE LIST ",style_list)
    
#     commercial_cost_style = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__in=style_list)
#     CommercialCostModelFormset = modelformset_factory(commercial_and_other_models.CommercialAndOtherCostings, fields=('agent_commision1', 'agent_commision1_is_percent', 'agent_commision2','agent_commision2_is_percent','commercial_cost','commercial_cost_is_percent','profit_margin','profit_margin_is_percent','freight','insurance','duty','duty_is_percent','remarks','others','courier_cost',),extra=0)

#     budget_style = budget_models.Budgets.objects.filter(budget_name=budget)

#     commerical_cost_formset = CommercialCostModelFormset(queryset=commercial_cost_style, prefix='commercial_budget') if commercial_cost_style.exists() else ''
#     for form in commerical_cost_formset :
#         # for field in form.visible_fields():
#             form.fields['remarks'].widget= TextInput(attrs={'row':1, 'col':1})
#     if request.method=="POST":
#         commerical_cost_formset = CommercialCostModelFormset(request.POST,queryset=commercial_cost_style, prefix='commercial_budget')
#         if commerical_cost_formset.is_valid():
#             for form in commerical_cost_formset:
               
#                 style_budget_instance = budget_models.Budgets.objects.get(budget_name = budget, style= form.instance.style)

#                 try:
#                         commercial_and_other_models.ConsolidatedCommercialBudgets.objects.create(budget_style=style_budget_instance,agent_commision1= form.cleaned_data.get('agent_commision1'),agent_commision1_is_percent= form.cleaned_data.get('agent_commision1_is_percent'),agent_commision2= form.cleaned_data.get('agent_commision2'),agent_commision2_is_percent=form.cleaned_data.get('agent_commision2_is_percent'),commercial_cost=form.cleaned_data.get('commercial_cost'),commercial_cost_is_percent = form.cleaned_data.get('commercial_cost_is_percent'),profit_margin= form.cleaned_data.get('profit_margin'),profit_margin_is_percent= form.cleaned_data.get('profit_margin_is_percent'),freight= form.cleaned_data.get('freight'),insurance=form.cleaned_data.get('insurance'),duty=form.cleaned_data.get('duty'),duty_is_percent=form.cleaned_data.get('duty_is_percent'),remarks= form.cleaned_data.get('remarks'),others=form.cleaned_data.get('others'),courier_cost=form.cleaned_data.get('courier_cost' ),create_by_user=request.user)
#                 except Exception as e:
#                     print("Exception :",e)
#             return redirect('commercial_budget',budget.id)

               
#     budgeted_commercial_objects = commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name = budget)
        
#     context = {
#         'commercial_cost_formset': commerical_cost_formset,
#         'budgeted_commercial_objects':budgeted_commercial_objects,
#         'budget':budget,
#         'budget_style': budget_style

#     }
#     return render(request, 'merchant_app/budget/consolidated/commercial_budget.html',context)











@login_required
def commercial_budget(request, budget_id):
 
    budget =  budget_models.BudgetNames.objects.get(id = budget_id)
    style_list = list(budget_models.Budgets.objects.filter(budget_name=budget,budget_style__isnull=True).values_list('style',flat=True))
    agent_comm_payment_mode_form = commercial_and_others_forms.Agent_Commission_Payment_ModeForm()
    
    commercial_cost_style = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__in=style_list)
    CommercialCostModelFormset = modelformset_factory(commercial_and_other_models.CommercialAndOtherCostings, fields=('agent_commision1', 'agent_commision1_is_percent', 'agent_commision2','agent_commision2_is_percent','commercial_cost','commercial_cost_is_percent','profit_margin','profit_margin_is_percent','freight','insurance','duty','duty_is_percent','remarks','others','courier_cost',),extra=0)

    budget_style = budget_models.Budgets.objects.filter(budget_name=budget)

    commerical_cost_formset = CommercialCostModelFormset(queryset=commercial_cost_style, prefix='commercial_budget') if commercial_cost_style.exists() else ''
    for form in commerical_cost_formset :
        form.fields['remarks'].widget= TextInput(attrs={'row':1, 'col':1})
    if request.method=="POST":
        commerical_cost_formset = CommercialCostModelFormset(request.POST,queryset=commercial_cost_style, prefix='commercial_budget')
        agent_comm_payment_mode_form = commercial_and_others_forms.Agent_Commission_Payment_ModeForm(request.POST)

        if commerical_cost_formset.is_valid() and agent_comm_payment_mode_form.is_valid():
            agent_commission1_payment_mode = agent_comm_payment_mode_form.cleaned_data['agent_commission1_mode_of_payment']
            agent_commission2_payment_mode = agent_comm_payment_mode_form.cleaned_data['agent_commission2_mode_of_payment']
            budget.agent_commission1_payment_mode = agent_commission1_payment_mode
            budget.agent_commission2_payment_mode = agent_commission2_payment_mode
            budget.save()
            for form in commerical_cost_formset:
               
                style_budget_instance = budget_models.Budgets.objects.get(budget_name = budget, style= form.instance.style)

                try:
                        commercial_and_other_models.ConsolidatedCommercialBudgets.objects.create(budget_style=style_budget_instance,agent_commision1= form.cleaned_data.get('agent_commision1'),agent_commision1_is_percent= form.cleaned_data.get('agent_commision1_is_percent'),agent_commision2= form.cleaned_data.get('agent_commision2'),agent_commision2_is_percent=form.cleaned_data.get('agent_commision2_is_percent'),commercial_cost=form.cleaned_data.get('commercial_cost'),commercial_cost_is_percent = form.cleaned_data.get('commercial_cost_is_percent'),profit_margin= form.cleaned_data.get('profit_margin'),profit_margin_is_percent= form.cleaned_data.get('profit_margin_is_percent'),freight= form.cleaned_data.get('freight'),insurance=form.cleaned_data.get('insurance'),duty=form.cleaned_data.get('duty'),duty_is_percent=form.cleaned_data.get('duty_is_percent'),remarks= form.cleaned_data.get('remarks'),others=form.cleaned_data.get('others'),courier_cost=form.cleaned_data.get('courier_cost' ),create_by_user=request.user)
                except Exception as e:
                    print("Exception :",e)
            return redirect('commercial_budget',budget.id)

               
    budgeted_commercial_objects = commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name = budget)
        
    context = {
        'commercial_cost_formset': commerical_cost_formset,
        'budgeted_commercial_objects':budgeted_commercial_objects,
        'budget':budget,
        'budget_style': budget_style,
        'budget_object': budget,
        'id': budget.id,
        'payment_mode_form': agent_comm_payment_mode_form,

    }
    return render(request, 'merchant_app/budget/consolidated/commercial_budget.html',context)
    
@login_required
def commercial_budget_delete(request, budget_id, id):
    p=1
    
    commercial_object = commercial_and_other_models.ConsolidatedCommercialBudgets.objects.get(id=id)
    commercial_object.delete()
    messages.success(request, "Commercial Object Deleted Successfully")
    return redirect('commercial_budget',budget_id)

@login_required
def commercial_budget_update(request, budget_id, id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    budget_style = budget_models.Budgets.objects.filter(budget_name = budget)
    instance= commercial_and_other_models.ConsolidatedCommercialBudgets.objects.get(id = id)
    update_form = budget_forms.CommercialBudgetUpdateForm(instance=instance)
    if request.method =="POST":
        update_form = budget_forms.CommercialBudgetUpdateForm(request.POST, instance=instance)
        if update_form.is_valid():
            update_form.save()
            messages.success(request, "Commercial Budget Updated Successfully")
            return redirect('commercial_budget',budget_id)
    
    context={
        'form':update_form,
        'budget':budget,
        'budget_style':budget_style,
        'id':budget.id,
        'budget_object': budget
    }
    return render(request,'merchant_app/budget/consolidated/commercial_budget_update.html',context)


            




