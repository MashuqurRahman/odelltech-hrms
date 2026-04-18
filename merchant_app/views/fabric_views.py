from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import fabric_models, style_models, merchant_team_user_models,supplier_models
from merchant_app.forms import fabric_forms
from django.contrib import messages
from datetime import date
from django.db.models import Q
from django.db import IntegrityError
@login_required

def global_fabric_create_view(request, id):
    
    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        fabric_materials = fabric_models.Fabrics.objects.all().order_by('-id')
        form = fabric_forms.GlobalFabricCreate()
        
        if request.method == 'POST':
            form =fabric_forms.GlobalFabricCreate(request.POST)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.create_by_user=request.user
                form.created_date=date.today()
                form.save()                
                messages.success(request, 'Success: Global Fabric is added successfully!!')
                return redirect('merchant_fabric_material_create', id)      
        
        context = {
            'form': form,
            'fabric_materials': fabric_materials,
            'id' : id
        }
        
        return render(request, 'merchant_app/query/materials/fabrics/global_fabrics/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def global_fabric_update_view(request, id, style_id):

    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        fabric_materials = fabric_models.Fabrics.objects.get(id = id)
        form = fabric_forms.GlobalFabricCreate(instance = fabric_materials)
        
        if request.method == 'POST':
            form =fabric_forms.GlobalFabricCreate(request.POST, instance = fabric_materials)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user=request.user
                form.updated_date=date.today()
                form.save()
                messages.success(request, 'Success: Global Fabric is updated successfully!!')
                return redirect('merchant_materials_preview', style_id)        
        
        context = {
            'form': form,
            'fabric_materials': fabric_materials
        }

        return render(request, 'merchant_app/query/materials/fabrics/global_fabrics/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def fabric_material_create_view(request, id):
    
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
                
    if get_style.is_cost_submit_status == "Not Submit":
        form = fabric_forms.FabricMaterialForm()
        global_fabric_form = fabric_forms.GlobalFabricCreate()
        form.fields['mill_name'].queryset = supplier_models.Suppliers.objects.filter(Q(supplier_type='fabrics')|Q(supplier_type='all'))
        # User.objects.filter(Q(income__gte=5000) | Q(income__isnull=True))
        
        if request.method == 'POST':
            form = fabric_forms.FabricMaterialForm(request.POST)
            global_fabric_form = fabric_forms.GlobalFabricCreate(request.POST)
            form.fields['mill_name'].queryset = supplier_models.Suppliers.objects.filter(Q(supplier_type='fabrics')|Q(supplier_type='all'))

            if form.is_valid() and global_fabric_form.is_valid():
                global_fabric_form = global_fabric_form.save(commit=False)
                global_fabric_form.create_by_user=request.user
                global_fabric_form.created_date=date.today()
                global_fabric_form.save() 
                form = form.save(commit=False)
                form.style = get_style
                form.mother_organization = get_style.mother_organization
                form.sister_organization = get_style.sister_organization
                form.branch = get_style.branch
                form.create_by_user=request.user
                form.fabric=global_fabric_form
                form.save()
                
                messages.success(request, 'Success: Fabric material is added')
                return redirect('merchant_materials_preview', id=id, link='fabric')
                       
        context = {
            'form': form,
            'style': get_style,
            'global_fabric_form':global_fabric_form
        }

        return render(request, 'merchant_app/query/materials/fabrics/fabric_materials/create.html', context)
    else:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def fabric_material_update_view(request, id):
    get_fabric = fabric_models.FabricMaterials.objects.get(id = id)

    if request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_fabric.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_fabric.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        # teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True))

        try:
            get_style = style_models.Styles.objects.get(id=get_fabric.style.id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    if get_fabric.style.is_cost_submit_status == "Not Submit":
        
        if get_fabric.style.is_material_submit == False:
            form = fabric_forms.FabricMaterialForm(instance = get_fabric)
            global_fabric_form = fabric_forms.GlobalFabricCreate(instance = get_fabric.fabric)
            if request.method == 'POST':
                form = fabric_forms.FabricMaterialForm(request.POST, instance=get_fabric)
                global_fabric_form = fabric_forms.GlobalFabricCreate(request.POST,instance = get_fabric.fabric)
                
                if form.is_valid() and global_fabric_form.is_valid():
                    global_fabric_form.save()
                    form.save(commit=False)
                    form.fabric=global_fabric_form
                    form.save()
                    messages.success(request, 'Success: Fabric Material is updated!!')
                    return redirect('merchant_materials_preview', get_fabric.style.id)

    context = {
        'form': form,
        'get_fabric' : get_fabric,
        'global_fabric_form':global_fabric_form
    }

    return render(request, 'merchant_app/query/materials/fabrics/fabric_materials/update.html', context)

@login_required

def fabric_material_delete_view(request,pk):
    fabric_id=fabric_models.FabricMaterials.objects.get(id = pk)

    if request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=fabric_id.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=fabric_id.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        # teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True))


        try:
            get_style = style_models.Styles.objects.get(id=fabric_id.style.id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    style_id=fabric_id.style.id
    selected_fabric = get_object_or_404(fabric_models.FabricMaterials, id = pk)  
    
    if fabric_id.style.is_cost_submit_status == "Not Submit":
        
        if selected_fabric.style.is_material_submit == False:

            try: 
                selected_fabric.delete()
                messages.success(request, 'Success: Fabric material is deleted')
                return redirect('merchant_materials_preview', style_id)
            
            except IntegrityError as e:
                messages.warning(request, 'Warning: Fabric material is not deleted.{}'.format(e))
                return redirect('merchant_materials_preview', style_id)
            
@login_required

def fabric_material_details_view(request, pk):
    get_fabric = fabric_models.FabricMaterials.objects.get(id = pk)

    if request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_fabric.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_fabric.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat=True))

        try:
            get_style = style_models.Styles.objects.get(id=get_fabric.style.id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    context = {
        'fabric': get_fabric
    }

    return render(request, 'merchant_app/query/materials/fabrics/fabric_materials/details.html', context)




@login_required

def global_fabric_create_left_panel_view(request):
    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        fabric_materials = fabric_models.Fabrics.objects.all().order_by('-id')
        form = fabric_forms.GlobalFabricCreate()
        
        if request.method == 'POST':
            form =fabric_forms.GlobalFabricCreate(request.POST)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.create_by_user=request.user
                form.created_date=date.today()
                form.save()                
                messages.success(request, 'Success: Global Fabric is added successfully!!')
                return redirect('merchant_global_fabric_create_left_panel')      
        
        context = {
            'form': form,
            'fabric_materials': fabric_materials,
        }
        
        return render(request, 'merchant_app/query/materials/fabrics/global_fabrics/left_panel_create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required
def global_fabric_update_view_left_panel(request, id):
    print('cdsfd')
    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        fabric_materials = fabric_models.Fabrics.objects.get(id = id)
        form = fabric_forms.GlobalFabricCreate(instance = fabric_materials)
        
        if request.method == 'POST':
            form =fabric_forms.GlobalFabricCreate(request.POST, instance = fabric_materials)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user=request.user
                form.updated_date=date.today()
                form.save()
                messages.success(request, 'Success: Global Fabric is updated successfully!!')
                return redirect('merchant_global_fabric_create_left_panel')        
        
        context = {
            'form': form,
            'fabric_materials': fabric_materials
        }

        return render(request, 'merchant_app/query/materials/fabrics/global_fabrics/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')