from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from merchant_app.models import fabric_unit_models, accessory_unit_models
from merchant_app.forms import unit_forms

@login_required

def fabric_unit_index(request):

    # if request.user.is_superuser == True:
        units = fabric_unit_models.FabricUnits.objects.all()

        context = {
            'units' : units
        }

        return render(request, 'merchant_app/settings/unit/fabric/unit_index.html', context)
    
@login_required

def fabric_unit_create(request):

    # if request.user.is_superuser == True:
        form = unit_forms.FabricUnitForm()

        if request.method == 'POST':
            form = unit_forms.FabricUnitForm(request.POST)

            if form.is_valid:
                form.save()
                messages.success(request, 'Fabric unit is created!!')
                return redirect('merchant_app_fabric_unit_index')

        context = {
            'form' : form
        }

        return render(request, 'merchant_app/settings/unit/fabric/create.html', context)
    
@login_required

def fabric_unit_update(request, id):

    
        fabric_unit = fabric_unit_models.FabricUnits.objects.get(id=id)
        form = unit_forms.FabricUnitForm(instance = fabric_unit)

        if request.method == 'POST':
            form = unit_forms.FabricUnitForm(request.POST, instance = fabric_unit)

            if form.is_valid:
                form.save()
                fabric_unit_models.FabricUnits.objects.filter(is_base_unit = True).exclude(id=id).update(is_base_unit=False)
                messages.success(request, 'Fabric unit is updated!!')
                return redirect('merchant_app_fabric_unit_index')

        context = {
            'form' : form
        }

        return render(request, 'merchant_app/settings/unit/fabric/update.html', context)
    
@login_required

def fabric_unit_delete(request, id):

    if request.user.is_superuser == True:
        fabric_unit = fabric_unit_models.FabricUnits.objects.get(id=id)

        try:
            fabric_unit.delete()
            messages.success(request, 'Fabric Unit is deleted')

        except:
            messages.warning(request, 'Fabric Unit can not be deleted')

        return redirect('merchant_app_fabric_unit_index')
    
@login_required

def fabric_unit_conversions_create_view(request):
    
    # if request.user.is_superuser == True:
        unit_conversions = fabric_unit_models.FabricUnitConversion.objects.all()
        form = unit_forms.FabricUnitConversionForm()
        
        if request.method == 'POST':
            form = unit_forms.FabricUnitConversionForm(request.POST)
            
            if form.is_valid():
                form = form.save(commit=False)
                
                try:
                    fabric_unit_models.FabricUnitConversion.objects.create(from_unit = form.to_unit,to_unit= form.from_unit,measurement = 1/form.measurement)
                    form.save()
                    messages.success(request, 'Success: Unit Conversion is created!!')
                    return redirect('merchant_app_fabric_unit_conversion')
                
                except:
                    messages.warning(request, 'Warning: Unit Conversions Alredy exist!!')
                    return redirect('merchant_app_fabric_unit_conversion')
                
            else:
                messages.error(request, 'Error: Can not enter the same unit conversion!!')
                return redirect('merchant_app_fabric_unit_conversion')
                        
        context = {
            'form': form,
            'unit_conversions': unit_conversions
        }
        
        return render(request, 'merchant_app/settings/unit/fabric/conversion.html', context)
    
@login_required

def fabric_unit_conversions_delete_view(request,id):
    
    # if request.user.is_superuser == True:
        selected_unit_conversions = fabric_unit_models.FabricUnitConversion.objects.get(id = id)
        
        try:
            selected_unit = fabric_unit_models.FabricUnitConversion.objects.get(from_unit = selected_unit_conversions.to_unit,to_unit= selected_unit_conversions.from_unit,measurement = 1/selected_unit_conversions.measurement)
        
        except:
            pass
        
        try:
            selected_unit_conversions.delete()
            selected_unit.delete()
            messages.warning(request, 'Success: Unit Conversion is deleted successfully!!')
            return redirect('merchant_app_fabric_unit_conversion')
        
        except:
            messages.warning(request, 'Error: Unit Conversions deleting is not possible!!')
            return redirect('merchant_app_fabric_unit_conversion')
        
@login_required

def accessory_unit_type_view(request):

    # if request.user.is_superuser == True:
        unit_type = accessory_unit_models.AccessoryUnitTypes.objects.all()   
        context = {
            'unit_type' : unit_type,
        }
        return render(request, 'merchant_app/settings/unit/accessory/type.html', context)
    
@login_required

def accessory_unit_type_update_view(request, id):

    # if request.user.is_superuser == True:
        unit_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = id)
        form = unit_forms.AccessoryUnitTypeForm(instance = unit_type)

        if request.method == 'POST':
            form = unit_forms.AccessoryUnitTypeForm(request.POST, instance = unit_type)

            if form.is_valid():
                form.save()
                messages.success(request, 'Accessory Unit Type is updated successfully')
                return redirect('merchant_app_accessory_unit_type')
            
        context = {
            'unit_type' : unit_type,
            'form' : form
        }

        return render(request, 'merchant_app/settings/unit/accessory/type_update.html', context)
    
@login_required

def accessory_unit_type_delete_view(request, id):

    # if request.user.is_superuser == True:
        unit_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = id)

        try:
            unit_type.delete()
            messages.success(request, 'Accessory unit type is deleted!!')

        except:
            messages.warning(request, 'Accessory unit type can not be deleted!!')

        return redirect('merchant_app_accessory_unit_type')
    
@login_required

def accessory_unit_view(request):

    # if request.user.is_superuser == True:
        unit = accessory_unit_models.AccessoryUnits.objects.all()
        form = unit_forms.AccessoryUnitForm()

        if request.method == 'POST':
            form = unit_forms.AccessoryUnitForm(request.POST)

            if form.is_valid():
                form.save()
                messages.success(request, 'Accessory Unit is added successfully')
                return redirect('merchant_app_accessory_unit')
            
        context = {
            'unit' : unit,
            'form' : form
        }

        return render(request, 'merchant_app/settings/unit/accessory/unit.html', context)
    
@login_required

def accessory_unit_update_view(request, id):

    # if request.user.is_superuser == True:
        unit = accessory_unit_models.AccessoryUnits.objects.get(id = id)
        form = unit_forms.AccessoryUnitForm(instance = unit)

        if request.method == 'POST':
            form = unit_forms.AccessoryUnitForm(request.POST, instance = unit)

            if form.is_valid():
                form.save()
                messages.success(request, 'Accessory Unit is updated successfully')
                return redirect('merchant_app_accessory_unit')
            
        context = {
            'form' : form
        }

        return render(request, 'merchant_app/settings/unit/accessory/unit_update.html', context)
    
@login_required

def accessory_unit_delete_view(request, id):

    # if request.user.is_superuser == True:
        unit = accessory_unit_models.AccessoryUnits.objects.get(id = id)

        try:
            unit.delete()
            messages.success(request, 'Accessory unit is deleted')

        except:
            messages.error(request, 'Accessory unit can not be deleted')

        return redirect('merchant_app_accessory_unit')
    

@login_required
def globalunit_create_views(request):
    if request.user.is_superuser == True:
        form=unit_forms.GlobalUnitForm()
        if request.method == 'POST':
            form=unit_forms.GlobalUnitForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Global Unit is created!!')
                return redirect('global_unit_index')
        context = {
            'form': form,
            }
        return render(request, 'merchant_app/settings/GlobalUnit/create.html', context)


@login_required
def globalunit_index_views(request):
    if request.user.is_superuser == True:
        global_unit=accessory_unit_models.GlobalUnits.objects.all().order_by('-id')
        context = {
            'global_unit': global_unit,
            }
        return render(request, 'merchant_app/settings/GlobalUnit/index.html', context)

@login_required
def globalunit_delete_views(request, id):
    
    if request.user.is_superuser == True:
        global_unit=accessory_unit_models.GlobalUnits.objects.get(id = id)

        try:
            global_unit.delete()
            messages.success(request, 'Global unit is deleted')

        except:
            messages.error(request, 'Global unit can not be deleted')

        return redirect('global_unit_index')
    


@login_required

def globalunit_update_view(request, id):
    if request.user.is_superuser == True:
        global_unit=accessory_unit_models.GlobalUnits.objects.get(id = id)
        form = unit_forms.GlobalUnitForm(instance = global_unit)

        if request.method == 'POST':
            form = unit_forms.GlobalUnitForm(request.POST, instance = global_unit)

            if form.is_valid():
                form.save()
                messages.success(request, 'Global Unit is updated successfully')
                return redirect('global_unit_index')
            
        context = {
            'form' : form
        }
        return render(request, 'merchant_app/settings/GlobalUnit/update.html', context)
    


@login_required
def globalunit_Conversion_index_views(request):
    if request.user.is_superuser == True:
        global_unit_conversion=accessory_unit_models.GlobalConversion.objects.all().order_by('-id')
        context = {
            'global_unit_conversion': global_unit_conversion,
            }
        return render(request, 'merchant_app/settings/GlobalUnit_Conversion/index.html', context)
    


@login_required
def globalunit_Conversion_create_views(request):
    if request.user.is_superuser == True:
        form=unit_forms.GlobalUnitConversionForm()
        if request.method == 'POST':
            form=unit_forms.GlobalUnitConversionForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Global Unit Conversion is created!!')
                return redirect('global_unit_conversion_index')
        context = {
            'form': form,
            }
        return render(request, 'merchant_app/settings/GlobalUnit_Conversion/create.html', context)


@login_required
def globalunit_Conversion_update_view(request, id):
    if request.user.is_superuser == True:
        global_unit=accessory_unit_models.GlobalConversion.objects.get(id = id)
        form = unit_forms.GlobalUnitConversionForm(instance = global_unit)

        if request.method == 'POST':
            form = unit_forms.GlobalUnitConversionForm(request.POST, instance = global_unit)

            if form.is_valid():
                form.save()
                messages.success(request, 'Global Unit Conversion is updated successfully')
                return redirect('global_unit_conversion_index')
            
        context = {
            'form' : form
        }
        return render(request, 'merchant_app/settings/GlobalUnit_Conversion/update.html', context)


@login_required
def globalunit_Conversion_delete_views(request, id):
    
    if request.user.is_superuser == True:
        global_unit=accessory_unit_models.GlobalConversion.objects.get(id = id)

        try:
            global_unit.delete()
            messages.success(request, 'Global unit Conversion is deleted')

        except:
            messages.error(request, 'Global unit Conversion can not be deleted')

        return redirect('global_unit_conversion_index')
    



@login_required
def unit_Conversion_create_views(request):
    if request.user.is_superuser == True:
        unit_conversions = accessory_unit_models.AccessoryUnitConversions.objects.all().order_by('-id')
        form=unit_forms.UnitConversionForm()
        if request.method == 'POST':
            form=unit_forms.UnitConversionForm(request.POST)
            if form.is_valid():
                type_id=form.cleaned_data['unit_type']
                messages.success(request, 'Success: Global Unit Conversion is created!!')
                return redirect('unit_conversion_create_type',id=type_id.id)
        context = {
            'form': form,
            'unit_conversions':unit_conversions,
            }
        return render(request, 'merchant_app/settings/Unit_Conversion/create.html', context)


@login_required
def unit_Conversion_create_type_views(request,id):
    if request.user.is_superuser == True:
        form=unit_forms.UnitConversionCreateForm()
        unit_type=accessory_unit_models.AccessoryUnitTypes.objects.get(id=id)
        if request.method == 'POST':
            form=unit_forms.UnitConversionCreateForm(request.POST)
            print('d',form.errors)
            if form.is_valid():
                
                form = form.save(commit=False)
                try:
                    accessory_unit_models.AccessoryUnitConversions.objects.create(type = unit_type,from_unit = form.to_unit,to_unit= form.from_unit,co_efficient_multiply_factor = 1/form.co_efficient_multiply_factor)
                    form.type=unit_type
                    form.save()
                    messages.success(request, 'Success: Global Unit Conversion is created!!')
                    return redirect('unit_conversion_create')
                except:
                    messages.warning(request, 'Warning: Global Unit Conversions Alredy exist!!')
                    return redirect('unit_conversion_create')
        context = {
            'form': form,
            }
        return render(request, 'merchant_app/settings/Unit_Conversion/unit_conversion_create.html', context)


    