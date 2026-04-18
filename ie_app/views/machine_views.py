from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError

from ..models import machine_models, user_management_models
from ..forms import machine_forms
from . import global_functions
@login_required
def machine_types_index_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')

    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == 'factory_admin':
        obj_list = machine_models.MachineTypes.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(obj_list, 20)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machine_types/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machine_types_create_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == 'factory_admin': 
        if request.method == "POST":
            form = machine_forms.MachineTypesForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Machine Types Created Successfully!!!")
                return redirect("machine_type_index")
            else:
                print(form.errors)
        else:
            form = machine_forms.MachineTypesForm()
        
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machine_types/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def machine_types_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == 'factory_admin':
        get_obj = machine_models.MachineTypes.objects.get(id=pk)
        form = machine_forms.MachineTypesForm(instance=get_obj)
        if request.method == "POST":
            form = machine_forms.MachineTypesForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, 'Machine Types Updated Successfully!!!')
                return redirect("machine_type_index")
            else:
                print(form.errors)
        
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machine_types/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machine_types_delete_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == 'factory_admin':
        try: 
            get_obj = get_object_or_404(machine_models.MachineTypes, id=pk)
            get_obj.delete()
            messages.success(request, "Machine Types Deleted Successfully!!!")
            return redirect("machine_type_index")
        except IntegrityError:
            messages.error(request, "Delete is not possible.")
            return redirect("machine_type_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machine_types_search_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == 'factory_admin':
        search_id = request.GET.get('search_id')
        print("search_word", search_id)
        obj_list = machine_models.MachineTypes.objects.filter(name__icontains=search_id).order_by('-id')
        return render(request, 'ie_app/machine_management/machine_types/search.html', {'obj_list':obj_list})
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

# MACHINES VIEWS START
@login_required
def machines_index_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        obj_list = machine_models.Machines.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(obj_list, 30)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machines/index.html', context)
    
    elif user_obj.user_type == 'factory_admin':
        obj_list = machine_models.Machines.objects.filter(production_unit=user_obj.production_unit).order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(obj_list, 30)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machines/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machines_create_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        if request.method == "POST":
            form = machine_forms.MachinesForm(request.POST, request.FILES)
            if form.is_valid():

                machine = form.save(commit=False)
                machine.is_running=True
                machine.save()
                messages.success(request, "Machines Created Successfully!!!")
                return redirect("machines_index")
            else:
                print(form.errors)
        else:
            form = machine_forms.MachinesForm()
        
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machines/create.html', context)
    
    elif user_obj.user_type == 'factory_admin':
        if request.method == "POST":
            form = machine_forms.FactoryAdminMachinesForm(request.POST, request.FILES)
            if form.is_valid():
                machine = form.save(commit=False)
                machine.production_unit = user_obj.production_unit
                machine.is_running=True
                machine.save()
                messages.success(request, "Machines Created Successfully!!!")
                return redirect("machines_index")
            else:
                print(form.errors)
        else:
            form = machine_forms.FactoryAdminMachinesForm()
        
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machines/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machines_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        get_obj = machine_models.Machines.objects.get(id=pk)
        form = machine_forms.MachinesForm(instance=get_obj)
        if request.method == "POST":
            form = machine_forms.MachinesForm(request.POST, request.FILES, instance=get_obj)
            if form.is_valid():
                machine = form.save(commit=False)
                machine.is_running=True
                machine.save()
                messages.success(request, 'Machines Updated Successfully!!!')
                return redirect("machines_index")
            else:
                print(form.errors)
        
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machines/update.html', context)
    
    elif user_obj.user_type == 'factory_admin':
        get_obj = machine_models.Machines.objects.get(id=pk)
        form = machine_forms.FactoryAdminMachinesForm(instance=get_obj)
        if request.method == "POST":
            form = machine_forms.FactoryAdminMachinesForm(request.POST, request.FILES, instance=get_obj)
            if form.is_valid():
                machine = form.save(commit=False)
                machine.is_running=True
                machine.save()
                messages.success(request, 'Machines Updated Successfully!!!')
                return redirect("machines_index")
            else:
                print(form.errors)
        
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machines/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machines_single_details_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        get_obj = machine_models.Machines.objects.get(id=pk)
        context = {
            'get_obj': get_obj,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machines/single_details.html', context)
    elif user_obj.user_type == 'factory_admin':
        get_obj = machine_models.Machines.objects.get(id=pk)
        context = {
            'get_obj': get_obj,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machines/single_details.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machines_delete_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        try:
            get_obj = get_object_or_404(machine_models.Machines, id=pk)
            get_obj.delete()
            messages.success(request, "Machines Deleted Successfully!!!")
            return redirect("machines_index")
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect("machines_index")

    elif user_obj.user_type == 'factory_admin':
        try:
            get_obj = get_object_or_404(machine_models.Machines, id=pk)
            get_obj.delete()
            messages.success(request, "Machines Deleted Successfully!!!")
            return redirect("machines_index")
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect("machines_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

def machines_search_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        search_id = request.GET.get('search_id')
        print("search_word", search_id)
        obj_list = (
            machine_models.Machines.objects.filter(production_unit__branch__name_en__icontains=search_id)|
            machine_models.Machines.objects.filter(type__name__icontains=search_id)|
            machine_models.Machines.objects.filter(machine_code__icontains=search_id)|machine_models.Machines.objects.filter(brand__name__icontains=search_id)
        )
        return render(request, 'ie_app/machine_management/machines/search.html', {'obj_list':obj_list})
    elif user_obj.user_type == 'factory_admin':
        search_id = request.GET.get('search_id')
        print("search_word", search_id)
        obj_list = (
            machine_models.Machines.objects.filter(production_unit__branch__name_en__icontains=search_id, production_unit=user_obj.production_unit)|
            machine_models.Machines.objects.filter(type__name__icontains=search_id, production_unit=user_obj.production_unit)|
            machine_models.Machines.objects.filter(machine_code__icontains=search_id, production_unit=user_obj.production_unit)|machine_models.Machines.objects.filter(brand__name__icontains=search_id,production_unit=user_obj.production_unit)
        )
        return render(request, 'ie_app/machine_management/machines/search.html', {'obj_list':obj_list})
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

# INTRA MACHINE LENDINGS START
@login_required
def intra_machine_lendings_index_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        obj_list = machine_models.IntraMachineLendings.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(obj_list, 30)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/index.html', context)
    
    elif user_obj.user_type == 'factory_admin':
        obj_list = machine_models.IntraMachineLendings.objects.filter(lended_from=user_obj.production_unit).order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(obj_list, 30)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
@login_required
def intra_machine_lendings_create_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        if request.method == "POST":
            form = machine_forms.centralAdminIntraMachineLendingsForm(request.POST)
            if form.is_valid():
                lended_from = form.cleaned_data['lended_from']
                lended_to = form.cleaned_data['lended_to']
                machines = form.cleaned_data['machine']
                intra_machine = form.save()
                for machine in machines:
                    machine_models.IntraMachine.objects.create(
                        machine=machine,
                        intra_machine=intra_machine
                    )
                messages.success(request, "Intra Machine Lendings Created Successfully!!!")
                return redirect('intra_machine_lendings_index')
            else:
                form.fields['machine'].queryset = machine_models.Machines.objects.none()
        else:
            form = machine_forms.centralAdminIntraMachineLendingsForm()
            
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/create.html', context)
    
    elif user_obj.user_type == "factory_admin":
        if request.method == "POST":
            form = machine_forms.IntraMachineLendingsForm(request.POST)
            all_machines = machine_models.Machines.objects.filter(production_unit=user_obj.production_unit)
            available_machines = [machine.pk for machine in all_machines if not machine.is_lended]
            form.fields['machine'].queryset = machine_models.Machines.objects.filter(pk__in=available_machines)
            if form.is_valid():
                lended_to = form.cleaned_data['lended_to']
                machines = form.cleaned_data['machine']
                lended_from = user_obj.production_unit

                intra_machine = form.save(commit=False)
                intra_machine.lended_from = lended_from
                try:
                    intra_machine.save()
                    for machine in machines:
                        machine_models.IntraMachine.objects.create(
                        machine=machine,
                        intra_machine=intra_machine
                    )
                    messages.success(request, "Intra Machine Lendings Created Successfully!!!")
                    return redirect('intra_machine_lendings_index')
            
                except Exception as e:      
                    global_functions.add_validation_errors_to_form(form,e)
                        
                        # print("Eror list",form.errors)

                    
                    
                   

                
        else:
            form = machine_forms.IntraMachineLendingsForm()
            all_machines = machine_models.Machines.objects.filter(production_unit=user_obj.production_unit)
            available_machines = [machine.pk for machine in all_machines if not machine.is_lended]
            form.fields['machine'].queryset = machine_models.Machines.objects.filter(pk__in=available_machines)
        
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    



@login_required
def intra_machine_lendings_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser  or request.user.ie_support_user or user_obj.user_type == 'central_user':
        get_obj = machine_models.IntraMachineLendings.objects.get(id=pk)
        form = machine_forms.centralAdminUpdateIntraMachineLendingsForm(instance=get_obj)
        if request.method == "POST":
            form = machine_forms.centralAdminUpdateIntraMachineLendingsForm(request.POST, instance=get_obj)
            if form.is_valid():
                lended_to = form.cleaned_data['lended_to']
                lended_from = get_obj.lended_from
                form.save()
                messages.success(request, "Intra Machine Lendings Updated Successfully!!!")
                return redirect("intra_machine_lendings_index")
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/update.html', context)
    
    elif user_obj.user_type == "factory_admin":
        get_obj = machine_models.IntraMachineLendings.objects.get(id=pk)
        form = machine_forms.UpdateIntraMachineLendingsForm(instance=get_obj)
        if request.method == "POST":
            form = machine_forms.UpdateIntraMachineLendingsForm(request.POST, instance=get_obj)
            if form.is_valid():
                try:
                    form.save()
                    messages.success(request, "Intra Machine Lendings Updated Successfully!!!")
                    return redirect("intra_machine_lendings_index")
            
                except Exception as e:      
                    global_functions.add_validation_errors_to_form(form,e)


                
                
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def intra_machine_lendings_details_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    if request.user.is_superuser  or request.user.ie_support_user or user_obj.user_type == 'central_user': 
        get_obj = machine_models.IntraMachineLendings.objects.get(id=pk)
        machine_list = machine_models.IntraMachine.objects.filter(intra_machine__id = get_obj.id).order_by('-id')
        context = {
            'get_obj': get_obj,
            'machine_list': machine_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/single_view.html', context)
    elif user_obj.user_type == "factory_admin":

        get_obj = machine_models.IntraMachineLendings.objects.get(id=pk)
        machine_list = machine_models.IntraMachine.objects.filter(intra_machine__id = get_obj.id).order_by('-id')
        context = {
            'get_obj': get_obj,
            'machine_list': machine_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/single_view.html', context)

@login_required
def intra_machine_lendings_add_single_machine(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    if request.user.is_superuser  or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == "factory_admin": 
        get_obj = machine_models.IntraMachineLendings.objects.get(id=pk)
        if request.method == "POST":
            form = machine_forms.IntraMachineForm(request.POST)
            all_machines = machine_models.Machines.objects.filter(production_unit=get_obj.lended_from)
            available_machines = [machine.pk for machine in all_machines if not machine.is_lended]
            form.fields['machine'].queryset = machine_models.Machines.objects.filter(pk__in=available_machines, production_unit=get_obj.lended_from)
            if form.is_valid():
                instance = form.save(commit=False)
                instance.intra_machine = get_obj
                instance.save()
                messages.success(request, "Machine Added Successfully!!!")
                return redirect("intra_machine_lendings_single_view", get_obj.id)
            else:
                print(form.errors)
        else:
            form = machine_forms.IntraMachineForm()
            all_machines = machine_models.Machines.objects.filter(production_unit=get_obj.lended_from)
            available_machines = [machine.pk for machine in all_machines if not machine.is_lended]
            form.fields['machine'].queryset = machine_models.Machines.objects.filter(pk__in=available_machines, production_unit=get_obj.lended_from)
        context = {
            'get_obj': get_obj,
            'user_obj': user_obj,
            'form': form
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/single_machine_create.html', context)

@login_required
def intra_machine_lendings_delete_single_machine(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    if request.user.is_superuser  or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == 'factory_admin': 
        get_obj = get_object_or_404(machine_models.IntraMachine, id=pk)
        get_obj.delete()
        messages.success(request, "Machine Delete Successfully!!!")
        return redirect("intra_machine_lendings_single_view", get_obj.intra_machine.id)
    
    
@login_required
def intra_machine_lendings_delete_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        try:
            get_obj = get_object_or_404(machine_models.IntraMachineLendings, id=pk)
            get_obj.delete()
            messages.success(request, "Intra Machine Lendings Deleted Successfully!!!")
            return redirect("intra_machine_lendings_index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("intra_machine_lendings_index")
        
    elif user_obj.user_type == "factory_admin":
        try:
            get_obj = get_object_or_404(machine_models.IntraMachineLendings, id=pk)
            get_obj.delete()
            messages.success(request, "Intra Machine Lendings Deleted Successfully!!!")
            return redirect("intra_machine_lendings_index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("intra_machine_lendings_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def intra_machine_lendings_search_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        search_id = request.GET.get('search_id')
        obj_list = (
                machine_models.IntraMachineLendings.objects.filter(machine__production_unit__branch__name_en__icontains=search_id)|
                machine_models.IntraMachineLendings.objects.filter(lended_to__branch__name_en__icontains=search_id)|
                machine_models.IntraMachineLendings.objects.filter(rent_per_day__icontains=search_id)|
                machine_models.IntraMachineLendings.objects.filter(machine__type__name__icontains=search_id)|
                machine_models.IntraMachineLendings.objects.filter(machine__type__name__icontains=search_id)|
                machine_models.IntraMachineLendings.objects.filter(machine__machine_code__icontains=search_id)
            )
        context = {
            'obj_list':obj_list
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/search.html', context)
    
    elif user_obj.user_type == "factory_admin":
        search_id = request.GET.get('search_id')
        obj_list = (
                machine_models.IntraMachineLendings.objects.filter(lended_to__branch__name_en__icontains=search_id, machine__production_unit=user_obj.production_unit)|
                machine_models.IntraMachineLendings.objects.filter(rent_per_day__icontains=search_id, machine__production_unit=user_obj.production_unit)|
                machine_models.IntraMachineLendings.objects.filter(machine__type__name__icontains=search_id, machine__production_unit=user_obj.production_unit)|
                machine_models.IntraMachineLendings.objects.filter(machine__type__name__icontains=search_id, machine__production_unit=user_obj.production_unit)|
                machine_models.IntraMachineLendings.objects.filter(machine__machine_code__icontains=search_id, machine__production_unit=user_obj.production_unit)
            )
        context = {
            'obj_list':obj_list
        }
        return render(request, 'ie_app/machine_management/intra_machine_lendings/search.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

def machine_brand_list(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')

    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == 'factory_admin':
        obj_list = machine_models.MachineBrands.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(obj_list, 20)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/machine_brands/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
def machine_brand_create(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')

    if request.user.is_superuser or request.user.ie_support_user or \
       (user_obj and user_obj.user_type in ['central_user', 'factory_admin']):
        
        if request.method == 'POST':
            form = machine_forms.MachineBrandForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Machine Brands Created Successfully!!!")
                return redirect('machine_brand_index')
        else:
            form = machine_forms.MachineBrandForm()

        return render(request, 'ie_app/machine_management/machine_brands/create.html', {
            'form': form,
            'user_obj': user_obj
        })
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
def machine_brand_update(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')

    if request.user.is_superuser or request.user.ie_support_user or \
       (user_obj and user_obj.user_type in ['central_user', 'factory_admin']):

        brand = get_object_or_404(machine_models.MachineBrands, pk=pk)
        if request.method == 'POST':
            form = machine_forms.MachineBrandForm(request.POST, instance=brand)
            if form.is_valid():
                messages.success(request, "Machine Brands Updated Successfully!!!")
                return redirect('machine_brand_index')
        else:
            form = machine_forms.MachineBrandForm(instance=brand)

        return render(request, 'ie_app/machine_management/machine_brands/update.html', {
            'form': form,
            'title': 'Update Machine Brand',
            'user_obj': user_obj
        })

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def machine_brand_delete(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        user_obj = None

    allowed = (
        request.user.is_superuser or
        request.user.ie_support_user or
        (user_obj and user_obj.user_type in ['central_user', 'factory_admin'])
    )

    if not allowed:
        return render(request, 'permission_app/permission_denied/account_index.html')

    try:
        brand = get_object_or_404(machine_models.MachineBrands, id=pk)
        brand_name = brand.name
        brand.delete()
        messages.success(request, f"Machine Brand '{brand_name}' Deleted Successfully!")
    except Exception as e:
        messages.error(request, "Delete is not possible.")

    return redirect("machine_brand_index")


@login_required
def machine_supplier_index_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type in ['central_user', 'factory_admin']:
        obj_list = machine_models.MachineSupplier.objects.all().order_by('-id')
        page = request.GET.get('page')
        paginator = Paginator(obj_list, 20)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list
        }
        return render(request, 'ie_app/machine_management/machine_supplier/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machine_supplier_create_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type in ['central_user']: 
        if request.method == "POST":
            form = machine_forms.MachineSupplierForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Machine Supplier added successfully!!!")
                return redirect("machine_supplier_index")
            else:
                messages.error(request,'Invalid form')
        else:
            form = machine_forms.MachineSupplierForm()
        context = {
            'form': form
        }
        return render(request, 'ie_app/machine_management/machine_supplier/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def machine_supplier_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type in ['central_user']: 
        get_obj = machine_models.MachineSupplier.objects.get(id=pk)
        form = machine_forms.MachineSupplierForm(instance=get_obj)
        if request.method == "POST":
            form = machine_forms.MachineSupplierForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Machine Supplier updated successfully!!!")
                return redirect("machine_supplier_index")
            else:
                messages.error(request,'Invalid form')
        
        context = {
            'form': form
        }
        return render(request, 'ie_app/machine_management/machine_supplier/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def machine_supplier_delete_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type in ['central_user']:
        get_obj = get_object_or_404(machine_models.MachineSupplier, id=pk)
        try:
            get_obj.delete()
            messages.success(request, "Machine Supplier deleted successfully!!!")
            return redirect("machine_supplier_index")
        except:
            messages.error(request, "Delete is not possible")
            return redirect("machine_supplier_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def machine_supplier_search_view(request):
    search_words = request.GET.get('search_id')
    obj_list = (
        machine_models.MachineSupplier.objects.filter(name__icontains=search_words)|
        machine_models.MachineSupplier.objects.filter(address__icontains=search_words)|
        machine_models.MachineSupplier.objects.filter(contact_no__icontains=search_words)|
        machine_models.MachineSupplier.objects.filter(email__icontains=search_words)|
        machine_models.MachineSupplier.objects.filter(contact_person__icontains=search_words)
    )
    return render(request, 'ie_app/machine_management/machine_supplier/search.html', {'obj_list': obj_list})


@login_required
def machine_rent_chart_index_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type in ['central_user', 'factory_admin']:
        obj_list = machine_models.MachineRentChart.objects.all().order_by('-id')
        page = request.GET.get('page')
        paginator = Paginator(obj_list, 20)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list
        }
        return render(request, 'ie_app/machine_management/machine_rent/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machine_rent_chart_create_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type in ['central_user']: 
        if request.method == "POST":
            form = machine_forms.MachineRentChartForm(request.POST)
            supplier = request.POST.get('supplier')
            machine_type = request.POST.get('machine_type')
            print("machine", machine_type)
            if form.is_valid():
                form.save()
                messages.success(request, "Machine Rent added successfully!!!")
                return redirect("machine_rent_chart_index")
            else:
                if machine_models.MachineRentChart.objects.filter(supplier=supplier, machine_type=machine_type).exists():
                    messages.error(request, "This supplier and Machine Type already exists")
                else:
                    messages.error(request,'Invalid form')
        else:
            form = machine_forms.MachineRentChartForm()
        context = {
            'form': form
        }
        return render(request, 'ie_app/machine_management/machine_rent/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machine_rent_chart_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type in ['central_user']: 
        get_obj = machine_models.MachineRentChart.objects.get(id=pk)
        form = machine_forms.MachineRentChartForm(instance=get_obj)
        supplier = get_obj.supplier
        machine_type = get_obj.machine_type
        if request.method == "POST":
            form = machine_forms.MachineRentChartForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Machine Rent updated successfully!!!")
                return redirect("machine_rent_chart_index")
            else:
                if machine_models.MachineRentChart.objects.filter(supplier=supplier, machine_type=machine_type).exists():
                    messages.error(request, "This supplier and Machine Type already exists")
                else:
                    messages.error(request,'Invalid form')
        
        context = {
            'form': form
        }
        return render(request, 'ie_app/machine_management/machine_rent/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def machine_rent_chart_delete_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type in ['central_user']:
        get_obj = get_object_or_404(machine_models.MachineRentChart, id=pk)
        try:
            get_obj.delete()
            messages.success(request, "Machine Rent deleted successfully!!!")
            return redirect("machine_rent_chart_index")
        except:
            messages.error(request, "Delete is not possible")
            return redirect("machine_rent_chart_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def machine_rent_chart_search_view(request):
    search_words = request.GET.get('search_id')
    obj_list = (
        machine_models.MachineRentChart.objects.filter(supplier__name__icontains=search_words)|
        machine_models.MachineRentChart.objects.filter(machine_type__name__icontains=search_words)|
        machine_models.MachineRentChart.objects.filter(rent__icontains=search_words)
    )
    return render(request, 'ie_app/machine_management/machine_rent/search.html', {'obj_list': obj_list})