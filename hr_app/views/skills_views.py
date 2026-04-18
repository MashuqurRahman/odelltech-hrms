from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import department_models,skills_models
from ..forms import skills_forms,global_forms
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
def skills_create_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = skills_forms.BranchAdminCreaetSkillsForms()
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = skills_forms.BranchAdminCreaetSkillsForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Skills Create!!')
                    return redirect('skills-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/skills/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = skills_forms.SisterAdminCreaetSkillsForms()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = skills_forms.SisterAdminCreaetSkillsForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Skills Create!!')
                    return redirect('skills-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/skills/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = skills_forms.MotherAdminCreateSkillsForms()
            notification=global_function.notifications(request)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = skills_forms.MotherAdminCreateSkillsForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Skills Create!!')
                    return redirect('skills-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/skills/create.html', context)

        if request.user.is_superuser == True:
            form = skills_forms.SuperUserCreateSkillsForm()
            if request.method == 'POST':
                form = skills_forms.SuperUserCreateSkillsForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Skills Create!!')
                    return redirect('skills-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/skills/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

 
    


@login_required
def skills_index_view(request):

    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            skill_list = skills_models.Skills.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(skill_list, 100)
            try:
                skill_list = paginator.page(page)
            except PageNotAnInteger:
                skill_list = paginator.page(1)
            except EmptyPage:
                skill_list = paginator.page(paginator.num_pages)
            context = {
                'skill_list':skill_list,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'hr_app/skills/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    skill_list = skills_models.Skills.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    context = {
                        'skill_list':skill_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'hr_app/skills/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                skill_list = skills_models.Skills.objects.filter(sister_organization=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator(skill_list, 100)
                try:
                    skill_list = paginator.page(page)
                except PageNotAnInteger:
                    skill_list = paginator.page(1)
                except EmptyPage:
                    skill_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'skill_list':skill_list,
                'notification':notification,
            }
            return render(request,'hr_app/skills/index.html',context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    skill_list = skills_models.Skills.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    context = {
                        'skill_list':skill_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'hr_app/skills/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                skill_list = skills_models.Skills.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator(skill_list, 100)
                try:
                    skill_list = paginator.page(page)
                except PageNotAnInteger:
                    skill_list = paginator.page(1)
                except EmptyPage:
                    skill_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'skill_list':skill_list,
                'notification':notification,
            }
            return render(request,'hr_app/skills/index.html',context)



        if request.user.is_superuser == True:
            if request.method == 'POST':
                print('S')
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    skill_list = skills_models.Skills.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    
                    context = {
                        'skill_list':skill_list,
                        'form': form
                    }
                    return render(request,'hr_app/skills/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                skill_list = skills_models.Skills.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(skill_list, 100)
                try:
                    skill_list = paginator.page(page)
                except PageNotAnInteger:
                    skill_list = paginator.page(1)
                except EmptyPage:
                    skill_list = paginator.page(paginator.num_pages)
                
            context = {
                'form': form,
                'skill_list':skill_list,
                
            }
            return render(request,'hr_app/skills/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def skills_update_view(request, id):
    
    user_permission_list = has_permissions(request)
    if 'department_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_skills = skills_models.Skills.objects.get(id=id)
            form = skills_forms.SuperUserUpdateSkillsForm(instance=get_skills)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_skills.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_skills.sister_organization.id)
            if request.method == 'POST':
                form = skills_forms.SuperUserUpdateSkillsForm(request.POST, instance=get_skills)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Skills Update!!')
                    return redirect('skills-index')
            context = {
                'form': form
            }
            return render(request, 'hr_app/skills/update.html', context)

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_skills = skills_models.Skills.objects.get(id=id)
            notification=global_function.notifications(request)
            form = skills_forms.BranchAdminCreaetSkillsForms(instance=get_skills)
            if request.method == 'POST':
                form = skills_forms.BranchAdminCreaetSkillsForms(request.POST, instance=get_skills)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Skills Update!!')
                    return redirect('skills-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'hr_app/skills/update.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            get_skills = skills_models.Skills.objects.get(id=id)
            notification=global_function.notifications(request)
            form = skills_forms.SisterAdminCreaetSkillsForms(instance=get_skills)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = skills_forms.SisterAdminCreaetSkillsForms(request.POST, instance=get_skills)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Skills Update!!')
                    return redirect('skills-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'hr_app/skills/update.html', context)
        if request.user.user_type == 'Mother_Organization_admin':
            get_skills = skills_models.Skills.objects.get(id=id)
            notification=global_function.notifications(request)
            form = skills_forms.MotherAdminUpdateSkillsForms(instance=get_skills)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_skills.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = skills_forms.MotherAdminUpdateSkillsForms(request.POST, instance=get_skills)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Skills Update!!')
                    return redirect('skills-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'hr_app/skills/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def skills_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_skills = get_object_or_404(skills_models.Skills, id = pk)   
            selected_skills.delete()
            messages.success(request, 'Skills Deleted is')
            return redirect('skills-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('skills-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



# Ajax Call
@login_required
def search_department_view(request):
    if request.user.is_superuser == True:
        dept_name= request.GET.get('dept_name')
        dept_list = department_models.Departments.objects.filter(name_en__icontains=dept_name)|department_models.Departments.objects.filter(name_bn__icontains=dept_name)|department_models.Departments.objects.filter(code__icontains=dept_name)|department_models.Departments.objects.filter(short_name__icontains=dept_name)
    elif request.user.user_type == 'Mother_Organization_admin':
        
        dept_name= request.GET.get('dept_name')
        dept_list = department_models.Departments.objects.filter(name_en__icontains=dept_name,mother_organization=request.user.mother_organization)|department_models.Departments.objects.filter(name_bn__icontains=dept_name,mother_organization=request.user.mother_organization)|department_models.Departments.objects.filter(code__icontains=dept_name,mother_organization=request.user.mother_organization)|department_models.Departments.objects.filter(short_name__icontains=dept_name,mother_organization=request.user.mother_organization)
        print('dept_list',dept_list)
    elif request.user.user_type == 'Sister_Organization_admin':
        dept_name= request.GET.get('dept_name')
        dept_list = department_models.Departments.objects.filter(name_en__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|department_models.Departments.objects.filter(name_bn__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|department_models.Departments.objects.filter(code__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|department_models.Departments.objects.filter(short_name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        dept_name= request.GET.get('dept_name')
        dept_list = department_models.Departments.objects.filter(name_en__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|department_models.Departments.objects.filter(name_bn__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|department_models.Departments.objects.filter(code__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|department_models.Departments.objects.filter(short_name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'hr_app/department/search.html', {'dept_list': dept_list })



@login_required
def skills_process_create_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            SkillsProcessFormsets = skills_forms.SkillsProcessFormset(prefix='name')
            form=skills_forms.BranchAdminCreaetSkillsProcessForms()
            notification=global_function.notifications(request)
            if request.method == 'POST':
                SkillsProcessFormsets = skills_forms.SkillsProcessFormset(request.POST,prefix='name')
               
                form=skills_forms.BranchAdminCreaetSkillsProcessForms(request.POST)
                if SkillsProcessFormsets.is_valid() and form.is_valid():
                    mother_organization=request.user.mother_organization
                    sister_organization=request.user.sister_organization
                    branch=request.user.branch
                    for process_form in SkillsProcessFormsets:
                            process = process_form.save(commit=False)
                            process.mother_organization=request.user.mother_organization
                            process.sister_organization=request.user.sister_organization
                            process.branch=request.user.branch
                            process.save()

                    messages.success(request, 'Success: Skills Process Create!!')
                    return redirect('skills-process-index')
            context = {
                'SkillsProcessFormsets': SkillsProcessFormsets,
                'form':form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/skills/process/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            SkillsProcessFormsets = skills_forms.SkillsProcessFormset(prefix='name')
            form=skills_forms.SisterAdminCreaetSkillsProcessForms()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                SkillsProcessFormsets = skills_forms.SkillsProcessFormset(request.POST,prefix='name')
                
                form=skills_forms.SisterAdminCreaetSkillsProcessForms(request.POST)
                if SkillsProcessFormsets.is_valid() and form.is_valid():
                    mother_organization=request.user.mother_organization
                    sister_organization=request.user.sister_organization
                    branch=form.cleaned_data['branch']
                    for process_form in SkillsProcessFormsets:
                            process = process_form.save(commit=False)
                            process.mother_organization=request.user.mother_organization
                            process.sister_organization=request.user.sister_organization
                            process.branch=branch
                            process.save()

                    messages.success(request, 'Success: Skills Process Create!!')
                    return redirect('skills-process-index')
            context = {
                'SkillsProcessFormsets':SkillsProcessFormsets,
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/skills/process/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = skills_forms.MotharAdminCreaetSkillsProcessForms()
            SkillsProcessFormsets = skills_forms.SkillsProcessFormset(prefix='name')
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                SkillsProcessFormsets = skills_forms.SkillsProcessFormset(request.POST,prefix='name')
                form=skills_forms.MotharAdminCreaetSkillsProcessForms(request.POST)
                if SkillsProcessFormsets.is_valid() and form.is_valid():
                    mother_organization=request.user.mother_organization
                    sister_organization=form.cleaned_data['sister_organization']
                    branch=form.cleaned_data['branch']
                    for process_form in SkillsProcessFormsets:
                            process = process_form.save(commit=False)
                            process.mother_organization=request.user.mother_organization
                            process.sister_organization=sister_organization
                            process.branch=branch
                            process.save()

                    messages.success(request, 'Success: Skills Process Create!!')
                    return redirect('skills-process-index')
            context = {
                'SkillsProcessFormsets':SkillsProcessFormsets,
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/skills/process/create.html', context)

        if request.user.is_superuser == True:
            form = skills_forms.SupperUserCreaetSkillsProcessForms()
            SkillsProcessFormsets = skills_forms.SkillsProcessFormset(prefix='name')
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                SkillsProcessFormsets = skills_forms.SkillsProcessFormset(request.POST,prefix='name')
                form=skills_forms.SupperUserCreaetSkillsProcessForms(request.POST)
                if SkillsProcessFormsets.is_valid() and form.is_valid():
                    mother_organization=form.cleaned_data['mother_organization']
                    sister_organization=form.cleaned_data['sister_organization']
                    branch=form.cleaned_data['branch']
                    for process_form in SkillsProcessFormsets:
                            process = process_form.save(commit=False)
                            process.mother_organization=mother_organization
                            process.sister_organization=sister_organization
                            process.branch=branch
                            process.save()

                    messages.success(request, 'Success: Skills Process Create!!')
                    return redirect('skills-process-index')
            context = {
                'SkillsProcessFormsets':SkillsProcessFormsets,
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/skills/process/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

@login_required
def skills_process_index_view(request):

    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            process_list = skills_models.SkillProcess.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(process_list, 100)
            try:
                process_list = paginator.page(page)
            except PageNotAnInteger:
                process_list = paginator.page(1)
            except EmptyPage:
                process_list = paginator.page(paginator.num_pages)
            context = {
                'process_list':process_list,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'hr_app/skills/process/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    process_list = skills_models.SkillProcess.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    context = {
                        'process_list':process_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'hr_app/skills/process/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                process_list = skills_models.SkillProcess.objects.filter(sister_organization=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator(process_list, 100)
                try:
                    process_list = paginator.page(page)
                except PageNotAnInteger:
                    process_list = paginator.page(1)
                except EmptyPage:
                    process_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'process_list':process_list,
                'notification':notification,
            }
            return render(request,'hr_app/skills/process/index.html',context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    process_list = skills_models.SkillProcess.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    context = {
                        'process_list':process_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'hr_app/skills/process/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                process_list = skills_models.SkillProcess.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator(process_list, 100)
                try:
                    process_list = paginator.page(page)
                except PageNotAnInteger:
                    process_list = paginator.page(1)
                except EmptyPage:
                    process_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'process_list':process_list,
                'notification':notification,
            }
            return render(request,'hr_app/skills/process/index.html',context)



        if request.user.is_superuser == True:
            if request.method == 'POST':
                print('S')
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    process_list = skills_models.SkillProcess.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    
                    context = {
                        'process_list':process_list,
                        'form': form
                    }
                    return render(request,'hr_app/skills/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                process_list = skills_models.SkillProcess.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(process_list, 100)
                try:
                    process_list = paginator.page(page)
                except PageNotAnInteger:
                    process_list = paginator.page(1)
                except EmptyPage:
                    process_list = paginator.page(paginator.num_pages)   
            context = {
                'form': form,
                'process_list':process_list,
                
            }
            return render(request,'hr_app/skills/process/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def skills_process_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_skills = get_object_or_404(skills_models.SkillProcess, id = pk)   
            selected_skills.delete()
            messages.success(request, 'Skills process Deleted is')
            return redirect('skills-process-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('skills-process-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

@login_required
def skills_load(request):
    branch_id = request.GET.get('branch')
    skills=skills_models.Skills.objects.filter(branch__id=branch_id)
    return render(request, 'hr_app/skills/process/ajax_skills.html', {'skills': skills})

@login_required
def skill_process_load(request):
    skill_id=int(request.GET.get('skill'))
    print('skill_id',skill_id)
    skill_process=skills_models.SkillProcess.objects.filter(Skills__id=skill_id)
    print('skill_process',skill_process)
    return render(request, 'hr_app/skills/process/ajax_skill_process.html', {'skill_process': skill_process})