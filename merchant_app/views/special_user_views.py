from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import style_models, merchant_team_user_models, merchant_team_models, fabric_models, accessory_models,wash_models,embroidery_models,print_models,cm_models,commercial_and_other_models, material_test_models
from hr_app.models import department_models
from ..forms import style_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from datetime import datetime 
from datetime import date, timedelta
from datetime import datetime
from registration_app.models import user_models
from django.forms import modelformset_factory
from ..models import merchant_team_models
from ..forms import special_user_forms

@login_required
def merchant_special_user_views(request):
    if request.user.special_users and user_models.SpecialUserRoles.objects.filter(user=request.user,module='merchant'):
            teams = merchant_team_models.MerchantTeams.objects.all()
            TeamUserCreateFormset = modelformset_factory(merchant_team_models.MerchantTeams,special_user_forms.SpecialTeamUserCreateForm,extra=0)
            team_user_create_formset = TeamUserCreateFormset(queryset=teams,prefix='team_user_create_formset')
            current_user_status ={}
            current_roles = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user)
            special_user_form = special_user_forms.SpecialuserForm()
            is_mother_admin_role = False
            is_management_user_role=False
            if request.user.marchant_user_type=="merchant_mother_admin":
                is_mother_admin_role=True
            try:
                user_models.ManagementUsers.objects.get(user=request.user)
                is_management_user_role=True

            except:
                is_management_user_role=False


            
            current_user_status['user']=request.user
            current_user_status['role'] = current_roles
            current_user_status['is_management_user_role'] = is_management_user_role
            current_user_status['is_mother_admin_role'] =  is_mother_admin_role

            if request.method=="POST":
                team_user_create_formset = TeamUserCreateFormset(request.POST,prefix='team_user_create_formset')
                special_user_form = special_user_forms.SpecialuserForm(request.POST)
                if team_user_create_formset.is_valid() and special_user_form.is_valid():
                    flag = 0
                    management_flag = 0
                    is_team_admin_flag =0
                    is_reg_user_flag =0
                    request.user.marchant_user_type = 'merchant_not_user'
                    request.user.save()

                    if special_user_form.cleaned_data['is_mother_admin'] == True:
                        request.user.marchant_user_type = 'merchant_mother_admin'
                        request.user.save()
                        flag =1
                        management_flag = 1
                        user_models.ManagementUsers.objects.filter(user=request.user).delete()


                    if special_user_form.cleaned_data['is_management_user'] == True:
                        flag =1
                        management_flag = 1

                        # request.user.marchant_user_type = 'merchant_mother_admin'
                        # request.user.save()

                        try:
                            user = user_models.ManagementUsers.objects.create(user=request.user)
                        except:
                            messages.warning(request,'User Already in Management User')
                            pass
                
                    

                        flag=1
                    if special_user_form.cleaned_data['is_mother_admin'] == False and special_user_form.cleaned_data['is_management_user'] == False:
                        for form in team_user_create_formset:
                            is_team_admin = form.cleaned_data['is_team_admin']
                            is_team_reg_user = form.cleaned_data['is_team_reg_user']
                            if is_team_admin == True or is_team_reg_user==True:
                                flag=1
                                break
                        #check if two modes(admin, reg_user) selected at a time
                        for form in team_user_create_formset:
                            is_team_admin = form.cleaned_data['is_team_admin']
                            is_team_reg_user = form.cleaned_data['is_team_reg_user']
                            if is_team_admin == True :
                                is_team_admin_flag = 1
                                
                            if is_team_reg_user ==True:
                                is_reg_user_flag =1
                            if is_team_admin_flag == 1 and is_reg_user_flag == 1:
                                messages.error(request, "Can not assign two type of role at a time")
                                return redirect('merchant_special_user_create')

                                

                            # if atleast one is true then delete the prev all
                    if flag ==1:
                        merchant_team_users = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user)
                        for item in merchant_team_users:
                            try:
                                item.delete()
                            except Exception as e:
                                messages.error(request, "Previous User Team Can be deleted.Error {}".format(e))

                    # _____DELETE COMPLETED____


                if management_flag==1:
                    messages.success(request, "User Role is Switched")
                    return redirect('merchant_special_user_create')
                    

                
                elif team_user_create_formset.is_valid():
                    for form in team_user_create_formset:
                        team = form.cleaned_data['id']
                        is_team_admin = form.cleaned_data['is_team_admin']
                        is_team_reg_user = form.cleaned_data['is_team_reg_user']

                        if is_team_admin == True:
                            user_models.ManagementUsers.objects.filter(user=request.user).delete()

                            request.user.marchant_user_type = 'merchant_team_admin'
                            request.user.save()
                            if merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user,team=team).exists():
                                merchant_team_users = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user).update(user_type='merchant_team_admin') 

                            try:
                                merchant_team_user_models.MerchantTeamsUsers.objects.create(mother_organization=team.department.mother_organization,sister_organization=team.department.sister_organization,branch=team.department.branch,department=team.department,team=team,user=request.user,user_type='merchant_team_admin')
                            

                            except Exception as e:
                                messages.error(request, "Previous Object Already Exists.Error {}".format(e))
                                pass

                        elif is_team_reg_user == True:
                            user_models.ManagementUsers.objects.filter(user=request.user).delete()

                            request.user.marchant_user_type = 'merchant_team_regular_user'
                            request.user.save()
                            if merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user,team=team).exists():
                                merchant_team_users = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user).update(user_type='merchant_team_regular_user') 

                            try:
                                merchant_team_user_models.MerchantTeamsUsers.objects.create(mother_organization=team.department.mother_organization,sister_organization=team.department.sister_organization,branch=team.department.branch,department=team.department,team=team,user=request.user,user_type='merchant_team_regular_user')
                            

                            except Exception as e:
                                messages.error(request, "Previous Object Already Exists.Error {}".format(e))
                                pass

                    messages.success(request, "Team User Role is Switched !!")
                    
                    return redirect('merchant_special_user_create')
                            
                else:   
                    print(team_user_create_formset.errors)



            
            context = {
                'team_user_create_formset':team_user_create_formset,
                'current_roles':current_user_status,
                'special_user_form':special_user_form,
                
            }
            return render(request,'merchant_app/special_user/create.html',context)

    else:
            return render(request, 'permission_app/permission_denied/merchant_index.html')

