from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import style_models, merchant_team_user_models, embroidery_models
from merchant_app.forms import embroidery_forms
from django.contrib import messages

@login_required

def embroidery_create_view(request, id):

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
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True))

        try:
            get_style = style_models.Styles.objects.get(id=id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    get_style_id = id
    form = embroidery_forms.EmbroideryForm()
    embroidery_list = embroidery_models.Embroideries.objects.filter(style__id = get_style_id).order_by('-id')
    
    if request.method == 'POST':
        form = embroidery_forms.EmbroideryForm(request.POST)
        
        if form.is_valid():
            form = form.save(commit=False)
            form.style = get_style
            form.mother_organization = get_style.mother_organization
            form.sister_organization = get_style.sister_organization
            form.branch = get_style.branch
            form.create_by_user = request.user
            
            try:
                form.entry_provider_user = request.user.first_name
            
            except ValueError:
                pass
            
            form.save()
            messages.success(request, 'Success: Embroidery is Added')
            return redirect('merchant_materials_preview', get_style_id)

    if embroidery_list:
        form_block = False
    
    else:
        form_block = True

    context = {
        'form': form,
        'style': get_style,
        'embroidery_list': embroidery_list,
        'form_block': form_block
    }
    
    return render(request, 'merchant_app/query/materials/embroidery/create.html', context)

@login_required

def embroidery_update_view(request, id):
    get_embroidery = embroidery_models.Embroideries.objects.get(id = id)    
    style_id=get_embroidery.style.id

    if request.user.is_superuser == True:
        get_style = style_models.Styles.objects.get(id=style_id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=style_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=style_id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        # teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True))
        

        try:
            get_style = style_models.Styles.objects.get(id=style_id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    if get_embroidery.style.is_material_submit == False:
        form = embroidery_forms.EmbroideryForm(instance = get_embroidery)
        
        if request.method == 'POST':
            form = embroidery_forms.EmbroideryForm(request.POST, instance=get_embroidery)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user = request.user
                
                try:
                    form.updated_bye_employee = request.user.first_name
                
                except ValueError:
                    pass
                
                form.save()
                messages.success(request, 'Success: Embroidery is updated')
                return redirect('merchant_materials_preview',id=style_id)

    context = {
        'form': form,
    }

    return render(request, 'merchant_app/query/materials/embroidery/update.html', context)

@login_required

def embroidery_delete_view(request,id):
    get_style=embroidery_models.Embroideries.objects.get(id=id)
    style_id = get_style.style.id

    if request.user.is_superuser == True:
        get_style = style_models.Styles.objects.get(id=style_id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=style_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=style_id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True))

        try:
            get_style = style_models.Styles.objects.get(id=style_id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_embroidery = get_object_or_404(embroidery_models.Embroideries, id = id)
    
    if selected_embroidery.style.is_material_submit == False:
        selected_embroidery.delete()
        messages.success(request, 'Success: Embroidery is deleted')
        return redirect('merchant_materials_preview',style_id)
    
@login_required
def embroidery_details_view(request, id):  
    get_embroidery = embroidery_models.Embroideries.objects.get(id = id)
    style_id = get_embroidery.style.id

    if request.user.is_superuser == True:
        get_style = style_models.Styles.objects.get(id=style_id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=style_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=style_id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        # teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True))


        try:
            get_style = style_models.Styles.objects.get(id=style_id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    context = {
        'embroidery': get_embroidery
    }

    return render(request, 'merchant_app/query/materials/embroidery/details.html', context)