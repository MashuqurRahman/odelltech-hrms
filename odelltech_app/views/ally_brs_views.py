# views.py
from django.shortcuts import render, get_object_or_404, redirect
from odelltech_app.models.ally_brs_models import AllyBRS
from odelltech_app.forms.ally_brs_forms import AllyBRSForm
from odelltech_app.models import development_planning_models

# CREATE
def brs_create(request):
    if request.method == "POST":
        form = AllyBRSForm(request.POST)
        form.fields['sub_module'].queryset = development_planning_models.SubModule.objects.all()

        if form.is_valid():
            brs = form.save(commit=False)
            brs.created_by = request.user  
            brs.save()
            return redirect("brs_list")
    else:
        form = AllyBRSForm()
        form.fields['sub_module'].queryset = development_planning_models.SubModule.objects.none()

    return render(request, "odelltech_app/ally_brs/create_update.html", {"form": form})

# LIST
def brs_list(request):
    brs_list = AllyBRS.objects.select_related("module", "sub_module", "created_by", "updated_by").all()
    return render(request, "odelltech_app/ally_brs/index.html", {"brs_list": brs_list})

# DETAIL
def brs_detail(request, pk):
    brs = get_object_or_404(AllyBRS, pk=pk)
    return render(request, "brs_detail.html", {"brs": brs})

# UPDATE
def brs_update(request, pk):
    brs = get_object_or_404(AllyBRS, pk=pk)
    if request.method == "POST":
        form = AllyBRSForm(request.POST, instance=brs)
        form.fields['sub_module'].queryset = development_planning_models.SubModule.objects.all()

        if form.is_valid():
            brs = form.save(commit=False)
            brs.updated_by = request.user   # ✅ set updated_by
            brs.save()
            return redirect("brs_list")
    else:
        form = AllyBRSForm(instance=brs)
        form.fields['sub_module'].queryset = development_planning_models.SubModule.objects.none()

    return render(request, "odelltech_app/ally_brs/create_update.html", {"form": form})

# DELETE
def brs_delete(request, pk):
    brs = get_object_or_404(AllyBRS, pk=pk)
    brs.delete()
    return redirect("brs_list")
    
