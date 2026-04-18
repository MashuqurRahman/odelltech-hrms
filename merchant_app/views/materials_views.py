from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from merchant_app.models import style_models, merchant_team_user_models, fabric_models, accessory_models, wash_models, print_models, embroidery_models

@login_required

def materials_preview_view(request, id, link=None):
    
    if request.user.is_superuser == True:
        get_style = style_models.Styles.objects.get(id=id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat=True))

        try:
            get_style = style_models.Styles.objects.get(id=id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    fabric_list = fabric_models.FabricMaterials.objects.filter(style__id=id).order_by('-id')
    accessory_list = accessory_models.AccesoriesMaterials.objects.filter(style__id=id).order_by('-id')        
    washing_list = wash_models.Washings.objects.filter(style__id=id).order_by('-id')
    embroidery_list = embroidery_models.Embroideries.objects.filter(style__id=id).order_by('-id')
    print_list = print_models.Prints.objects.filter(style__id=id).order_by('-id')
    
    context = {
        'style': get_style,
        'fabric_list': fabric_list,
        'accessory_list' : accessory_list,
        'washing_list': washing_list,
        'embroidery_list':embroidery_list,
        'print_list': print_list,
        'link' : link
    }
    
    return render(request, "merchant_app/query/materials/preview/preview.html", context)