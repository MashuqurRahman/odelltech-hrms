from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import accessory_unit_models, accessory_models, style_models, merchant_team_user_models,accessory_unit_models
from merchant_app.forms import accessory_forms,accessory_unit_conversion_forms
from django.contrib import messages
from django.db import IntegrityError


@login_required

def global_accessory_create_view(request, id):
    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        form = accessory_forms.GlobalAccessoryCreateForm()
        unit_formset=accessory_forms.GlobalAccessoryUnitConversionsFormset(prefix='units')
        accessory = accessory_models.Accesories.objects.all().order_by('name')
        
        if request.method == 'POST':
            form = accessory_forms.GlobalAccessoryCreateForm(request.POST)
            unit_formset=accessory_forms.GlobalAccessoryUnitConversionsFormset(request.POST,prefix='units')
            
            if form.is_valid() and unit_formset.is_valid():

                # form = form.save(commit=False)
                name=form.cleaned_data['name']
                print('name',name)
                reference=form.cleaned_data['reference']
                unit_category=form.cleaned_data['unit_category']
                form.create_by_user = request.user
                # try:
                accessory_unit_type=accessory_unit_models.AccessoryUnitTypes.objects.get_or_create(type=name)[0]
                # except Exception as e:
                #         print("Error", e)
                print(" accessory_unit_type", accessory_unit_type)
                global_unit_query=accessory_unit_models.GlobalUnits.objects.filter(unit_category=unit_category)
                for item in global_unit_query:
                    try:
                        accessory_unit_models.AccessoryUnits.objects.create(type=accessory_unit_type,name=item)
                    except Exception as e:
                        print("Error", e)
                 
                globalconversions=accessory_unit_models.GlobalConversion.objects.filter(unit_category=unit_category)
                for item in globalconversions:
                    from_unit=accessory_unit_models.AccessoryUnits.objects.get(name=item.from_unit,type=accessory_unit_type)
                    to_unit=accessory_unit_models.AccessoryUnits.objects.get(name=item.to_unit,type=accessory_unit_type)
                    try:
                        accessory_unit_models.AccessoryUnitConversions.objects.create(from_unit=from_unit,to_unit=to_unit,co_efficient_multiply_factor=item.co_efficient_multiply_factor,type=accessory_unit_type)
                    except Exception as e:
                        print("Error", e)
                try:
                    accesories=accessory_models.Accesories.objects.create(name=name,reference=reference,unit_type=accessory_unit_type)
                except:
                    pass
                for form in unit_formset:
                    try:
                        from_unit=form.cleaned_data['from_unit']
                        to_unit=form.cleaned_data['to_unit']
                        co_efficient_multiply_factor=form.cleaned_data['co_efficient_multiply_factor']
                        if co_efficient_multiply_factor is not None:
                            try:
                                from_unit_obj=accessory_unit_models.AccessoryUnits.objects.get(id=from_unit.id)
                                to_unit_obj=accessory_unit_models.AccessoryUnits.objects.get(id=to_unit.id)
                                accessory_unit_models.AccessoryUnitConversions.objects.create(from_unit=from_unit_obj,to_unit=to_unit_obj,co_efficient_multiply_factor=item.co_efficient_multiply_factor,type=accessory_unit_type)
                            except:
                                pass
                        else:
                            continue
                    except:
                        pass
                messages.success(request, 'Success: Global Accessory is added')
                return redirect('merchant_global_accessory_update_details', accesories.id)
        
        context = {
            'form': form,
            'accessory': accessory,
            'id' : id,
            'unit_formset':unit_formset,
        }

        return render(request, 'merchant_app/query/materials/accessories/global_accessories/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def global_accessory_update_view(request, id, style_id):

    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        accessory = accessory_models.Accesories.objects.get(id = id)
        form = accessory_forms.GlobalAccessoryForm(instance = accessory)
        
        if request.method == 'POST':
            form = accessory_forms.GlobalAccessoryForm(request.POST, instance = accessory)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user = request.user
                form.save()
                messages.success(request, 'Success: Global accessory is Updated')
                return redirect('merchant_accessory_material_create', style_id)
        
        context = {
            'form': form,
            'accessory': accessory
        }

        return render(request, 'merchant_app/query/materials/accessories/global_accessories/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def global_accessory_delete_view(request, id):

    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        accessory = accessory_models.Accesories.objects.get(id = id)
        try:
            accessory_unit_type = accessory_unit_models.AccessoryUnitTypes.objects.filter(type=accessory.unit_type).delete()
            accessory.delete()
            messages.success(request, 'Success: Global accessory is deleted')
        except IntegrityError as e:
                messages.error(request, e)

        
        return redirect('merchant_global_accessory_create_index')
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def accessory_material_create_view(request,id):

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

    form = accessory_forms.AccessoryMaterialForm()
    form.fields['accesory'].queryset = accessory_models.Accesories.objects.all().order_by('name')
    accessory_list = accessory_models.AccesoriesMaterials.objects.filter(style = get_style).order_by('-id')
    if request.method == 'POST':
        form = accessory_forms.AccessoryMaterialForm(request.POST)
        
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
            messages.success(request, 'Success: Accessory material is added')
            return redirect('merchant_materials_preview', get_style.id, 'accessories')
    
    context = {
        'form': form,
        'style': get_style,
        'accessory_list': accessory_list
    }
        
    return render(request, 'merchant_app/query/materials/accessories/material_accessories/create.html', context)

@login_required

def unit_load_ajax_view(request):
    accessory_id = request.GET.get('accessoryId')
    accessory = accessory_models.Accesories.objects.get(id = accessory_id)
    units = accessory_unit_models.AccessoryUnits.objects.filter(type__id = accessory.unit_type.id)

    context = {
        'units' : units
    }

    return render(request, 'merchant_app/query/materials/accessories/material_accessories/load_unit.html', context)

@login_required

def accessory_material_update_view(request, id):
    get_accessory = accessory_models.AccesoriesMaterials.objects.get(id = id)

    if request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_accessory.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_accessory.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        # teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True))


        try:
            get_style = style_models.Styles.objects.get(id=get_accessory.style.id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')        
        
    style_id=get_accessory.style.id
    get_style=get_accessory.style
    if get_accessory.style.is_material_submit == False:
        form = accessory_forms.AccessoryMaterialForm(instance = get_accessory)
        form.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type = get_accessory.accesory.unit_type)

        if request.method == 'POST':
            form = accessory_forms.AccessoryMaterialForm(request.POST, instance=get_accessory)
            form.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type = get_accessory.accesory.unit_type)

            
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user = request.user
                
                try:
                    form.updated_bye_employee = request.user.first_name
                
                except ValueError:
                    pass
                
                form.save()
                messages.success(request, 'Success: Accessory is Updated')
                return redirect('merchant_materials_preview',id=style_id)

    context = {
        'form': form,
        'style': style_id,
        'get_style':get_style
    }

    return render(request, 'merchant_app/query/materials/accessories/material_accessories/update.html', context)

@login_required
def accessory_material_delete_view(request,pk):
    get_accessory = accessory_models.AccesoriesMaterials.objects.get(id = pk)

    if request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_accessory.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_accessory.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True))


        try:
            get_style = style_models.Styles.objects.get(id=get_accessory.style.id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    style_id=get_accessory.style.id
    selected_accessory = get_object_or_404(accessory_models.AccesoriesMaterials, id = pk)  
    
    if selected_accessory.style.is_material_submit == False:
        selected_accessory.delete()
        messages.success(request, 'Success: Accessory material is deleted')
        return redirect('merchant_materials_preview',id=style_id)
    
    else:
        messages.error(request, 'Error: Style Is Material Submit Accessory Delete Is Not Possible!!')
        return redirect('dev_materials_preview',id=style_id)
    
@login_required

def accessory_material_details_view(request, id):
    get_accessory = accessory_models.AccesoriesMaterials.objects.get(id = id)
    
    if request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_accessory.style.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            get_style = style_models.Styles.objects.get(id=get_accessory.style.id, sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        # teams= merchant_team_user_models.MerchantTeamsUsers.objects.get(user = request.user)
        teams= list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True))


        try:
            get_style = style_models.Styles.objects.get(id=get_accessory.style.id, team__in=teams)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    context = {
        'get_accessory': get_accessory
    }

    return render(request, 'merchant_app/query/materials/accessories/material_accessories/details.html', context)





@login_required

def global_accessory_create_and_index_view(request):
    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        form = accessory_forms.GlobalAccessoryCreateForm()
        # unit_formset=accessory_forms.GlobalAccessoryUnitConversionsFormset(prefix='units')
        accessory = accessory_models.Accesories.objects.all().order_by('name')
        
        if request.method == 'POST':
            form = accessory_forms.GlobalAccessoryCreateForm(request.POST)
            # unit_formset=accessory_forms.GlobalAccessoryUnitConversionsFormset(request.POST,prefix='units')
            
            # if form.is_valid() and unit_formset.is_valid():
            if form.is_valid():

                # form = form.save(commit=False)
                name=form.cleaned_data['name']
                print('name',name)
                reference=form.cleaned_data['reference']
                unit_category=form.cleaned_data['unit_category']
                form.create_by_user = request.user
                try:
                    accessory_unit_type=accessory_unit_models.AccessoryUnitTypes.objects.create(type=name)
                except IntegrityError as e:
                    print("Error ",e)
                    accessory_unit_type=accessory_unit_models.AccessoryUnitTypes.objects.filter(type=name).delete()
                    accessory_unit_type=accessory_unit_models.AccessoryUnitTypes.objects.create(type=name)
                    
                global_unit_query=accessory_unit_models.GlobalUnits.objects.filter(unit_category=unit_category)
                for item in global_unit_query:
                    accessory_unit_models.AccessoryUnits.objects.create(type=accessory_unit_type,name=item)
                 
                globalconversions=accessory_unit_models.GlobalConversion.objects.filter(unit_category=unit_category)
                for item in globalconversions:
                    from_unit=accessory_unit_models.AccessoryUnits.objects.get(name=item.from_unit,type=accessory_unit_type)
                    to_unit=accessory_unit_models.AccessoryUnits.objects.get(name=item.to_unit,type=accessory_unit_type)
                    try:
                        accessory_unit_models.AccessoryUnitConversions.objects.create(from_unit=from_unit,to_unit=to_unit,co_efficient_multiply_factor=item.co_efficient_multiply_factor,type=accessory_unit_type)
                    except IntegrityError as e:
                        continue
                try:
                    accesories=accessory_models.Accesories.objects.create(name=name,reference=reference,unit_type=accessory_unit_type)
                except:
                    pass
                # for form in unit_formset:
                #     try:
                #         from_unit=form.cleaned_data['from_unit']
                #         to_unit=form.cleaned_data['to_unit']
                #         co_efficient_multiply_factor=form.cleaned_data['co_efficient_multiply_factor']
                #         if co_efficient_multiply_factor is not None:
                #             try:
                #                 from_unit_obj=accessory_unit_models.AccessoryUnits.objects.get(id=from_unit.id)
                #                 to_unit_obj=accessory_unit_models.AccessoryUnits.objects.get(id=to_unit.id)
                #                 accessory_unit_models.AccessoryUnitConversions.objects.create(from_unit=from_unit_obj,to_unit=to_unit_obj,co_efficient_multiply_factor=item.co_efficient_multiply_factor,type=accessory_unit_type)
                #             except:
                #                 pass
                #         else:
                #             continue
                #     except:
                #         pass
                messages.success(request, 'Success: Global Accessory is added')
                return redirect('merchant_global_accessory_update_details',accesories.id)
        
        context = {
            'form': form,
            'accessory': accessory,
            'id' : id,
            # 'unit_formset':unit_formset,
        }

        return render(request, 'merchant_app/query/materials/accessories/global_accessories/index_create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    


@login_required
def global_accessory_update_details_view(request,id):
    accessory = accessory_models.Accesories.objects.get(id = id)
    accessory_unit_conversion = accessory_unit_models.AccessoryUnitConversions.objects.filter(type=accessory.unit_type).order_by('from_unit')
    accessory_units = accessory_unit_models.AccessoryUnits.objects.filter(type=accessory.unit_type)
    print(accessory_units)
    context={
        'accessory':accessory,
        'accessory_unit_conversion':accessory_unit_conversion,
        'accessory_units':accessory_units
    }

    return render(request, 'merchant_app/query/materials/accessories/global_accessories/update_details.html', context)
@login_required
def global_accessory_base_unit_update_view(request,id):
    accessory = accessory_models.Accesories.objects.get(id = id)
    accessory_name_form = accessory_unit_conversion_forms.AccessoryNameUpdateForm(instance=accessory)
    base_unit_form = accessory_unit_conversion_forms.AccessoryBaseUnitUpdateForm(instance = accessory.unit_type)
    base_unit_form.fields['base_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type = accessory.unit_type)
    if request.method == 'POST':
        accessory_name_form = accessory_unit_conversion_forms.AccessoryNameUpdateForm(request.POST, instance=accessory)
        base_unit_form = accessory_unit_conversion_forms.AccessoryBaseUnitUpdateForm(request.POST, instance = accessory.unit_type)
        if accessory_name_form.is_valid() and base_unit_form.is_valid():
            accessory_name_form.save()
            base_unit_form.save()
            return redirect('merchant_global_accessory_update_details',accessory.id)
    context ={
        'accessory_name_form': accessory_name_form,
        'base_unit_form':base_unit_form


    }
    return render(request, 'merchant_app/query/materials/accessories/global_accessories/base_unit_update.html', context)



@login_required

def accessory_unit_conversion_update_view(request,id,pk):
    accessory = accessory_models.Accesories.objects.get(id = pk)
    accessory_unit = accessory_unit_models.AccessoryUnitConversions.objects.get(id=id)
    form = accessory_unit_conversion_forms.AccessoryUnitConversionUpdateForm(instance=accessory_unit)
    form.fields['from_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type=accessory.unit_type)
    form.fields['to_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type=accessory.unit_type)

    if request.method=='POST':
        form = accessory_unit_conversion_forms.AccessoryUnitConversionUpdateForm(request.POST,instance=accessory_unit)
        if form.is_valid():
            try:
                form.save()
            except IntegrityError as e:
                messages.error(request, e)


            return redirect('merchant_global_accessory_update_details',accessory.id)

    context ={
        'form':form
    }
    return render(request, 'merchant_app/query/materials/accessories/global_accessories/unit_conversion_update.html', context)


@login_required

def accessory_unit_conversion_create_view(request,id):
    accessory = accessory_models.Accesories.objects.get(id = id)
    accessory_units = accessory_unit_models.AccessoryUnits.objects.filter(type=accessory.unit_type).values_list('name',flat=True)
   
    form = accessory_unit_conversion_forms.AccessoryUnitConversionCreateForm()
    form.fields['from_unit'].queryset = accessory_unit_models.GlobalUnits.objects.filter(id__in=list(accessory_units))
    form.fields['to_unit'].queryset = accessory_unit_models.GlobalUnits.objects.filter(id__in=list(accessory_units))
    if request.method=='POST':
        form = accessory_unit_conversion_forms.AccessoryUnitConversionCreateForm(request.POST)
        if form.is_valid():
            print("FORM",form)
            from_unit = form.cleaned_data['from_unit']
            to_unit = form.cleaned_data['to_unit']
            coefficient =form.cleaned_data['co_efficient_multiply_factor']
            try:
                from_unit = accessory_unit_models.AccessoryUnits.objects.get_or_create(type = accessory.unit_type, name = from_unit )[0]
            except:
                pass
            try:
                to_unit=accessory_unit_models.AccessoryUnits.objects.get_or_create(type = accessory.unit_type, name = to_unit )[0]
            except:
                pass

            print("From Unit",from_unit, 'To Unit',to_unit)
            try:
                conversion = accessory_unit_models.AccessoryUnitConversions.objects.create(type = accessory.unit_type,from_unit=from_unit,to_unit=to_unit, co_efficient_multiply_factor=coefficient)
            except:
                conversion = False

            try:
                reverse_conversion = accessory_unit_models.AccessoryUnitConversions.objects.create(type = accessory.unit_type,from_unit=to_unit,to_unit=from_unit, co_efficient_multiply_factor=1/coefficient)
            except:
                reverse_conversion = False


            if  conversion:
                messages.success(request, 'Unit Conversion Created')
                

            else:
                messages.error(request, 'Already Exist')
            
            if  reverse_conversion:
                messages.success(request, 'Reverse Unit Conversion Created')
               
            else:
                messages.error(request, 'Reverse Conversation Already Exist')



            return redirect('merchant_global_accessory_update_details',accessory.id)

            # instance =form.save(commit=False)
            # instance.unit_type = accessory.unit_type
            # instance.save()

            # return redirect('merchant_global_accessory_update_details',accessory.id)

    context ={
        'form':form
    }
    return render(request, 'merchant_app/query/materials/accessories/global_accessories/unit_conversion_create.html', context)




@login_required

def accessory_unit_conversion_delete_view(request,id,pk):
    accessory = accessory_models.Accesories.objects.get(id = pk)
    accessory_unit = accessory_unit_models.AccessoryUnitConversions.objects.get(id=id)
    accessory_unit.delete()
    messages.success(request, 'Unit Conversion Deleted')
   
    return redirect('merchant_global_accessory_update_details',accessory.id)

    





@login_required

def global_accessory_update_index_view(request, id):

    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        accessory = accessory_models.Accesories.objects.get(id = id)
        form = accessory_forms.GlobalAccessoryForm(instance = accessory)
        
        if request.method == 'POST':
            form = accessory_forms.GlobalAccessoryForm(request.POST, instance = accessory)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user = request.user
                form.save()
                messages.success(request, 'Success: Global accessory is Updated')
                return redirect('merchant_global_accessory_create_index')
        
        context = {
            'form': form,
            'accessory': accessory
        }

        return render(request, 'merchant_app/query/materials/accessories/global_accessories/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')