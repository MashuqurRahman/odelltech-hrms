from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from ..models import machine_models, user_management_models, floor_models, line_models

@login_required
def machine_load_from_production_unit(request):
    type_id = request.GET.get('type_id')
    user_obj = user_management_models.IEUsers.objects.get(user=request.user)   
    machine_obj = machine_models.Machines.objects.filter(type=type_id,production_unit=user_obj.production_unit)
    print("Type", machine_obj)
    return render(request, 'ie_app/machine_management/ajax/load_machine_from_production_unit.html', {'machine_obj':machine_obj})
    
@login_required
def ajax_intra_machine_lendings_machine_load(request):
    type_id = request.GET.get('type_id', None)
    if type_id == '':
        type_id = None
    else:
        type_id = int(type_id)

    lended_from_id = request.GET.get('lended_from_id', None)
    all_machines = machine_models.Machines.objects.filter(production_unit__id=lended_from_id)
    available_machines = [machine.pk for machine in all_machines if not machine.is_lended]
    if lended_from_id:
        lended_from_id = int(lended_from_id)
        if type_id is not None:
            machine_obj = machine_models.Machines.objects.filter(type__id=type_id, pk__in=available_machines)
        else:
            machine_obj = machine_models.Machines.objects.filter( pk__in=available_machines)
    else:
        machine_obj = None
    return render(request, 'ie_app/machine_management/intra_machine_lendings/load_machine.html',{'machine_obj':machine_obj})

@login_required
def ajax_machine_load_form_machine_type_production_unit(request):
    type_id = request.GET.get('type_id', None)
    if type_id == '':
        type_id = None
    else:
        type_id = int(type_id)

    production_unit_id = request.GET.get('production_unit_id', None)
    if production_unit_id:
        production_unit_id = int(production_unit_id)
        if type_id is not None:
            machine_obj = machine_models.Machines.objects.filter(type__id=type_id, production_unit__id=production_unit_id)
        else:
            machine_obj = machine_models.Machines.objects.filter(production_unit__id=production_unit_id)
    else:
        machine_obj = None
    return render(request, 'ie_app/machine_management/intra_machine_lendings/load_machine.html',{'machine_obj':machine_obj})

@login_required
def ajax_load_floor_from_production_factory(request):
    branch_id = request.GET.get('branch_id')
    floor_list =  floor_models.Floor.objects.filter(production_unit=branch_id)
    return render(request, 'ie_app/line/load_floor.html', {'floor_list': floor_list})

@login_required
def ajax_load_line_from_production_factory(request):
    production_unit_id = request.GET.get('production_unit_id')
    print('production_unit_id',production_unit_id)
    line_list = line_models.Lines.objects.filter(production_unit=production_unit_id)
    print('line_list',line_list)
    return render(request, 'ie_app/user/Regular/load_line.html', {'line_list': line_list})
