from ..forms import sales_forecasting_forms
from django.shortcuts import render,redirect, get_object_or_404
from merchant_app.models import procurement_models,fabric_models,merchant_team_models,accessory_models,wash_models,lot_number_models,merchant_team_user_models, style_models, cm_models, commercial_and_other_models, print_models, embroidery_models
from django.contrib.auth.decorators import login_required
from django.db.models import Sum,F
from django.shortcuts import redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from . import global_function
from merchant_app.views import global_function as merchat_app_global_function
from django.http import HttpResponse
from datetime import date
import datetime

@login_required
def SalesForecasting_create_views(request):
  form=sales_forecasting_forms.SalesForecastingReportForm()
  if request.user.is_superuser == True:
    lot_number=lot_number_models.LotNumbers.objects.all().order_by('shipment_date')
  elif request.user.marchant_user_type == 'merchant_mother_admin':
    lot_number=lot_number_models.LotNumbers.objects.filter(mother_organization__id = request.user.mother_organization.id).order_by('shipment_date')
  elif request.user.marchant_user_type == 'merchant_sister_admin':
    lot_number=lot_number_models.LotNumbers.objects.filter(sister_organization_id__id=request.user.sister_organization.id).order_by('shipment_date')
  
  elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
    teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
    lot_number=lot_number_models.LotNumbers.objects.filter(purchase_number__style__team__id__in=list(teams)).order_by('shipment_date')
  
  all_lot_number_list=[]
  for lot in lot_number:
    lot_number_list=[]
    lot_number_list.append(lot.purchase_number.style.team)
    lot_number_list.append(lot.shipment_date.year)
    lot_number_list.append(lot.shipment_date.month)
    lot_number_list.append(lot.purchase_number.style.buyer)
    lot_number_list.append(lot.purchase_number.style.style_description)
    lot_number_list.append(lot.purchase_number.style.style_number)
    lot_number_list.append(lot.purchase_number)
    lot_number_list.append(lot.quantity)
    style_id=lot.purchase_number.style.id
    costing_summary =  global_function.costing_summary_calculation(style_id)
    lot_number_list.append(costing_summary['total_cm_cost'])
    lot_number_list.append(lot.shipment_date)
    lot_number_list.append(lot.fri_date)
    po_date=lot.purchase_number.po_receive_date
    if po_date is None:
      po_date=datetime.datetime.now().date()
    current_date=datetime.datetime.now().date()
    if current_date <= po_date:
      lead_time=(lot.shipment_date-current_date)
      if lead_time.days <=0:
        lot_number_list.append(0)
      else:
        lot_number_list.append(lead_time.days)
    else:
      lead_time=(lot.shipment_date-po_date)
      if lead_time.days <=0:
        lot_number_list.append(0)
      else:
        lot_number_list.append(lead_time.days)
    all_lot_number_list.append(lot_number_list)
  if request.method == 'POST':
    form=sales_forecasting_forms.SalesForecastingReportForm(request.POST)
    if form.is_valid():
      lot_number_id=form.cleaned_data['Lot_Number']
      if request.user.is_superuser == True:
        lot_number=lot_number_models.LotNumbers.objects.filter(id=lot_number_id.id).order_by('shipment_date')
      elif request.user.marchant_user_type == 'merchant_mother_admin':
        lot_number=lot_number_models.LotNumbers.objects.filter(mother_organization__id = request.user.mother_organization.id,id=lot_number_id.id).order_by('shipment_date')
      elif request.user.marchant_user_type == 'merchant_sister_admin':
        lot_number=lot_number_models.LotNumbers.objects.filter(sister_organization_id__id=request.user.sister_organization.id,id=lot_number_id.id).order_by('shipment_date')
      elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        lot_number=lot_number_models.LotNumbers.objects.filter(purchase_number__style__team__id__in=list(teams),id=lot_number_id.id).order_by('shipment_date')
      all_lot_number_list=[]
      for lot in lot_number:
        lot_number_list=[]
        lot_number_list.append(lot.purchase_number.style.team)
        lot_number_list.append(lot.shipment_date.year)
        lot_number_list.append(lot.shipment_date.month)
        lot_number_list.append(lot.purchase_number.style.buyer)
        lot_number_list.append(lot.purchase_number.style.style_description)
        lot_number_list.append(lot.purchase_number.style.style_number)
        lot_number_list.append(lot.purchase_number)
        lot_number_list.append(lot.quantity)
        style_id=lot.purchase_number.style.id
        costing_summary =  global_function.costing_summary_calculation(style_id)
        lot_number_list.append(costing_summary['total_cm_cost'])
        lot_number_list.append(lot.shipment_date)
        lot_number_list.append(lot.fri_date)

        all_lot_number_list.append(lot_number_list)
      context={
        'form':form,
        'all_lot_number_list':all_lot_number_list
      }
      return render(request, 'merchant_app/salesForecasting/index.html',context)
  context={
      'form':form,
      'all_lot_number_list':all_lot_number_list
    }
  return render(request, 'merchant_app/salesForecasting/index.html',context)


@login_required
def dxl_costing_report_views(request):
  form = sales_forecasting_forms.DxlStyleForm()
  style_obj = material_obj = trim_obj = cm_obj = packaging_obj = overhead_obj= wash_obj = None 
  ext_material_total = ext_trim_total = total_fob_cost = ext_packaging_total = print_total_cost = emb_total_cost = 0
  combined_trim_print_emb, packaging_item, style_summary = [], [], []

  cm_dozen = 1
  if request.method == "POST":
    form = sales_forecasting_forms.DxlStyleForm(request.POST)
    if form.is_valid():
      style = form.cleaned_data.get('style')
      style_obj = style_models.Styles.objects.get(id=style.id)
      packaging_obj = accessory_models.AccessoryCostings.objects.filter(style__id=style.id, accessory__accesory__types='packaging')
      overhead_obj = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id=style.id)
      wash_obj = wash_models.WashingCosts.objects.filter(style__id=style.id)
      
      order_map = {"Shell": 1, "Pocketing": 2, "Lining": 3}
      material_obj = fabric_models.FabricsCostings.objects.filter(style__id=style.id).order_by('fabric__fabric_application_model__name')
      material_obj = sorted(
        material_obj,
        key=lambda x: order_map.get(getattr(x.fabric.fabric_application_model, 'name',''), 99)
      )

      trim_obj = accessory_models.AccessoryCostings.objects.filter(style__id=style.id, accessory__accesory__types='trim')
      for obj in trim_obj:
          combined_trim_print_emb.append({
              'supplier': obj.accessory.supplier,
              'description': obj.accessory,
              'acc_description': obj.accessory.material_description,
              'unit_cost': obj.cost_per_unit,
              'total_cost': obj.total_cost,
              'consumption': obj.accessory.total_uses
          })
          
      for obj in packaging_obj:
          packaging_item.append({
              'supplier': obj.accessory.supplier,
              'description': obj.accessory,
              'acc_description': obj.accessory.material_description,
              'unit_cost': obj.cost_per_unit,
              'total_cost': obj.total_cost,
              'consumption': obj.accessory.total_uses
          })

      print_objs = print_models.PrintCosts.objects.filter(style__id=style.id)
      for obj in print_objs:
          print_total_cost = obj.print_cost
          combined_trim_print_emb.append({
              'description': obj.print_object,
              'unit_cost': obj.print_cost,
              'total_cost': obj.print_cost,
          })

      emb_objs = embroidery_models.EmbroideryCosts.objects.filter(style__id=style.id)
      for obj in emb_objs:
          emb_total_cost = obj.embroidery_cost
          combined_trim_print_emb.append({
              'description': obj.embroidery,
              'unit_cost': obj.embroidery_cost,
              'total_cost': obj.embroidery_cost,
          })

      cm_obj = cm_models.CMCosts.objects.filter(style__id=style.id)
      for cm in cm_obj:
          cm_dozen = cm.total_cost_per_gmts * 12
      style_summary = merchat_app_global_function.costing_summary_calculation(style.id)
      total_fob_cost = style_summary['fob']

      for obj in material_obj:
        ext_material_total += obj.total_cost
      for obj in trim_obj:
        ext_trim_total += obj.total_cost
      for obj in packaging_obj:
          ext_packaging_total += obj.total_cost

      ext_trim_total = ext_trim_total + print_total_cost + emb_total_cost

  context = {
    'form': form,
    "style_obj": style_obj,
    "material_obj": material_obj,
    "trim_obj": trim_obj,
    "cm_obj": cm_obj,
    "cm_dozen": cm_dozen,
    "packaging_obj": packaging_obj,
    "overhead_obj": overhead_obj,
    "wash_obj": wash_obj,
    "fob": total_fob_cost,
    "combined_items": combined_trim_print_emb,
    "packaging_item": packaging_item,
    "ext_material_total": ext_material_total,
    "ext_trim_total": ext_trim_total,
    "ext_packaging_total": ext_packaging_total,
    'style_summary':style_summary,
  }
  return render(request, 'merchant_app/dxl_costing_report/dxl_costing_report.html', context)