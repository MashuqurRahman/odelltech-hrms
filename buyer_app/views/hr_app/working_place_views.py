from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import department_models,working_place_models
from hr_app.forms import department_forms, global_forms,working_place_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from buyer_app.views.hr_app import global_function
from permission_app.views.permission_function import has_permissions


@login_required
def working_place_create_view(request):
    user_permission_list = has_permissions(request)
    if 'work_place_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch':
            form = working_place_forms.BranchAdminCreaetWorkingPlaceForm()
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = working_place_forms.BranchAdminCreaetWorkingPlaceForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Working Plac Create!!')
                    return redirect('working-place-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'buyer_app/hr_app/working_place/create.html', context)

        elif request.user.user_type == 'Sister_Organization_admin':
            form = working_place_forms.SisterAdminCreaetWorkingPlaceForm()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = working_place_forms.SisterAdminCreaetWorkingPlaceForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Working Plac Create!!')
                    return redirect('working-place-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'buyer_app/hr_app/working_place/create.html', context)

        elif request.user.user_type == 'Mother_Organization_admin':
            form = working_place_forms.MotherUserCreateWorkingPlaceForm()
            notification=global_function.notifications(request)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = working_place_forms.MotherUserCreateWorkingPlaceForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Working Plac Create!!')
                    return redirect('working-place-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'buyer_app/hr_app/working_place/create.html', context)

        elif request.user.is_superuser == True:
            form = working_place_forms.SuperUserCreateWorkingPlaceForm()
            if request.method == 'POST':
                form = working_place_forms.SuperUserCreateWorkingPlaceForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Working Plac Create!!')
                    return redirect('working-place-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list
            }
            return render(request, 'buyer_app/hr_app/working_place/create.html', context)
        else:
            return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})

 
    



@login_required
def working_place_index_view(request):

    user_permission_list = has_permissions(request)
    if 'work_place_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch':
            notification=global_function.notifications(request)
            working_place_list = working_place_models.WorkingPlace.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(working_place_list, 100)
            try:
                working_place_list = paginator.page(page)
            except PageNotAnInteger:
                working_place_list= paginator.page(1)
            except EmptyPage:
                working_place_list = paginator.page(paginator.num_pages)
            context = {
                'working_place_list':working_place_list,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'buyer_app/hr_app/working_place/index.html',context)

        
        elif request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    working_place_list = working_place_models.WorkingPlace.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    context = {
                        'working_place_list':working_place_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'buyer_app/hr_app/working_place/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                working_place_list = working_place_models.WorkingPlace.objects.filter(sister_organization=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator(working_place_list, 100)
                try:
                    working_place_list = paginator.page(page)
                except PageNotAnInteger:
                    working_place_list = paginator.page(1)
                except EmptyPage:
                    working_place_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'working_place_list':working_place_list,
                'notification':notification,
            }
            return render(request,'buyer_app/hr_app/working_place/index.html',context)

        
        elif request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    working_place_list = working_place_models.WorkingPlace.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    context = {
                        'working_place_list':working_place_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'buyer_app/hr_app/working_place/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                working_place_list = working_place_models.WorkingPlace.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator(working_place_list, 100)
                try:
                    working_place_list = paginator.page(page)
                except PageNotAnInteger:
                    working_place_list = paginator.page(1)
                except EmptyPage:
                    working_place_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'working_place_list':working_place_list,
                'notification':notification,
            }
            return render(request,'buyer_app/hr_app/working_place/index.html',context)



        elif request.user.is_superuser == True:
            if request.method == 'POST':
                print('S')
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    working_place_list = working_place_models.WorkingPlace.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    
                    context = {
                        'working_place_list':working_place_list,
                        'form': form
                    }
                    return render(request,'buyer_app/hr_app/working_place/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                working_place_list = working_place_models.WorkingPlace.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(working_place_list, 100)
                try:
                    working_place_list = paginator.page(page)
                except PageNotAnInteger:
                    working_place_list = paginator.page(1)
                except EmptyPage:
                    working_place_list= paginator.page(paginator.num_pages)
                
            context = {
                'form': form,
                'working_place_list':working_place_list,
                
            }
            return render(request,'buyer_app/hr_app/working_place/index.html',context)
        else:
            return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})
            
        
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})


@login_required
def working_place_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'work_place_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_department = get_object_or_404(working_place_models.WorkingPlace, id = pk)   
            selected_department.delete()
            messages.success(request, 'working place Deleted is')
            return redirect('working-place-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('working-place-index'))
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})

@login_required
def working_place_update_view(request, id):
    
    user_permission_list = has_permissions(request)
    if 'work_place_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_working_place = working_place_models.WorkingPlace.objects.get(id=id)
            form = working_place_forms.SuperUserUpdateWorkingPlaceForm(instance=get_working_place)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_working_place.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_working_place.sister_organization.id)
            if request.method == 'POST':
                form = working_place_forms.SuperUserUpdateWorkingPlaceForm(request.POST, instance=get_working_place)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: working Place Update!!')
                    return redirect('working-place-index')
            context = {
                'form': form
            }
            return render(request, 'buyer_app/hr_app/working_place/update.html', context)

        elif request.user.user_type == 'Branch':
            get_working_place = working_place_models.WorkingPlace.objects.get(id=id)
            notification=global_function.notifications(request)
            form = working_place_forms.BranchAdminCreaetWorkingPlaceForm(instance=get_working_place)
            if request.method == 'POST':
                form = working_place_forms.BranchAdminCreaetWorkingPlaceForm(request.POST, instance=get_working_place)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: working Place Update!!')
                    return redirect('working-place-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'buyer_app/hr_app/working_place/update.html', context)

        elif request.user.user_type == 'Sister_Organization_admin':
            get_working_place = working_place_models.WorkingPlace.objects.get(id=id)
            notification=global_function.notifications(request)
            form = working_place_forms.SisterAdminCreaetWorkingPlaceForm(instance=get_working_place)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = working_place_forms.SisterAdminCreaetWorkingPlaceForm(request.POST,instance = get_working_place)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: working Place Update!!')
                    return redirect('working-place-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'buyer_app/hr_app/working_place/update.html', context)

        
        elif request.user.user_type == 'Mother_Organization_admin':
            get_working_place = working_place_models.WorkingPlace.objects.get(id=id)
            notification=global_function.notifications(request)
            form = working_place_forms.MotherUserUpdateWorkingPlaceForm(instance=get_working_place)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_working_place.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = working_place_forms.MotherUserUpdateWorkingPlaceForm(request.POST, instance=get_working_place)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: working Place Update!!')
                    return redirect('working-place-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'buyer_app/hr_app/working_place/update.html', context)
        else:
            return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})

    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})
