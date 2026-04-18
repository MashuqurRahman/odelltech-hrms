from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from merchant_app.models import lot_number_models, merchant_team_user_models, style_models, purchase_order_models,quotations_models,fabric_models,accessory_models,wash_models,print_models,cm_models,commercial_and_other_models,embroidery_models,accessory_unit_models,supplier_models,material_test_models,terms_condition_models,budget_models
from hr_app.models import employee_models
from django.contrib import messages
from merchant_app.forms import quotations_forms
import calendar;
import time;
from ..views import global_function

from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.template.loader import get_template

from django.core.exceptions import ValidationError
from django.db import transaction
from django.core.exceptions import ValidationError

def menubar_fixed_contents(pk):
    quotation_list=quotations_models.Quotations.objects.get(id=pk)
    style_list=quotations_models.QuotationStyles.objects.filter(quotation=quotation_list)

    return {
        'quotation_list':quotation_list,
        'style_list': style_list
    }



@login_required
def quotation_create_views(request):
    
    
    
    if request.method == 'POST':
        form = quotations_forms.QuotationCreateForm(request.POST)
        if request.user.is_superuser == True:
            form.fields['style'].queryset =style_models.Styles.objects.all()
        
        elif request.user.marchant_user_type == 'merchant_mother_admin':
            form.fields['style'].queryset =style_models.Styles.objects.filter( mother_organization__id = request.user.mother_organization.id)
        
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['style'].queryset =style_models.Styles.objects.filter( sister_organization__id = request.user.sister_organization.id)
        
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
            form.fields['style'].queryset =style_models.Styles.objects.filter( team__id__in=list(teams))
            
        if form.is_valid():
            style_list=list(request.POST.getlist('style'))
            team_style=style_models.Styles.objects.get(id=style_list[0])
            gmt = time.gmtime()
            ts = calendar.timegm(gmt)
            try:
                with transaction.atomic():
                    form = form.save(commit=False)
                    
                    form.mother_organization=request.user.mother_organization
                    form.sister_organization=request.user.sister_organization
                    form.branch=request.user.branch
                    form.team=team_style.team
                    form.created_by = request.user
                    instance=form.save()
                
                    # LastInsertId = (quotations_models.Quotations.objects.last()).id
                    LastInsertId = form.id
                    quotation_id=quotations_models.Quotations.objects.get(id=LastInsertId)
                    if budget_models.Budgets.objects.filter(style__id__in=style_list).exists():
                        error_style_list=[]
                        styles = budget_models.Budgets.objects.filter(style__id__in=style_list)
                        for item in styles:
                            error_style_list.append(item.style)
                        
                    
                        if len(error_style_list)==0:
                            pass
                        else:
                            raise ValidationError('Budgeted Style Can not be added for Quotation.Budgeted styles are {}'.format(error_style_list))
             

                
                    for style in style_list:
                        
                                get_style=style_models.Styles.objects.get(id=style)
                                quotations_style=quotations_models.QuotationStyles.objects.create(style_id=get_style.id,entry_provider_user=get_style.entry_provider_user,quotation=quotation_id,style_number=get_style.style_number,mode_of_price=get_style.mode_of_price,style_description=get_style.style_description,season=get_style.season,brand=get_style.brand,buyer=get_style.buyer,ex_factory=get_style.ex_factory,inquiry_recevie_date=get_style.inquiry_recevie_date,buyer_target_price=get_style.buyer_target_price,revised_date=get_style.revised_date,factory=get_style.factory,remarks=get_style.remarks,agent=get_style.agent,consumption=get_style.consumption,minimarker=get_style.minimarker,techpack=get_style.techpack,is_user_lock=get_style.is_user_lock,original_sample_recevied_status=get_style.original_sample_recevied_status,sample_approval_status=get_style.sample_approval_status,sample_submit_status=get_style.sample_submit_status,costing_submit_status=get_style.costing_submit_status,costing_approval_status=get_style.costing_approval_status,budget_approval_status=get_style.budget_approval_status,costing_rejection_comment=get_style.costing_rejection_comment,is_lock=get_style.is_lock,is_material_submit=get_style.is_material_submit,is_cost_submit_status='Not Submit',team=get_style.team,mother_organization=get_style.mother_organization,sister_organization=get_style.sister_organization,branch=get_style.branch,department=get_style.department,year=get_style.year,production_factory=get_style.production_factory ,approx_quantity=get_style.approx_quantity,moq=get_style.moq,spec_sheet=get_style.spec_sheet,folding_method=get_style.folding_method)
                                fabric_list=fabric_models.FabricMaterials.objects.filter(style=get_style)
                                for fabric in fabric_list:
                                    # try:
                                        fabric_cost=fabric_models.FabricsCostings.objects.get(fabric__id=fabric.id,style__id=get_style.id)
                                        fabric_quotation=quotations_models.QuotationFabrics.objects.create(fabric_application=fabric.fabric_application,style=quotations_style,fabric=fabric.fabric,mill_name=fabric.mill_name,mill_type=fabric.mill_type,mill_origin=fabric.mill_origin,cuttable_width=fabric.cuttable_width,unit=fabric.unit,consumption=fabric.consumption,wastage=fabric.wastage,created_by_employee=fabric.created_by_employee,create_by_user=request.user,updated_by_user=fabric.updated_by_user,mother_organization=fabric.mother_organization,sister_organization=fabric.sister_organization,branch=fabric.branch,department=fabric.department,cost_per_unit=fabric_cost.cost_per_unit)
                                    # except:
                                    #     continue
                                        # total_uses=fabric.total_uses,total_cost=fabric_cost.total_cost
                                accesories_list=accessory_models.AccesoriesMaterials.objects.filter(style=get_style)
                                for accesories in accesories_list:
                                    # try:
                                        accesories_cost=accessory_models.AccessoryCostings.objects.get(accessory=accesories,style__id=get_style.id)
                                        accesories_quotation=quotations_models.QuotationAccesories.objects.create(
                                            style=quotations_style,accesory=accesories.accesory,supplier=accesories.supplier,supplier_type=accesories.supplier_type,supplier_origin=accesories.supplier_origin,material_description=accesories.material_description,unit=accesories.unit,consumption=accesories.consumption,wastage=accesories.wastage,created_by_employee=accesories.created_by_employee,create_by_user=accesories.create_by_user,updated_by_user=accesories.updated_by_user,department=accesories.department,mother_organization=accesories.mother_organization,sister_organization=accesories.sister_organization,branch=accesories.branch,cost_per_unit=accesories_cost.cost_per_unit
                                        )
                                    # except:
                                    #     continue
                                    # total_uses=accesories.total_uses,total_cost=accesories_cost.total_cost
                                wash_list=wash_models.Washings.objects.filter(style=get_style)
                                for wash in wash_list:
                                    try:
                                        wash_cost=wash_models.WashingCosts.objects.get(style__id=get_style.id,washing__id=wash.id)
                                        quotations_wash=quotations_models.QuotationWashings.objects.create(
                                            style=quotations_style,name=wash.name,plant_type=wash.plant_type,plant_origin=wash.plant_origin,process_details=wash.process_details,created_by_employee=wash.created_by_employee,create_by_user=wash.create_by_user,updated_by_user=wash.updated_by_user,department=wash.department,mother_organization=wash.mother_organization,sister_organization=wash.sister_organization,branch=wash.branch,process_cost=wash_cost.process_cost,d_crinkle=wash_cost.d_crinkle,whisker=wash_cost.whisker,destroy=wash_cost.destroy,sand_blasting=wash_cost.sand_blasting,pp_spray=wash_cost.pp_spray,tagging=wash_cost.tagging,other=wash_cost.other,over_dye=wash_cost.over_dye
                                        )
                                        # total_cost=wash_cost.total_cost
                                    except:
                                        continue

                                print_list=print_models.Prints.objects.filter(style__id=get_style.id)
                                for item in print_list:
                                    try:
                                        print_cost=print_models.PrintCosts.objects.get(style__id=get_style.id,print_object__id=item.id)
                                        quotations_print=quotations_models.QuotationPrints.objects.create(
                                            style=quotations_style,name=item.name,process_details=item.process_details,created_by_employee=item.created_by_employee,create_by_user=item.create_by_user,updated_by_user=item.updated_by_user,department=item.department,mother_organization=item.mother_organization,sister_organization=item.sister_organization,branch=item.branch,print_cost=print_cost.print_cost
                                        )
                                    except:
                                        continue
                                cm_list=cm_models.CMCosts.objects.filter(style__id=get_style.id)
                                for cm in cm_list:
                                    try:
                                        quotation_cm=quotations_models.QuotationCM.objects.create(
                                            style=quotations_style,smv=cm.smv,efficiency=cm.efficiency,number_of_machine=cm.number_of_machine,man_power=cm.man_power,
                                            target_production_per_minute=cm.target_production_per_minute,
                                            machine_cost_per_minute=cm.machine_cost_per_minute,
                                            others=cm.others,total_cost_per_gmts=cm.total_cost_per_gmts,
                                            created_by_employee=cm.created_by_employee,create_by_user=cm.create_by_user,
                                            updated_by_user=cm.updated_by_user,
                                            department=cm.department,mother_organization=cm.mother_organization,sister_organization=cm.sister_organization,branch=cm.branch
                                        )
                                    except:
                                        continue

                                CommercialAndOther_list=commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id=get_style.id)
                                for commercial in CommercialAndOther_list:
                                    try:
                                        quotation_commercial=quotations_models.QuotationCommercialAndOther.objects.create(
                                            style=quotations_style,agent_commision1=commercial.agent_commision1,agent_commision1_is_percent=commercial.agent_commision1_is_percent,agent_commision2=commercial.agent_commision2,agent_commision2_is_percent=commercial.agent_commision2_is_percent,commercial_cost=commercial.commercial_cost,commercial_cost_is_percent=commercial.commercial_cost_is_percent,profit_margin=commercial.profit_margin,profit_margin_is_percent=commercial.profit_margin_is_percent,freight=commercial.freight,insurance=commercial.insurance,duty=commercial.duty,duty_is_percent=commercial.duty_is_percent,remarks=commercial.remarks,others=commercial.others,courier_cost=commercial.courier_cost,created_by_employee=commercial.created_by_employee,create_by_user=commercial.create_by_user,updated_by_user=commercial.updated_by_user,department=commercial.department,mother_organization=commercial.mother_organization,sister_organization=commercial.sister_organization,branch=commercial.branch
                                        )
                                    except:
                                        continue
                                embroideries_list=embroidery_models.Embroideries.objects.filter(style__id=get_style.id)
                                for embroideries in embroideries_list:
                                    try:
                                        embroideries_cost=embroidery_models.EmbroideryCosts.objects.get(style__id=get_style.id,embroidery=embroideries)
                                        quotation_embroideries=quotations_models.QuotationEmbroideries.objects.create(
                                            style=quotations_style,name=embroideries.name,process_details=embroideries.process_details,created_by_employee=embroideries.created_by_employee,create_by_user=embroideries.create_by_user,updated_by_user=embroideries.updated_by_user,
                                            department=embroideries.department,mother_organization=embroideries.mother_organization,sister_organization=embroideries.sister_organization,branch=embroideries.branch, embroidery_cost =  embroideries_cost. embroidery_cost
                                        )
                                    except:
                                        continue
                                    # embroidery_cost=embroideries.embroidery_cost
                                material_test_list=material_test_models.MaterialTestCosts.objects.filter(style__id=get_style.id)             
                                for test in material_test_list:
                                    # try:
                                        
                                        quotation_material_test=quotations_models.QuotationMaterialTests.objects.create(
                                            style=quotations_style,fabric_test_description=test.fabric_test_description,
                                            fabric_test_cost = test.fabric_test_cost, trim_test_description=test. trim_test_description,
                                            trim_test_cost=test.trim_test_cost,thread_test_description=test.thread_test_description,
                                            wash_test_description=test.wash_test_description,wash_test_cost=test.wash_test_cost,embroidery_test_description=test.embroidery_test_description,embroidery_test_cost=test.embroidery_test_cost,print_test_description=test.print_test_description,print_test_cost=test.print_test_cost,total_cost_per_gmts=test.total_cost_per_gmts,created_by_employee=test.created_by_employee,create_by_user=test.create_by_user,mother_organization=test.mother_organization,sister_organization=test.sister_organization

                                        )
                                messages.success(request, 'Quotation created')
            except Exception as e:
                    messages.error(request, 'Quotation Not Created. Error {} '.format(e), )
                    
                        


            
            return redirect('quotation-index')
        
        # else:
        #     messages.error(request, 'Error: Purchase order is not created due to wrong type of information entry')
        #     return redirect('merchant_purchase_order_index')
            
    form = quotations_forms.QuotationCreateForm()
    if request.user.is_superuser == True:
        form.fields['style'].queryset =style_models.Styles.objects.all()
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        form.fields['style'].queryset =style_models.Styles.objects.filter( mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['style'].queryset =style_models.Styles.objects.filter( sister_organization__id = request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        form.fields['style'].queryset =style_models.Styles.objects.filter( team__id__in=list(teams))
    
    context = {
        'form': form,
    }
    
    return render(request, 'merchant_app/quotation/index.html', context)

def quotation_create_index(request):
    
    quotation_list = []
    if request.user.is_superuser == True:   
        quotations=quotations_models.Quotations.objects.all().order_by('-id')
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        quotations=quotations_models.Quotations.objects.filter(mother_organization__id = request.user.mother_organization.id).order_by('-id')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        quotations=quotations_models.Quotations.objects.filter(sister_organization__id = request.user.sister_organization.id).order_by('-id') 
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        quotations=quotations_models.Quotations.objects.filter(team__id__in = list(teams)).order_by('-id') 
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    for quotation in quotations:
        style_quotations = quotations_models.QuotationStyles.objects.filter(quotation=quotation)
        temp=[]
        for style in style_quotations:
            temp.append(style)
        quotation_list.append([quotation,temp])

    
    context={
       'quotation_list':quotation_list, 
    }
    return render(request, 'merchant_app/quotation/quotation_index.html', context)

def quotation_index(request,pk):
    quotation_list=quotations_models.Quotations.objects.get(id=pk)
    style_list=quotations_models.QuotationStyles.objects.filter(quotation=quotation_list)
    context={
       'quotation_list':quotation_list, 
       'style_list':style_list,
    }
    return render(request, 'merchant_app/quotation/quotation.html', context)

def style_quotation_index(request,id,pk):
    quotation_id=pk
    style_id=id
    print("Quotation ID", quotation_id, 'Style Id', style_id)
    quotation_list=quotations_models.Quotations.objects.get(id=quotation_id)
    style_list=quotations_models.QuotationStyles.objects.filter(quotation=quotation_list)
    style=quotations_models.QuotationStyles.objects.get(id=style_id)
    # style_id=style.id
    costing_summary =  global_function.quotation_costing_summary_calculation(style_id)

    fabric_cost_list = quotations_models.QuotationFabrics.objects.filter(style__id=style_id)
    accessory_cost_list = quotations_models.QuotationAccesories.objects.filter(style__id=style_id)
    try:
        washing=quotations_models.QuotationWashings.objects.get(style__id=style_id)
    except:
        washing = None
    try:
        embroidery_cost_list=quotations_models.QuotationEmbroideries.objects.get(style__id=style_id)
    except:
       embroidery_cost_list=None
    try:
        print_cost_list=quotations_models.QuotationPrints.objects.get(style__id=style_id)
    except:
        print_cost_list=None
    try:
        cm_cost=quotations_models.QuotationCM.objects.get(style__id=style_id)
    except:
        cm_cost=None

    

    try:
        material_test_cost = quotations_models.QuotationMaterialTests.objects.get(style__id=style.id)
    except:
        material_test_cost =None

    fabric_description = {
            'commercial_and_other_cost': costing_summary['commercial_and_other_cost'],
            'total_fabric_cost': costing_summary['total_fabric_cost'],
            'total_washing_cost': costing_summary['total_washing_cost'],
            'total_accessory_cost': costing_summary['total_accessory_cost'],
            'total_cm_cost': costing_summary['total_cm_cost'],
            'commercial_cost': costing_summary['commercial_cost'],
            'profit_margin': costing_summary['profit_margin'],
            'agent_commision1': costing_summary['agent_commission1'],
            'agent_commision2': costing_summary['agent_commission2'],
            'duty': costing_summary['duty'],
            'commercial_and_other_cost': costing_summary['commercial_and_other_cost'],
            'fob': costing_summary['fob']+material_test_cost.total_test_cost if material_test_cost is not None else 0+costing_summary['courier_cost'] if costing_summary['courier_cost'] is not None else 0,
            'cif': costing_summary['cif']+ material_test_cost.total_test_cost if material_test_cost is not None else 0 +costing_summary['courier_cost'] if costing_summary['courier_cost'] is not None else 0,
            'cnf': costing_summary['cnf']+material_test_cost.total_test_cost if material_test_cost is not None else 0 +costing_summary['courier_cost'] if costing_summary['courier_cost'] is not None else 0,
            'landed_cost': costing_summary['landed_cost']+material_test_cost.total_test_cost if material_test_cost is not None else 0 +costing_summary['courier_cost'] if costing_summary['courier_cost'] is not None else 0,
            'courier_cost': costing_summary['courier_cost'],
            'grand_total_accessory_cost' : costing_summary['grand_total_accessory_cost']
        }
    
    context={
       'quotation_list':quotation_list, 
       'style_list':style_list,
       'style':style,
       'fabric_description':fabric_description,
       'fabric_cost_list':fabric_cost_list,
       'accessory_cost_list':accessory_cost_list,
       'washing':washing,
       'embroidery_cost_list':embroidery_cost_list if embroidery_cost_list is not None else None,
       'print_cost_list':print_cost_list,
       'cm_cost':cm_cost,
       'material_test_cost': material_test_cost,
       'quotation_id':quotation_id,
       'style_id':style_id,
       'material_test_cost_list':material_test_cost
    }
    return render(request, 'merchant_app/quotation/style_wise_qoutation.html', context)


@login_required
def style_quotation_style_update_view(request,quotation_id, style_id):
    style= quotations_models.QuotationStyles.objects.get(id=style_id)
    form = quotations_forms.QuotationStyleUpdateForm(instance=style)
    if request.method=="POST":
     
        form = quotations_forms.QuotationStyleUpdateForm(request.POST,instance=style)
        
        if form.is_valid():
            style = form.save(commit=False)
            style.updated_by_user = request.user
            style.save()
            return redirect('quotation-style-wise-preview',style_id,quotation_id)

        else:
            print("ERRORS", form.errors)
    context = {
        'form':form
    }


    
    return render(request, 'merchant_app/quotation/style_wise_qoutation_update.html',context)









@login_required
def style_quotation_fabric_update(request,quotation_id,style_id,id):
    fabric = quotations_models.QuotationFabrics.objects.get(id=id)
    update_form = quotations_forms.QuotationFabricUpdateForm(instance=fabric)
    if request.method == "POST":
        update_form = quotations_forms.QuotationFabricUpdateForm(request.POST, instance=fabric)

        if update_form.is_valid():
            fabric_instance = update_form.save(commit=False)
           
            fabric_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            fabric_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            fabric_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
                fabric_instance.updated_by_employee= employee.name_en

            except:
                employee = None
            fabric_instance.updated_by_user=request.user
            fabric_instance.save()
            messages.success(request, 'Success: fabric is updated')
            
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
        
        else:
   
            messages.error(request, 'Success: fabric is not updated.Error {}'.format(update_form.errors))
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)







    context = {
        'update_form': update_form
    }

    return render(request, 'merchant_app/quotation/fabric_update.html', context)


def style_quotation_fabric_create(request,quotation_id,style_id):
    style=quotations_models.QuotationStyles.objects.get(id=style_id)
    form = quotations_forms.QuotationFabricCreateForm()
    if request.method == "POST":
        form = quotations_forms.QuotationFabricCreateForm(request.POST)

        if form.is_valid():
            fabric_instance = form.save(commit=False)
            
            fabric_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            fabric_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            fabric_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            fabric_instance.style= style
            fabric_instance.updated_by_user=request.user
            try:
                fabric_instance.save()
                messages.success(request, 'Success: fabric is added')
            except Exception as e:
                messages.error(request, 'Warning. Fabric is not added. Errors {}'.format(e))
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
        else:
            print("Errors",form.errors)

    context = {
        'form': form
    }

    return render(request, 'merchant_app/quotation/fabric_create.html', context)

def style_quotation_accessory_update(request,quotation_id,style_id,id):
    accessory = quotations_models.QuotationAccesories.objects.get(id=id)
    update_form = quotations_forms.QuotationAccessoryUpdateForm(instance=accessory)
    update_form.fields['unit'].queryset= accessory_unit_models.AccessoryUnits.objects.filter(type=accessory.accesory.unit_type)
    
    if request.method == "POST":
        update_form = quotations_forms.QuotationAccessoryUpdateForm(request.POST, instance=accessory)

        if update_form.is_valid():
            accessory_instance = update_form.save(commit=False)
            print("Request User", request.user)
            accessory_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            accessory_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            accessory_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
                accessory_instance.updated_by_employee= employee.name_en

            except:
                employee = None
            
            accessory_instance.updated_by_user=request.user
            accessory_instance.save()
            
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
        else:
            print("ERRORS ",update_form.errors)
    context = {
        'update_form': update_form
    }

    return render(request, 'merchant_app/quotation/accessory_update.html', context)
def style_quotation_accessory_create(request,quotation_id,style_id):
    style=quotations_models.QuotationStyles.objects.get(id=style_id)
    form = quotations_forms.QuotationAccessoryCreateForm()

    if request.method == "POST":
        form = quotations_forms.QuotationAccessoryCreateForm(request.POST)

        if form.is_valid():
            accessory_instance = form.save(commit=False)
          
            accessory_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            accessory_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            accessory_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            accessory_instance.style= style
            accessory_instance.updated_by_user=request.user
            accessory_instance.save()
            messages.success(request, 'Success: accessory is added')
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
        
        else:
            print("errors", form.errors)
    context = {
        'form': form
    }

    return render(request, 'merchant_app/quotation/accessory_create.html', context)


def style_quotation_wash_update(request,quotation_id,style_id,id):
    wash = quotations_models.QuotationWashings.objects.get(id=id)
    update_form = quotations_forms.QuotationWashUpdateForm(instance=wash)
    update_form.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')
    if request.method == "POST":
        update_form = quotations_forms.QuotationWashUpdateForm(request.POST, instance=wash)

        if update_form.is_valid():
            wash_instance = update_form.save(commit=False)
            
            wash_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            wash_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            wash_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
                wash_instance.updated_by_employee= employee.name_en

            except:
                employee = None
            wash_instance.updated_by_user=request.user
            wash_instance.save()
            messages.success(request, 'Success: Wash cost is updated')

            
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
    context = {
        'update_form': update_form
    }

    return render(request, 'merchant_app/quotation/wash_update.html', context)


def style_quotation_wash_create(request,quotation_id,style_id):

    style=quotations_models.QuotationStyles.objects.get(id=style_id)
   
    form = quotations_forms.QuotationWashCreateForm()
    
    
    
    
    if request.method == "POST":
        
        form = quotations_forms.QuotationWashCreateForm(request.POST)

        if form.is_valid():
            wash_instance = form.save(commit=False)
            
            wash_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            wash_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            wash_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            wash_instance.style= style
            wash_instance.updated_by_user=request.user
            wash_instance.save()
            messages.success(request, 'Success: wash is added')
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
    context = {
        'form': form
    }

    return render(request, 'merchant_app/quotation/wash_create.html', context)

def style_quotation_print_create(request,quotation_id,style_id):
    style=quotations_models.QuotationStyles.objects.get(id=style_id)
    form = quotations_forms.QuotationCreatePrintCostForm()
    if request.method == "POST":
       
        form = quotations_forms.QuotationCreatePrintCostForm(request.POST)

        if form.is_valid():
            wash_instance = form.save(commit=False)
            
            wash_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            wash_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            wash_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            wash_instance.style= style
            wash_instance.updated_by_user=request.user
            try:
                wash_instance.save()
                messages.success(request, 'Success: print is added')
            except:
                messages.error(request, 'Error. Print Already Exist in this style')


            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
    context = {
        'form': form
    }

    return render(request, 'merchant_app/quotation/print_create.html', context)
def style_quotation_print_update(request,quotation_id,style_id,id):
    print_obj = quotations_models.QuotationPrints.objects.get(id=id)
    style=quotations_models.QuotationStyles.objects.get(id=style_id)
    form = quotations_forms.QuotationCreatePrintCostForm(instance=print_obj)
    if request.method == "POST":
        print('form',form.errors)
        form = quotations_forms.QuotationCreatePrintCostForm(request.POST,instance=print_obj)

        if form.is_valid():
            wash_instance = form.save(commit=False)
            
            wash_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            wash_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            wash_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            wash_instance.style= style
            wash_instance.updated_by_user=request.user
            wash_instance.save()
            messages.success(request, 'Success: Print cost is updated')
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
    context = {
        'form': form
    }

    return render(request, 'merchant_app/quotation/print_update.html', context)


def style_quotation_cm_create(request,quotation_id,style_id):
    style=quotations_models.QuotationStyles.objects.get(id=style_id)
    form = quotations_forms.QuotationCreateCMCostForm()
    if request.method == "POST":
        print('form',form.errors)
        form = quotations_forms.QuotationCreateCMCostForm(request.POST)

        if form.is_valid():
            cm_instance = form.save(commit=False)
            cm_instance.style = style
            
            cm_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            cm_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            cm_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            cm_instance.style= style
            cm_instance.updated_by_user=request.user
            cm_instance.save()
            print("CM", cm_instance)
            messages.success(request, 'Success: CM is added')
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
        else:
            print("Erros", form.errors)
    context = {
        'form': form
    }

    return render(request, 'merchant_app/quotation/cm_create.html', context)


def style_quotation_cm_update(request,quotation_id,style_id,id):
    cm=quotations_models.QuotationCM.objects.get(id=id)
    style=quotations_models.QuotationStyles.objects.get(id=style_id)
    form = quotations_forms.QuotationCreateCMCostForm(instance=cm)
    if request.method == "POST":
        print('form',form.errors)
        form = quotations_forms.QuotationCreateCMCostForm(request.POST,instance=cm)

        if form.is_valid():
            wash_instance = form.save(commit=False)
            
            wash_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            wash_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            wash_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            wash_instance.style= style
            wash_instance.updated_by_user=request.user
            wash_instance.save()
            messages.success(request, 'Success: CM is updated')
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
    context = {
        'form': form
    }

    return render(request, 'merchant_app/quotation/cm_update.html', context)

def style_quotation_CommercialAndOtherCost_create(request,quotation_id,style_id):
    style=quotations_models.QuotationStyles.objects.get(id=style_id)
    form = quotations_forms.QuotationCreateCommercialAndOtherCostForm()
    if request.method == "POST":
       
        form = quotations_forms.QuotationCreateCommercialAndOtherCostForm(request.POST)

        if form.is_valid():
            wash_instance = form.save(commit=False)
            
            wash_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            wash_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            wash_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            wash_instance.style= style
            wash_instance.updated_by_user=request.user
            try:
                wash_instance.save()
                messages.success(request, 'Success: CommercialAndOtherCost is added')
            except Exception as e:
                messages.error(request, 'Error: Commercial and Other already exist')


            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
    context = {
        'form': form
    }

    return render(request, 'merchant_app/quotation/commercial_create.html', context)

def style_quotation_CommercialAndOtherCost_update(request,quotation_id,style_id,id):
    commercial=quotations_models.QuotationCommercialAndOther.objects.get(id=id)
    style=quotations_models.QuotationStyles.objects.get(id=style_id)
    form = quotations_forms.QuotationCreateCommercialAndOtherCostForm(instance=commercial)
    if request.method == "POST":
        print('form',form.errors)
        form = quotations_forms.QuotationCreateCommercialAndOtherCostForm(request.POST,instance=commercial)

        if form.is_valid():
            wash_instance = form.save(commit=False)
            
            wash_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            wash_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            wash_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            wash_instance.style= style
            wash_instance.updated_by_user=request.user
            wash_instance.save()
            messages.success(request, 'Success: CommercialAndOtherCost is updated')
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
    context = {
        'form': form
    }

    return render(request, 'merchant_app/quotation/commercial_update.html', context)
## AJAX CALLS ##

def ajax_accessory_unit_load(request):
    accessory_id = request.GET.get('accessory_id')
    accessory = quotations_models.QuotationAccesories.objects.get(id=accessory_id)
    accessory_units = accessory_unit_models.AccessoryUnits.objects.filter(type=accessory.accesory.unit_type)

    context ={
        'accessory_units': accessory_units
    }
    return render(request, 'merchant_app/quotation/accessory_unit_load.html', context)






def close_quotation(request,id):
    quotation = quotations_models.Quotations.objects.get(id=id)
    terms_conditions = terms_condition_models.QuotationTermsConditions.objects.filter(quotation=quotation)
    if quotation.created_by is not None:
        try:
            employee = employee_models.Employees.objects.get(user=quotation.created_by)
        except:
            employee =None
    else:
        team_leader = merchant_team_user_models.MerchantTeamsUsers.objects.filter(team=quotation.team,user_type = "merchant_team_admin").order_by('id')[0]
        try:
            employee = employee_models.Employees.objects.get(user=team_leader.user)
        except:
            employee =None



    try:
        employee_info=employee_models.Employees.objects.get(user__id=request.user.id)
    except:
        employee_info=None
    style_list=quotations_models.QuotationStyles.objects.filter(quotation=quotation)
    style_info = []
    for style in style_list:
        costing_summary =  global_function.quotation_costing_summary_calculation(style.id)
        temp = {
            'style': style,
            'price': costing_summary['landed_cost']
        }
        style_info.append(temp)
    
    context={
        'style_info':style_info,
        'quotation':quotation,
        'employee_info':employee_info,
        'page_info':len(style_list),
        'terms_conditions':terms_conditions,
        'employee':employee
    }
    return render(request,'merchant_app/quotation/close_quotation.html',context)


def costing_adjustment_index(request,id):
    quotation = quotations_models.Quotations.objects.get(id=id)
    style_list=quotations_models.QuotationStyles.objects.filter(quotation=quotation).exclude(style__mode_of_price='CM').exclude(style__mode_of_price='CMPTW')
    style_info = []
    for style in style_list:
        costing_summary =  global_function.quotation_costing_summary_calculation(style.id)
        temp = {
            'style': style,
            'price': costing_summary['landed_cost']
        }
        style_info.append(temp)
    menubar_contents = menubar_fixed_contents(id)
    
        
    
    context={
        'style_info':style_info,
        'quotation':quotation,'style_list': menubar_contents['style_list'],
        'quotation_list': menubar_contents['quotation_list']
    }
    return render(request,'merchant_app/quotation/costing_adjustment_index.html',context)

    

def costing_adjustment_details(request,pk,id):
    style_id=id
    quotation_id=pk
    submission_form = quotations_forms.QuotationSubmissionForm()
   
  
    quotation_list=quotations_models.Quotations.objects.get(id=int(quotation_id))
    
   


    style_list=quotations_models.QuotationStyles.objects.filter(quotation=quotation_list)
    style=quotations_models.QuotationStyles.objects.get(id=int(style_id))
    # style_id=style.id
    costing_summary =  global_function.quotation_costing_summary_calculation(style_id)
    if request.method == 'POST':
        submission_form = quotations_forms.QuotationSubmissionForm(request.POST)
   
        
        if submission_form.is_valid():
            if submission_form.cleaned_data['quotation_adjustment_submit_status']:
                style_update=quotations_models.QuotationStyles.objects.filter(id=style_id).update(quotation_adjustment_submit_status='Pending')
                
                messages.success(request,"Style is Submitted For Approval")
                return redirect('quotation-costing-adjustment-style-wise-preview', style_id, quotation_id)
        else:
            print(submission_form.errors)
        


    
    

    fabric_cost_list = quotations_models.QuotationFabrics.objects.filter(style__id=style_id)
    accessory_cost_list = quotations_models.QuotationAccesories.objects.filter(style__id=style_id)
    try:
        washing=quotations_models.QuotationWashings.objects.get(style__id=style_id)
    except:
        washing = None
    try:
        embroidery_cost_list=quotations_models.QuotationEmbroideries.objects.get(style__id=style_id)
    except:
       embroidery_cost_list=None
    try:
        print_cost_list=quotations_models.QuotationPrints.objects.get(style__id=style_id)
    except:
        print_cost_list=None
    try:
        cm_cost=quotations_models.QuotationCM.objects.get(style__id=style_id)
    except:
        cm_cost=None

    try:
        material_test_cost = quotations_models.QuotationMaterialTests.objects.get(style__id=style_id)
    except:
        material_test_cost = None

    

    menubar_contents = menubar_fixed_contents(quotation_id)

    fabric_description = {
            'commercial_and_other_cost': costing_summary['commercial_and_other_cost'],
            'total_fabric_cost': costing_summary['total_fabric_cost'],
            'total_washing_cost': costing_summary['total_washing_cost'],
            'total_accessory_cost': costing_summary['total_accessory_cost'],
            'total_cm_cost': costing_summary['total_cm_cost'],
            'commercial_cost': costing_summary['commercial_cost'],
            'profit_margin': costing_summary['profit_margin'],
            'agent_commision1': costing_summary['agent_commission1'],
            'agent_commision2': costing_summary['agent_commission2'],
            'duty': costing_summary['duty'],
            'commercial_and_other_cost': costing_summary['commercial_and_other_cost'],
            'fob': costing_summary['fob']+material_test_cost.total_test_cost if material_test_cost is not None else 0,
            'cif': costing_summary['cif'],
            'cnf': costing_summary['cnf'],
            'landed_cost': costing_summary['landed_cost'],
            'courier_cost': costing_summary['courier_cost'],
            'grand_total_accessory_cost' : costing_summary['grand_total_accessory_cost']
        }
    context={
       'quotation_list':quotation_list, 
       'style_list':style_list,
       'style':style,
       'fabric_description':fabric_description,
       'fabric_cost_list':fabric_cost_list,
       'accessory_cost_list':accessory_cost_list,
       'washing':washing,
       'embroidery_cost_list':embroidery_cost_list if embroidery_cost_list is not None else None,
       'print_cost_list':print_cost_list,
       'cm_cost':cm_cost,
       'quotation_id':quotation_id,
       'style_id':style_id,
       'submission_form':submission_form,
       'material_test_cost_list':material_test_cost,'style_list': menubar_contents['style_list'],
       'quotation_list': menubar_contents['quotation_list']
    }
    return render(request, 'merchant_app/quotation/style_wise_costing_adjustment.html', context)


def costing_adjustment_approval(request):

 
    pending_quotations = quotations_models.QuotationStyles.objects.filter(quotation_adjustment_submit_status='Pending') 
    context = {
        'quotations': pending_quotations,
        
    }
    
    return render(request, 'merchant_app/quotation/costing_adjustment_approval.html', context)



def costing_adjustment_approval_preview(request,id):
    if request.user.is_superuser:
        choices = (
        ('','--SELECT--'),
        
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        )
    else:
        choices = (
        # ('on_progress', 'On Progress'),
        # ('Pending', 'Pending'),
        ('','--SELECT--'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        )

    
    style_id=id
    approval_form = quotations_forms.QuotationAdjutmentApprovalForm()
    approval_form.fields['quotation_adjustment_approval_status'].choices = choices
    # quotation_list=quotations_models.Quotations.objects.get(id=pk)
    # style_list=quotations_models.QuotationStyles.objects.filter(quotation=quotation_list)

    if request.user.is_superuser == True:
        try:
            style=quotations_models.QuotationStyles.objects.get(id=id,)
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        try:
            style=quotations_models.QuotationStyles.objects.get(id=id,mother_organization__id = request.user.mother_organization.id)
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        try:
            style=quotations_models.QuotationStyles.objects.get(id=id,sister_organization_id__id=request.user.sister_organization.id)
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        try:
            teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            style=quotations_models.QuotationStyles.objects.get(id=id,team__id__in=list(teams))
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    # style_id=style.id
    costing_summary =  global_function.quotation_costing_summary_calculation(style_id)
    if request.method=='POST':
        approval_form = quotations_forms.QuotationAdjutmentApprovalForm(request.POST)
        approval_form.fields['quotation_adjustment_approval_status'].choices = choices

        if approval_form.is_valid():

            if approval_form.cleaned_data['quotation_adjustment_approval_status']=='Rejected':
                if approval_form.cleaned_data['quotation_approval_rejection_comment'] is not None:
                    style.quotation_adjustment_submit_status=approval_form.cleaned_data['quotation_adjustment_approval_status']
                    style.quotation_approval_rejection_comment = approval_form.cleaned_data['quotation_approval_rejection_comment']
                    style.save()
                    messages.success(request,"Quotation status is updated to {}".format(approval_form.cleaned_data['quotation_adjustment_approval_status']))
                    return redirect('quotation-costing-adjustment-approval-preview',id)
                else:
                    messages.error(request,"Rejection Reason is mandatory")
                    return redirect('quotation-costing-adjustment-approval-preview',id)
                
            else:
  
                style.quotation_adjustment_submit_status=approval_form.cleaned_data['quotation_adjustment_approval_status']
                style.save()
            
            
         

        else:
            print(approval_form.errors)
        


    
    

    fabric_cost_list = quotations_models.QuotationFabrics.objects.filter(style__id=style_id)
    accessory_cost_list = quotations_models.QuotationAccesories.objects.filter(style__id=style_id)
    try:
        washing=quotations_models.QuotationWashings.objects.get(style__id=style_id)
    except:
        washing = None
    try:
        embroidery_cost_list=quotations_models.QuotationEmbroideries.objects.get(style__id=style_id)
    except:
       embroidery_cost_list=None
    try:
        print_cost_list=quotations_models.QuotationPrints.objects.get(style__id=style_id)
    except:
        print_cost_list=None
    try:
        cm_cost=quotations_models.QuotationCM.objects.get(style__id=style_id)
    except:
        cm_cost=None

    fabric_description = {
            'commercial_and_other_cost': costing_summary['commercial_and_other_cost'],
            'total_fabric_cost': costing_summary['total_fabric_cost'],
            'total_washing_cost': costing_summary['total_washing_cost'],
            'total_accessory_cost': costing_summary['total_accessory_cost'],
            'total_cm_cost': costing_summary['total_cm_cost'],
            'commercial_cost': costing_summary['commercial_cost'],
            'profit_margin': costing_summary['profit_margin'],
            'agent_commision1': costing_summary['agent_commission1'],
            'agent_commision2': costing_summary['agent_commission2'],
            'duty': costing_summary['duty'],
            'commercial_and_other_cost': costing_summary['commercial_and_other_cost'],
            'fob': costing_summary['fob'],
            'cif': costing_summary['cif'],
            'cnf': costing_summary['cnf'],
            'landed_cost': costing_summary['landed_cost'],
            'courier_cost': costing_summary['courier_cost'],
            'grand_total_accessory_cost' : costing_summary['grand_total_accessory_cost']
        }
    context={
    #    'quotation_list':quotation_list, 
    #    'style_list':style_list,
       'style':style,
       'fabric_description':fabric_description,
       'fabric_cost_list':fabric_cost_list,
       'accessory_cost_list':accessory_cost_list,
       'washing':washing,
       'embroidery_cost_list':embroidery_cost_list if embroidery_cost_list is not None else None,
       'print_cost_list':print_cost_list,
       'cm_cost':cm_cost,
       
       'style_id':style_id,
       'submission_form':approval_form
    }
    return render(request, 'merchant_app/quotation/costing_adjustment_approval_preview.html', context)



@login_required

def style_quotation_preview_fabric_details_view(request,id):
    get_fabric_cost =quotations_models.QuotationFabrics.objects.get(id = id)
    context = {
        'fabric_cost': get_fabric_cost
    }

    return render(request, 'merchant_app/quotation/fabric_details.html', context)



@login_required
def style_quotation_fabric_delete_view(request, quotation_id,style_id,id):    
    selected_fabric_cost = get_object_or_404(quotations_models.QuotationFabrics, id=id)
    style_id = selected_fabric_cost.style.id
    selected_fabric_cost.delete()
    messages.success(request, 'Success: Fabric costing is deleted')
    return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)



@login_required
def style_quotation_preview_accessory_details_view(request,id):
    get_accessory_cost =quotations_models.QuotationAccesories.objects.get(id = id)
    context = {
        'accessory_cost': get_accessory_cost
    }

    return render(request, 'merchant_app/quotation/accessory_details.html', context)



@login_required
def style_quotation_accessory_delete_view(request, quotation_id,style_id,id):    
    selected_accessory_cost = get_object_or_404(quotations_models.QuotationAccesories, id=id)
    style_id = selected_accessory_cost.style.id
    selected_accessory_cost.delete()
    messages.success(request, 'Success: accessory Costing is Deleted')
    return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)



@login_required

def style_quotation_wash_delete_view(request, quotation_id,style_id,id):    
    selected_wash_cost = get_object_or_404(quotations_models.QuotationWashings, id=id)
    style_id = selected_wash_cost.style.id
    selected_wash_cost.delete()
    messages.success(request, 'Success: wash Costing is deleted')
    return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)
@login_required
def style_quotation_print_delete_view(request, quotation_id,style_id,id):    
    selected_print_cost = get_object_or_404(quotations_models.QuotationPrints, id=id)
    style_id = selected_print_cost.style.id
    selected_print_cost.delete()
    messages.success(request, 'Success: print Costing is deleted')
    return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)


@login_required
def style_quotation_cm_delete_view(request, quotation_id,style_id,id):    
    selected_cm_cost = get_object_or_404(quotations_models.QuotationCM, id=id)
    style_id = selected_cm_cost.style.id
    selected_cm_cost.delete()
    messages.success(request, 'Success: cm Costing is deleted')
    return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)


@login_required
def style_quotation_commercial_delete_view(request, quotation_id,style_id,id):    
    selected_commercial_cost = get_object_or_404(quotations_models.QuotationCommercialAndOther, id=id)
    style_id = selected_commercial_cost.style.id
    selected_commercial_cost.delete()
    messages.success(request, 'Success: commercial Costing is deleted')
    return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)

@login_required
def style_quotation_embroidery_delete_view(request, quotation_id,style_id,id):    
    selected_embroidery_cost = get_object_or_404(quotations_models.QuotationEmbroideries, id=id)
    style_id = selected_embroidery_cost.style.id
    selected_embroidery_cost.delete()
    messages.success(request, 'Success: Embroidery is deleted')
    return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)

@login_required
def style_quotation_test_delete_view(request, quotation_id,style_id,id):    
    selected_test_cost = get_object_or_404(quotations_models.QuotationMaterialTests, id=id)
    style_id = selected_test_cost.style.id
    selected_test_cost.delete()
    messages.success(request, 'Success: Test Costing is deleted')
    return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)


def style_quotation_embroidery_create(request,quotation_id,style_id):
   
    create_form = quotations_forms.QuotationEmbroideryCreateForm()
    quotation_style = quotations_models.QuotationStyles.objects.get(id=style_id)
    # update_form.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')
    if request.method == "POST":
        create_form = quotations_forms.QuotationEmbroideryCreateForm(request.POST)

        if create_form.is_valid():
            embroidery_instance = create_form.save(commit=False)
            
            embroidery_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            embroidery_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            embroidery_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
                embroidery_instance.updated_by_employee= employee.name_en

            except:
                employee = None
            embroidery_instance.updated_by_user=request.user
            embroidery_instance.style = quotation_style
            embroidery_instance.save()
            messages.success(request, 'Success: Embroidery cost is created')

            
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)




    context = {
        'create_form': create_form
    }

    return render(request, 'merchant_app/quotation/embroidery_create.html', context)

def style_quotation_embroidery_update(request,quotation_id,style_id,id):
    embroidery = quotations_models.QuotationEmbroideries.objects.get(id=id)
    update_form = quotations_forms.QuotationEmbroideryUpdateForm(instance=embroidery)
    # update_form.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')
    if request.method == "POST":
        update_form = quotations_forms.QuotationEmbroideryUpdateForm(request.POST, instance=embroidery)

        if update_form.is_valid():
            embroidery_instance = update_form.save(commit=False)
            
            embroidery_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            embroidery_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            embroidery_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
                embroidery_instance.updated_by_employee= employee.name_en
            except:
                employee = None
           
            embroidery_instance.updated_by_user=request.user
            embroidery_instance.save()
            messages.success(request, 'Success: Embroidery is updated')
            
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)






    context = {
        'update_form': update_form
    }

    return render(request, 'merchant_app/quotation/embroidery_update.html', context)

@login_required
def style_quotation_cm_update(request,quotation_id,style_id,id):
    cm = quotations_models.QuotationCM.objects.get(id=id)
    update_form = quotations_forms.QuotationCMUpdateForm(instance=cm)
    # update_form.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')
    if request.method == "POST":
        update_form = quotations_forms.QuotationCMUpdateForm(request.POST, instance=cm)

        if update_form.is_valid():
            cm_instance = update_form.save(commit=False)
            
            cm_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            cm_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            cm_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
                cm_instance.updated_by_employee= employee.name_en

            except:
                employee = None
            cm_instance.updated_by_user=request.user
            cm_instance.save()
            messages.success(request, 'Success: CM is updated')
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)






    context = {
        'update_form': update_form
    }

    return render(request, 'merchant_app/quotation/cm_update.html', context)

@login_required
def style_quotation_commercial_update(request,quotation_id,style_id,id):
    commercial = quotations_models.QuotationCommercialAndOther.objects.get(id=id)
    update_form = quotations_forms.QuotationCommercialAndOtherUpdateForm(instance=commercial)
    # update_form.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')
    if request.method == "POST":
        update_form = quotations_forms.QuotationCommercialAndOtherUpdateForm(request.POST, instance=commercial)

        if update_form.is_valid():
            commercial_instance = update_form.save(commit=False)
            
            commercial_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            commercial_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            commercial_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
            except:
                employee = None
            commercial_instance.updated_by_employee= employee.name_en
            commercial_instance.updated_by_user=request.user
            commercial_instance.save()
            messages.success(request, 'Success: Commercial and Other cost is updated')
            
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)






    context = {
        'form': update_form
    }

    return render(request, 'merchant_app/quotation/commercial_update.html', context)






@login_required
def style_quotation_test_cost_update(request,quotation_id,style_id,id):
    test_cost = quotations_models.QuotationMaterialTests.objects.get(id=id)
    update_form = quotations_forms.QuotationMaterialTestUpdateForm(instance=test_cost)
    # update_form.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')
    if request.method == "POST":
        update_form = quotations_forms.QuotationMaterialTestUpdateForm(request.POST, instance=test_cost)

        if update_form.is_valid():
            test_cost_instance = update_form.save(commit=False)
            
            test_cost_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            test_cost_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            test_cost_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
                test_cost_instance.updated_by_employee= employee.name_en

            except:
                employee = None
            test_cost_instance.updated_by_user=request.user
            test_cost_instance.save()
            messages.success(request, 'Success: Test cost is updated')
            
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)






    context = {
        'update_form': update_form
    }

    return render(request, 'merchant_app/quotation/test_update.html', context)

@login_required
def style_quotation_test_cost_create(request,quotation_id,style_id):
    style = quotations_models.QuotationStyles.objects.get(id=style_id)
    
    create_form = quotations_forms.QuotationMaterialTestUpdateForm()
  
    if request.method == "POST":
        create_form = quotations_forms.QuotationMaterialTestUpdateForm(request.POST)

        if create_form.is_valid():
            test_cost_instance = create_form.save(commit=False)
            test_cost_instance.style = style
            
            test_cost_instance.mother_organization=request.user.mother_organization if request.user.mother_organization is not None else None
            test_cost_instance.sister_organization=request.user.sister_organization if request.user.sister_organization is not None else None
            test_cost_instance.branch=request.user.branch if request.user.branch is not None else None
            try:
                employee = employee_models.Employees.objects.get(user=request.user)
                test_cost_instance.updated_by_employee= employee.name_en

            except:
                employee = None
            test_cost_instance.updated_by_user=request.user
            test_cost_instance.save()
            messages.success(request, 'Success: Test cost is created')

            
            return redirect('quotation-style-wise-preview',pk=quotation_id,id=style_id)






    context = {
        'create_form': create_form
    }

    return render(request, 'merchant_app/quotation/test_create.html', context)


@login_required

def quotation_terms_condtion_index_view(request,id):
    quotation_terms_conditions = terms_condition_models.QuotationTermsConditions.objects.filter(quotation__id = id )
    menubar_contents = menubar_fixed_contents(id)
    context ={
        "terms_conditions":quotation_terms_conditions,
        'style_list': menubar_contents['style_list'],
        'quotation_list': menubar_contents['quotation_list']

    }
    return render(request, 'merchant_app/quotation/terms_condtions_index.html',context)
@login_required
def quotation_terms_condtion_create_view(request,id):
    form = quotations_forms.QuotationTermsConditionsCreateForm()
    quotation = quotations_models.Quotations.objects.get(id=id)
    if request.method == "POST":
        form = quotations_forms.QuotationTermsConditionsCreateForm(request.POST)
        if form.is_valid():
            terms_conditions = form.save(commit=False)
            terms_conditions.quotation = quotation
            terms_conditions.save()
            return redirect('quotation_terms_condtion_index', id = id)

    menubar_contents = menubar_fixed_contents(id)
    context ={
        "form":form,
        'style_list': menubar_contents['style_list'],
        'quotation_list': menubar_contents['quotation_list']

    }
    return render(request, 'merchant_app/quotation/terms_condtions_create.html',context)

@login_required
def quotation_terms_condtion_delete_view(request,id, quotation_id):
    quotation_terms_conditions = terms_condition_models.QuotationTermsConditions.objects.get(id = id )
    quotation_terms_conditions.delete()
    messages.success(request, 'Success: T&C is deleted')

    return redirect('quotation_terms_condtion_index', id =quotation_id)

@login_required
def open_quotation_report_view(request, quotation_id):
    menubar_contents=menubar_fixed_contents(quotation_id)
    quotation = quotations_models.Quotations.objects.get(id = quotation_id)
    quotation_styles = quotations_models.QuotationStyles.objects.filter(quotation = quotation )
    quotation_information = []
    for style in quotation_styles:
        fabrics = quotations_models.QuotationFabrics.objects.filter(style=style)
        accessories = quotations_models.QuotationAccesories.objects.filter(style = style).order_by('-id')
        try:
            wash = quotations_models.QuotationWashings.objects.get(style=style)
        except:
            wash = None
        try:
            embroidery = quotations_models.QuotationEmbroideries.objects.get(style=style)
        except:
            embroidery =None
        try:
            print_obj = quotations_models.QuotationPrints.objects.get(style=style)
        except:
            print_obj =None
        
        try:
            cm = quotations_models.QuotationCM.objects.get(style=style)
        except:
            cm =None
        try:
            commercial_other = quotations_models.QuotationCommercialAndOther.objects.get(style=style)
        except:
            commercial_other =None

        try:
            test_cost = quotations_models.QuotationMaterialTests.objects.get(style=style)
        except:
            test_cost =None
        costing_summary = global_function.quotation_costing_summary_calculation(style.id)

        temp ={
              'style': style,
              'fabrics':fabrics,
              'accessories':accessories,
              'wash':wash,
              'embroidery':embroidery,
              'print_obj':print_obj,
              'cm':cm,
              'commercial_other':commercial_other,
              'test_cost':test_cost,
              'summary': costing_summary
              }
        quotation_information.append(temp)
    
    context = {
     
        'quotation_list':menubar_contents['quotation_list'],
        'style_list': menubar_contents['style_list'],
        'quotation_information': quotation_information,
  
    }

    return render(request,'merchant_app/quotation/open_quotation.html',context)
    
    




