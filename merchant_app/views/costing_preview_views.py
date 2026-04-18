from django.contrib.auth.decorators import login_required
from merchant_app.models import style_models, merchant_team_user_models, fabric_models, accessory_models, wash_models, embroidery_models, print_models, material_test_models, cm_models, commercial_and_other_models, accessory_unit_models, fabric_unit_models,budget_models
from merchant_app.views import global_function
from django.forms import formset_factory
from merchant_app.forms import costing_preview_forms
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages

@login_required

def costing_preview_before_approval(request, id):
    # try:
    temp_obj=None
    get_budget=budget_models.Budgets.objects.filter(style__id=id)
    for item in get_budget:
        budget_obj=budget_models.BudgetNames.objects.get(id=item.budget_name.id)
        if budget_obj.management_budget_submit_status == 'Approved':
            temp_obj=budget_obj
    # except:
    #     pass
    if request.user.is_superuser == True:
        style_list = style_models.Styles.objects.get(id=id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        style_list = style_models.Styles.objects.get(id=id, mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        style_list = style_models.Styles.objects.get(id=id, sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        style_list = style_models.Styles.objects.get(id=id, team__id__in=list(teams))
    
    style_id = style_list.id     
    costing_summary =  global_function.costing_summary_calculation(style_id)
    pending_fabric_cost = fabric_models.FabricMaterials.objects.filter(style__id = style_id, cost_fabric__isnull = True)
    fabric_cost_list = fabric_models.FabricsCostings.objects.filter(style__id=style_id)
    pending_accessories_cost = accessory_models.AccesoriesMaterials.objects.filter(style__id = style_id, cost_accessory__isnull = True).order_by('accesory__unit_type__type')
    accessory_cost_list = accessory_models.AccessoryCostings.objects.filter(style__id=style_id)
    pre_washing_cost_list = wash_models.WashingCosts.objects.filter(style__id=style_id)
    pre_washing_material = wash_models.Washings.objects.filter(style__id=style_id)
    
    if pre_washing_cost_list:
        washing_cost_list = pre_washing_cost_list[0]
    
    else:
        washing_cost_list = ''

    pre_embroidery_cost_list = embroidery_models.EmbroideryCosts.objects.filter(style__id=style_id)
    pre_embroidery_material = embroidery_models.Embroideries.objects.filter(style__id=style_id)
    
    if pre_embroidery_cost_list:
        embroidery_cost_list = pre_embroidery_cost_list[0]
    else:
        embroidery_cost_list = ''

    pre_print_cost_list = print_models.PrintCosts.objects.filter(style__id=style_id)
    pre_print_material = print_models.Prints.objects.filter(style__id=style_id)
    if pre_print_cost_list:
        print_cost_list = pre_print_cost_list[0]
    
    else:
        print_cost_list = ''

    material_test_cost_list = material_test_models.MaterialTestCosts.objects.filter(style__id=style_id)
    
    if material_test_cost_list:
        material_test_cost_list = material_test_cost_list[0]
    
    else:
        material_test_cost_list = ''

    pre_cm_cost_list = cm_models.CMCosts.objects.filter(style__id=style_id)
    
    if pre_cm_cost_list:
        cm_cost_list = pre_cm_cost_list[0]
    
    else:
        cm_cost_list = ''

    pre_commercial_and_other_cost = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id= style_id)
    
    if pre_commercial_and_other_cost:
        commercial_and_other_cost = pre_commercial_and_other_cost[0]
    
    else:
        commercial_and_other_cost = ''    
    if costing_summary['others']!=0:

        costing_others = costing_summary['others']
       
    else:
        costing_others =0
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
            'others': costing_others,
            'landed_cost': costing_summary['landed_cost'],
            'courier_cost': costing_summary['courier_cost'],
            'test_cost':costing_summary['total_test_cost'],
            'grand_total_accessory_cost' : costing_summary['grand_total_accessory_cost']
        }

    fabric_material_unit_cost_form_set = formset_factory(costing_preview_forms.FabricMaterialCostFormDevelopment, extra=len(pending_fabric_cost))
    fabric_cost_form_set = fabric_material_unit_cost_form_set(prefix='fabric') if len(pending_fabric_cost) != 0 else ''
    before_fabric_costing = zip(pending_fabric_cost, fabric_cost_form_set)
    query_sets = []

    if pending_accessories_cost:

        for item in pending_accessories_cost:           
            query_sets.append(accessory_unit_models.AccessoryUnits.objects.filter(type = item.accesory.unit_type))

    accessory_material_unit_cost_form_set = formset_factory(costing_preview_forms.AccesoriesForm, extra=len(pending_accessories_cost))
    accessory_cost_form_set = accessory_material_unit_cost_form_set(prefix='accessory') if len(pending_accessories_cost) != 0 else ''
    
    for form, queryset in zip(accessory_cost_form_set, query_sets):
        form.fields['costing_unit'].queryset = queryset

    before_accessory_costing = zip(pending_accessories_cost, accessory_cost_form_set)
    before_washing_cost_form = ''
    
    if pre_washing_material.exists() and not pre_washing_cost_list.exists():
        before_washing_cost_form = costing_preview_forms.SuperUserCreateWashingCostForm()    

    before_embroidery_cost_form = ''

    if pre_embroidery_material.exists() and not pre_embroidery_cost_list.exists():
        before_embroidery_cost_form = costing_preview_forms.SuperUserCreateEmbroideryCostForm()   

    before_print_cost_form = ''
    
    if pre_print_material.exists() and not pre_print_cost_list.exists():
        before_print_cost_form = costing_preview_forms.SuperUserCreatePrintCostForm()    

    before_material_test_cost_form = ''

    if material_test_cost_list == '':
        before_material_test_cost_form = costing_preview_forms.SuperUserCreateMaterialTestCostForm()

    before_cm_cost_form = ''

    if cm_cost_list == '':
        before_cm_cost_form = costing_preview_forms.SuperUserCreateCMCostForm()    

    before_commercial_cost_form = ''
    
    if commercial_and_other_cost == '':
        before_commercial_cost_form = costing_preview_forms.SuperUserCreateCommercialAndOtherCostForm()    

    all_item_is_costed = fabric_cost_form_set == '' and accessory_cost_form_set == '' and before_washing_cost_form == '' and before_cm_cost_form == '' and before_commercial_cost_form == '' and before_embroidery_cost_form == '' and before_print_cost_form == '' and before_material_test_cost_form == ''
    
    if request.method == 'POST' and all_item_is_costed != True and 'cost_submit' in request.POST:       
        fabric_cost_form_set = fabric_material_unit_cost_form_set(request.POST, prefix='fabric') 
        accessory_cost_form_set = accessory_material_unit_cost_form_set(request.POST, prefix='accessory')
        before_washing_cost_form = costing_preview_forms.SuperUserCreateWashingCostForm(request.POST) if before_washing_cost_form != '' else ''
        before_embroidery_cost_form = costing_preview_forms.SuperUserCreateEmbroideryCostForm(request.POST) if before_embroidery_cost_form != '' else ''
        before_print_cost_form = costing_preview_forms.SuperUserCreatePrintCostForm(request.POST) if before_print_cost_form != '' else ''
        before_material_test_cost_form = costing_preview_forms.SuperUserCreateMaterialTestCostForm(request.POST) if before_material_test_cost_form != '' else ''
        before_cm_cost_form = costing_preview_forms.SuperUserCreateCMCostForm(request.POST) if before_cm_cost_form != '' else ''
        before_commercial_cost_form = costing_preview_forms.SuperUserCreateCommercialAndOtherCostForm(request.POST) if before_commercial_cost_form != '' else ''
        
        if fabric_cost_form_set.is_valid():
            
            for form, item in zip(fabric_cost_form_set, pending_fabric_cost):
                final_form = form.save(commit=False)
                
                if form.cleaned_data['cost_per_unit'] != None:
                    try:
                        unit_conversion = fabric_unit_models.FabricUnitConversion.objects.get(from_unit = form.cleaned_data['costing_unit'], to_unit = item.unit)
                        converted_unit_price = form.cleaned_data['cost_per_unit'] / unit_conversion.measurement
                    except:
                        
                        messages.error(request, '{} is not added. Please add the Unit conversion of {} to {}'.format(item,form.cleaned_data['costing_unit'],item.unit))
                        print("Test Unit")
                        continue
                    fabric_models.FabricsCostings.objects.create(
                        style = item.style,
                        fabric = item,
                        cost_per_unit = converted_unit_price,
                        create_by_user = request.user,
                        created_by_employee = request.user.username,
                        mother_organization = item.mother_organization,
                        sister_organization = item.sister_organization,
                        branch = item.branch)
                
                else:
                    continue

        if accessory_cost_form_set.is_valid():
            
            for form, item in zip(accessory_cost_form_set, pending_accessories_cost):
                final_form = form.save(commit=False)
                
                if form.cleaned_data['cost_per_unit'] != None:
                    unit_id = form.cleaned_data['costing_unit']
                    # print("UNIT ID",unit_id.type.id, "TO Unit",item.unit.type.id)
                    try: 
                        coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=unit_id, to_unit=item.unit, type=item.accesory.unit_type)
                        
                        converted_unit_price = form.cleaned_data['cost_per_unit'] / coefficient.co_efficient_multiply_factor
                        accessory_models.AccessoryCostings.objects.create(
                            style = item.style,
                            accessory = item,
                            cost_per_unit = converted_unit_price,
                            create_by_user = request.user,
                            created_by_employee = request.user.username,
                            mother_organization = item.mother_organization,
                            sister_organization = item.sister_organization,
                            branch = item.branch)
                    except Exception as e:
                        messages.error(request, '{} is not added. Please add the Unit conversion of {} to {} Error {}'.format(item,unit_id,item.unit,e))
                        continue
                
                else:
                    continue
        
        try:
            washing = wash_models.Washings.objects.get(style__id = id)
        
        except:
            washing = None

        if before_washing_cost_form != '':
            
            if before_washing_cost_form.is_valid() and washing:                
                new_form = before_washing_cost_form.save(commit=False)
                new_form.style = style_list
                new_form.mother_organization = style_list.mother_organization
                new_form.sister_organization = style_list.sister_organization
                new_form.branch = style_list.branch
                new_form.washing = washing
                new_form.save()
            
            else:
                print("before_washing_cost_form.is_valid()",before_washing_cost_form.errors)

        try:            
            embroidery = embroidery_models.Embroideries.objects.get(style__id = id)
        
        except:
            embroidery = None
        
        if before_embroidery_cost_form != '':

            if before_embroidery_cost_form.is_valid() and embroidery:
                new_form = before_embroidery_cost_form.save(commit=False)
                new_form.style = style_list
                new_form.mother_organization = style_list.mother_organization
                new_form.sister_organization = style_list.sister_organization
                new_form.branch = style_list.branch
                new_form.embroidery = embroidery
                new_form.save()

        try:            
            print_object = print_models.Prints.objects.get(style__id = id)
        
        except:
            print_object = None
        
        if before_print_cost_form != '':
            
            if before_print_cost_form.is_valid() and print_object:
                new_form = before_print_cost_form.save(commit=False)
                new_form.style = style_list
                new_form.mother_organization = style_list.mother_organization
                new_form.sister_organization = style_list.sister_organization
                new_form.branch = style_list.branch
                new_form.print_object = print_object
                new_form.save()

        if before_cm_cost_form != '':
           
            if before_cm_cost_form.is_valid():        
                form = before_cm_cost_form.save(commit=False)                
                form.style = style_list

                try:
                
                    if request.POST.getlist('others')[0]:
                        form.others = request.POST.getlist('others')[0]
                except:
               
                    form.others = 0

                form.mother_organization = style_list.mother_organization
                form.sister_organization = style_list.sister_organization
                form.branch = style_list.branch             
                form.save()

        if before_material_test_cost_form != '':
            
            if before_material_test_cost_form.is_valid():
                
                material_test_models.MaterialTestCosts.objects.create(
                        fabric_test_description=before_material_test_cost_form.cleaned_data['fabric_test_description'],
                        fabric_test_cost=before_material_test_cost_form.cleaned_data['fabric_test_cost'],
                        trim_test_description=before_material_test_cost_form.cleaned_data['trim_test_description'],
                        trim_test_cost=before_material_test_cost_form.cleaned_data['trim_test_cost'],
                        thread_test_description=before_material_test_cost_form.cleaned_data['thread_test_description'],
                        thread_test_cost=before_material_test_cost_form.cleaned_data['thread_test_cost'],
                        wash_test_description=before_material_test_cost_form.cleaned_data['wash_test_description'],
                        wash_test_cost=before_material_test_cost_form.cleaned_data['wash_test_cost'],
                        embroidery_test_description=before_material_test_cost_form.cleaned_data['embroidery_test_description'],                        
                        embroidery_test_cost=before_material_test_cost_form.cleaned_data['embroidery_test_cost'],                        
                        print_test_description=before_material_test_cost_form.cleaned_data['print_test_description'],                        
                        print_test_cost=before_material_test_cost_form.cleaned_data['print_test_cost'],                        
                        style = style_list)

        if before_commercial_cost_form != '':
            
            if before_commercial_cost_form.is_valid():             
                agent_commision1 = before_commercial_cost_form.cleaned_data['agent_commision1']
                agent_commision1_is_percent = before_commercial_cost_form.cleaned_data['agent_commision1_is_percent']
                agent_commision2 = before_commercial_cost_form.cleaned_data['agent_commision2']
                agent_commision2_is_percent = before_commercial_cost_form.cleaned_data['agent_commision2_is_percent']
                commercial_cost = before_commercial_cost_form.cleaned_data['commercial_cost']
                commercial_cost_is_percent = before_commercial_cost_form.cleaned_data['commercial_cost_is_percent']
                profit_margin = before_commercial_cost_form.cleaned_data['profit_margin']
                profit_margin_is_percent = before_commercial_cost_form.cleaned_data['profit_margin_is_percent']
                freight = before_commercial_cost_form.cleaned_data['freight']
                insurance = before_commercial_cost_form.cleaned_data['insurance']
                duty = before_commercial_cost_form.cleaned_data['duty']
                duty_is_percent = before_commercial_cost_form.cleaned_data['duty_is_percent']
                remarks = before_commercial_cost_form.cleaned_data['remarks']
                courier_cost=before_commercial_cost_form.cleaned_data['courier_cost']
                others = before_commercial_cost_form.cleaned_data['others']
                
                commercial_and_other_models.CommercialAndOtherCostings.objects.create(
                        agent_commision1=agent_commision1,
                        agent_commision1_is_percent=agent_commision1_is_percent,
                        agent_commision2=agent_commision2, 
                        agent_commision2_is_percent= agent_commision2_is_percent,
                        commercial_cost=commercial_cost,
                        commercial_cost_is_percent=commercial_cost_is_percent,
                        profit_margin=profit_margin,
                        profit_margin_is_percent=profit_margin_is_percent,
                        freight=freight,
                        insurance=insurance,
                        duty=duty,
                        duty_is_percent=duty_is_percent,
                        remarks=remarks,
                        others=others,
                        courier_cost=courier_cost,
                        style = style_list)         

        return redirect('merchant_costing_preview_before_approval', id)
    
    

    if style_list.is_cost_submit_status == 'Rejected' or style_list.is_cost_submit_status == 'Approved' :        
        form = costing_preview_forms.UserCostNotSubmissionForm()
        
        if request.method == 'POST':
            form = costing_preview_forms.UserCostNotSubmissionForm(request.POST)
            
            if form.is_valid():
                
                is_cost_submit_status = form.cleaned_data['is_cost_submit_status']
                style_models.Styles.objects.filter(id=id).update(is_cost_submit_status=is_cost_submit_status)
                messages.success(request, 'Success: Style Cost Submission !!')
                return redirect('merchant_costing_preview_before_approval', id)
    
    else:
        form = costing_preview_forms.UserCostSubmissionForm()
     
        if request.method == 'POST':            
            form = costing_preview_forms.UserCostSubmissionForm(request.POST)
            
            if form.is_valid():     
                is_cost_submit_status = form.cleaned_data['is_cost_submit_status']               
                style_models.Styles.objects.filter(id=id).update(is_cost_submit_status=is_cost_submit_status)
                messages.success(request, 'Success: Status is updated !!')
                return redirect('merchant_costing_preview_before_approval', id)
    
    context = {
        'fabric_description': fabric_description,
        'style': style_list,
        'fabric_cost_list': fabric_cost_list,
        'accessory_cost_list' : accessory_cost_list,
        'washing': washing_cost_list,
        'embroidery_cost_list': embroidery_cost_list,
        'print_cost_list': print_cost_list,
        'material_test_cost_list': material_test_cost_list,
        'cm_cost': cm_cost_list,
        'form': form,
        'team': style_list.team,        
        'pending_fabric_cost': pending_fabric_cost,
        'before_fabric_costing': before_fabric_costing,
        'fabric_cost_form_set': fabric_cost_form_set,
        'pending_accessories_cost': pending_accessories_cost,
        'before_accessory_costing': before_accessory_costing,
        'accessory_cost_form_set': accessory_cost_form_set,
        'before_washing_cost_form': before_washing_cost_form,
        "before_embroidery_cost_form": before_embroidery_cost_form,
        'before_print_cost_form': before_print_cost_form,
        'before_material_test_cost_form' : before_material_test_cost_form,
        'before_cm_cost_form': before_cm_cost_form,
        'before_commercial_cost_form': before_commercial_cost_form,
        'all_item_is_costed': all_item_is_costed,    
        'temp_obj':temp_obj,    
    }
    
    return render(request, 'merchant_app/query/costing/before_approval/preview.html', context)

@login_required

def costing_preview_fabric_details_view(request,id):
    get_fabric_cost = fabric_models.FabricsCostings.objects.get(id = id)

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=get_fabric_cost.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=get_fabric_cost.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=get_fabric_cost.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=get_fabric_cost.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    context = {
        'fabric_cost': get_fabric_cost
    }

    return render(request, 'merchant_app/query/costing/before_approval/fabric/details.html', context)

@login_required

def costing_preview_fabric_delete_view(request, id):    
    selected_fabric_cost = get_object_or_404(fabric_models.FabricsCostings, id=id)

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=selected_fabric_cost.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_fabric_cost.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_fabric_cost.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_fabric_cost.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    style_id = selected_fabric_cost.style.id
    selected_fabric_cost.delete()
    messages.success(request, 'Success: Fabric Costing is eleted')
    return redirect('merchant_costing_preview_before_approval', style_id)

@login_required

def costing_preview_accessory_delete_view(request, id):
    accessory = accessory_models.AccessoryCostings.objects.get(id = id)

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=accessory.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=accessory.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=accessory.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=accessory.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    style_id = accessory.style.id
    accessory.delete()
    return redirect('merchant_costing_preview_before_approval', style_id)

@login_required

def costing_preview_wash_cost_update_view(request, id):
    washing_costing = wash_models.WashingCosts.objects.get(id = id)

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=washing_costing.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=washing_costing.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=washing_costing.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=washing_costing.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    form = costing_preview_forms.SuperUserCreateWashingCostForm(instance = washing_costing)
    
    if request.method == 'POST':
        form = costing_preview_forms.SuperUserCreateWashingCostForm(request.POST, instance=washing_costing)
        
        if form.is_valid():
            form.save()
            messages.success(request, 'Success: Washing Cost is updated')
            return redirect('merchant_costing_preview_before_approval', washing_costing.style.id)
            
    context = {
        'form': form,
    }

    return render(request, 'merchant_app/query/costing/before_approval/wash/update.html', context)

@login_required

def costing_preview_wash_cost_delete_view(request, id):
    selected_washing_cost = wash_models.WashingCosts.objects.get(id = id)  

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=selected_washing_cost.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_washing_cost.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_washing_cost.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_washing_cost.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    style_id = selected_washing_cost.style.id
    selected_washing_cost.delete()
    messages.success(request, 'Success: Washing Cost Deleted')
    return redirect('merchant_costing_preview_before_approval', style_id)

@login_required

def costing_preview_embroidery_cost_update_view(request, id):
    embroidery_cost_list = embroidery_models.EmbroideryCosts.objects.get(id = id) 

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=embroidery_cost_list.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=embroidery_cost_list.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=embroidery_cost_list.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=embroidery_cost_list.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
             
    form = costing_preview_forms.SuperUserCreateEmbroideryCostForm(instance= embroidery_cost_list)
    
    if request.method == 'POST':
        form = costing_preview_forms.SuperUserCreateEmbroideryCostForm(request.POST, instance= embroidery_cost_list)

        if form.is_valid():
            new_form = form.save(commit=False)
            new_form.save()
            messages.success(request, 'Success: Embroidery Cost is Updated!!')
            return redirect('merchant_costing_preview_before_approval', style_list.id)
    
    context = {
        'form': form
    }

    return render(request, 'merchant_app/query/costing/before_approval/embroidery/update.html', context)

@login_required

def costing_preview_embroidery_cost_delete_view(request, id):
    selected_embroidery_cost = embroidery_models.EmbroideryCosts.objects.get(id = id) 

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=selected_embroidery_cost.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_embroidery_cost.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_embroidery_cost.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_embroidery_cost.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    style_id = style_list.id 
    selected_embroidery_cost.delete()
    messages.success(request, 'Success: Embroidery Cost Deleted')
    return redirect('merchant_costing_preview_before_approval', style_id)

@login_required

def costing_preview_print_cost_update_view(request, id):
    print_cost_list = print_models.PrintCosts.objects.get(id = id)

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=print_cost_list.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=print_cost_list.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=print_cost_list.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=print_cost_list.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
             
    form = costing_preview_forms.SuperUserCreatePrintCostForm(instance= print_cost_list)
    
    if request.method == 'POST':
        form = costing_preview_forms.SuperUserCreatePrintCostForm(request.POST, instance= print_cost_list)

        if form.is_valid():
            new_form = form.save(commit=False)
            new_form.save()
            messages.success(request, 'Success: Print Cost is Updated!!')
            return redirect('merchant_costing_preview_before_approval', style_list.id)
    
    context = {
        'form': form
    }

    return render(request, 'merchant_app/query/costing/before_approval/print/update.html', context)

@login_required

def costing_preview_print_cost_delete_view(request, id):
    selected_print_cost = print_models.PrintCosts.objects.get(id = id)  

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=selected_print_cost.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_print_cost.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_print_cost.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_print_cost.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_print_cost.delete()
    messages.success(request, 'Success: Print Cost Deleted')
    return redirect('merchant_costing_preview_before_approval', style_list.id)

@login_required

def costing_preview_material_test_cost_update_view(request, id):
    material_testing = material_test_models.MaterialTestCosts.objects.get(id = id)

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=material_testing.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=material_testing.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=material_testing.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=material_testing.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    form = costing_preview_forms.SuperUserCreateMaterialTestCostForm(instance = material_testing)
    
    if request.method == 'POST':
        form = costing_preview_forms.SuperUserCreateMaterialTestCostForm(request.POST, instance=material_testing)

        if form.is_valid():
            form.save()
            messages.success(request, 'Success: Material Test Costing is updated')
            return redirect('merchant_costing_preview_before_approval', style_list.id)
            
    context = {
        'form': form
    }

    return render(request, 'merchant_app/query/costing/before_approval/material_test/update.html', context)

@login_required

def costing_preview_material_test_cost_delete_view(request,id):
    selected_material_test_cost = material_test_models.MaterialTestCosts.objects.get(id = id)

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=selected_material_test_cost.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_material_test_cost.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_material_test_cost.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=selected_material_test_cost.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    selected_material_test_cost.delete()
    messages.success(request, 'Success: Material Test Costing is deleted')
    return redirect('merchant_costing_preview_before_approval', style_list.id)

@login_required

def costing_preview_cm_cost_update_view(request,id):
    cm_costing = cm_models.CMCosts.objects.get(id = id)    

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=cm_costing.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=cm_costing.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=cm_costing.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=cm_costing.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    form = costing_preview_forms.SuperUserCreateCMCostForm(instance=cm_costing)
    
    if request.method == 'POST':
        form = costing_preview_forms.SuperUserCreateCMCostForm(request.POST, instance=cm_costing)
        
        if form.is_valid():
            form.save()
            messages.success(request, 'Success: CM Updated')
            return redirect('merchant_costing_preview_before_approval', style_list.id)
            
    context = {
        'form': form
    }

    return render(request, 'merchant_app/query/costing/before_approval/cm/update.html', context)

@login_required

def costing_preview_cm_cost_delete_view(request, id):
    cm_costing = cm_models.CMCosts.objects.get(id = id)    

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=cm_costing.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=cm_costing.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=cm_costing.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=cm_costing.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    cm_costing.delete()
    messages.success(request, "CM is deleted")
    return redirect('merchant_costing_preview_before_approval', style_list.id)

@login_required

def costing_preview_commercial_cost_update_view(request, id):
    commercial_and_other_cost = commercial_and_other_models.CommercialAndOtherCostings.objects.get(id = id)

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=commercial_and_other_cost.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=commercial_and_other_cost.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=commercial_and_other_cost.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=commercial_and_other_cost.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    form = costing_preview_forms.SuperUserCreateCommercialAndOtherCostForm(instance = commercial_and_other_cost)
    
    if request.method == 'POST':
        form = costing_preview_forms.SuperUserCreateCommercialAndOtherCostForm(request.POST, instance=commercial_and_other_cost)
        
        if form.is_valid():
            form.save()
            messages.success(request, 'Success: Commercial And Other Cost Updated')
            return redirect('merchant_costing_preview_before_approval', style_list.id)            
    
    context = {
        'form': form
    }

    return render(request, 'merchant_app/query/costing/before_approval/commercial/update.html', context)

@login_required

def costing_preview_commercial_cost_delete_view(request,id):
    commercial_and_other_cost = commercial_and_other_models.CommercialAndOtherCostings.objects.get(id = id)

    if request.user.is_superuser == True:

        try:
            style_list = style_models.Styles.objects.get(id=commercial_and_other_cost.style.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=commercial_and_other_cost.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            style_list = style_models.Styles.objects.get(id=commercial_and_other_cost.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)        
        
        try:
            style_list = style_models.Styles.objects.get(id=commercial_and_other_cost.style.id, team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    commercial_and_other_cost.delete()
    messages.success(request, "Commercial is deleted")
    return redirect('merchant_costing_preview_before_approval', style_list.id)

@login_required

def costing_preview_approval(request, id):
    
    if request.user.is_superuser == True:
        style_list = style_models.Styles.objects.get(id=id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        style_list = style_models.Styles.objects.get(id=id, mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        style_list = style_models.Styles.objects.get(id=id, sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        style_list = style_models.Styles.objects.get(id=id, team__id__in=list(teams))

    form_status = costing_preview_forms.UserCostApprovalStatusForm()
    comment_form = costing_preview_forms.StyleCostingCommentForm()
    
    if request.method == 'POST':
        form_status = costing_preview_forms.UserCostApprovalStatusForm(request.POST)
        comment_form = costing_preview_forms.StyleCostingCommentForm(request.POST)
        
        if form_status.is_valid() and comment_form.is_valid():
            is_cost_submit_status = form_status.cleaned_data['approval_is_cost_submit_status']
            comment= comment_form.cleaned_data['costing_rejection_comment']
            
            if (is_cost_submit_status == 'Rejected' or is_cost_submit_status == 'Not Submit') and comment == '':
                messages.warning(request, 'warning: please insert the cause of cost rejection or submission again')
                return redirect('merchant_costing_preview_approval', style_list.id)
            
            elif is_cost_submit_status == '':
                messages.warning(request, 'warning: please insert a status')
                return redirect('merchant_costing_preview_approval', style_list.id)
            
            else:
                
                if is_cost_submit_status == 'Approved':
                    comment = '' 
                
                style_models.Styles.objects.filter(id=id).update(is_cost_submit_status=is_cost_submit_status, costing_rejection_comment= comment)

                if is_cost_submit_status == 'Approved':
                    messages.success(request, 'Success: Style Cost is approved !!')

                else:
                    messages.success(request, 'Success: Style Cost is rejected !!')

                return redirect('merchant_costing_dashboard_approval')
    
    style_id = style_list.id     
    costing_summary =  global_function.costing_summary_calculation(style_id)
    pending_fabric_cost = fabric_models.FabricMaterials.objects.filter(style__id = style_id, cost_fabric__isnull = True)
    fabric_cost_list = fabric_models.FabricsCostings.objects.filter(style__id=style_id)
    pending_accessories_cost = accessory_models.AccesoriesMaterials.objects.filter(style__id = style_id, cost_accessory__isnull = True).order_by('accesory__unit_type__type')
    accessory_cost_list = accessory_models.AccessoryCostings.objects.filter(style__id=style_id)
    pre_washing_cost_list = wash_models.WashingCosts.objects.filter(style__id=style_id)
    pre_washing_material = wash_models.Washings.objects.filter(style__id=style_id)
    
    if pre_washing_cost_list:
        washing_cost_list = pre_washing_cost_list[0]
    
    else:
        washing_cost_list = ''

    pre_embroidery_cost_list = embroidery_models.EmbroideryCosts.objects.filter(style__id=style_id)
    pre_embroidery_material = embroidery_models.Embroideries.objects.filter(style__id=style_id)
    
    if pre_embroidery_cost_list:
        embroidery_cost_list = pre_embroidery_cost_list[0]
    else:
        embroidery_cost_list = ''

    pre_print_cost_list = print_models.PrintCosts.objects.filter(style__id=style_id)
    pre_print_material = print_models.Prints.objects.filter(style__id=style_id)
    if pre_print_cost_list:
        print_cost_list = pre_print_cost_list[0]
    
    else:
        print_cost_list = ''

    material_test_cost_list = material_test_models.MaterialTestCosts.objects.filter(style__id=style_id)
    
    if material_test_cost_list:
        material_test_cost_list = material_test_cost_list[0]
    
    else:
        material_test_cost_list = ''

    pre_cm_cost_list = cm_models.CMCosts.objects.filter(style__id=style_id)
    
    if pre_cm_cost_list:
        cm_cost_list = pre_cm_cost_list[0]
    
    else:
        cm_cost_list = ''

    pre_commercial_and_other_cost = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id= style_id)
    
    if pre_commercial_and_other_cost:
        commercial_and_other_cost = pre_commercial_and_other_cost[0]
    
    else:
        commercial_and_other_cost = ''    
    if costing_summary['others']!=0:

        costing_others = [float(x) for x in costing_summary['others']]
        costing_others=float(costing_others[0])
    else:
        costing_others =0    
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
            'grand_total_accessory_cost' : costing_summary['grand_total_accessory_cost'],
            'grand_total_print_cost': costing_summary['grand_total_print_cost'],
            'others': costing_others,
            'test_cost':costing_summary['total_test_cost'],
        }

    fabric_material_unit_cost_form_set = formset_factory(costing_preview_forms.FabricMaterialCostFormDevelopment, extra=len(pending_fabric_cost))
    fabric_cost_form_set = fabric_material_unit_cost_form_set(prefix='fabric') if len(pending_fabric_cost) != 0 else ''
    before_fabric_costing = zip(pending_fabric_cost, fabric_cost_form_set)
    query_sets = []

    if pending_accessories_cost:

        for item in pending_accessories_cost:           
            query_sets.append(accessory_unit_models.AccessoryUnits.objects.filter(type = item.accesory.unit_type))

    accessory_material_unit_cost_form_set = formset_factory(costing_preview_forms.AccesoriesForm, extra=len(pending_accessories_cost))
    accessory_cost_form_set = accessory_material_unit_cost_form_set(prefix='accessory') if len(pending_accessories_cost) != 0 else ''
    
    for form, queryset in zip(accessory_cost_form_set, query_sets):
        form.fields['costing_unit'].queryset = queryset

    before_accessory_costing = zip(pending_accessories_cost, accessory_cost_form_set)
    before_washing_cost_form = ''
    
    if pre_washing_material.exists() and not pre_washing_cost_list.exists():
        before_washing_cost_form = costing_preview_forms.SuperUserCreateWashingCostForm()    

    before_embroidery_cost_form = ''

    if pre_embroidery_material.exists() and not pre_embroidery_cost_list.exists():
        before_embroidery_cost_form = costing_preview_forms.SuperUserCreateEmbroideryCostForm()   

    before_print_cost_form = ''
    
    if pre_print_material.exists() and not pre_print_cost_list.exists():
        before_print_cost_form = costing_preview_forms.SuperUserCreatePrintCostForm()    

    before_material_test_cost_form = ''

    if material_test_cost_list == '':
        before_material_test_cost_form = costing_preview_forms.SuperUserCreateMaterialTestCostForm()

    before_cm_cost_form = ''

    if cm_cost_list == '':
        before_cm_cost_form = costing_preview_forms.SuperUserCreateCMCostForm()    

    before_commercial_cost_form = ''
    
    if commercial_and_other_cost == '':
        before_commercial_cost_form = costing_preview_forms.SuperUserCreateCommercialAndOtherCostForm()    

    all_item_is_costed = fabric_cost_form_set == '' and accessory_cost_form_set == '' and before_washing_cost_form == '' and before_cm_cost_form == '' and before_commercial_cost_form == '' and before_embroidery_cost_form == '' and before_print_cost_form == '' and before_material_test_cost_form == ''
    
    if request.method == 'POST' and all_item_is_costed != True:       
        fabric_cost_form_set = fabric_material_unit_cost_form_set(request.POST, prefix='fabric') 
        accessory_cost_form_set = accessory_material_unit_cost_form_set(request.POST, prefix='accessory')
        before_washing_cost_form = costing_preview_forms.SuperUserCreateWashingCostForm(request.POST) if before_washing_cost_form != '' else ''
        before_embroidery_cost_form = costing_preview_forms.SuperUserCreateEmbroideryCostForm(request.POST) if before_embroidery_cost_form != '' else ''
        before_print_cost_form = costing_preview_forms.SuperUserCreatePrintCostForm(request.POST) if before_print_cost_form != '' else ''
        before_material_test_cost_form = costing_preview_forms.SuperUserCreateMaterialTestCostForm(request.POST) if before_material_test_cost_form != '' else ''
        before_cm_cost_form = costing_preview_forms.SuperUserCreateCMCostForm(request.POST) if before_cm_cost_form != '' else ''
        before_commercial_cost_form = costing_preview_forms.SuperUserCreateCommercialAndOtherCostForm(request.POST) if before_commercial_cost_form != '' else ''
        
        if fabric_cost_form_set.is_valid():
            
            for form, item in zip(fabric_cost_form_set, pending_fabric_cost):
                final_form = form.save(commit=False)
                
                if form.cleaned_data['cost_per_unit'] != None:
                    unit_conversion = fabric_unit_models.FabricUnitConversion.objects.get(from_unit = form.cleaned_data['costing_unit'], to_unit = item.unit)
                    converted_unit_price = form.cleaned_data['cost_per_unit'] / unit_conversion.measurement
                    fabric_models.FabricsCostings.objects.create(
                        style = item.style,
                        fabric = item,
                        cost_per_unit = converted_unit_price,
                        create_by_user = request.user,
                        created_by_employee = request.user.username,
                        mother_organization = item.mother_organization,
                        sister_organization = item.sister_organization,
                        branch = item.branch)
                
                else:
                    continue

        if accessory_cost_form_set.is_valid():
            
            for form, item in zip(accessory_cost_form_set, pending_accessories_cost):
                final_form = form.save(commit=False)
                
                if form.cleaned_data['cost_per_unit'] != None:
                    unit_id = form.cleaned_data['costing_unit']
                    print('unit_id: ', unit_id)
                    coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=unit_id, to_unit=item.unit, type=item.accesory.unit_type)
                    converted_unit_price = form.cleaned_data['cost_per_unit'] / coefficient.co_efficient_multiply_factor
                    accessory_models.AccessoryCostings.objects.create(
                        style = item.style,
                        accessory = item,
                        cost_per_unit = converted_unit_price,
                        create_by_user = request.user,
                        created_by_employee = request.user.username,
                        mother_organization = item.mother_organization,
                        sister_organization = item.sister_organization,
                        branch = item.branch)
                
                else:
                    continue
        
        try:
            washing = wash_models.Washings.objects.get(style__id = id)
        
        except:
            washing = None

        if before_washing_cost_form != '':
            
            if before_washing_cost_form.is_valid() and washing:                
                new_form = before_washing_cost_form.save(commit=False)
                new_form.style = style_list
                new_form.mother_organization = style_list.mother_organization
                new_form.sister_organization = style_list.sister_organization
                new_form.branch = style_list.branch
                new_form.washing = washing
                new_form.save()
            
            else:
                print("before_washing_cost_form.is_valid()",before_washing_cost_form.errors)

        try:            
            embroidery = embroidery_models.Embroideries.objects.get(style__id = id)
        
        except:
            embroidery = None
        
        if before_embroidery_cost_form != '':

            if before_embroidery_cost_form.is_valid() and embroidery:
                new_form = before_embroidery_cost_form.save(commit=False)
                new_form.style = style_list
                new_form.mother_organization = style_list.mother_organization
                new_form.sister_organization = style_list.sister_organization
                new_form.branch = style_list.branch
                new_form.embroidery = embroidery
                new_form.save()

        try:            
            print_object = print_models.Prints.objects.get(style__id = id)
        
        except:
            print_object = None
        
        if before_print_cost_form != '':
            
            if before_print_cost_form.is_valid() and print_object:
                new_form = before_print_cost_form.save(commit=False)
                new_form.style = style_list
                new_form.mother_organization = style_list.mother_organization
                new_form.sister_organization = style_list.sister_organization
                new_form.branch = style_list.branch
                new_form.print_object = print_object
                new_form.save()

        if before_cm_cost_form != '':
           
            if before_cm_cost_form.is_valid():        
                form = before_cm_cost_form.save(commit=False)                
                form.style = style_list
                
                if request.POST.getlist('others')[0]:
                    form.others = request.POST.getlist('others')[0]
                
                else:
                    form.others = 0

                form.mother_organization = style_list.mother_organization
                form.sister_organization = style_list.sister_organization
                form.branch = style_list.branch             
                form.save()

        if before_material_test_cost_form != '':
            
            if before_material_test_cost_form.is_valid():
                
                material_test_models.MaterialTestCosts.objects.create(
                        fabric_test_description=before_material_test_cost_form.cleaned_data['fabric_test_description'],
                        fabric_test_cost=before_material_test_cost_form.cleaned_data['fabric_test_cost'],
                        trim_test_description=before_material_test_cost_form.cleaned_data['trim_test_description'],
                        trim_test_cost=before_material_test_cost_form.cleaned_data['trim_test_cost'],
                        thread_test_description=before_material_test_cost_form.cleaned_data['thread_test_description'],
                        thread_test_cost=before_material_test_cost_form.cleaned_data['thread_test_cost'],
                        wash_test_description=before_material_test_cost_form.cleaned_data['wash_test_description'],
                        wash_test_cost=before_material_test_cost_form.cleaned_data['wash_test_cost'],
                        embroidery_test_description=before_material_test_cost_form.cleaned_data['embroidery_test_description'],                        
                        embroidery_test_cost=before_material_test_cost_form.cleaned_data['embroidery_test_cost'],                        
                        print_test_description=before_material_test_cost_form.cleaned_data['print_test_description'],                        
                        print_test_cost=before_material_test_cost_form.cleaned_data['print_test_cost'],                        
                        style = style_list)

        if before_commercial_cost_form != '':
            
            if before_commercial_cost_form.is_valid():             
                agent_commision1 = before_commercial_cost_form.cleaned_data['agent_commision1']
                agent_commision1_is_percent = before_commercial_cost_form.cleaned_data['agent_commision1_is_percent']
                agent_commision2 = before_commercial_cost_form.cleaned_data['agent_commision2']
                agent_commision2_is_percent = before_commercial_cost_form.cleaned_data['agent_commision2_is_percent']
                commercial_cost = before_commercial_cost_form.cleaned_data['commercial_cost']
                commercial_cost_is_percent = before_commercial_cost_form.cleaned_data['commercial_cost_is_percent']
                profit_margin = before_commercial_cost_form.cleaned_data['profit_margin']
                profit_margin_is_percent = before_commercial_cost_form.cleaned_data['profit_margin_is_percent']
                freight = before_commercial_cost_form.cleaned_data['freight']
                insurance = before_commercial_cost_form.cleaned_data['insurance']
                duty = before_commercial_cost_form.cleaned_data['duty']
                duty_is_percent = before_commercial_cost_form.cleaned_data['duty_is_percent']
                remarks = before_commercial_cost_form.cleaned_data['remarks']
                courier_cost=before_commercial_cost_form.cleaned_data['courier_cost']
                others = before_commercial_cost_form.cleaned_data['others']
                
                commercial_and_other_models.CommercialAndOtherCostings.objects.create(
                        agent_commision1=agent_commision1,
                        agent_commision1_is_percent=agent_commision1_is_percent,
                        agent_commision2=agent_commision2, 
                        agent_commision2_is_percent= agent_commision2_is_percent,
                        commercial_cost=commercial_cost,
                        commercial_cost_is_percent=commercial_cost_is_percent,
                        profit_margin=profit_margin,
                        profit_margin_is_percent=profit_margin_is_percent,
                        freight=freight,
                        insurance=insurance,
                        duty=duty,
                        duty_is_percent=duty_is_percent,
                        remarks=remarks,
                        others=others,
                        courier_cost=courier_cost,
                        style = style_list)         

        return redirect('merchant_costing_preview_before_approval', id)

    if style_list.is_cost_submit_status == 'Rejected' or style_list.is_cost_submit_status == 'Approved':        
        form = costing_preview_forms.UserCostNotSubmissionForm()
        
        if request.method == 'POST':
            form = costing_preview_forms.UserCostNotSubmissionForm(request.POST)
            
            if form.is_valid():
                is_cost_submit_status = form.cleaned_data['is_cost_submit_status']
                style_models.Styles.objects.filter(id=id).update(is_cost_submit_status=is_cost_submit_status)
                messages.success(request, 'Success: Style Cost Submission !!')
                return redirect('merchant_costing_preview_before_approval', id)
    
    else:
        form = costing_preview_forms.UserCostSubmissionForm()
     
        if request.method == 'POST':            
            form = costing_preview_forms.UserCostSubmissionForm(request.POST)
            
            if form.is_valid():               
                is_cost_submit_status = form.cleaned_data['is_cost_submit_status']               
                style_models.Styles.objects.filter(id=id).update(is_cost_submit_status=is_cost_submit_status)
                messages.success(request, 'Success: Status is updated !!')
                return redirect('merchant_costing_preview_before_approval', id)
    
    context = {
        'fabric_description': fabric_description,
        'style': style_list,
        'fabric_cost_list': fabric_cost_list,
        'accessory_cost_list' : accessory_cost_list,
        'washing': washing_cost_list,
        'embroidery_cost_list': embroidery_cost_list,
        'print_cost_list': print_cost_list,
        'material_test_cost_list': material_test_cost_list,
        'cm_cost': cm_cost_list,
        'form': form,
        'team': style_list.team,        
        'pending_fabric_cost': pending_fabric_cost,
        'before_fabric_costing': before_fabric_costing,
        'fabric_cost_form_set': fabric_cost_form_set,
        'pending_accessories_cost': pending_accessories_cost,
        'before_accessory_costing': before_accessory_costing,
        'accessory_cost_form_set': accessory_cost_form_set,
        'before_washing_cost_form': before_washing_cost_form,
        "before_embroidery_cost_form": before_embroidery_cost_form,
        'before_print_cost_form': before_print_cost_form,
        'before_material_test_cost_form' : before_material_test_cost_form,
        'before_cm_cost_form': before_cm_cost_form,
        'before_commercial_cost_form': before_commercial_cost_form,
        'all_item_is_costed': all_item_is_costed,   
        'form_status' : form_status,
        'comment_form' : comment_form     
    }
    
    return render(request, 'merchant_app/query/costing/approval/preview.html', context)

# initial_costing_report

@login_required
def costing_report_view(request, style_id):
    
    
        style = style_models.Styles.objects.get(id = style_id )
    

        fabrics = fabric_models.FabricsCostings.objects.filter(style=style)
        accessories = accessory_models.AccessoryCostings.objects.filter(style = style).order_by('-id')
        try:
            wash = wash_models.WashingCosts.objects.get(style=style)
        except:
            wash = None
        try:
            embroidery = embroidery_models.EmbroideryCosts.objects.get(style=style)
        except:
            embroidery =None
        try:
            print_obj = print_models.PrintCosts.objects.get(style=style)
        except:
            print_obj =None
        
        try:
            cm = cm_models.CMCosts.objects.get(style=style)
        except:
            cm =None
        try:
            commercial_other = commercial_and_other_models.CommercialAndOtherCostings.objects.get(style=style)
        except:
            commercial_other =None

        try:
            test_cost = material_test_models.MaterialTestCosts.objects.get(style=style)
        except:
            test_cost =None
        costing_summary = global_function.costing_summary_calculation(style.id)

        style_information ={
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
        
    
        context = {
        
            
            'style_information': style_information,
    
        }

        return render(request,'merchant_app/query/costing/costing_report.html',context)
    
