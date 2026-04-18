from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from payroll_app.models import benefites_models,over_time_models
from payroll_app.forms import benefit_forms,over_time_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from hr_app.forms import global_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from permission_app.views.permission_function import has_permissions
@login_required    
def over_time_setup_create_view(request):
    user_permission_list = has_permissions(request)
    if 'over_time_setup_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = over_time_forms.SuperUserOverTimeSetupForm(request.POST)

                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Over Time Setup created!!')
                    return HttpResponseRedirect(reverse('over-time-setup-index'))
                
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = over_time_forms.MotherUserOverTimeSetupForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Over Time Setup created!!')
                    return HttpResponseRedirect(reverse('over-time-setup-index'))
                
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = over_time_forms.SisterUserOverTimeSetupForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization=request.user.sister_organization
                    form.save()
                    messages.success(request, 'Success: Over Time Setup created!!')
                    return HttpResponseRedirect(reverse('over-time-setup-index'))
                
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = over_time_forms.OverTimeSetupForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization=request.user.sister_organization
                    form.branch=request.user.branch
                    form.save()
                    messages.success(request, 'Success: Over Time Setup created!!')
                    return HttpResponseRedirect(reverse('over-time-setup-index'))
                
                else:
                    print("form invalid")
        else:
            if request.user.is_superuser==True:
                form = over_time_forms.SuperUserOverTimeSetupForm()
                context = {'form': form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = over_time_forms.MotherUserOverTimeSetupForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'form': form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = over_time_forms.SisterUserOverTimeSetupForm()
                print(form)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')
                context = {'form': form}
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                form = over_time_forms.OverTimeSetupForm()
                context = {'form': form,'notification':notification,'user_permission_list': user_permission_list,}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':  
            context = {'form': form,'notification':notification,'user_permission_list': user_permission_list,}
            return render(request, 'payroll/over_time_setup/create.html',context)
        else:
            context = {'form': form}
            return render(request, 'payroll/over_time_setup/create.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required 
def over_time_setup_index_view(request):
    user_permission_list = has_permissions(request)
    if 'over_time_setup_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    over_time_list = over_time_models.OverTimeSetup.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'over_time_list':over_time_list,
                        'form': form
                    }
                    return render(request,'payroll/over_time_setup/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                over_time_list = over_time_models.OverTimeSetup.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator( over_time_list, 100)
                try:
                    over_time_list = paginator.page(page)
                except PageNotAnInteger:
                    over_time_list = paginator.page(1)
                except EmptyPage:
                    over_time_list = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'over_time_list':over_time_list,
                }
        
            return render(request,'payroll/over_time_setup/index.html',context)
        if request.user.user_type=='Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization_id
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    over_time_list = over_time_models.OverTimeSetup.objects.filter(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'over_time_list':over_time_list,
                        'form': form
                    }
                    return render(request,'payroll/over_time_setup/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                over_time_list = over_time_models.OverTimeSetup.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator( over_time_list, 100)
                try:
                    over_time_list = paginator.page(page)
                except PageNotAnInteger:
                    over_time_list = paginator.page(1)
                except EmptyPage:
                    over_time_list = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'over_time_list':over_time_list,
                }
        
            return render(request,'payroll/over_time_setup/index.html',context)
        if request.user.user_type=='Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization_id
                    sister_organization_id = request.user.sister_organization_id
                    branch_id = form.cleaned_data['branch']
                    over_time_list = over_time_models.OverTimeSetup.objects.filter(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id.id)
                    context = {
                        'over_time_list':over_time_list,
                        'form': form
                    }
                    return render(request,'payroll/over_time_setup/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                over_time_list = over_time_models.OverTimeSetup.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator( over_time_list, 100)
                try:
                    over_time_list = paginator.page(page)
                except PageNotAnInteger:
                    over_time_list = paginator.page(1)
                except EmptyPage:
                    over_time_list = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'over_time_list':over_time_list,
                }
        
            return render(request,'payroll/over_time_setup/index.html',context)
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            over_time_list = over_time_models.OverTimeSetup.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id,branch__id=request.user.branch_id)
            page = request.GET.get('page', 1)
            paginator = Paginator( over_time_list, 100)
            try:
                over_time_list = paginator.page(page)
            except PageNotAnInteger:
                over_time_list = paginator.page(1)
            except EmptyPage:
                over_time_list = paginator.page(paginator.num_pages)
            context={
                'over_time_list':over_time_list,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
        
            return render(request,'payroll/over_time_setup/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
        
@login_required 
def over_time_setup_update_view(request,pk):
    over_time_list = over_time_models.OverTimeSetup.objects.get(id=pk)
    user_permission_list = has_permissions(request)
    if 'over_time_setup_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = over_time_forms.SuperUserOverTimeSetupForm(request.POST,instance = over_time_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Over Time Setup updated !!')
                    return HttpResponseRedirect(reverse('over-time-setup-index'))
                else:
                    print("form invalid")
            if request.user.user_type== 'Mother_Organization_admin':
                form = over_time_forms.MotherUserOverTimeSetupForm(request.POST,instance = over_time_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Over Time Setup updated !!')
                    return HttpResponseRedirect(reverse('over-time-setup-index'))
                else:
                    print("form invalid")      
            if request.user.user_type== 'Sister_Organization_admin':
                form = over_time_forms.SisterUserOverTimeSetupForm(request.POST,instance = over_time_list)
                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Over Time Setup updated !!')
                    return HttpResponseRedirect(reverse('over-time-setup-index'))
                else:
                    print("form invalid")       
            if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = over_time_forms.OverTimeSetupForm(request.POST,instance = over_time_list)
                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Over Time Setup updated !!')
                    return HttpResponseRedirect(reverse('over-time-setup-index'))
                else:
                    print("form invalid") 

        else:
            if request.user.is_superuser==True:
                form = over_time_forms.SuperUserOverTimeSetupForm(instance = over_time_list)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=over_time_list.mother_organization.id)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=over_time_list.sister_organization.id)
                context = {'form': form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = over_time_forms.MotherUserOverTimeSetupForm(instance = over_time_list)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=over_time_list.sister_organization.id)
                context = {'form': form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = over_time_forms.SisterUserOverTimeSetupForm(instance = over_time_list)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=over_time_list.sister_organization.id)
                context = {'form': form}
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                form = over_time_forms.OverTimeSetupForm(instance = over_time_list)
                context = {'form': form,' notification': notification,'user_permission_list': user_permission_list,}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'notification': notification,'user_permission_list': user_permission_list,}
            return render(request,'payroll/over_time_setup/update.html',context)
        else:
            context={
                'form':form
            }
            return render(request,'payroll/over_time_setup/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
        

def over_time_setup_delete_view(request,pk):
    over_time_list = over_time_models.OverTimeSetup.objects.get(id=pk)
    user_permission_list = has_permissions(request)
    if 'over_time_setup_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        over_time_list = get_object_or_404(over_time_models.OverTimeSetup, id = pk)
        over_time_list.delete()
        messages.success(request, 'over Time Setup deleted !!')
        return HttpResponseRedirect(reverse('over-time-setup-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html')


def search_over_time_setup_view(request):
    if request.user.is_superuser == True:
        over_time= request.GET.get('over_time')
        over_time_list=over_time_models.OverTimeSetup.objects.filter(working_hours__icontains=over_time)|over_time_models.OverTimeSetup.objects.filter(working_days__icontains=over_time)|over_time_models.OverTimeSetup.objects.filter(multification_time__icontains=over_time)|over_time_models.OverTimeSetup.objects.filter(which_amount__icontains=over_time)
    elif request.user.user_type == 'Mother_Organization_admin':
        over_time= request.GET.get('over_time')
        over_time_list=over_time_models.OverTimeSetup.objects.filter(working_hours__icontains=over_time,mother_organization=request.user.mother_organization)|over_time_models.OverTimeSetup.objects.filter(working_days__icontains=over_time,mother_organization=request.user.mother_organization)|over_time_models.OverTimeSetup.objects.filter(multification_time__icontains=over_time,mother_organization=request.user.mother_organization)|over_time_models.OverTimeSetup.objects.filter(which_amount__icontains=over_time,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        over_time= request.GET.get('over_time')
        over_time_list=over_time_models.OverTimeSetup.objects.filter(working_hours__icontains=over_time,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|over_time_models.OverTimeSetup.objects.filter(working_days__icontains=over_time,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|over_time_models.OverTimeSetup.objects.filter(multification_time__icontains=over_time,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|over_time_models.OverTimeSetup.objects.filter(which_amount__icontains=over_time,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        over_time= request.GET.get('over_time')
        over_time_list=over_time_models.OverTimeSetup.objects.filter(working_hours__icontains=over_time,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|over_time_models.OverTimeSetup.objects.filter(working_days__icontains=over_time,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|over_time_models.OverTimeSetup.objects.filter(multification_time__icontains=over_time,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|over_time_models.OverTimeSetup.objects.filter(which_amount__icontains=over_time,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'payroll/over_time_setup/search.html', {'over_time_list':over_time_list })