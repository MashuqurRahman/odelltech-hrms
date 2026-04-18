from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from hr_app.models import working_place_models
from ..forms import line_forms
from ..models import line_models,ie_organization_models,floor_models
@login_required
def load_work_place(request):
    obj_id = request.GET.get('branch')
    branch_id=ie_organization_models.ProductionUnits.objects.get(id=obj_id)
    work_place = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.branch.id)
    return render(request, 'hr_app/employee/work_place.html', {'work_place': work_place})
@login_required
def line_index_view(request):
    if request.user.is_superuser == True or request.user.ie_support_user == True:
        line_obj = line_models.Lines.objects.all().order_by('category','-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(line_obj, 20)
        try:
            line_obj = paginator.page(page)
        except PageNotAnInteger:
            line_obj = paginator.page(1)
        except EmptyPage:
            line_obj = paginator.page(paginator.num_pages)
        
        context = {
            'line_obj': line_obj
        }
        return render(request, 'ie_app/line/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
@login_required
def line_create_view(request):
    if request.user.is_superuser == True or request.user.ie_support_user == True:
        if request.method == "POST":
            form = line_forms.lineForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Line Created Successfully!!!")
                return redirect("line_index")
            else:
                print(form.errors)
        else:
            form = line_forms.lineForm()
            form.fields['floor'].queryset = floor_models.Floor.objects.none()
        context = {
            'form': form
        }
        return render(request, 'ie_app/line/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
@login_required
def line_update_view(request, pk):
    if request.user.is_superuser == True or request.user.ie_support_user == True:
        get_obj = line_models.Lines.objects.get(id=pk)
        form = line_forms.lineForm(instance=get_obj)
        form.fields['hr_line'].queryset=working_place_models.WorkingPlace.objects.filter(branch__id=get_obj.production_unit.branch.id)
        if request.method == "POST":
            form = line_forms.lineForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Line Update Successfully!!!")
                return redirect("line_index")
            else:
                print(form.errors)
        
        context = {
            'form': form
        }
        return render(request, 'ie_app/line/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
@login_required
def line_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(line_models.Lines, id=pk)
        get_obj.delete()
        messages.success(request, "Line Deleted Successfully!!!")
        return redirect("line_index")
    except:
        messages.error(request, "Delete is not possible.")
        return redirect("line_index")
    
@login_required
def line_search_view(request):
    search_word = request.GET.get('line_id')
    line_obj = (
        line_models.Lines.objects.filter(production_unit__branch__name_en__icontains=search_word)|
        line_models.Lines.objects.filter(floor__name__icontains=search_word)|
        line_models.Lines.objects.filter(line__icontains=search_word)|
        line_models.Lines.objects.filter(category__icontains=search_word).order_by('category','-id')
    )
    return render(request, 'ie_app/line/search.html', {'line_obj': line_obj})

