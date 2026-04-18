from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import style_models, merchant_team_user_models, wash_models
from merchant_app.forms import wash_forms
from django.contrib import messages

@login_required

def wash_create_view(request, id):    
    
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
        
    form = wash_forms.WashForm()
    washing_list = wash_models.Washings.objects.filter(style__id = get_style.id).order_by('-id')
    
    if request.method == 'POST':
        form = wash_forms.WashForm(request.POST)
        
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
            messages.success(request, 'Success: Washing is added')
            return redirect('merchant_materials_preview', get_style.id)
    
    if washing_list:
        form_block = False
    
    else:
        form_block = True

    context = {
        'form': form,
        'style': get_style,
        'washing_list': washing_list,
        'form_block': form_block
    }

    return render(request, 'merchant_app/query/materials/wash/create.html', context)

@login_required

def wash_update_view(request,id):
    get_washing = wash_models.Washings.objects.get(id = id)
    style_id=get_washing.style.id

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
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat=True))

        try:
            get_style = style_models.Styles.objects.get(id=style_id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    if get_washing.style.is_material_submit == False:
        form = wash_forms.WashForm(instance = get_washing)
        
        if request.method == 'POST':
            form = wash_forms.WashForm(request.POST, instance=get_washing)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user = request.user
                
                try:
                    form.updated_bye_employee = request.user.first_name
                
                except ValueError:
                    pass
                
                form.save()
                messages.success(request, 'Success: Washing is updated')
                return redirect('merchant_materials_preview', style_id)

    context = {
        'form': form,
    }

    return render(request, 'merchant_app/query/materials/wash/update.html', context)

@login_required

def wash_delete_view(request,id):
    get_washing = wash_models.Washings.objects.get(id = id)
    style_id=get_washing.style.id
    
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
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat=True))

        try:
            get_style = style_models.Styles.objects.get(id=style_id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    selected_washing = get_object_or_404(wash_models.Washings, id = id)  
    
    if selected_washing.style.is_material_submit == False:
        selected_washing.delete()
        messages.success(request, 'Success: Washing is deleted')
        return redirect('merchant_materials_preview',style_id)
    
@login_required

def wash_details_view(request, id):
    get_washing = wash_models.Washings.objects.get(id = id)

    if request.user.is_superuser == True:
        get_style = style_models.Styles.objects.get(id=get_washing.style.id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_washing.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_washing.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat=True))
        

        try:
            get_style = style_models.Styles.objects.get(id=get_washing.style.id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')

    context = {
        'washing': get_washing
    }

    return render(request, 'merchant_app/query/materials/wash/details.html', context)