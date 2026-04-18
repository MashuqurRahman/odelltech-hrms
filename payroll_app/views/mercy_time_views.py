from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models
from payroll_app.models import benefites_models,over_time_models,mercy_time_models
from payroll_app.forms import benefit_forms,over_time_forms,mercy_time_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from hr_app.forms import global_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect

@login_required    
def mercy_time_create_view(request):
    if request.method == "POST":
        if request.user.is_superuser==True:
            form = mercy_time_forms.SuperUserMercyTimeForm(request.POST)

            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Mercy Time created!!')
                return HttpResponseRedirect(reverse('mercy-time-index'))
              
            else:
                print("form invalid")
    else:
        if request.user.is_superuser==True:
            form = mercy_time_forms.SuperUserMercyTimeForm()
            context = {'form': form}
    context = {'form': form}
    return render(request, 'payroll/mercy_time/create.html', context)

@login_required 
def mercy_time_index_view(request):
    
    if request.user.is_superuser == True:

        if request.method == 'POST':
            form = global_forms.SuperUserSearchForms(request.POST)
            if form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization']
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']

                mercy_time_list = mercy_time_models.MercyTime.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)

                page = request.GET.get('page', 1)
                paginator = Paginator( mercy_time_list, 10)
                try:
                    mercy_time_list = paginator.page(page)
                except PageNotAnInteger:
                    mercy_time_list = paginator.page(1)
                except EmptyPage:
                    mercy_time_list = paginator.page(paginator.num_pages)
                context = {
                    'mercy_time_list':mercy_time_list,
                    'form': form
                }
                return render(request,'payroll/mercy_time//index.html',context)
        else:
            form = global_forms.SuperUserSearchForms()
            context={
                'form': form
            }
        return render(request,'payroll/mercy_time/index.html',context)
    elif request.user.user_type=='Mother_Organization_admin':

        if request.method == 'POST':
            form = global_forms.MotherAdminSearchForms(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            if form.is_valid():
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']

                mercy_time_list = mercy_time_models.MercyTime.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)

                page = request.GET.get('page', 1)
                paginator = Paginator( mercy_time_list, 10)
                try:
                    mercy_time_list = paginator.page(page)
                except PageNotAnInteger:
                    mercy_time_list = paginator.page(1)
                except EmptyPage:
                    mercy_time_list = paginator.page(paginator.num_pages)
                context = {
                    'mercy_time_list':mercy_time_list,
                    'form': form
                }
                return render(request,'payroll/mercy_time//index.html',context)
        else:
            form = global_forms.MotherAdminSearchForms()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            context={
                'form': form
            }
        return render(request,'payroll/mercy_time/index.html',context)
    elif request.user.user_type=='Sister_Organization_admin':

        if request.method == 'POST':
            form = global_forms.SisterAdminSearchForms(request.POST)
            if form.is_valid():
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']

                mercy_time_list = mercy_time_models.MercyTime.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id, branch__id = branch_id.id)

                page = request.GET.get('page', 1)
                paginator = Paginator( mercy_time_list, 10)
                try:
                    mercy_time_list = paginator.page(page)
                except PageNotAnInteger:
                    mercy_time_list = paginator.page(1)
                except EmptyPage:
                    mercy_time_list = paginator.page(paginator.num_pages)
                context = {
                    'mercy_time_list':mercy_time_list,
                    'form': form
                }
                return render(request,'payroll/mercy_time//index.html',context)
        else:
            form = global_forms.SisterAdminSearchForms()
            context={
                'form': form
            }
        return render(request,'payroll/mercy_time/index.html',context)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        
        mercy_time_list = mercy_time_models.MercyTime.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id, branch__id = request.user.branch.id)
        page = request.GET.get('page', 1)
        paginator = Paginator( mercy_time_list, 10)
        try:
            mercy_time_list = paginator.page(page)
        except PageNotAnInteger:
            mercy_time_list = paginator.page(1)
        except EmptyPage:
            mercy_time_list = paginator.page(paginator.num_pages)
        context = {
            'mercy_time_list':mercy_time_list,
            'form': form
        }
        return render(request,'payroll/mercy_time//index.html',context)



@login_required 
def mercy_time_update_view(request,pk):
    mercy_time_list = mercy_time_models.MercyTime.objects.get(id=pk)
    if request.method == "POST":
        if request.user.is_superuser==True:
            form = mercy_time_forms.SuperUserMercyTimeForm(request.POST,instance = mercy_time_list)

            if form.is_valid():
                post = form.save(commit=False)
                post.save()
                messages.success(request, 'Mery Time updated !!')
                return HttpResponseRedirect(reverse('mercy-time-index'))
            else:
                print("form invalid")      
    else:
        if request.user.is_superuser==True:
            form = mercy_time_forms.SuperUserMercyTimeForm(instance = mercy_time_list)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mercy_time_list.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=mercy_time_list.sister_organization.id)
            context = {'form': form}
    context={
        'form':form
    }
    return render(request,'payroll/mercy_time/update.html',context)

def mercy_time_delete_view(request,pk):
    mercy_time_list = get_object_or_404(mercy_time_models.MercyTime, id = pk)
    mercy_time_list.delete()
    messages.success(request, 'Mercy Time deleted !!')
    return HttpResponseRedirect(reverse('mercy-time-index'))
