from ..models import branch_models, sister_organization_models, mother_organization_models
from ..forms import branch_forms
from django.shortcuts import render,get_object_or_404,redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpResponseRedirect, HttpResponse
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required


@login_required
def branch_create_view(request):
    if request.user.user_type == 'Sister_Organization_admin':
        form = branch_forms.SisterOrganizationAdminCreateBranchForms()
        if request.method == "POST":
            form = branch_forms.SisterOrganizationAdminCreateBranchForms(request.POST)

            if form.is_valid():
                form = form.save(commit=False)
                form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                form.save()
                messages.success(request, 'Branch Created !!')
                return HttpResponseRedirect(reverse('branch_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'mother_organization/branch/create.html',context)

    if request.user.user_type == 'Mother_Organization_admin':
        form = branch_forms.MotherOrganizationAdminCreateBranchForms()
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id)

        if request.method == "POST":
            
            form = branch_forms.MotherOrganizationAdminCreateBranchForms(request.POST)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                form.save()
                messages.success(request, 'Branch Created !!')
                return HttpResponseRedirect(reverse('branch_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'mother_organization/branch/create.html',context)

    if request.user.is_superuser == True:
        form = branch_forms.SuperuserAdminBranchCreateForm()
        if request.method == "POST":
            form = branch_forms.SuperuserAdminBranchCreateForm(request.POST)
            if form.is_valid():
                post = form.save(commit=False)
                post.save()
                messages.success(request, 'Branch Created !!')
                return HttpResponseRedirect(reverse('branch_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'mother_organization/branch/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required
def branch_index(request):
    if request.user.user_type == 'Sister_Organization_admin':
        branch_list = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
        page = request.GET.get('page', 1)
        paginator = Paginator(branch_list, 100)

        try:
            branch_list= paginator.page(page)
        except PageNotAnInteger:
            branch_list = paginator.page(1)
        except EmptyPage:
            branch_list = paginator.page(paginator.num_pages)
        context={
            'branch_list': branch_list
        }
        
        return render(request,'mother_organization/branch/index.html',context)


    if request.user.user_type == 'Mother_Organization_admin':

        if request.method == 'POST':
            form = branch_forms.MotherOrganizationAdminSearchBranchForms(request.POST)
            if form.is_valid():
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_list = branch_models.Branches.objects.filter(sister_organization__id = sister_organization_id.id)
                form.fields["sister_organization"].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id)
                context={
                    'branch_list': branch_list,
                    'form': form
                }
                return render(request,'mother_organization/branch/mother_user_index.html',context)
        else:
            form = branch_forms.MotherOrganizationAdminSearchBranchForms()
            form.fields["sister_organization"].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id)
            branch_list = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id)
            page = request.GET.get('page', 1)
            paginator = Paginator(branch_list, 100)
            try:
                branch_list= paginator.page(page)
            except PageNotAnInteger:
                branch_list = paginator.page(1)
            except EmptyPage:
                branch_list = paginator.page(paginator.num_pages)
        context={
            'form': form,
            'branch_list': branch_list,
        }
        return render(request,'mother_organization/branch/mother_user_index.html',context)


    if request.user.is_superuser == True:
        form = branch_forms.SuperUserAdminSearchBranchForms()
        if request.method == 'POST':
            form = branch_forms.SuperUserAdminSearchBranchForms(request.POST)
            if form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization']
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_list = branch_models.Branches.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id = sister_organization_id.id)
                context={
                'branch_list': branch_list,
                'form': form
                }
                
                return render(request,'mother_organization/branch/index.html',context)
        else:
            form = branch_forms.SuperUserAdminSearchBranchForms()
            branch_list = branch_models.Branches.objects.all()
            page = request.GET.get('page', 1)
            paginator = Paginator(branch_list, 100)
            try:
                branch_list= paginator.page(page)
            except PageNotAnInteger:
                branch_list = paginator.page(1)
            except EmptyPage:
                branch_list = paginator.page(paginator.num_pages)
            
        context={
            'form': form,
             'branch_list': branch_list,
        }
        
        return render(request,'mother_organization/branch/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required
def branch_update_view(request,id):
    if request.user.user_type == 'Sister_Organization_admin':
        get_branch = branch_models.Branches.objects.get(id=id)
        form = branch_forms.SisterOrganizationAdminUpdateBranchForms(instance=get_branch)
        if request.method == "POST":
            form = branch_forms.SisterOrganizationAdminUpdateBranchForms(request.POST,instance=get_branch)

            if form.is_valid():
                form = form.save(commit=False)
                form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                form.save()
                messages.success(request, 'Branch Update !!')
                return HttpResponseRedirect(reverse('branch_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'mother_organization/branch/create.html',context)

    if request.user.user_type == 'Mother_Organization_admin':
        get_branch = branch_models.Branches.objects.get(id=id)
        form = branch_forms.MotherOrganizationAdminUpdateBranchForms(instance=get_branch)
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id)

        if request.method == "POST":
            
            form = branch_forms.MotherOrganizationAdminUpdateBranchForms(request.POST,instance=get_branch)
            
            if form.is_valid():
                form = form.save(commit=False)
                form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                form.save()
                messages.success(request, 'Branch Update !!')
                return HttpResponseRedirect(reverse('branch_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'mother_organization/branch/update.html',context)

    if request.user.is_superuser == True:
        get_branch = branch_models.Branches.objects.get(id=id)
        form = branch_forms.SuperuserAdminBranchUpdateForm(instance=get_branch)
        if request.method == "POST":
            form = branch_forms.SuperuserAdminBranchUpdateForm(request.POST,instance=get_branch)
            if form.is_valid():
                post = form.save(commit=False)
                post.save()
                messages.success(request, 'Branch Update !!')
                return HttpResponseRedirect(reverse('branch_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'mother_organization/branch/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required
def branch_delete_view(request,pk):
    if request.user.user_type == 'Mother_Organization_admin' or request.user.user_type == 'Sister_Organization_admin' or request.user.is_superuser == True:
        try:
            selected_branch = get_object_or_404(branch_models.Branches, id = pk)   
            selected_branch.delete()
            messages.success(request, 'branch deleted')
            return redirect('branch_index')
        except:
            messages.error(request, 'Delete is not possible')
            return redirect('branch_index')
    else:
        return render(request, 'permission_app/permission_denied/index.html')


def search_branch_view(request):
    if request.user.is_superuser == True:
        branch= request.GET.get('branch')
        branch_list=branch_models.Branches.objects.filter(name_en__icontains=branch)|branch_models.Branches.objects.filter(mother_organization__name_en__icontains=branch)|branch_models.Branches.objects.filter(sister_organization__name_en__icontains=branch)
    elif request.user.user_type == 'Mother_Organization_admin':
        branch= request.GET.get('branch')
        branch_list=branch_models.Branches.objects.filter(name_en__icontains=branch,mother_organization=request.user.mother_organization)|branch_models.Branches.objects.filter(mother_organization__name_en__icontains=branch,mother_organization=request.user.mother_organization)|branch_models.Branches.objects.filter(sister_organization__name_en__icontains=branch,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        branch= request.GET.get('branch')
        branch_list=branch_models.Branches.objects.filter(name_en__icontains=branch,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|branch_models.Branches.objects.filter(mother_organization__name_en__icontains=branch,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|branch_models.Branches.objects.filter(sister_organization__name_en__icontains=branch,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        branch= request.GET.get('branch')
        branch_list=branch_models.Branches.objects.filter(name_en__icontains=branch,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|branch_models.Branches.objects.filter(mother_organization__name_en__icontains=branch,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|branch_models.Branches.objects.filter(sister_organization__name_en__icontains=branch,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'mother_organization/branch/search.html', {'branch_list':branch_list})