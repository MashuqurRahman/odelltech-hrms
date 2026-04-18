from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import style_models, merchant_team_user_models, merchant_team_models, fabric_models, accessory_models,wash_models,embroidery_models,print_models,cm_models,commercial_and_other_models, material_test_models, quotations_models
from hr_app.models import department_models
from merchant_app.models import budget_models
from ..forms import style_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from datetime import date
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from datetime import datetime 
from datetime import date, timedelta
from datetime import datetime
from registration_app.models import user_models
from django.db import transaction
from ..models import commercial_and_other_models
from . import style_create_global_functions
from django.forms import modelformset_factory
from django.db import transaction
from django.http import JsonResponse
from ..models import accessory_unit_models
from . import global_function

@login_required

def style_index_view(request):
   
    
    if request.user.is_superuser == True:
        styles = style_models.Styles.objects.all()
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        styles = style_models.Styles.objects.filter(mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        styles = style_models.Styles.objects.filter(sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        styles = style_models.Styles.objects.filter(team__id__in=list(teams))

    style_lists = []
    for style in styles:
        budgeted_styles = budget_models.Budgets.objects.filter(style=style)
        if budgeted_styles.exists():
            for budget in budgeted_styles:
                if budget.budget_name.management_budget_submit_status == "Approved":
                    style_lists.append({'style': style, 'editable': False})
                else:
                    style_lists.append({'style': style, 'editable': True})
        else:
            style_lists.append({'style': style, 'editable': True})   

    page = request.GET.get('page', 1)
    paginator = Paginator(style_lists, 20)
    try:
        style_lists = paginator.page(page)
    except PageNotAnInteger:
        style_lists = paginator.page(1)
    except EmptyPage:
        style_lists = paginator.page(paginator.num_pages)


        

    context = {
        'style_lists': style_lists
    }

    return render(request, 'merchant_app/query/style/index.html', context)


@login_required
def create_style_view(request):
    
    form = style_forms.StyleCreateForm(prefix='style_form')

    if request.user.is_superuser == True:
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.all()

    elif request.user.marchant_user_type == 'merchant_mother_admin':
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = request.user.mother_organization_id)

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(sister_organization__id = request.user.sister_organization_id)

    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        team_user = list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team__id',flat=True))
        print("Team User IDS", team_user)
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(id__in = team_user)
        
        
    FabricMaterialFormSet = modelformset_factory(fabric_models.FabricMaterials, form=style_forms.FabricMaterialCostingForm, extra=5)
    fabric_material_formset = FabricMaterialFormSet(queryset=fabric_models.FabricMaterials.objects.none(),prefix='fabric_material_formset')
    
    AccessoryMaterialFormSet = modelformset_factory(accessory_models.AccesoriesMaterials, form=style_forms.AccessoryMaterialCostingForm, extra=5)
    accessory_material_formset =AccessoryMaterialFormSet(queryset=accessory_models.AccesoriesMaterials.objects.none(),prefix='accessory_material_formset')
    wash_material_costing_form = style_forms.WashMaterialCostingForm(prefix="wash_costing_form")
    embroidery_form = style_forms.EmbroideryMaterialCostingForm(prefix="embroidery_costing_form")
    print_form = style_forms.PrintMaterialCostingForm(prefix='print_costing_form')
    material_test_cost_form = style_forms.MaterialTestCostForm(prefix="material_test_cost_form")
    cm_cost_form = style_forms.CMCostForm(prefix = 'cm_cost_form')
    commercial_form = style_forms.CommercialCostForm(prefix='commercial_cost_form')
    
    if request.method == 'POST':  
            
        try:
                
            with transaction.atomic():  
                form = style_forms.StyleCreateForm(request.POST, request.FILES,prefix='style_form')
                fabric_material_formset =FabricMaterialFormSet(request.POST,prefix='fabric_material_formset')
                accessory_material_formset = AccessoryMaterialFormSet(request.POST,prefix='accessory_material_formset')
                wash_material_costing_form = style_forms.WashMaterialCostingForm(request.POST,request.FILES,prefix="wash_costing_form")
                embroidery_form = style_forms.EmbroideryMaterialCostingForm(request.POST,prefix="embroidery_costing_form")
                print_form = style_forms.PrintMaterialCostingForm(request.POST,prefix='print_costing_form')
                material_test_cost_form = style_forms.MaterialTestCostForm(request.POST,prefix="material_test_cost_form")
                cm_cost_form = style_forms.CMCostForm(request.POST,prefix = 'cm_cost_form')
                commercial_form = style_forms.CommercialCostForm(request.POST,prefix='commercial_cost_form')
                
                
                if form.is_valid():
                    team_id = form.cleaned_data['team']
                    style = form.save(commit=False)
                    style.department=team_id.department
                    style.entry_provider_user = request.user
                    style.create_by_user=request.user
                    style.mother_organization=team_id.mother_organization
                    style.sister_organization=team_id.sister_organization
                    style.branch=team_id.branch
                    style.is_cost_submit_status="Approved"
                    style.save()
                else:
                    messages.error(request,"Style can not be Saved. Error : {}".format(form.errors))
                
                if fabric_material_formset.is_valid():
                    for form in fabric_material_formset:
                        fabric_material = form.save(commit=False)
                        fabric_category = form.cleaned_data.get('fabric_category',None)
                        reference = form.cleaned_data.get('reference',None) 
                        composition = form.cleaned_data.get('composition',None)
                        if fabric_category is not None and composition is not None and form.cleaned_data['fabric_type'] is not None and form.cleaned_data['fabric_application_model'] is not None and  form.cleaned_data['consumption'] is not None and form.cleaned_data['wastage'] is not None and  form.cleaned_data['unit'] is not None:
                            
                            fabric = fabric_models.Fabrics.objects.create(fabric_category=fabric_category,reference=reference,composition=composition)
                            fabric_material.fabric = fabric
                            fabric_material.style = style
                            fabric_material.save()
                            
                        
                            
                            if form.cleaned_data.get('cost_per_unit',None) is not None:
                                fabric_models.FabricsCostings.objects.create(style=fabric_material.style,fabric=fabric_material,cost_per_unit=form.cleaned_data['cost_per_unit'],create_by_user=request.user)
                else:
                    print("Errors",fabric_material_formset.errors )
                    
                if accessory_material_formset.is_valid():
                    for form in accessory_material_formset:
                        cost_per_unit = form.cleaned_data.get('cost_per_unit',None)
                        
                        accessory_material = form.save(commit=False)
                        if accessory_material.consumption is not None and accessory_material.accesory is not None and accessory_material.wastage is not None and accessory_material.unit is not None:
                            accessory_material.style=style
                        
                            accessory_material.save()
                            try: 
                                if cost_per_unit is not None:
                                    accessory_models.AccessoryCostings.objects.create(style=accessory_material.style,accessory=accessory_material,cost_per_unit=cost_per_unit,create_by_user=request.user)
                            except Exception as e:
                                messages.error(request, "Costing can not be saved. Error {}".format(e))
                                pass
                else:
                    print("Errors",accessory_material_formset.errors )
                    
                if wash_material_costing_form.is_valid():
                    wash_costing = wash_material_costing_form.save(commit=False)               
                    supplier = wash_material_costing_form.cleaned_data.get('supplier',None)
                    plant_type = wash_material_costing_form.cleaned_data.get('plant_type',None)
                    plant_origin = wash_material_costing_form.cleaned_data.get('plant_origin',None)
                    process_details = wash_material_costing_form.cleaned_data.get('process_details',None)
                    supportive_documents =wash_material_costing_form.cleaned_data.get('supportive_documents',None)
                    
                    if supplier is not None  and process_details is not None:
                        washing = wash_models.Washings.objects.create(style=style,name=supplier,plant_type=plant_type,plant_origin=plant_origin,process_details=process_details,supportive_documents=supportive_documents,create_by_user=request.user)
                        if washing:
                            wash_costing.style=style
                            wash_costing.washing=washing
                            wash_costing.save()
                            
                if embroidery_form.is_valid():
                    embroidery = embroidery_form.save(commit=False)
                    name = embroidery_form.cleaned_data.get('name',None)
                    process_details = embroidery_form.cleaned_data.get('process_details',None)
                    cost_per_unit = embroidery_form.cleaned_data.get('cost_per_unit')
                    if name is not None and process_details is not None :
                        embroidery.style = style
                        embroidery.save()
                        if cost_per_unit is not None:
                            embroidery_models.EmbroideryCosts.objects.create(style=style,embroidery=embroidery,embroidery_cost=cost_per_unit)
                else:
                    messages.error(request, "Embroidery is not saved Error {}".format(embroidery_form.errors),)
                    
                    
                if print_form.is_valid():
                    print_obj = print_form.save(commit=False)
                    name = print_form.cleaned_data.get('name',None)
                    process_details =print_form.cleaned_data.get('process_details',None)
                    cost_per_unit = print_form.cleaned_data.get('cost_per_unit')
                    if name is not None and process_details is not None :
                        print_obj.style = style
                        print_obj.save()
                        if cost_per_unit is not None:
                            print_models.PrintCosts.objects.create(style=style, print_object=print_obj, print_cost=cost_per_unit)
                else:
                    messages.error(request, "print is not saved Error {}".format(print_form.errors),)
                            
                if material_test_cost_form.is_valid():
                    test_cost = material_test_cost_form.save(commit=False)
                    test_cost.style = style
                    test_cost.save()  
                    
                else:
                    messages.error(request, "testis not saved Error {}".format(material_test_cost_form.errors),)  
                
                if cm_cost_form.is_valid():
                    cm_cost = cm_cost_form.save(commit=False)
                    cm_cost.style = style
                    cm_cost.save()   
                else:
                    messages.error(request, "cm is not saved Error {}".format(cm_cost_form.errors),)
                    
                if commercial_form.is_valid():
                    commercial_cost = commercial_form.save(commit=False)
                    commercial_cost.style=style
                    
                    commercial_cost.save()
                else:
                    messages.error(request, "commercial is not saved Error {}".format(commercial_form.errors),)
                    
                if 'save' in request.POST:
                    return redirect('merchant_style_index') 
                
                elif "save_continue" in request.POST:
                    return redirect("merchant_style_update",style.id)

        except Exception as e:
            messages.error(request, "ERROR WHILE UPDATING THE RECORD {}".format(e))
            
             

    
    context = {
        'form': form,
        'fabric_material_formset':fabric_material_formset,
        'accessory_material_formset':accessory_material_formset,
        'wash_material_costing_form': wash_material_costing_form,
        'embroidery_form':embroidery_form,
        'print_form':print_form,
        'material_test_cost_form':material_test_cost_form,
        'cm_cost_form':cm_cost_form,
        'commercial_form': commercial_form
        
    }

    return render(request, 'merchant_app/query/style/create.html', context)



@login_required
def update_style_view(request, id):
    
    style = style_models.Styles.objects.get(id=id)
    style_form = style_forms.StyleCreateForm(instance=style)
  
    style_summary = global_function.costing_summary_calculation(style.id)
    
    if request.user.is_superuser == True:
        style_form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.all()

    elif request.user.marchant_user_type == 'merchant_mother_admin':
        style_form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = request.user.mother_organization_id)

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        style_form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(sister_organization__id = request.user.sister_organization_id)

    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        team_user = list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team__id',flat=True))
        print("Team User IDS", team_user)
        style_form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(id__in = team_user)
        
    
    fabric_materials = fabric_models.FabricMaterials.objects.filter(style=style)
    FabricMaterialFormSet = modelformset_factory(fabric_models.FabricMaterials, form=style_forms.FabricMaterialCostingForm, extra=2)

    AccessoryMaterialFormSet = modelformset_factory(accessory_models.AccesoriesMaterials, form=style_forms.AccessoryMaterialCostingForm, extra=3)


    accessory_costing = accessory_models.AccesoriesMaterials.objects.filter(style=style).select_related('cost_accessory')
  
    try:
        washing_instance = wash_models.WashingCosts.objects.get(style=style)
    except:
        washing_instance = None

    try:
        embroidery_instance = embroidery_models.Embroideries.objects.get(style=style)
    except:
        embroidery_instance=None
    try:
        print_instance = print_models.Prints.objects.get(style=style)
    except:
        print_instance = None

    try:
        test_instance = material_test_models.MaterialTestCosts.objects.get(style=style)
    except:
        test_instance = None
    
    try:
        cm_instance = cm_models.CMCosts.objects.get(style=style)
    except:
        cm_instance=None
    try:
        commercial_instance = commercial_and_other_models.CommercialAndOtherCostings.objects.get(style=style)
    except:
        commercial_instance = None


    
    

    
    if request.method=="POST":
        style_form = style_forms.StyleCreateForm(request.POST,request.FILES, instance=style)
        fabric_material_formset =FabricMaterialFormSet(request.POST,prefix='fabric_material_formset',queryset=fabric_materials)
        accessory_material_formset = AccessoryMaterialFormSet(request.POST,prefix='accessory_material_formset')
        wash_material_costing_form= style_forms.WashMaterialCostingForm(request.POST,request.FILES, instance=washing_instance,prefix="wash_costing_form")
        embroidery_form = style_forms.EmbroideryMaterialCostingForm(request.POST, instance=embroidery_instance, prefix="embroidery_costing_form")
        print_form = style_forms.PrintMaterialCostingForm(request.POST,instance=print_instance,prefix='print_costing_form')
        material_test_cost_form = style_forms.MaterialTestCostForm(request.POST,instance=test_instance,prefix="material_test_cost_form")
        cm_cost_form = style_forms.CMCostForm(request.POST,instance=cm_instance,prefix='cm_cost_form')
        commercial_form = style_forms.CommercialCostForm(request.POST,instance=commercial_instance,prefix='commercial_cost_form')
        
        try:
            # with transaction.atomic:
                print("fabric_material_formset", fabric_material_formset.errors)


                if "style_submit" in request.POST :
                    if style_form.is_valid():
                        style = style_form.save(commit=False)
                        style.is_cost_submit_status="Approved"
                        style_form.save()
                    else:
                        messages.error(request,"Style is not updated.Error {}".format(style_form.errors))

                
 

                elif "fab_submit" in request.POST :
                    if fabric_material_formset.is_valid():
                   
                        for form in fabric_material_formset:
                            fabric_material = form.save(commit=False)
                            fabric_category = form.cleaned_data.get('fabric_category',None)
                            reference = form.cleaned_data.get('reference',None) 
                            composition = form.cleaned_data.get('composition',None)
                            cost_per_unit = form.cleaned_data.get('cost_per_unit',None)
                            print(cost_per_unit)
                            
                            if fabric_category is not None and composition is not None and form.cleaned_data['fabric_type'] is not None and form.cleaned_data['fabric_application_model'] is not None and  form.cleaned_data['consumption'] is not None and form.cleaned_data['wastage'] is not None and  form.cleaned_data['unit'] is not None:
                                
                                try:
                                    fab_mat = form.instance
                                    fab_mat.fabric.fabric_category=fabric_category
                                    fab_mat.fabric.reference = reference
                                    fab_mat.fabric.composition = composition
                                    fab_mat.fabric.save()
                                    fab_mat.save()
                                    if cost_per_unit is not None:

                                        try:
                                            fab_costing = fabric_models.FabricsCostings.objects.get(fabric=fab_mat)
                                            
                                            fab_costing.cost_per_unit=cost_per_unit
                                            fab_costing.updated_by_user=request.user
                                            fab_costing.save()
                                        except:
                                            fabric_models.FabricsCostings.objects.create(style =style,fabric=fab_mat,cost_per_unit=cost_per_unit,create_by_user=request.user)



                                        
                                except:
                                        
                                    fabric = fabric_models.Fabrics.objects.create(fabric_category=fabric_category,reference=reference,composition=composition)
                                    fabric_material.fabric = fabric
                                    fabric_material.style = style
                                    fabric_material.save()
                            
                                
                                    
                                    if form.cleaned_data.get('cost_per_unit',None) is not None:
                                        fabric_models.FabricsCostings.objects.create(style=fabric_material.style,fabric=fabric_material,cost_per_unit=form.cleaned_data['cost_per_unit'],create_by_user=request.user)
                     

                elif  "acc_submit" in request.POST :
                    if accessory_material_formset.is_valid():
                        for form in accessory_material_formset:
                            cost_per_unit = form.cleaned_data.get('cost_per_unit',None)
                            
                            accessory_material = form.save(commit=False)
                            consumption = form.cleaned_data.get('consumption', None)
                            accessory = form.cleaned_data.get('accesory', None)
                            unit=form.cleaned_data.get('unit', None)
                            wastage = form.cleaned_data.get('wastage', None)

                            if consumption is not None and accessory is not None and wastage is not None and unit is not None:
                                accessory_material.style=style
                            
                                accessory_material.save()
                                try:
                                    if cost_per_unit is not None:
                                        accessory_models.AccessoryCostings.objects.create(style=accessory_material.style,accessory=accessory_material,cost_per_unit=cost_per_unit,create_by_user=request.user)
                                except Exception as e:
                                    messages.error(request, "Costing can not be saved. Error {}".format(e))
                                pass
                    else:
                        messages.error(request,"Fabric Submision Error. Error {}".format(accessory_material_formset.errors))
                    

                
                elif "wash_print_submit" in request.POST:
                
                    if wash_material_costing_form.is_valid():
                    
                        
                        wash_costing = wash_material_costing_form.save(commit=False)  
                                
                        supplier = wash_material_costing_form.cleaned_data.get('supplier',None)
                        plant_type = wash_material_costing_form.cleaned_data.get('plant_type',None)
                        plant_origin = wash_material_costing_form.cleaned_data.get('plant_origin',None)
                        process_details = wash_material_costing_form.cleaned_data.get('process_details','').strip() or None
                        supportive_documents =wash_material_costing_form.cleaned_data.get('supportive_documents',None)
                        
                        if supplier is not None  and process_details is not None:
                            if not wash_models.Washings.objects.filter(style=style).exists():
                                washing = wash_models.Washings.objects.create(style=style,name=supplier,plant_type=plant_type,plant_origin=plant_origin,process_details=process_details,supportive_documents=supportive_documents,create_by_user=request.user)
                                if washing:
                                    wash_costing.style=style
                                    wash_costing.washing=washing
                                    wash_costing.save()
                            else:
                                wash_costing.washing.name=supplier
                                wash_costing.washing.plant_type=plant_type
                                wash_costing.washing.plant_origin=plant_origin
                                wash_costing.washing.process_details=process_details
                                wash_costing.washing.supportive_documents=supportive_documents
                                wash_costing.washing.create_by_user=request.user
                                wash_costing.washing.save()

                                wash_costing.save()
                    if embroidery_form.is_valid():
                            embroidery = embroidery_form.save(commit=False)
                            name = embroidery_form.cleaned_data.get('name') or None
                            process_details = embroidery_form.cleaned_data.get('process_details') or None
                            cost_per_unit = embroidery_form.cleaned_data.get('cost_per_unit')
                            print("NAME",name,"Process", process_details,"condition",name is not None and process_details is not None)
                            if name is not None and process_details is not None :
                                embroidery.style = style
                                embroidery.save()
                                if cost_per_unit is not None:
                                    if embroidery_models.EmbroideryCosts.objects.filter(embroidery=embroidery).exists():
                                        embr_cost = embroidery_models.EmbroideryCosts.objects.get(embroidery=embroidery)
                                        embr_cost.embroidery_cost=cost_per_unit
                                        embr_cost.updated_by_user=request.user
                                        embr_cost.save()
                                    else:
                                        embroidery_models.EmbroideryCosts.objects.create(embroidery=embroidery,embroidery_cost=cost_per_unit,style=style, create_by_user = request.user)  
                                    
                                
                    

                    if print_form.is_valid():
                            print_obj = print_form.save(commit=False)
                            name = print_form.cleaned_data.get('name') or None
                            process_details = print_form.cleaned_data.get('process_details') or None
                            cost_per_unit = print_form.cleaned_data.get('cost_per_unit')
                            if name is not None and process_details is not None :
                                print_obj.style = style
                                print_obj.save()
                                if cost_per_unit is not None:
                                    if print_models.PrintCosts.objects.filter(print_object=print_obj).exists():
                                        print_cost = print_models.PrintCosts.objects.get(print_object=print_obj)
                                        print_cost.print_cost=cost_per_unit
                                        print_cost.updated_by_user=request.user
                                        print_cost.save()
                                    else:
                                        print_models.PrintCosts.objects.create(print_object=print_obj,print_cost=cost_per_unit,style=style, create_by_user = request.user)  
                                    
                                
                

                    if material_test_cost_form.is_valid():
                            test_cost = material_test_cost_form.save(commit=False)
                            test_cost.style = style
                            test_cost.save()  
                            
                
                        
                    if cm_cost_form.is_valid():
                            cm_cost = cm_cost_form.save(commit=False)
                            cm_cost.style = style
                            cm_cost.save()   
                
                            
                elif  "comm_submit" in request.POST and  commercial_form.is_valid():
                        commercial_cost = commercial_form.save(commit=False)
                        commercial_cost.style=style
                        
                        commercial_cost.save()
        
        except Exception as e:
            messages.error(request, "Can not save. Error {}".format(e))
                

        return redirect("merchant_style_update",style.id)

            
                    
            


    else:

        decimal_form = style_forms.DecimalPointForm(request.GET or None)
        decimal_places = request.GET.get("decimal_places", 4)

        # Fabric Start
        
        fabric_material_formset = FabricMaterialFormSet(queryset=fabric_materials,prefix='fabric_material_formset')

        for form in fabric_material_formset:
            try:
                form.fields['fabric_category'].initial = form.instance.fabric.fabric_category
                form.fields['reference'].initial = form.instance.fabric.reference
                form.fields['composition'].initial = form.instance.fabric.composition
                form.fields['total_usages'].initial =  "{}".format(form.instance.total_uses)
                
                
                try:
                    fabric_costing = fabric_models.FabricsCostings.objects.get(fabric=form.instance)
                    form.fields['cost_per_unit'].initial = fabric_costing.cost_per_unit
                    form.fields['total_cost'].initial = fabric_costing.total_cost
                except:
                    pass
                
        
            except:
                pass
        # Fabric END----------

        accessory_material_formset =AccessoryMaterialFormSet(queryset=accessory_models.AccesoriesMaterials.objects.none(),prefix='accessory_material_formset')
        




        wash_material_costing_form = style_forms.WashMaterialCostingForm(instance=washing_instance, prefix="wash_costing_form")
        if washing_instance:
            wash_material_costing_form.fields['supplier'].initial = washing_instance.washing.name
            wash_material_costing_form.fields['plant_type'].initial = washing_instance.washing.plant_type
            wash_material_costing_form.fields['plant_origin'].initial = washing_instance.washing.plant_origin
            wash_material_costing_form.fields['process_details'].initial = washing_instance.washing.process_details
            print(washing_instance.washing.process_details)
        embroidery_form = style_forms.EmbroideryMaterialCostingForm(instance=embroidery_instance,prefix="embroidery_costing_form")
        try:
            embr_cost = embroidery_models.EmbroideryCosts.objects.get(embroidery=embroidery_instance).embroidery_cost
            embroidery_form.fields['cost_per_unit'].initial = embr_cost
        except:
            pass
    
        

        print_form = style_forms.PrintMaterialCostingForm(instance=print_instance, prefix='print_costing_form')
        try:
            print_cost = print_models.PrintCosts.objects.get(print_object=print_instance).print_cost
            print_form.fields['cost_per_unit'].initial = print_cost
        except:
            pass
    
        

        material_test_cost_form = style_forms.MaterialTestCostForm(instance=test_instance,prefix="material_test_cost_form")
        cm_cost_form = style_forms.CMCostForm(instance=cm_instance,prefix='cm_cost_form')
        commercial_form = style_forms.CommercialCostForm(instance=commercial_instance,prefix='commercial_cost_form')

    
    #total Cost
    total_cost = 0
    if style.mode_of_price=='FOB':
        total_cost = style_summary['fob']
    elif style.mode_of_price == "CIF":
        total_cost = style_summary['cif']
    elif style.mode_of_price == "CNF":
        total_cost = style_summary['cnf']
    elif style.mode_of_price == "Landed_Cost":
        total_cost = style_summary['landed_cost']

    total_quoted_value=0
    moq_fabric_cost =0
    moq_accessory_cost =0
    moq_wash_cost =0
    moq_embroidery_cost=0
    moq_print_cost =0
    moq_test_cost=0
    moq_cm_cost =0
    moq_commercial_cost=0
    moq_agent_com1_cost=0
    moq_agent_com2_cost =0
    moq_freight = 0
    moq_insurance = 0
    moq_profit_margin =0
    moq_duty=0
    moq_courrier_cost = 0
    moq_others = 0

    if style.moq is not None:
        moq_pcs=style.moq
        total_quoted_value = total_cost*style.moq
        #MOQ Based Style Budget
        moq_fabric_cost = moq_pcs*style_summary['total_fabric_cost']
        moq_accessory_cost =moq_pcs*style_summary['grand_total_accessory_cost']
        moq_wash_cost = moq_pcs*style_summary['total_washing_cost']
        moq_embroidery_cost = moq_pcs*style_summary['total_embroidary_cost']
        moq_print_cost = moq_pcs*style_summary['grand_total_print_cost']
        moq_test_cost = moq_pcs*style_summary['total_test_cost']
        moq_cm_cost =moq_pcs*style_summary['total_cm_cost']
        moq_commercial_cost=moq_pcs*style_summary['commercial_cost']
        moq_agent_com1_cost=moq_pcs*style_summary['agent_commission1']
        moq_agent_com2_cost =moq_pcs*style_summary['agent_commission2']
        moq_freight = moq_pcs*style_summary['freight']
        moq_insurance = moq_pcs*style_summary['insurance']
        moq_profit_margin =moq_pcs*style_summary['profit_margin']
        moq_duty=moq_pcs*style_summary['duty']
        moq_courrier_cost = moq_pcs*style_summary['courier_cost']
        moq_others = moq_pcs*style_summary['others']

    moq_budegts ={
        'moq_fabric_cost': moq_fabric_cost,
        'moq_accessory_cost': moq_accessory_cost,
        'moq_wash_cost' :moq_wash_cost,
        'moq_embroidery_cost' :moq_embroidery_cost,
        'moq_print_cost':    moq_print_cost,
        'moq_test_cost' : moq_test_cost,
        'moq_cm_cost' :moq_cm_cost,
        'moq_commercial_cost': moq_commercial_cost,
        'moq_agent_com1_cost':moq_agent_com1_cost,
        'moq_agent_com2_cost' :moq_agent_com2_cost,
        'moq_freight' : moq_freight,
        'moq_insurance' :moq_insurance,
        'moq_profit_margin' :moq_profit_margin,
        'moq_duty':moq_duty,
        'moq_courrier_cost' :moq_courrier_cost,
        'moq_others' :moq_others,
    }
        

    
    
   



    
    
    context = {
        "form": style_form,
        "fabric_material_formset": fabric_material_formset,
        "accessory_material_formset":accessory_material_formset,
        'wash_material_costing_form': wash_material_costing_form,
        'embroidery_form':embroidery_form,
        'print_form':print_form,
        'material_test_cost_form':material_test_cost_form,
        'cm_cost_form':cm_cost_form,
        'commercial_form': commercial_form,
        'accessory_costing':accessory_costing,
        'style':style,
        'style_summary':style_summary,
        'total_cost': total_cost,
        'decimal_form':decimal_form,
        "decimal_places": int(decimal_places),
        'total_quoted_value':total_quoted_value,
        'print_exisiting_status' :  print_models.Prints.objects.filter(style=style).exists(),
        'embroidery_exisiting_status' : embroidery_models.Embroideries.objects.filter(style=style).exists(),
        'washing_exisiting_status' : wash_models.Washings.objects.filter(style=style).exists(),
        'test_exisiting_status' : material_test_models.MaterialTestCosts.objects.filter(style=style).exists(),
        'cm_exisiting_status': cm_models.CMCosts.objects.filter(style=style).exists(),
        'commercial_exisiting_status' : commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style=style).exists(),
        'moq_budgets': moq_budegts



        

        
    }

    return render(request, "merchant_app/query/style/update.html", context)

@login_required
def ajax_accessory_update_modal_form_view(request):
    
    if request.method=="GET":
        acc_id = int(request.GET.get('accID'))
        accessory_instance = accessory_models.AccesoriesMaterials.objects.get(id=acc_id)
        accessory_form = style_forms.AccessoryMaterialCostingUpdateForm(instance = accessory_instance)
        accessory_unit_type = accessory_unit_models.AccessoryUnitTypes.objects.filter(id = accessory_instance.accesory.unit_type.id).values_list('id',flat=True)
        accessory_form.fields['unit'].queryset =  accessory_unit_models.AccessoryUnits.objects.filter(type__id__in=list(accessory_unit_type))
        try:
            accessory_form.fields['cost_per_unit'].initial = accessory_models.AccessoryCostings.objects.get(accessory=accessory_instance).cost_per_unit
        except:
            pass

    if request.method=='POST':
        acc_id=int(request.POST.get('accID'))
        accessory_instance = accessory_models.AccesoriesMaterials.objects.get(id=acc_id)
        accessory_form = style_forms.AccessoryMaterialCostingUpdateForm(request.POST, instance = accessory_instance)
        if accessory_form.is_valid():
            acc_mat = accessory_form.save(commit=False)
            acc_mat.save()
            try:
                acc_cost = accessory_models.AccessoryCostings.objects.get(accessory=acc_mat)
                acc_cost.cost_per_unit= accessory_form.cleaned_data['cost_per_unit']
                acc_cost.save()
            except Exception as e:
                try:
                    accessory_models.AccessoryCostings.objects.create(style=acc_mat.style,  accessory = acc_mat,cost_per_unit = request.POST.get('cost_per_unit'))
                except Exception as e:
                    return JsonResponse({"success": False, "message": "Cost per unit is not updated. Error {}".format(e)})


                
           
            return JsonResponse({"success": True, "message": "Accessory updated successfully!"})
        
            
                

        else:
            print("errors", accessory_form.errors)
            return JsonResponse({"success": False, "message": "Error while uodating. Error {}".format(accessory_form.errors)}, status=400)


       




    context ={
        'form': accessory_form
    }
    return render(request, "merchant_app/query/style/acc_modal_update.html", context)

@login_required
def fabric_mat_costing_delete(request,id):
    fabric_material = fabric_models.FabricMaterials.objects.get(id=id)
    fabric = fabric_material.fabric
    style_id = fabric_material.style.id
 
    fabric_models.FabricsCostings.objects.filter(fabric=fabric_material).delete()
    
    
    # try:
    fabric_material.delete()
    fabric.delete()
    # except Exception as e:

    #     messages.error(request, "Can not delete the item. Error {}".format(e))
    #     pass

    return redirect('merchant_style_update',style_id)
    



@login_required
def accessory_mat_costing_delete(request,id):
    accesory_mat = accessory_models.AccesoriesMaterials.objects.get(id=id)
    style_id=accesory_mat.style.id
    try:
        accessory_models.AccessoryCostings.objects.get(accessory=accesory_mat).delete()
    except Exception as e:
        # messages.error(request, "Can not delete the item. Error {}".format(e))
        pass

    try:
        accesory_mat.delete()
    except Exception as e:
        messages.error(request, "Can not delete the item. Error {}".format(e))

    return redirect('merchant_style_update',style_id)


@login_required
def style_details_view(request, pk):
    style = style_models.Styles.objects.get(id=pk)
    style_summary = global_function.costing_summary_calculation(style.id)
    accessory_costing = accessory_models.AccesoriesMaterials.objects.filter(style=style).select_related('cost_accessory')
    fabric_costing = fabric_models.FabricMaterials.objects.filter(style=style).select_related('cost_fabric')
    wash_costing = wash_models.Washings.objects.filter(style=style).select_related('washing_coust_washing')
    embroidery_costing = embroidery_models.Embroideries.objects.filter(style=style).select_related('embroidery_cost_embroidery')
    print_costing = print_models.Prints.objects.filter(style=style).select_related('print_cost_print')
    test_costing = material_test_models.MaterialTestCosts.objects.filter(style=style)
    cm_costing = cm_models.CMCosts.objects.filter(style=style)
    commercial_and_other_costing = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style=style)

    decimal_form = style_forms.DecimalPointForm(request.GET or None)
    decimal_places = request.GET.get("decimal_places", 4)

    total_cost = 0
    if style.mode_of_price=='FOB':
        total_cost = style_summary['fob']
    elif style.mode_of_price == "CIF":
        total_cost = style_summary['cif']
    elif style.mode_of_price == "CNF":
        total_cost = style_summary['cnf']
    elif style.mode_of_price == "Landed_Cost":
        total_cost = style_summary['landed_cost']

    total_quoted_value=0

    if style.moq is not None:
        total_quoted_value = total_cost*style.moq

    context = {
        'decimal_form':decimal_form,
        "decimal_places": int(decimal_places),
        'style':style,
        'style_summary':style_summary,
        'total_cost': total_cost,
        'total_quoted_value':total_quoted_value,
        'accessory_costing': accessory_costing,
        'fabric_costing': fabric_costing,
        'wash_costing': wash_costing,
        'embroidery_costing': embroidery_costing,
        'print_costing': print_costing,
        'test_costing': test_costing,
        'cm_cost': cm_costing,
        'commercial_and_other_costing': commercial_and_other_costing
    }
    return render(request, 'merchant_app/query/style/details.html', context)

from django.contrib.contenttypes.models import ContentType

@login_required

def style_delete_views(request,pk):
    selected_style = get_object_or_404(style_models.Styles, id = pk)
    if selected_style.purchase_order_style.exists():
        messages.warning(request, "Delete is not possible. Because it has related Purchase Orders.")
    else:
        try:
            with transaction.atomic():
                try:
                    accessory_models.AccessoryCostings.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    accessory_models.AccesoriesMaterials.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    cm_models.CMCosts.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    embroidery_models.EmbroideryCosts.objects.filter(style__id=pk).delete()
                except:
                    pass
                
                try:
                    embroidery_models.Embroideries.objects.filter(style__id=pk).delete()
                except:
                    pass
                
                try:
                    fabric_models.FabricsCostings.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    fabric_models.FabricMaterials.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    print_models.PrintCosts.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    material_test_models.MaterialTestCosts.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    print_models.Prints.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    quotations_models.QuotationStyles.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    quotations_models.QuotationFabrics.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    quotations_models.QuotationAccesories.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    quotations_models.QuotationWashings.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    quotations_models.QuotationPrints.objects.filter(style__id=pk).delete()
                except:
                    pass
                
                try:
                    quotations_models.QuotationCM.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    quotations_models.QuotationCommercialAndOther.objects.filter( style__id=pk).delete()
                except:
                    pass

                try:
                    quotations_models.QuotationEmbroideries.objects.filter(style__id=pk).delete()
                except:
                    pass

                try:
                    quotations_models.QuotationMaterialTests.objects.filter( style__id=pk).delete()
                except:
                    pass

                try:
                    wash_models.WashingCosts.objects.filter( style__id=pk).delete()
                except:
                    pass

                try:
                    wash_models.Washings.objects.filter(style__id=pk).delete()
                except:
                    pass

                #selected_style.fabric_order_check_lists_styles.all().delete()
                #selected_style.accessory_order_check_lists_styles.all().delete()
                #selected_style.production_request_style.all().delete()
                #selected_style.proforma_styles.all().delete()
                #selected_style.sale_contract_style.all().delete()
                #selected_style.size_style_number.all().delete()
                #selected_style.e_budget_style.all().delete()
                #selected_style.cmptw_cm_style.all().delete()
                #selected_style.cmptw_style_price.all().delete()


                selected_style.delete()

                messages.success(request, 'Style and all related data deleted successfully.')
        except Exception as e:
            messages.error(request, f"An error occurred while deleting the style: {str(e)}")

    return redirect("merchant_style_index")

    # try:
    #     selected_team = get_object_or_404(style_models.Styles, id = pk)  
    #     selected_team.delete()
    #     messages.success(request, 'Success: Style is deleted!!')
    #     return redirect('merchant_style_index')
    
    # except Exception as e:
    #     messages.error(request, f'Error: Style delete is not possible!! ({str(e)})')
    #     return redirect('merchant_style_index')

@login_required

def search_style_view(request):
    search_input= request.GET.get('search_input')        
    
    if search_input == None:
        messages.warning(request, "Please enter a value to search")
        return redirect("merchant_style_index")

    if request.user.is_superuser == True:
        styles = style_models.Styles.objects.filter(style_number__icontains=search_input)|style_models.Styles.objects.filter(style_description__icontains=search_input)|style_models.Styles.objects.filter(branch__name_en__icontains=search_input)|style_models.Styles.objects.filter(team__team__icontains=search_input)|style_models.Styles.objects.filter(sister_organization__name_en__icontains=search_input)|style_models.Styles.objects.filter(costing_approval_status__icontains=search_input)|style_models.Styles.objects.filter(employee__name_en__icontains=search_input)|style_models.Styles.objects.filter(buyer__name__icontains=search_input)

    elif request.user.marchant_user_type == 'merchant_mother_admin':
        styles = style_models.Styles.objects.filter(style_number__icontains=search_input,mother_organization=request.user.mother_organization)|style_models.Styles.objects.filter(style_description__icontains=search_input,mother_organization=request.user.mother_organization)|style_models.Styles.objects.filter(branch__name_en__icontains=search_input,mother_organization=request.user.mother_organization)|style_models.Styles.objects.filter(team__team__icontains=search_input,mother_organization=request.user.mother_organization)|style_models.Styles.objects.filter(sister_organization__name_en__icontains=search_input,mother_organization=request.user.mother_organization)|style_models.Styles.objects.filter(costing_approval_status__icontains=search_input,mother_organization=request.user.mother_organization)|style_models.Styles.objects.filter(employee__name_en__icontains=search_input,mother_organization=request.user.mother_organization)|style_models.Styles.objects.filter(buyer__name__icontains=search_input,mother_organization=request.user.mother_organization)

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        styles = style_models.Styles.objects.filter(style_number__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|style_models.Styles.objects.filter(style_description__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|style_models.Styles.objects.filter(branch__name_en__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|style_models.Styles.objects.filter(team__team__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|style_models.Styles.objects.filter(sister_organization__name_en__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|style_models.Styles.objects.filter(costing_approval_status__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|style_models.Styles.objects.filter(employee__name_en__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|style_models.Styles.objects.filter(buyer__name__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)

    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        styles = style_models.Styles.objects.filter(style_number__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization, team__id__in=list(teams))|style_models.Styles.objects.filter(style_description__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization, team__id__in=list(teams))|style_models.Styles.objects.filter(branch__name_en__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization, team__id__in=list(teams))|style_models.Styles.objects.filter(team__team__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization, team__id__in=list(teams))|style_models.Styles.objects.filter(sister_organization__name_en__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization, team__id__in=list(teams))|style_models.Styles.objects.filter(costing_approval_status__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization, team__id__in=list(teams))|style_models.Styles.objects.filter(employee__name_en__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization, team__id__in=list(teams))|style_models.Styles.objects.filter(buyer__name__icontains=search_input,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization, team__id__in=list(teams))

    style_lists = []
    for style in styles:
        budgeted_styles = budget_models.Budgets.objects.filter(style=style)
        if budgeted_styles.exists():
            for budget in budgeted_styles:
                if budget.budget_name.management_budget_submit_status == "Approved":
                    style_lists.append({'style': style, 'editable': False})
                else:
                    style_lists.append({'style': style, 'editable': True})
        else:
            style_lists.append({'style': style, 'editable': True})

    context={
        'style_lists': style_lists
    }

    return render(request, 'merchant_app/query/style/search.html', context)


#style copy

def style_copy_views(request,id):

    style_copy_form = style_forms.StyleCopyForm(initial={'style':style_models.Styles.objects.get(id = id).style_number})
    
    if request.method == "POST":
        style_copy_form = style_forms.StyleCopyForm(request.POST)
        if style_copy_form.is_valid():
            copied_style =  style_models.Styles.objects.get(id = id)
            main_style = style_models.Styles.objects.get(id = id)
            try:
            
                copied_style.season = style_copy_form.cleaned_data['season']
                copied_style.inquiry_recevie_date = style_copy_form.cleaned_data['inquiry_receive_date']
                copied_style.created_date = date.today()
                copied_style.is_cost_submit_status="Not Submit"
                copied_style.style_number=style_copy_form.cleaned_data['style']
                copied_style.is_cost_submit_status="Approved"
                
                copied_style.pk=None

                copied_style.save()
            except Exception as e:
                messages.error(request,"Style With Inquiry Year,Season and Name are Same ")
                return redirect('merchant_style_index')

            # fabric_model
            # style
            # create_by_user
            # AccessoryMaterialsMOdel:
            # style
            # create_by_user

            #fabric Copy
            try:
                fabric_materials = fabric_models.FabricMaterials.objects.filter(style=main_style)
                for material in fabric_materials:
                    main_material_id = material.id
                    golbal_fabric_obj=fabric_models.Fabrics.objects.get(id=material.fabric.id)
                    golbal_fabric_obj.pk=None
                    golbal_fabric_obj.save()
                    material.fabric=golbal_fabric_obj
                    material.style=copied_style
                    material.create_by_user = request.user
                    material.pk=None
                    material.save()
                    # print("MAIN STYLE", main_style, "ID",main_style.id,"material",main_material.id, "New Mat id", material.id)

                    
                    costing = fabric_models.FabricsCostings.objects.get(style=main_style,fabric__id=main_material_id)
                    costing.style=copied_style
                    costing.fabric=material
                    
                    costing.create_by_user = request.user
                    costing.pk=None
                    costing.save()
                    

                accessory_materials = accessory_models.AccesoriesMaterials.objects.filter(style=main_style)
                for material in accessory_materials:
                    main_material_id = material.id
                    main_material = material
                    material.style=copied_style
                    material.create_by_user = request.user
                    material.pk=None
                    material.save()
                    
                    costing = accessory_models.AccessoryCostings.objects.get(style=main_style, accessory__id = main_material_id)

                    costing.style=copied_style
                    costing.accessory=material
                    costing.create_by_user = request.user
                    

                    costing.pk=None
                    costing.save()
                    

                embroidery_materials = embroidery_models.Embroideries.objects.filter(style=main_style)
                for material in  embroidery_materials:
                    
                    main_material = material.id
                    material.style=copied_style
                    material.create_by_user = request.user
                    material.pk=None
                    material.save()
                    try:
                        costing = embroidery_models.EmbroideryCosts.objects.get(style=main_style, embroidery__id = main_material)
                        costing.style=copied_style
                        costing.embroidery=material
                        costing.create_by_user = request.user
                        costing.pk=None
                        costing.save()
                    except:
                        pass
                    
                print_materials = print_models.Prints.objects.filter(style=main_style)
                for material in  print_materials:
                    main_material = material.id
                    material.style=copied_style
                    material.create_by_user = request.user
                    material.pk=None
                    material.save()
                    try:
                        costing = print_models.PrintCosts.objects.get(style=main_style, print_object__id = main_material)
                        costing.style=copied_style
                        costing.print_object=material
                        costing.create_by_user = request.user
                        costing.pk=None
                        costing.save()
                    except:
                        pass
                    

                wash_materials = wash_models.Washings.objects.filter(style=main_style)
                for material in  wash_materials:
                    main_material = material.id
                    material.style=copied_style
                    material.create_by_user = request.user
                    material.pk=None
                    material.save()
                    try:
                        costing = wash_models.WashingCosts.objects.get(style=main_style, washing__id = main_material)
                        costing.style=copied_style
                        costing.washing=material
                        costing.create_by_user = request.user
                        costing.pk=None
                        costing.save()
                    except:
                        pass



                cm_costs = cm_models.CMCosts.objects.get(style__id=main_style.id)
                cm_costs.style= copied_style
                cm_costs.create_by_user = request.user
                cm_costs.pk=None
                cm_costs.save()

                commercial= commercial_and_other_models.CommercialAndOtherCostings.objects.get(style__id=main_style.id)
                commercial.style=copied_style
                commercial.create_by_user = request.user
                commercial.pk =None
                commercial.save()

                test_cost = material_test_models.MaterialTestCosts.objects.get(style__id = main_style.id)

                test_cost.style = copied_style
                test_cost.create_by_user = request.user
                test_cost.pk = None
                test_cost.save()
                messages.success(request,"Style Copied Successfully !")
                return redirect('merchant_style_index')
            except Exception as e:
                print("Exception is",e)
                try:
                #     fabric_models.FabricMaterials.objects.filter(style=copied_style).delete()
                    fabric_models.FabricsCostings.objects.filter(style=copied_style).delete()

                    fabric_models.FabricMaterials.objects.filter(style=copied_style).delete()
                    accessory_models.AccessoryCostings.objects.filter(style=copied_style).delete()


                    accessory_models.AccesoriesMaterials.objects.filter(style=copied_style).delete()
                    embroidery_models.EmbroideryCosts.objects.filter(style=copied_style).delete()

                    embroidery_models.Embroideries.objects.filter(style=copied_style).delete()
                    print_models.PrintCosts.objects.filter(style=copied_style).delete()

                    print_models.Prints.objects.filter(style=copied_style).delete()
                    wash_models.WashingCosts.objects.get(style=copied_style).delete()
                    wash_models.Washings.objects.filter(style=copied_style).delete()
                    cm_models.CMCosts.objects.get(style__id=copied_style.id).delete()
                    commercial_and_other_models.CommercialAndOtherCostings.objects.get(style__id=copied_style.id).delete()
                    material_test_models.MaterialTestCosts.objects.get(style__id = copied_style.id).delete()
                    
                except:
                    pass

                messages.error(request,"Error Message  {}".format(e))
                return redirect('merchant_style_index')


    context = {
        'form':style_copy_form
    }
    return render(request,'merchant_app/query/style/style_copy.html', context)


@login_required
def style_print_delete_view(request,id):
    style = style_models.Styles.objects.get(id=id)
    if print_models.Prints.objects.filter(style=style).exists():
        print_mat_object = print_models.Prints.objects.get(style=style)
        if print_models.PrintCosts.objects.filter(print_object=print_mat_object).exists():
            print_cost_object = print_models.PrintCosts.objects.get(print_object=print_mat_object)
            print_cost_object.delete()
        print_mat_object.delete()
        messages.success(request,"Suceesfully Deleted the Object" )
        return redirect("merchant_style_update",style.id)
    else:
        messages.success(request,"No Print Exists" )
        return redirect("merchant_style_update",style.id)
    
@login_required
def style_embroidery_delete_view(request,id):
    style = style_models.Styles.objects.get(id=id)
    if embroidery_models.Embroideries.objects.filter(style=style).exists():
        embroidery_mat_object = embroidery_models.Embroideries.objects.get(style=style)
        if embroidery_models.EmbroideryCosts.objects.filter(embroidery=embroidery_mat_object).exists():
            embroidery_cost_object = embroidery_models.EmbroideryCosts.objects.get(embroidery=embroidery_mat_object)
            embroidery_cost_object.delete()
        embroidery_mat_object.delete()
        messages.success(request,"Suceesfully Deleted the Object" )
        return redirect("merchant_style_update",style.id)
    else:
        messages.success(request,"No Embroidery Exists")
        return redirect("merchant_style_update",style.id)
    

@login_required
def style_wash_delete_view(request,id):
    style = style_models.Styles.objects.get(id=id)
    if wash_models.Washings.objects.filter(style=style).exists():
        wash_mat_object = wash_models.Washings.objects.get(style=style)
        if wash_models.WashingCosts.objects.filter(washing=wash_mat_object).exists():
            wash_cost_object = wash_models.WashingCosts.objects.filter(washing=wash_mat_object)
            wash_cost_object.delete()
        wash_mat_object.delete()
        messages.success(request,"Suceesfully Deleted the Object" )
        return redirect("merchant_style_update",style.id)
    else:
        messages.success(request,"No Wash Exists" )
        return redirect("merchant_style_update",style.id)
    
@login_required
def style_test_delete_view(request,id):
    style = style_models.Styles.objects.get(id=id)
    if material_test_models.MaterialTestCosts.objects.filter(style=style).exists():
        test_object = material_test_models.MaterialTestCosts.objects.get(style=style)
        test_object.delete()
        messages.success(request,"Suceesfully Deleted the Object" )
        return redirect("merchant_style_update",style.id)
    else:
        messages.success(request,"No Test Cost Exists" )
        return redirect("merchant_style_update",style.id)

@login_required
def style_cm_cost_delete_view(request,id):
    style = style_models.Styles.objects.get(id=id)
    if cm_models.CMCosts.objects.filter(style=style).exists():
        cm_object = cm_models.CMCosts.objects.get(style=style)
        cm_object.delete()
        messages.success(request,"Suceesfully Deleted the Object" )
        return redirect("merchant_style_update",style.id)
    else:
        messages.success(request,"No CM Cost Exists" )
        return redirect("merchant_style_update",style.id)


@login_required
def style_commercical_cost_delete_view(request,id):
    style = style_models.Styles.objects.get(id=id)
    if commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style=style).exists():
        commercial_object = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style=style)
        commercial_object.delete()
        messages.success(request,"Suceesfully Deleted the Object" )
        return redirect("merchant_style_update",style.id)
    else:
        messages.success(request,"No CM Cost Exists" )
        return redirect("merchant_style_update",style.id)




