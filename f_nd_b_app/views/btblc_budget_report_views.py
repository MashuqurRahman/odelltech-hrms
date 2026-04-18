from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..forms import back_to_back_forms,f_nd_b_report_forms
from ..models import files_models,back_to_back_models,dummy_sales_contract_models
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Sum
from django.db import models
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.db import IntegrityError
from django.contrib import messages
from django.http import JsonResponse
from permission_app.views.permission_function import has_permissions
from datetime import datetime 
from merchant_app.models import budget_models,btb_opening_request_models,procurement_models,purchase_order_models,supplier_models,fabric_models, pi_upload_models
from django.db import transaction
from accounts_app.models import f_nd_b_user_models
from merchant_app.models import budget_models, fabric_models, pi_upload_models,accessory_models,wash_models
from ..forms import btblc_budget_report_forms
from ..models import back_to_back_models
@login_required
def btblc_budget_report_views(request):
    if request.user.is_superuser == True:
        form =btblc_budget_report_forms.BTBLCBudgetReportForm()
        # file_budget_id=files_models.FileBudgets.objects.all().values_list('file',flat=True)
        # form.fields['file'].queryset=files_models.Files.objects.filter(id__in=list(file_budget_id))
        form.fields['file'].queryset=files_models.Files.objects.filter(file_budget__isnull=False)
        if request.method=="POST":
            form = btblc_budget_report_forms.BTBLCBudgetReportForm(request.POST)
            fabric_lists=[]
            accessory_lists = []
            wash_lists = []
            if form.is_valid():
                budget = form.cleaned_data['budget']
                consolidated_fabrics = fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name = budget)
                for fabric in consolidated_fabrics:
                    supplier_pis = pi_upload_models.SupplierPiFabrics.objects.filter(budgeted_fabric=fabric).order_by('pi__supplier')
                    if not supplier_pis:
                        continue
                    goods_dict = {
                        'goods': fabric
                    }
                    temp_list=[]
                    for pi in supplier_pis:
                        
                        try:
                            btb_lc = back_to_back_models.LCOpenedRequests.objects.get(request__pi=pi.pi).btb_lc
                            lc_info = btb_lc.lc_value
                        except:
                            btb_lc =False
                            lc_info =False
                        
                        temp_list.append({
                            
                            'supplier':pi.pi.supplier,
                            'pi': pi,
                            'btb_lc': btb_lc,
                            'lc_info':lc_info,
                            'opening_due': pi.fabric_pi_value- (lc_info['total_lc_value'] if btb_lc else 0)
                        })
                    goods_dict['details'] = temp_list

                    fabric_lists.append(goods_dict)

                consolidated_accessories = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name = budget)
    
                for accessory in consolidated_accessories:
                    
                    supplier_pis = pi_upload_models.SupplierPIAccessories.objects.filter(budgeted_accessory=accessory).order_by('pi__supplier')

                    if not supplier_pis:
                        continue
                
                    goods_dict = {
                        'goods': accessory
                    }
                    temp_list=[]

                    for pi in supplier_pis:
                    
                        
                        try:
                            btb_lc = back_to_back_models.LCOpenedRequests.objects.get(request__pi=pi.pi).btb_lc
                            lc_info = btb_lc.lc_value
                        except:
                            btb_lc =False
                            lc_info =False
                        
                        temp_list.append({
                            
                            'supplier':pi.pi.supplier,
                            'pi': pi,
                            'btb_lc': btb_lc,
                            'lc_info':lc_info,
                            'opening_due': pi.accessory_pi_value- (lc_info['total_lc_value'] if btb_lc else 0)
                        })
                    goods_dict['details'] = temp_list

                    accessory_lists.append(goods_dict)
                
                context ={
                    'form':form,
                    'fabric_lists': fabric_lists,
                    'budget': budget,
                    'accessory_lists': accessory_lists
                }

                return render(request,'f_nd_b_app/report/btblc_budget_report.html',context)


        context ={
            'form':form,
        
        }

        return render(request,'f_nd_b_app/report/btblc_budget_report.html',context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        form =btblc_budget_report_forms.DeptAdminBTBLCBudgetReportForm(user_obj=user_obj)
        file_budget_id=files_models.FileBudgets.objects.filter(file__department=user_obj.department).values_list('file',flat=True)
        form.fields['file'].queryset=files_models.Files.objects.filter(id__in=list(file_budget_id),department=user_obj.department)
        
        if request.method=="POST":
            form = btblc_budget_report_forms.DeptAdminBTBLCBudgetReportForm(request.POST, user_obj=user_obj)
            fabric_lists=[]
            accessory_lists = []
            wash_lists = []
            if form.is_valid():
                budget = form.cleaned_data['budget']
                consolidated_fabrics = fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name = budget)
                for fabric in consolidated_fabrics:
                    supplier_pis = pi_upload_models.SupplierPiFabrics.objects.filter(budgeted_fabric=fabric).order_by('pi__supplier')
                    if not supplier_pis:
                        continue
                    goods_dict = {
                        'goods': fabric
                    }
                    temp_list=[]
                    for pi in supplier_pis:
                        
                        try:
                            btb_lc = back_to_back_models.LCOpenedRequests.objects.get(request__pi=pi.pi).btb_lc
                            lc_info = btb_lc.lc_value
                        except:
                            btb_lc =False
                            lc_info =False
                        
                        temp_list.append({
                            
                            'supplier':pi.pi.supplier,
                            'pi': pi,
                            'btb_lc': btb_lc,
                            'lc_info':lc_info,
                            'opening_due': pi.fabric_pi_value- (lc_info['total_lc_value'] if btb_lc else 0)
                        })
                    goods_dict['details'] = temp_list

                    fabric_lists.append(goods_dict)

                consolidated_accessories = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name = budget)
    
                for accessory in consolidated_accessories:
                    
                    supplier_pis = pi_upload_models.SupplierPIAccessories.objects.filter(budgeted_accessory=accessory).order_by('pi__supplier')

                    if not supplier_pis:
                        continue
                
                    goods_dict = {
                        'goods': accessory
                    }
                    temp_list=[]

                    for pi in supplier_pis:
                    
                        
                        try:
                            btb_lc = back_to_back_models.LCOpenedRequests.objects.get(request__pi=pi.pi).btb_lc
                            lc_info = btb_lc.lc_value
                        except:
                            btb_lc =False
                            lc_info =False
                        
                        temp_list.append({
                            
                            'supplier':pi.pi.supplier,
                            'pi': pi,
                            'btb_lc': btb_lc,
                            'lc_info':lc_info,
                            'opening_due': pi.accessory_pi_value- (lc_info['total_lc_value'] if btb_lc else 0)
                        })
                    goods_dict['details'] = temp_list

                    accessory_lists.append(goods_dict)
                
                context ={
                    'form':form,
                        'fabric_lists': fabric_lists,
                        'budget': budget,
                        'accessory_lists': accessory_lists
                }

                return render(request,'f_nd_b_app/report/btblc_budget_report.html',context)


        context ={
            'form':form,
        
        }

        return render(request,'f_nd_b_app/report/btblc_budget_report.html',context)
    


@login_required
def ajax_budget_load(request):
    file_id = request.GET.get('file_id')
    file_budgets = files_models.FileBudgets.objects.filter(file__id=file_id)
    context={
        'file_budgets': file_budgets
    }
    return render(request,'f_nd_b_app/report/load_budget.html',context)


