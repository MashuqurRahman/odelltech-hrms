
from permission_app.forms import designation_permission_forms
from django.shortcuts import render, redirect, get_object_or_404
from registration_app.models import user_models
from permission_app.models import permission_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from hr_app.models import department_models
from permission_app.views.permission_function import has_permissions

@login_required
def designation_permissions_create_view(request):
    user_permission_list = has_permissions(request)
    if 'designation_permission_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            form = designation_permission_forms.SuperUserDesignationWisePermissionForms()
            
        elif request.user.user_type == 'Mother_Organization_admin':
            form = designation_permission_forms.MotherAdminDesignationWisePermissionForms()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            form = designation_permission_forms.SisterAdminDesignationWisePermissionForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = designation_permission_forms.BranchAdminDesignationWisePermissionForms()
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)        
        permission_list = []
        
        if request.method == "POST": 
            if request.user.is_superuser == True: 
                form = designation_permission_forms.SuperUserDesignationWisePermissionForms(request.POST)
                
            elif request.user.user_type == 'Mother_Organization_admin':
                form = designation_permission_forms.MotherAdminDesignationWisePermissionForms(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
            elif request.user.user_type == 'Sister_Organization_admin':
                form = designation_permission_forms.SisterAdminDesignationWisePermissionForms(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                    
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = designation_permission_forms.BranchAdminDesignationWisePermissionForms(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)  
                
            if form.is_valid():
                designation = form.cleaned_data['designation']
                permission_list = request.POST.getlist('permission')
                for permission in permission_list:
                    try:
                        permission_models.DesignationPermission.objects.create(designation=designation, permission=permission)
                    except:
                        continue
                
                query_permission = permission_models.DesignationPermission.objects.filter(designation__id = designation.id)

                for permission in query_permission:
                    if permission.permission in permission_list:
                        continue
                    else:
                        permission.delete()    
                
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'permission_app/designation_wise_permission/create.html', context) 

            
        context = {
            'form': form,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'permission_app/designation_wise_permission/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def designation_permission_index_view(request):
    user_permission_list = has_permissions(request)
    if 'designation_permission_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        designation_permission_list = permission_models.DesignationPermission.objects.all().order_by("designation")
        page = request.GET.get('page', 1)
        paginator = Paginator(designation_permission_list, 100)
        try:
            designation_permission_list = paginator.page(page)
        except PageNotAnInteger:
            designation_permission_list = paginator.page(1)
        except EmptyPage:
            designation_permission_list = paginator.page(paginator.num_pages)
        context = {
            'designation_permission_list':designation_permission_list,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'permission_app/designation_wise_permission/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def designation_wise_permission_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'designation_permission_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            selected_permission = get_object_or_404(permission_models.DesignationPermission, id = pk)   
            selected_permission.delete()
            messages.success(request, 'Permission is Deleted')
            return redirect('designation-wise-index')
        except:
            messages.error(request, 'Delete is not possible')
            return redirect('designation-wise-index')
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

    
    
    

def load_designation_wise_permission(request):
    designation = request.GET.get('designation')
    designation = int(designation)
    current_permission = []
    permissions = permission_models.DesignationPermission.objects.filter(designation__id=designation)
    for permission in permissions:
        current_permission.append(permission.permission)
    context = {
        'current_permission': current_permission,
        'permission_list': permissions
    }
    # return render(request, 'permission_app/designation_wise_permission/permission_template.html', context)
    return render(request, 'permission_app/permission_template/permission_template.html', context)