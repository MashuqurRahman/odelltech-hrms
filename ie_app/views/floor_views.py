from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from ..forms import floor_forms
from ..models import floor_models

@login_required
def floor_index_view(request):
    if request.user.is_superuser == True or request.user.ie_support_user == True:
        floor_obj = floor_models.Floor.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(floor_obj, 20)
        try:
            floor_obj = paginator.page(page)
        except PageNotAnInteger:
            floor_obj = paginator.page(1)
        except EmptyPage:
            floor_obj = paginator.page(paginator.num_pages)
        
        context = {
            'floor_obj': floor_obj
        }
        return render(request, 'ie_app/floor/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def floor_create_view(request):
    if request.user.is_superuser == True or request.user.ie_support_user == True:
        if request.method == "POST":
            form = floor_forms.floorForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Floor Created Successfully!!!")
                return redirect("floor_index")
            else:
                print(form.errors)
        else:
            form = floor_forms.floorForm()
        
        context = {
            'form': form
        }
        return render(request, 'ie_app/floor/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
@login_required
def floor_update_view(request, pk):
    if request.user.is_superuser == True or request.user.ie_support_user == True:
        get_obj = floor_models.Floor.objects.get(id=pk)
        form = floor_forms.floorForm(instance=get_obj)
        if request.method == "POST":
            form = floor_forms.floorForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Floor Update Successfully!!!")
                return redirect("floor_index")
            else:
                print(form.errors)
        
        context = {
            'form': form
        }
        return render(request, 'ie_app/floor/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
@login_required
def floor_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(floor_models.Floor, id=pk)
        get_obj.delete()
        messages.success(request, "Floor Deleted Successfully!!!")
        return redirect("floor_index")
    except:
        messages.error(request, "Delete is not possible.")
        return redirect("floor_index")
    
@login_required
def floor_search_view(request):
    search_word = request.GET.get('floor_id')
    print("search", search_word)
    floor_obj = (
        floor_models.Floor.objects.filter(production_unit__branch__name_en__icontains=search_word)|
        floor_models.Floor.objects.filter(name__icontains=search_word)
    )
    print("floor", floor_obj)
    return render(request, 'ie_app/floor/search.html', {'floor_obj': floor_obj})