from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import organization_models
from ..forms import organization_forms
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
from registration_app.models import user_models
@login_required
def organization_create_view(request):

    if request.user.is_superuser == True:
        form = organization_forms.SuperUserCreateorganizationForm()
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateorganizationForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: organization Create!!')
                return redirect('organization-index')
        context = {
            'form': form,
        }
        return render(request, 'accounts_app/organization/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

 
@login_required
def organization_index_view(request):
    if request.user.is_superuser == True:
        organization_list = organization_models.Accounts_MotherOrganizations.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(organization_list, 100)
        try:
            organizations = paginator.page(page)
        except PageNotAnInteger:
            organizations = paginator.page(1)
        except EmptyPage:
            organizations = paginator.page(paginator.num_pages)
            
        context = {
            'organization_list':organizations,
            
        }
        return render(request,'accounts_app/organization/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def organization_update_view(request, id):
    if request.user.is_superuser == True:
        get_organization = organization_models.Accounts_MotherOrganizations.objects.get(id=id)
        form = organization_forms.SuperUserCreateorganizationForm(instance=get_organization)
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateorganizationForm(request.POST, instance=get_organization)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: organization Update!!')
                return redirect('organization-index')
        context = {
            'form': form
        }
        return render(request, 'accounts_app/organization/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def organization_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_organization = get_object_or_404(organization_models.Accounts_MotherOrganizations, id = pk)   
            selected_organization.delete()
            messages.success(request, 'Group Deleted !!')
            return redirect('organization-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('organization-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


# Ajax Call
@login_required
def search_organization_view(request):
    if request.user.is_superuser == True:
        organization_name= request.GET.get('organization_name')
        organization_list = organization_models.Accounts_MotherOrganizations.objects.filter(mother_organization__name_en__icontains=organization_name)
    return render(request, 'accounts_app/organization/search.html', {'organization_list': organization_list })


@login_required
def sister_organization_create_view(request):

    if request.user.is_superuser == True:
        form = organization_forms.SuperUserCreateSisterOrganizationsForm()
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateSisterOrganizationsForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Sister Organization Created Successfully!!!')
                return redirect('sister-organization-index')
        context = {
            'form': form,
        }
        return render(request, 'accounts_app/sister_organization/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def sister_organization_index_view(request):
    if request.user.is_superuser == True:
        sister_organization_list = organization_models.Accounts_SisterOrganizations.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(sister_organization_list, 100)
        try:
            sister_organizations = paginator.page(page)
        except PageNotAnInteger:
            sister_organizations = paginator.page(1)
        except EmptyPage:
            sister_organizations = paginator.page(paginator.num_pages)
            
        context = {
            'sister_organization_list':sister_organizations,
            
        }
        return render(request,'accounts_app/sister_organization/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def sister_organization_update_view(request, id):
    if request.user.is_superuser == True:
        get_sister_organization = organization_models.Accounts_SisterOrganizations.objects.get(id=id)
        form = organization_forms.SuperUserCreateSisterOrganizationsForm(instance=get_sister_organization)
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateSisterOrganizationsForm(request.POST, instance=get_sister_organization)
            if form.is_valid():
                form.save()
                messages.success(request, 'Sister Organization Updated Successfully!!!')
                return redirect('sister-organization-index')
        context = {
            'form': form
        }
        return render(request, 'accounts_app/sister_organization/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def sister_organization_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_sister_organization = get_object_or_404(organization_models.Accounts_SisterOrganizations, id = pk)   
            selected_sister_organization.delete()
            messages.success(request, 'Sister Organization Deleted Successfully!!!')
            return redirect('sister-organization-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('sister-organization-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


# Ajax Call
@login_required
def search_sister_organization_view(request):
    if request.user.is_superuser == True:
        sister_organization_name= request.GET.get('sister_organization_name')
        sister_organization_list = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__mother_organization__name_en__icontains=sister_organization_name)|organization_models.Accounts_SisterOrganizations.objects.filter(sister_organization__name_en__icontains=sister_organization_name)
    return render(request, 'accounts_app/sister_organization/search.html', {'sister_organization_list': sister_organization_list })


@login_required
def branch_organization_index_view(request):
    if request.user.is_superuser == True:
        branch_organization_list = organization_models.Accounts_Branches.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(branch_organization_list, 100)
        try:
            branch_organizations = paginator.page(page)
        except PageNotAnInteger:
            branch_organizations = paginator.page(1)
        except EmptyPage:
            branch_organizations = paginator.page(paginator.num_pages)
            
        context = {
            'branch_organization_list':branch_organizations,
            
        }
        return render(request,'accounts_app/branch_organization/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def branch_organization_create_view(request):

    if request.user.is_superuser == True:
        form = organization_forms.SuperUserCreateBranchForm()
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateBranchForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Branch Organization Created Successfully!!!')
                return redirect('branch-organization-index')
        context = {
            'form': form,
        }
        return render(request, 'accounts_app/branch_organization/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def branch_organization_update_view(request, id):
    if request.user.is_superuser == True:
        get_branch = organization_models.Accounts_Branches.objects.get(id=id)
        form = organization_forms.SuperUserCreateBranchForm(instance=get_branch)
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateBranchForm(request.POST, instance=get_branch)
            if form.is_valid():
                form.save()
                messages.success(request, 'Branch Organization Updated Successfully!!!')
                return redirect('branch-organization-index')
        context = {
            'form': form
        }
        return render(request, 'accounts_app/branch_organization/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def branch_organization_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_branch_organization = get_object_or_404(organization_models.Accounts_Branches, id = pk)   
            selected_branch_organization.delete()
            messages.success(request, 'Branch Organization Deleted Successfully!!!')
            return redirect('branch-organization-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('branch-organization-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

# Ajax Call
@login_required
def search_branch_organization_view(request):
    if request.user.is_superuser == True:
        branch_name= request.GET.get('branch_name')
        branch_organization_list = organization_models.Accounts_Branches.objects.filter(mother_organization__mother_organization__name_en__icontains=branch_name)|organization_models.Accounts_Branches.objects.filter(sister_organization__sister_organization__name_en__icontains=branch_name)|organization_models.Accounts_Branches.objects.filter(branch__name_en__icontains=branch_name)
    return render(request, 'accounts_app/branch_organization/search.html', {'branch_organization_list': branch_organization_list })

@login_required
def Departments_index_view(request):
    if request.user.is_superuser == True:
        departments_list = organization_models.Accounts_Departments.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(departments_list, 100)
        try:
            departments = paginator.page(page)
        except PageNotAnInteger:
            departments = paginator.page(1)
        except EmptyPage:
            departments = paginator.page(paginator.num_pages)
            
        context = {
            'departments_list':departments,
            
        }
        return render(request,'accounts_app/departments/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def Departments_create_view(request):

    if request.user.is_superuser == True:
        form = organization_forms.SuperUserCreateDepartmentForm()
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateDepartmentForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Department Created Successfully!!!')
                return redirect('account-department-index')
        context = {
            'form': form,
        }
        return render(request, 'accounts_app/departments/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


def branchs_load(request):
    sister_organization_id = request.GET.get('sister_organization')
    branchs = organization_models.Accounts_Branches.objects.filter(sister_organization__id=sister_organization_id)
    return render(request, 'accounts_app/branch_organization/load_branch.html', {'branchs': branchs})


@login_required
def department_load(request):
    branch_id = request.GET.get('branch')
    print('branch_id ',branch_id )
    get_branch=organization_models.Accounts_Branches.objects.get(id=branch_id)
    departments = department_models.Departments.objects.filter(branch__id=get_branch.branch.id)
    print('departments',departments)
    return render(request, 'accounts_app/departments/load_department.html', {'departments': departments})


@login_required
def sister_orgazitaion_load(request):
    mother_organization_id = request.GET.get('mother_organization')
    print('mother_organization_id',mother_organization_id)
    sister_organizations = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id)
    print('sister_organizations',sister_organizations)
    return render(request, 'accounts_app/sister_organization/load_sister_organization.html', {'sister_organizations': sister_organizations})


@login_required
def Department_update_view(request, id):
    if request.user.is_superuser == True:
        get_department = organization_models.Accounts_Departments.objects.get(id=id)
        form = organization_forms.SuperUserUpdateDepartmentForm(instance=get_department)
        form.fields['department'].queryset= department_models.Departments.objects.filter(branch=get_department.branch.branch)
        if request.method == 'POST':
            form = organization_forms.SuperUserUpdateDepartmentForm(request.POST, instance=get_department)
            if form.is_valid():
                form.save()
                messages.success(request, 'Department Updated Successfully!!!')
                return redirect('account-department-index')
        context = {
            'form': form
        }
        return render(request, 'accounts_app/departments/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def Department_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_department = get_object_or_404(organization_models.Accounts_Departments, id = pk)   
            selected_department.delete()
            messages.success(request, 'Department is Deleted Successfully!!!')
            return redirect('account-department-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('account-department-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

# Ajax Call
@login_required
def search_Department_organization_view(request):
    if request.user.is_superuser == True:
        department_name= request.GET.get('department_name')
        departments_list = organization_models.Accounts_Departments.objects.filter(mother_organization__mother_organization__name_en__icontains=department_name)|organization_models.Accounts_Departments.objects.filter(sister_organization__sister_organization__name_en__icontains=department_name)|organization_models.Accounts_Departments.objects.filter(branch__branch__name_en__icontains=department_name)|organization_models.Accounts_Departments.objects.filter(department__name_en__icontains=department_name)
    return render(request, 'accounts_app/departments/search.html', {'departments_list': departments_list })



@login_required
def account_user_index_view(request):
    if request.user.is_superuser == True:
        user_list = organization_models.AccountUsers.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(user_list, 100)
        try:
            users = paginator.page(page)
        except PageNotAnInteger:
            users = paginator.page(1)
        except EmptyPage:
            users = paginator.page(paginator.num_pages)
            
        context = {
            'user_list':users,
            
        }
        return render(request,'accounts_app/account_user/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def account_user_create_view(request):

    if request.user.is_superuser == True:
        form = organization_forms.SuperUserCreateAccountUserForm()
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateAccountUserForm(request.POST)
            if form.is_valid():
                user_models.Users.objects.filter(id=form.cleaned_data['user'].id).update(account_user_type=True)
                form.save()
                messages.success(request, 'Account User Created Successfully!!!')
                return redirect('account-user-index')
        context = {
            'form': form,
        }
        return render(request, 'accounts_app/account_user/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def account_user_update_view(request, id):
    if request.user.is_superuser == True:
        get_user = organization_models.AccountUsers.objects.get(id=id)
        form = organization_forms.SuperUserCreateAccountUserForm(instance=get_user)
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateAccountUserForm(request.POST, instance=get_user)
            if form.is_valid():
                user_models.Users.objects.filter(id=form.cleaned_data['user'].id).update(account_user_type=True)
                form.save()
                messages.success(request, 'Account User Updated Successfully!!!')
                return redirect('account-user-index')
        context = {
            'form': form
        }
        return render(request, 'accounts_app/account_user/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def account_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            # temp_user=organization_models.AccountUsers.objects.get(id=pk)
            # user=user_models.Users.objects.filter(id=temp_user.id)
            # if len(user)==1:
            #     user=user_models.Users.objects.filter(id=temp_user.id).update(account_user_type=False)
            selected_account_user = get_object_or_404(organization_models.AccountUsers, id = pk)   
            selected_account_user.delete()
            
            if organization_models.AccountUsers.objects.filter(user=selected_account_user.user):
                print(selected_account_user.user)
            else:
                user=user_models.Users.objects.filter(id=selected_account_user.user.id).update(account_user_type=False)
            messages.success(request, 'Account User Deleted Successfully!!!')
            return redirect('account-user-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('account-user-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

# Ajax Call
@login_required
def search_account_user_view(request):
    if request.user.is_superuser == True:
        account_user= request.GET.get('account_user')
        user_list = organization_models.AccountUsers.objects.filter(user__username__icontains=account_user)|organization_models.AccountUsers.objects.filter(module__name__icontains=account_user)
    return render(request, 'accounts_app/account_user/search.html', {'user_list': user_list })




@login_required
def bank_create_view(request):

    if request.user.is_superuser == True:
        form = organization_forms.SuperUserCreateBankForm()
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateBankForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Bank is Created Successfully!!!')
                return redirect('bank-index')
        context = {
            'form': form,
        }
        return render(request, 'accounts_app/bank/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def bank_index_view(request):
    if request.user.is_superuser == True:
        bank_list = organization_models.Banks.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(bank_list, 100)
        try:
            banks = paginator.page(page)
        except PageNotAnInteger:
            banks = paginator.page(1)
        except EmptyPage:
            banks = paginator.page(paginator.num_pages)
            
        context = {
            'bank_list':banks,
            
        }
        return render(request,'accounts_app/bank/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    




@login_required
def bank_update_view(request, id):
    if request.user.is_superuser == True:
        get_user = organization_models.Banks.objects.get(id=id)
        form = organization_forms.SuperUserCreateBankForm(instance=get_user)
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateBankForm(request.POST, instance=get_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Bank is Updated Successfully!!!')
                return redirect('bank-index')
        context = {
            'form': form
        }
        return render(request, 'accounts_app/bank/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def bank_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
   
            selected_account_user = get_object_or_404(organization_models.Banks, id = pk)   
            selected_account_user.delete()
            messages.success(request, 'Bank is Deleted Successfully!!!')
            return redirect('bank-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('bank-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def search_bank_view(request):
    if request.user.is_superuser == True:
        bank= request.GET.get('bank')
        bank_list = organization_models.Banks.objects.filter(name__icontains=bank)
    return render(request, 'accounts_app/bank/search.html', {'bank_list': bank_list })


@login_required
def bank_branch_index_view(request):
    if request.user.is_superuser == True:
        bank_list = organization_models.BankBranches.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(bank_list, 100)
        try:
            banks = paginator.page(page)
        except PageNotAnInteger:
            banks = paginator.page(1)
        except EmptyPage:
            banks = paginator.page(paginator.num_pages)
            
        context = {
            'bank_list':banks,
            
        }
        return render(request,'accounts_app/bank/branch/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def bank_branch_create_view(request):

    if request.user.is_superuser == True:
        form = organization_forms.SuperUserCreateBankBranchForm()
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateBankBranchForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Bank Branch is Created Successfully!!!')
                return redirect('branch-bank-index')
        context = {
            'form': form,
        }
        return render(request, 'accounts_app/bank/branch/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def bank_branch_update_view(request, id):
    if request.user.is_superuser == True:
        get_user = organization_models.BankBranches.objects.get(id=id)
        form = organization_forms.SuperUserCreateBankBranchForm(instance=get_user)
        if request.method == 'POST':
            form = organization_forms.SuperUserCreateBankBranchForm(request.POST, instance=get_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Bank Branch is Updated Successfully!!!')
                return redirect('branch-bank-index')
        context = {
            'form': form
        }
        return render(request, 'accounts_app/bank/branch/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def bank_branch_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
   
            selected_account_user = get_object_or_404(organization_models.BankBranches, id = pk)   
            selected_account_user.delete()
            messages.success(request, 'Bank Branch is Deleted Successfully!!!')
            return redirect('branch-bank-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('branch-bank-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def search_bank_branch_view(request):
    if request.user.is_superuser == True:
        bank_name= request.GET.get('bank_name')
        bank_list = organization_models.BankBranches.objects.filter(name__icontains=bank_name)|organization_models.BankBranches.objects.filter(bank__name__icontains=bank_name)|organization_models.BankBranches.objects.filter(address__icontains=bank_name)
    return render(request, 'accounts_app/bank/branch/search.html', {'bank_list': bank_list })