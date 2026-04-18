from ..models import garments_parts_models
from ..forms import garments_parts_forms
from django.http import HttpResponseRedirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q
from django.urls import reverse
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required

@login_required
def garments_parts_create_view(request):
    if request.user.is_superuser == True:
        form = garments_parts_forms.GarmentsPartsForms()
        if request.method == 'POST':
            form = garments_parts_forms.GarmentsPartsForms(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Garments Parts is Created !!!")
                return HttpResponseRedirect(reverse('garments_parts_index'))
            else:
                print('Form Invalid')
        context = {'form':form}
        return render(request, 'ie_app/garments_parts/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def garments_parts_index(request):
    if request.user.is_superuser == True:
        garments_parts_lists = garments_parts_models.GarmentsParts.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(garments_parts_lists, 100)
        try:
            garments_parts_lists = paginator.page(page)
        except PageNotAnInteger:
            garments_parts_lists = paginator.page(1)
        except EmptyPage:
            garments_parts_lists = paginator.page(paginator.num_pages)

        context = {
            'garments_parts_lists': garments_parts_lists
        }

        return render(request, 'ie_app/garments_parts/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def garments_parts_update_view(request, pk):
    if request.user.is_superuser == True:
        group_object = garments_parts_models.GarmentsParts.objects.get(id=pk)
        form = garments_parts_forms.GarmentsPartsForms(instance=group_object)
        if request.method == 'POST':
            form = garments_parts_forms.GarmentsPartsForms(request.POST, instance=group_object)
            if form.is_valid():
                form.save()
                messages.success(request, "Garments Parts Updated Successfully !!!")
                return HttpResponseRedirect(reverse('garments_parts_index'))
            else:
                print("Form Invalid!!")

        context = {"form":form}
        return render(request, 'ie_app/garments_parts/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def garments_parts_delete(request, pk):
    if request.user.is_superuser == True:
        try:
            selected_parts = get_object_or_404(garments_parts_models.GarmentsParts, id=pk)
            selected_parts.delete()
            messages.success(request, "Parts Deleted Successfully !!!")
            return redirect('garments_parts_index')
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect('garments_parts_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def garments_parts_search(request):
    search_id = request.GET.get('garments_parts')
    if search_id == None:
        messages.warning(request, "Please Enter Related Value to Search")
        return redirect("garments_parts_index")
    else:
        garments_parts = garments_parts_models.GarmentsParts.objects.filter(garments_parts__icontains=search_id)
        context = {'garments_parts': garments_parts}

    return render(request, 'ie_app/garments_parts/search.html', context)
