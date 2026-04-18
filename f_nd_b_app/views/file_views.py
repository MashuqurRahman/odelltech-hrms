from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import files_models,f_nb_b_teams_models, back_to_back_models,roman_numbers_models
from ..forms import file_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count, Sum, Q
from collections import defaultdict
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
# from ..views import global_function
from permission_app.views.permission_function import has_permissions
from hr_app.models import department_models
from accounts_app.models import organization_models,f_nd_b_user_models
from datetime import datetime 
from django.core.exceptions import ObjectDoesNotExist
from merchant_app.models import budget_models, sales_contract_models,fabric_models,accessory_models,wash_models,print_models,embroidery_models,supplier_models,material_test_models
from merchant_app.forms import pi_upload_forms
from django.forms import modelformset_factory, inlineformset_factory
from f_nd_b_app.forms import pi_forms
from django.db import transaction, IntegrityError
from django.http import JsonResponse
from django.conf import settings
from accounts_app.models import f_nd_b_user_models
from django.db import IntegrityError
from django.http import HttpResponseForbidden
from merchant_app.views import global_function as merchant_global_function
from django.core.exceptions import ObjectDoesNotExist
from ..views import global_ajax

from datetime import timedelta
from django.utils import timezone
@login_required
def branch_file_budget_load(request):
    branch_id = request.GET.get('branch')
    budget_list=budget_models.BudgetNames.objects.filter(finance_company=branch_id,management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True)
    return render(request, 'f_nd_b_app/file_budget/budget_load.html',{'budget_list':budget_list})



@login_required
def file_create_view(request):
    if request.user.is_superuser:
        SuperUserFileSalesContractFormSet = inlineformset_factory(
            parent_model=files_models.Files,
            model=files_models.FilesSalesContracts,
            form=file_forms.SuperUserFileSalesContractForm,
            extra=1,
            can_delete=True
        )

        if request.method == 'POST':
            form = file_forms.SuperUserFileCreateForm(request.POST, request.FILES)
            sales_contract_formset = SuperUserFileSalesContractFormSet(request.POST, request.FILES)

            if form.is_valid() and sales_contract_formset.is_valid():
                file_instance = form.save(commit=False)
                file_instance.create_by_user = request.user
                file_instance.save()
                
                sales_contract_formset.instance = file_instance
                sales_contract_formset.save()

                messages.success(request, 'Success: File is Created!!')
                return redirect('file-index')
            else:
                print(form.errors)
                print(sales_contract_formset.errors)
        else:
            form = file_forms.SuperUserFileCreateForm()
            sales_contract_formset = SuperUserFileSalesContractFormSet(queryset=files_models.FilesSalesContracts.objects.none())

        context = {
            'form': form,
            'formset': sales_contract_formset,
        }
        return render(request, 'f_nd_b_app/file/create.html', context)
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')

    
    #Dept admin file create 

    if user_obj.user_type == 'dept_admin':
        SuperUserFileSalesContractFormSet = inlineformset_factory(
            parent_model=files_models.Files,
            model=files_models.FilesSalesContracts,
            form=file_forms.SuperUserFileSalesContractForm,
            extra=1,
            can_delete=True
        )
        form = file_forms.DeptAdminFileCreateForm()
        sales_contract_formset = SuperUserFileSalesContractFormSet(queryset=files_models.FilesSalesContracts.objects.none())
        form.fields['team'].queryset = f_nb_b_teams_models.F_nb_B_Teams.objects.filter(department = user_obj.department)
        if request.method == "POST":
            form = file_forms.DeptAdminFileCreateForm(request.POST, request.FILES)
            sales_contract_formset = SuperUserFileSalesContractFormSet(request.POST, request.FILES)
            department = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name = 'f_nd_b')
            if form.is_valid() and sales_contract_formset.is_valid():
                file_instance = form.save(commit=False)
                file_instance.create_by_user = request.user
                file_instance.department = department.department
                file_instance.save()
                
                sales_contract_formset.instance = file_instance
                sales_contract_formset.save()

                messages.success(request, 'Success: File is Created!!')
                return redirect('file-index')
            else:
                print(form.errors)
        context = {
            'form': form,
            'formset': sales_contract_formset,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/file/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def file_index_view(request):
    if request.user.is_superuser == True:
        form = file_forms.CodeForm()
        file_list = files_models.Files.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(file_list, 100)
        try:
            file = paginator.page(page)
        except PageNotAnInteger:
            file = paginator.page(1)
        except EmptyPage:
            file = paginator.page(paginator.num_pages)
            
        context = {
            'file_list':file,
            'form':form,
            
        }
        return render(request, 'f_nd_b_app/file/index.html', context)
    
    try:
        temp_user=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    #Dept User Index

    if temp_user.user_type == 'dept_admin':
        form = file_forms.CodeForm()
        file_list = files_models.Files.objects.filter(department=temp_user.department).order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(file_list, 100)
        try:
            file = paginator.page(page)
        except PageNotAnInteger:
            file = paginator.page(1)
        except EmptyPage:
            file = paginator.page(paginator.num_pages)
        
        context={
            'form': form,
            'file_list': file
        }
        return render(request, 'f_nd_b_app/file/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

  
@login_required
def file_update_view(request,id):
    if  request.user.is_superuser==True:
        get_file = files_models.Files.objects.get(id=id)
        form = file_forms.SuperUserFileUpdateForm(instance=get_file)
        form.fields['bank_branch'].queryset = organization_models.BankBranches.objects.filter(bank=get_file.bank_branch.bank)
        if request.method == 'POST':
            form = file_forms.SuperUserFileUpdateForm(request.POST, request.FILES, instance=get_file)
            
            if form.is_valid():
                
                form = form.save(commit=False)
                form.updated_by_user=request.user
                form.create_by_user=request.user
                
                form.save()
                messages.success(request, 'Success: File is Updated!!')
                return redirect('file-index')
        context = {
            'form': form,
            
        }
        return render(request, 'f_nd_b_app/file/update.html', context)
    
    
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')

    if  user_obj.user_type =='branch_admin':
        id=request.session['file_id']
        code=request.session['code']
        get_file = files_models.Files.objects.get(id=id)
        form = file_forms.BranchUserFileUpdateForm(instance=get_file,initial={'value': get_file.decrypt_value(code),'reserve_value':get_file.decrypt_reserve_value(code)})
        if request.method == 'POST':
            form = file_forms.BranchUserFileUpdateForm(request.POST, request.FILES, instance=get_file)
            print('f',form.errors)
            if form.is_valid():
               
                form = form.save(commit=False)
                form.updated_by_user=request.user
                form.create_by_user=request.user
                form.security_code=code
                form.updated_date=datetime.now()
                form.save()
                messages.success(request, 'Success: File is Updated!!')
                return redirect('file-index')
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/file/update.html', context)

    
    # Dept User Update

    if user_obj.user_type == 'dept_admin':
        get_obj = files_models.Files.objects.get(id=id)
        form = file_forms.DeptAdminFileUpdateForm(instance=get_obj)
        form.fields['bank_branch'].queryset = organization_models.BankBranches.objects.filter(bank=get_obj.bank_branch.bank)
        if request.method == "POST":
            form = file_forms.DeptAdminFileUpdateForm(request.POST, request.FILES, instance=get_obj)
            if form.is_valid():
               
                form = form.save(commit=False)
                form.updated_date = datetime.today()
                form.updated_by_user = request.user
                form.create_by_user = request.user
                form.save()

                messages.success(request, "File Updated Successfully!!!")
                return redirect("file-index")
            else:
                print(form.errors)
        context = {
            'user_obj': user_obj,
            'form': form
        }
        return render(request, 'f_nd_b_app/file/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

from . import global_functions
@login_required
def file_details_view(request,id):
    
    if  request.user.is_superuser==True:
        get_file = files_models.Files.objects.get(id=id)
        file_order_objs = files_models.BacklogBudgets.objects.filter(file=get_file).order_by('order_no')
        all_contexts = []  

        for order in file_order_objs:
            order_details = global_functions.individual_order_report_function(id,order.id)
            lending_details = global_functions.order_that_lend_to_other_orders(order.id)
            
        
            context = {
                'file': order_details['file'],
                'order_no': order_details['order_no'],
                'grouped_data': dict(order_details['grouped_data']),
                'group_totals': dict(order_details['group_totals']),
                'grand_total_costing': order_details['grand_total_costing'] if order_details['grand_total_costing'] else 0,
                'grand_pi_value': order_details['grand_pi_value'],
                'grand_balance': order_details['grand_balance'],
                'actual_balance': order_details['actual_balance'],
                'budget_extra_info':order_details['budget_extra_info'],
                'grand_total_actual_financed':order_details['grand_total_actual_financed'],
                'actual_balance': order_details['actual_balance'],
                'cm':order_details['cm'],
                'profit_margin':order_details['profit_margin'],
                'gmt_qty':order_details['gmt_qty'],
                'total_budget_value':order_details['total_budget_value'],
                'lending_details':lending_details
                
            }
            # print(context)


            all_contexts.append(context)
       
        sales_contracts_list = files_models.FilesSalesContracts.objects.filter(file=get_file.id).order_by('file','-id')



        context = {
            'get_file': get_file,
            'all_contexts':all_contexts,
            'sales_contracts':sales_contracts_list,
        }
        return render(request, 'f_nd_b_app/file/details.html', context)
   
         
    
    try:
        temp_user=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if temp_user.user_type =='branch_admin':
        get_file = files_models.Files.objects.get(id=id)
        file_order_objs = files_models.BacklogBudgets.objects.filter(file=get_file).order_by('order_no')
        all_contexts = []  

        for order in file_order_objs:
            order_details = global_functions.individual_order_report_function(id,order.id)
            lending_details = global_functions.order_that_lend_to_other_orders(order.id)
            
        
            context = {
                'file': order_details['file'],
                'order_no': order_details['order_no'],
                'grouped_data': dict(order_details['grouped_data']),
                'group_totals': dict(order_details['group_totals']),
                'grand_total_costing': order_details['grand_total_costing'] if order_details['grand_total_costing'] else 0,
                'grand_pi_value': order_details['grand_pi_value'],
                'grand_balance': order_details['grand_balance'],
                'actual_balance': order_details['actual_balance'],
                'budget_extra_info':order_details['budget_extra_info'],
                'grand_total_actual_financed':order_details['grand_total_actual_financed'],
                'actual_balance': order_details['actual_balance'],
                'cm':order_details['cm'],
                'profit_margin':order_details['profit_margin'],
                'gmt_qty':order_details['gmt_qty'],
                'total_budget_value':order_details['total_budget_value'],
                'lending_details':lending_details
                
                
            }
            # print(context)


            all_contexts.append(context)
       
        sales_contracts_list = files_models.FilesSalesContracts.objects.filter(file=get_file.id).order_by('file','-id')
        context = {
            'get_file': get_file,
            'all_contexts':all_contexts,
            'sales_contracts':sales_contracts_list
        }
        return render(request, 'f_nd_b_app/file/details.html', context)
    
    elif temp_user.user_type == 'dept_admin':
        get_file = files_models.Files.objects.get(id=id)
        file_order_objs = files_models.BacklogBudgets.objects.filter(file=get_file).order_by('order_no')
        all_contexts = []  

        for order in file_order_objs:
            order_details = global_functions.individual_order_report_function(id,order.id)
            lending_details = global_functions.order_that_lend_to_other_orders(order.id)
           
            
        
            context = {
                'file': order_details['file'],
                'order_no': order_details['order_no'],
                'grouped_data': dict(order_details['grouped_data']),
                'group_totals': dict(order_details['group_totals']),
                'grand_total_costing': order_details['grand_total_costing'] if order_details['grand_total_costing'] else 0,
                'grand_pi_value': order_details['grand_pi_value'],
                'grand_balance': order_details['grand_balance'],
                'actual_balance': order_details['actual_balance'],
                'budget_extra_info':order_details['budget_extra_info'],
                'grand_total_actual_financed':order_details['grand_total_actual_financed'],
                'actual_balance': order_details['actual_balance'],
                'cm':order_details['cm'],
                'profit_margin':order_details['profit_margin'],
                'gmt_qty':order_details['gmt_qty'],
                'total_budget_value':order_details['total_budget_value'],
                'lending_details':lending_details
                
            }
            # print(context)


            all_contexts.append(context)
       
        sales_contracts_list = files_models.FilesSalesContracts.objects.filter(file=get_file.id).order_by('file','-id')
        context = {
            'get_file': get_file,
            'all_contexts':all_contexts,
            'sales_contracts':sales_contracts_list
        }
        return render(request, 'f_nd_b_app/file/details.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def file_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
   
            selected_file = get_object_or_404(files_models.Files, id = pk)   
            selected_file.delete()
            messages.success(request, 'File is Deleted Successfully!!!')
            return redirect('file-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('file-index'))
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type =='branch_admin':
        try:
            selected_file = get_object_or_404(files_models.Files, id = pk)   
            selected_file.delete()
            messages.success(request, 'File is Deleted Successfully!!!')
            return redirect('file-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('file-index'))
    
    # Dept User Delete
    elif user_obj.user_type == 'dept_admin':
        try:
            selected_file = get_object_or_404(files_models.Files, id=pk)
            selected_file.delete()

            messages.success(request, "File is Deleted Successfully!!!")
            return redirect("file-index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("file-index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def search_file_view(request):
    file_name= request.GET.get('file_name', '').strip()
    file_name_words = file_name.split()

    if request.user.is_superuser==True:
        for words in file_name_words:
            file_list = files_models.Files.objects.filter(name__icontains=words)|files_models.Files.objects.filter(bank__name__icontains=words)|files_models.Files.objects.filter(bank_branch__name__icontains=words)|files_models.Files.objects.filter(beneficiary_company__company__name__icontains=words).order_by('-id')
    else:
        try:
            user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            if  user_obj.user_type == 'dept_admin':
                for words in file_name_words:
                    print("TST USER")
                    file_list = files_models.Files.objects.filter(name__icontains=words,department=user_obj.department)|files_models.Files.objects.filter(bank__name__icontains=words,department=user_obj.department)|files_models.Files.objects.filter(bank_branch__name__icontains=words,department=user_obj.department)|files_models.Files.objects.filter(beneficiary_company__company__name__icontains=words,department=user_obj.department).order_by('-id')
                    print("FILE LIST", file_list)

        except:
            file_list = []
    
    print("File List: ", file_list)
    return render(request, 'f_nd_b_app/file/search.html', {'file_list': file_list })


@login_required
def file_budget_create_view(request,forward_budget_id=False):

    if request.user.is_superuser == True:

        form = file_forms.SuperUserFileBudgetCreateForm()
        if forward_budget_id:
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id=forward_budget_id)
            form.fields['budget'].initial = budget_models.BudgetNames.objects.get(id=forward_budget_id)
        else:
    
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True)

        form.fields['file'].queryset = files_models.Files.objects.all().order_by('-id')
        if request.method == 'POST':
            form = file_forms.SuperUserFileBudgetCreateForm(request.POST)
            if form.is_valid():
                sales_contracts = form.cleaned_data['replaced_sales_contracts']
                mdr_sales_contracts = form.cleaned_data['mdr_sales_contracts']
                type = form.cleaned_data['type']
                budget_name = form.cleaned_data['budget']
                file = form.cleaned_data['file']
                order_no = form.cleaned_data['order_no']
                sub_order = form.cleaned_data['sub_order']
                with transaction.atomic():
                    form=form.save(commit=False)
                    form.create_by_user=request.user
                    form.save()
                
                    # for item in sales_contracts:
                    #     files_models.ReplacedSalesContracts.objects.create(sales_contract=item,budget=form)
                    for item in mdr_sales_contracts:
                        files_models.MDRSalesContracts.objects.create(mdr_sales_contract=item, budget=form)
                    if type == 'old_system':
                        budget = budget_models.BudgetNames.objects.get(id=budget_name.id)
                        #_________________________MATERIAL SECTION_________________________
                        materials = merchant_global_function.consolidated_budgeted_materials(budget)
                        grand_total_accessory_cost=materials['grand_total_accessory_cost']
                        total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
                        total_wash_cost=materials['total_wash_cost']
                        total_print_cost=materials['total_print_cost']  
                        total_embroidery_cost=materials['total_embroidery_cost'] 
                        #______________________Style Wise Budget and Quoted Quotation Section___________________
                        final_budget_summary=merchant_global_function.style_wise_final_budget_and_quoted_costing_summary(budget_name.id)
                        style_wise_summary = final_budget_summary['style_wise_summary_list']
                        report_aggregate_data=merchant_global_function.final_budget_report_aggregate_data(budget_name.id,style_wise_summary)
                        total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
                        total_qty=report_aggregate_data['total_gmt_qty'],
                        
                        BacklogBudgets=files_models.BacklogBudgets.objects.create(file=file,order_no=order_no,sub_order=sub_order,budget_name=budget_name,total_value=report_aggregate_data['total_revised_value'],gmt_qty=total_qty[0],budget=budget)
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id=budget_name.id)
                        for fabric in fabric_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=fabric.supplier,good_description=fabric.base_fabric.base_fabric.fabric.fabric,cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,budget=budget,item=int(fabric.id),booking_quantity=fabric.booking_quantity,original_material_type='fabrics')
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=budget_name.id)
                        for accessory in accessory_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=accessory.supplier,good_description=accessory.base_accessory.base_accessory.item,cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,budget=budget,item=int(accessory.id),original_material_type='accessories',booking_quantity=accessory.booking_quantity)
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_name.id)
                        for wash in wash_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=wash.plant,good_description=wash.process_details,cost_per_unit=wash.unit_price,material_type='accessories',budget=budget,item=int(wash.id),original_material_type='wash',booking_quantity=wash.consolidated_base_wash.wash_qty_pc)
                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_name.id)
                        supplier_obj=supplier_models.Suppliers.objects.get(id=174)
                        for item in print_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='print',cost_per_unit=item.print_cost,material_type='accessories',budget=budget,item=int(item.id),original_material_type='print',booking_quantity=item.consolidated_base_print.gmt_qty)
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_name.id)
                        for embroidery in embroidery_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,item=int(embroidery.id),original_material_type='embroidery',booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty)
                            
                messages.success(request, 'File Budget is Created Successfully!!!')
                return redirect('file-budget-index')
        context = {
            'form': form,  
        }
        return render(request, 'f_nd_b_app/file_budget/create.html', context)

    
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

    # Dept User file budget create

    if user_obj.user_type == 'dept_admin':
        form = file_forms.DeptAdminFileBudgetCreateForm(user = request.user)
        form.fields['file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
        if forward_budget_id:
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id=forward_budget_id)
            form.fields['budget'].initial = budget_models.BudgetNames.objects.get(id=forward_budget_id)
        else:
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=True)
        if request.method == "POST":
            form = file_forms.DeptAdminFileBudgetCreateForm(request.POST, user=request.user)
            if form.is_valid():
                sales_contracts = form.cleaned_data['replaced_sales_contracts']
                mdr_sales_contracts = form.cleaned_data['mdr_sales_contracts']
                type = form.cleaned_data['type']
                budget_name = form.cleaned_data['budget']
                file = form.cleaned_data['file']
                order_no = form.cleaned_data['order_no']
                sub_order = form.cleaned_data['sub_order']
                with transaction.atomic():
                    form=form.save(commit=False)
                    form.create_by_user=request.user
                    form.save()
                
                    for item in mdr_sales_contracts:
                        files_models.MDRSalesContracts.objects.create(mdr_sales_contract=item, budget=form,sales_contract=item)
                    if type == 'old_system':
                        budget = budget_models.BudgetNames.objects.get(id=budget_name.id)
                        #_________________________MATERIAL SECTION_________________________
                        materials = merchant_global_function.consolidated_budgeted_materials(budget)
                        grand_total_accessory_cost=materials['grand_total_accessory_cost']
                        total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
                        total_wash_cost=materials['total_wash_cost']
                        total_print_cost=materials['total_print_cost']  
                        total_embroidery_cost=materials['total_embroidery_cost'] 
                        #______________________Style Wise Budget and Quoted Quotation Section___________________
                        final_budget_summary=merchant_global_function.style_wise_final_budget_and_quoted_costing_summary(budget_name.id)
                        style_wise_summary = final_budget_summary['style_wise_summary_list']
                        report_aggregate_data=merchant_global_function.final_budget_report_aggregate_data(budget_name.id,style_wise_summary)
                        total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
                        total_qty=report_aggregate_data['total_gmt_qty'],
           

                        BacklogBudgets=files_models.BacklogBudgets.objects.create(file=file,order_no=order_no,sub_order=sub_order,budget_name=budget_name,total_value=report_aggregate_data['total_revised_value'],gmt_qty=total_qty[0],budget=budget)
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id=budget_name.id)
                        for fabric in fabric_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=fabric.supplier,good_description=fabric.base_fabric.base_fabric.fabric.fabric,cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,budget=budget,item=int(fabric.id),booking_quantity=fabric.booking_quantity)
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=budget_name.id)
                        for accessory in accessory_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=accessory.supplier,good_description=accessory.base_accessory.base_accessory.item,cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,budget=budget,item=int(accessory.id),original_material_type='accessories',booking_quantity=accessory.booking_quantity)
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_name.id)
                        for wash in wash_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=wash.plant,good_description=wash.process_details,cost_per_unit=wash.unit_price,material_type='accessories',budget=budget,item=int(wash.id),original_material_type='wash',booking_quantity=wash.consolidated_base_wash.wash_qty_pc)

                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_name.id)
                        supplier_obj=supplier_models.Suppliers.objects.filter(id=174)
                        for item in print_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='print',cost_per_unit=item.print_cost,material_type='accessories',budget=budget,item=int(item.id),original_material_type='print',booking_quantity=item.consolidated_base_print.gmt_qty)
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_name.id)
                        for embroidery in embroidery_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,item=int(embroidery.id),original_material_type='embroidery',booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty)
                messages.success(request, "File Budget is Created Successfully!!!")
                return redirect("file-budget-index")
            else:
                print(form.errors)
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/file_budget/create.html', context)
    
@login_required
def file_budget_forward_create_view(request,forward_budget_id=False):

    if request.user.is_superuser == True:

        form = file_forms.SuperUserFileBudgetForwardCreateForm()

        MDRSalesContracts=modelformset_factory(files_models.MDRSalesContracts, form=file_forms.MDRSalesContractsForm,extra=0,validate_min=True,min_num=1,)
        if forward_budget_id:
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id=forward_budget_id)
            form.fields['budget'].initial = budget_models.BudgetNames.objects.get(id=forward_budget_id)
        else:
    
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True)

        form.fields['file'].queryset = files_models.Files.objects.all().order_by('-id')
        if request.method == 'POST':
            form = file_forms.SuperUserFileBudgetForwardCreateForm(request.POST)
            if forward_budget_id:
                form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id=forward_budget_id)
                form.fields['budget'].initial = budget_models.BudgetNames.objects.get(id=forward_budget_id)
            else:
                form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=True)
            formset = MDRSalesContracts(request.POST, request.FILES, prefix='formset')
            if form.is_valid() and formset.is_valid():
                budget_name = form.cleaned_data['budget']
                file = form.cleaned_data['file']
                order_no = form.cleaned_data['order_no']
                has_error = False

                # # In-memory balance trackers
                # used_sales_contracts = {}
                # used_mdr_contracts = {}

                # for i, temp_form in enumerate(formset):
                #     sales_contract = temp_form.cleaned_data.get('sales_contract')
                #     replaced_value = temp_form.cleaned_data.get('replaced_value')
                #     mdr_sales_contracts = temp_form.cleaned_data.get('mdr_sales_contract')

                #     # === Sales Contract Check ===
                #     if sales_contract and replaced_value is not None:
                #         sc_id = sales_contract.id
                #         original_balance = sales_contract.sales_contract_balance
                #         used_amount = used_sales_contracts.get(sc_id, 0)
                #         available = original_balance - used_amount
                #         if replaced_value > available:
                #             messages.error(
                #                 request,
                #                 f"Row {i + 1} — Replaced value ({replaced_value}) exceeds available balance for contract "
                #                 f"{sales_contract.sales_contract_number} (${available:.2f} left)"
                #             )
                #             has_error = True
                #         else:
                #             used_sales_contracts[sc_id] = used_amount + replaced_value

                #     # === MDR Sales Contract Check ===
                #     if mdr_sales_contracts and replaced_value is not None:
                #         mdr_id = mdr_sales_contracts.id
                #         original_balance = mdr_sales_contracts.mdr_sales_balance
                #         used_amount = used_mdr_contracts.get(mdr_id, 0)
                #         available = original_balance - used_amount

                #         print("replaced_value", replaced_value)
                #         print("available", available)

                #         if replaced_value > available:
                #             messages.error(
                #                 request,
                #                 f"Row {i + 1} — Replaced value ({replaced_value}) exceeds available balance for contract "
                #                 f"{mdr_sales_contracts.sales_contract_no} (${available:.2f} left)"
                #             )
                #             has_error = True
                #         else:
                #             used_mdr_contracts[mdr_id] = used_amount + replaced_value
                        
                # if has_error:
                #     context = {
                #         'form': form,
                #         'formset': formset,
                #     }
                #     return render(request, 'f_nd_b_app/file_budget/forward_create.html', context)
                with transaction.atomic():
                    form=form.save(commit=False)
                    form.create_by_user=request.user
                    form.save()
                    for temp_form in formset:
                        sales_contracts = temp_form.cleaned_data.get('sales_contract')
                        mdr_sales_contracts = temp_form.cleaned_data.get('mdr_sales_contract')
                        replaced_value = temp_form.cleaned_data.get('replaced_value')
                        document = temp_form.cleaned_data.get('document')
                        files_models.MDRSalesContracts.objects.create(mdr_sales_contract=mdr_sales_contracts, budget=form,replaced_value=replaced_value,sales_contract=sales_contracts,document=document)
                       
                    budget = budget_models.BudgetNames.objects.get(id=budget_name.id)
                    #_________________________MATERIAL SECTION_________________________
                    materials = merchant_global_function.consolidated_budgeted_materials(budget)
                    grand_total_accessory_cost=materials['grand_total_accessory_cost']
                    total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
                    total_wash_cost=materials['total_wash_cost']
                    total_print_cost=materials['total_print_cost']  
                    total_embroidery_cost=materials['total_embroidery_cost'] 
                    #______________________Style Wise Budget and Quoted Quotation Section___________________
                    final_budget_summary=merchant_global_function.style_wise_final_budget_and_quoted_costing_summary(budget_name.id)
                    style_wise_summary = final_budget_summary['style_wise_summary_list']
                    report_aggregate_data=merchant_global_function.final_budget_report_aggregate_data(budget_name.id,style_wise_summary)
                    total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
                    total_qty=report_aggregate_data['total_gmt_qty'],
                    sub_order=roman_numbers_models.RomansNumbers.objects.get(id=1)

                    BacklogBudgets=files_models.BacklogBudgets.objects.create(file=file,order_no=order_no,sub_order=sub_order,budget_name=budget_name,total_value=report_aggregate_data['total_revised_value'],gmt_qty=total_qty[0],budget=budget)
                    fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id=budget_name.id)
                    for fabric in fabric_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=fabric.supplier,good_description=fabric.base_fabric.base_fabric.fabric.fabric,cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,budget=budget,item=int(fabric.id),booking_quantity=fabric.booking_quantity)
                    accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=budget_name.id)
                    for accessory in accessory_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=accessory.supplier,good_description=accessory.base_accessory.base_accessory.item,cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,budget=budget,item=int(accessory.id),original_material_type='accessories',booking_quantity=accessory.booking_quantity)
                    wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_name.id)
                    for wash in wash_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=wash.plant,good_description=wash.process_details,cost_per_unit=wash.unit_price,material_type='accessories',budget=budget,item=int(wash.id),original_material_type='wash',booking_quantity=wash.consolidated_base_wash.wash_qty_pc)

                    print_obj=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_name.id)
                    supplier_obj=supplier_models.Suppliers.objects.get(id=174)
                    for item in print_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='print',cost_per_unit=item.print_cost,material_type='accessories',budget=budget,item=int(item.id),original_material_type='print',booking_quantity=item.consolidated_base_print.gmt_qty)
                    embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_name.id)
                    for embroidery in embroidery_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,item=int(embroidery.id),original_material_type='embroidery',booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty)
                    test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=budget_name.id)
                    for test in test_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,item=int(test.id),original_material_type='material_test',booking_quantity=test.base_test.gmt_qty)
                    grand_total_cm_cost=report_aggregate_data['grand_total_cm_cost']
                    total_gmt_qty=report_aggregate_data['total_gmt_qty']
                    

                    files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets,heading='cm',heading_value=grand_total_cm_cost)
                    files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets,heading='gmt_qty',heading_value=total_gmt_qty)

                    # cm_cost_per_unit=(grand_total_cm_cost/total_gmt_qty)
                    # files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='CM Budget',cost_per_unit=cm_cost_per_unit,material_type='accessories',budget=budget,original_material_type='cm',booking_quantity=total_gmt_qty)
                    
                    grand_total_other_cost=report_aggregate_data['grand_total_other_cost']
                    if grand_total_other_cost > 0 :
                        other_cost_per_unit=(grand_total_other_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Other Budget',cost_per_unit=other_cost_per_unit,material_type='accessories',budget=budget,original_material_type='other',booking_quantity=total_gmt_qty)
                    grand_total_commercial_cost=report_aggregate_data['grand_total_commercial_cost']
                    if grand_total_commercial_cost > 0:
                        commercial_cost_per_unit=(grand_total_commercial_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Commercial Budget',cost_per_unit=commercial_cost_per_unit,material_type='accessories',budget=budget,original_material_type='commercial',booking_quantity=total_gmt_qty)
                    grand_total_courier_cost=report_aggregate_data['grand_total_courier_cost']
                    if grand_total_courier_cost > 0:
                        courier_cost_per_unit=(grand_total_courier_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Courier Budget',cost_per_unit=courier_cost_per_unit,material_type='accessories',budget=budget,original_material_type='courier',booking_quantity=total_gmt_qty)

                    grand_total_profit_cost=report_aggregate_data['grand_total_profit_cost']
                    
                    files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets,heading='profit_margin',heading_value=grand_total_profit_cost)
                    
                        # profit_cost_per_unit=(grand_total_profit_cost/total_gmt_qty)
                        # files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Profit Budget',cost_per_unit=profit_cost_per_unit,material_type='accessories',budget=budget,original_material_type='profit_margin',booking_quantity=total_gmt_qty)
                    grand_total_agent_commision1_cost=report_aggregate_data['grand_total_agent_commision1_cost']
                    if grand_total_agent_commision1_cost > 0:
                        ac1_cost_per_unit=(grand_total_agent_commision1_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Agent Commision1 Budget',cost_per_unit=ac1_cost_per_unit,material_type='accessories',budget=budget,original_material_type='a_c_1',booking_quantity=total_gmt_qty)
                    grand_total_agent_commision2_cost=report_aggregate_data['grand_total_agent_commision2_cost']
                    if grand_total_agent_commision2_cost > 0:
                        ac2_cost_per_unit=(grand_total_agent_commision2_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Agent Commision2 Budget',cost_per_unit=ac2_cost_per_unit,material_type='accessories',budget=budget,original_material_type='a_c_2',booking_quantity=total_gmt_qty)
                    grand_total_freight_cost=report_aggregate_data['grand_total_freight_cost']
                    if grand_total_freight_cost > 0:
                        freight_cost_per_unit=(grand_total_freight_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Freight Budget',cost_per_unit=freight_cost_per_unit,material_type='accessories',budget=budget,original_material_type='freight',booking_quantity=total_gmt_qty)
                    grand_total_insurance_cost=report_aggregate_data['grand_total_insurance_cost']
                    if grand_total_insurance_cost > 0:
                        insurance_cost_per_unit=(grand_total_insurance_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Insurance Budget',cost_per_unit=insurance_cost_per_unit,material_type='accessories',budget=budget,original_material_type='insurance',booking_quantity=total_gmt_qty)
                    grand_total_duty_cost=report_aggregate_data['grand_total_duty_cost']
                    if grand_total_duty_cost > 0:
                        duty_cost_per_unit=(grand_total_duty_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Duty Budget',cost_per_unit=duty_cost_per_unit,material_type='accessories',budget=budget,original_material_type='duty',booking_quantity=total_gmt_qty)
                messages.success(request, 'File Budget is Created Successfully!!!')
                return redirect('budgets_views')
            for i, sub_form in enumerate(formset.forms):
                if sub_form.errors:
                    for field, errors in sub_form.errors.items():
                        for error in errors:
                            messages.error(request, f"Row {i + 1} - {field}: {error}")
        context = {
            'form': form,  

        }
        return render(request, 'f_nd_b_app/file_budget/forward_create.html', context)

    
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

    # Dept User file budget create

    if user_obj.user_type == 'dept_admin':
        form = file_forms.SuperUserFileBudgetForwardCreateForm()
        MDRSalesContracts=modelformset_factory(files_models.MDRSalesContracts, form=file_forms.MDRSalesContractsForm,extra=0,    validate_min=True,min_num=1,)
        form.fields['file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
        if forward_budget_id:
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id=forward_budget_id)
            form.fields['budget'].initial = budget_models.BudgetNames.objects.get(id=forward_budget_id)
        else:
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=True)
        if request.method == "POST":
            form = file_forms.SuperUserFileBudgetForwardCreateForm(request.POST)
            if forward_budget_id:
                form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id=forward_budget_id)
                form.fields['budget'].initial = budget_models.BudgetNames.objects.get(id=forward_budget_id)
            else:
                form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=True)
            formset = MDRSalesContracts(request.POST, request.FILES, prefix='formset')
            if form.is_valid() and formset.is_valid():
                budget_name = form.cleaned_data['budget']
                file = form.cleaned_data['file']
                order_no = form.cleaned_data['order_no']
                # has_error = False
                # used_sales_contracts = {}
                # used_mdr_contracts = {}

                # for i, temp_form in enumerate(formset):
                #     sales_contract = temp_form.cleaned_data.get('sales_contract')
                #     replaced_value = temp_form.cleaned_data.get('replaced_value')
                #     mdr_sales_contracts = temp_form.cleaned_data.get('mdr_sales_contract')
                #     if sales_contract and replaced_value is not None:
                #         sc_id = sales_contract.id
                #         original_balance = sales_contract.sales_contract_balance
                #         used_amount = used_sales_contracts.get(sc_id, 0)
                #         available = original_balance - used_amount

                #         if replaced_value > available:
                #             messages.error(
                #                 request,
                #                 f"Row {i + 1} — Replaced value ({replaced_value}) exceeds available balance for contract "
                #                 f"{sales_contract.sales_contract_number} (${available:.2f} left)"
                #             )
                #             has_error = True
                #         else:
                #             used_sales_contracts[sc_id] = used_amount + replaced_value

                #     # === MDR Sales Contract Check ===
                #     if mdr_sales_contracts and replaced_value is not None:
                #         mdr_id = mdr_sales_contracts.id
                #         original_balance = mdr_sales_contracts.mdr_sales_balance
                #         used_amount = used_mdr_contracts.get(mdr_id, 0)
                #         available = original_balance - used_amount

                #         if replaced_value > available:
                #             messages.error(
                #                 request,
                #                 f"Row {i + 1} — Replaced value ({replaced_value}) exceeds available balance for contract "
                #                 f"{mdr_sales_contracts.sales_contract_no} (${available:.2f} left)"
                #             )
                #             has_error = True
                #         else:
                #             used_mdr_contracts[mdr_id] = used_amount + replaced_value
                        
                # if has_error:
                #     context = {
                #         'form': form,
                #         'formset': formset,
                #         'user_obj': user_obj
                #     }
                #     return render(request, 'f_nd_b_app/file_budget/forward_create.html', context)
                with transaction.atomic():
                    form=form.save(commit=False)
                    form.create_by_user=request.user
                    form.save()
                    print('temp_form',len(formset))
                    for temp_form in formset:
                        
                        sales_contracts = temp_form.cleaned_data.get('sales_contract')
                        mdr_sales_contracts = temp_form.cleaned_data.get('mdr_sales_contract')
                        replaced_value = temp_form.cleaned_data.get('replaced_value')
                        document = temp_form.cleaned_data.get('document')
                        files_models.MDRSalesContracts.objects.create(mdr_sales_contract=mdr_sales_contracts, budget=form,replaced_value=replaced_value,sales_contract=sales_contracts,document=document)
                      
                    budget = budget_models.BudgetNames.objects.get(id=budget_name.id)
                    #_________________________MATERIAL SECTION_________________________
                    materials = merchant_global_function.consolidated_budgeted_materials(budget)
                    grand_total_accessory_cost=materials['grand_total_accessory_cost']
                    total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
                    total_wash_cost=materials['total_wash_cost']
                    total_print_cost=materials['total_print_cost']  
                    total_embroidery_cost=materials['total_embroidery_cost'] 
                    #______________________Style Wise Budget and Quoted Quotation Section___________________
                    final_budget_summary=merchant_global_function.style_wise_final_budget_and_quoted_costing_summary(budget_name.id)
                    style_wise_summary = final_budget_summary['style_wise_summary_list']
                    report_aggregate_data=merchant_global_function.final_budget_report_aggregate_data(budget_name.id,style_wise_summary)
                    total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
                    total_qty=report_aggregate_data['total_gmt_qty'],
                    sub_order=roman_numbers_models.RomansNumbers.objects.get(id=1)

                    BacklogBudgets=files_models.BacklogBudgets.objects.create(file=file,order_no=order_no,sub_order=sub_order,budget_name=budget_name,total_value=report_aggregate_data['total_revised_value'],gmt_qty=total_qty[0],budget=budget)
                    fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id=budget_name.id)
                    for fabric in fabric_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=fabric.supplier,good_description=fabric.base_fabric.base_fabric.fabric.fabric,cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,budget=budget,item=int(fabric.id),booking_quantity=fabric.booking_quantity)
                    accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=budget_name.id)
                    for accessory in accessory_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=accessory.supplier,good_description=accessory.base_accessory.base_accessory.item,cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,budget=budget,item=int(accessory.id),original_material_type='accessories',booking_quantity=accessory.booking_quantity)
                    wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_name.id)
                    for wash in wash_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=wash.plant,good_description=wash.process_details,cost_per_unit=wash.unit_price,material_type='accessories',budget=budget,item=int(wash.id),original_material_type='wash',booking_quantity=wash.consolidated_base_wash.wash_qty_pc)

                    print_obj=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_name.id)
                    supplier_obj=supplier_models.Suppliers.objects.get(id=174)
                    for item in print_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='print',cost_per_unit=item.print_cost,material_type='accessories',budget=budget,item=int(item.id),original_material_type='print',booking_quantity=item.consolidated_base_print.gmt_qty)
                    embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_name.id)
                    for embroidery in embroidery_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,item=int(embroidery.id),original_material_type='embroidery',booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty)
                    test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=budget_name.id)
                    for test in test_obj:
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,item=int(test.id),original_material_type='material_test',booking_quantity=test.base_test.gmt_qty)

                    grand_total_cm_cost=report_aggregate_data['grand_total_cm_cost']
                    total_gmt_qty=report_aggregate_data['total_gmt_qty']
                    
                    files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets,heading='cm',heading_value=grand_total_cm_cost)
                    files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets,heading='gmt_qty',heading_value=total_gmt_qty)


                        # cm_cost_per_unit=(grand_total_cm_cost/total_gmt_qty)
                        # files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='CM Budget',cost_per_unit=cm_cost_per_unit,material_type='accessories',budget=budget,original_material_type='cm',booking_quantity=total_gmt_qty)
                    grand_total_other_cost=report_aggregate_data['grand_total_other_cost']
                    if grand_total_other_cost > 0 :
                        other_cost_per_unit=(grand_total_other_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Other Budget',cost_per_unit=other_cost_per_unit,material_type='accessories',budget=budget,original_material_type='other',booking_quantity=total_gmt_qty)
                    grand_total_commercial_cost=report_aggregate_data['grand_total_commercial_cost']
                    if grand_total_commercial_cost > 0:
                        commercial_cost_per_unit=(grand_total_commercial_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Commercial Budget',cost_per_unit=commercial_cost_per_unit,material_type='accessories',budget=budget,original_material_type='commercial',booking_quantity=total_gmt_qty)
                    grand_total_courier_cost=report_aggregate_data['grand_total_courier_cost']
                    if grand_total_courier_cost > 0:
                        courier_cost_per_unit=(grand_total_courier_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Courier Budget',cost_per_unit=courier_cost_per_unit,material_type='accessories',budget=budget,original_material_type='courier',booking_quantity=total_gmt_qty)
                    grand_total_profit_cost=report_aggregate_data['grand_total_profit_cost']
                   
                    files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets,heading='profit_margin',heading_value=grand_total_profit_cost)
                    
                        # profit_cost_per_unit=(grand_total_profit_cost/total_gmt_qty)
                        # files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Profit Budget',cost_per_unit=profit_cost_per_unit,material_type='accessories',budget=budget,original_material_type='profit_margin',booking_quantity=total_gmt_qty)
                    grand_total_agent_commision1_cost=report_aggregate_data['grand_total_agent_commision1_cost']
                    if grand_total_agent_commision1_cost > 0:
                        ac1_cost_per_unit=(grand_total_agent_commision1_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Agent Commision1 Budget',cost_per_unit=ac1_cost_per_unit,material_type='accessories',budget=budget,original_material_type='a_c_1',booking_quantity=total_gmt_qty)
                    grand_total_agent_commision2_cost=report_aggregate_data['grand_total_agent_commision2_cost']
                    if grand_total_agent_commision2_cost > 0:
                        ac2_cost_per_unit=(grand_total_agent_commision2_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Agent Commision2 Budget',cost_per_unit=ac2_cost_per_unit,material_type='accessories',budget=budget,original_material_type='a_c_2',booking_quantity=total_gmt_qty)
                    grand_total_freight_cost=report_aggregate_data['grand_total_freight_cost']
                    if grand_total_freight_cost > 0:
                        freight_cost_per_unit=(grand_total_freight_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Freight Budget',cost_per_unit=freight_cost_per_unit,material_type='accessories',budget=budget,original_material_type='freight',booking_quantity=total_gmt_qty)
                    grand_total_insurance_cost=report_aggregate_data['grand_total_insurance_cost']
                    if grand_total_insurance_cost > 0:
                        insurance_cost_per_unit=(grand_total_insurance_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Insurance Budget',cost_per_unit=insurance_cost_per_unit,material_type='accessories',budget=budget,original_material_type='insurance',booking_quantity=total_gmt_qty)
                    grand_total_duty_cost=report_aggregate_data['grand_total_duty_cost']
                    if grand_total_duty_cost > 0:
                        duty_cost_per_unit=(grand_total_duty_cost/total_gmt_qty)
                        files_models.BacklogBudgetCosting.objects.create(parent_file=file,order_no=BacklogBudgets,supplier=	supplier_obj,good_description='Duty Budget',cost_per_unit=duty_cost_per_unit,material_type='accessories',budget=budget,original_material_type='duty',booking_quantity=total_gmt_qty)
                messages.success(request, "File Budget is Created Successfully!!!")
                return redirect("budgets_views")
            else:
                for i, sub_form in enumerate(formset.forms):
                    if sub_form.errors:
                        for field, errors in sub_form.errors.items():
                            for error in errors:
                                messages.error(request, f"Row {i + 1} - {field}: {error}")
        context = {
            'form': form,
            'formset': MDRSalesContracts,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/file_budget/forward_create.html', context)
    

    
    


@login_required
def file_budget_index_view(request):
    if request.user.is_superuser == True:
        file_list = files_models.FileBudgets.objects.all().order_by('-file_id','order_no','-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(file_list, 100)
        try:
            file = paginator.page(page)
        except PageNotAnInteger:
            file = paginator.page(1)
        except EmptyPage:
            file = paginator.page(paginator.num_pages)
            
        context = {
            'file_list':file,
        }
        return render(request, 'f_nd_b_app/file_budget/index.html', context)
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
        print('user_obj',user_obj.user_type)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type =='branch_admin':    
        file_list = files_models.FileBudgets.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(file_list, 100)
        try:
            file = paginator.page(page)
        except PageNotAnInteger:
            file = paginator.page(1)
        except EmptyPage:
            file = paginator.page(paginator.num_pages)
            
        context = {
            'file_list':file,
            
        }
        return render(request, 'f_nd_b_app/file_budget/index.html', context)
    
    # Dept Admin File Budget index
    elif user_obj.user_type == 'dept_admin':
        file_id = files_models.Files.objects.filter(department=user_obj.department).values_list('name', flat=True)
        file_list = files_models.FileBudgets.objects.filter(file__name__in=list(file_id)).order_by('-file_id','order_no','-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(file_list, 100)
        try:
            file = paginator.page(page)
        except PageNotAnInteger:
            file = paginator.page(1)
        except EmptyPage:
            file = paginator.page(paginator.num_pages)

        context ={
            'file_list': file,
        }
        return render(request, 'f_nd_b_app/file_budget/index.html', context)


    elif user_obj.user_type == 'team_user':  
        # user=request.user
        # team_user=f_nb_b_teams_models.F_nb_B_TeamUsers.objects.get(user=user)
        file_list = files_models.FileBudgets.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(file_list, 100)
        try:
            file = paginator.page(page)
        except PageNotAnInteger:
            file = paginator.page(1)
        except EmptyPage:
            file = paginator.page(paginator.num_pages)
            
        context = {
            'file_list':file,
            
        }
        return render(request, 'f_nd_b_app/file_budget/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def file_budget_details_view(request, id):
    if request.user.is_superuser == True:
        get_file = files_models.FileBudgets.objects.get(id=id)
        mdr_SalesContracts_obj=files_models.MDRSalesContracts.objects.filter(budget=get_file)
        context = {
            'get_file': get_file,

            'mdr_SalesContracts_obj':mdr_SalesContracts_obj,
        }
        return render(request, 'f_nd_b_app/file_budget/details.html', context)

    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type =='dept_admin':   
        get_file = files_models.FileBudgets.objects.get(id=id)
        mdr_SalesContracts_obj=files_models.MDRSalesContracts.objects.filter(budget=get_file)
        context = {
            'get_file': get_file,

            'mdr_SalesContracts_obj':mdr_SalesContracts_obj,
        }
        return render(request, 'f_nd_b_app/file_budget/details.html', context)
    elif user_obj.user_type == 'team_user':  
        get_file = files_models.FileBudgets.objects.get(id=id)
        context = {
            'get_file': get_file
        }
        return render(request, 'f_nd_b_app/file_budget/details.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def file_budget_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            with transaction.atomic():
                selected_file = get_object_or_404(files_models.FileBudgets, id = pk)  
                selected_costing=files_models.BacklogBudgetCosting.objects.filter(parent_file=selected_file.file,budget=selected_file.budget).delete()
                selected_budget= get_object_or_404(files_models.BacklogBudgets,file=selected_file.file,budget=selected_file.budget)
                selected_budget.delete()
              
                selected_file.delete()
                messages.success(request, 'File Budget is Deleted')
                return redirect('budgets_views')
        except Exception as e:
            messages.error(request, 'Delete is not possible. Error {}'.format(e))
            return HttpResponseRedirect(reverse('budgets_views'))
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type =='branch_admin' or user_obj.user_type == 'dept_admin':
        try:
            with transaction.atomic():
                selected_file = get_object_or_404(files_models.FileBudgets, id = pk)  
                selected_costing=files_models.BacklogBudgetCosting.objects.filter(parent_file=selected_file.file,budget=selected_file.budget).delete()
                selected_budget= get_object_or_404(files_models.BacklogBudgets,file=selected_file.file,budget=selected_file.budget)
                selected_budget.delete()
              
                selected_file.delete()
                messages.success(request, 'File Budget is Deleted')
                return redirect('budgets_views')
        except:
            messages.error(request, 'Delete is not possible.')
            return HttpResponseRedirect(reverse('budgets_views'))
    elif user_obj.user_type == 'team_user':
        try:
   
            with transaction.atomic():
                selected_file = get_object_or_404(files_models.FileBudgets, id = pk)  
                selected_costing=files_models.BacklogBudgetCosting.objects.filter(parent_file=selected_file.file,budget=selected_file.budget).delete()
                selected_budget= get_object_or_404(files_models.BacklogBudgets,file=selected_file.file,budget=selected_file.budget)
                selected_budget.delete()
              
                selected_file.delete()
                messages.success(request, 'File Budget is Deleted')
                return redirect('budgets_views')
        except:
            messages.error(request, 'Delete is not possible. Error {}'.format(e))
            return HttpResponseRedirect(reverse('budgets_views'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def search_file_budget_view(request):
    file_name= request.GET.get('file_name','').strip()
    print(file_name)
    file_name_words = file_name.split()
    if request.user.is_superuser==True:
        for words in file_name_words:
            file_list = files_models.FileBudgets.objects.filter(file__name__icontains=words)|files_models.FileBudgets.objects.filter(branch__branch__name_en__icontains=words)|files_models.FileBudgets.objects.filter(budget__name__icontains=words)|files_models.FileBudgets.objects.filter(order_no__icontains=words).order_by('-file_id','order_no','-id')
    else:
        try:
            user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            if  user_obj.user_type == 'dept_admin':
                for words in file_name_words:
                    file_list = files_models.FileBudgets.objects.filter(file__name__icontains=words, file__department=user_obj.department)|files_models.FileBudgets.objects.filter(branch__branch__name_en__icontains=words,file__department=user_obj.department)|files_models.FileBudgets.objects.filter(budget__name__icontains=words,file__department=user_obj.department)|files_models.FileBudgets.objects.filter(order_no__icontains=words, file__department=user_obj.department).order_by('-file_id','order_no','-id')

        except:
            file_list = []
    
    return render(request, 'f_nd_b_app/file_budget/search.html', {'file_list': file_list })

@login_required
def team_loaf(request):
    file_name= request.GET.get('file_name')
    file_list = files_models.FileBudgets.objects.filter(file__name__icontains=file_name)|files_models.FileBudgets.objects.filter(branch__branch__name_en__icontains=file_name)|files_models.FileBudgets.objects.filter(budget__name__icontains=file_name)
    return render(request, 'f_nd_b_app/file_budget/search.html', {'file_list': file_list })



# File Budgets Update
@login_required
def file_budgets_update_views(request, pk):
    if request.user.is_superuser == True:
        get_budgets = files_models.FileBudgets.objects.get(id=pk)
        beneficiary_company = get_budgets.budget.finance_company
        form = file_forms.SuperUserFileBudgetForwardUpdateForm(instance=get_budgets)        
        form.fields['file'].queryset = files_models.Files.objects.all().order_by('-id')
        management_approved_id=budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True).values_list('id',flat=True)
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id=get_budgets.budget.id)|budget_models.BudgetNames.objects.filter(id__in=list(management_approved_id))
        if request.method == "POST":
            form = file_forms.SuperUserFileBudgetForwardUpdateForm(request.POST, instance=get_budgets)
            if form.is_valid():
                with transaction.atomic():
                    form=form.save(commit=False)
                    form.create_by_user=request.user
                    form.save()
                messages.success(request, 'File Budget Updated Successfully!!!')
                return redirect('budgets_views')
            else:
                print(form.errors)
        context={
            'form': form
        }
        return render(request, 'f_nd_b_app/file_budget/update.html', context)
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    # Dept admin file budget  update

    if user_obj.user_type == "dept_admin":
        get_budgets = files_models.FileBudgets.objects.get(id=pk)
        beneficiary_company = get_budgets.budget.finance_company


        form = file_forms.SuperUserFileBudgetForwardUpdateForm(instance=get_budgets)

        form.fields['file'].queryset = files_models.Files.objects.filter(department=user_obj.department)
        management_approved_id=budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True).values_list('id',flat=True)
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id=get_budgets.budget.id)|budget_models.BudgetNames.objects.filter(id__in=list(management_approved_id))
        if request.method == "POST":
            form = file_forms.SuperUserFileBudgetForwardUpdateForm(request.POST, instance=get_budgets)
            if form.is_valid():

                with transaction.atomic():
                    form=form.save(commit=False)
                    form.create_by_user=request.user
                    form.save()
                  

                messages.success(request, 'File Budget Updated Successfully!!!')
                return redirect('budgets_views')
            else:
                print(form.errors)
        context={
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/file_budget/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def file_sales_contract_create(request,pk):
    if request.user.is_superuser == True:
        file_obj=files_models.Files.objects.get(id=pk)
        form = file_forms.SuperUserFileSalesContractForm()
        if request.method == "POST":
            form = file_forms.SuperUserFileSalesContractForm(request.POST, request.FILES)
            if form.is_valid():
                try:
                    form=form.save(commit=False)
                    form.created_date = datetime.today()
                    form.file = file_obj
                    form.save()
                    messages.success(request, 'Sales Contract Added to File')
                    return redirect('file-details',pk)
                except IntegrityError:
                    messages.error(request, 'This file already has a Sales Contract.')
                    return redirect('file-details', pk)
            else:
                print(form.errors)
        context={
            'form': form,
            
        }
        return render(request, 'f_nd_b_app/file_sales_contract/create.html', context)

    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            file_obj=files_models.Files.objects.get(id=pk)
            form = file_forms.DeptAdminFileSalesContractForm(user_obj=user_obj, current_user=request.user)

            if request.method == "POST":
                form = file_forms.DeptAdminFileSalesContractForm(request.POST, request.FILES, user_obj=user_obj, current_user=request.user)
                if form.is_valid():
                    try:
                        form=form.save(commit=False)
                        form.created_date = datetime.today()
                        form.file = file_obj
                        form.save()

                        messages.success(request, 'Sales Contract Added to File')
                        return redirect('file-details',pk)
                    except IntegrityError:
                        messages.error(request, 'This file already has a Sales Contract.')
                        return redirect('file-details', pk)
                else:
                    print(form.errors)
            context={
                'form': form,
                'user_obj': user_obj
            }
            return render(request, 'f_nd_b_app/file_sales_contract/create.html', context)
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def file_sales_contract_index(request):
    if request.user.is_superuser==True:
        sales_contracts_list = files_models.FilesSalesContracts.objects.all().order_by('file','-id')
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            sales_contracts_list = files_models.FilesSalesContracts.objects.filter(file__department=user_obj.department).order_by('file','-id')

    page = request.GET.get('page', 1)
    paginator = Paginator(sales_contracts_list, 20)
    try:
        sales_contracts = paginator.page(page)
    except PageNotAnInteger:
        sales_contracts = paginator.page(1)
    except EmptyPage:
        sales_contracts = paginator.page(paginator.num_pages)

    context={
        'sales_contracts':sales_contracts
    }
    return render(request, 'f_nd_b_app/file_sales_contract/index.html', context)

@login_required
def search_sales_contract_view(request):
    search_word= request.GET.get('search_id')
    if request.user.is_superuser==True:
        sales_contracts_list = files_models.FilesSalesContracts.objects.filter(file__name__icontains=search_word)|files_models.FilesSalesContracts.objects.filter(sales_contract_number__icontains=search_word).order_by('-id')
    else:
        try:
            user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            if  user_obj.user_type == 'dept_admin':
                sales_contracts_list = files_models.FilesSalesContracts.objects.filter(file__name__icontains=search_word,file__department=user_obj.department)|files_models.FilesSalesContracts.objects.filter(sales_contract_number__icontains=search_word).order_by('-id')
        except:
            sales_contracts_list = []
    
    return render(request, 'f_nd_b_app/file_sales_contract/search.html', {'sales_contracts': sales_contracts_list })
@login_required
def files_sales_contract_delete(request, id):
    try:
        sales_contract = files_models.FilesSalesContracts.objects.get(id=id)
        sales_contract.delete()
        messages.success(request,'Deleted Successfully')
        return redirect('file-details',sales_contract.file.id)
    except:
        messages.error(request, 'Delete is not possible')
        return redirect('file-details',sales_contract.file.id)


@login_required
def file_sales_contract_update(request, id):
    sales_contract = files_models.FilesSalesContracts.objects.get(id=id)
    if request.user.is_superuser == True:
        
        form = file_forms.SuperUserFileSalesContractForm(instance=sales_contract)
        if request.method == "POST":
            form = file_forms.SuperUserFileSalesContractForm(request.POST, request.FILES,instance=sales_contract)
            if form.is_valid():
                form.created_date = datetime.today()
                form.save()
                messages.success(request, 'Sales Contract is Updated Successfully')
                return redirect('file-details',sales_contract.file.id)
            else:
                print(form.errors)
        context={
            'form': form,
            
        }
        return render(request, 'f_nd_b_app/file_sales_contract/update.html', context)

    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            form = file_forms.DeptAdminFileSalesContractForm(user_obj=user_obj, current_user=request.user,instance=sales_contract,)

            if request.method == "POST":
                form = file_forms.DeptAdminFileSalesContractForm(request.POST, request.FILES, user_obj=user_obj, current_user=request.user,instance=sales_contract,)
                if form.is_valid():
                    form.created_date = datetime.today()
                    
                    form.save()

                    messages.success(request, 'Sales Contract is Updated Successfully')
                    return redirect('file-details',sales_contract.file.id)
                else:
                    print(form.errors)
            context={
                'form': form,
                'user_obj': user_obj
            }
            return render(request, 'f_nd_b_app/file_sales_contract/update.html', context)
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def file_sales_contract_revised_create(request,pk,id):
    if request.user.is_superuser==True:
        sales_contract_obj=files_models.FilesSalesContracts.objects.get(id=pk)
        form = file_forms.SuperUserFileSalesContractRevisedForm()
        if request.method == "POST":
            form = file_forms.SuperUserFileSalesContractRevisedForm(request.POST, request.FILES)
            if form.is_valid():
                try:
                    obj = form.save(commit=False) 
                    obj.sales_contract = sales_contract_obj  
                    obj.created_date = datetime.today()  
                    obj.save()
                    messages.success(request, 'Sales Contract Added to Revision')
                    return redirect('file-details',id)
                except IntegrityError:
                    messages.error(request, 'Please Try a Different Revision Number.')
            else:
                print(form.errors)
        context={
            'form': form,
            'sales_contract_obj':sales_contract_obj
            
        }
        return render(request, 'f_nd_b_app/file_sales_contract/revised_create.html', context)
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        sales_contract_obj=files_models.FilesSalesContracts.objects.get(id=pk)
        form = file_forms.SuperUserFileSalesContractRevisedForm()
        if request.method == "POST":
            form = file_forms.SuperUserFileSalesContractRevisedForm(request.POST, request.FILES)
            if form.is_valid():
                try:
                    obj = form.save(commit=False) 
                    obj.sales_contract = sales_contract_obj  
                    obj.created_date = datetime.today()  
                    obj.save()
                    messages.success(request, 'Sales Contract Added to Revision')
                    return redirect('file-details',id)
                except IntegrityError:
                    messages.error(request, 'Please Try a Different Revision Number.')
            else:
                print(form.errors)
        context={
            'form': form,
            'sales_contract_obj':sales_contract_obj,
            'user_obj':user_obj
            
        }
        return render(request, 'f_nd_b_app/file_sales_contract/revised_create.html', context)


@login_required
def file_sales_contract_details_views(request,pk):
    sales_contract_obj=files_models.FilesSalesContracts.objects.get(id=pk)
    sales_contract_Revised_obj=files_models.FilesSalesContractsRevised.objects.filter(sales_contract=sales_contract_obj)
    context={
        'sales_contract_Revised_obj': sales_contract_Revised_obj,
        'sales_contract_obj':sales_contract_obj
        
    }
    return render(request, 'f_nd_b_app/file_sales_contract/details.html', context)




@login_required
def file_sales_contract_revised_update(request,pk,id):
    if request.user.is_superuser==True:
        sales_contract_obj=files_models.FilesSalesContracts.objects.get(id=pk)
        sales_contract_Revised_obj=files_models.FilesSalesContractsRevised.objects.get(id=id)
        form = file_forms.SuperUserFileSalesContractRevisedForm(instance=sales_contract_Revised_obj)
        if request.method == "POST":
            form = file_forms.SuperUserFileSalesContractRevisedForm(request.POST, request.FILES, instance=sales_contract_Revised_obj)
            if form.is_valid():
                try:
                    obj = form.save(commit=False) 
                    obj.sales_contract = sales_contract_obj  
                    obj.created_date = datetime.today()  
                    obj.save()
                    messages.success(request, 'Sales Contract Revised Updated!!')
                    return redirect('file-revised-details', sales_contract_obj.id )
                except IntegrityError:
                    messages.error(request, 'Please Try a Different Revision Number.')
            else:
                print(form.errors)
        context={
            'form': form,
            'sales_contract_obj':sales_contract_obj
            
        }
        return render(request, 'f_nd_b_app/file_sales_contract/revised_update.html', context)
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        sales_contract_obj=files_models.FilesSalesContracts.objects.get(id=pk)
        sales_contract_Revised_obj=files_models.FilesSalesContractsRevised.objects.get(id=id)
        form = file_forms.SuperUserFileSalesContractRevisedForm(instance=sales_contract_Revised_obj)
        if request.method == "POST":
            form = file_forms.SuperUserFileSalesContractRevisedForm(request.POST, request.FILES, instance=sales_contract_Revised_obj)
            if form.is_valid():
                try:
                    obj = form.save(commit=False) 
                    obj.sales_contract = sales_contract_obj  
                    obj.created_date = datetime.today()  
                    obj.save()
                    messages.success(request, 'Sales Contract Revised Updated!!')
                    return redirect('file-revised-details', sales_contract_obj.id )
                except IntegrityError:
                    messages.error(request, 'Please Try a Different Revision Number.')
            else:
                print(form.errors)
        context={
            'form': form,
            'sales_contract_obj':sales_contract_obj,
            'user_obj':user_obj
            
        }
        return render(request, 'f_nd_b_app/file_sales_contract/revised_update.html', context)
@login_required
def file_sales_contract_revised_delete(request,pk,id):
    try:
        sales_contract_obj=files_models.FilesSalesContracts.objects.get(id=pk)
        check_obj=files_models.MDRSalesContracts.objects.filter(sales_contract=sales_contract_obj)
        if check_obj:
            messages.error(request, 'Delete is not possible')
            return redirect('file-revised-details', sales_contract_obj.id )
        else:
            selected_contract_Revised = get_object_or_404(files_models.FilesSalesContractsRevised.objects, id = id)   
            selected_contract_Revised.delete()
        messages.success(request, 'Revision is Deleted Successfully!!!')
        return redirect('file-revised-details', sales_contract_obj.id )
    except:
        messages.error(request, 'Delete is not possible')
        return redirect('file-revised-details', sales_contract_obj.id )

    


@login_required
def file_backlog_budget_index(request):
   
    if request.user.is_superuser==True:
        back_log_file = files_models.BacklogBudgets.all_objects.all().order_by('-file__id','-id')
        context={
                    'back_log_file':back_log_file,
                }
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            back_log_file = files_models.BacklogBudgets.all_objects.filter(file__department=user_obj.department).order_by('-file__id','-id')
            context={
                    'back_log_file':back_log_file,
                    'user_obj':user_obj
                }
    page = request.GET.get('page', 1)
    paginator = Paginator(back_log_file, 20)
    try:
        back_log_file = paginator.page(page)
    except PageNotAnInteger:
        back_log_file = paginator.page(1)
    except EmptyPage:
        back_log_file = paginator.page(paginator.num_pages)

   
    return render(request, 'f_nd_b_app/back_log_file/index.html', context)


@login_required
def create_backlog_budget(request):
    if request.user.is_superuser==True:
        if request.method == "POST":
            form = file_forms.BacklogBudgetsForm(request.POST)
            form.fields['file'].queryset = files_models.Files.objects.all().order_by('-id')
            if form.is_valid():
                form.save()
                messages.success(request, "Backlog Budget created successfully!")
                return redirect("file-backlog-index")  # Redirect to the list view
            else:
                errors = ""
                for field, error_list in form.errors.items():
                    errors += f"{', '.join(error_list)}\n"
                messages.error(request, errors)
        else:
            form = file_forms.BacklogBudgetsForm()
            form.fields['file'].queryset = files_models.Files.objects.all().order_by('-id')
        context = {
            "form": form
        }
        return render(request, "f_nd_b_app/back_log_file/create.html", context)
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        print(user_obj.user_type)
        if user_obj.user_type == "dept_admin":
            if request.method == "POST":
                form = file_forms.BacklogBudgetsForm(request.POST)
                form.fields['file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
                if form.is_valid():
                    form.save()
                    messages.success(request, "Backlog Budget created successfully!")
                    return redirect("file-backlog-index")  # Redirect to the list view
                else:
                    errors = ""
                    for field, error_list in form.errors.items():
                        errors += f"{', '.join(error_list)}\n"
                    messages.error(request, errors)
            else:
                form = file_forms.BacklogBudgetsForm()
                form.fields['file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
            context = {
                "form": form,
                'user_obj':user_obj
            }
            return render(request, "f_nd_b_app/back_log_file/create.html", context)
        

@login_required
def update_backlog_budget(request, pk):
    try:
        backlog_budget = files_models.BacklogBudgets.all_objects.get(pk=pk)
    except files_models.BacklogBudgets.DoesNotExist:
        messages.error(request, "Backlog Budget not found.")
        return redirect("file-backlog-index")

    if request.user.is_superuser:
        if request.method == "POST":
            form = file_forms.BacklogBudgetsForm(request.POST, instance=backlog_budget)
            if form.is_valid():
                form.save()
                messages.success(request, "Backlog Budget updated successfully!")
                return redirect("file-backlog-index")
            else:
                messages.error(request, "Please correct the errors {}".format(form.errors))
        else:
            form = file_forms.BacklogBudgetsForm(instance=backlog_budget)
        context = {
                "form": form,
                "backlog_budget": backlog_budget,
                
            }
        return render(request, "f_nd_b_app/back_log_file/update.html", context)
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')

        if user_obj.user_type == "dept_admin":
            if backlog_budget.file.department != user_obj.department:
                messages.error(request, "You do not have permission to edit this budget.")
                return redirect("file-backlog-index")

            if request.method == "POST":
                form = file_forms.BacklogBudgetsForm(request.POST, instance=backlog_budget)
                form.fields['file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
                if form.is_valid():
                    form.save()
                    messages.success(request, "Backlog Budget updated successfully!")
                    return redirect("file-backlog-index")
                else:
                    messages.error(request, "Please correct the errors {}".format(form.errors))
            else:
                form = file_forms.BacklogBudgetsForm(instance=backlog_budget)
                form.fields['file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')

        context = {
            "form": form,
            "backlog_budget": backlog_budget,
            'user_obj':user_obj
        }
        return render(request, "f_nd_b_app/back_log_file/update.html", context)



@login_required
def delete_backlog_budget(request, pk):
    backlog_budget = get_object_or_404(files_models.BacklogBudgets, id=pk)
    if request.user.is_superuser:
        backlog_budget.delete()
        messages.success(request, "Backlog Budget deleted successfully!")
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')

        if user_obj.user_type == "dept_admin" and backlog_budget.file.department == user_obj.department:
            backlog_budget.delete()
            messages.success(request, "Backlog Budget deleted successfully!")
        else:
            return HttpResponseForbidden("You do not have permission to delete this item.")
    return redirect("file-backlog-index")



@login_required
def search_backlog_file_budget_view(request):
    file_name= request.GET.get('file_name','').strip()
    file_name_words = file_name.split()
    if request.user.is_superuser==True:
        for words in file_name_words:
            back_log_file = files_models.BacklogBudgets.all_objects.filter(file__name__icontains=words)|files_models.BacklogBudgets.all_objects.filter(budget_name__icontains=words)|files_models.BacklogBudgets.all_objects.filter(order_no__icontains=words).order_by('-file_id','order_no','-id')
    else:
        try:
            user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            if  user_obj.user_type == 'dept_admin':
                for words in file_name_words:
                    back_log_file = files_models.BacklogBudgets.all_objects.filter(file__name__icontains=words, file__department=user_obj.department)|files_models.BacklogBudgets.all_objects.filter(budget_name__icontains=words,file__department=user_obj.department)|files_models.BacklogBudgets.all_objects.filter(order_no__icontains=words, file__department=user_obj.department).order_by('-file_id','order_no','-id')

        except:
            back_log_file = []
    
    return render(request, 'f_nd_b_app/back_log_file/search.html', {'back_log_file': back_log_file })

# Back log pi
from django.db.models import Count
@login_required
def back_log_pi_index_view(request):

    if request.user.is_superuser == True:
        
        # obj_list = files_models.BacklogPI.objects.filter(is_uploaded = True,btb_lc_file_old_pi__isnull=True)|files_models.BacklogPI.objects.filter(f_nd_b_submission='submitted',btb_lc_file_old_pi__isnull=True).order_by('-id')

        pending_obj_list = obj_list = files_models.BacklogPI.objects.filter(Q(f_nd_b_submission='submitted', manager_approval_status='Approved', f_nd_b_approval_status='not_submitted', btb_lc_file_old_pi__isnull=True),~Q(management_status='Approved')).order_by('-id')

        approved_pi_obj_list = files_models.BacklogPI.objects.filter(manager_approval_status='Approved', management_status='Approved', f_nd_b_approval_status='Approved',btb_lc_file_old_pi__isnull=True).order_by('tentative_lc_date')

        approval_obj_list = files_models.BacklogPI.objects.filter( manager_approval_status='Approved',file__isnull=False, order_no__isnull=False,f_nd_b_approval_status='Approved',btb_lc_file_old_pi__isnull=True).exclude(management_status='Approved').order_by('tentative_lc_date')

        pending_pi_btb_lc_obj=files_models.BacklogPI.objects.filter( manager_approval_status='Approved',file__isnull=False, order_no__isnull=False,f_nd_b_approval_status='Approved',management_status='Approved',btb_lc_file_old_pi__isnull=True,payment_type='btb').order_by('tentative_lc_date')

        pending_pi_btb_lc_cash_obj=files_models.BacklogPI.objects.filter( manager_approval_status='Approved',file__isnull=False, order_no__isnull=False,f_nd_b_approval_status='Approved',management_status='Approved',cash_payment_old_pi__isnull=True,payment_type='cash').order_by('tentative_lc_date')

        total_all_pi_obj=all_pi_obj=files_models.BacklogPI.objects.filter(manager_approval_status='Approved').order_by('-id')
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            pending_obj_list = obj_list = files_models.BacklogPI.objects.filter(Q(f_nd_b_submission='submitted', manager_approval_status='Approved', f_nd_b_approval_status='not_submitted', btb_lc_file_old_pi__isnull=True, parent_file__department=user_obj.department), ~Q(management_status='Approved')).order_by('-id')
            
            
            pending_pi_btb_lc_obj=files_models.BacklogPI.objects.filter(manager_approval_status='Approved',file__isnull=False, order_no__isnull=False,f_nd_b_approval_status='Approved', management_status='Approved',btb_lc_file_old_pi__isnull=True, parent_file__department=user_obj.department,payment_type='btb').order_by('-id').order_by('tentative_lc_date')
            pending_pi_btb_lc_cash_obj=files_models.BacklogPI.objects.filter(manager_approval_status='Approved',file__isnull=False, order_no__isnull=False,f_nd_b_approval_status='Approved', management_status='Approved',cash_payment_old_pi__isnull=True, parent_file__department=user_obj.department,payment_type='cash').order_by('tentative_lc_date')

            total_all_pi_obj=all_pi_obj=files_models.BacklogPI.objects.filter(parent_file__department=user_obj.department, manager_approval_status='Approved', f_nd_b_submission='submitted').order_by('-id')


       
            approval_obj_list = files_models.BacklogPI.objects.filter(manager_approval_status='Approved',file__isnull=False, order_no__isnull=False,f_nd_b_approval_status='Approved',btb_lc_file_old_pi__isnull=True, parent_file__department=user_obj.department).exclude(management_status='Approved').order_by('tentative_lc_date')

            approved_pi_obj_list = files_models.BacklogPI.objects.filter(manager_approval_status='Approved', management_status='Approved', f_nd_b_approval_status='Approved',btb_lc_file_old_pi__isnull=True, parent_file__department=user_obj.department).order_by('tentative_lc_date')
        

    if request.method=="POST":
        btb_opening_pis=request.POST.getlist('btb_opening_pis')
        btb_opening_pis_cash=request.POST.getlist('btb_opening_pis_cash')
        btb_opening_pis_amendments=request.POST.getlist('btb_opening_pis_amendments')
        if btb_opening_pis and btb_opening_pis_amendments and btb_opening_pis_cash:
            messages.error(request, "You can select either BTB PIs or Amendment PIs, not both.")
            return redirect("backlog_pi_index")
        if btb_opening_pis:
            selected_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pis)
            selected_supplier = selected_ids.values_list('supplier', flat=True)
            selected_file=selected_ids.values_list('file',flat=True)
            if len(set(selected_supplier)) > 1:
                messages.error(request, "Please select the same supplier PIs.")
                return redirect("backlog_pi_index")
            elif len(set(selected_file)) > 1:
                messages.error(request, "Please select the same Finance File PIs.")
                return redirect("backlog_pi_index")
            btb_opening_pis = ",".join(btb_opening_pis)
            return redirect('forward_btb_lc_create', btb_opening_pis)
        elif btb_opening_pis_amendments:
            selected_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_amendments)
            selected_supplier = selected_ids.values_list('supplier', flat=True)
            selected_file=selected_ids.values_list('file',flat=True)
            if len(set(selected_supplier)) > 1:
                messages.error(request, "Please select the same supplier PIs.")
                return redirect("backlog_pi_index")
            elif len(set(selected_file)) > 1:
                messages.error(request, "Please select the same Finance File PIs.")
                return redirect("backlog_pi_index")
            btb_opening_pis_amendments = ",".join(btb_opening_pis_amendments)
            return redirect('forward_btb_ammendments_create', btb_opening_pis_amendments)
        elif btb_opening_pis_cash:
            selected_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_cash)
            selected_supplier = selected_ids.values_list('supplier', flat=True)
            selected_file=selected_ids.values_list('file',flat=True)
            if len(set(selected_supplier)) > 1:
                messages.error(request, "Please select the same supplier PIs.")
                return redirect("backlog_pi_index")
            elif len(set(selected_file)) > 1:
                messages.error(request, "Please select the same Finance File PIs.")
                return redirect("backlog_pi_index")
            btb_opening_pis_cash = ",".join(btb_opening_pis_cash)
            return redirect('cash_payment_create', btb_opening_pis_cash)
    page = request.GET.get('page', 1)
    paginator = Paginator(all_pi_obj, 50)
    try:
        all_pi_obj = paginator.page(page)
    except PageNotAnInteger:
        all_pi_obj = paginator.page(1)
    except EmptyPage:
        all_pi_obj= paginator.page(paginator.num_pages)

    context = {
        'obj_list': obj_list,
        'approval_obj_list': approval_obj_list,
        'approved_pi_obj_list': approved_pi_obj_list,
        'pending_pi_btb_lc_obj':pending_pi_btb_lc_obj,
        'all_pi_obj':all_pi_obj,
        'total_all_pi_obj':len(total_all_pi_obj),
        'pending_pi_btb_lc_cash_obj':pending_pi_btb_lc_cash_obj,
    }
    return render(request, "f_nd_b_app/back_log_pi/index.html", context)

@login_required
def back_log_pi_create_view(request):
    parent_file_id = request.POST.get("parent_file")
    parent_order_id = request.POST.get('parent_order')
    if request.user.is_superuser == True:
        form = file_forms.BacklogPIForm()
        PIMaterialMaFormset = modelformset_factory(files_models.BacklogBudgetCosting, form=pi_forms.OldBacklogBudgetCostingPIForm,extra=0)
        if request.method == "POST":
            form = file_forms.BacklogPIForm(request.POST)
            pi_material_formset =PIMaterialMaFormset(request.POST,prefix='material_formset')
            form.fields['parent_order'].queryset = files_models.BacklogBudgets.objects.filter(file=parent_file_id)
            #form.fields['old_backlog_budget_costing'].queryset = files_models.BacklogBudgetCosting.objects.filter(order_no=parent_order_id)
            if form.is_valid() and pi_material_formset.is_valid():

                try:
                    with transaction.atomic():
                        backlog_pi_instance = form.save(commit=False)
                        backlog_pi_instance.is_uploaded = True
                        backlog_pi_instance.manager_approval_status='Approved'
                        backlog_pi_instance.f_nd_b_submission = 'submitted'
                        backlog_pi_instance.f_nd_b_approval_status='Approved'
                        backlog_pi_instance.management_status='Approved'
                        backlog_pi_instance.save()
                        for form in pi_material_formset:
                            if form.cleaned_data['pi_value'] is not None and form.cleaned_data['pi_qty'] is not None and form.cleaned_data['hs_code']:
                                files_models.BacklogPIBreakdown.objects.create(pi=backlog_pi_instance, backlog_budget_costing=form.cleaned_data['id'],pi_value=form.cleaned_data['pi_value'],qty=form.cleaned_data['pi_qty'],hs_code =  form.cleaned_data['hs_code'])

                        messages.success(request, "Backlog PI Created Successfully!!!")
                        return redirect("backlog_pi_index")
                except Exception as e:
                    messages.error(request, 'PI is not saved. Error {}'.format(e))
                    return redirect('backlog_pi_index')

            else:
                if form.errors:
                    for field, errors in form.errors.items():
                        label = form.fields.get(field).label if field in form.fields else field.title()
                        for error in errors:
                            messages.error(request, f"{error}")

                if pi_material_formset.errors:
                    for i, subform in enumerate(pi_material_formset.forms):
                        if subform.errors:
                            for field, error_list in subform.errors.items():
                                label = subform.fields.get(field).label if field in subform.fields else field.title()
                                for error in error_list:
                                    messages.error(request, f"(In Material Form Row no: {i + 1}) {label}: {error}")


        else:
            form = file_forms.BacklogPIForm()

        context = {
            'form': form
        }
        return render(request,"f_nd_b_app/back_log_pi/create.html", context)
    
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        if user_obj.user_type == 'dept_admin':
            form = file_forms.BacklogPIForm()
            PIMaterialMaFormset = modelformset_factory(files_models.BacklogBudgetCosting, form=pi_forms.OldBacklogBudgetCostingPIForm,extra=0)
            if request.method == "POST":
                form = file_forms.BacklogPIForm(request.POST)
                pi_material_formset =PIMaterialMaFormset(request.POST,prefix='material_formset')
                form.fields['parent_file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
                form.fields['parent_order'].queryset = files_models.BacklogBudgets.objects.filter(file=parent_file_id)

                #form.fields['old_backlog_budget_costing'].queryset = files_models.BacklogBudgetCosting.objects.filter(order_no=parent_order_id)

                if form.is_valid() and pi_material_formset.is_valid():

                    try:
                        with transaction.atomic():
                            backlog_pi_instance = form.save(commit=False)
                            backlog_pi_instance.is_uploaded = True
                            backlog_pi_instance.f_nd_b_submission = 'submitted'
                            backlog_pi_instance.manager_approval_status='Approved'
                            backlog_pi_instance.f_nd_b_approval_status='Approved'
                            backlog_pi_instance.management_status='Approved'
                            backlog_pi_instance.save()
                            for form in pi_material_formset:
                                if form.cleaned_data['pi_value'] is not None and form.cleaned_data['pi_qty'] is not None and form.cleaned_data['hs_code']:
                                    files_models.BacklogPIBreakdown.objects.create(pi=backlog_pi_instance, backlog_budget_costing=form.cleaned_data['id'],pi_value=form.cleaned_data['pi_value'],qty=form.cleaned_data['pi_qty'],hs_code =  form.cleaned_data['hs_code'])

                            messages.success(request, "Backlog PI Created Successfully!!!")
                            return redirect("backlog_pi_index")
                    except Exception as e:
                        messages.error(request, 'PI is not saved. Error {}'.format(e))
                        return redirect('backlog_pi_index')
                    

                else:
                    if form.errors:
                        for field, errors in form.errors.items():
                            label = form.fields.get(field).label if field in form.fields else field.title()
                            for error in errors:
                                messages.error(request, f"{error}")

                    if pi_material_formset.errors:
                        for i, subform in enumerate(pi_material_formset.forms):
                            if subform.errors:
                                for field, error_list in subform.errors.items():
                                    label = subform.fields.get(field).label if field in subform.fields else field.title()
                                    for error in error_list:
                                        messages.error(request, f"(In Material Form Row no: {i + 1}) {label}: {error}")

            else:
                form = file_forms.BacklogPIForm()
                form.fields['parent_file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
                
            context = {
                'form': form,
                'user_obj':user_obj
            }
            return render(request,"f_nd_b_app/back_log_pi/create.html", context)


@login_required
def back_log_pi_update_view(request, pk):
    if request.user.is_superuser == True:
        get_obj = files_models.BacklogPI.objects.get(id=pk)
        form = file_forms.BacklogPIUpdateForm(instance=get_obj)
        if request.method == "POST":
            form = file_forms.BacklogPIUpdateForm(request.POST, instance=get_obj)
            #form.fields['parent_order'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.parent_file)
            #form.fields['backlog_budget_costing'].queryset = files_models.BacklogBudgetCosting.objects.filter(order_no=get_obj.parent_order)
            if form.is_valid():
                form.save()
                messages.success(request, "Backlog PI Updated Successfully!!!")
                return redirect("backlog_pi_index")
            else:
                print(form.errors)
                errors = ""
                for field, error_list in form.errors.items():
                    errors += f"{', '.join(error_list)}\n"
                messages.error(request, errors)
        context = {
            'form': form
        }
        return render(request,"f_nd_b_app/back_log_pi/update.html", context)
    
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            get_obj = files_models.BacklogPI.objects.get(id=pk)
            form = file_forms.BacklogPIUpdateForm(instance=get_obj)
            form.fields['parent_order'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.parent_file)
            if request.method == "POST":
                form = file_forms.BacklogPIUpdateForm(request.POST, instance=get_obj)
                form.fields['parent_file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
                if form.is_valid():
                    form.save()
                    messages.success(request, "Backlog PI Updated Successfully!!!")
                    return redirect("backlog_pi_index")
                else:
                    errors = ""
                    for field, error_list in form.errors.items():
                        errors += f"{', '.join(error_list)}\n"
                    messages.error(request, errors)
            else:
                form = file_forms.BacklogPIUpdateForm(instance=get_obj)
                form.fields['parent_file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
                form.fields['parent_order'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.parent_file)
            context = {
                'form': form,
                'user_obj':user_obj
            }
            return render(request,"f_nd_b_app/back_log_pi/update.html", context)

@login_required
def old_pi_upload_details_views(request,pk):
    pi_object = files_models.BacklogPI.objects.get(id=pk)
    pi_document_obj = files_models.BacklogPIDocument.objects.filter(backlog_pi=pi_object.id)
    pi_pos = files_models.BacklogPO.objects.filter(pi=pi_object)
    pi_breakdowns = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object)
    grand_total_pi_value = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object).aggregate(total=Sum('pi_value'))['total'] or 0  
    
    context={
        'pi_obj':pi_object,
        'pi_pos':pi_pos,
        'pi_breakdowns':pi_breakdowns,
        'grand_total_pi_value':grand_total_pi_value,
        'pi_document_obj': pi_document_obj
    }
    return render(request, 'f_nd_b_app/back_log_pi/details.html', context)
@login_required
def pi_archived_details_views(request,pk):
    pi_object = files_models.BacklogPI.objects.get(id=pk)
    pi_document_obj = files_models.BacklogPIDocument.objects.filter(backlog_pi=pi_object.id)
    pi_pos = files_models.BacklogPO.objects.filter(pi=pi_object)
    pi_breakdowns = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object)
    grand_total_pi_value = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object).aggregate(total=Sum('pi_value'))['total'] or 0  
    grand_total_pi_value = pi_breakdowns.aggregate(total=Sum('pi_value'))['total'] or 0    

    costing_queryset = files_models.BacklogBudgetCosting.objects.filter(order_no=pi_object.parent_order)
    grouped_data = defaultdict(list)
    group_totals = defaultdict(lambda: {'costing_total': 0, 'pi_total': 0, 'balance_total': 0})

    grand_total_costing = 0
    grand_pi_value = 0
    grand_balance = 0

    for costing in costing_queryset:
        pi_obj=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing).values_list('pi',flat=True).distinct()
        pi_qs = files_models.BacklogPI.objects.filter(id__in=list(pi_obj))
        pi_obj_qs=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing)
        pi_total = sum(pi.pi_value for pi in pi_obj_qs)

        balance = costing.costing_value - pi_total
        material_type = costing.material_type

        grouped_data[material_type].append({
            'costing': costing,
            'pi_value': pi_total,
            'balance': balance,
        })

        group_totals[material_type]['costing_total'] += costing.costing_value
        group_totals[material_type]['pi_total'] += pi_total
        group_totals[material_type]['balance_total'] += balance

        grand_total_costing += costing.costing_value
        grand_pi_value += pi_total
        grand_balance += balance
    grand_total_actual_btb=back_to_back_models.LCOpenedRequests.objects.filter(old_finance_budget=pi_object.order_no).aggregate(total_value=Sum('value'))['total_value'] or 0
    actual_balance=grand_total_costing-grand_total_actual_btb
    
    context={
        'pi_obj':pi_object,
        'pi_pos':pi_pos,
        'pi_breakdowns':pi_breakdowns,
        'grand_total_pi_value':grand_total_pi_value,
        'pi_document_obj': pi_document_obj,
        'grouped_data': dict(grouped_data),
        'group_totals': dict(group_totals),
        'grand_total_costing': grand_total_costing,
        'grand_pi_value': grand_pi_value,
        'grand_balance': grand_balance,
        'actual_balance':actual_balance,
        'costing_queryset': costing_queryset
    }
    return render(request, 'f_nd_b_app/back_log_pi/archived_details.html', context)

@login_required
def old_pi_upload_details_update_view(request, pk):
    get_obj = files_models.BacklogPI.objects.get(id=pk)
    documents = get_obj.documents.all()
    form = file_forms.OldBacklogPIUpdateForm(instance = get_obj)
    form.fields['order_no'].initial = get_obj.order_no
    form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.file)
    if request.method == "POST":
        form = file_forms.OldBacklogPIUpdateForm(request.POST, request.FILES, instance=get_obj)
        if form.is_valid():
            pi_instance = form.save(commit=False)
            pi_instance.manager_approval_status='Approved'
            pi_instance.f_nd_b_submission = 'submitted'
            pi_instance.save()
            delete_ids = request.POST.getlist('delete_doc_ids')
            if delete_ids:
                for doc_id in delete_ids:
                    try:
                        doc_obj = files_models.BacklogPIDocument.objects.get(id=doc_id, backlog_pi=pi_instance)
                        doc_obj.document.delete(save=False)
                        doc_obj.delete()
                    except files_models.BacklogPIDocument.DoesNotExist:
                        pass

            documents = request.FILES.getlist('document')
            for document in documents:
                files_models.BacklogPIDocument.objects.create(
                    backlog_pi= pi_instance,
                    document=document
                )
            messages.success(request, "PI Details Updated Successfully!!!")
            return redirect("old_backlog_pi_details", get_obj.id)
        else:
            form.fields['order_no'].initial = get_obj.order_no
            form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.file)
    context = {
        'form': form,
        'documents': documents
    }
    return render(request, 'f_nd_b_app/back_log_pi/pi_details_update.html', context)
@login_required
def fnb_old_pi_upload_details_update_view(request, pk,file_id,order_id):
    get_obj = files_models.BacklogPI.objects.get(id=pk)
    documents = get_obj.documents.all()
    form = file_forms.FnbNewBacklogPIForm(instance = get_obj)
    form.fields['order_no'].initial = get_obj.order_no
    form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.file)
    if request.method == "POST":
        form = file_forms.FnbNewBacklogPIForm(request.POST, request.FILES, instance=get_obj)
        if form.is_valid():
            pi_instance = form.save(commit=False)
            pi_instance.manager_approval_status='Approved'
            pi_instance.f_nd_b_submission = 'submitted'
            pi_instance.save()
            delete_ids = request.POST.getlist('delete_doc_ids')
            if delete_ids:
                for doc_id in delete_ids:
                    try:
                        doc_obj = files_models.BacklogPIDocument.objects.get(id=doc_id, backlog_pi=pi_instance)
                        doc_obj.document.delete(save=False)
                        doc_obj.delete()
                    except files_models.BacklogPIDocument.DoesNotExist:
                        pass

            documents = request.FILES.getlist('document')
            for document in documents:
                files_models.BacklogPIDocument.objects.create(
                    backlog_pi= pi_instance,
                    document=document
                )
            messages.success(request, "PI Details Updated Successfully!!!")
            return redirect('old-budget-update', pk=file_id, id=order_id)
        else:
            form.fields['order_no'].initial = get_obj.order_no
            form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.file)
    context = {
        'form': form,
        'documents': documents
    }
    return render(request, 'f_nd_b_app/back_log_pi/pi_details_update.html', context)

@login_required
def old_materials_details_create_view(request, pk):
    get_obj = files_models.BacklogPI.objects.get(id=pk)
    form = pi_upload_forms.BacklogPIBreakdownFnBForm()
    pi_backlog_budget_id=files_models.BacklogPIBreakdown.objects.filter(pi=pk).values_list('backlog_budget_costing__order_no',flat=True)
    form.fields['backlog_budget_costing'].queryset = files_models.BacklogBudgetCosting.objects.filter(order_no__id__in=list(pi_backlog_budget_id))
    if request.method == "POST":
        form = pi_upload_forms.BacklogPIBreakdownFnBForm(request.POST,)
        if form.is_valid():
            breakdown_form = form.save(commit=False)
            breakdown_form.pi = get_obj
            try:
                breakdown_form.save()
                messages.success(request, "Material Details Info Saved Successfully!!!")
                return redirect("old_backlog_pi_details", get_obj.id)
            except IntegrityError:
                messages.error(request, "This item already exists!!!")
        else:
            print(form.errors)
   
    context = {
        'form': form
    }
    return render(request, 'f_nd_b_app/back_log_pi/material_details_create.html', context)
@login_required
def fnb_old_materials_details_create_view(request, pk):
    get_obj = files_models.BacklogPI.objects.get(id=pk)
    form = pi_upload_forms.BacklogPIBreakdownFnBForm()
    pi_backlog_budget_id=files_models.BacklogPIBreakdown.objects.filter(pi=pk).values_list('backlog_budget_costing__order_no',flat=True)
    form.fields['backlog_budget_costing'].queryset = files_models.BacklogBudgetCosting.objects.filter(order_no__id__in=list(pi_backlog_budget_id))
    if request.method == "POST":
        form = pi_upload_forms.BacklogPIBreakdownFnBForm(request.POST,)
        if form.is_valid():
            breakdown_form = form.save(commit=False)
            breakdown_form.pi = get_obj
            try:
                breakdown_form.save()
                try:
                    temp_obj=back_to_back_models.LCOpenedRequests.objects.get(old_request__id=pk)
                    temp_obj.value=get_obj.pi_value
                    temp_obj.save()
                except:
                    pass
                messages.success(request, "Material Details Info Saved Successfully!!!")
                return redirect("old-budget-update", pk=get_obj.parent_file.id,id=get_obj.parent_order.id)
            except IntegrityError:
                messages.error(request, "This item already exists!!!")
        else:
            print(form.errors)
   
    context = {
        'form': form
    }
    return render(request, 'f_nd_b_app/back_log_pi/material_details_create.html', context)

@login_required
def old_materials_details_update_view(request, pk):
    get_obj = files_models.BacklogPIBreakdown.objects.get(id=pk)
    form = pi_upload_forms.BacklogPIBreakdownUpdateForm(instance=get_obj)
    if request.method == "POST":
        form = pi_upload_forms.BacklogPIBreakdownUpdateForm(request.POST, instance=get_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Material Details Updated Successfullly!!!")
            return redirect("old_backlog_pi_details", get_obj.pi.id)
        else:
            print(form.errors)
    context = {
        'form': form
    }
    return render(request, 'f_nd_b_app/back_log_pi/material_details_update.html', context)
@login_required
def old_fnb_materials_details_update_view(request, pk):
    get_obj = files_models.BacklogPIBreakdown.objects.get(id=pk)
    form = pi_upload_forms.FnBBacklogPIBreakdownUpdateForm(instance=get_obj)
    if request.method == "POST":
        form = pi_upload_forms.FnBBacklogPIBreakdownUpdateForm(request.POST, instance=get_obj)
        if form.is_valid():
            form.save()
            try:
                temp_obj=back_to_back_models.LCOpenedRequests.objects.get(old_request__id=get_obj.pi.id)
                temp_obj.value=get_obj.pi.pi_value
                temp_obj.save()
            except:
                pass
            messages.success(request, "Material Details Updated Successfullly!!!")
            return redirect("old-budget-update", pk=get_obj.pi.parent_file.id,id=get_obj.pi.parent_order.id)
        else:
            print(form.errors)
    context = {
        'form': form
    }
    return render(request, 'f_nd_b_app/back_log_pi/material_details_update.html', context)

@login_required
def fnb_old_materials_details_delete_view(request, pk):
    get_obj = get_object_or_404(files_models.BacklogPIBreakdown, id=pk)

    try:
        temp_obj=back_to_back_models.LCOpenedRequests.objects.get(old_request__id=get_obj.pi.id)
        temp_obj.value=get_obj.pi.pi_value
        temp_obj.save()
    except:
        pass
    get_obj.delete()
    messages.success(request, "Materials Details Deleted Successfully!!!")
    return redirect("old-budget-update", pk=get_obj.pi.parent_file.id,id=get_obj.pi.parent_order.id)

@login_required
def old_materials_details_delete_view(request, pk):
    get_obj = get_object_or_404(files_models.BacklogPIBreakdown, id=pk)
    get_obj.delete()
    messages.success(request, "Materials Details Deleted Successfully!!!")
    return redirect("old_backlog_pi_details", get_obj.pi.id)

@login_required
def old_po_wise_garments_details_create_view(request, pk):
    get_obj = files_models.BacklogPI.objects.get(id=pk)
    related_budget = get_obj.budget
    form = pi_upload_forms.BacklogPOSCreateForm(budget=related_budget)
    if request.method == "POST":
        form = pi_upload_forms.BacklogPOSCreateForm(request.POST, budget=related_budget)
        if form.is_valid():
            backlog_pos = form.save(commit=False)
            backlog_pos.pi = get_obj
            backlog_pos.save()
            messages.success(request, "PO Informations Saved Successfully!!!")
            return redirect('old_backlog_pi_details', get_obj.id)
        else:
            print(form.errors)
    else:
        form = pi_upload_forms.BacklogPOSCreateForm(budget=related_budget)
    context = {
        'form': form
    }
    return render(request, 'f_nd_b_app/back_log_pi/po_details_create.html', context)

@login_required
def old_po_wise_garments_details_delete_view(request, pk):
    get_obj = get_object_or_404(files_models.BacklogPO, id=pk)
    get_obj.delete()
    messages.success(request, "PO Details Deleted Successfully!!!")
    return redirect("old_backlog_pi_details", get_obj.pi.id)

@login_required
def old_po_wise_garments_details_update_view(request, pk):
    get_obj = files_models.BacklogPO.objects.get(id=pk)
    related_budget = get_obj.pi.budget
    form = pi_upload_forms.BacklogPOSForm(instance=get_obj, budget=related_budget)
    if request.method == "POST":
        form = pi_upload_forms.BacklogPOSForm(request.POST, instance=get_obj, budget=related_budget)
        if form.is_valid():
            form.save()
            messages.success(request, "PO Details Updated Successfullly!!!")
            return redirect("old_backlog_pi_details", get_obj.pi.id)
        else:
            print(form.errors)
    context = {
        'form': form
    }
    return render(request, 'f_nd_b_app/back_log_pi/po_details_update.html', context)


@login_required
def back_log_pi_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(files_models.BacklogPI, id=pk)

        if (request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user') and get_obj.manager_approval_status=='not_submitted':
            if request.user.is_superuser == True:
                get_obj.delete()
                messages.success(request, "Backlog Deleted Successfully!!!")
            else:
                try:
                    user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
                except:
                    return render(request, 'permission_app/permission_denied/account_index.html')

                if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                    get_obj.delete()
                    messages.success(request, "Backlog PI Deleted Successfully")
            return redirect("backlog_pi_index")
        
        

        elif get_obj.management_status=='Approved' and not back_to_back_models.LCOpenedRequests.objects.filter(id=get_obj.id).exists() and 'pi_approvals_for_btb_lc' in request.user.f_nd_b_permissions:

     
            if request.user.is_superuser == True:
                get_obj.delete()
                messages.success(request, "Backlog Deleted Successfully!!!")
            else:
                try:
                    user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
                except:
                    return render(request, 'permission_app/permission_denied/account_index.html')

                if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                    get_obj.delete()
                    messages.success(request, "Backlog PI Deleted Successfully")
            return redirect("backlog_pi_index")
        
        elif get_obj.management_status!='Approved'  and not back_to_back_models.LCOpenedRequests.objects.filter(id=get_obj.id).exists() and get_obj.is_uploaded == True:
            # try:
            #     user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            # except:
            #     messages.error(request,"Should be Finance and Banking User")
            #     return redirect("backlog_pi_index")

            if request.user.is_superuser == True:
                get_obj.delete()
                messages.success(request, "Backlog Deleted Successfully!!!")
            else:
                try:
                    user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
                except:
                    return render(request, 'permission_app/permission_denied/account_index.html')

                if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                    get_obj.delete()
                    messages.success(request, "Backlog PI Deleted Successfully")
            return redirect("backlog_pi_index")
        else:
            # try:
            #     user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            # except:
            #     messages.error(request,"Should be Finance and Banking User")
            #     return redirect("backlog_pi_index")

            if request.user.is_superuser == True:
                get_obj.delete()
                messages.success(request, "Backlog Deleted Successfully!!!")
            else:
                try:
                    user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
                except:
                    return render(request, 'permission_app/permission_denied/account_index.html')

                if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                    get_obj.delete()
                    messages.success(request, "Backlog PI Deleted Successfully")
            return redirect("backlog_pi_index")
            # messages.error(request,"You Don't Have Permission to Delete the PI or The PI is Management Approved for BTB LC Opening")
            # return redirect("backlog_pi_index")

        
        

    except Exception as e:
            messages.error(request, "Delete is not possible.{}".format(e))
            return redirect("backlog_pi_index")

@login_required
def new_back_log_pi_delete_view(request, pk,file_id,order_id):
    try:
        get_obj = get_object_or_404(files_models.BacklogPI, id=pk)

        if (request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user') and get_obj.manager_approval_status=='not_submitted':
            if request.user.is_superuser == True:
                get_obj.delete()
                messages.success(request, "Backlog Deleted Successfully!!!")
            else:
                try:
                    user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
                except:
                    return render(request, 'permission_app/permission_denied/account_index.html')

                if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                    get_obj.delete()
                    messages.success(request, "Backlog PI Deleted Successfully")
            return redirect('old-budget-update', pk=file_id, id=order_id)  
        
        

        elif get_obj.management_status=='Approved' and not back_to_back_models.LCOpenedRequests.objects.filter(id=get_obj.id).exists() and 'pi_approvals_for_btb_lc' in request.user.f_nd_b_permissions:

     
            if request.user.is_superuser == True:
                get_obj.delete()
                messages.success(request, "Backlog Deleted Successfully!!!")
            else:
                try:
                    user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
                except:
                    return render(request, 'permission_app/permission_denied/account_index.html')

                if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                    get_obj.delete()
                    messages.success(request, "Backlog PI Deleted Successfully")
            return redirect('old-budget-update', pk=file_id, id=order_id)  
        
        elif get_obj.management_status!='Approved'  and not back_to_back_models.LCOpenedRequests.objects.filter(id=get_obj.id).exists() and get_obj.is_uploaded == True:
            # try:
            #     user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            # except:
            #     messages.error(request,"Should be Finance and Banking User")
            #     return redirect('old-budget-update', pk=file_id, id=order_id)  

            if request.user.is_superuser == True:
                get_obj.delete()
                messages.success(request, "Backlog Deleted Successfully!!!")
            else:
                try:
                    user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
                except:
                    return render(request, 'permission_app/permission_denied/account_index.html')

                if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                    get_obj.delete()
                    messages.success(request, "Backlog PI Deleted Successfully")
            return redirect('old-budget-update', pk=file_id, id=order_id)  
        else:
            # try:
            #     user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            # except:
            #     messages.error(request,"Should be Finance and Banking User")
            #     return redirect('old-budget-update', pk=file_id, id=order_id)  

            if request.user.is_superuser == True:
                get_obj.delete()
                messages.success(request, "Backlog Deleted Successfully!!!")
            else:
                try:
                    user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
                except:
                    return render(request, 'permission_app/permission_denied/account_index.html')

                if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                    get_obj.delete()
                    messages.success(request, "Backlog PI Deleted Successfully")
            return redirect('old-budget-update', pk=file_id, id=order_id)  
            # messages.error(request,"You Don't Have Permission to Delete the PI or The PI is Management Approved for BTB LC Opening")
            # return redirect("backlog_pi_index")

        
        

    except Exception as e:
            messages.error(request, "Delete is not possible.{}".format(e))
            return redirect('old-budget-update', pk=file_id, id=order_id)  


@login_required
def search_backlog_pi_view(request):
    file_name= request.GET.get('file_name','').strip()
    file_name_words = file_name.split()
    if request.user.is_superuser==True:
        for words in file_name_words:
            obj_list = files_models.BacklogPI.objects.filter(parent_file__name__icontains=words)|files_models.BacklogPI.objects.filter(btb_lc__icontains=words)|files_models.BacklogPI.objects.filter(pi_no__icontains=words).order_by('-id')
            print("obj_list", obj_list)
    else:   
        try:
            user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            if  user_obj.user_type == 'dept_admin':
                for words in file_name_words:
                    obj_list = files_models.BacklogPI.objects.filter(parent_file__name__icontains=words, parent_file__department=user_obj.department)|files_models.BacklogPI.objects.filter(btb_lc__icontains=words,parent_file__department=user_obj.department)|files_models.BacklogPI.objects.filter(pi_no__icontains=words, parent_file__department=user_obj.department).order_by('-id')

        except:
            obj_list = []
    
    return render(request, 'f_nd_b_app/back_log_pi/search.html', {'obj_list': obj_list })

# Backlog Budget Costing
@login_required
def backlog_budget_costing_index_view(request):
    if request.user.is_superuser == True:
        obj_list = files_models.BacklogBudgetCosting.objects.all().order_by('parent_file', '-id')
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == "dept_admin":
            obj_list = files_models.BacklogBudgetCosting.objects.filter(parent_file__department=user_obj.department).order_by('parent_file', '-id')

    page = request.GET.get('page', 1)
    paginator = Paginator(obj_list, 50)
    try:
        obj_list = paginator.page(page)
    except PageNotAnInteger:
        obj_list = paginator.page(1)
    except EmptyPage:
        obj_list = paginator.page(paginator.num_pages)
    
    context = {
        'obj_list': obj_list
    }
    return render(request, 'f_nd_b_app/backlog_budget_costing/index.html', context)
    
@login_required
def backlog_budget_costing_create_view(request):
    if request.user.is_superuser == True:
        parent_file_id = request.POST.get("parent_file")
        form = file_forms.BacklogBudgetCostingForm()
        if request.method == "POST":
            form = file_forms.BacklogBudgetCostingForm(request.POST)
            form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=parent_file_id)
            if form.is_valid():
                form.save()
                messages.success(request, "Backlog Budget Created Successfully!!!")
                return redirect("backlog_budget_costing_index")
            else:
                print('from',form.errors)
                messages.error(request, "Invalid Entry! Please Check The Form.")
        else:
            form = file_forms.BacklogBudgetCostingForm()
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/backlog_budget_costing/create.html', context)
    
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == 'dept_admin':
            parent_file_id = request.POST.get("parent_file")
            form = file_forms.BacklogBudgetCostingForm()
            form.fields['parent_file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
            if request.method == "POST":
                form = file_forms.BacklogBudgetCostingForm(request.POST)
                form.fields['parent_file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
                form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=parent_file_id)
                if form.is_valid():
                    form.save()
                    messages.success(request, "Backlog Budget Created Successfully!!!")
                    return redirect("backlog_budget_costing_index")
                else:
                    print('from',form.errors)
                    messages.error(request, "Invalid Entry! Please Check The Form.")
            else:
                form = file_forms.BacklogBudgetCostingForm()
                form.fields['parent_file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
            context = {
                'form': form,
                'user_obj': user_obj
            }
            return render(request, 'f_nd_b_app/backlog_budget_costing/create.html', context)
        
@login_required
def backlog_budget_costing_update_view(request, pk):
    if request.user.is_superuser == True:
        get_obj = files_models.BacklogBudgetCosting.objects.get(id=pk)
        form = file_forms.BacklogBudgetCostingUpdateForm(instance=get_obj)
        form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.parent_file)
        if request.method == "POST":
            form = file_forms.BacklogBudgetCostingUpdateForm(request.POST, instance=get_obj)
            form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.parent_file)
            if form.is_valid():
                form.save()
                messages.success(request, "Backlog Budget Costing Updated Successfully!!!")
                return redirect("backlog_budget_costing_index")
            else:
                messages.error(request, "Invalid Form! Please Check The Form.")
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/backlog_budget_costing/update.html', context)
    
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type == 'dept_admin':
            get_obj = files_models.BacklogBudgetCosting.objects.get(id=pk)
            form = file_forms.BacklogBudgetCostingUpdateForm(instance=get_obj)
            form.fields['parent_file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
            form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.parent_file)
            if request.method == "POST":
                form = file_forms.BacklogBudgetCostingUpdateForm(request.POST, instance=get_obj)
                form.fields['parent_file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
                form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=get_obj.parent_file)
                if form.is_valid():
                    form.save()
                    messages.success(request, "Backlog Budget Costing Updated Successfully!!!")
                    return redirect("backlog_budget_costing_index")
                else:
                    messages.error(request, "Invalid Form! Please Check The Form.")
            context = {
                'form': form,
                'user_obj': user_obj
            }
            return render(request, 'f_nd_b_app/backlog_budget_costing/update.html', context)

@login_required
def backlog_budget_costing_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(files_models.BacklogBudgetCosting, id=pk)
        if request.user.is_superuser == True:
            get_obj.delete()
            messages.success(request, "Backlog Budget Costing Deleted Successfully!!!")
        else:
            try:
                user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
            except:
                return render(request, 'permission_app/permission_denied/account_index.html')

            if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                get_obj.delete()
                messages.success(request, "Backlog Budget Costing Deleted Successfully!!!")
        return redirect("backlog_budget_costing_index")
    
    except:
        messages.error(request, "Delete is not possible.")
        return redirect("backlog_budget_costing_index")
@login_required
def new_fnb_backlog_budget_costing_delete_view(request, pk,file_id,order_id):
    try:
        get_obj = get_object_or_404(files_models.BacklogBudgetCosting, id=pk)
        if request.user.is_superuser == True:
            get_obj.delete()
            messages.success(request, "Backlog Budget Costing Deleted Successfully!!!")
        else:
            try:
                user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
            except:
                return render(request, 'permission_app/permission_denied/account_index.html')

            if user_obj.user_type == "dept_admin" and get_obj.parent_file.department == user_obj.department:
                get_obj.delete()
                messages.success(request, "Backlog Budget Costing Deleted Successfully!!!")
        return redirect('old-budget-update', pk=file_id, id=order_id)  
    
    except:
        messages.error(request, "Delete is not possible.")
        return redirect('old-budget-update', pk=file_id, id=order_id)  

@login_required
def backlog_budget_costing_search_view(request):
    file_name= request.GET.get('file_name','').strip()
    file_name_words = file_name.split()
    if request.user.is_superuser==True:
        for words in file_name_words:
            obj_list = files_models.BacklogBudgetCosting.objects.filter(parent_file__name__icontains=words)|files_models.BacklogBudgetCosting.objects.filter(order_no__order_no__icontains=words)|files_models.BacklogBudgetCosting.objects.filter(supplier__supplier_name__icontains=words)|files_models.BacklogBudgetCosting.objects.filter(good_description__icontains=words).order_by('parent_file','-id')
    else:
        try:
            user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
            if  user_obj.user_type == 'dept_admin':
                for words in file_name_words:
                    obj_list = files_models.BacklogBudgetCosting.objects.filter(parent_file__name__icontains=words, parent_file__department=user_obj.department)|files_models.BacklogBudgetCosting.objects.filter(order_no__order_no__icontains=words,parent_file__department=user_obj.department)|files_models.BacklogBudgetCosting.objects.filter(supplier__supplier_name__icontains=words, parent_file__department=user_obj.department)|files_models.BacklogBudgetCosting.objects.filter(good_description__icontains=words, parent_file__department=user_obj.department).order_by('parent_file','-id')

        except:
            obj_list = []
    
    return render(request, 'f_nd_b_app/backlog_budget_costing/search.html', {'obj_list': obj_list })
# @login_required
# def budget_costing_replace_views(request):
#     if request.user.is_superuser==True:
#         if request.method == "POST":
#             form = file_forms.OldBudgetReplaceCostingForm(request.POST)
#             if form.is_valid():
#                 root_costing = form.cleaned_data['root_costing']
#                 replace_costings = form.cleaned_data['replace_costing']
#                 parent_file = form.cleaned_data['parent_file']
#                 order_no = form.cleaned_data['order_no']
#                 root_costing_value = root_costing.costing_value or 0

#                 for replace in replace_costings:
#                     if replace == root_costing:
#                         continue  
#                     root_costing_value += replace.costing_value or 0
#                     files_models.BacklogPI.objects.filter(backlog_budget_costing=replace).update(
#                         backlog_budget_costing=root_costing
#                     )
#                     replace.delete()
#                 root_costing.costing_value = root_costing_value
#                 root_costing.save()

#                 messages.success(request, "Costings successfully replaced and merged.")
#                 return redirect('backlog_budget_costing_replace')  # Replace with your actual URL

#         else:
#             form = file_forms.OldBudgetReplaceCostingForm()

#         context = {
#             'form': form,
#         }
#         return render(request, 'f_nd_b_app/backlog_budget_costing/replace.html', context)
#     else:
#         try:
#             user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
#         except:
#             return render(request, 'permission_app/permission_denied/account_index.html')
        
#         if user_obj.user_type == 'dept_admin':
#             if request.method == "POST":
#                 form = file_forms.OldBudgetReplaceCostingForm(request.POST)
#                 if form.is_valid():
#                     root_costing = form.cleaned_data['root_costing']
#                     replace_costings = form.cleaned_data['replace_costing']
#                     parent_file = form.cleaned_data['parent_file']
#                     order_no = form.cleaned_data['order_no']
#                     root_costing_value = root_costing.costing_value or 0

#                     for replace in replace_costings:
#                         if replace == root_costing:
#                             continue  
#                         root_costing_value += replace.costing_value or 0
#                         files_models.BacklogPI.objects.filter(backlog_budget_costing=replace).update(
#                             backlog_budget_costing=root_costing
#                         )
#                         replace.delete()
#                     root_costing.costing_value = root_costing_value
#                     root_costing.save()

#                     messages.success(request, "Costings successfully replaced and merged.")
#                     return redirect('backlog_budget_costing_replace')  # Replace with your actual URL

#             else:
#                 form = file_forms.OldBudgetReplaceCostingForm()

#             context = {
#                 'form': form,
#             }
#             return render(request, 'f_nd_b_app/backlog_budget_costing/replace.html', context)


@login_required
def budget_costing_replace_views(request):
    user = request.user
    if user.is_superuser:
        allowed_qs = files_models.BacklogBudgetCosting.objects.all()
        files_qs = files_models.Files.objects.all()
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=user, module__name='f_nd_b')
        except f_nd_b_user_models.AccountAllUsers.DoesNotExist:
            return render(request, 'permission_app/permission_denied/account_index.html')

        if user_obj.user_type == 'dept_admin':
            allowed_qs = files_models.BacklogBudgetCosting.objects.filter(parent_file__department=user_obj.department)
            files_qs = files_models.Files.objects.filter(department=user_obj.department)
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    if request.method == "POST":
        form = file_forms.OldBudgetReplaceCostingForm(request.POST)
        form.fields['root_costing'].queryset = allowed_qs
        form.fields['replace_costing'].queryset = allowed_qs

        if form.is_valid():
            root_costing = form.cleaned_data['root_costing']
            replace_costings = form.cleaned_data['replace_costing']
            parent_file = form.cleaned_data['parent_file']
            order_no = form.cleaned_data['order_no']
            root_costing_value = root_costing.costing_value or 0

            for replace in replace_costings:
                if replace == root_costing:
                    continue
                root_costing_value += replace.costing_value or 0
                files_models.BacklogPI.objects.filter(backlog_budget_costing=replace).update(
                    backlog_budget_costing=root_costing
                )
                replace.delete()

            root_costing.costing_value = root_costing_value
            root_costing.save()

            messages.success(request, "Costings successfully replaced and merged.")
            return redirect('backlog_budget_costing_replace')  # Update to your actual named URL
    else:
        form = file_forms.OldBudgetReplaceCostingForm()
        form.fields['parent_file'].queryset = files_qs
        form.fields['root_costing'].queryset = allowed_qs
        form.fields['replace_costing'].queryset = allowed_qs

    return render(request, 'f_nd_b_app/backlog_budget_costing/replace.html', {'form': form})
@login_required
def file_budget_revision_create_view(request):
    if request.user.is_superuser == True:
        budget_obj = budget_models.BudgetNames.objects.filter(unlock_status=True,management_budget_submit_status='Approved',file_budget_merchant_app__isnull=False)
        form = file_forms.BudgetRevisionForm()
        if request.method == 'POST':
            form = file_forms.BudgetRevisionForm(request.POST)
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",unlock_status=True)
            if form.is_valid():
                budget_name = form.cleaned_data['budget']
                with transaction.atomic():
                    budget = budget_models.BudgetNames.objects.get(id=budget_name.id)
                    #_________________________MATERIAL SECTION_________________________
                    materials = merchant_global_function.consolidated_budgeted_materials(budget)
                    grand_total_accessory_cost=materials['grand_total_accessory_cost']
                    total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
                    total_wash_cost=materials['total_wash_cost']
                    total_print_cost=materials['total_print_cost']  
                    total_embroidery_cost=materials['total_embroidery_cost'] 
                    #______________________Style Wise Budget and Quoted Quotation Section___________________
                    final_budget_summary=merchant_global_function.style_wise_final_budget_and_quoted_costing_summary(budget_name.id)
                    style_wise_summary = final_budget_summary['style_wise_summary_list']
                    report_aggregate_data=merchant_global_function.final_budget_report_aggregate_data(budget_name.id,style_wise_summary)
                    total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
                    total_qty=report_aggregate_data['total_gmt_qty'],
                    
                    BacklogBudgets=files_models.BacklogBudgets.objects.filter(budget=budget).update(total_value=report_aggregate_data['total_revised_value'],gmt_qty=total_qty[0])
                    BacklogBudgets_obj=files_models.BacklogBudgets.objects.get(budget=budget)
                    fabric_ids=set(fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id=budget_name.id).values_list('id',flat=True))
                    budget_fabric_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='fabrics',budget=budget).values_list('item',flat=True))
                    fabric_missing_in_budget = fabric_ids - budget_fabric_ids
                    fabric_extra_in_budget = budget_fabric_ids - fabric_ids
                    if fabric_missing_in_budget:
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(id__in=list(fabric_missing_in_budget))
                        for fabric in fabric_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,supplier=fabric.supplier,good_description=str(fabric.base_fabric.base_fabric.fabric.fabric),material_type='fabrics',fabric_unit=fabric.converted_unit,budget=budget,item=int(fabric.id),booking_quantity=fabric.booking_quantity,cost_per_unit=fabric.cost_per_unit,original_material_type='fabrics')
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(id__in=list(fabric_ids)) 
                        for fabric in fabric_obj: 
                            fabric_id=int(fabric.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=fabric_id).update(good_description=str(fabric.base_fabric.base_fabric.fabric.fabric),cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,booking_quantity=fabric.booking_quantity,original_material_type='fabrics')
                    if fabric_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(
                            budget=budget,
                            item__in=fabric_extra_in_budget
                        ).delete()
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(id__in=list(fabric_ids)) 
                        for fabric in fabric_obj: 
                            fabric_id=int(fabric.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=fabric_id).update(good_description=str(fabric.base_fabric.base_fabric.fabric.fabric),cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,booking_quantity=fabric.booking_quantity,original_material_type='fabrics')
                    if fabric_ids == budget_fabric_ids:
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(id__in=list(fabric_ids)) 
                        for fabric in fabric_obj: 
                            fabric_id=int(fabric.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=fabric_id).update(good_description=str(fabric.base_fabric.base_fabric.fabric.fabric),cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,booking_quantity=fabric.booking_quantity,original_material_type='fabrics')
                    accessory_ids=set(accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=budget_name.id).values_list('id',flat=True))
                    budget_accessory_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='accessories',budget=budget).values_list('item',flat=True))
                    accessory_missing_in_budget = accessory_ids - budget_accessory_ids
                    accessory_extra_in_budget = budget_accessory_ids - accessory_ids
                    if accessory_missing_in_budget:
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(id__in=list(accessory_missing_in_budget))
                        for accessory in accessory_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,supplier=accessory.supplier,good_description=accessory.base_accessory.base_accessory.item,cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,budget=budget,item=int(accessory.id),original_material_type='accessories',booking_quantity=accessory.booking_quantity)
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(id__in=list(accessory_ids))
                        for accessory in accessory_obj:
                            accessory_id=int(accessory.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=accessory_id).update(good_description=str(accessory.base_accessory.base_accessory.item),cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,booking_quantity=accessory.booking_quantity,original_material_type='accessories')
                    if accessory_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(accessory_extra_in_budget)).delete()
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(id__in=list(accessory_ids))
                        for accessory in accessory_obj:
                            accessory_id=int(accessory.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=accessory_id).update(good_description=str(accessory.base_accessory.base_accessory.item),cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,booking_quantity=accessory.booking_quantity,original_material_type='accessories')
                    if accessory_ids == budget_accessory_ids:
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(id__in=list(accessory_ids))
                        for accessory in accessory_obj:
                            accessory_id=int(accessory.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=accessory_id).update(good_description=str(accessory.base_accessory.base_accessory.item),cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,booking_quantity=accessory.booking_quantity,original_material_type='accessories')
                    wash_ids=set(wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_name.id).values_list('id',flat=True))
                    budget_wash_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='wash',budget=budget).values_list('item',flat=True))
                    wash_missing_in_budget = wash_ids - budget_wash_ids
                    wash_extra_in_budget = budget_wash_ids - wash_ids
                    if wash_missing_in_budget:
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(id__in=list(wash_missing_in_budget))
                        for wash in wash_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,supplier=wash.plant,good_description=wash.process_details,cost_per_unit=wash.unit_price,material_type='accessories',budget=budget,item=int(wash.id),original_material_type='wash',booking_quantity=wash.consolidated_base_wash.wash_qty_pc)
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(id__in=list(wash_ids))
                        for wash in wash_obj:
                            wash_id=int(wash.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=wash_id).update(good_description=str(wash.process_details),cost_per_unit=wash.unit_price,material_type='accessories',booking_quantity=wash.consolidated_base_wash.wash_qty_pc,original_material_type='wash')
                    if wash_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(wash_extra_in_budget)).delete()
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(id__in=list(wash_ids))
                        for wash in wash_obj:
                            wash_id=int(wash.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=wash_id).update(good_description=str(wash.process_details),cost_per_unit=wash.unit_price,material_type='accessories',booking_quantity=wash.consolidated_base_wash.wash_qty_pc,original_material_type='wash')
                    if wash_ids == budget_wash_ids:
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(id__in=list(wash_ids))
                        for wash in wash_obj:
                            wash_id=int(wash.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=wash_id).update(good_description=str(wash.process_details),cost_per_unit=wash.unit_price,material_type='accessories',booking_quantity=wash.consolidated_base_wash.wash_qty_pc,original_material_type='wash')
                    print_ids=set(print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_name.id).values_list('id',flat=True))
                    budget_print_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='print',budget=budget).values_list('item',flat=True))
                    print_missing_in_budget = print_ids - budget_print_ids
                    print_extra_in_budget = budget_print_ids - print_ids
                    if print_missing_in_budget:
                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(id__in=list(print_missing_in_budget))
                        for item in print_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,good_description='print',cost_per_unit=item.print_cost,material_type='accessories',budget=budget,original_material_type='print',booking_quantity=item.consolidated_base_print.gmt_qty)
                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(id__in=list(print_ids))
                        for item in print_obj:
                            print_id=int(item.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=print_id).update(good_description='print',cost_per_unit=item.print_cost,material_type='accessories',booking_quantity=item.consolidated_base_print.gmt_qty,original_material_type='print')
                    if print_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(print_missing_in_budget))
                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(id__in=list(print_ids))
                        for item in print_obj:
                            print_id=int(item.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=print_id).update(good_description='print',cost_per_unit=item.print_cost,material_type='accessories',booking_quantity=item.consolidated_base_print.gmt_qty,original_material_type='print')
                    if print_ids ==  budget_print_ids:
                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(id__in=list(print_ids))
                        for item in print_obj:
                            print_id=int(item.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=print_id).update(good_description='print',cost_per_unit=item.print_cost,material_type='accessories',booking_quantity=item.consolidated_base_print.gmt_qty,original_material_type='print')
                
                    embroidery_ids=set(embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_name.id).values_list('id',flat=True))
                    budget_embroidery_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='embroidery',budget=budget).values_list('item',flat=True))

                    embroidery_missing_in_budget = embroidery_ids - budget_embroidery_ids
                    embroidery_extra_in_budget = budget_embroidery_ids - embroidery_ids
                    if embroidery_missing_in_budget:
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(id__in=list(embroidery_missing_in_budget))
                        for embroidery in embroidery_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,original_material_type='embroidery',booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty)
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(id__in=list(embroidery_ids))
                        for embroidery in embroidery_obj:
                            embroidery_id=int(embroidery.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=embroidery_id).update(good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty,original_material_type='embroidery')
                    if embroidery_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(embroidery_extra_in_budget)).delete()
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(id__in=list(embroidery_ids))
                        for embroidery in embroidery_obj:
                            embroidery_id=int(embroidery.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=embroidery_id).update(good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty,original_material_type='embroidery')
                    else:
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(id__in=list(embroidery_ids))
                        for embroidery in embroidery_obj:
                            embroidery_id=int(embroidery.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=embroidery_id).update(good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty,original_material_type='embroidery')
                    test_ids=set(material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=budget_name.id).values_list('id',flat=True))
                    budget_test_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='material_test',budget=budget).values_list('item',flat=True))

                    test_missing_in_budget = test_ids - budget_test_ids
                    test_extra_in_budget = budget_test_ids - test_ids

                    if test_missing_in_budget:
                        test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(id__in=list(test_missing_in_budget))
                        for test in test_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,original_material_type='material_test',booking_quantity=test.base_test.gmt_qty,item=int(test.id))
                        test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(id__in=list(test_ids))
                        for test in test_obj:
                            test_id=int(test.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=test_id).update(good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,booking_quantity=test.base_test.gmt_qty,original_material_type='material_test')
                    if test_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(test_extra_in_budget)).delete()
                        test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(id__in=list(test_ids))
                        for test in test_obj:
                            test_id=int(test.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=test_id).update(good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,booking_quantity=test.base_test.gmt_qty,original_material_type='material_test')
                    else:
                        test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(id__in=list(test_ids))
                        for test in test_obj:
                            test_id=int(test.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=test_id).update(good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,booking_quantity=test.base_test.gmt_qty,original_material_type='material_test')
                    supplier_obj = supplier_models.Suppliers.objects.get(id=174)
                    total_gmt_qty = report_aggregate_data.get('total_gmt_qty', 0) or 0
                    # ---------- CM BUDGET ----------
                    grand_total_cm_cost = report_aggregate_data['grand_total_cm_cost']

                    try:
                        cm_object = files_models.BudgetExtraInfo.objects.get(order=BacklogBudgets_obj,heading='cm')
                        cm_object.heading_value=grand_total_cm_cost
                        cm_object.save()
                    except ObjectDoesNotExist:
                        files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets_obj,heading='cm',heading_value=grand_total_cm_cost)
                    try:
                        total_gmt_object = files_models.BudgetExtraInfo.objects.get(order=BacklogBudgets_obj,heading='gmt_qty')
                        total_gmt_object.heading_value=total_gmt_qty
                        total_gmt_object.save()
                    except ObjectDoesNotExist:
                        files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets_obj,heading='gmt_qty',heading_value=total_gmt_qty)






                    # if grand_total_cm_cost > 0 and total_gmt_qty > 0:
                    #     cm_cost_per_unit = grand_total_cm_cost / total_gmt_qty
                    #     cm_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='cm')
                    #     if not cm_obj.exists():
                    #         files_models.BacklogBudgetCosting.objects.create(
                    #             parent_file=BacklogBudgets_obj.file,
                    #             order_no=BacklogBudgets_obj,
                    #             supplier=supplier_obj,
                    #             good_description='CM Budget',
                    #             cost_per_unit=cm_cost_per_unit,
                    #             material_type='accessories',
                    #             budget=budget,
                    #             original_material_type='cm',
                    #             booking_quantity=total_gmt_qty
                    #         )
                    #     else:
                    #         existing_total = sum(obj.costing_value for obj in cm_obj)
                    #         if existing_total != grand_total_cm_cost:
                    #             cm_obj.update(cost_per_unit=cm_cost_per_unit, booking_quantity=total_gmt_qty)


                    # ---------- OTHER BUDGET ----------
                    grand_total_other_cost = report_aggregate_data['grand_total_other_cost']
                    if grand_total_other_cost > 0 and total_gmt_qty > 0:
                        other_cost_per_unit = grand_total_other_cost / total_gmt_qty
                        other_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='other')
                        if not other_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Other Budget',
                                cost_per_unit=other_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='other',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in other_obj)
                            if existing_total != grand_total_other_cost:
                                other_obj.update(cost_per_unit=other_cost_per_unit, booking_quantity=total_gmt_qty)


                    # ---------- COMMERCIAL BUDGET ----------
                    grand_total_commercial_cost = report_aggregate_data['grand_total_commercial_cost']
                    if grand_total_commercial_cost > 0 and total_gmt_qty > 0:
                        commercial_cost_per_unit = grand_total_commercial_cost / total_gmt_qty
                        commercial_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='commercial')
                        if not commercial_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Commercial Budget',
                                cost_per_unit=commercial_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='commercial',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in commercial_obj)
                            if existing_total != grand_total_commercial_cost:
                                commercial_obj.update(cost_per_unit=commercial_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_courier_cost = report_aggregate_data['grand_total_courier_cost']
                    if grand_total_courier_cost > 0 and total_gmt_qty > 0:
                        courier_cost_per_unit = grand_total_courier_cost / total_gmt_qty

                        courier_obj = files_models.BacklogBudgetCosting.objects.filter(
                            budget=budget,
                            original_material_type='courier'
                        )

                        if not courier_obj.exists():
                            # Create new Courier Budget entry
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Courier Budget',
                                cost_per_unit=courier_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='courier',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            # Update existing record if total cost changed
                            existing_total = sum(obj.costing_value for obj in courier_obj)
                            if existing_total != grand_total_courier_cost:
                                courier_obj.update(
                                    cost_per_unit=courier_cost_per_unit,
                                    booking_quantity=total_gmt_qty
                                )
                    grand_total_profit_cost = report_aggregate_data['grand_total_profit_cost']

                    try:
                        profit_object = files_models.BudgetExtraInfo.objects.get(order=BacklogBudgets_obj,heading='profit_margin')
                        profit_object.heading_value=grand_total_profit_cost
                        profit_object.save()
                    except ObjectDoesNotExist:
                        files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets_obj,heading='profit_margin',heading_value=grand_total_profit_cost)


                    # if grand_total_profit_cost > 0 and total_gmt_qty > 0:
                    #     profit_cost_per_unit = grand_total_profit_cost / total_gmt_qty
                    #     profit_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='profit_margin')
                    #     if not profit_obj.exists():
                    #         files_models.BacklogBudgetCosting.objects.create(
                    #             parent_file=BacklogBudgets_obj.file,
                    #             order_no=BacklogBudgets_obj,
                    #             supplier=supplier_obj,
                    #             good_description='Profit Budget',
                    #             cost_per_unit=profit_cost_per_unit,
                    #             material_type='accessories',
                    #             budget=budget,
                    #             original_material_type='profit_margin',
                    #             booking_quantity=total_gmt_qty
                    #         )
                    #     else:
                    #         existing_total = sum(obj.costing_value for obj in profit_obj)
                    #         if existing_total != grand_total_profit_cost:
                    #             profit_obj.update(cost_per_unit=profit_cost_per_unit, booking_quantity=total_gmt_qty)

                    grand_total_agent_commision1_cost = report_aggregate_data['grand_total_agent_commision1_cost']
                    if grand_total_agent_commision1_cost > 0 and total_gmt_qty > 0:
                        agent_comm1_cost_per_unit = grand_total_agent_commision1_cost / total_gmt_qty
                        agent_comm1_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='a_c_1')
                        if not agent_comm1_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Agent Commission 1 Budget',
                                cost_per_unit=agent_comm1_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='a_c_1',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in agent_comm1_obj)
                            if existing_total != grand_total_agent_commision1_cost:
                                agent_comm1_obj.update(cost_per_unit=agent_comm1_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_agent_commision2_cost = report_aggregate_data['grand_total_agent_commision2_cost']
                    if grand_total_agent_commision2_cost > 0 and total_gmt_qty > 0:
                        agent_comm2_cost_per_unit = grand_total_agent_commision2_cost / total_gmt_qty
                        agent_comm2_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='a_c_2')
                        if not agent_comm2_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Agent Commission 2 Budget',
                                cost_per_unit=agent_comm2_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='a_c_2',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in agent_comm2_obj)
                            if existing_total != grand_total_agent_commision2_cost:
                                agent_comm2_obj.update(cost_per_unit=agent_comm2_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_freight_cost = report_aggregate_data['grand_total_freight_cost']
                    if grand_total_freight_cost > 0 and total_gmt_qty > 0:
                        freight_cost_per_unit = grand_total_freight_cost / total_gmt_qty
                        freight_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='freight')
                        if not freight_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Freight Budget',
                                cost_per_unit=freight_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='freight',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in freight_obj)
                            if existing_total != grand_total_freight_cost:
                                freight_obj.update(cost_per_unit=freight_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_insurance_cost = report_aggregate_data['grand_total_insurance_cost']
                    if grand_total_insurance_cost > 0 and total_gmt_qty > 0:
                        insurance_cost_per_unit = grand_total_insurance_cost / total_gmt_qty
                        insurance_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='insurance')
                        if not insurance_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Insurance Budget',
                                cost_per_unit=insurance_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='insurance',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in insurance_obj)
                            if existing_total != grand_total_insurance_cost:
                                insurance_obj.update(cost_per_unit=insurance_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_duty_cost = report_aggregate_data['grand_total_duty_cost']
                    if grand_total_duty_cost > 0 and total_gmt_qty > 0:
                        duty_cost_per_unit = grand_total_duty_cost / total_gmt_qty
                        duty_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='duty')
                        if not duty_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Duty Budget',
                                cost_per_unit=duty_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='duty',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in duty_obj)
                            if existing_total != grand_total_duty_cost:
                                duty_obj.update(cost_per_unit=duty_cost_per_unit, booking_quantity=total_gmt_qty)
                budget_models.BudgetNames.objects.filter(id=budget_name.id).update(unlock_status=False)
                messages.success(request, 'Budget Revision Created Successfully!!!')
                return redirect('file-budget-revision')
        context = {
            'form': form,
            'budget_obj': budget_obj  
        }
        return render(request, 'f_nd_b_app/file_budget/budget_revision.html', context)

    
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

    # Dept User file budget create

    if user_obj.user_type == 'dept_admin':
        budget_obj = budget_models.BudgetNames.objects.filter(unlock_status=True,management_budget_submit_status='Approved',file_budget_merchant_app__isnull=False)
     

        form = file_forms.BudgetRevisionForm()
        form.fields['file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",unlock_status=True)
        if request.method == "POST":
            form = file_forms.BudgetRevisionForm(request.POST)
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",unlock_status=True)
            if form.is_valid():
                budget_name = form.cleaned_data['budget']
                with transaction.atomic():
                    budget = budget_models.BudgetNames.objects.get(id=budget_name.id)
                    #_________________________MATERIAL SECTION_________________________
                    materials = merchant_global_function.consolidated_budgeted_materials(budget)
                    grand_total_accessory_cost=materials['grand_total_accessory_cost']
                    total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
                    total_wash_cost=materials['total_wash_cost']
                    total_print_cost=materials['total_print_cost']  
                    total_embroidery_cost=materials['total_embroidery_cost'] 
                    #______________________Style Wise Budget and Quoted Quotation Section___________________
                    final_budget_summary=merchant_global_function.style_wise_final_budget_and_quoted_costing_summary(budget_name.id)
                    style_wise_summary = final_budget_summary['style_wise_summary_list']
                    report_aggregate_data=merchant_global_function.final_budget_report_aggregate_data(budget_name.id,style_wise_summary)
                    total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
                    total_qty=report_aggregate_data['total_gmt_qty'],
                    
                    BacklogBudgets=files_models.BacklogBudgets.objects.filter(budget=budget).update(total_value=report_aggregate_data['total_revised_value'],gmt_qty=total_qty[0])
                    BacklogBudgets_obj=files_models.BacklogBudgets.objects.get(budget=budget)
                    fabric_ids=set(fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id=budget_name.id).values_list('id',flat=True))
                    budget_fabric_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='fabrics',budget=budget).values_list('item',flat=True))
                    fabric_missing_in_budget = fabric_ids - budget_fabric_ids
                    fabric_extra_in_budget = budget_fabric_ids - fabric_ids
                    if fabric_missing_in_budget:
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(id__in=list(fabric_missing_in_budget))
                        for fabric in fabric_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,supplier=fabric.supplier,good_description=str(fabric.base_fabric.base_fabric.fabric.fabric),material_type='fabrics',fabric_unit=fabric.converted_unit,budget=budget,item=int(fabric.id),booking_quantity=fabric.booking_quantity,cost_per_unit=fabric.cost_per_unit,original_material_type='fabrics')
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(id__in=list(fabric_ids)) 
                        for fabric in fabric_obj: 
                            fabric_id=int(fabric.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=fabric_id).update(good_description=str(fabric.base_fabric.base_fabric.fabric.fabric),cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,booking_quantity=fabric.booking_quantity,original_material_type='fabrics')
                    if fabric_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(
                            budget=budget,
                            item__in=fabric_extra_in_budget
                        ).delete()
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(id__in=list(fabric_ids)) 
                        for fabric in fabric_obj: 
                            fabric_id=int(fabric.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=fabric_id).update(good_description=str(fabric.base_fabric.base_fabric.fabric.fabric),cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,booking_quantity=fabric.booking_quantity,original_material_type='fabrics')
                    if fabric_ids == budget_fabric_ids:
                        fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(id__in=list(fabric_ids)) 
                        for fabric in fabric_obj: 
                            fabric_id=int(fabric.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=fabric_id).update(good_description=str(fabric.base_fabric.base_fabric.fabric.fabric),cost_per_unit=fabric.cost_per_unit,material_type='fabrics',fabric_unit=fabric.converted_unit,booking_quantity=fabric.booking_quantity,original_material_type='fabrics')
                    accessory_ids=set(accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=budget_name.id).values_list('id',flat=True))
                    budget_accessory_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='accessories',budget=budget).values_list('item',flat=True))
                    accessory_missing_in_budget = accessory_ids - budget_accessory_ids
                    accessory_extra_in_budget = budget_accessory_ids - accessory_ids
                    if accessory_missing_in_budget:
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(id__in=list(accessory_missing_in_budget))
                        for accessory in accessory_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,supplier=accessory.supplier,good_description=accessory.base_accessory.base_accessory.item,cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,budget=budget,item=int(accessory.id),original_material_type='accessories',booking_quantity=accessory.booking_quantity)
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(id__in=list(accessory_ids))
                        for accessory in accessory_obj:
                            accessory_id=int(accessory.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=accessory_id).update(good_description=str(accessory.base_accessory.base_accessory.item),cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,booking_quantity=accessory.booking_quantity,original_material_type='accessories')
                    if accessory_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(accessory_extra_in_budget)).delete()
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(id__in=list(accessory_ids))
                        for accessory in accessory_obj:
                            accessory_id=int(accessory.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=accessory_id).update(good_description=str(accessory.base_accessory.base_accessory.item),cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,booking_quantity=accessory.booking_quantity,original_material_type='accessories')
                    if accessory_ids == budget_accessory_ids:
                        accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(id__in=list(accessory_ids))
                        for accessory in accessory_obj:
                            accessory_id=int(accessory.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=accessory_id).update(good_description=str(accessory.base_accessory.base_accessory.item),cost_per_unit=accessory.cost_per_unit,material_type='accessories',accessory_unit=accessory.converted_unit,booking_quantity=accessory.booking_quantity,original_material_type='accessories')
                    wash_ids=set(wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_name.id).values_list('id',flat=True))
                    budget_wash_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='wash',budget=budget).values_list('item',flat=True))
                    wash_missing_in_budget = wash_ids - budget_wash_ids
                    wash_extra_in_budget = budget_wash_ids - wash_ids
                    if wash_missing_in_budget:
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(id__in=list(wash_missing_in_budget))
                        for wash in wash_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,supplier=wash.plant,good_description=wash.process_details,cost_per_unit=wash.unit_price,material_type='accessories',budget=budget,item=int(wash.id),original_material_type='wash',booking_quantity=wash.consolidated_base_wash.wash_qty_pc)
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(id__in=list(wash_ids))
                        for wash in wash_obj:
                            wash_id=int(wash.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=wash_id).update(good_description=str(wash.process_details),cost_per_unit=wash.unit_price,material_type='accessories',booking_quantity=wash.consolidated_base_wash.wash_qty_pc,original_material_type='wash')
                    if wash_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(wash_extra_in_budget)).delete()
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(id__in=list(wash_ids))
                        for wash in wash_obj:
                            wash_id=int(wash.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=wash_id).update(good_description=str(wash.process_details),cost_per_unit=wash.unit_price,material_type='accessories',booking_quantity=wash.consolidated_base_wash.wash_qty_pc,original_material_type='wash')
                    if wash_ids == budget_wash_ids:
                        wash_obj=wash_models.ConsolidatedWashBudgets.objects.filter(id__in=list(wash_ids))
                        for wash in wash_obj:
                            wash_id=int(wash.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=wash_id).update(good_description=str(wash.process_details),cost_per_unit=wash.unit_price,material_type='accessories',booking_quantity=wash.consolidated_base_wash.wash_qty_pc,original_material_type='wash')
                    print_ids=set(print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_name.id).values_list('id',flat=True))
                    budget_print_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='print',budget=budget).values_list('item',flat=True))
                    print_missing_in_budget = print_ids - budget_print_ids
                    print_extra_in_budget = budget_print_ids - print_ids
                    if print_missing_in_budget:
                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(id__in=list(print_missing_in_budget))
                        for item in print_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,good_description='print',cost_per_unit=item.print_cost,material_type='accessories',budget=budget,original_material_type='print',booking_quantity=item.consolidated_base_print.gmt_qty)
                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(id__in=list(print_ids))
                        for item in print_obj:
                            print_id=int(item.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=print_id).update(good_description='print',cost_per_unit=item.print_cost,material_type='accessories',booking_quantity=item.consolidated_base_print.gmt_qty,original_material_type='print')
                    if print_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(print_missing_in_budget))
                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(id__in=list(print_ids))
                        for item in print_obj:
                            print_id=int(item.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=print_id).update(good_description='print',cost_per_unit=item.print_cost,material_type='accessories',booking_quantity=item.consolidated_base_print.gmt_qty,original_material_type='print')
                    if print_ids ==  budget_print_ids:
                        print_obj=print_models.ConsolidatedPrintBudget.objects.filter(id__in=list(print_ids))
                        for item in print_obj:
                            print_id=int(item.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=print_id).update(good_description='print',cost_per_unit=item.print_cost,material_type='accessories',booking_quantity=item.consolidated_base_print.gmt_qty,original_material_type='print')
                
                    embroidery_ids=set(embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_name.id).values_list('id',flat=True))
                    budget_embroidery_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='embroidery',budget=budget).values_list('item',flat=True))

                    embroidery_missing_in_budget = embroidery_ids - budget_embroidery_ids
                    embroidery_extra_in_budget = budget_embroidery_ids - embroidery_ids
                    if embroidery_missing_in_budget:
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(id__in=list(embroidery_missing_in_budget))
                        for embroidery in embroidery_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,original_material_type='embroidery',booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty)
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(id__in=list(embroidery_ids))
                        for embroidery in embroidery_obj:
                            embroidery_id=int(embroidery.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=embroidery_id).update(good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty,original_material_type='embroidery')
                    if embroidery_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(embroidery_extra_in_budget)).delete()
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(id__in=list(embroidery_ids))
                        for embroidery in embroidery_obj:
                            embroidery_id=int(embroidery.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=embroidery_id).update(good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty,original_material_type='embroidery')
                    else:
                        embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(id__in=list(embroidery_ids))
                        for embroidery in embroidery_obj:
                            embroidery_id=int(embroidery.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=embroidery_id).update(good_description='embroidery',cost_per_unit=embroidery.embroidery_cost,material_type='accessories',budget=budget,booking_quantity=embroidery.consolidated_base_embroidery.gmt_qty,original_material_type='embroidery')
                    test_ids=set(material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=budget_name.id).values_list('id',flat=True))
                    budget_test_ids=set(files_models.BacklogBudgetCosting.objects.filter(material_type='accessories',original_material_type='material_test',budget=budget).values_list('item',flat=True))

                    test_missing_in_budget = test_ids - budget_test_ids
                    test_extra_in_budget = budget_test_ids - test_ids

                    if test_missing_in_budget:
                        test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(id__in=list(test_missing_in_budget))
                        for test in test_obj:
                            files_models.BacklogBudgetCosting.objects.create(parent_file=BacklogBudgets_obj.file,order_no=BacklogBudgets_obj,good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,original_material_type='material_test',booking_quantity=test.base_test.gmt_qty,item=int(test.id))
                        test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(id__in=list(test_ids))
                        for test in test_obj:
                            test_id=int(test.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=test_id).update(good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,booking_quantity=test.base_test.gmt_qty,original_material_type='material_test')
                    if test_extra_in_budget:
                        files_models.BacklogBudgetCosting.objects.filter(item__in=list(test_extra_in_budget)).delete()
                        test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(id__in=list(test_ids))
                        for test in test_obj:
                            test_id=int(test.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=test_id).update(good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,booking_quantity=test.base_test.gmt_qty,original_material_type='material_test')
                    else:
                        test_obj=material_test_models.ConsolidatedTestBudget.objects.filter(id__in=list(test_ids))
                        for test in test_obj:
                            test_id=int(test.id)
                            files_models.BacklogBudgetCosting.objects.filter(budget=budget,item=test_id).update(good_description=test.description_summary,cost_per_unit=test.unit_test_cost,material_type='accessories',budget=budget,booking_quantity=test.base_test.gmt_qty,original_material_type='material_test')
                    supplier_obj = supplier_models.Suppliers.objects.get(id=174)
                    total_gmt_qty = report_aggregate_data.get('total_gmt_qty', 0) or 0
                    # ---------- CM BUDGET ----------
                    grand_total_cm_cost = report_aggregate_data['grand_total_cm_cost']
                    try:
                        cm_object = files_models.BudgetExtraInfo.objects.get(order=BacklogBudgets_obj,heading='cm')
                        cm_object.heading_value=grand_total_cm_cost
                        cm_object.save()
                    except ObjectDoesNotExist:
                        files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets_obj,heading='cm',heading_value=grand_total_cm_cost)
                    try:
                        total_gmt_object = files_models.BudgetExtraInfo.objects.get(order=BacklogBudgets_obj,heading='gmt_qty')
                        total_gmt_object.heading_value=total_gmt_qty
                        total_gmt_object.save()
                    except ObjectDoesNotExist:
                        files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets_obj,heading='gmt_qty',heading_value=total_gmt_qty)



                    # if grand_total_cm_cost > 0 and total_gmt_qty > 0:
                    #     cm_cost_per_unit = grand_total_cm_cost / total_gmt_qty
                    #     cm_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='cm')
                    #     if not cm_obj.exists():
                    #         files_models.BacklogBudgetCosting.objects.create(
                    #             parent_file=BacklogBudgets_obj.file,
                    #             order_no=BacklogBudgets_obj,
                    #             supplier=supplier_obj,
                    #             good_description='CM Budget',
                    #             cost_per_unit=cm_cost_per_unit,
                    #             material_type='accessories',
                    #             budget=budget,
                    #             original_material_type='cm',
                    #             booking_quantity=total_gmt_qty
                    #         )
                    #     else:
                    #         existing_total = sum(obj.costing_value for obj in cm_obj)
                    #         if existing_total != grand_total_cm_cost:
                    #             cm_obj.update(cost_per_unit=cm_cost_per_unit, booking_quantity=total_gmt_qty)


                    # ---------- OTHER BUDGET ----------
                    grand_total_other_cost = report_aggregate_data['grand_total_other_cost']
                    if grand_total_other_cost > 0 and total_gmt_qty > 0:
                        other_cost_per_unit = grand_total_other_cost / total_gmt_qty
                        other_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='other')
                        if not other_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Other Budget',
                                cost_per_unit=other_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='other',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in other_obj)
                            if existing_total != grand_total_other_cost:
                                other_obj.update(cost_per_unit=other_cost_per_unit, booking_quantity=total_gmt_qty)


                    # ---------- COMMERCIAL BUDGET ----------
                    grand_total_commercial_cost = report_aggregate_data['grand_total_commercial_cost']
                    if grand_total_commercial_cost > 0 and total_gmt_qty > 0:
                        commercial_cost_per_unit = grand_total_commercial_cost / total_gmt_qty
                        commercial_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='commercial')
                        if not commercial_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Commercial Budget',
                                cost_per_unit=commercial_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='commercial',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in commercial_obj)
                            if existing_total != grand_total_commercial_cost:
                                commercial_obj.update(cost_per_unit=commercial_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_courier_cost = report_aggregate_data['grand_total_courier_cost']
                    if grand_total_courier_cost > 0 and total_gmt_qty > 0:
                        courier_cost_per_unit = grand_total_courier_cost / total_gmt_qty

                        courier_obj = files_models.BacklogBudgetCosting.objects.filter(
                            budget=budget,
                            original_material_type='courier'
                        )

                        if not courier_obj.exists():
                            # Create new Courier Budget entry
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Courier Budget',
                                cost_per_unit=courier_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='courier',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            # Update existing record if total cost changed
                            existing_total = sum(obj.costing_value for obj in courier_obj)
                            if existing_total != grand_total_courier_cost:
                                courier_obj.update(
                                    cost_per_unit=courier_cost_per_unit,
                                    booking_quantity=total_gmt_qty
                                )
                    grand_total_profit_cost = report_aggregate_data['grand_total_profit_cost']
                    try:
                        profit_object = files_models.BudgetExtraInfo.objects.get(order=BacklogBudgets_obj,heading='profit_margin')
                        profit_object.heading_value=grand_total_profit_cost
                        profit_object.save()
                    except ObjectDoesNotExist:
                        files_models.BudgetExtraInfo.objects.create(order=BacklogBudgets_obj,heading='profit_margin',heading_value=grand_total_profit_cost)

                    # if grand_total_profit_cost > 0 and total_gmt_qty > 0:
                    #     profit_cost_per_unit = grand_total_profit_cost / total_gmt_qty
                    #     profit_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='profit_margin')
                    #     if not profit_obj.exists():
                    #         files_models.BacklogBudgetCosting.objects.create(
                    #             parent_file=BacklogBudgets_obj.file,
                    #             order_no=BacklogBudgets_obj,
                    #             supplier=supplier_obj,
                    #             good_description='Profit Budget',
                    #             cost_per_unit=profit_cost_per_unit,
                    #             material_type='accessories',
                    #             budget=budget,
                    #             original_material_type='profit_margin',
                    #             booking_quantity=total_gmt_qty
                    #         )
                    #     else:
                    #         existing_total = sum(obj.costing_value for obj in profit_obj)
                    #         if existing_total != grand_total_profit_cost:
                    #             profit_obj.update(cost_per_unit=profit_cost_per_unit, booking_quantity=total_gmt_qty)

                    grand_total_agent_commision1_cost = report_aggregate_data['grand_total_agent_commision1_cost']
                    if grand_total_agent_commision1_cost > 0 and total_gmt_qty > 0:
                        agent_comm1_cost_per_unit = grand_total_agent_commision1_cost / total_gmt_qty
                        agent_comm1_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='a_c_1')
                        if not agent_comm1_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Agent Commission 1 Budget',
                                cost_per_unit=agent_comm1_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='a_c_1',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in agent_comm1_obj)
                            if existing_total != grand_total_agent_commision1_cost:
                                agent_comm1_obj.update(cost_per_unit=agent_comm1_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_agent_commision2_cost = report_aggregate_data['grand_total_agent_commision2_cost']
                    if grand_total_agent_commision2_cost > 0 and total_gmt_qty > 0:
                        agent_comm2_cost_per_unit = grand_total_agent_commision2_cost / total_gmt_qty
                        agent_comm2_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='a_c_2')
                        if not agent_comm2_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Agent Commission 2 Budget',
                                cost_per_unit=agent_comm2_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='a_c_2',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in agent_comm2_obj)
                            if existing_total != grand_total_agent_commision2_cost:
                                agent_comm2_obj.update(cost_per_unit=agent_comm2_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_freight_cost = report_aggregate_data['grand_total_freight_cost']
                    if grand_total_freight_cost > 0 and total_gmt_qty > 0:
                        freight_cost_per_unit = grand_total_freight_cost / total_gmt_qty
                        freight_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='freight')
                        if not freight_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Freight Budget',
                                cost_per_unit=freight_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='freight',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in freight_obj)
                            if existing_total != grand_total_freight_cost:
                                freight_obj.update(cost_per_unit=freight_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_insurance_cost = report_aggregate_data['grand_total_insurance_cost']
                    if grand_total_insurance_cost > 0 and total_gmt_qty > 0:
                        insurance_cost_per_unit = grand_total_insurance_cost / total_gmt_qty
                        insurance_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='insurance')
                        if not insurance_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Insurance Budget',
                                cost_per_unit=insurance_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='insurance',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in insurance_obj)
                            if existing_total != grand_total_insurance_cost:
                                insurance_obj.update(cost_per_unit=insurance_cost_per_unit, booking_quantity=total_gmt_qty)
                    grand_total_duty_cost = report_aggregate_data['grand_total_duty_cost']
                    if grand_total_duty_cost > 0 and total_gmt_qty > 0:
                        duty_cost_per_unit = grand_total_duty_cost / total_gmt_qty
                        duty_obj = files_models.BacklogBudgetCosting.objects.filter(budget=budget, original_material_type='duty')
                        if not duty_obj.exists():
                            files_models.BacklogBudgetCosting.objects.create(
                                parent_file=BacklogBudgets_obj.file,
                                order_no=BacklogBudgets_obj,
                                supplier=supplier_obj,
                                good_description='Duty Budget',
                                cost_per_unit=duty_cost_per_unit,
                                material_type='accessories',
                                budget=budget,
                                original_material_type='duty',
                                booking_quantity=total_gmt_qty
                            )
                        else:
                            existing_total = sum(obj.costing_value for obj in duty_obj)
                            if existing_total != grand_total_duty_cost:
                                duty_obj.update(cost_per_unit=duty_cost_per_unit, booking_quantity=total_gmt_qty)
                    budget_models.BudgetNames.objects.filter(id=budget_name.id).update(unlock_status=False)

                    messages.success(request, 'Budget Revision Created Successfully!!!')
                    return redirect("file-budget-revision")
            else:
                print(form.errors)
        context = {
            'form': form,
            'budget_obj': budget_obj,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/file_budget/budget_revision.html', context)
    
    
@login_required
def financing_pi_details_view(request, pk):
    
    pi_object = files_models.BacklogPI.objects.get(id=pk)
    pi_document_obj = files_models.BacklogPIDocument.objects.filter(backlog_pi=pi_object.id)
    pi_pos = files_models.BacklogPO.objects.filter(pi=pi_object)
    pi_breakdowns = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object)
    used_costing_ids = set(pi_breakdowns.values_list('backlog_budget_costing_id', flat=True))    
    grand_total_pi_value = pi_breakdowns.aggregate(total=Sum('pi_value'))['total'] or 0    

    costing_queryset = files_models.BacklogBudgetCosting.objects.filter(order_no=pi_object.parent_order)
    grouped_data = defaultdict(list)
    group_totals = defaultdict(lambda: {'costing_total': 0, 'pi_total': 0, 'balance_total': 0})

    grand_total_costing = 0
    grand_pi_value = 0
    grand_balance = 0

    for costing in costing_queryset:
        pi_obj=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing).values_list('pi',flat=True).distinct()
        pi_qs = files_models.BacklogPI.objects.filter(id__in=list(pi_obj))
        pi_obj_qs=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing)
        pi_total = sum(pi.pi_value for pi in pi_obj_qs)

        balance = costing.costing_value - pi_total
        material_type = costing.material_type

        grouped_data[material_type].append({
            'costing': costing,
            'pi_value': pi_total,
            'balance': balance,
        })

        group_totals[material_type]['costing_total'] += costing.costing_value
        group_totals[material_type]['pi_total'] += pi_total
        group_totals[material_type]['balance_total'] += balance

        grand_total_costing += costing.costing_value
        grand_pi_value += pi_total
        grand_balance += balance
    # print('pi_object.order_no',pi_object.order_no)
    grand_total_actual_btb=back_to_back_models.LCOpenedRequests.objects.filter(old_finance_budget=pi_object.parent_order).aggregate(total_value=Sum('value'))['total_value'] or 0
    # print('grand_total_actual_btb',grand_total_actual_btb)
    total_cash_payment_obj=files_models.BacklogPI.objects.filter(order_no=pi_object.order_no,cash_payment_old_pi__isnull=False,payment_type='cash',)
    grand_total_cash_payment=0
    for cash_payment in total_cash_payment_obj:
        grand_total_cash_payment+=cash_payment.pi_value
    actual_balance=grand_total_costing-(grand_total_actual_btb+grand_total_cash_payment)

    form = file_forms.FinancingForm()
    form.fields['file'].initial = pi_object.parent_file
    form.fields['order_no'].initial = pi_object.parent_order
    form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=pi_object.parent_file)

    if request.method == "POST":
        form = file_forms.FinancingForm(request.POST)
        
        if form.is_valid():
            file = form.cleaned_data['file']
            order_no = form.cleaned_data['order_no']
            remarks = form.cleaned_data['f_nd_b_remarks']
            tentative_lc_date = form.cleaned_data['tentative_lc_date']
            if file and order_no:
                files_models.BacklogPI.objects.filter(id=pk).update(
                        file=file,
                        order_no=order_no,
                        f_nd_b_submission='submitted',
                        f_nd_b_approval_status='Approved',
                        f_nd_b_approval_time = timezone.now() + timedelta(hours=6),
                        f_nd_b_remarks = remarks,
                        tentative_lc_date = tentative_lc_date
                    )
                messages.success(request, "PI Submitted Successfully!!!")
                return redirect("backlog_pi_index")
        else:
            print(form.errors)
   

    back_to_merchant_from = file_forms.BackToMerchantForm()
    if request.method == "POST":
        back_to_merchant_from = file_forms.BackToMerchantForm(request.POST)
        if back_to_merchant_from.is_valid():
            comment = back_to_merchant_from.cleaned_data['f_nd_b_comment']
            if comment:
                files_models.BacklogPI.objects.filter(id=pk).update(
                        f_nd_b_comment=comment,
                        manager_approval_status='back_to_merchant',
                        f_nd_b_submission='not_submitted',
                        management_status='not_submitted',
                        f_nd_b_user=request.user
                    )
            messages.success(request, "Information updated")
            return redirect("backlog_pi_index")
        else:
            print(back_to_merchant_from.errors)
    
    context={
        'pi_obj':pi_object,
        'pi_pos':pi_pos,
        'pi_breakdowns':pi_breakdowns,
        'grand_total_pi_value':grand_total_pi_value,
        'pi_document_obj': pi_document_obj,
        'form': form,
        'back_to_merchant_from': back_to_merchant_from,
        'grouped_data': dict(grouped_data),
        'group_totals': dict(group_totals),
        'grand_total_costing': grand_total_costing,
        'grand_pi_value': grand_pi_value,
        'grand_balance': grand_balance,
        'actual_balance':actual_balance,
        'costing_queryset': costing_queryset,
        'used_costing_ids': used_costing_ids
    }
    return render(request, 'f_nd_b_app/back_log_pi/pi_details.html', context)

@login_required
def approval_pi_details_view(request, pk):
    if 'pi_approvals_for_btb_lc' in request.user.f_nd_b_permissions or request.user.is_superuser == True:
        pi_object = files_models.BacklogPI.objects.get(id=pk)
        pi_document_obj = files_models.BacklogPIDocument.objects.filter(backlog_pi=pi_object.id)
        pi_pos = files_models.BacklogPO.objects.filter(pi=pi_object)
        pi_breakdowns = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object)
        used_costing_ids = set(pi_breakdowns.values_list('backlog_budget_costing_id', flat=True)) 
        grand_total_pi_value = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object).aggregate(total=Sum('pi_value'))['total'] or 0        

        costing_queryset = files_models.BacklogBudgetCosting.objects.filter(order_no=pi_object.parent_order)
        grouped_data = defaultdict(list)
        group_totals = defaultdict(lambda: {'costing_total': 0, 'pi_total': 0, 'balance_total': 0})

        grand_total_costing = 0
        grand_pi_value = 0
        grand_balance = 0

        parent_order_details = global_functions.individual_order_report_function(pi_object.parent_file.id,pi_object.parent_order.id)
        parent_lending_details = global_functions.order_that_lend_to_other_orders(pi_object.parent_order.id)

        if pi_object.order_no == pi_object.parent_order:
            finance_order_details = parent_order_details
            finance_lending_details= parent_lending_details
        else:
            finance_order_details = global_functions.individual_order_report_function(pi_object.file.id,pi_object.order_no.id)
            finance_lending_details = global_functions.order_that_lend_to_other_orders(pi_object.order_no.id)


        
            
        
        

        for costing in costing_queryset:
            pi_obj=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing).values_list('pi',flat=True).distinct()
            pi_qs = files_models.BacklogPI.objects.filter(id__in=list(pi_obj))
            pi_qs_obj=files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=costing)
            pi_total = sum(pi.pi_value for pi in pi_qs_obj)

            balance = costing.costing_value - pi_total
            material_type = costing.material_type

            grouped_data[material_type].append({
                'costing': costing,
                'pi_value': pi_total,
                'balance': balance,
            })

            group_totals[material_type]['costing_total'] += costing.costing_value
            group_totals[material_type]['pi_total'] += pi_total
            group_totals[material_type]['balance_total'] += balance

            grand_total_costing += costing.costing_value
            grand_pi_value += pi_total
            grand_balance += balance
        grand_total_actual_btb=back_to_back_models.LCOpenedRequests.objects.filter(old_finance_budget=pi_object.order_no).aggregate(total_value=Sum('value'))['total_value'] or 0
        total_cash_payment_obj=files_models.BacklogPI.objects.filter(order_no=pi_object.order_no,cash_payment_old_pi__isnull=False,payment_type='cash',)
        grand_total_cash_payment=0
        for cash_payment in total_cash_payment_obj:
            grand_total_cash_payment+=cash_payment.pi_value
        actual_balance=grand_total_costing-(grand_total_actual_btb+grand_total_cash_payment)


        if request.method == "POST":
            form = file_forms.FinancingManagementForm(request.POST, instance=pi_object)
            inputed_file = request.POST.get('file')
            form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=inputed_file)

            if form.is_valid():
                file = form.cleaned_data['file']
                order_no = form.cleaned_data['order_no']
                remarks = form.cleaned_data['management_remarks']
                tentative_lc_date = form.cleaned_data['tentative_lc_date']
                if file and order_no:
                    files_models.BacklogPI.objects.filter(id=pk).update(
                        file = file, 
                        order_no = order_no, 
                        f_nd_b_approval_status = 'Approved',
                        management_status = 'Approved',
                        management_approval_time = timezone.now() + timedelta(hours=6),
                        management_remarks = remarks,
                        tentative_lc_date=tentative_lc_date
                    )
                    messages.success(request, "PI Approved Successfully!!!")
                    return redirect("backlog_pi_index")

        else:
            form = file_forms.FinancingManagementForm(instance=pi_object, initial={'management_remarks': ""})
            form.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=pi_object.file)

        back_to_merchant_from = file_forms.BackToMerchantForm()
        if request.method == "POST":
            back_to_merchant_from = file_forms.BackToMerchantForm(request.POST)
            if back_to_merchant_from.is_valid():
                comment = back_to_merchant_from.cleaned_data['f_nd_b_comment']
                back_to = request.POST.get('back_to', None)
                if comment:
                    if back_to == 'back_to_merchant':
                        files_models.BacklogPI.objects.filter(id=pk).update(mdr_rejection_comment=comment, manager_approval_status='back_to_merchant', f_nd_b_submission='not_submitted', management_status='back_to_merchant',f_nd_b_approval_status='not_submitted', management_user=request.user,file=None,order_no=None)
                    elif back_to == 'back_to_f_nd_b':
                        files_models.BacklogPI.objects.filter(id=pk).update(f_nd_b_submission='submitted', manager_approval_status='Approved', management_status='rejected',f_nd_b_approval_status='not_submitted',management_user=request.user,file=None,order_no=None,management_comment=comment)
                        
                messages.success(request, "Information updated")
                return redirect("backlog_pi_index")
            
        # parent_order_context = {
        #     'file': parent_order_details ['file'],
        #     'order_no': parent_order_details ['order_no'],
        #     'grouped_data': dict(parent_order_details ['grouped_data']),
        #     'group_totals': dict(parent_order_details ['group_totals']),
        #     'grand_total_costing': parent_order_details ['grand_total_costing'] if parent_order_details ['grand_total_costing'] else 0,
        #     'grand_pi_value': parent_order_details ['grand_pi_value'],
        #     'grand_balance': parent_order_details ['grand_balance'],
        #     'actual_balance': parent_order_details ['actual_balance'],
        #     'budget_extra_info':parent_order_details ['budget_extra_info'],
        #     'grand_total_actual_financed':parent_order_details ['grand_total_actual_financed'],
        #     'actual_balance': parent_order_details ['actual_balance'],
        #     'cm':parent_order_details ['cm'],
        #     'profit_margin':parent_order_details ['profit_margin'],
        #     'gmt_qty':parent_order_details ['gmt_qty'],
        #     'total_budget_value':parent_order_details ['total_budget_value'],
        #     'lending_details':parent_lending_details
        # }
          
        
        context={
            'pi_obj':pi_object,
            'pi_pos':pi_pos,
            'pi_breakdowns':pi_breakdowns,
            'pi_document_obj': pi_document_obj,
            'grand_total_pi_value': grand_total_pi_value,
            'form': form,
            'back_to_merchant_from': back_to_merchant_from,
            'grouped_data': dict(grouped_data),
            'group_totals': dict(group_totals),
            'grand_total_costing': grand_total_costing,
            'grand_pi_value': grand_pi_value,
            'grand_balance': grand_balance,
            'actual_balance':actual_balance,
            'costing_queryset': costing_queryset,
            'used_costing_ids': used_costing_ids,
            'parent_gmt_qty':parent_order_details ['gmt_qty'],
            'parent_total_budget_value':parent_order_details ['total_budget_value'],
            'parent_lending_details':parent_lending_details,
            'finance_order_gmt_qty':finance_order_details ['gmt_qty'],
            'finance_total_budget_value':finance_order_details ['total_budget_value'],
            



            
        }
        return render(request, 'f_nd_b_app/back_log_pi/approval_pi_details.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

# def FileBudgetMDRSalesContract(request, pk):
#     if request.user.is_superuser == True:
#         get_obj = get_object_or_404(files_models.FileBudgets, id=pk)
#         form = file_forms.MDRSalesContractsForm()
#         file_id=get_obj.file
#         budget_id=get_obj.budget
#         mdr_sales_obj=sales_contract_models.SalesContractBudgets.objects.filter(budget=budget_id).values_list('sales_contract',flat=True)
#         form.fields['sales_contract'].queryset = files_models.FilesSalesContracts.objects.filter(file=file_id)
#         form.fields['mdr_sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.filter(id__in=list(mdr_sales_obj))
#         if request.method == "POST":
#             form = file_forms.MDRSalesContractsForm(request.POST, request.FILES)
#             if form.is_valid():
#                 mdr_contract = form.save(commit=False)
#                 mdr_contract.budget = get_obj
#                 mdr_contract.save()
#                 return redirect('file-budget-details', pk)  # Replace with your actual success URL
#         context = {
#             'form': form,
#             'get_obj': get_obj,
#         }
#         return render(request, 'f_nd_b_app/file_budget/mdr_sales_contract_form.html', context)
#     try:
#         user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
#     except:
#         return render(request, 'permission_app/permission_denied/account_index.html')
    
#     if user_obj.user_type == 'dept_admin':
#         get_obj = get_object_or_404(files_models.FileBudgets, id=pk)
#         form = file_forms.MDRSalesContractsForm()
#         file_id=get_obj.file
#         budget_id=get_obj.budget
#         mdr_sales_obj=sales_contract_models.SalesContractBudgets.objects.filter(budget=budget_id).values_list('sales_contract',flat=True)
#         form.fields['sales_contract'].queryset = files_models.FilesSalesContracts.objects.filter(file=file_id)
#         form.fields['mdr_sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.filter(id__in=list(mdr_sales_obj))
#         if request.method == "POST":
#             form = file_forms.MDRSalesContractsForm(request.POST, request.FILES)
#             if form.is_valid():
#                 mdr_contract = form.save(commit=False)
#                 mdr_contract.budget = get_obj
#                 mdr_contract.save()
#                 return redirect('file-budget-details', pk)  # Replace with your actual success URL
#         context = {
#             'form': form,
#             'get_obj': get_obj,
#         }
#         return render(request, 'f_nd_b_app/file_budget/mdr_sales_contract_form.html', context)
def FileBudgetMDRSalesContract(request, pk):
    get_obj = get_object_or_404(files_models.FileBudgets, id=pk)
    user_obj = None
    if not request.user.is_superuser:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except f_nd_b_user_models.AccountAllUsers.DoesNotExist:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type != 'dept_admin':
            return render(request, 'permission_app/permission_denied/account_index.html')

    form = file_forms.MDRSalesContractsForm()
    file_id = get_obj.file
    budget_id = get_obj.budget

    mdr_sales_ids = sales_contract_models.SalesContractBudgets.objects.filter(
        budget=budget_id
    ).values_list('sales_contract', flat=True)

    form.fields['sales_contract'].queryset = files_models.FilesSalesContracts.objects.filter(file=file_id)
    form.fields['mdr_sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.filter(id__in=mdr_sales_ids)

    if request.method == "POST":
        form = file_forms.MDRSalesContractsForm(request.POST, request.FILES)
        form.fields['sales_contract'].queryset = files_models.FilesSalesContracts.objects.filter(file=file_id)
        form.fields['mdr_sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.filter(id__in=mdr_sales_ids)

        if form.is_valid():
            mdr_contract = form.save(commit=False)
            mdr_contract.budget = get_obj
            mdr_contract.save()
            return redirect('file-budget-details', id=pk)

    context = {
        'form': form,
        'get_obj': get_obj,
        'user_obj':user_obj,
    }
    return render(request, 'f_nd_b_app/file_budget/mdr_sales_contract_form.html', context)


def FileBudgetMDRSalesContractUpdate(request, pk, id):
    get_obj = get_object_or_404(files_models.FileBudgets, id=pk)
    instance = get_object_or_404(files_models.MDRSalesContracts, id=id)
    user_obj = None
    if not request.user.is_superuser:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except f_nd_b_user_models.AccountAllUsers.DoesNotExist:
            return render(request, 'permission_app/permission_denied/account_index.html')
        
        if user_obj.user_type != 'dept_admin':
            return render(request, 'permission_app/permission_denied/account_index.html')
    file_id = get_obj.file
    budget_id = get_obj.budget

    mdr_sales_ids = sales_contract_models.SalesContractBudgets.objects.filter(
        budget=budget_id
    ).values_list('sales_contract', flat=True)

    if request.method == "POST":
        form = file_forms.MDRSalesContractsForm(request.POST, request.FILES, instance=instance)
        form.fields['sales_contract'].queryset = files_models.FilesSalesContracts.objects.filter(file=file_id)
        form.fields['mdr_sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.filter(id__in=mdr_sales_ids)

        if form.is_valid():
            updated_contract = form.save(commit=False)
            updated_contract.budget = get_obj
            updated_contract.save()
            return redirect('file-budget-details', id=pk)
    else:
        form = file_forms.MDRSalesContractsForm(instance=instance)
        form.fields['sales_contract'].queryset = files_models.FilesSalesContracts.objects.filter(file=file_id)
        form.fields['mdr_sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.filter(id__in=mdr_sales_ids)

    context = {
        'form': form,
        'get_obj': get_obj,
        'user_obj':user_obj,
    }
    return render(request, 'f_nd_b_app/file_budget/mdr_sales_contract_form.html', context)

def FileBudgetMDRSalesContractdelete(request, pk, id):  
    instance = get_object_or_404(files_models.MDRSalesContracts, id=id)
    if not request.user.is_superuser:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        except f_nd_b_user_models.AccountAllUsers.DoesNotExist:
            return render(request, 'permission_app/permission_denied/account_index.html')

        if user_obj.user_type != 'dept_admin':
            return render(request, 'permission_app/permission_denied/account_index.html')

    instance.delete()
    return redirect('file-budget-details', id=pk)





@login_required
def file_budget_transfer_create_view(request,pk):
    forward_budget_id=pk
    obj=files_models.FileBudgets.objects.get(id=pk)
    old_file=obj.file
    print('old_file',old_file)
    old_budget=obj.budget
    old_order_no=obj.order_no
    print('old_order_no',old_order_no)
    if request.user.is_superuser == True:

        form = file_forms.SuperUserFileBudgetTransferForm()
    
        form.fields['file'].queryset = files_models.Files.objects.all().order_by('-id')
        if request.method == 'POST':
            form = file_forms.SuperUserFileBudgetTransferForm(request.POST)
            if form.is_valid():
                file = form.cleaned_data['file']
                order_no = form.cleaned_data['order_no']

                with transaction.atomic():
                    budget = budget_models.BudgetNames.objects.get(id=old_budget.id)
                    mdr_sales_contracts_obj=files_models.MDRSalesContracts.objects.get(budget__id=pk)

                    try:
                        file_sales_obj = files_models.FilesSalesContracts.objects.get(file=file)
                    except ObjectDoesNotExist:
                        messages.error(
                            request,
                            f"No Sales Contract found for the selected file ({file}). Please add a File Sales Contract first."
                        )
                        return render(request, 'f_nd_b_app/file_budget/transfer_create.html', {'form': form})
                    balance = file_sales_obj.sales_contract_balance or 0
                    replaced = mdr_sales_contracts_obj.replaced_value or 0
                    # if balance < replaced:
                    #     messages.error(
                    #         request,
                    #         f"Replaced value ({replaced}) cannot be greater than available File Sales Contract balance ({balance})."
                    #     )
                    #     return redirect('budgets_views')

                    files_models.FileBudgets.objects.filter(id=pk).update(file=file,order_no=order_no)
                    files_models.MDRSalesContracts.objects.filter(budget__id=pk).update(sales_contract=file_sales_obj)
                    BacklogBudgets_obj_ids=files_models.BacklogBudgets.objects.filter(file=old_file,order_no=old_order_no).values_list('id',flat=True)
                 
                    BacklogBudgets_obj=files_models.BacklogBudgets.objects.get(file=old_file,order_no=old_order_no)
              
                    files_models.BacklogBudgets.objects.filter(file=old_file,order_no=old_order_no).update(file=file,order_no=order_no)
                    order_no_obj_ids = list(
                        files_models.BacklogBudgetCosting.objects.filter(
                            parent_file=old_file,
                            order_no__id__in=list(BacklogBudgets_obj_ids)
                        ).values_list('id', flat=True)
                    )
                    Budget_obj_ids = list(
                        files_models.BacklogBudgetCosting.objects.filter(
                            parent_file=old_file,
                            budget=budget
                        ).values_list('id', flat=True)
                    )

                    BudgetCosting_obj_ids = list(set(order_no_obj_ids + Budget_obj_ids))
                    files_models.BacklogBudgetCosting.objects.filter(id__in=BudgetCosting_obj_ids).update(parent_file=file)

                    costing_pi_ids = list(
                        files_models.BacklogPI.objects.filter(
                            parent_order=BacklogBudgets_obj
                        ).values_list('id', flat=True)
                    )
                    pi_ids = list(set(costing_pi_ids))

                    print('pi_ids',pi_ids)
                    files_models.BacklogPI.objects.filter(parent_file=old_file,id__in=pi_ids).update(parent_file=file)
                    files_models.BacklogPI.objects.filter(file=old_file,id__in=pi_ids).update(file=file)
                    btb_ids=back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(pi_ids)).values_list('btb_lc',flat=True)
                    back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(pi_ids)).update(file=file)
                    back_to_back_models.BTBLCs.objects.filter(id__in=list(btb_ids),parent_file=old_file).update(parent_file=file)
                    back_to_back_models.BTBLCs.objects.filter(id__in=list(btb_ids),finance_file=old_file).update(finance_file=file)
                messages.success(request, 'File Budget has been transferred successfully!')
                return redirect('budgets_views')
        context = {
            'form': form,  

        }
        return render(request, 'f_nd_b_app/file_budget/transfer_create.html', context)

    
    try:
        user_obj=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

    # Dept User file budget create

    if user_obj.user_type == 'dept_admin':
        form = file_forms.SuperUserFileBudgetTransferForm()
        form.fields['file'].queryset = files_models.Files.objects.filter(department=user_obj.department).order_by('-id')

        if request.method == "POST":
            form = file_forms.SuperUserFileBudgetTransferForm(request.POST)
            if form.is_valid():

                file = form.cleaned_data['file']
                order_no = form.cleaned_data['order_no']
               
                with transaction.atomic():
                    budget = budget_models.BudgetNames.objects.get(id=old_budget.id)
                    mdr_sales_contracts_obj=files_models.MDRSalesContracts.objects.get(budget__id=pk)

                    try:
                        file_sales_obj = files_models.FilesSalesContracts.objects.get(file=file)
                    except ObjectDoesNotExist:
                        messages.error(
                            request,
                            f"No Sales Contract found for the selected file ({file}). Please add a File Sales Contract first."
                        )
                        return render(request, 'f_nd_b_app/file_budget/transfer_create.html', {'form': form})
                    balance = file_sales_obj.sales_contract_balance or 0
                    replaced = mdr_sales_contracts_obj.replaced_value or 0
                    # if balance < replaced:
                    #     messages.error(
                    #         request,
                    #         f"Replaced value ({replaced}) cannot be greater than available File Sales Contract balance ({balance})."
                    #     )
                    #     return redirect('budgets_views')

                    files_models.FileBudgets.objects.filter(id=pk).update(file=file,order_no=order_no)
                    files_models.MDRSalesContracts.objects.filter(budget__id=pk).update(sales_contract=file_sales_obj)
                    BacklogBudgets_obj_ids=files_models.BacklogBudgets.objects.filter(file=old_file,order_no=old_order_no).values_list('id',flat=True)
                    try:
                        BacklogBudgets_obj=files_models.BacklogBudgets.objects.get(file=old_file,order_no=old_order_no)
                    except:
                        BacklogBudgets_obj=None
                    files_models.BacklogBudgets.objects.filter(file=old_file,order_no=old_order_no).update(file=file,order_no=order_no)
                    order_no_obj_ids = list(
                        files_models.BacklogBudgetCosting.objects.filter(
                            parent_file=old_file,
                            order_no__id__in=list(BacklogBudgets_obj_ids)
                        ).values_list('id', flat=True)
                    )
                    Budget_obj_ids = list(
                        files_models.BacklogBudgetCosting.objects.filter(
                            parent_file=old_file,
                            budget=budget
                        ).values_list('id', flat=True)
                    )

                    BudgetCosting_obj_ids = list(set(order_no_obj_ids + Budget_obj_ids))
                    files_models.BacklogBudgetCosting.objects.filter(id__in=BudgetCosting_obj_ids).update(parent_file=file)

                    costing_pi_ids = list(
                        files_models.BacklogPI.objects.filter(
                            parent_order=BacklogBudgets_obj
                        ).values_list('id', flat=True)
                    )
                    pi_ids = list(set(costing_pi_ids))

                    print('pi_ids',pi_ids)
                    files_models.BacklogPI.objects.filter(parent_file=old_file,id__in=pi_ids).update(parent_file=file)
                    files_models.BacklogPI.objects.filter(file=old_file,id__in=pi_ids).update(file=file)
                    btb_ids=back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(pi_ids)).values_list('btb_lc',flat=True)
                    back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(pi_ids)).update(file=file)
                    back_to_back_models.BTBLCs.objects.filter(id__in=list(btb_ids),parent_file=old_file).update(parent_file=file)
                    back_to_back_models.BTBLCs.objects.filter(id__in=list(btb_ids),finance_file=old_file).update(finance_file=file)
                messages.success(request, 'File Budget has been transferred successfully!')
                return redirect("budgets_views")
         
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/file_budget/transfer_create.html', context)
    

def change_supplier_pi_modal(request, pk):
    obj = get_object_or_404(files_models.BacklogPI, pk=pk)

    if request.method == "POST":
        form = file_forms.ChangeSuplierBacklogPIUpdateForm(
            request.POST,
            request.FILES,
            instance=obj
        )
        if form.is_valid():
            form= form.save(commit=False)
            form.save()
            return JsonResponse({'success': True})
    else:
        if obj.original_supplier == None:
            form = file_forms.ChangeSuplierBacklogPIUpdateForm(
            instance=obj,
            initial={
                'original_supplier': obj.supplier,  # show current supplier
                'supplier': None                     # leave new supplier empty
            }
            )
        else:
            form = file_forms.ChangeSuplierBacklogPIUpdateForm(instance=obj)

    return render(
        request,
        'f_nd_b_app/back_log_pi/change_supplier_modal_form.html',
        {
            'form': form,
            'obj': obj
        }
    )