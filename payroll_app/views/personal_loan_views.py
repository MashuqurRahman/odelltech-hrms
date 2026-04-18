from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import lunch_bill_models,personal_loan_models
from ..forms import personal_loan_forms,personal_loan_forms
from hr_app.forms import global_forms,employee_forms
from hr_app.models import employee_models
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
def personal_loan_create_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            branch_id=request.user.branch_id
            form = personal_loan_forms.BranchAdminCreaetPersonalLoanForms()
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = personal_loan_forms.BranchAdminCreaetPersonalLoanForms(request.POST)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Create!!')
                    return redirect('personal-loan-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/personal_loan/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = personal_loan_forms.SisterAdminCreaetPersonalLoanForms()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = personal_loan_forms.SisterAdminCreaetPersonalLoanForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Create!!')
                    return redirect('personal-loan-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/personal_loan/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = personal_loan_forms.MotherAdminCreatePersonalLoanForms()
            notification=global_function.notifications(request)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = personal_loan_forms.MotherAdminCreatePersonalLoanForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Create!!')
                    return redirect('personal-loan-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/personal_loan/create.html', context)

        if request.user.is_superuser == True:
            form = personal_loan_forms.SuperUserCreatePersonalLoanForm()
            if request.method == 'POST':
                form = personal_loan_forms.SuperUserCreatePersonalLoanForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Lunch Bill Create!!')
                    return redirect('personal-loan-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/personal_loan/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

 
    


@login_required
def personal_loan_index_view(request):

    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            personal_loan_list = personal_loan_models.PersonalLoans.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(personal_loan_list, 100)
            try:
                personal_loan_list = paginator.page(page)
            except PageNotAnInteger:
                personal_loan_list = paginator.page(1)
            except EmptyPage:
                personal_loan_list = paginator.page(paginator.num_pages)
            context = {
                'personal_loan_list':personal_loan_list,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'payroll/personal_loan/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    personal_loan_list = personal_loan_models.PersonalLoans.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    context = {
                        'personal_loan_list':personal_loan_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'payroll/personal_loan/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                personal_loan_list = personal_loan_models.PersonalLoans.objects.filter(sister_organization=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator(personal_loan_list, 100)
                try:
                    personal_loan_list = paginator.page(page)
                except PageNotAnInteger:
                    personal_loan_list = paginator.page(1)
                except EmptyPage:
                    personal_loan_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'personal_loan_list':personal_loan_list,
                'notification':notification,
            }
            return render(request,'payroll/personal_loan/index.html',context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    personal_loan_list = personal_loan_models.PersonalLoans.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    context = {
                        'personal_loan_list':personal_loan_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'payroll/personal_loan/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                personal_loan_list = personal_loan_models.PersonalLoans.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator(personal_loan_list, 100)
                try:
                    personal_loan_list = paginator.page(page)
                except PageNotAnInteger:
                    personal_loan_list = paginator.page(1)
                except EmptyPage:
                    personal_loan_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'personal_loan_list':personal_loan_list,
                'notification':notification,
            }
            return render(request,'payroll/personal_loan/index.html',context)



        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    personal_loan_list = personal_loan_models.PersonalLoans.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'personal_loan_list':personal_loan_list,
                        'form': form
                    }
                    return render(request,'payroll/personal_loan/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                personal_loan_list = personal_loan_models.PersonalLoans.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(personal_loan_list, 100)
                try:
                    personal_loan_list = paginator.page(page)
                except PageNotAnInteger:
                    personal_loan_list = paginator.page(1)
                except EmptyPage:
                    personal_loan_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'personal_loan_list':personal_loan_list,
            }
            return render(request,'payroll/personal_loan/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def persoanl_loan_update_view(request, id):
    
    user_permission_list = has_permissions(request)
    if 'department_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_personal_loan = personal_loan_models.PersonalLoans.objects.get(id=id)
            form = personal_loan_forms.SuperUserUpdatePersonalLoanForm(instance=get_personal_loan)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_personal_loan.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_personal_loan.sister_organization.id)
            if request.method == 'POST':
                form = personal_loan_forms.SuperUserUpdatePersonalLoanForm(request.POST, instance=get_personal_loan)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Personal Loan Update!!')
                    return redirect('personal-loan-index')
            context = {
                'form': form
            }
            return render(request, 'payroll/personal_loan/update.html', context)

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_personal_loan = personal_loan_models.PersonalLoans.objects.get(id=id)
            notification=global_function.notifications(request)
            branch_id=request.user.branch_id
            form = personal_loan_forms.BranchAdminCreaetPersonalLoanForms(instance=get_personal_loan)
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            if request.method == 'POST':
                form = personal_loan_forms.BranchAdminCreaetPersonalLoanForms(request.POST, instance=get_personal_loan)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Personal Loan Update!!')
                    return redirect('personal-loan-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'payroll/personal_loan/update.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            get_personal_loan = personal_loan_models.PersonalLoans.objects.get(id=id)
            notification=global_function.notifications(request)
            form = personal_loan_forms.SisterAdminupdatePersonalLoanForms(instance=get_personal_loan)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = personal_loan_forms.SisterAdminupdatePersonalLoanForms(request.POST, instance=get_personal_loan)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Personal Loan Update!!')
                    return redirect('personal-loan-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'payroll/personal_loan/update.html', context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            get_personal_loan = personal_loan_models.PersonalLoans.objects.get(id=id)
            notification=global_function.notifications(request)
            form = personal_loan_forms.MotherAdminUpdatePersonalLoanForms(instance=get_personal_loan)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_personal_loan.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = personal_loan_forms.MotherAdminUpdatePersonalLoanForms(request.POST, instance=get_personal_loan)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Personal Loan Update!!')
                    return redirect('personal-loan-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'payroll/personal_loan/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def personal_loan_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_personal_loan = get_object_or_404(personal_loan_models.PersonalLoans, id = pk)   
            selected_personal_loan.delete()
            messages.success(request, 'Personal Loan Deleted is')
            return redirect('personal-loan-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('personal-loan-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})




@login_required
def personal_loan_installment_create_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch':
            branch_id=request.user.branch_id
            personal_loan_formset = personal_loan_forms.PersonalLoanInstallmentFormset(queryset=personal_loan_models.PersonalLoanInstallment.objects.none(),prefix='biometric')
            form=personal_loan_forms.BranchAdminCreaetPersonalLoanInstallmentForms()
            form.fields['employee'].queryset = personal_loan_models.PersonalLoans.objects.filter(branch__id=branch_id)
            notification=global_function.notifications(request)
            if request.method == 'POST':
                personal_loan_formset = personal_loan_forms.PersonalLoanInstallmentFormset(request.POST,prefix='biometric')
                form=personal_loan_forms.BranchAdminCreaetPersonalLoanInstallmentForms(request.POST)
                if form.is_valid() and personal_loan_formset.is_valid():
                    # form = form.save(commit=False)
                    employee=form.cleaned_data['employee']
                    for form in personal_loan_formset:
                        personal_loan = form.save(commit=False)
                        if employee is not None:
                            personal_loan.employee = employee
                            personal_loan.save()
                        else:
                            continue
                    personal_loan_formset= personal_loan_forms.PersonalLoanInstallmentFormset(queryset=personal_loan_models.PersonalLoanInstallment.objects.none(),prefix='biometric')
                    messages.success(request, 'Success: Personal Loan Create!!')
                    return redirect('installment-index')
            context = {
                'form': form,
                'personal_loan_formset':personal_loan_formset,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/personal_loan/installment_create.html', context)
        elif request.user.user_type == 'Sister_Organization_admin':
            sister_organization__id = request.user.sister_organization.id
            personal_loan_formset = personal_loan_forms.PersonalLoanInstallmentFormset(queryset=personal_loan_models.PersonalLoanInstallment.objects.none(),prefix='biometric')
            form=personal_loan_forms.BranchAdminCreaetPersonalLoanInstallmentForms()
            form.fields['employee'].queryset = personal_loan_models.PersonalLoans.objects.filter(sister_organization__id = request.user.sister_organization.id)
            notification=global_function.notifications(request)
            if request.method == 'POST':
                personal_loan_formset = personal_loan_forms.PersonalLoanInstallmentFormset(request.POST,prefix='biometric')
                form=personal_loan_forms.BranchAdminCreaetPersonalLoanInstallmentForms(request.POST)
                if form.is_valid() and personal_loan_formset.is_valid():
                    # form = form.save(commit=False)
                    employee=form.cleaned_data['employee']
                    for form in personal_loan_formset:
                        personal_loan = form.save(commit=False)
                        if employee is not None:
                            personal_loan.employee = employee
                            personal_loan.save()
                        else:
                            continue
                    personal_loan_formset= personal_loan_forms.PersonalLoanInstallmentFormset(queryset=personal_loan_models.PersonalLoanInstallment.objects.none(),prefix='biometric')
                    messages.success(request, 'Success: Personal Loan Create!!')
                    return redirect('installment-index')
            context = {
                'form': form,
                'personal_loan_formset':personal_loan_formset,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/personal_loan/installment_create.html', context)
        elif request.user.user_type == 'Mother_Organization_admin':
            personal_loan_formset = personal_loan_forms.PersonalLoanInstallmentFormset(queryset=personal_loan_models.PersonalLoanInstallment.objects.none(),prefix='biometric')
            form=personal_loan_forms.BranchAdminCreaetPersonalLoanInstallmentForms()
            form.fields['employee'].queryset = personal_loan_models.PersonalLoans.objects.filter(mother_organization__id = request.user.mother_organization.id)
            notification=global_function.notifications(request)
            if request.method == 'POST':
                personal_loan_formset = personal_loan_forms.PersonalLoanInstallmentFormset(request.POST,prefix='biometric')
                form=personal_loan_forms.BranchAdminCreaetPersonalLoanInstallmentForms(request.POST)
                if form.is_valid() and personal_loan_formset.is_valid():
                    employee=form.cleaned_data['employee']
                    for form in personal_loan_formset:
                        personal_loan = form.save(commit=False)
                        if employee is not None:
                            personal_loan.employee = employee
                            personal_loan.save()
                        else:
                            continue
                    personal_loan_formset= personal_loan_forms.PersonalLoanInstallmentFormset(queryset=personal_loan_models.PersonalLoanInstallment.objects.none(),prefix='biometric')
                    messages.success(request, 'Success: Personal Loan Create!!')
                    return redirect('installment-index')
            context = {
                'form': form,
                'personal_loan_formset':personal_loan_formset,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/personal_loan/installment_create.html', context)
        elif request.user.is_superuser == True:
            personal_loan_formset = personal_loan_forms.PersonalLoanInstallmentFormset(queryset=personal_loan_models.PersonalLoanInstallment.objects.none(),prefix='biometric')
            form=personal_loan_forms.BranchAdminCreaetPersonalLoanInstallmentForms()
            form.fields['employee'].queryset = personal_loan_models.PersonalLoans.objects.all()
            notification=global_function.notifications(request)
            if request.method == 'POST':
                personal_loan_formset = personal_loan_forms.PersonalLoanInstallmentFormset(request.POST,prefix='biometric')
                form=personal_loan_forms.BranchAdminCreaetPersonalLoanInstallmentForms(request.POST)
                if form.is_valid() and personal_loan_formset.is_valid():
                    # form = form.save(commit=False)
                    employee=form.cleaned_data['employee']
                    for form in personal_loan_formset:
                        personal_loan = form.save(commit=False)
                        if employee is not None:
                            personal_loan.employee = employee
                            personal_loan.save()
                        else:
                            continue
                    personal_loan_formset= personal_loan_forms.PersonalLoanInstallmentFormset(queryset=personal_loan_models.PersonalLoanInstallment.objects.none(),prefix='biometric')
                    messages.success(request, 'Success: Personal Loan Create!!')
                    return redirect('installment-index')
            context = {
                'form': form,
                'personal_loan_formset':personal_loan_formset,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/personal_loan/installment_create.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

 
    
@login_required
def personal_loan_installment_index_view(request):
    
    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            personal_loan_list = personal_loan_models.PersonalLoanInstallment.objects.filter(employee__branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(personal_loan_list, 100)
            try:
                personal_loan_list = paginator.page(page)
            except PageNotAnInteger:
                personal_loan_list = paginator.page(1)
            except EmptyPage:
                personal_loan_list = paginator.page(paginator.num_pages)
            context = {
                'personal_loan_list':personal_loan_list,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'payroll/personal_loan/installment.html',context)
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)

            if request.method == 'POST':
                form = employee_forms.SisterAdminSearchEmployeeForms(request.POST)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization.id)
                    personal_loan_list = personal_loan_models.PersonalLoanInstallment.objects.filter(employee__branch__id=branch_id.id)
                    context = {
                    'personal_loan_list':personal_loan_list,
                    'notification':notification,
                    'user_permission_list':user_permission_list,
                    'form':form
                }
                    return render(request,'payroll/personal_loan/installment.html',context)
            else:
                form = employee_forms.SisterAdminSearchEmployeeForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization.id)
                personal_loan_list = personal_loan_models.PersonalLoanInstallment.objects.filter(employee__sister_organization__id=request.user.sister_organization.id)
                page = request.GET.get('page', 1)
                paginator = Paginator(personal_loan_list, 100)
                try:
                    personal_loan_list = paginator.page(page)
                except PageNotAnInteger:
                    personal_loan_list = paginator.page(1)
                except EmptyPage:
                    personal_loan_list = paginator.page(paginator.num_pages)
                context = {
                    'personal_loan_list':personal_loan_list,
                    'notification':notification,
                    'user_permission_list':user_permission_list,
                    'form':form
                }
                return render(request,'payroll/personal_loan/installment.html',context)
        elif request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = employee_forms.MotherAdminSearchEmployeeForms(request.POST)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization.id)
                    personal_loan_list = personal_loan_models.PersonalLoanInstallment.objects.filter(employee__branch__id=branch_id.id)
                    context = {
                    'personal_loan_list':personal_loan_list,
                    'notification':notification,
                    'user_permission_list':user_permission_list,
                    'form':form
                }
                    return render(request,'payroll/personal_loan/installment.html',context)
            else:
                form = employee_forms.MotherAdminSearchEmployeeForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization.id)
                personal_loan_list = personal_loan_models.PersonalLoanInstallment.objects.filter(employee__mother_organization__id=request.user.mother_organization.id)
                page = request.GET.get('page', 1)
                paginator = Paginator(personal_loan_list, 100)
                try:
                    personal_loan_list = paginator.page(page)
                except PageNotAnInteger:
                    personal_loan_list = paginator.page(1)
                except EmptyPage:
                    personal_loan_list = paginator.page(paginator.num_pages)
                context = {
                    'personal_loan_list':personal_loan_list,
                    'notification':notification,
                    'user_permission_list':user_permission_list,
                    'form':form
                }
                return render(request,'payroll/personal_loan/installment.html',context)
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = employee_forms.SuperAdminSearchEmployeeForms(request.POST)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    form.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
                    personal_loan_list = personal_loan_models.PersonalLoanInstallment.objects.filter(employee__branch__id=branch_id.id)
                    context = {
                    'personal_loan_list':personal_loan_list,
                    'notification':notification,
                    'user_permission_list':user_permission_list,
                    'form':form
                }
                    return render(request,'payroll/personal_loan/installment.html',context)
            else:
                form = employee_forms.SuperAdminSearchEmployeeForms()
                form.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
                personal_loan_list = personal_loan_models.PersonalLoanInstallment.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(personal_loan_list, 100)
                try:
                    personal_loan_list = paginator.page(page)
                except PageNotAnInteger:
                    personal_loan_list = paginator.page(1)
                except EmptyPage:
                    personal_loan_list = paginator.page(paginator.num_pages)
                context = {
                    'personal_loan_list':personal_loan_list,
                    'notification':notification,
                    'user_permission_list':user_permission_list,
                    'form':form
                }
                return render(request,'payroll/personal_loan/installment.html',context)

@login_required
def persoanl_loan_installment_update_view(request, id):
    
    user_permission_list = has_permissions(request)
    if 'department_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_personal_loan = personal_loan_models.PersonalLoanInstallment.objects.get(id=id)
            notification=global_function.notifications(request)
            branch_id=request.user.branch_id
            form = personal_loan_forms.BranchAdminUpdatePersonalLoanInstallmentForms(instance=get_personal_loan)
            if request.method == 'POST':
                form = personal_loan_forms.BranchAdminUpdatePersonalLoanInstallmentForms(request.POST, instance=get_personal_loan)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Personal Loan InstallmentForms Update!!')
                    return redirect('installment-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'payroll/personal_loan/installment_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def personal_loan_installment_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_personal_loan_installment = get_object_or_404(personal_loan_models.PersonalLoanInstallment, id = pk)   
            selected_personal_loan_installment.delete()
            messages.success(request, 'Personal Loan installment Deleted is')
            return redirect('installment-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('installment-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

