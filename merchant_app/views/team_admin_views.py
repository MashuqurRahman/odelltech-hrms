from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import merchant_team_user_models, registered_department_models, merchant_team_models
from merchant_app.forms import merchant_team_admin_user_forms
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.urls import reverse
from registration_app.models import user_models
from hr_app.models import employee_models

@login_required

def team_admin_user_index_view(request):
    
    if request.user.is_superuser == True:
        team_user_list = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user_type='merchant_team_admin')
            
        context = {
            'team_user_list':team_user_list            
        }

        return render(request,'merchant_app/settings/team_admin_user/index.html',context)
    
@login_required

def team_admin_user_create_view(request):
    
    if request.user.is_superuser == True:
        form = merchant_team_admin_user_forms.MerchantTeamAdminUserFormCreate()
        department_list = registered_department_models.MerchantDepartments.objects.all().values_list('department_id',flat=True)
        employees_user = employee_models.Employees.objects.filter(department__id__in=list(department_list)).values_list('user',flat=True)
        form.fields['user'].queryset = user_models.Users.objects.filter(id__in=list(employees_user)).exclude(marchant_user_type__in =['merchant_team_regular_user','merchant_sister_admin','merchant_mother_admin'])
        
        if request.method == 'POST':
            form = merchant_team_admin_user_forms.MerchantTeamAdminUserFormCreate(request.POST)
            
            if form.is_valid():
                user_id = form.cleaned_data['user']
                department_id = form.cleaned_data['department']
                team_user  = form.save(commit=False)
                team_user.mother_organization=department_id.mother_organization
                team_user.sister_organization=department_id.sister_organization
                team_user.branch=department_id.branch
                team_user.create_by_user=request.user
                team_user.user_type='merchant_team_admin'
                user_models.Users.objects.filter(id=user_id.id).update(marchant_user_type='merchant_team_admin')
                team_user.save()
                messages.success(request, 'Success: Merchant team admin is created!!')
                return redirect('merchant_team_admin_user_index')
            
            else:
                messages.error(request, "Merchant team admin already exists!!")
                return redirect('merchant_team_admin_user_index')
        
        context = {
            'form': form,
        }
        
        return render(request, 'merchant_app/settings/team_admin_user/create.html', context)
    
@login_required

def team_load(request):
    department_id = request.GET.get('department')
    teams = merchant_team_models.MerchantTeams.objects.filter(department__id=department_id).order_by('-id')
    return render(request, 'merchant_app/settings/team_admin_user/load_team.html',{'teams': teams})

@login_required

def merchant_team_admin_delete_view(request,pk):

    try:
        user_admin=merchant_team_user_models.MerchantTeamsUsers.objects.get(id = pk)
        user_models.Users.objects.filter(id=user_admin.user.id).update(marchant_user_type='merchant_not_user')        
        selected_user = get_object_or_404(merchant_team_user_models.MerchantTeamsUsers, id = pk) 
        selected_user.delete()
        messages.success(request, 'Admin user is deleted')
        return redirect('merchant_team_admin_user_index')
    
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('merchant_team_admin_user_index'))
    
@login_required

def search_marchant_Admin_view(request):
    
    if request.user.is_superuser == True:
        team_name= request.GET.get('team_name')
        team_list =  merchant_team_user_models.MerchantTeamsUsers.objects.filter(team__team__icontains=team_name)
    
    return render(request, 'merchant_app/settings/team_admin_user/search.html', {'team_list': team_list })