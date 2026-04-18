from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import budget_models, merchant_team_models, accessory_models, supplier_models, lot_number_models, accessory_unit_models, fabric_models, fabric_unit_models, wash_models, cm_models
from merchant_app.models import budget_models, merchant_team_models, accessory_models, supplier_models, lot_number_models, accessory_unit_models, fabric_models, fabric_unit_models, wash_models, cm_models, commercial_and_other_models,embroidery_models,print_models
from merchant_app.views import global_function
from merchant_app.forms import budget_forms
from datetime import date
import random
from django.contrib import messages
from django.forms import modelformset_factory
from django.db.models import Sum
from django.http import JsonResponse





wash_in_budget = wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash__budget__id=budget_id).values('consolidated_wash')
washing_cost =wash_models.WashingCosts.objects.filter( style__id = item).exclude(id__in=wash_in_budget)


embroidery_in_budget = embroidery_models.ConsolidatedMergedEmbroideries.objects.filter(consolidated_base_embroidery__budget__id=budget_id).values('consolidated_embroidery')
embroidery_cost =embroidery_models.EmbroideryCosts.objects.filter(style__id = item).exclude(id__in=embroidery_in_budget)



cm_in_budget = cm_models.ConsolidatedMergedCMs.objects.filter(consolidated_base_cm__budget__id=budget_id).values('consolidated_cm')
embroidery_cost =embroidery_models.EmbroideryCosts.objects.filter(style__id = item).exclude(id__in=embroidery_in_budget)




