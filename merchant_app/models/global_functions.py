from . import accessory_unit_models,fabric_unit_models

def accessory_unit_converion(value,from_unit, to_unit):
    coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=from_unit,to_unit=to_unit).co_efficient_multiply_factor
    return value * coefficient

def accessory_unit_converion(value,from_unit, to_unit,accessory_type=None,):
    
    
    if accessory_type:
        coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=from_unit,to_unit=to_unit,type=accessory_type).co_efficient_multiply_factor
    else:
        coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=from_unit,to_unit=to_unit).co_efficient_multiply_factor

    return value * coefficient

def fabric_unit_conversion(value,from_unit,to_unit):
    coeffiecient = fabric_unit_models.FabricUnitConversion.objects.get(from_unit= from_unit, to_unit = to_unit).measurement
    return value*coeffiecient