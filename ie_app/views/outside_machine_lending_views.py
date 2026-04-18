
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.forms import formset_factory
from ..models import outside_machine_lending_models, machine_models, user_management_models
from ..forms import outside_machine_lending_forms
from ..views import global_functions
from ..models import outside_machine_lending_models,user_management_models,machine_models
from django.forms import formset_factory
from django.db import IntegrityError

@login_required
def outside_lend_to_other_index_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
        obj_list = outside_machine_lending_models.OutsideMachineLendings.objects.filter(lended_from__isnull=False,lend_to_others__isnull=False).order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(obj_list, 30)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list
        }
        return render(request, 'ie_app/machine_management/outside_machine_lendings/lend_to_others/index.html', context)
    
    elif user_obj.user_type == 'factory_admin':
        obj_list = outside_machine_lending_models.OutsideMachineLendings.objects.filter(lended_from=user_obj.production_unit, lended_from__isnull=False, lend_to_others__isnull=False).order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(obj_list, 30)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list
        }
        return render(request, 'ie_app/machine_management/outside_machine_lendings/lend_to_others/index.html', context)

@login_required
def outside_lend_to_other_create_view(request):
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
            form = outside_machine_lending_forms.OutsideLendToOthersCreateForm(request.POST)
            if form.is_valid():
                machines = form.cleaned_data['machine']
                try:
                    instance = form.save()
                    for machine in machines:
                        outside_machine_lending_models.Outsidemachies.objects.create(
                        machine=machine,
                        outside_machine=instance
                    )
                    messages.success(request, "Outside Lending Created Successfully!!!")
                    return redirect("outside_lend_to_other_index")
                except Exception as e:      
                    global_functions.add_validation_errors_to_form(form,e)
        else:
            form = outside_machine_lending_forms.OutsideLendToOthersCreateForm()
            
        context = {
            'form': form
        }
        return render(request, 'ie_app/machine_management/outside_machine_lendings/lend_to_others/create.html', context)
    
    elif user_obj.user_type == 'factory_admin':
        if request.method == "POST":
            form = outside_machine_lending_forms.FactoryAdminOutsideLendToOthersUpdateForm(request.POST)
            all_machines = machine_models.Machines.objects.filter(production_unit=user_obj.production_unit)
            available_machines = [machine.pk for machine in all_machines if not machine.is_lended]
            form.fields['machine'].queryset = machine_models.Machines.objects.filter(pk__in=available_machines)
            if form.is_valid():
                machines = form.cleaned_data['machine']
                lended_from = user_obj.production_unit
                instance = form.save(commit=False)
                instance.lended_from = lended_from
                try:
                    instance.save()
                    for machine in machines:
                        outside_machine_lending_models.Outsidemachies.objects.create(
                            machine=machine,
                            outside_machine=instance
                        )
                    messages.success(request, "Outside Lending Created Successfully!!!")
                    return redirect("outside_lend_to_other_index")
                except Exception as e:      
                    global_functions.add_validation_errors_to_form(form,e)
        else:
            form = outside_machine_lending_forms.FactoryAdminOutsideLendToOthersUpdateForm()
            all_machines = machine_models.Machines.objects.filter(production_unit=user_obj.production_unit)
            available_machines = [machine.pk for machine in all_machines if not machine.is_lended]
            form.fields['machine'].queryset = machine_models.Machines.objects.filter(pk__in=available_machines)

        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/outside_machine_lendings/lend_to_others/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def outside_lend_to_other_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == 'factory_admin':
        get_obj = outside_machine_lending_models.OutsideMachineLendings.objects.get(id=pk)
        form = outside_machine_lending_forms.OutsideLendToOthersUpdateForm(instance=get_obj)
        if request.method == "POST":
            form = outside_machine_lending_forms.OutsideLendToOthersUpdateForm(request.POST, instance=get_obj)
            if form.is_valid():
                try:
                    form.save()
                    messages.success(request, "Outside Lending Updated Successfully!!!")
                    return redirect("outside_lend_to_other_index")
                except Exception as e:      
                    global_functions.add_validation_errors_to_form(form,e)
        
        context = {
            'form': form
        }
        return render(request, 'ie_app/machine_management/outside_machine_lendings/lend_to_others/update.html', context)


@login_required
def outside_lend_to_other_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(outside_machine_lending_models.OutsideMachineLendings, id=pk)
        get_obj.delete()
        messages.success(request, "Outside Lending Deleted Successfully!!!")
        return redirect("outside_lend_to_other_index")
    except:
        messages.error(request, "Delete is not possible")
        return redirect("outside_lend_to_other_index")
    
@login_required
def outside_lend_to_other_details_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser  or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == "factory_admin": 
        get_obj = outside_machine_lending_models.OutsideMachineLendings.objects.get(id=pk)
        machine_obj = outside_machine_lending_models.Outsidemachies.objects.filter(outside_machine=get_obj.id).order_by('-id')
        context = {
            'get_obj': get_obj,
            'machine_obj': machine_obj,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/outside_machine_lendings/lend_to_others/details.html', context)

@login_required
def outside_lend_to_other_add_new_machine_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser  or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == "factory_admin": 
        get_obj = outside_machine_lending_models.OutsideMachineLendings.objects.get(id=pk)
        if request.method == "POST":
            form = outside_machine_lending_forms.OutsidemachiesForm(request.POST)
            all_machines = machine_models.Machines.objects.filter(production_unit=get_obj.lended_from)
            available_machines = [machine.pk for machine in all_machines if not machine.is_lended]
            form.fields['machine'].queryset = machine_models.Machines.objects.filter(pk__in=available_machines, production_unit=get_obj.lended_from)
            if form.is_valid():
                instance = form.save(commit=False)
                instance.outside_machine = get_obj
                instance.save()
                messages.success(request, "Machine Added Successfully!!!")
                return redirect("outside_lend_to_other_details", get_obj.id)
        else:
            form = outside_machine_lending_forms.OutsidemachiesForm()
            all_machines = machine_models.Machines.objects.filter(production_unit=get_obj.lended_from)
            available_machines = [machine.pk for machine in all_machines if not machine.is_lended]
            form.fields['machine'].queryset = machine_models.Machines.objects.filter(pk__in=available_machines, production_unit=get_obj.lended_from)
        context = {
            'get_obj': get_obj,
            'user_obj': user_obj,
            'form': form
        }
        return render(request, 'ie_app/machine_management/outside_machine_lendings/lend_to_others/add_machine.html', context)
    
@login_required
def outside_lend_to_other_machine_detele_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
    if request.user.is_superuser  or request.user.ie_support_user or user_obj.user_type == 'central_user' or user_obj.user_type == 'factory_admin': 
        get_obj = get_object_or_404(outside_machine_lending_models.Outsidemachies, id=pk)
        get_obj.delete()
        messages.success(request, "Machine Delete Successfully!!!")
        return redirect("outside_lend_to_other_details", get_obj.outside_machine.id)

@login_required
def outside_machine_lendings_from_index(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        user_obj = None

    if request.user.is_superuser or request.user.ie_support_user:
        out_side_lend_from = outside_machine_lending_models.OutsideMachineLendings.objects.filter(lended_to__isnull=False,lend_from_others__isnull=False).order_by('-id')
    elif user_obj and user_obj.user_type == 'central_user':
        out_side_lend_from = outside_machine_lending_models.OutsideMachineLendings.objects.filter(lended_to__isnull=False,lend_from_others__isnull=False).order_by('-id')
    elif user_obj and user_obj.user_type == 'factory_admin':
        out_side_lend_from = outside_machine_lending_models.OutsideMachineLendings.objects.filter(lended_to=user_obj.production_unit,lend_from_others__isnull=False).order_by('-id')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    context = {
        'out_side_lend_from': out_side_lend_from,
        'user_obj': user_obj
    }
    return render(request, 'ie_app/machine_management/outside_lend_from_others/index.html', context)

@login_required
def create_outside_lending_from(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        user_obj = None

    # Determine form class based on user type
    if request.user.is_superuser or request.user.ie_support_user or (user_obj and user_obj.user_type == 'central_user'):
        lending_form_class = outside_machine_lending_forms.OutsideMachineLendingForm
    elif user_obj and user_obj.user_type == 'factory_admin':
        lending_form_class = outside_machine_lending_forms.FactoryAdminOutsideMachineLendingForm
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

    MachineFormSet = formset_factory(outside_machine_lending_forms.MachineForm, extra=1)

    if request.method == 'POST':
        lending_form = lending_form_class(request.POST)
        formset = MachineFormSet(request.POST)

        if lending_form.is_valid() and formset.is_valid():
            lending = lending_form.save(commit=False)
            if user_obj and user_obj.user_type == 'factory_admin':
                lending.lended_to=user_obj.production_unit
            lending.save(user=request.user)  # your custom save(user=...) method

            for form in formset:
                machine = form.cleaned_data.get('machine_code')
                type = form.cleaned_data.get('type')
                if machine and type:
                    try:
                        machine_obj = machine_models.Machines.objects.create(
                            machine_code=machine,
                            production_unit=lending.lended_to,
                            type=type
                        )
                        outside_machine_lending_models.Outsidemachies.objects.create(
                            machine=machine_obj,
                            outside_machine=lending
                        )
                    except IntegrityError:
                        messages.error(request, f"⚠️ Machine Code {machine} already exists for this Production Unit.")
            messages.success(request, "Outside Lending Created Successfully!!!")
            return redirect('outside_machine_lendings_from_index')

    else:
        lending_form = lending_form_class()
        formset = MachineFormSet()
    context={
        'lending_form': lending_form,
        'formset': formset,
        'user_obj': user_obj
    }
    return render(request, 'ie_app/machine_management/outside_lend_from_others/create.html',context )


@login_required
def outside_machine_lending_from_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        user_obj = None

    lending_instance = get_object_or_404(outside_machine_lending_models.OutsideMachineLendings, pk=pk)

    # Access Control
    if not (
        request.user.is_superuser
        or request.user.ie_support_user
        or (user_obj and user_obj.user_type in ['central_user', 'factory_admin'])
    ):
        return render(request, 'permission_app/permission_denied/account_index.html')

    # Determine form class based on user role
    if request.user.is_superuser or request.user.ie_support_user or (user_obj and user_obj.user_type == 'central_user'):
        form_class = outside_machine_lending_forms.OutsideMachineLendingForm
    else:
        form_class = outside_machine_lending_forms.FactoryAdminOutsideMachineLendingForm

    if request.method == 'POST':
        form = form_class(request.POST, instance=lending_instance)
        if form.is_valid():
            updated_obj = form.save(commit=False)
            updated_obj.updated_by_user = request.user  # Optional: depends on your model
            updated_obj.save()
            messages.success(request, "Outside Machine Lending updated successfully.")
            return redirect('outside_machine_lendings_from_index')
        else:
            messages.error(request, "Please correct the errors in the form.")
    else:
        form = form_class(instance=lending_instance)

    return render(request, 'ie_app/machine_management/outside_lend_from_others/update.html', {
        'form': form,
        'lending_instance': lending_instance,
        'user_obj': user_obj
    })
@login_required
def outside_machine_lendings_from_delete_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')

    # Allow delete if user is superuser, central_user, or support
    if request.user.is_superuser or request.user.ie_support_user or (user_obj and user_obj.user_type == 'central_user'):
        try:
            obj = get_object_or_404(outside_machine_lending_models.OutsideMachineLendings, id=pk)
            obj.delete()
            messages.success(request, "Outside Machine Lending deleted successfully.")
        except:
            messages.error(request, "Delete failed. Please try again.")
        return redirect("outside_machine_lendings_from_index")  # update with your actual index URL name

    # Allow factory_admin
    elif user_obj and user_obj.user_type == "factory_admin":
        try:
            obj = get_object_or_404(outside_machine_lending_models.OutsideMachineLendings, id=pk)
            obj.delete()
            messages.success(request, "Outside Machine Lending deleted successfully.")
        except:
            messages.error(request, "Delete failed. Please try again.")
        return redirect("outside_machine_lendings_from_index")

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def outside_machine_lendings_from_details_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')

    if request.user.is_superuser or request.user.ie_support_user or (user_obj and user_obj.user_type == 'central_user'):
        get_obj = get_object_or_404(outside_machine_lending_models.OutsideMachineLendings, id=pk)
        machine_list = outside_machine_lending_models.Outsidemachies.objects.filter(outside_machine=get_obj).order_by('-id')
        context = {
            'get_obj': get_obj,
            'machine_list': machine_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/outside_lend_from_others/details.html', context)

    elif user_obj and user_obj.user_type == 'factory_admin':
        get_obj = get_object_or_404(outside_machine_lending_models.OutsideMachineLendings, id=pk)
        machine_list = outside_machine_lending_models.Outsidemachies.objects.filter(outside_machine=get_obj).order_by('-id')
        context = {
            'get_obj': get_obj,
            'machine_list': machine_list,
            'user_obj': user_obj
        }
        return render(request, 'ie_app/machine_management/outside_lend_from_others/details.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def outside_machine_lending_from_add_single_machine(request, pk):
    lending_obj = get_object_or_404(outside_machine_lending_models.OutsideMachineLendings, id=pk)

    if request.method == "POST":
        form = outside_machine_lending_forms.MachineForm(request.POST)
        if form.is_valid():
            machine_code = form.cleaned_data['machine_code']
            machine_type = form.cleaned_data['type']

            try:
                # Try to create the Machine
                machine_obj = machine_models.Machines.objects.create(
                    machine_code=machine_code,
                    production_unit=lending_obj.lended_to,
                    type=machine_type
                )

                # Link machine to outside lending
                outside_machine_lending_models.Outsidemachies.objects.create(
                    machine=machine_obj,
                    outside_machine=lending_obj
                )

                messages.success(request, "Machine added successfully.")
                return redirect("outside_machine_lendings_from_details", pk=pk)

            except Exception as e:
                messages.error(request, f"Error: {str(e)}")

    else:
        form = outside_machine_lending_forms.MachineForm()

    return render(request, "ie_app/machine_management/outside_lend_from_others/add_machine_form.html", {
        'form': form,
        'get_obj': lending_obj,
    })



@login_required
def outside_machine_lending_from_delete_single_machine(request, pk,id):
    lending_obj = get_object_or_404(outside_machine_lending_models.OutsideMachineLendings, id=id)
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if not (request.user.is_superuser or request.user.ie_support_user):
            return render(request, 'permission_app/permission_denied/account_index.html')

    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type in ['central_user', 'factory_admin']:
        obj = get_object_or_404(outside_machine_lending_models.Outsidemachies, id=pk)

        try:
            obj.delete()
            messages.success(request, "Outside machine entry deleted successfully.")
        except Exception as e:
            messages.error(request, f"Deletion failed: {e}")

        return redirect("outside_machine_lendings_from_details", pk=lending_obj.id)
    
    return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def outside_machine_lending_from_search_view(request):
    search_word = request.GET.get('line_id')
    
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        user_obj = None

    # Default queryset
    base_qs = outside_machine_lending_models.OutsideMachineLendings.objects.filter(
        lended_to__isnull=False,
        lend_from_others__isnull=False,
        lended_to__branch__name_en__icontains=search_word
    )

    # Filter user-wise
    if request.user.is_superuser or request.user.ie_support_user:
        out_side_lend_from = base_qs
    elif user_obj and user_obj.user_type == 'central_user':
        out_side_lend_from = base_qs
    elif user_obj and user_obj.user_type == 'factory_admin':
        out_side_lend_from = base_qs.filter(lended_to=user_obj.production_unit)
    else:
        out_side_lend_from = outside_machine_lending_models.OutsideMachineLendings.objects.none()

    return render(request, 'ie_app/machine_management/outside_lend_from_others/search.html', {
        'out_side_lend_from': out_side_lend_from
    })