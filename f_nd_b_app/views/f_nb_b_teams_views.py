from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import files_models,f_nb_b_teams_models
from ..forms import f_nb_b_teams_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
# from ..views import global_function
from permission_app.views.permission_function import has_permissions
from hr_app.models import department_models
from accounts_app.models import organization_models,f_nd_b_user_models
from datetime import datetime 
from merchant_app.models import budget_models

@login_required
def team_create_view(request):

    if request.user.is_superuser == True:
        form = f_nb_b_teams_forms.SuperUserTeamCreateForm()
        if request.method == 'POST':
            form = f_nb_b_teams_forms.SuperUserTeamCreateForm(request.POST)
            # print(form.errors)
            if form.is_valid():
                form = form.save(commit=False)
                form.create_by_user=request.user
                form.save()
                messages.success(request, 'Team is Created Successfully!!!')
                return redirect('team-index')
        context = {
            'form': form,
        }
        return render(request, 'f_nd_b_app/team/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def team_index_view(request):
 
    if request.user.is_superuser == True:
        team_list = f_nb_b_teams_models.F_nb_B_Teams.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(team_list, 100)
        try:
            team = paginator.page(page)
        except PageNotAnInteger:
            team = paginator.page(1)
        except EmptyPage:
            team = paginator.page(paginator.num_pages)
            
        context = {
            'team_list':team,
            
        }
        return render(request, 'f_nd_b_app/team/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    



  
@login_required
def team_update_view(request, id):
    if request.user.is_superuser == True:
        get_team = f_nb_b_teams_models.F_nb_B_Teams.objects.get(id=id)
        form = f_nb_b_teams_forms.SuperUserTeamUpdateForm(instance=get_team)
        if request.method == 'POST':
            form = f_nb_b_teams_forms.SuperUserTeamUpdateForm(request.POST, instance=get_team)
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user=request.user
                form.updated_date=datetime.now()
                form.save()
                messages.success(request, 'Team is Updated Successfully!!!')
                return redirect('team-index')
            else:
                print(form.errors)
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/team/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

  
@login_required
def team_details_view(request, id):
    if request.user.is_superuser == True:
        get_team =f_nb_b_teams_models.F_nb_B_Teams.objects.get(id=id)
        context = {
            'get_team': get_team
        }
        return render(request, 'f_nd_b_app/team/details.html', context)
   
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def team_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
   
            selected_team = get_object_or_404(f_nb_b_teams_models.F_nb_B_Teams, id = pk)   
            selected_team.delete()
            messages.success(request, 'Team is Deleted Successfully!!!')
            return redirect('team-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('team-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def search_team_view(request):
    team_name= request.GET.get('team_name')
    team_list = f_nb_b_teams_models.F_nb_B_Teams.objects.filter(name__icontains=team_name)|f_nb_b_teams_models.F_nb_B_Teams.objects.filter(branch__branch__name_en__icontains=team_name)
    return render(request, 'f_nd_b_app/team/search.html', {'team_list': team_list })



@login_required
def team_user_create_view(request):

    if request.user.is_superuser == True:
        form = f_nb_b_teams_forms.SuperUserTeamUserCreateForm()
        form.fields['team'].queryset = f_nb_b_teams_models.F_nb_B_Teams.objects.all().order_by('-id')
        if request.method == 'POST':
            form = f_nb_b_teams_forms.SuperUserTeamUserCreateForm(request.POST)
            # print(form.errors)
            if form.is_valid():
                form = form.save(commit=False)
                form.create_by_user=request.user
                form.save()
                messages.success(request, 'Team User Created Successfully!!!')
                return redirect('team-user-index')
        context = {
            'form': form,
        }
        return render(request, 'f_nd_b_app/team_user/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def team_user_index_view(request):
 
    if request.user.is_superuser == True:
        team_user_list = f_nb_b_teams_models.F_nb_B_TeamUsers.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(team_user_list, 100)
        try:
            team_user = paginator.page(page)
        except PageNotAnInteger:
            team_user = paginator.page(1)
        except EmptyPage:
            team_user = paginator.page(paginator.num_pages)
            
        context = {
            'team_user_list':team_user,
            
        }
        return render(request, 'f_nd_b_app/team_user/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
  
@login_required
def team_user_update_view(request, id):
    if request.user.is_superuser == True:
        get_team_user = f_nb_b_teams_models.F_nb_B_TeamUsers.objects.get(id=id)
        form = f_nb_b_teams_forms.SuperUserTeamUserUpdateForm(instance=get_team_user)
        if request.method == 'POST':
            form = f_nb_b_teams_forms.SuperUserTeamUserUpdateForm(request.POST, instance=get_team_user)
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user=request.user
                form.updated_date=datetime.now()
                form.save()
                messages.success(request, 'Team User Updated Successfully!!!')
                return redirect('team-user-index')
            else:
                print(form.errors)
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/team_user/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def team_user_details_view(request, id):
    if request.user.is_superuser == True:
        get_team_user =f_nb_b_teams_models.F_nb_B_TeamUsers.objects.get(id=id)
        context = {
            'get_team_user': get_team_user
        }
        return render(request, 'f_nd_b_app/team_user/details.html', context)
   
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def team_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
   
            selected_team_user = get_object_or_404(f_nb_b_teams_models.F_nb_B_TeamUsers, id = pk)   
            selected_team_user.delete()
            messages.success(request, 'Team User Deleted Successfully!!!')
            return redirect('team-user-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('team-user-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    



@login_required
def search_team_user_view(request):
    team_user= request.GET.get('team_user')
    team_user_list = f_nb_b_teams_models.F_nb_B_TeamUsers.objects.filter(team__name__icontains=team_user)|f_nb_b_teams_models.F_nb_B_TeamUsers.objects.filter(team__branch__branch__name_en__icontains=team_user)|f_nb_b_teams_models.F_nb_B_TeamUsers.objects.filter(user__username__icontains=team_user)
    return render(request, 'f_nd_b_app/team_user/search.html', {'team_user_list': team_user_list })





@login_required
def management_user_index_view(request):
 
    if request.user.is_superuser == True:
        management_user_list = f_nb_b_teams_models.F_nb_B_ManagementUsers.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(management_user_list, 100)
        try:
            management_user = paginator.page(page)
        except PageNotAnInteger:
            management_user = paginator.page(1)
        except EmptyPage:
            management_user = paginator.page(paginator.num_pages)
            
        context = {
            'management_user_list':management_user,
            
        }
        return render(request, 'f_nd_b_app/management_user/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def management_user_create_view(request):

    if request.user.is_superuser == True:
        form = f_nb_b_teams_forms.SuperUserManagementUserCreateForm()
        if request.method == 'POST':
            form = f_nb_b_teams_forms.SuperUserManagementUserCreateForm(request.POST)
            # print(form.errors)
            if form.is_valid():
                form = form.save(commit=False)
                form.create_by_user=request.user
                form.save()
                messages.success(request, 'Management User Created Successfully!!!')
                return redirect('management-user-index')
        context = {
            'form': form,
        }
        return render(request, 'f_nd_b_app/management_user/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def management_user_update_view(request, id):
    if request.user.is_superuser == True:
        get_management_user = f_nb_b_teams_models.F_nb_B_ManagementUsers.objects.get(id=id)
        form = f_nb_b_teams_forms.SuperUserManagementUserCreateForm(instance=get_management_user)
        if request.method == 'POST':
            form = f_nb_b_teams_forms.SuperUserManagementUserCreateForm(request.POST, instance=get_management_user)
            if form.is_valid():
                form = form.save(commit=False)
                form.updated_by_user=request.user
                form.updated_date=datetime.now()
                form.save()
                messages.success(request, 'Management User Updated Successfully!!!')
                return redirect('management-user-index')
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/management_user/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def management_user_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
   
            selected_management_user = get_object_or_404(f_nb_b_teams_models.F_nb_B_ManagementUsers, id = pk)   
            selected_management_user.delete()
            messages.success(request, 'Management User Deleted Successfully!!!')
            return redirect('management-user-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('management-user-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')