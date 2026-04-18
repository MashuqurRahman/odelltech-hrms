from django.shortcuts import redirect, render, get_object_or_404
from django.core.paginator import Page, PageNotAnInteger, Paginator, EmptyPage
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import date, timedelta
from odelltech_app.models import development_planning_models
from odelltech_app.forms import development_planning_forms,settings_forms


def submodule_create(request):
    if request.method == "POST":
        form = settings_forms.SubModuleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("submodule_list")
    else:
        form = settings_forms.SubModuleForm()
    return render(request, "odelltech_app/setting/sub_module/create.html", {"form": form})

# READ (LIST)
def submodule_list(request):
    submodules = development_planning_models.SubModule.objects.all().order_by('module')
    return render(request, "odelltech_app/setting/sub_module/index.html", {"submodules": submodules})

# READ (DETAIL)
def submodule_detail(request, pk):
    submodule = get_object_or_404(development_planning_models.SubModule, pk=pk)
    return render(request, "submodule_detail.html", {"submodule": submodule})

# UPDATE
def submodule_update(request, pk):
    submodule = get_object_or_404(development_planning_models.SubModule, pk=pk)
    if request.method == "POST":
        form = settings_forms.SubModuleForm(request.POST, instance=submodule)
        if form.is_valid():
            form.save()
            return redirect("submodule_list")
    else:
        form = settings_forms.SubModuleForm(instance=submodule)
    return render(request, "odelltech_app/setting/sub_module/update.html", {"form": form})

# DELETE
def submodule_delete(request, pk):
    submodule = get_object_or_404(development_planning_models.SubModule, pk=pk)
    submodule.delete()
    messages.success(request,"Success !! Item is deleted.")
    return redirect("submodule_list")
    
