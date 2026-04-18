from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import destination_port_and_country_models
from ..forms import destination_port_and_country_forms

# DESTINATION PORT START

@login_required
def destination_port_index_view(request):
    if request.user.is_superuser or request.user.marchant_special_users:  
        obj_lists = destination_port_and_country_models.DestinationPort.objects.all().order_by('-id')
        context = {
            'obj_lists': obj_lists
        }
        return render(request, 'merchant_app/destination_port_and_country/destination_port/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required
def destination_port_create_view(request):
    if request.user.is_superuser or request.user.marchant_special_users:
        if request.method == "POST":
            form = destination_port_and_country_forms.DestinationPortForms(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Destination Port Created Successfully✅✅")
                return redirect('destination_port_index')
            else:
                messages.error(request, "ℹ️Invalid Form")
        else:
            form = destination_port_and_country_forms.DestinationPortForms()
        context = {
            'form': form
        }
        return render(request, 'merchant_app/destination_port_and_country/destination_port/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def destination_port_update_view(request, pk):
    if request.user.is_superuser or request.user.marchant_special_users:
        get_obj = destination_port_and_country_models.DestinationPort.objects.get(id=pk)
        form = destination_port_and_country_forms.DestinationPortForms(instance=get_obj)
        if request.method == "POST":
            form = destination_port_and_country_forms.DestinationPortForms(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Destination Port Updated Successfully✅✅")
                return redirect('destination_port_index')
            else:
                messages.error(request, "ℹ️Invalid Form")
        context = {
            'form': form
        }
        return render(request, 'merchant_app/destination_port_and_country/destination_port/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def destination_port_delete_view(request, pk):
    if request.user.is_superuser or request.user.marchant_special_users:
        try:
            get_obj = get_object_or_404(destination_port_and_country_models.DestinationPort, id=pk)
            get_obj.delete()
            messages.success(request, "Destination Port Deleted Successfully✅✅")
            return redirect("destination_port_index")
        except:
            messages.error(request, "ℹ️Delete is not possible.")
            return redirect("destination_port_index")
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required
def destination_port_search_view(request):
    search_obj = request.GET.get('port_id')
    obj_lists = destination_port_and_country_models.DestinationPort.objects.filter(name__icontains=search_obj).order_by('-id')
    context = {
        'obj_lists': obj_lists
    }
    return render(request, 'merchant_app/destination_port_and_country/destination_port/search.html', context)
    
# DESTINATION PORT END


# DESTINATION COUNTRY START

@login_required
def destination_country_index_view(request):
    if request.user.is_superuser or request.user.marchant_special_users:  
        obj_lists = destination_port_and_country_models.DestinationCountry.objects.all().order_by('-id')
        context = {
            'obj_lists': obj_lists
        }
        return render(request, 'merchant_app/destination_port_and_country/destination_country/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required
def destination_country_create_view(request):
    if request.user.is_superuser or request.user.marchant_special_users:
        if request.method == "POST":
            form = destination_port_and_country_forms.DestinationCountryForms(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Destination Country Created Successfully✅✅")
                return redirect('destination_country_index')
            else:
                messages.error(request, "ℹ️Invalid Form")
        else:
            form = destination_port_and_country_forms.DestinationCountryForms()
        context = {
            'form': form
        }
        return render(request, 'merchant_app/destination_port_and_country/destination_country/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def destination_country_update_view(request, pk):
    if request.user.is_superuser or request.user.marchant_special_users:
        get_obj = destination_port_and_country_models.DestinationCountry.objects.get(id=pk)
        form = destination_port_and_country_forms.DestinationCountryForms(instance=get_obj)
        if request.method == "POST":
            form = destination_port_and_country_forms.DestinationCountryForms(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Destination Country Updated Successfully✅✅")
                return redirect('destination_country_index')
            else:
                messages.error(request, "ℹ️Invalid Form")
        context = {
            'form': form
        }
        return render(request, 'merchant_app/destination_port_and_country/destination_country/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def destination_country_delete_view(request, pk):
    if request.user.is_superuser or request.user.marchant_special_users:
        try:
            get_obj = get_object_or_404(destination_port_and_country_models.DestinationCountry, id=pk)
            get_obj.delete()
            messages.success(request, "Destination Country Deleted Successfully✅✅")
            return redirect("destination_country_index")
        except:
            messages.error(request, "ℹ️Delete is not possible.")
            return redirect("destination_country_index")
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required
def destination_country_search_view(request):
    search_obj = request.GET.get('country_id')
    obj_lists = destination_port_and_country_models.DestinationCountry.objects.filter(name__icontains=search_obj).order_by('-id')
    context = {
        'obj_lists': obj_lists
    }
    return render(request, 'merchant_app/destination_port_and_country/destination_country/search.html', context)
    
# DESTINATION COUNTRY END