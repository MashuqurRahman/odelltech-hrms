from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, Page, EmptyPage, PageNotAnInteger

from django.contrib import messages
from django.db import transaction
from f_nd_b_app.models import advance_payment_receiving_models
from ...forms.export import fdbc_forms
from .. import user_global_function

@login_required
def fdbc_create(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    if request.method == 'POST':
        form = fdbc_forms.FDBCForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('export_fdbc_index')
    else:
        form =fdbc_forms.FDBCForm()
    return render(request, 'commercial_app/export/fdbc_create.html', {'form': form,'user_module_list':user_module_list})

def fdbc_index(request):
    user_module_list = user_global_function.com_user_permission_check(request) 
    
    if request.method == "POST":
        filter_form = fdbc_forms.FDBCIndexFilterForm(request.POST)
        if filter_form.is_valid():
            if filter_form.cleaned_data['fdbc'] is not None:
                fdbcs = advance_payment_receiving_models.FDBC.objects.filter(id=int(filter_form.cleaned_data['fdbc'].id)).order_by('-id')
    else:
        fdbcs = advance_payment_receiving_models.FDBC.objects.all().order_by('-id')
        filter_form = fdbc_forms.FDBCIndexFilterForm()

            

    page = request.GET.get('page', 1)
    paginator = Paginator(fdbcs, 40)
    try:
        fdbcs = paginator.page(page)
    except PageNotAnInteger:
        fdbcs = paginator.page(1)
    except EmptyPage:
        fdbcs = paginator.page(paginator.num_pages)
    return render(request, 'commercial_app/export/fdbc_index.html', {'fdbcs': fdbcs,'user_module_list':user_module_list,'filter_form': filter_form})

def fdbc_update(request, pk):
    user_module_list = user_global_function.com_user_permission_check(request)
    fdbc_obj = get_object_or_404(advance_payment_receiving_models.FDBC, pk=pk)
    if request.method == 'POST':
        form = fdbc_forms.FDBCForm(request.POST, instance=fdbc_obj)
        if form.is_valid():
            form.save()
            return redirect('export_fdbc_index')
    else:
        form = fdbc_forms.FDBCForm(instance=fdbc_obj)
    return render(request, 'commercial_app/export/fdbc_create.html', {'form': form,'user_module_list':user_module_list})

def fdbc_delete(request, pk):
    fdbc_obj = get_object_or_404(advance_payment_receiving_models.FDBC, pk=pk)
    
    fdbc_obj.delete()
    return redirect('export_fdbc_index')
    
