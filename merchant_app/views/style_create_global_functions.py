# Supportive Functions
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
from django.db import transaction
from ..models import commercial_and_other_models
from . import style_create_global_functions

@login_required
def  initial_style_create(request):
    
    form = style_forms.StyleCreateForm()

    if request.user.is_superuser == True:
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.all()

    elif request.user.marchant_user_type == 'merchant_mother_admin':
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = request.user.mother_organization_id)

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(sister_organization__id = request.user.sister_organization_id)

    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        team_user = list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team__id',flat=True))
        print("Team User IDS", team_user)
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(id__in = team_user)
    style=None
    if request.method == 'POST':
        form = style_forms.StyleCreateForm(request.POST, request.FILES)
        if form.is_valid():
            team_id = form.cleaned_data['team']
            style = form.save(commit=False)
            style.department=team_id.department
            style.entry_provider_user = request.user
            style.create_by_user=request.user
            style.mother_organization=team_id.mother_organization
            style.sister_organization=team_id.sister_organization
            style.branch=team_id.branch
            style.save()
            messages.success(request, 'Success: Style is added successfully!!')
       
            # if form.mode_of_price=='CM' or form.mode_of_price == 'CMPTW':
            #     commercial_and_other_models.CommercialAndOtherCostings.objects.create(style = form,create_by_user = request.user)
        else:
            
            error_messages = []
            for field, errors in form.errors.items():
                for error in errors:
                    error_messages.append(f"{field.capitalize()}: {error}")
            messages.error(request, "Form is invalid. Errors: " + " | ".join(error_messages))
            
    return{'form':form, 'style': style}
    
