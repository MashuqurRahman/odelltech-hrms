from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from sample_app.models import sample_models, sample_size_quantity_models, fabric_samples_models, accessory_samples_models, print_sample_models, wash_sample_models, embroidery_sample_models
from merchant_app.models import merchant_team_user_models, style_models, fabric_models, accessory_models, wash_models, print_models, embroidery_models

@login_required

def sample_approving_dashboard_view(request):

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.filter(sample_status_merchant_end='submitted')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.filter(style__mother_organization__id = request.user.mother_organization.id, sample_status_merchant_end='submitted')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.filter(style__sister_organization_id__id=request.user.sister_organization.id, sample_status_merchant_end='submitted')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin':
        teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)

        try:
            sample = sample_models.Samples.objects.filter(style__team=teams.team, sample_status_merchant_end='Pending')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    context = {
        'sample' : sample
    }

    return render(request, 'merchant_app/sample/approval/index.html', context)

@login_required

def sample_approving_view(request, id):
    print("This is sample view")

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id = id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin':
        teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)

        try:
            sample = sample_models.Samples.objects.get(id = id, style__team=teams.team)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    fabric_materials = fabric_models.FabricMaterials.objects.filter(style = sample.style)
    accessory_materials = accessory_models.AccesoriesMaterials.objects.filter(style = sample.style)
    wash_materials = wash_models.Washings.objects.filter(style = sample.style)
    print_materials = print_models.Prints.objects.filter(style = sample.style)
    embroidery_materials = embroidery_models.Embroideries.objects.filter(style = sample.style)
    size_scales = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample)
    fabric_info_list = []

    for item in fabric_materials:
        temp_fabric_list = []

        try:
            sample_fabric = fabric_samples_models.FabricSamples.objects.get(fabric=item,sample = sample)

        except:
            sample_fabric = None

        temp_fabric_list.append(item)
        temp_fabric_list.append(sample_fabric)
        fabric_info_list.append(temp_fabric_list)

    accessory_info_list = []
    
    for item in accessory_materials:
        temp_accessory_list = []

        try:
            sample_accessory = accessory_samples_models.AccessorySamples.objects.get(accessory=item,sample = sample)

        except:
            sample_accessory = None

        temp_accessory_list.append(item)
        temp_accessory_list.append(sample_accessory)
        accessory_info_list.append(temp_accessory_list)

    wash_info_list = []
    
    for item in wash_materials:
        temp_wash_list = []

        try:
            sample_wash = wash_sample_models.WashSamples.objects.get(wash=item,sample = sample)

        except:
            sample_wash = None

        temp_wash_list.append(item)
        temp_wash_list.append(sample_wash)
        wash_info_list.append(temp_wash_list)

    embroidery_info_list = []
    
    for item in embroidery_materials:
        temp_embroidery_list = []

        try:
            sample_embroidery = embroidery_sample_models.EmbroiderySamples.objects.get(embroidery=item,sample = sample)

        except:
            sample_embroidery = None

        temp_embroidery_list.append(item)
        temp_embroidery_list.append(sample_embroidery)
        embroidery_info_list.append(temp_embroidery_list)

    print_info_list = []
    
    for item in print_materials:
        temp_print_list = []

        try:
            sample_print = print_sample_models.PrintSamples.objects.get(prints=item,sample = sample)

        except:
            sample_print = None

        temp_print_list.append(item)
        temp_print_list.append(sample_print)
        print_info_list.append(temp_print_list)

    context = {
        'sample' : sample,
        'fabric_info_list' : fabric_info_list,
        'print_info_list' : print_info_list,
        'embroidery_info_list' : embroidery_info_list,
        'wash_info_list' : wash_info_list,
        'accessory_info_list' : accessory_info_list,
        'size_scales' : size_scales
    }

    return render(request, 'merchant_app/sample/approval/details.html', context)

@login_required

def sample_approve_view(request, id):

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id = id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin':
        teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)

        try:
            sample = sample_models.Samples.objects.get(id = id, style__team=teams.team)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    sample.sample_status_merchant_end = 'Approved'
    sample.sample_status_sample_end = 'Pending'
    sample.save()
    messages.success(request, 'Sample is approved!!')
    return redirect('merchant_app_sample_approval_index')

@login_required

def sample_reject_view(request, id):

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id = id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin':
        teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)

        try:
            sample = sample_models.Samples.objects.get(id = id, style__team=teams.team)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    sample.sample_status_merchant_end = 'Rejected'
    sample.save()
    messages.success(request, 'Sample is rejected!!')
    return redirect('merchant_app_sample_approval_index')