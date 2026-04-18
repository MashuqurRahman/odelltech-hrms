from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import tna_models
from merchant_app.forms import tna_forms
from django.contrib import messages
from datetime import date
from django.http import HttpResponseRedirect
from django.urls import reverse

@login_required
def tna_head_index(request):
    if request.user.is_superuser == True:
        tna_heads = tna_models.TnaHeads.objects.all()
        context = {
            'tna_heads': tna_heads
        }
        return render(request,'merchant_app/settings/tna_settings/index.html',context)
    else:
        return render(request, 'merchant_app/permission_denied.html')
  
@login_required
def tna_head_create(request):
    if request.user.is_superuser == True:
        tna_form = tna_forms.TnaHeadCreateForm()
        if request.method=="POST":
            tna_form = tna_forms.TnaHeadCreateForm(request.POST)
            if tna_form.is_valid():
                form = tna_form.save()
            else:
                print("form is invalid")

            messages.success(request, 'Success: Head is Created!!')
            return redirect('tna_head_index')
        else:
            context = {
                'form': tna_form
            }
            return render(request,'merchant_app/settings/tna_settings/head_create.html',context)

  
@login_required
def tna_head_update(request,id):
    if request.user.is_superuser == True:
        instance = tna_models.TnaHeads.objects.get(id=id)
        tna_form = tna_forms.TnaHeadUpdateForm(instance=instance)
        if request.method=="POST":
            tna_form = tna_forms.TnaHeadUpdateForm(request.POST, instance=instance)
            if tna_form.is_valid():
                form = tna_form.save()
            else:
                print("form is invalid")

            messages.success(request, 'Success: Head is Created!!')
            return redirect('tna_head_index')
        else:
            context = {
                'form': tna_form
            }
            return render(request,'merchant_app/settings/tna_settings/head_create.html',context)

  
@login_required
def tna_head_delete(request,id):
    if request.user.is_superuser == True:
        try:
            instance = tna_models.TnaHeads.objects.get(id=id)
            instance.delete()
            messages.success(request, 'Item is Deleted!!')
            return redirect('tna_head_index')
    
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('tna_head_index'))

@login_required
def tna_calculation_index(request):
    if request.user.is_superuser == True:
        tna_calculations = tna_models.TnaCalulations.objects.all()
        context = {
            'tna_calculations': tna_calculations
        }
        return render(request,'merchant_app/settings/tna_settings/calculation_index.html',context)
    else:
        return render(request, 'merchant_app/permission_denied.html')
  

  
@login_required
def tna_calculation_create_update(request,id = None):
    if request.user.is_superuser == True:
        try:
            instance = tna_models.TnaCalulations.objects.get(id=id)
        except:
            instance=None
        tna_form = tna_forms.TnaCalculationCreateUpdateForm(instance=instance)
        

        if request.method=="POST":
            tna_form = tna_forms.TnaCalculationCreateUpdateForm(request.POST, instance=instance)
            if tna_form.is_valid():
                form = tna_form.save()
            else:
                print("form is invalid")

            messages.success(request, 'Success: Head is Created!!')
            return redirect('tna_calculation_index')
        else:
            context = {
                'form': tna_form
            }
            return render(request,'merchant_app/settings/tna_settings/calculation_create update.html',context)

@login_required
def tna_calculation_delete(request,id):
    if request.user.is_superuser == True:
        try:
            instance = tna_models.TnaCalulations.objects.get(id=id)
            instance.delete()
            messages.success(request, 'Item is Deleted!!')
            return redirect('tna_calculation_index')
    
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('tna_calculation_index'))