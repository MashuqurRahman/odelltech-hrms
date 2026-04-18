from ..models import ie_organization_models
from ..forms import ie_organization_forms
from django.shortcuts import render,get_object_or_404,redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpResponseRedirect, HttpResponse
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required


@login_required
def mother_organization_create_view(request):
    if request.user.is_superuser == True:
        form = ie_organization_forms.MotherOrganizationForm()
        if request.method == "POST":
            form = ie_organization_forms.MotherOrganizationForm(request.POST)
            print
            if form.is_valid():
                # post = form.save(commit=False)
                form.save()
                messages.success(request, 'Group Created !!')
                return HttpResponseRedirect(reverse('ie_mother_organization_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'ie_app/mother_organization/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def mother_organization_index(request):
    if request.user.is_superuser == True:
        mother_organization_list = ie_organization_models.MotherOrganizations.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(mother_organization_list, 100)
        try:
            mother_organization_list= paginator.page(page)
        except PageNotAnInteger:
            mother_organization_list = paginator.page(1)
        except EmptyPage:
            mother_organization_list = paginator.page(paginator.num_pages)
            
        context={
             'mother_organization_list': mother_organization_list,
        }
        
        return render(request, 'ie_app/mother_organization/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def mother_organization_update_view(request,pk):
    if request.user.is_superuser == True:
        group_obj=ie_organization_models.MotherOrganizations.objects.get(id=pk)
        form = ie_organization_forms.MotherOrganizationForm(instance=group_obj)
        if request.method == "POST":
            form = ie_organization_forms.MotherOrganizationForm(request.POST,instance=group_obj)
            print
            if form.is_valid():
                # post = form.save(commit=False)
                form.save()
                messages.success(request, 'Group Updated !!')
                return HttpResponseRedirect(reverse('ie_mother_organization_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'ie_app/mother_organization/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def mother_organization_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_group = get_object_or_404(ie_organization_models.MotherOrganizations, id = pk)   
            selected_group.delete()
            messages.success(request, 'Group deleted')
            return redirect('ie_mother_organization_index')
        except:
            messages.error(request, 'Delete is not possible')
            return redirect('ie_mother_organization_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')




@login_required
def sister_organization_create_view(request):
    if request.user.is_superuser == True:
        form = ie_organization_forms.SisterOrganizationForm()
        if request.method == "POST":
            form = ie_organization_forms.SisterOrganizationForm(request.POST)
            print
            if form.is_valid():
                # post = form.save(commit=False)
                form.save()
                messages.success(request, 'Sister Organization Created !!')
                return HttpResponseRedirect(reverse('ie_sister_organization_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'ie_app/sister_organization/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def sister_organization_index(request):
    if request.user.is_superuser == True:
        sister_organization_list = ie_organization_models.SisterOrganizations.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(sister_organization_list, 100)
        try:
            sister_organization_list= paginator.page(page)
        except PageNotAnInteger:
            sister_organization_list = paginator.page(1)
        except EmptyPage:
            sister_organization_list = paginator.page(paginator.num_pages)
            
        context={
             'sister_organization_list': sister_organization_list,
        }
        
        return render(request, 'ie_app/sister_organization/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    



@login_required
def sister_organization_update_view(request,pk):
    if request.user.is_superuser == True:
        sister_obj=ie_organization_models.SisterOrganizations.objects.get(id=pk)
        form = ie_organization_forms.SisterOrganizationForm(instance=sister_obj)
        if request.method == "POST":
            form = ie_organization_forms.SisterOrganizationForm(request.POST,instance=sister_obj)
            print
            if form.is_valid():
                # post = form.save(commit=False)
                form.save()
                messages.success(request, 'Sister Organization Update !!')
                return HttpResponseRedirect(reverse('ie_sister_organization_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'ie_app/sister_organization/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def sister_organization_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_sister = get_object_or_404(ie_organization_models.SisterOrganizations, id = pk)   
            selected_sister.delete()
            messages.success(request, 'Sister Organization deleted')
            return redirect('ie_sister_organization_index')
        except:
            messages.error(request, 'Delete is not possible')
            return redirect('ie_sister_organization_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def branch_create_view(request):
    if request.user.is_superuser == True:
        form = ie_organization_forms.BranchForm()
        if request.method == "POST":
            form = ie_organization_forms.BranchForm(request.POST)
            print
            if form.is_valid():
                # post = form.save(commit=False)
                form.save()
                messages.success(request, 'Production Unit is Created Successfully!!!')
                return HttpResponseRedirect(reverse('ie_branch_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'ie_app/branch/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def branch_index(request):
    if request.user.is_superuser == True:
        branch_list = ie_organization_models.ProductionUnits.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(branch_list, 100)
        try:
            branch_list= paginator.page(page)
        except PageNotAnInteger:
            branch_list = paginator.page(1)
        except EmptyPage:
            branch_list = paginator.page(paginator.num_pages)
            
        context={
             'branch_list': branch_list,
        }
        
        return render(request, 'ie_app/branch/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def branch_update_view(request,pk):
    if request.user.is_superuser == True:
        branch_obj=ie_organization_models.ProductionUnits.objects.get(id=pk)
        form = ie_organization_forms.BranchForm(instance=branch_obj)
        if request.method == "POST":
            form = ie_organization_forms.BranchForm(request.POST,instance=branch_obj)
            if form.is_valid():
                form.save()
                messages.success(request, 'Production Unit is Updated Successfully!!! !!')
                return HttpResponseRedirect(reverse('ie_branch_index'))
            else:
                print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'ie_app/branch/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def branch_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_branch = get_object_or_404(ie_organization_models.ProductionUnits, id = pk)   
            selected_branch.delete()
            messages.success(request, 'Production Unit is Deleted Successfully!!!')
            return redirect('ie_branch_index')
        except:
            messages.error(request, 'Delete is not possible')
            return redirect('ie_branch_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
