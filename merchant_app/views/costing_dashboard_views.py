from django.contrib.auth.decorators import login_required
from merchant_app.models import style_models, merchant_team_user_models, fabric_models, accessory_models, wash_models, embroidery_models, print_models, cm_models, commercial_and_other_models, material_test_models
from django.shortcuts import render

@login_required

def costing_dashboard(request):
    
    if request.user.is_superuser == True:
        style_list = style_models.Styles.objects.all()
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        style_list = style_models.Styles.objects.filter(mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        style_list = style_models.Styles.objects.filter(sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        style_list = style_models.Styles.objects.filter(team__id__in=list(teams))

    style_list_dict = []

    for style in style_list:
        
        if fabric_models.FabricMaterials.objects.filter(style__id=style.id).exists():
            fabric_list = fabric_models.FabricMaterials.objects.filter(cost_fabric__isnull = True,style__id = style.id)
            fabric_status = 'incomplete' if fabric_list else 'complete'
        
        else:
            fabric_status = 'not required'

        if accessory_models.AccesoriesMaterials.objects.filter(style__id=style.id).exists():
            accessory_list = accessory_models.AccesoriesMaterials.objects.filter(cost_accessory__isnull = True,style__id = style.id)
            accessory_status = 'incomplete' if accessory_list else 'complete'
        
        else:
            accessory_status = 'not required'

        if wash_models.Washings.objects.filter(style__id = style.id).exists():
            washing = wash_models.Washings.objects.filter(washing_coust_washing__isnull = True,style__id = style.id)
            washing_status = 'incomplete' if washing else 'complete'
        
        else:
            washing_status = 'not required'

        if embroidery_models.Embroideries.objects.filter(style__id = style.id).exists():
            embroidery = embroidery_models.Embroideries.objects.filter(embroidery_cost_embroidery__isnull = True,style__id = style.id)
            embroidery_status = 'incomplete' if embroidery else 'complete'
        
        else:
            embroidery_status = 'not required'

        if print_models.Prints.objects.filter(style__id = style.id).exists():
            print_list = print_models.Prints.objects.filter(print_cost_print__isnull = True,style__id = style.id)
            print_status = 'incomplete' if print_list else 'complete'
        
        else:
            print_status = 'not required'
        
        if cm_models.CMCosts.objects.filter(style__id = style.id).exists():
            cm = cm_models.CMCosts.objects.filter(style__isnull = True, style__id = style.id)
            cm_status = 'incomplete' if cm else 'complete'
        
        else:
            cm_status = 'incomplete'

        if commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id = style.id).exists():
            commercial_and_other = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__isnull = True, style__id = style.id)
            commercial_and_other_status = 'incomplete' if commercial_and_other else 'complete'
        
        else:
            commercial_and_other_status = 'incomplete'

        if material_test_models.MaterialTestCosts.objects.filter(style__id = style.id).exists():
            material_test_cost = material_test_models.MaterialTestCosts.objects.filter(style__isnull = True, style__id = style.id)
            material_test_cost_status = 'incomplete' if material_test_cost else 'complete'
        
        else:
            material_test_cost_status = 'incomplete'

        style = {
            'style': style,
            'fabric_status': fabric_status,
            'accessory_status' : accessory_status,
            'washing_status': washing_status,
            'embroidery_status': embroidery_status,
            'cm_status': cm_status,
            'commercial_and_other_status': commercial_and_other_status,
            'print_status': print_status,
            'material_test_cost_status' : material_test_cost_status
        }
        
        style_list_dict.append(style)   
    
    context = {
        'style_costing_list':style_list_dict
    }

    return render(request, 'merchant_app/query/costing/before_approval/dashboard.html', context)

@login_required

def costing_dashboard_search_view(request):
    search_input= request.GET.get('search_input')
    
    if request.user.is_superuser == True:
        style_list = style_models.Styles.objects.filter(style_number__icontains=search_input)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        style_list = style_models.Styles.objects.filter(style_number__icontains=search_input, mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        style_list = style_models.Styles.objects.filter(style_number__icontains=search_input, sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        style_list = style_models.Styles.objects.filter(style_number__icontains=search_input, team__id__in=list(teams))

    style_list_dict = []

    for style in style_list:
        
        if fabric_models.FabricMaterials.objects.filter(style__id=style.id).exists():
            fabric_list = fabric_models.FabricMaterials.objects.filter(cost_fabric__isnull = True,style__id = style.id)
            fabric_status = 'incomplete' if fabric_list else 'complete'
        
        else:
            fabric_status = 'not required'

        if accessory_models.AccesoriesMaterials.objects.filter(style__id=style.id).exists():
            accessory_list = accessory_models.AccesoriesMaterials.objects.filter(cost_accessory__isnull = True,style__id = style.id)
            accessory_status = 'incomplete' if accessory_list else 'complete'
        
        else:
            accessory_status = 'not required'

        if wash_models.Washings.objects.filter(style__id = style.id).exists():
            washing = wash_models.Washings.objects.filter(washing_coust_washing__isnull = True,style__id = style.id)
            washing_status = 'incomplete' if washing else 'complete'
        
        else:
            washing_status = 'not required'

        if embroidery_models.Embroideries.objects.filter(style__id = style.id).exists():
            embroidery = embroidery_models.Embroideries.objects.filter(embroidery_cost_embroidery__isnull = True,style__id = style.id)
            embroidery_status = 'incomplete' if embroidery else 'complete'
        
        else:
            embroidery_status = 'not required'

        if print_models.Prints.objects.filter(style__id = style.id).exists():
            print_list = print_models.Prints.objects.filter(print_cost_print__isnull = True,style__id = style.id)
            print_status = 'incomplete' if print_list else 'complete'
        
        else:
            print_status = 'not required'
        
        if cm_models.CMCosts.objects.filter(style__id = style.id).exists():
            cm = cm_models.CMCosts.objects.filter(style__isnull = True, style__id = style.id)
            cm_status = 'incomplete' if cm else 'complete'
        
        else:
            cm_status = 'incomplete'

        if commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id = style.id).exists():
            commercial_and_other = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__isnull = True, style__id = style.id)
            commercial_and_other_status = 'incomplete' if commercial_and_other else 'complete'
        
        else:
            commercial_and_other_status = 'incomplete'

        if material_test_models.MaterialTestCosts.objects.filter(style__id = style.id).exists():
            material_test_cost = material_test_models.MaterialTestCosts.objects.filter(style__isnull = True, style__id = style.id)
            material_test_cost_status = 'incomplete' if material_test_cost else 'complete'
        
        else:
            material_test_cost_status = 'incomplete'

        style = {
            'style': style,
            'fabric_status': fabric_status,
            'accessory_status' : accessory_status,
            'washing_status': washing_status,
            'embroidery_status': embroidery_status,
            'cm_status': cm_status,
            'commercial_and_other_status': commercial_and_other_status,
            'print_status': print_status,
            'material_test_cost_status' : material_test_cost_status
        }
        
        style_list_dict.append(style)   
    
    context = {
        'style_costing_list':style_list_dict
    }

    return render(request, 'merchant_app/query/costing/before_approval/search.html', context)

@login_required

def costing_dashboard_approval_search_view(request):
    search_input= request.GET.get('search_input')
    
    if request.user.is_superuser == True:
        style_list = style_models.Styles.objects.filter(is_cost_submit_status = "Pending", style_number__icontains=search_input)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        style_list = style_models.Styles.objects.filter(is_cost_submit_status = "Pending", style_number__icontains=search_input, mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        style_list = style_models.Styles.objects.filter(is_cost_submit_status = "Pending", style_number__icontains=search_input, sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        style_list = style_models.Styles.objects.filter(is_cost_submit_status = "Pending", style_number__icontains=search_input, team__id__in=list(teams))

    style_list_dict = []

    for style in style_list:
        
        if fabric_models.FabricMaterials.objects.filter(style__id=style.id).exists():
            fabric_list = fabric_models.FabricMaterials.objects.filter(cost_fabric__isnull = True,style__id = style.id)
            fabric_status = 'incomplete' if fabric_list else 'complete'
        
        else:
            fabric_status = 'not required'

        if accessory_models.AccesoriesMaterials.objects.filter(style__id=style.id).exists():
            accessory_list = accessory_models.AccesoriesMaterials.objects.filter(cost_accessory__isnull = True,style__id = style.id)
            accessory_status = 'incomplete' if accessory_list else 'complete'
        
        else:
            accessory_status = 'not required'

        if wash_models.Washings.objects.filter(style__id = style.id).exists():
            washing = wash_models.Washings.objects.filter(washing_coust_washing__isnull = True,style__id = style.id)
            washing_status = 'incomplete' if washing else 'complete'
        
        else:
            washing_status = 'not required'

        if embroidery_models.Embroideries.objects.filter(style__id = style.id).exists():
            embroidery = embroidery_models.Embroideries.objects.filter(embroidery_cost_embroidery__isnull = True,style__id = style.id)
            embroidery_status = 'incomplete' if embroidery else 'complete'
        
        else:
            embroidery_status = 'not required'

        if print_models.Prints.objects.filter(style__id = style.id).exists():
            print_list = print_models.Prints.objects.filter(print_cost_print__isnull = True,style__id = style.id)
            print_status = 'incomplete' if print_list else 'complete'
        
        else:
            print_status = 'not required'
        
        if cm_models.CMCosts.objects.filter(style__id = style.id).exists():
            cm = cm_models.CMCosts.objects.filter(style__isnull = True, style__id = style.id)
            cm_status = 'incomplete' if cm else 'complete'
        
        else:
            cm_status = 'incomplete'

        if commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id = style.id).exists():
            commercial_and_other = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__isnull = True, style__id = style.id)
            commercial_and_other_status = 'incomplete' if commercial_and_other else 'complete'
        
        else:
            commercial_and_other_status = 'incomplete'

        if material_test_models.MaterialTestCosts.objects.filter(style__id = style.id).exists():
            material_test_cost = material_test_models.MaterialTestCosts.objects.filter(style__isnull = True, style__id = style.id)
            material_test_cost_status = 'incomplete' if material_test_cost else 'complete'
        
        else:
            material_test_cost_status = 'incomplete'

        style = {
            'style': style,
            'fabric_status': fabric_status,
            'accessory_status' : accessory_status,
            'washing_status': washing_status,
            'embroidery_status': embroidery_status,
            'cm_status': cm_status,
            'commercial_and_other_status': commercial_and_other_status,
            'print_status': print_status,
            'material_test_cost_status' : material_test_cost_status
        }
        
        style_list_dict.append(style)   
    
    context = {
        'style_costing_list':style_list_dict
    }

    return render(request, 'merchant_app/query/costing/before_approval/search.html', context)

@login_required

def costing_dashboard_approval_view(request):
    if request.user.is_superuser == True:
        style_list = style_models.Styles.objects.filter(is_cost_submit_status = "Pending")
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        style_list = style_models.Styles.objects.filter(is_cost_submit_status = "Pending",mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        style_list = style_models.Styles.objects.filter(is_cost_submit_status = "Pending",sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        style_list = style_models.Styles.objects.filter(is_cost_submit_status = "Pending",team__id__in=list(teams))

    style_list_dict = []

    for style in style_list:
        
        if fabric_models.FabricMaterials.objects.filter(style__id=style.id).exists():
            fabric_list = fabric_models.FabricMaterials.objects.filter(cost_fabric__isnull = True,style__id = style.id)
            fabric_status = 'incomplete' if fabric_list else 'complete'
        
        else:
            fabric_status = 'not required'

        if accessory_models.AccesoriesMaterials.objects.filter(style__id=style.id).exists():
            accessory_list = accessory_models.AccesoriesMaterials.objects.filter(cost_accessory__isnull = True,style__id = style.id)
            accessory_status = 'incomplete' if accessory_list else 'complete'
        
        else:
            accessory_status = 'not required'

        if wash_models.Washings.objects.filter(style__id = style.id).exists():
            washing = wash_models.Washings.objects.filter(washing_coust_washing__isnull = True,style__id = style.id)
            washing_status = 'incomplete' if washing else 'complete'
        
        else:
            washing_status = 'not required'

        if embroidery_models.Embroideries.objects.filter(style__id = style.id).exists():
            embroidery = embroidery_models.Embroideries.objects.filter(embroidery_cost_embroidery__isnull = True,style__id = style.id)
            embroidery_status = 'incomplete' if embroidery else 'complete'
        
        else:
            embroidery_status = 'not required'

        if print_models.Prints.objects.filter(style__id = style.id).exists():
            print_list = print_models.Prints.objects.filter(print_cost_print__isnull = True,style__id = style.id)
            print_status = 'incomplete' if print_list else 'complete'
        
        else:
            print_status = 'not required'
        
        if cm_models.CMCosts.objects.filter(style__id = style.id).exists():
            cm = cm_models.CMCosts.objects.filter(style__isnull = True, style__id = style.id)
            cm_status = 'incomplete' if cm else 'complete'
        
        else:
            cm_status = 'incomplete'

        if commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id = style.id).exists():
            commercial_and_other = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__isnull = True, style__id = style.id)
            commercial_and_other_status = 'incomplete' if commercial_and_other else 'complete'
        
        else:
            commercial_and_other_status = 'incomplete'

        if material_test_models.MaterialTestCosts.objects.filter(style__id = style.id).exists():
            material_test_cost = material_test_models.MaterialTestCosts.objects.filter(style__isnull = True, style__id = style.id)
            material_test_cost_status = 'incomplete' if material_test_cost else 'complete'
        
        else:
            material_test_cost_status = 'incomplete'

        style = {
            'style': style,
            'fabric_status': fabric_status,
            'accessory_status' : accessory_status,
            'washing_status': washing_status,
            'embroidery_status': embroidery_status,
            'cm_status': cm_status,
            'commercial_and_other_status': commercial_and_other_status,
            'print_status': print_status,
            'material_test_cost_status' : material_test_cost_status
        }
        
        style_list_dict.append(style)   
    
    context = {
        'style_costing_list':style_list_dict
    }

    return render(request, 'merchant_app/query/costing/approval/dashboard.html', context)

