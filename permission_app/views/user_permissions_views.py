
from permission_app.forms import user_permission_forms
from django.shortcuts import render, redirect, get_object_or_404
from registration_app.models import user_models
from permission_app.models import permission_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from permission_app.views.permission_function import has_permissions

@login_required
def user_permissions_create_view(request):
    user_permission_list = has_permissions(request)
    if 'user_permission_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            form = user_permission_forms.SuperUserUserWisePermissionsForm()
            
        elif request.user.user_type == 'Mother_Organization_admin':
            form = user_permission_forms.MotherAdminUserWisePermissionsForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            form = user_permission_forms.SisterAdminUserWisePermissionsForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = user_permission_forms.BranchAdminUserWisePermissionsForm()
            form.fields['user'].queryset = user_models.Users.objects.filter(branch__id =request.user.branch.id)
            
        permission_list = []

        if request.method == "POST": 
            if request.user.is_superuser == True: 
                form = user_permission_forms.SuperUserUserWisePermissionsForm(request.POST)
                
            elif request.user.user_type == 'Mother_Organization_admin':
                form = user_permission_forms.MotherAdminUserWisePermissionsForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
            elif request.user.user_type == 'Sister_Organization_admin':
                form = user_permission_forms.SisterAdminUserWisePermissionsForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                    
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = user_permission_forms.BranchAdminUserWisePermissionsForm(request.POST)
                form.fields['user'].queryset = user_models.Users.objects.filter(branch__id =request.user.branch.id)
                
            if form.is_valid():
                user = form.cleaned_data['user']
                permission_list = request.POST.getlist('permission')
                
                # query_permission_name_list = []
                query_permission = permission_models.UserPermissions.objects.filter(user__id = user.id)
                
                # for permission in query_permission:
                #     query_permission_name_list.append(permission.permission)
                
                for permission in query_permission:
                    if permission.permission in permission_list:
                        continue
                    else:
                        permission.delete()
                
                for permission in permission_list:
                    try:
                        permission_models.UserPermissions.objects.create(user=user, permission=permission)
                    except:
                        continue
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'permission_app/user_wise_permission/create.html', context) 

        
        context = {
            'form': form,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'permission_app/user_wise_permission/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def user_permission_index_view(request):
    # user_permission_list = has_permissions(request)
    # if 'user_permission_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    #     users_permission_list = permission_models.UserPermissions.objects.all().order_by("user")
    #     page = request.GET.get('page', 1)
    #     paginator = Paginator(users_permission_list, 50)
    #     try:
    #         users_permission_list = paginator.page(page)
    #     except PageNotAnInteger:
    #         users_permission_list = paginator.page(1)
    #     except EmptyPage:
    #         users_permission_list = paginator.page(paginator.num_pages)
    #     context = {
    #         'users_permission_list':users_permission_list,
    #         'user_permission_list': user_permission_list,
    #     }
    #     return render(request, 'permission_app/user_wise_permission/index.html', context)
    # else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def user_wise_permission_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'user_permission_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            selected_department = get_object_or_404(permission_models.UserPermissions, id = pk)   
            selected_department.delete()
            messages.success(request, 'Permission is Deleted')
            return redirect('user-wise-index')
        except:
            messages.error(request, 'Delete is not possible')
            return redirect('user-wise-index')
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



def load_user(request):
    branch_id = request.GET.get('branchId')
    print('branch_id', branch_id)
    user_list = user_models.Users.objects.filter(branch__id=branch_id)
    return render(request, 'permission_app/load_user/load_user.html', {'user_list': user_list})




def load_permission(request):
    user = request.GET.get('userId')
    user = int(user)
    current_permission = []
    permissions = permission_models.UserPermissions.objects.filter(user__id=user)
    for permission in permissions:
        current_permission.append(permission.permission)
    context = {
        'current_permission': current_permission,
        'permission_list': permissions
    }
    return render(request, 'permission_app/permission_template/permission_template.html', context)