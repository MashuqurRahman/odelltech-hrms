from django.shortcuts import render,redirect, get_object_or_404
from ..models import accessory_unit_models
from ..forms import accessory_unit_conversion_forms
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required

def accessory_unit_conversions_create_view(request):
    
    # if request.user.is_superuser == True:
        unit_conversions = accessory_unit_models.AccessoryUnitConversions.objects.all().order_by('type')
        form = accessory_unit_conversion_forms.AccessoryUnitConversionCreateForm()
        
        if request.method == 'POST':
            form = accessory_unit_conversion_forms.AccessoryUnitConversionCreateForm(request.POST)
            
            if form.is_valid():
                form = form.save(commit=False)
                
                try:
                    accessory_unit_models.AccessoryUnitConversions.objects.create(type = form.type,from_unit = form.to_unit,to_unit= form.from_unit,co_efficient_multiply_factor = 1/form.co_efficient_multiply_factor)
                    form.save()
                    messages.success(request, 'Success: Unit Conversion is created!!')
                    return redirect('accessory_unit_conversion_index')
                
                except:
                    messages.warning(request, 'Warning: Unit Conversions Alredy exist!!')
                    return redirect('accessory_unit_conversion_index')
                
            else:
                messages.error(request, 'Error: Can not enter the same unit conversion!!')
                return redirect('accessory_unit_conversion_index')
                        
        context = {
            'form': form,
            'unit_conversions': unit_conversions
        }
        
        return render(request, 'merchant_app/settings/accessory_unit_conversion/create.html', context)
    
@login_required

def accessory_unit_load_ajax_view(request):
    type_id = request.GET.get('typeID')
    units = accessory_unit_models.AccessoryUnits.objects.filter(type_id = type_id)

    context = {
        'units' : units
    }

    return render(request, 'merchant_app/settings/accessory_unit_conversion/ajax_unit.html', context)


@login_required
def accessory_unit_conversions_delete_view(request,pk):
    selected_unit_conversions = get_object_or_404(accessory_unit_models.AccessoryUnitConversions, id = pk)
    
    try:
        selected_unit = accessory_unit_models.AccessoryUnitConversions.objects.get(type = selected_unit_conversions.type,from_unit = selected_unit_conversions.to_unit,to_unit= selected_unit_conversions.from_unit,co_efficient_multiply_factor = 1/selected_unit_conversions.co_efficient_multiply_factor)
    
    except:
        pass
    
    try:
        selected_unit_conversions.delete()
        selected_unit.delete()
        messages.warning(request, 'Success: Unit Conversion is deleted successfully!!')
        return redirect('accessory_unit_conversion_index')
    
    except:
        messages.error(request, 'Error: Unit Conversions deleting is not possible!!')
        return redirect('accessory_unit_conversion_index')
    


