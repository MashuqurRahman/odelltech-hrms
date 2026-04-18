from django.shortcuts import render,redirect, get_object_or_404
from hr_app.models import department_models
from ..models import designation_models, designation_models
from ..forms import designation_forms, global_forms
from mother_organization_app.models import branch_models,sister_organization_models, mother_organization_models
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from permission_app.views import permission_function

@login_required
def designation_create_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'designation_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = designation_forms.BranchAdminCreateDesignationForm()
            notification=global_function.notifications(request)
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch_id = request.user.branch_id).order_by('priority')
                    
            if request.method == 'POST':
                form = designation_forms.BranchAdminCreateDesignationForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Designation Create!!')
                    return redirect('designation-index')
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'hr_app/designation/create.html', context)
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/designation/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = designation_forms.SisterAdminCreateDesignationForm()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id = request.user.sister_organization_id).order_by('name_en')
            if request.method == 'POST':
                form = designation_forms.SisterAdminCreateDesignationForm(request.POST)

                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id = request.user.sister_organization_id).order_by('name_en')
                form.fields['department'].queryset = department_models.Departments.objects.none()
                if 'branch' in form.data:
                    try:
                        branch_id = int(form.data.get('branch'))
                        form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                    
                    except (ValueError, TypeError):
                        pass  # invalid input from the client; ignore and fallback to empty City queryset
                
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Designation Create!!')
                    return redirect('designation-index')
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'hr_app/designation/create.html', context)
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/designation/create.html', context)


        if request.user.user_type == 'Mother_Organization_admin':
            form = designation_forms.MotherAdminCreateDesignationForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            form.fields['branch'].queryset = branch_models.Branches.objects.none()
            form.fields['department'].queryset = department_models.Departments.objects.none()
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = designation_forms.MotherAdminCreateDesignationForm(request.POST)
                print('a',form)
                form.fields['branch'].queryset = branch_models.Branches.objects.none()
                form.fields['department'].queryset = department_models.Departments.objects.none()
                
                if 'sister_organization' in form.data and 'branch' in form.data:
                        print('form')
                    # try:
                        sister_organization_id = int(form.data.get('sister_organization'))
                        branch_id = int(form.data.get('branch'))

                        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                        form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                    
                    # except (ValueError, TypeError):
                    #     pass  # invalid input from the client; ignore and fallback to empty City queryset
                # if !form.is_valid():
                print(form.errors)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Designation Create!!')
                    return redirect('designation-index')
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'hr_app/designation/create.html', context)
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/designation/create.html', context)
        
        if request.user.is_superuser == True:
            form = designation_forms.DesignationForm()
            if request.method == 'POST':
                form = designation_forms.DesignationForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Designation Create!!')
                    return redirect('designation-index')
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'hr_app/designation/create.html', context)
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/designation/create.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

@login_required
def designation_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'designation_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            designation_list = designation_models.Designations.objects.filter(branch__id = request.user.branch.id).order_by('priority')
            notification=global_function.notifications(request)
            page = request.GET.get('page', 1)
            paginator = Paginator(designation_list, 100)
            try:
                designations = paginator.page(page)
            except PageNotAnInteger:
                designations = paginator.page(1)
            except EmptyPage:
                designations = paginator.page(paginator.num_pages)
            return render(request,'hr_app/designation/index.html',{'designation_list':designations,'notification':notification, 'user_permission_list': user_permission_list,})

        if request.user.user_type == 'Sister_Organization_admin':
        
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    designation_list = designation_models.Designations.objects.filter(branch__id = branch_id.id).order_by('priority')
                    
                    context = {
                        'designation_list':designations,
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        }
                    return render(request,'hr_app/designation/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                designation_list = designation_models.Designations.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('priority')
                    
                page = request.GET.get('page', 1)
                paginator = Paginator(designation_list, 100)
                try:
                    designations = paginator.page(page)
                except PageNotAnInteger:
                    designations = paginator.page(1)
                except EmptyPage:
                    designations = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'designation_list':designations,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
            return render(request,'hr_app/designation/index.html',context)

        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    designation_list = designation_models.Designations.objects.filter(sister_organization__id =sister_organization_id.id, branch__id = branch_id.id).order_by('priority')
                    
                    context = {
                        'designation_list':designations,
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'hr_app/designation/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                designation_list = designation_models.Designations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('priority')
                    
                page = request.GET.get('page', 1)
                paginator = Paginator(designation_list, 100)
                try:
                    designations = paginator.page(page)
                except PageNotAnInteger:
                    designations = paginator.page(1)
                except EmptyPage:
                    designations = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'designation_list':designations,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
            return render(request,'hr_app/designation/index.html',context)


        if request.user.is_superuser == True:
        
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization'].id
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    designation_list = designation_models.Designations.objects.filter(mother_organization_id__id = mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'designation_list':designation_list,
                        'form': form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'hr_app/designation/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                designation_list = designation_models.Designations.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(designation_list, 100)
                try:
                    designation_list = paginator.page(page)
                except PageNotAnInteger:
                    designation_list = paginator.page(1)
                except EmptyPage:
                    designation_list = paginator.page(paginator.num_pages)
                    
                context = {
                    'form': form,
                    'designation_list':designation_list,
                    'user_permission_list': user_permission_list,
                    }
                return render(request,'hr_app/designation/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

@login_required
def designation_update_view(request, id):
    user_permission_list = permission_function.has_permissions(request)
    if 'designation_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch':
            notification=global_function.notifications(request)
            get_designation = designation_models.Designations.objects.get(id=id)
            form = designation_forms.BranchAdminCreateDesignationForm(instance=get_designation)
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch_id = request.user.branch_id)
            if request.method == 'POST':
                form = designation_forms.BranchAdminCreateDesignationForm(request.POST, instance=get_designation)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Designation Update!!')
                    return redirect('designation-index')
                context = {
                    'form': form,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'hr_app/designation/create.html', context)
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/designation/create.html', context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            get_designation = designation_models.Designations.objects.get(id=id)
            form = designation_forms.SisterAdminUpdateDesignationForm(instance=get_designation)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id = request.user.sister_organization_id).order_by('name_en')
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=get_designation.branch_id)
            if request.method == 'POST':
                form = designation_forms.SisterAdminUpdateDesignationForm(request.POST, instance=get_designation)

                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id = request.user.sister_organization_id).order_by('name_en')
                form.fields['department'].queryset = department_models.Departments.objects.none()
                if 'branch' in form.data:
                    try:
                        branch_id = int(form.data.get('branch'))
                        form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                    
                    except (ValueError, TypeError):
                        pass  # invalid input from the client; ignore and fallback to empty City queryset
                
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Designation Update!!')
                    return redirect('designation-index')
                context = {
                    'form': form,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'hr_app/designation/create.html', context)
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/designation/create.html', context)


        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            get_designation = designation_models.Designations.objects.get(id=id)
            form = designation_forms.MotherAdminUpdateDesignationForm(instance=get_designation)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            form.fields['branch'].queryset = branch_models.Branches.objects.all()
            form.fields['department'].queryset = department_models.Departments.objects.all()
            if request.method == 'POST':
                form = designation_forms.MotherAdminUpdateDesignationForm(request.POST, instance=get_designation)
                form.fields['branch'].queryset = branch_models.Branches.objects.none()
                form.fields['department'].queryset = department_models.Departments.objects.none()
                
                if 'sister_organization' in form.data and 'branch' in form.data:
                    try:
                        sister_organization_id = int(form.data.get('sister_organization'))
                        branch_id = int(form.data.get('branch'))

                        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                        form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                    
                    except (ValueError, TypeError):
                        pass  # invalid input from the client; ignore and fallback to empty City queryset
    
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Designation Update!!')
                    return redirect('designation-index')
                context = {
                    'form': form,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'hr_app/designation/update.html', context)
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/designation/update.html', context)


        
        if request.user.is_superuser == True:
            get_designation = designation_models.Designations.objects.get(id=id)
            form = designation_forms.SuperAdminUpdateDesignationForm(instance=get_designation)
            form.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = get_designation.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_designation.sister_organization.id)
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id = get_designation.branch.id)
            if request.method == 'POST':
                form = designation_forms.SuperAdminUpdateDesignationForm(request.POST, instance=get_designation)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Designation Update!!')
                    return redirect('designation-index')
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'hr_app/designation/update.html', context)
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/designation/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def designation_delete_view(request,pk):
    user_permission_list = permission_function.has_permissions(request)
    if 'designation_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            selected_designation = get_object_or_404(designation_models.Designations, id = pk)   
            selected_designation.delete()
            messages.success(request, 'Success: Designation Deleted!!')
            return redirect('designation-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('designation-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def designation_load(request):
    department_id = request.GET.get('department')
    designations = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
    return render(request, 'hr_app/designation/load_data/load_designation.html', {'designations': designations})

@login_required
def projection_designation_load(request):
    department_id = request.GET.get('department')
    designations = designation_models.Designations.objects.filter(department__id=department_id,projection_designation__isnull=True).order_by('name_en')
    return render(request, 'hr_app/designation/load_data/load_designation.html', {'designations': designations})

@login_required
def branch_designation_load(request):
    branch_id = request.GET.get('branch')
    designations = designation_models.Designations.objects.filter(branch__id=branch_id).order_by('name_en')
    return render(request, 'hr_app/designation/load_data/load_designation.html', {'designations': designations})

# Ajax Call
@login_required
def search_designation_view(request):
    if request.user.is_superuser == True:
        designation_name= request.GET.get('designation_name')
        designation_list = designation_models.Designations.objects.filter(name_en__icontains=designation_name).order_by('department')|designation_models.Designations.objects.filter(name_bn__icontains=designation_name).order_by('department')|designation_models.Designations.objects.filter(department__name_en__icontains=designation_name).order_by('department')|designation_models.Designations.objects.filter(code__icontains=designation_name).order_by('department')
    elif request.user.user_type == 'Mother_Organization_admin':
        designation_name= request.GET.get('designation_name')
        designation_list = designation_models.Designations.objects.filter(name_en__icontains=designation_name,mother_organization=request.user.mother_organization).order_by('department')|designation_models.Designations.objects.filter(name_bn__icontains=designation_name,mother_organization=request.user.mother_organization).order_by('department')|designation_models.Designations.objects.filter(department__name_en__icontains=designation_name,mother_organization=request.user.mother_organization).order_by('department')|designation_models.Designations.objects.filter(code__icontains=designation_name,mother_organization=request.user.mother_organization).order_by('department')
    elif request.user.user_type == 'Sister_Organization_admin':
        designation_name= request.GET.get('designation_name')
        designation_list = designation_models.Designations.objects.filter(name_en__icontains=designation_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization).order_by('department')|designation_models.Designations.objects.filter(name_bn__icontains=designation_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization).order_by('department')|designation_models.Designations.objects.filter(department__name_en__icontains=designation_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization).order_by('department')|designation_models.Designations.objects.filter(code__icontains=designation_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization).order_by('department')
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        designation_name= request.GET.get('designation_name')
        designation_list = designation_models.Designations.objects.filter(name_en__icontains=designation_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch).order_by('department')|designation_models.Designations.objects.filter(name_bn__icontains=designation_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch).order_by('department')|designation_models.Designations.objects.filter(department__name_en__icontains=designation_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch).order_by('department')|designation_models.Designations.objects.filter(code__icontains=designation_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch).order_by('department')
    return render(request, 'hr_app/designation/search.html', {'designation_list': designation_list })
    