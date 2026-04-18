    

from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import budget_models, merchant_team_models, style_models, purchase_order_models, accessory_models, fabric_models, lot_number_models, fabric_unit_models, accessory_unit_models,wash_models,embroidery_models,cm_models,print_models,commercial_and_other_models,merchant_team_user_models, supplier_models,material_test_models
from merchant_app.forms import budget_forms,accessory_forms
from merchant_app.forms import budget_forms
from datetime import date
import random
from django.contrib import messages
from django.forms import modelformset_factory
from django.db.models import Sum
from merchant_app.views import global_function
from django.db import IntegrityError
from django.db.models import Q
from registration_app.models import user_models
from django.forms import inlineformset_factory
from django.db import transaction
    


@login_required

def buedget_permission(request,budget_id):
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    return budget

def style_permission(request):
    style_list = []
    if request.user.is_superuser == True:
        style_list = style_models.Styles.objects.all()
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        style_list = style_models.Styles.objects.filter(mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        style_list = style_models.Styles.objects.filter(sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        style_list = style_models.Styles.objects.filter(team__id__in=list(teams))
    
    return style_list