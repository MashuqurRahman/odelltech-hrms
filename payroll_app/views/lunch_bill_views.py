from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import lunch_bill_models
from ..forms import lunch_bill_forms
from hr_app.forms import global_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from permission_app.views.permission_function import has_permissions


@login_required
def lunch_bill_create_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = lunch_bill_forms.BranchAdminCreaetLunchBillForms()
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = lunch_bill_forms.BranchAdminCreaetLunchBillForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Create!!')
                    return redirect('lunch-bill-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/lunch_bill/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = lunch_bill_forms.SisterAdminCreaetLunchBillForms()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = lunch_bill_forms.SisterAdminCreaetLunchBillForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Create!!')
                    return redirect('lunch-bill-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/lunch_bill/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = lunch_bill_forms.MotherAdminCreateLunchBillForms()
            notification=global_function.notifications(request)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = lunch_bill_forms.MotherAdminCreateLunchBillForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Create!!')
                    return redirect('lunch-bill-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/lunch_bill/create.html', context)

        if request.user.is_superuser == True:
            form = lunch_bill_forms.SuperUserCreateLunchBillForm()
            if request.method == 'POST':
                form = lunch_bill_forms.SuperUserCreateLunchBillForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Create!!')
                    return redirect('lunch-bill-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/lunch_bill/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

 
    


@login_required
def lunch_bill_index_view(request):

    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            lunch_bill_list = lunch_bill_models.LunchBills.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(lunch_bill_list, 100)
            try:
                lunch_bill_list = paginator.page(page)
            except PageNotAnInteger:
                lunch_bill_list = paginator.page(1)
            except EmptyPage:
                lunch_bill_list = paginator.page(paginator.num_pages)
            context = {
                'lunch_bill_list':lunch_bill_list,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'payroll/lunch_bill/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    lunch_bill_list = lunch_bill_models.LunchBills.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    context = {
                        'lunch_bill_list':lunch_bill_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'payroll/lunch_bill/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                lunch_bill_list = lunch_bill_models.LunchBills.objects.filter(sister_organization=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator(lunch_bill_list, 100)
                try:
                    lunch_bill_list = paginator.page(page)
                except PageNotAnInteger:
                    lunch_bill_list = paginator.page(1)
                except EmptyPage:
                    lunch_bill_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'lunch_bill_list':lunch_bill_list,
                'notification':notification,
            }
            return render(request,'payroll/lunch_bill/index.html',context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    lunch_bill_list = lunch_bill_models.LunchBills.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    context = {
                        'lunch_bill_list':lunch_bill_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'payroll/lunch_bill/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                lunch_bill_list = lunch_bill_models.LunchBills.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator(lunch_bill_list, 100)
                try:
                    lunch_bill_list = paginator.page(page)
                except PageNotAnInteger:
                    lunch_bill_list = paginator.page(1)
                except EmptyPage:
                    lunch_bill_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'lunch_bill_list':lunch_bill_list,
                'notification':notification,
            }
            return render(request,'payroll/lunch_bill/index.html',context)



        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    lunch_bill_list= lunch_bill_models.LunchBills.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    
                    context = {
                        'lunch_bill_list':lunch_bill_list,
                        'form': form
                    }
                    return render(request,'payroll/lunch_bill/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                lunch_bill_list = lunch_bill_models.LunchBills.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(lunch_bill_list, 100)
                try:
                    lunch_bill_list = paginator.page(page)
                except PageNotAnInteger:
                    lunch_bill_list = paginator.page(1)
                except EmptyPage:
                    lunch_bill_list = paginator.page(paginator.num_pages)
                
            context = {
                'form': form,
                'lunch_bill_list':lunch_bill_list,
                
            }
            return render(request,'payroll/lunch_bill/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def lunch_bill_update_view(request, id):
    
    user_permission_list = has_permissions(request)
    if 'department_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_lunch_bill = lunch_bill_models.LunchBills.objects.get(id=id)
            form = lunch_bill_forms.SuperUserUpdateLunchBillForm(instance=get_lunch_bill)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_lunch_bill.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_lunch_bill.sister_organization.id)
            if request.method == 'POST':
                form = lunch_bill_forms.SuperUserUpdateLunchBillForm(request.POST, instance=get_lunch_bill)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Update!!')
                    return redirect('lunch-bill-index')
            context = {
                'form': form
            }
            return render(request, 'payroll/lunch_bill/update.html', context)

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_lunch_bill = lunch_bill_models.LunchBills.objects.get(id=id)
            notification=global_function.notifications(request)
            form = lunch_bill_forms.BranchAdminCreaetLunchBillForms(instance=get_lunch_bill)
            if request.method == 'POST':
                form = lunch_bill_forms.BranchAdminCreaetLunchBillForms(request.POST, instance=get_lunch_bill)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Update!!')
                    return redirect('lunch-bill-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'payroll/lunch_bill/update.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            get_lunch_bill = lunch_bill_models.LunchBills.objects.get(id=id)
            notification=global_function.notifications(request)
            form = lunch_bill_forms.SisterAdminCreaetLunchBillForms(instance=get_lunch_bill)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = lunch_bill_forms.SisterAdminCreaetLunchBillForms(request.POST, instance=get_lunch_bill)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Update!!')
                    return redirect('lunch-bill-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'payroll/lunch_bill/update.html', context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            get_lunch_bill = lunch_bill_models.LunchBills.objects.get(id=id)
            notification=global_function.notifications(request)
            form = lunch_bill_forms.MotherAdminUpdateLunchBillForms(instance=get_lunch_bill)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_lunch_bill.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = lunch_bill_forms.MotherAdminUpdateLunchBillForms(request.POST, instance=get_lunch_bill)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Update!!')
                    return redirect('lunch-bill-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'payroll/lunch_bill/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def lunch_bill_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_lunch_bill = get_object_or_404(lunch_bill_models.LunchBills, id = pk)   
            selected_lunch_bill.delete()
            messages.success(request, 'Lunch Bill Deleted is')
            return redirect('lunch-bill-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('lunch-bill-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

