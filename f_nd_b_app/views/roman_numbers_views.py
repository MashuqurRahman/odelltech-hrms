from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import files_models,f_nb_b_teams_models,roman_numbers_models
from ..forms import f_nb_b_teams_forms,roman_numbers_froms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
# from ..views import global_function
from permission_app.views.permission_function import has_permissions
from hr_app.models import department_models
from accounts_app.models import organization_models,f_nd_b_user_models
from datetime import datetime 
from merchant_app.models import budget_models

@login_required
def roman_number_create_view(request):
    if request.user.is_superuser == True:
        form = roman_numbers_froms.SuperUserRomanNumberCreateForm()
        if request.method == 'POST':
            form = roman_numbers_froms.SuperUserRomanNumberCreateForm(request.POST)
            # print(form.errors)
            if form.is_valid():
                form = form.save(commit=False)
                form.create_by_user=request.user
                form.save()
                messages.success(request, 'Roman Number is Created Successfully!!!')
                return redirect('roman_numbers_index')
        context = {
            'form': form,
        }
        return render(request, 'f_nd_b_app/roman_number/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def roman_number_index_view(request):
 
    if request.user.is_superuser == True:
        roman_number_list = roman_numbers_models.RomansNumbers.objects.all().order_by('numbers')
        page = request.GET.get('page', 1)
        paginator = Paginator(roman_number_list, 100)
        try:
            roman_number = paginator.page(page)
        except PageNotAnInteger:
            roman_number = paginator.page(1)
        except EmptyPage:
            roman_number = paginator.page(paginator.num_pages)
            
        context = {
            'roman_number_list':roman_number,
            
        }
        return render(request, 'f_nd_b_app/roman_number/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def roman_number_update_view(request, id):
    if request.user.is_superuser == True:
        get_roman_number = roman_numbers_models.RomansNumbers.objects.get(id=id)
        form = roman_numbers_froms.SuperUserRomanNumberCreateForm(instance=get_roman_number)
        if request.method == 'POST':
            form = roman_numbers_froms.SuperUserRomanNumberCreateForm(request.POST, instance=get_roman_number)
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user=request.user
                form.updated_date=datetime.now()
                form.save()
                messages.success(request, 'Roman Number is Updated Successfully!!!')
                return redirect('roman_numbers_index')
            else:
                print(form.errors)
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/roman_number/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def roman_number_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
   
            selected_roman_number = get_object_or_404(roman_numbers_models.RomansNumbers, id = pk)   
            selected_roman_number.delete()
            messages.success(request, 'Roman Number is Deleted Successfully!!!')
            return redirect('roman_numbers_index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('roman_numbers_index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
