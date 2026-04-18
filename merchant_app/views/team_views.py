from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import merchant_team_models
from merchant_app.forms import merchant_team_forms
from django.contrib import messages
from datetime import date
from django.http import HttpResponseRedirect
from django.urls import reverse

@login_required

def team_index_view(request):
    
    if request.user.is_superuser == True or request.user.special_users == True:
        team_list = merchant_team_models.MerchantTeams.objects.all()            
        
        context = {
            'team_list' : team_list          
        }
        
        return render(request,'merchant_app/settings/team/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def team_create_view(request):
    
    if request.user.is_superuser == True or request.user.special_users == True:
        form = merchant_team_forms.MerchantTeamCreationForm()
        
        if request.method == 'POST':
            form = merchant_team_forms.MerchantTeamCreationForm(request.POST)
            
            if form.is_valid():
                department_id=form.cleaned_data['department']
                team = form.save(commit=False)
                team.mother_organization=department_id.mother_organization
                team.sister_organization=department_id.sister_organization
                team.branch=department_id.branch
                team.create_by_user=request.user
                team.save()
                messages.success(request, 'Success: Team is Created!!')
                return redirect('merchant_team_index')
        
        context = {
            'form': form
        }
        
        return render(request, 'merchant_app/settings/team/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def team_update_view(request, id):
    
    if request.user.is_superuser == True or request.user.special_users == True:
        team_instance = merchant_team_models.MerchantTeams.objects.get(id=id)
        form = merchant_team_forms.MerchantTeamCreationForm(instance=team_instance)
        
        if request.method == 'POST':
            form = merchant_team_forms.MerchantTeamCreationForm(request.POST, instance=team_instance)
            
            if form.is_valid():
                team= form.save(commit=False)
                team.updated_by_user=request.user
                team.updated_date=date.today()
                team.save()
                messages.success(request, 'Success:Team is Updated!!')
                return redirect('merchant_team_index')
        
        context = {
            'form': form
        }
        
        return render(request, 'merchant_app/settings/team/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def team_delete_view(request,id):

    try:
        selected_team = get_object_or_404(merchant_team_models.MerchantTeams, id = id) 
        selected_team.delete()
        messages.success(request, 'Team is Deleted!!')
        return redirect('merchant_team_index')
    
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('merchant_team_index'))
    
@login_required

def search_merchant_team_view(request):
    
    if request.user.is_superuser == True or request.user.special_users == True:
        team_name= request.GET.get('team_name')
        team_list = merchant_team_models.MerchantTeams.objects.filter(team__icontains=team_name)|merchant_team_models.MerchantTeams.objects.filter(team_code__icontains=team_name) | merchant_team_models.MerchantTeams.objects.filter(department__department__name_en__icontains=team_name)  | merchant_team_models.MerchantTeams.objects.filter(branch__name_en__icontains=team_name)
    
    return render(request, 'merchant_app/settings/team/search.html', {'team_list': team_list })