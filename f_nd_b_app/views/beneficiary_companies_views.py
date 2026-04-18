from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import files_models,f_nb_b_teams_models,beneficiary_companies
from ..forms import f_nb_b_teams_forms,beneficiary_companies_froms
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
from django.db import IntegrityError
from django.db.models.deletion import ProtectedError
@login_required
def beneficiary_companies_create_view(request):

    if request.user.is_superuser == True:
        form = beneficiary_companies_froms.SuperUserBeneficiaryCompaniesCreateForm()
        if request.method == 'POST':
            form = beneficiary_companies_froms.SuperUserBeneficiaryCompaniesCreateForm(request.POST)
         
            print(form.errors)
            if form.is_valid():
                try:
                    form = form.save(commit=False)
                    form.create_by_user=request.user
                    form.save()
                    messages.success(request, 'Beneficiary Company Created Successfully!!!')
                    return redirect('beneficiary-companies-index')
                except IntegrityError:
                    messages.error(request, 'A beneficiary with this combination already exists.')
                    return redirect('beneficiary-companies-create')
        context = {
            'form': form,
        }
        return render(request, 'f_nd_b_app/beneficiary_companies/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def beneficiary_companies_index_view(request):
 
    if request.user.is_superuser == True:
        companies_list = beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(companies_list, 100)
        try:
            companies = paginator.page(page)
        except PageNotAnInteger:
            companies = paginator.page(1)
        except EmptyPage:
            companies = paginator.page(paginator.num_pages)
            
        context = {
            'companies_list': companies,
            
        }
        return render(request, 'f_nd_b_app/beneficiary_companies/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


  
@login_required
def beneficiary_companies_update_view(request, id):
    if request.user.is_superuser == True:
        get_companies = beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.get(id=id)
        form = beneficiary_companies_froms.SuperUserBeneficiaryCompaniesCreateForm(instance=get_companies)
        if request.method == 'POST':
            form = beneficiary_companies_froms.SuperUserBeneficiaryCompaniesCreateForm(request.POST, instance=get_companies)
            if form.is_valid():
                try:
                    form = form.save(commit=False)
                    form.updated_by_user=request.user
                    form.updated_date=datetime.now()
                    form.save()
                    messages.success(request, 'Success: Beneficiary Companies is Updated!!')
                    return redirect('beneficiary-companies-index')
                except IntegrityError:
                    messages.error(request, 'A beneficiary with this combination already exists.')
                    return redirect('beneficiary-companies-update',get_companies.id)
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/beneficiary_companies/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def beneficiary_companies_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
   
            selected_beneficiary_companies = get_object_or_404(beneficiary_companies.F_nb_B_BeneficiaryCompanies, id = pk)   
            selected_beneficiary_companies.delete()
            messages.success(request, 'Beneficiary Company is Deleted!!')
            return redirect('beneficiary-companies-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('beneficiary-companies-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

# 🔹 INDEX / LIST
def account_type_list(request):
    objects = beneficiary_companies.AccountType.objects.all().order_by('priority')
    return render(request, 'f_nd_b_app/account_type/index.html', {
        'account_types': objects
    })


# 🔹 CREATE
def account_type_create(request):
    if request.method == 'POST':
        form = beneficiary_companies_froms.AccountTypeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account Type created successfully.')
            return redirect('account_type_list')
    else:
        form = beneficiary_companies_froms.AccountTypeForm()

    return render(request, 'f_nd_b_app/account_type/create.html', {
        'form': form,
        'title': 'Create Account Type'
    })


# 🔹 UPDATE
def account_type_update(request, pk):
    obj = get_object_or_404(beneficiary_companies.AccountType, pk=pk)

    if request.method == 'POST':
        form = beneficiary_companies_froms.AccountTypeForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account Type updated successfully.')
            return redirect('account_type_list')
    else:
        form = beneficiary_companies_froms.AccountTypeForm(instance=obj)

    return render(request, 'f_nd_b_app/account_type/update.html', {
        'form': form,
        'title': 'Update Account Type'
    })


# 🔹 DELETE
def account_type_delete(request, pk):
    obj = get_object_or_404(beneficiary_companies.AccountType, pk=pk)

    try:
        obj.delete()
        messages.success(request, 'Account Type deleted successfully.')
    except ProtectedError:
        messages.error(
            request,
            'This Account Type cannot be deleted because it is used in other records.'
        )
    except Exception:
        messages.error(
            request,
            'Something went wrong. Account Type was not deleted.'
        )

    return redirect('account_type_list')



# 🔹 INDEX
def bank_account_index(request):
    qs = beneficiary_companies.BankAccount.objects.all().order_by('-created_at')
    # paginator = Paginator(qs, 10)
    # page_number = request.GET.get('page')
    # bank_accounts = paginator.get_page(page_number)

    return render(request, 'f_nd_b_app/bank_account/index.html', {
        'bank_accounts': qs
    })


# 🔹 CREATE
def bank_account_create(request):
    if request.method == 'POST':
        form = beneficiary_companies_froms.BankAccountForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Bank Account created successfully.')
            return redirect('bank-account-index')
    else:
        form = beneficiary_companies_froms.BankAccountForm()

    return render(request, 'f_nd_b_app/bank_account/create.html', {
        'form': form
    })


# 🔹 UPDATE
def bank_account_update(request, pk):
    obj = get_object_or_404(beneficiary_companies.BankAccount, pk=pk)

    if request.method == 'POST':
        form = beneficiary_companies_froms.BankAccountForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Bank Account updated successfully.')
            return redirect('bank-account-index')
    else:
        form = beneficiary_companies_froms.BankAccountForm(instance=obj)

    return render(request, 'f_nd_b_app/bank_account/update.html', {
        'form': form
    })


# 🔹 DELETE
def bank_account_delete(request, pk):
    obj = get_object_or_404(beneficiary_companies.BankAccount, pk=pk)

    try:
        obj.delete()
        messages.success(request, 'Bank Account deleted successfully.')
    except ProtectedError:
        messages.error(
            request,
            'This Bank Account cannot be deleted because it is used in other records.'
        )
    except Exception:
        messages.error(
            request,
            'Something went wrong. Bank Account was not deleted.'
        )

    return redirect('bank-account-index')



# 🔹 INDEX
def account_balance_index(request):
    qs = beneficiary_companies.AccountCurrentBalance.objects.select_related(
        'bank_account'
    ).order_by('-updated_at')

    paginator = Paginator(qs, 10)
    page_number = request.GET.get('page')
    balances = paginator.get_page(page_number)

    return render(
        request,
        'f_nd_b_app/account_balance/index.html',
        {'balances': balances}
    )


# 🔹 CREATE
def account_balance_create(request):
    if request.method == 'POST':
        form = beneficiary_companies_froms.AccountCurrentBalanceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Account Current Balance created successfully.'
            )
            return redirect('account-balance-index')
    else:
        form = beneficiary_companies_froms.AccountCurrentBalanceForm()

    return render(
        request,
        'f_nd_b_app/account_balance/create.html',
        {'form': form}
    )


# 🔹 UPDATE
def account_balance_update(request, pk):
    obj = get_object_or_404(beneficiary_companies.AccountCurrentBalance, pk=pk)

    if request.method == 'POST':
        form = beneficiary_companies_froms.AccountCurrentBalanceForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Account Current Balance updated successfully.'
            )
            return redirect('account-balance-index')
    else:
        form = beneficiary_companies_froms.AccountCurrentBalanceForm(instance=obj)

    return render(
        request,
        'f_nd_b_app/account_balance/update.html',
        {'form': form}
    )


# 🔹 DELETE
def account_balance_delete(request, pk):
    obj = get_object_or_404(beneficiary_companies.AccountCurrentBalance, pk=pk)
    obj.delete()
    messages.success(
        request,
        'Account Current Balance deleted successfully.'
    )
    return redirect('account-balance-index')
