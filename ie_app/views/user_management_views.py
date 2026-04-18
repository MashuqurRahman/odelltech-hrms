from ..models import user_management_models
from ..forms import user_management_forms
from django.shortcuts import render,get_object_or_404,redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpResponseRedirect, HttpResponse
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from registration_app.models import user_models

@login_required
def mother_admin_create_view(request):
    if request.user.is_superuser == True:
        form = user_management_forms.MotherAdminForm()
        if request.method == "POST":
            form = user_management_forms.MotherAdminForm(request.POST)
            if form.is_valid():
                post = form.save(commit=False)
                post.user_type = 'Mother_Organization_admin'
                user_id=form.cleaned_data['user']
                post.save()
                user_models.Users.objects.filter(id=user_id.id).update(ie_users=True)
                messages.success(request, 'Mother Admin Created !!!')
                return HttpResponseRedirect(reverse('ie_mother_admin_user_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'ie_app/user/mother/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def mother_admin_index(request):
    if request.user.is_superuser == True:
        mother_admin_list = user_management_models.IEUsers.objects.filter(user_type='Mother_Organization_admin')
        page = request.GET.get('page', 1)
        paginator = Paginator(mother_admin_list, 100)
        try:
            mother_admin_list= paginator.page(page)
        except PageNotAnInteger:
            mother_admin_list = paginator.page(1)
        except EmptyPage:
            mother_admin_list = paginator.page(paginator.num_pages)
            
        context={
             'mother_admin_list': mother_admin_list,
        }
        
        return render(request, 'ie_app/user/mother/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def mother_admin_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_user = get_object_or_404(user_management_models.IEUsers, id = pk)   
            user_models.Users.objects.filter(id=selected_user.user.id).update(ie_users=False)
            selected_user.delete()
            messages.success(request, 'Mother Admin deleted !!!')
            return redirect('ie_mother_admin_user_index')
        except:
            messages.error(request, 'Delete is not possible.')
            return redirect('ie_mother_admin_user_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def sister_admin_create_view(request):
    if request.user.is_superuser == True:
        form = user_management_forms.SisterAdminForm()
        if request.method == "POST":
            form = user_management_forms.SisterAdminForm(request.POST)
            print
            if form.is_valid():
                post = form.save(commit=False)
                post.user_type = 'Sister_Organization_admin'
                user_id=form.cleaned_data['user']
                post.save()
                user_models.Users.objects.filter(id=user_id.id).update(ie_users=True)
                messages.success(request, 'Sister Admin Created !!!')
                return HttpResponseRedirect(reverse('ie_sister_admin_user_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'ie_app/user/Sister/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def sister_admin_index(request):
    if request.user.is_superuser == True:
        sister_admin_list = user_management_models.IEUsers.objects.filter(user_type='Sister_Organization_admin')
        page = request.GET.get('page', 1)
        paginator = Paginator(sister_admin_list, 100)
        try:
            sister_admin_list= paginator.page(page)
        except PageNotAnInteger:
            sister_admin_list = paginator.page(1)
        except EmptyPage:
            sister_admin_list = paginator.page(paginator.num_pages)
            
        context={
             'sister_admin_list': sister_admin_list,
        }
        
        return render(request, 'ie_app/user/Sister/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def sister_admin_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_user = get_object_or_404(user_management_models.IEUsers, id = pk)   
            user_models.Users.objects.filter(id=selected_user.user.id).update(ie_users=False)
            selected_user.delete()
            messages.success(request, 'Sister Admin deleted !!!')
            return redirect('ie_sister_admin_user_index')
        except:
            messages.error(request, 'Delete is not possible.')
            return redirect('ie_sister_admin_user_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def branch_admin_create_view(request):
    if request.user.is_superuser == True:
        form = user_management_forms.BranchAdminForm()
        if request.method == "POST":
            form = user_management_forms.BranchAdminForm(request.POST)
            if form.is_valid():
                post = form.save(commit=False)
                post.user_type = 'Branch'
                user_id=form.cleaned_data['user']
                post.save()
                user_models.Users.objects.filter(id=user_id.id).update(ie_users=True)
                messages.success(request, 'Branch Admin Created !!!')
                return HttpResponseRedirect(reverse('ie_branch_admin_user_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'ie_app/user/Branch/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def branch_admin_index(request):
    if request.user.is_superuser == True:
        branch_admin_list = user_management_models.IEUsers.objects.filter(user_type='Branch')
        page = request.GET.get('page', 1)
        paginator = Paginator(branch_admin_list, 100)
        try:
            branch_admin_list= paginator.page(page)
        except PageNotAnInteger:
            branch_admin_list = paginator.page(1)
        except EmptyPage:
            branch_admin_list = paginator.page(paginator.num_pages)
            
        context={
             'branch_admin_list': branch_admin_list,
        }
        
        return render(request, 'ie_app/user/Branch/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def branch_admin_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_user = get_object_or_404(user_management_models.IEUsers, id = pk)   
            user_models.Users.objects.filter(id=selected_user.user.id).update(ie_users=False)
            selected_user.delete()
            messages.success(request, 'Branch Admin deleted !!!')
            return redirect('ie_branch_admin_user_index')
        except:
            messages.error(request, 'Delete is not possible.')
            return redirect('ie_branch_admin_user_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def regular_admin_create_view(request):
    if request.user.is_superuser == True or request.user.ie_support_user == True:
        form = user_management_forms.BranchAdminForm()
        form.fields['user'].queryset=user_models.Users.objects.filter(ie_user_management__isnull=True)
        if request.method == "POST":
            form = user_management_forms.BranchAdminForm(request.POST)
            if form.is_valid():
                post = form.save(commit=False)
                user_id=form.cleaned_data['user']
                production_unit=form.cleaned_data['production_unit']
                line=form.cleaned_data['line']
                user_type = form.cleaned_data['user_type']
                post.mother_organization=production_unit.mother_organization
                post.sister_organization=production_unit.sister_organization
                if line:
                    post.floor=line.floor
                post.save()
                user_models.Users.objects.filter(id=user_id.id).update(ie_users=True)
                if user_type == 'central_user':
                    messages.success(request, 'Central Admin Created !!!')
                elif user_type == 'factory_admin':
                    messages.success(request, "Factory Admin Created !!!")
                else:
                    messages.success(request, "Line Admin Created !!!")
                return HttpResponseRedirect(reverse('ie_regular_admin_user_index'))
            else:
                print("form invalid",form.errors)
        context = {
            'form': form
            }
        return render(request, 'ie_app/user/Regular/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def regular_admin_index(request):
    if request.user.is_superuser == True or request.user.ie_support_user == True:
        user_list = user_management_models.IEUsers.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(user_list, 100)
        try:
            user_list= paginator.page(page)
        except PageNotAnInteger:
            user_list = paginator.page(1)
        except EmptyPage:
            user_list = paginator.page(paginator.num_pages)
            
        context={
             'user_list': user_list,
        }
        
        return render(request, 'ie_app/user/Regular/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def regular_admin_user_delete_view(request,pk):
    if request.user.is_superuser == True or request.user.ie_support_user == True:
        try:
            selected_user = get_object_or_404(user_management_models.IEUsers, id = pk)   
            user_models.Users.objects.filter(id=selected_user.user.id).update(ie_users=False)
            selected_user.delete()
            messages.success(request, 'User Deleted Successfully !!!')
            return redirect('ie_regular_admin_user_index')
        except:
            messages.error(request, 'Delete is not possible.')
            return redirect('ie_regular_admin_user_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def user_search_view(request):
    search_id = request.GET.get('search_id')
    print("search_id", search_id)
    user_list = (
        user_management_models.IEUsers.objects.filter(user_type__icontains=search_id)|
        user_management_models.IEUsers.objects.filter(production_unit__branch__name_en__icontains=search_id)|
        user_management_models.IEUsers.objects.filter(floor__name__icontains=search_id)|
        user_management_models.IEUsers.objects.filter(line__line__icontains=search_id)|
        user_management_models.IEUsers.objects.filter(user__username__icontains=search_id)
    )
    return render(request, 'ie_app/user/Regular/search.html',{'user_list': user_list})