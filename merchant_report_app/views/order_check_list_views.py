from ..forms import global_forms
from django.shortcuts import render,redirect, get_object_or_404
from merchant_app.models import procurement_models,fabric_models,merchant_team_models,accessory_models,wash_models,lot_number_models,merchant_team_user_models,style_models,purchase_order_models,material_approvals_models
from django.contrib.auth.decorators import login_required
from django.db.models import Sum,F
from django.shortcuts import redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from . import global_function
from django.http import HttpResponse
from datetime import date
import datetime
from mother_organization_app.models import branch_models
from sample_app.models import sample_models, sample_size_quantity_models, fabric_samples_models, accessory_samples_models, print_sample_models, wash_sample_models, embroidery_sample_models

@login_required
def orderchecklist_report_views(request):
    form=global_forms.OrderCheckListReportForm()
    if request.method == 'POST':
        form=global_forms.OrderCheckListReportForm(request.POST)
        if form.is_valid():
            style_id=form.cleaned_data['style']
            print('style',style_id)
            style_obj=style_models.Styles.objects.get(id=style_id.id)
            company_info=branch_models.Branches.objects.get(id=style_obj.branch.id)
            po_info=purchase_order_models.PurchaseOrders.objects.filter(style__id=style_obj.id)
            po_list=[]
            for po in po_info:
                lot_info=lot_number_models.LotNumbers.objects.filter(purchase_number__id=po.id)
                for item in lot_info:
                    lot=[]
                    lot.append(item.lot_number)
                    lot.append(item.quantity)
                    lot.append(item.shipment_date)
                    po_list.append(lot)
            sample = sample_models.Samples.objects.filter(style__id=style_id.id)
            fabric_material_approvals=material_approvals_models.FabricOrderCheckLists.objects.filter(style__id=style_id.id)
            accessory_material_approvals=material_approvals_models.AccessoryOrderCheckLists.objects.filter(style__id=style_id.id)
            context={
                'form':form,
                'style_obj':style_obj,
                'company_info':company_info,
                'po_list':po_list,
                'sample':sample,
                'fabric_material_approvals':fabric_material_approvals,
                'accessory_material_approvals': accessory_material_approvals
            }
            return render(request, 'merchant_app/orderchecklist/index.html',context)
    context={
        'form':form,
    }
    return render(request, 'merchant_app/orderchecklist/index.html',context)