from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import registered_department_models
from merchant_app.forms import merchant_department_forms
from django.contrib import messages
from datetime import date
from mother_organization_app.models import branch_models, sister_organization_models
from django.http import HttpResponseRedirect
from django.urls import reverse

@login_required

def department_index_view(request):
    
    if request.user.is_superuser == True:
        department_reg_list = registered_department_models.MerchantDepartments.objects.all()
        
        context = {
            'department_reg_list': department_reg_list
        }
        
        return render(request, 'merchant_app/settings/department_registration/index.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def department_create_view(request):
    
    if request.user.is_superuser == True:
        form = merchant_department_forms.MerchantDepartmentRegistrationCreateForm()
        
        if request.method == 'POST':
            form = merchant_department_forms.MerchantDepartmentRegistrationCreateForm(request.POST)
            
            if form.is_valid():
                department_regestration = form.save(commit=False)
                department_regestration.create_by_user=request.user
                department_regestration.save()
                messages.success(request, 'Success: Merchant registered department is created!!')
                return redirect('merchant_department_registration_index')
            
            else:
                messages.warning(request, "Warning: Department already exists!!")
                return redirect('merchant_department_registration_index')
        
        context = {
            'form': form
        }
        
        return render(request, 'merchant_app/settings/department_registration/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def department_update_view(request, id):
    
    if request.user.is_superuser == True:
        get_department_reg = registered_department_models.MerchantDepartments.objects.get(id=id)
        form = merchant_department_forms.MerchantDepartmentRegistrationUpdateForm(instance=get_department_reg)
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_department_reg.mother_organization.id)
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_department_reg.sister_organization.id)        
        
        if request.method == 'POST':
            form = merchant_department_forms.MerchantDepartmentRegistrationUpdateForm(request.POST, instance=get_department_reg)
            
            if form.is_valid():
                department_regestration= form.save(commit=False)
                department_regestration.updated_by_user=request.user
                department_regestration.updated_date=date.today()
                department_regestration.save()
                messages.success(request, 'Success:Department registration is Updated!!')
                return redirect('merchant_department_registration_index')
        
        context = {
            'form': form
        }
        
        return render(request, 'merchant_app/settings/department_registration/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required

def department_delete_view(request,id):

    try:
        selected_department = get_object_or_404(registered_department_models.MerchantDepartments, id = id)   
        selected_department.delete()
        messages.success(request, 'Department is deleted!!')
        return redirect('merchant_department_registration_index')
    
    except:
        messages.warning(request, 'Delete is not possible!!')
        return HttpResponseRedirect(reverse('merchant_department_registration_index'))
    
@login_required

def search_department_reg_view(request):
    
    if request.user.is_superuser == True:
        dept_reg= request.GET.get('dept_reg')
        dept_reg_list = registered_department_models.MerchantDepartments.objects.filter(department__name_en__icontains=dept_reg)|registered_department_models.MerchantDepartments.objects.filter(branch__name_en__icontains=dept_reg)|registered_department_models.MerchantDepartments.objects.filter(sister_organization__name_en__icontains=dept_reg)|registered_department_models.MerchantDepartments.objects.filter(mother_organization__name_en__icontains=dept_reg) | registered_department_models.MerchantDepartments.objects.filter(department__name_en__icontains=dept_reg)
        return render(request, 'merchant_app/settings/department_registration/search.html', {'dept_reg_list': dept_reg_list })