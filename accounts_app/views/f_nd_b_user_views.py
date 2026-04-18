from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import organization_models,f_nd_b_user_models
from ..forms import f_nd_b_user_forms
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
@login_required
def f_nd_b_mother_user_create_view(request):

    if request.user.is_superuser == True:
        form = f_nd_b_user_forms.SuperUserCreateF_an_B_MotherUserForm()
        if request.method == 'POST':
            form = f_nd_b_user_forms.SuperUserCreateF_an_B_MotherUserForm(request.POST)
            if form.is_valid():
                form = form.save(commit=False)
                form.user_type = 'mother_admin'
                form.save()
                messages.success(request, 'Mother User Created Successfully!!!')
                return redirect('f-nd-b-mother-user-index')
        context = {
            'form': form,
        }
        return render(request, 'accounts_app/f_nd_b/mother_user/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def f_nd_b_mother_user_index_view(request):
    if request.user.is_superuser == True:
        user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(user_type='mother_admin')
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
        return render(request,'accounts_app/f_nd_b/mother_user/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def f_nd_b_mother_user_update_view(request, id):
    if request.user.is_superuser == True:
        get_user = f_nd_b_user_models.AccountAllUsers.objects.get(id=id)
        form = f_nd_b_user_forms.SuperUserCreateF_an_B_MotherUserForm(instance=get_user)
        if request.method == 'POST':
            form = f_nd_b_user_forms.SuperUserCreateF_an_B_MotherUserForm(request.POST, instance=get_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Mother User Update!!')
                return redirect('f-nd-b-mother-user-index')
        context = {
            'form': form
        }
        return render(request,'accounts_app/f_nd_b/mother_user/update.html',context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def f_nd_b_mother_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_user = get_object_or_404(f_nd_b_user_models.AccountAllUsers, id = pk)   
            selected_user.delete()
            messages.success(request, 'Mother User Deleted !!')
            return redirect('f-nd-b-mother-user-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('f-nd-b-mother-user-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def f_nd_b_sister_user_index_view(request):
    if request.user.is_superuser == True:
        user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(user_type='sister_admin')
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
        return render(request,'accounts_app/f_nd_b/sister_user/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def f_nd_b_sister_user_create_view(request):

    if request.user.is_superuser == True:
        form = f_nd_b_user_forms.SuperUserCreateF_an_B_SisterUserForm()
        if request.method == 'POST':
            form = f_nd_b_user_forms.SuperUserCreateF_an_B_SisterUserForm(request.POST)
            if form.is_valid():
                form = form.save(commit=False)
                form.user_type = 'sister_admin'
                form.save()
                messages.success(request, 'Success: Sister user Create!!')
                return redirect('f-nd-b-sister-user-index')
        context = {
            'form': form,
        }
        return render(request,'accounts_app/f_nd_b/sister_user/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def f_nd_b_sister_user_update_view(request, id):
    if request.user.is_superuser == True:
        get_user = f_nd_b_user_models.AccountAllUsers.objects.get(id=id)
        form = f_nd_b_user_forms.SuperUserUpdateF_an_B_SisterUserForm(instance=get_user)
        if request.method == 'POST':
            form = f_nd_b_user_forms.SuperUserUpdateF_an_B_SisterUserForm(request.POST, instance=get_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Sister User Update!!')
                return redirect('f-nd-b-sister-user-index')
        context = {
            'form': form
        }
        return render(request,'accounts_app/f_nd_b/sister_user/update.html',context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def f_nd_b_sister_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_user = get_object_or_404(f_nd_b_user_models.AccountAllUsers, id = pk)   
            selected_user.delete()
            messages.success(request, 'Sister User Deleted !!')
            return redirect('f-nd-b-sister-user-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('f-nd-b-sister-user-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def f_nd_b_branch_user_index_view(request):
    if request.user.is_superuser == True:
        user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(user_type='branch_admin')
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
        return render(request,'accounts_app/f_nd_b/branch_user/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def f_nd_b_branch_user_create_view(request):

    if request.user.is_superuser == True:
        form = f_nd_b_user_forms.SuperUserCreateF_an_B_BranchUserForm()
        if request.method == 'POST':
            form = f_nd_b_user_forms.SuperUserCreateF_an_B_BranchUserForm(request.POST)
            if form.is_valid():
                form = form.save(commit=False)
                form.user_type = 'branch_admin'
                form.save()
                messages.success(request, 'Success: Branch user Create!!')
                return redirect('f-nd-b-branch-user-index')
        context = {
            'form': form,
        }
        return render(request,'accounts_app/f_nd_b/branch_user/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def f_nd_b_branch_user_update_view(request, id):
    if request.user.is_superuser == True:
        get_user = f_nd_b_user_models.AccountAllUsers.objects.get(id=id)
        form = f_nd_b_user_forms.SuperUserUpdateF_an_B_BranchUserForm(instance=get_user)
        if request.method == 'POST':
            form = f_nd_b_user_forms.SuperUserUpdateF_an_B_BranchUserForm(request.POST, instance=get_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Branch User Update!!')
                return redirect('f-nd-b-branch-user-index')
        context = {
            'form': form
        }
        return render(request,'accounts_app/f_nd_b/branch_user/update.html',context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def f_nd_b_branch_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_user = get_object_or_404(f_nd_b_user_models.AccountAllUsers, id = pk)   
            selected_user.delete()
            messages.success(request, 'branch User Deleted !!')
            return redirect('f-nd-b-branch-user-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('f-nd-b-branch-user-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def f_nd_b_regular_user_index_view(request):
    if request.user.is_superuser == True:
        user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(user_type='team_user')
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
        return render(request,'accounts_app/f_nd_b/regular_user/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def f_nd_b_regular_user_create_view(request):

    if request.user.is_superuser == True:
        form = f_nd_b_user_forms.SuperUserCreateF_an_B_BranchUserForm()
        if request.method == 'POST':
            form = f_nd_b_user_forms.SuperUserCreateF_an_B_BranchUserForm(request.POST)
            if form.is_valid():
                form = form.save(commit=False)
                form.user_type = 'team_user'
                form.save()
                messages.success(request, 'Success: Regular user Create!!')
                return redirect('f-nd-b-regular-user-index')
        context = {
            'form': form,
        }
        return render(request,'accounts_app/f_nd_b/regular_user/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def f_nd_b_regular_user_update_view(request, id):
    if request.user.is_superuser == True:
        get_user = f_nd_b_user_models.AccountAllUsers.objects.get(id=id)
        form = f_nd_b_user_forms.SuperUserUpdateF_an_B_BranchUserForm(instance=get_user)
        if request.method == 'POST':
            form = f_nd_b_user_forms.SuperUserUpdateF_an_B_BranchUserForm(request.POST, instance=get_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: regular User Update!!')
                return redirect('f-nd-b-regular-user-index')
        context = {
            'form': form
        }
        return render(request,'accounts_app/f_nd_b/regular_user/update.html',context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def f_nd_b_regular_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_user = get_object_or_404(f_nd_b_user_models.AccountAllUsers, id = pk)   
            selected_user.delete()
            messages.success(request, 'branch User Deleted !!')
            return redirect('f-nd-b-regular-user-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('f-nd-b-regular-user-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
# Ajax Call
@login_required
def search_mother_user_view(request):
    if request.user.is_superuser == True:
        account_user= request.GET.get('account_user')
        user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(user__username__icontains=account_user,user_type='mother_admin')|f_nd_b_user_models.AccountAllUsers.objects.filter(mother_organization__mother_organization__name_en__icontains=account_user,user_type='mother_admin')
    return render(request, 'accounts_app/f_nd_b/mother_user/search.html', {'user_list': user_list })


# Ajax Call
@login_required
def search_sister_user_view(request):
    if request.user.is_superuser == True:
        account_user= request.GET.get('account_user')
        user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(user__username__icontains=account_user,user_type='sister_admin')|f_nd_b_user_models.AccountAllUsers.objects.filter(mother_organization__mother_organization__name_en__icontains=account_user,user_type='sister_admin')|f_nd_b_user_models.AccountAllUsers.objects.filter(sister_organization__sister_organization__name_en__icontains=account_user,user_type='sister_admin')
    return render(request, 'accounts_app/f_nd_b/sister_user/search.html', {'user_list': user_list })



# Ajax Call
@login_required
def search_branch_user_view(request):
    if request.user.is_superuser == True:
        account_user= request.GET.get('account_user')
        user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(user__username__icontains=account_user,user_type='branch_admin')|f_nd_b_user_models.AccountAllUsers.objects.filter(mother_organization__mother_organization__name_en__icontains=account_user,user_type='branch_admin')|f_nd_b_user_models.AccountAllUsers.objects.filter(sister_organization__sister_organization__name_en__icontains=account_user,user_type='branch_admin')|f_nd_b_user_models.AccountAllUsers.objects.filter(branch__branch__name_en__icontains=account_user,user_type='branch_admin')
    return render(request, 'accounts_app/f_nd_b/branch_user/search.html', {'user_list': user_list })


# Ajax Call
@login_required
def search_regular_user_view(request):
    if request.user.is_superuser == True:
        account_user= request.GET.get('account_user')
        user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(user__username__icontains=account_user,user_type='regular_user')|f_nd_b_user_models.AccountAllUsers.objects.filter(mother_organization__mother_organization__name_en__icontains=account_user,user_type='regular_user')|f_nd_b_user_models.AccountAllUsers.objects.filter(sister_organization__sister_organization__name_en__icontains=account_user,user_type='regular_user')|f_nd_b_user_models.AccountAllUsers.objects.filter(branch__branch__name_en__icontains=account_user,user_type='regular_user')
    return render(request, 'accounts_app/f_nd_b/regular_user/search.html', {'user_list': user_list })


# Department Admin

@login_required
def f_nd_b_department_user_index_view(request):
    if request.user.is_superuser == True:
        user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(user_type='dept_admin')
        page = request.GET.get('page', 1)
        paginator = Paginator(user_list, 100)
        try:
            users = paginator.page(page)
        except PageNotAnInteger:
            users = paginator.page(1)
        except EmptyPage:
            users = paginator.page(paginator.num_pages)
        
        context={
            'user_list': users
        }
        return render(request, 'accounts_app/f_nd_b/dept_user/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def f_nd_b_department_user_create_view(request):
    if request.user.is_superuser == True:
        form = f_nd_b_user_forms.SuperUserCreateF_an_B_DeptUserForm()
        if request.method == "POST":
            form = f_nd_b_user_forms.SuperUserCreateF_an_B_DeptUserForm(request.POST)
            if form.is_valid():
                form = form.save(commit=False)
                form.user_type = 'dept_admin'
                form.save()

                messages.success(request, "Department User Created Successfully!!!")
                return redirect("f_nd_b_dept_user_index")
            else:
                print(form.errors)
        context={
            'form': form
        }
        return render(request, 'accounts_app/f_nd_b/dept_user/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def f_nd_b_department_user_update_view(request, pk):
    if request.user.is_superuser == True:
        get_obj = f_nd_b_user_models.AccountAllUsers.objects.get(id=pk)
        form = f_nd_b_user_forms.SuperUserUpdateF_an_B_DeptUserForm(instance=get_obj)
        if request.method == "POST":
            form = f_nd_b_user_forms.SuperUserUpdateF_an_B_DeptUserForm(request.POST, instance=get_obj)
            if form.is_valid():
                form = form.save(commit=False)
                form.user_type = 'dept_admin'
                form.save()

                messages.success(request, "Department User Updated Successfully!!!")
                return redirect("f_nd_b_dept_user_index")
            else:
                print(form.errors)
        context={
            'form': form
        }
        return render(request, 'accounts_app/f_nd_b/dept_user/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def f_nd_b_department_user_delete_view(request, pk):
    if request.user.is_superuser == True:
        try:
            selected_obj = get_object_or_404(f_nd_b_user_models.AccountAllUsers, id=pk)
            selected_obj.delete()

            messages.success(request, 'Department User Deleted Successfully!!!')
            return redirect("f_nd_b_dept_user_index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("f_nd_b_dept_user_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def ajax_department_user_search(request):
    search_id = request.GET.get('search_id')
    print("Search id:", search_id)
    user_list = f_nd_b_user_models.AccountAllUsers.objects.filter(branch__branch__name_en__icontains=search_id, user_type='dept_admin')|f_nd_b_user_models.AccountAllUsers.objects.filter(department__department__name_en__icontains=search_id, user_type='dept_admin')
    print("User Lists: ", user_list)
    
    context = {
        'user_list': user_list
    }
    return render(request, 'accounts_app/f_nd_b/dept_user/search.html', context)