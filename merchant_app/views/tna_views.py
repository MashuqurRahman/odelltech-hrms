from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import tna_models, lot_number_models,accessory_models,material_approvals_models, fabric_models,merchant_team_user_models
from merchant_app.forms import tna_forms
from django.contrib import messages
from datetime import datetime
from django.http import HttpResponseRedirect
from django.urls import reverse

from datetime import timedelta,date


def accessory_status(accessory, lot):
    if accessory.supplier_origin:
        item_origin = accessory.supplier_origin
    else:
        item_origin = 'Local'

    print(item_origin)
    tna_calculation = tna_models.TnaCalulations.objects.get(item_type = 'accessories', item_origin = item_origin)

    #material_production
    #req days production
    try:
        accessory_object = tna_models.AccessoriesTNAStatus.objects.get(accessories=accessory, lot=lot)
    except:
        accessory_object= None
    if accessory_object:
       
        #material_production
        req_days = int(tna_calculation.material_production_req_days)
        warning_days = int(tna_calculation.material_production_warning_days)
        deadline_day = int(tna_calculation.material_production_deadline)
        
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        db_mat_status = accessory_object.material_production 
        db_transit_status = accessory_object.material_transit
        db_inventory_status = accessory_object.inventory_status
        if req_date>=accessory_object.mat_production_date:
            mat_warning_type = 'normal'
            mat_production_date = accessory_object.mat_production_date
        elif req_date<accessory_object.mat_production_date<=warning_date:
            mat_warning_type = 'warning'
            mat_production_date = accessory_object.mat_production_date

        elif warning_date<accessory_object.mat_production_date<=deadline_date:
            mat_warning_type = 'deadline'
            mat_production_date = accessory_object.mat_production_date

        elif accessory_object.mat_production_date>deadline_date:
            mat_warning_type = 'expired'
            mat_production_date = accessory_object.mat_production_date

        #mat transit
        req_days = int(tna_calculation.material_transit_req_days)
        warning_days = int(tna_calculation.material_transit_warning_days)
        deadline_day = int(tna_calculation.material_transit_deadline)
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        if req_date>=accessory_object.mat_transit_date:
            transit_warning_type = 'normal'
            transit_date = accessory_object.mat_transit_date
        elif req_date<accessory_object.mat_transit_date<=warning_date:
            transit_warning_type = 'warning'
            transit_date = accessory_object.mat_transit_date

        elif warning_date<accessory_object.mat_transit_date<=deadline_date:
            transit_warning_type = 'deadline'
            transit_date = accessory_object.mat_transit_date

        elif accessory_object.mat_transit_date>deadline_date:
            transit_warning_type = 'expired'
            transit_date = accessory_object.mat_transit_date

        #inventory
        req_days = int(tna_calculation.inventory_req_days)
        warning_days = int(tna_calculation.inventory_warning_days)
        deadline_day = int(tna_calculation.inventory_deadline)
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        if req_date>=accessory_object.inventory_date:
            inventory_warning_type = 'normal'
            inventory_date = accessory_object.inventory_date
        elif req_date<accessory_object.inventory_date<=warning_date:
            inventory_warning_type = 'warning'
            inventory_date = accessory_object.inventory_date

        elif warning_date<accessory_object.inventory_date<=deadline_date:
            inventory_warning_type = 'deadline'
            inventory_date = accessory_object.inventory_date

        elif accessory_object.inventory_date>deadline_date:
            inventory_warning_type = 'expired'
            inventory_date = accessory_object.inventory_date


    else:
    
        req_days = int(tna_calculation.material_production_req_days)
        warning_days = int(tna_calculation.material_production_warning_days)
        deadline_day = int(tna_calculation.material_production_deadline)
        current_date = date.today()
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        db_mat_status = None
        db_transit_status = None
        db_inventory_status = None
        if req_date>=current_date:
            mat_warning_type = 'normal'
            mat_production_date = req_date
            
        elif req_date<current_date<=warning_date:
            mat_warning_type = 'warning'
            mat_production_date = warning_date

        elif warning_date<current_date<=deadline_date:
            mat_warning_type = 'deadline'
            mat_production_date = deadline_date

        elif current_date>deadline_date:
            mat_warning_type = 'expired'
            mat_production_date = deadline_date

        #mat transit
        req_days = int(tna_calculation.material_transit_req_days)
        warning_days = int(tna_calculation.material_transit_warning_days)
        deadline_day = int(tna_calculation.material_transit_deadline)
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        if req_date>=current_date:
            transit_warning_type = 'normal'
            transit_date = req_date
        elif req_date<current_date<=warning_date:
            transit_warning_type = 'warning'
            transit_date = warning_date

        elif warning_date<current_date<=deadline_date:
            transit_warning_type = 'deadline'
            transit_date = deadline_date

        elif current_date>deadline_date:
            transit_warning_type = 'expired'
            transit_date = deadline_date

        #inventory
        req_days = int(tna_calculation.inventory_req_days)
        warning_days = int(tna_calculation.inventory_warning_days)
        deadline_day = int(tna_calculation.inventory_deadline)
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        if req_date>=current_date:
            inventory_warning_type = 'normal'
            inventory_date = req_date
        elif req_date<current_date<=warning_date:
            inventory_warning_type = 'warning'
            inventory_date = warning_date

        elif warning_date<current_date<=deadline_date:
            inventory_warning_type = 'deadline'
            inventory_date = deadline_date

        elif current_date>deadline_date:
            inventory_warning_type = 'expired'
            inventory_date = deadline_date

       

    #action--create or update
    
    try:
        material_status = tna_models.AccessoriesTNAStatus.objects.get(accessories= accessory, lot=lot)
        is_status_exist = True
        material_id = material_status.id
    except:
        is_status_exist = False
        material_id = accessory.id

    #material_approvals
    try:
        material_approval_status = material_approvals_models.AccessoryOrderCheckLists.objects.filter(item=accessory,buyer_status='Approved')[0]
    except:
        material_approval_status = False

    if material_approval_status:
        req_days = int(tna_calculation.material_approval_req_days)
        warning_days = int(tna_calculation.material_approval_warning_days)
        deadline_day = int(tna_calculation.material_approval_deadline)
        
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        db_mat_approval_status = 'approved' 

        
        if req_date>=material_approval_status.buyer_feedback_date:
            approval_warning_type = 'normal'
            mat_approval_date = material_approval_status.buyer_feedback_date
        elif req_date<material_approval_status.buyer_feedback_date<=warning_date:
            approval_warning_type = 'warning'
            mat_approval_date = material_approval_status.buyer_feedback_date
        elif warning_date<material_approval_status.buyer_feedback_date<=deadline_date:
            approval_warning_type = 'deadline'
            mat_approval_date = material_approval_status.buyer_feedback_date

        elif material_approval_status.buyer_feedback_date>deadline_date:
            approval_warning_type = 'expired'
            mat_approval_date = material_approval_status.buyer_feedback_date

    else:
        req_days = int(tna_calculation.material_approval_req_days)
        warning_days = int(tna_calculation.material_approval_warning_days)
        deadline_day = int(tna_calculation.material_approval_deadline)
        
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        db_mat_approval_status = False

        current_date = date.today()
        
        if req_date>=current_date:
            approval_warning_type = 'normal'
            mat_approval_date = req_date
        elif req_date<current_date<=warning_date:
            approval_warning_type = 'warning'
            mat_approval_date = warning_date
        elif warning_date<current_date<=deadline_date:
            approval_warning_type = 'deadline'
            mat_approval_date = deadline_date

        elif current_date>deadline_date:
            approval_warning_type = 'expired'
            mat_approval_date = deadline_date





    return {
        'mat_production_date':  mat_production_date,
        'mat_warning_type':mat_warning_type,
        'transit_warning_type':transit_warning_type,
        "transit_date":transit_date,
        'inventory_warning_type':inventory_warning_type,
        'inventory_date':inventory_date,
        # "production_warning_type":production_warning_type,
        # 'production_date':production_date,
        'is_status_exist':is_status_exist,
        'material_id':material_id,
        'db_mat_status':db_mat_status,
        'db_transit_status':db_transit_status,
        'db_inventory_status': db_inventory_status,
        'mat_approval_date':  mat_approval_date ,
        'approval_warning_type':approval_warning_type,
        'db_mat_approval_status':db_mat_approval_status


        

    }

def fabric_status(fabric, lot):
    if fabric.mill_origin:
        item_origin = fabric.mill_origin
    else:
        item_origin = 'Local'

    # print(item_origin)
    tna_calculation = tna_models.TnaCalulations.objects.get(item_type = 'fabrics', item_origin = item_origin)

    # #material_production
    # #req days production
    try:
        fabric_object = tna_models.FabricTNAStatus.objects.get(fabric=fabric, lot=lot)
    except:
        fabric_object= None
    if fabric_object:
       
        #material_production
        req_days = int(tna_calculation.material_production_req_days)
        warning_days = int(tna_calculation.material_production_warning_days)
        deadline_day = int(tna_calculation.material_production_deadline)
        
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        db_mat_status = fabric_object.material_production 
        db_transit_status = fabric_object.material_transit
        db_inventory_status = fabric_object.inventory_status
        if req_date>=fabric_object.mat_production_date:
            mat_warning_type = 'normal'
            mat_production_date = fabric_object.mat_production_date
        elif req_date<fabric_object.mat_production_date<=warning_date:
            mat_warning_type = 'warning'
            mat_production_date = fabric_object.mat_production_date

        elif warning_date<fabric_object.mat_production_date<=deadline_date:
            mat_warning_type = 'deadline'
            mat_production_date = fabric_object.mat_production_date

        elif fabric_object.mat_production_date>deadline_date:
            mat_warning_type = 'expired'
            mat_production_date = fabric_object.mat_production_date

    #     #mat transit
        req_days = int(tna_calculation.material_transit_req_days)
        warning_days = int(tna_calculation.material_transit_warning_days)
        deadline_day = int(tna_calculation.material_transit_deadline)
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        if req_date>=fabric_object.mat_transit_date:
            transit_warning_type = 'normal'
            transit_date = fabric_object.mat_transit_date
        elif req_date<fabric_object.mat_transit_date<=warning_date:
            transit_warning_type = 'warning'
            transit_date = fabric_object.mat_transit_date

        elif warning_date<fabric_object.mat_transit_date<=deadline_date:
            transit_warning_type = 'deadline'
            transit_date = fabric_object.mat_transit_date

        elif fabric_object.mat_transit_date>deadline_date:
            transit_warning_type = 'expired'
            transit_date = fabric_object.mat_transit_date

    #     #inventory
        req_days = int(tna_calculation.inventory_req_days)
        warning_days = int(tna_calculation.inventory_warning_days)
        deadline_day = int(tna_calculation.inventory_deadline)
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        if req_date>=fabric_object.inventory_date:
            inventory_warning_type = 'normal'
            inventory_date = fabric.inventory_date
        elif req_date<fabric_object.inventory_date<=warning_date:
            inventory_warning_type = 'warning'
            inventory_date = fabric_object.inventory_date

        elif warning_date<fabric_object.inventory_date<=deadline_date:
            inventory_warning_type = 'deadline'
            inventory_date = fabric_object.inventory_date

        elif fabric_object.inventory_date>deadline_date:
            inventory_warning_type = 'expired'
            inventory_date = fabric_object.inventory_date


    else:
    
        req_days = int(tna_calculation.material_production_req_days)
        warning_days = int(tna_calculation.material_production_warning_days)
        deadline_day = int(tna_calculation.material_production_deadline)
        current_date = date.today()
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        db_mat_status = None
        db_transit_status = None
        db_inventory_status = None
        if req_date>=current_date:
            mat_warning_type = 'normal'
            mat_production_date = req_date
            
        elif req_date<current_date<=warning_date:
            mat_warning_type = 'warning'
            mat_production_date = warning_date

        elif warning_date<current_date<=deadline_date:
            mat_warning_type = 'deadline'
            mat_production_date = deadline_date

        elif current_date>deadline_date:
            mat_warning_type = 'expired'
            mat_production_date = deadline_date

        #mat transit
        req_days = int(tna_calculation.material_transit_req_days)
        warning_days = int(tna_calculation.material_transit_warning_days)
        deadline_day = int(tna_calculation.material_transit_deadline)
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        if req_date>=current_date:
            transit_warning_type = 'normal'
            transit_date = req_date
        elif req_date<current_date<=warning_date:
            transit_warning_type = 'warning'
            transit_date = warning_date

        elif warning_date<current_date<=deadline_date:
            transit_warning_type = 'deadline'
            transit_date = deadline_date

        elif current_date>deadline_date:
            transit_warning_type = 'expired'
            transit_date = deadline_date

        #inventory
        req_days = int(tna_calculation.inventory_req_days)
        warning_days = int(tna_calculation.inventory_warning_days)
        deadline_day = int(tna_calculation.inventory_deadline)
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        if req_date>=current_date:
            inventory_warning_type = 'normal'
            inventory_date = req_date
        elif req_date<current_date<=warning_date:
            inventory_warning_type = 'warning'
            inventory_date = warning_date

        elif warning_date<current_date<=deadline_date:
            inventory_warning_type = 'deadline'
            inventory_date = deadline_date

        elif current_date>deadline_date:
            inventory_warning_type = 'expired'
            inventory_date = deadline_date

       

    # #action--create or update
    
    try:
        material_status = tna_models.FabricTNAStatus.objects.get(fabric= fabric, lot=lot)
        is_status_exist = True
        material_id = material_status.id
    except:
        is_status_exist = False
        material_id = fabric.id

    #material_approvals
    try:
        material_approval_status = material_approvals_models.FabricOrderCheckLists.objects.filter(item=fabric,buyer_status='Approved')[0]
    except:
        material_approval_status = False

    if material_approval_status:
        req_days = int(tna_calculation.material_approval_req_days)
        warning_days = int(tna_calculation.material_approval_warning_days)
        deadline_day = int(tna_calculation.material_approval_deadline)
        
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        db_mat_approval_status = 'approved' 

        
        if req_date>=material_approval_status.buyer_feedback_date:
            approval_warning_type = 'normal'
            mat_approval_date = material_approval_status.buyer_feedback_date
        elif req_date<material_approval_status.buyer_feedback_date<=warning_date:
            approval_warning_type = 'warning'
            mat_approval_date = material_approval_status.buyer_feedback_date
        elif warning_date<material_approval_status.buyer_feedback_date<=deadline_date:
            approval_warning_type = 'deadline'
            mat_approval_date = material_approval_status.buyer_feedback_date

        elif material_approval_status.buyer_feedback_date>deadline_date:
            approval_warning_type = 'expired'
            mat_approval_date = material_approval_status.buyer_feedback_date

    else:
        req_days = int(tna_calculation.material_approval_req_days)
        warning_days = int(tna_calculation.material_approval_warning_days)
        deadline_day = int(tna_calculation.material_approval_deadline)
        
        req_date = lot.shipment_date - timedelta(days=req_days)
        warning_date = lot.shipment_date - timedelta(days=warning_days)
        deadline_date = lot.shipment_date - timedelta(days=deadline_day)
        db_mat_approval_status = False

        current_date = date.today()
        
        if req_date>=current_date:
            approval_warning_type = 'normal'
            mat_approval_date = req_date
        elif req_date<current_date<=warning_date:
            approval_warning_type = 'warning'
            mat_approval_date = warning_date
        elif warning_date<current_date<=deadline_date:
            approval_warning_type = 'deadline'
            mat_approval_date = deadline_date

        elif current_date>deadline_date:
            approval_warning_type = 'expired'
            mat_approval_date = deadline_date





    return {
        'mat_production_date':  mat_production_date,
        'mat_warning_type':mat_warning_type,
        'transit_warning_type':transit_warning_type,
        "transit_date":transit_date,
        'inventory_warning_type':inventory_warning_type,
        'inventory_date':inventory_date,
        # "production_warning_type":production_warning_type,
        # 'production_date':production_date,
        'is_status_exist':is_status_exist,
        'material_id':material_id,
        'db_mat_status':db_mat_status,
        'db_transit_status':db_transit_status,
        'db_inventory_status': db_inventory_status,
        'mat_approval_date':  mat_approval_date ,
        'approval_warning_type':approval_warning_type,
        'db_mat_approval_status':db_mat_approval_status


        

    }

def tna_index(request):
    tna_report = []
    currentMonth = datetime.now().month
    if request.user.is_superuser == True:
        lots=lot_number_models.LotNumbers.objects.all()
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        lots=lot_number_models.LotNumbers.objects.filter(mother_organization__id = request.user.mother_organization.id)
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        lots=lot_number_models.LotNumbers.objects.filter(sister_organization_id__id=request.user.sister_organization.id)
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        lots=lot_number_models.LotNumbers.objects.filter(purchase_number__style__team__id__in=list(teams))
    # lots = lot_number_models.LotNumbers.objects.all()
    for lot in lots:
        temp_mat_dict ={}
        accessories = accessory_models.AccesoriesMaterials.objects.filter(style= lot.purchase_number.style)
        accessories_list = []
        for item in accessories:
            # [item, material_approval, material production]
            
            # accessories_list.append([item,"approved",'20-11-2021','2-3-2022','5-05-2023','5-05-2023'])
            acc_status = accessory_status(item, lot)
            accessories_list.append({
                "item":item,
                'item_type':'accessories',
                
                'mat_production_date':  acc_status['mat_production_date'],
                'mat_warning_type':acc_status['mat_warning_type'],
                'transit_warning_type':acc_status['transit_warning_type'],
                "transit_date":acc_status['transit_date'],
                'inventory_warning_type':acc_status['inventory_warning_type'],
                'inventory_date':acc_status['inventory_date'],
                'is_status_exist':acc_status['is_status_exist'],
                'material_id':acc_status['material_id'],
                'db_mat_status':acc_status['db_mat_status'],
                'db_transit_status':acc_status['db_transit_status'],
                'db_inventory_status': acc_status['db_inventory_status'],
                'mat_approval_date': acc_status['mat_approval_date'],
                'approval_warning_type':acc_status['approval_warning_type'],
                'db_mat_approval_status':acc_status['db_mat_approval_status']

            
                })
            
        fabrics = fabric_models.FabricMaterials.objects.filter(style = lot.purchase_number.style)
        fabric_list = []
        for item in fabrics:
            fab_status = fabric_status(item, lot)
            fabric_list.append(
                {
                "item":item,
                'item_type': 'fabric',
                'mat_production_date':  fab_status['mat_production_date'],
                'mat_warning_type':fab_status['mat_warning_type'],
                'transit_warning_type':fab_status['transit_warning_type'],
                "transit_date":fab_status['transit_date'],
                'inventory_warning_type':fab_status['inventory_warning_type'],
                'inventory_date':fab_status['inventory_date'],
                'is_status_exist':fab_status['is_status_exist'],
                'material_id':fab_status['material_id'],
                'db_mat_status':fab_status['db_mat_status'],
                'db_transit_status':fab_status['db_transit_status'],
                'db_inventory_status': fab_status['db_inventory_status'],
                'mat_approval_date': fab_status['mat_approval_date'],
                'approval_warning_type':fab_status['approval_warning_type'],
                'db_mat_approval_status':fab_status['db_mat_approval_status']

            
                }

            )
        #production start date && Shipment ----- > Static System

        production_start_date_req =lot.shipment_date - timedelta(days=60)
        production_start_date_warning =lot.shipment_date - timedelta(days=50)
        production_start_date_deadline =lot.shipment_date - timedelta(days=45)
        tna_status_id  = 0
        try:
            tna_lot_status = tna_models.TNAStatus.objects.get(lot=lot)
            tna_status_id =tna_lot_status.id
        except:
            tna_lot_status = False
        db_shipment_status =False
        if tna_lot_status:
            shipment_date = tna_lot_status.shipment_date
            db_production_status = tna_lot_status.production_status
            db_shipment_status = tna_lot_status.shipment_status
            if shipment_date>lot.shipment_date:
                shipment_warning = 'expired'
                
            else:
                shipment_warning = 'normal'

                
            if production_start_date_req>=tna_lot_status.production_start_date:
                production_warning_type = 'normal'
                production_date = tna_lot_status.production_start_date
            elif production_start_date_req<tna_lot_status.production_start_date<=production_start_date_req:
                production_warning_type = 'warning'
                production_date = tna_lot_status.production_start_date

            elif production_start_date_warning<tna_lot_status.production_start_date<=production_start_date_deadline:
                production_warning_type = 'deadline'
                production_date = tna_lot_status.production_start_date

            elif tna_lot_status.production_start_date>production_start_date_deadline:
                production_warning_type = 'expired'
                production_date = tna_lot_status.production_start_date



        else:
            shipment_date = lot.shipment_date

        
            current_date = date.today()
            db_production_status = False

            if current_date>shipment_date:
                  shipment_warning = 'expired'
            else:
                shipment_warning = 'normal'

            
            if production_start_date_req>=current_date:
                production_warning_type = 'normal'
                production_date = production_start_date_req
            elif production_start_date_req<current_date<=production_start_date_req:
                production_warning_type = 'warning'
                production_date = production_start_date_req

            elif production_start_date_warning<current_date<=production_start_date_deadline:
                production_warning_type = 'deadline'
                production_date = production_start_date_deadline

            elif current_date>production_start_date_deadline:
                production_warning_type = 'expired'
                production_date = production_start_date_deadline
            
        # is_lot_status_exist = False
        # status_id = 0
        # if tna_models.TNAStatus.objects.filter(lot=lot).exists():
        #     is_lot_status_exist = True
        #     status_id = tna_models.TNAStatus.objects.get(lot=lot).id
        
        temp_dict = {
            'style': lot.purchase_number.style,
            'po': lot.purchase_number,
          
            'lot': {
                
                'lot_number': lot,
                'is_lot_status_exist': tna_lot_status,
                'status_id': tna_status_id,
                'shipment_date':shipment_date,
                'production_date':production_date,
                'production_warning_type':production_warning_type,               
                'mat_len': len(accessories_list+fabric_list),
                'material': accessories_list+fabric_list,
                'db_production_status':db_production_status,
                "db_shipment_status":db_shipment_status,
                'shipment_warning':shipment_warning,               
            }
        }
        tna_report.append(temp_dict)
    context = {
        'tna_report': tna_report
    }

    return render(request, 'merchant_app/tna/index.html',context)

def tna_status_create_view(request,id):

    # try:
    #     instance = tna_models.TNAStatus.objects.get(id=id)
    # except:
    #     instance = None
    tna_status_form = tna_forms.TnaStatusCreateUpdateForm()
    if request.method =="POST":
        tna_status_form = tna_forms.TnaStatusCreateUpdateForm(request.POST)
        print("tna_status_form",tna_status_form.errors)
        if tna_status_form.is_valid():           
            status = tna_status_form.save(commit=False)
            status.lot_id = id
            status.save()
            return redirect('tna_index')
        else:
            print(tna_status_form.errors)

    context={
        'form':tna_status_form
    }
    return render(request, 'merchant_app/tna/status_create_update.html', context)

def tna_status_update_view(request,id):
    

    
    instance = tna_models.TNAStatus.objects.get(id=id)

    tna_status_form = tna_forms.TnaStatusCreateUpdateForm(instance=instance)
    if request.method =="POST":
        tna_status_form = tna_forms.TnaStatusCreateUpdateForm(request.POST, instance=instance)
        if tna_status_form.is_valid():           
            status = tna_status_form.save(commit=False)
            status.lot_id = id
            status.save()
            return redirect('tna_index')
        else:
            print(tna_status_form.errors)

    context={
        'form':tna_status_form
    }
    return render(request, 'merchant_app/tna/status_create_update.html', context)

def tna_accessories_status_create_view(request,id, lot):

    # try:
    #     instance = tna_models.TNAStatus.objects.get(id=id)
    # except:
    #     instance = None
    tna_status_form = tna_forms.TNAAccessoriesStatusCreateUpdateForm()
    if request.method =="POST":
        tna_status_form = tna_forms.TNAAccessoriesStatusCreateUpdateForm(request.POST)
        if tna_status_form.is_valid():           
            status = tna_status_form.save(commit=False)
            status.accessories_id = id
            status.lot_id = lot
            status.save()
            return redirect('tna_index')
           
        else:
            print(tna_status_form.errors)

    context={
        'form':tna_status_form
    }
    return render(request, 'merchant_app/tna/accessories_status_create_update.html', context)

def tna_accessories_status_update_view(request,id):

  
    instance = tna_models.AccessoriesTNAStatus.objects.get(id=id)
   
    tna_status_form = tna_forms.TNAAccessoriesStatusCreateUpdateForm(instance=instance)
    if request.method =="POST":
        tna_status_form = tna_forms.TNAAccessoriesStatusCreateUpdateForm(request.POST, instance=instance)
        if tna_status_form.is_valid():           
            status = tna_status_form.save(commit=False)           
            status.save()
            return redirect('tna_index')
        else:
            print(tna_status_form.errors)

    context={
        'form':tna_status_form
    }
    return render(request, 'merchant_app/tna/accessories_status_create_update.html', context)


#fabric status create

def tna_fabric_status_create_view(request,id, lot):

    # try:
    #     instance = tna_models.TNAStatus.objects.get(id=id)
    # except:
    #     instance = None
    tna_status_form = tna_forms.TNAFabricsStatusCreateUpdateForm()
    if request.method =="POST":
        tna_status_form = tna_forms.TNAFabricsStatusCreateUpdateForm(request.POST)
        if tna_status_form.is_valid():           
            status = tna_status_form.save(commit=False)
            status.fabrics_id = id
            status.lot_id = lot
            status.save()
            return redirect('tna_index')
           
        else:
            print(tna_status_form.errors)

    context={
        'form':tna_status_form
    }
    return render(request, 'merchant_app/tna/accessories_status_create_update.html', context)

def tna_fabric_status_update_view(request,id):

  
    instance = tna_models.AccessoriesTNAStatus.objects.get(id=id)
   
    tna_status_form = tna_forms.TNAFabricsStatusCreateUpdateForm(instance=instance)
    if request.method =="POST":
        tna_status_form = tna_forms.TNAFabricsStatusCreateUpdateForm(request.POST, instance=instance)
        if tna_status_form.is_valid():           
            status = tna_status_form.save(commit=False)           
            status.save()
            return redirect('tna_index')
           
        else:
            print(tna_status_form.errors)

    context={
        'form':tna_status_form
    }
    return render(request, 'merchant_app/tna/accessories_status_create_update.html', context)
