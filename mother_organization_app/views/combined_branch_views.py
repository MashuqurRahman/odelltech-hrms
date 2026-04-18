from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import PageNotAnInteger, EmptyPage, Paginator

from ..models import combined_branch_models
from ..forms import combined_branch_forms
from ie_app.views import global_functions

@login_required
def combined_branch_index_view(request):
    if request.user.is_superuser:
        obj_list = combined_branch_models.CombinedBranches.objects.all().order_by('-id')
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
        return render(request, 'hr_app/combined_branch/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

def combined_branch_create_view(request):
    if request.user.is_superuser:
        if request.method == "POST":
            form = combined_branch_forms.CombinedBranchForm(request.POST)
            if form.is_valid():
                try:
                    form.save()
                    messages.success(request, "Combined Branch Created Successfully!!!")
                    return redirect("combined_branch_index")
                except Exception as e:      
                    global_functions.add_validation_errors_to_form(form, e)
            else:
                messages.error(request, "Invalid form")
                return redirect("combined_branch_index")
        else:
            form = combined_branch_forms.CombinedBranchForm()
        context = {
            'form': form
        }
        return render(request, 'hr_app/combined_branch/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def combined_branch_update_view(request, pk):
    if request.user.is_superuser:
        get_obj = combined_branch_models.CombinedBranches.objects.get(id=pk)
        form = combined_branch_forms.CombinedBranchForm(instance=get_obj)
        if request.method == "POST":
            form = combined_branch_forms.CombinedBranchForm(request.POST, instance=get_obj)
            if form.is_valid():
                try:
                    form.save()
                    messages.success(request, "Combined Branch Updated Successfully!!!")
                    return redirect("combined_branch_index")
                except Exception as e:      
                    global_functions.add_validation_errors_to_form(form, e)
            else:
                messages.error(request, "Invalid form")
                return redirect("combined_branch_index")
        context = {
            'form': form
        }
        return render(request, 'hr_app/combined_branch/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def combined_branch_delete_view(request, pk):
    if request.user.is_superuser:
        try:
            get_obj = get_object_or_404(combined_branch_models.CombinedBranches, id=pk)
            get_obj.delete()
            messages.success(request, "Combined Branch Deleted Successfully!!!")
            return redirect("combined_branch_index")
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect("combined_branch_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')