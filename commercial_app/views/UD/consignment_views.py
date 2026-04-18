from django.shortcuts import render,redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
# from ..views import global_function
from permission_app.views.permission_function import has_permissions
from commercial_app.views import user_global_function
from registration_app.models import user_models
from ...forms.UD import consignment_forms
from ...models.UD import consignment_models
from f_nd_b_app.models import back_to_back_models
from django.db.models import Q
from django.forms import modelformset_factory
from merchant_app.models import pi_upload_models,sales_contract_models,fabric_models,accessory_models
from django.db import transaction
@login_required
def ajax_pi_load_budget(request):
    btb_lc_id = request.GET.get('btb_lc')
    pi_id=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc_id).values_list('request__pi',flat=True)
    btb_lc_obj=pi_upload_models.SupplierPIs.objects.filter(id__in=list(pi_id))
    return render(request, 'commercial_app/consignment/ajax/load_btb_lc.html', {'btb_lc_obj': btb_lc_obj})

@login_required
def pi_item_load(request):
    pi_id= request.GET.getlist('pi[]')
    fabric_pi_item_obj=pi_upload_models.SupplierPiFabrics.objects.filter(pi__id__in=list(pi_id))
    FabricFormset = modelformset_factory(pi_upload_models.SupplierPiFabrics, form=consignment_forms.ConsignmentPIFabricCreateForm, extra=0)
    fabric_formset = FabricFormset(queryset=fabric_pi_item_obj,prefix='fabric_formset')
    accessory_pi_item_obj=pi_upload_models.SupplierPIAccessories.objects.filter(pi__id__in=list(pi_id))
    AccessoryFormset = modelformset_factory(pi_upload_models.SupplierPIAccessories, form=consignment_forms.ConsignmentPIAccessoriesCreateForm, extra=0)
    accessory_formset = AccessoryFormset(queryset= accessory_pi_item_obj,prefix='accessory_formset')
  
    context = {
       'FabricFormset':fabric_formset,
       'AccessoryFormset':accessory_formset,
    }
    return render(request, 'commercial_app/consignment/ajax/pi_item_load.html', context)


@login_required
def consignment_index_view(request):
    user_module_list=user_global_function.com_user_permission_check(request)
    consignment_obj=consignment_models.Consignments.objects.all()
    context = {
        'user_module_list':user_module_list,
        'consignment_obj':consignment_obj
        }
    return render(request, 'commercial_app/consignment/index.html', context)
        

@login_required
def consignment_pi_wise_create_view(request):
    user_module_list=user_global_function.com_user_permission_check(request)
    form=consignment_forms.ConsignmentCreateForm()
    pi_form=consignment_forms.ConsignmentPICreateForm()
    doc_form=consignment_forms.ConsignmentDocumentCreateForm()
    FabricFormset = modelformset_factory(pi_upload_models.SupplierPiFabrics, form=consignment_forms.ConsignmentPIFabricCreateForm, extra=0)
    fabric_formset = FabricFormset(queryset=pi_upload_models.SupplierPiFabrics.objects.none(),prefix='fabric_formset')
    AccessoryFormset = modelformset_factory(pi_upload_models.SupplierPIAccessories, form=consignment_forms.ConsignmentPIAccessoriesCreateForm, extra=0)
    accessory_formset = AccessoryFormset(queryset= pi_upload_models.SupplierPIAccessories.objects.none(),prefix='accessory_formset')
    if request.method == "POST":
        form=consignment_forms.ConsignmentCreateForm(request.POST)
        pi_form=consignment_forms.ConsignmentPICreateForm(request.POST)
        doc_form=consignment_forms.ConsignmentDocumentCreateForm(request.POST,request.FILES)
        fabric_formset = FabricFormset(request.POST,prefix='fabric_formset')
        accessory_formset = AccessoryFormset(request.POST,prefix='accessory_formset')
        if form.is_valid() and pi_form.is_valid() and doc_form.is_valid() and fabric_formset.is_valid() and accessory_formset:
            consignment_obj=form.save()
            print('consignment_obj',consignment_obj)
            documents_obj=request.FILES.getlist('file')
            selected_pis = pi_form.cleaned_data['pi']  
            for supplier_pi in selected_pis:
                consignment_models.ConsignmentPIs.objects.create(
                    Consignment=consignment_obj,
                    pi=supplier_pi
                )
            for document in documents_obj:
                consignment_models.ConsignmentDocuments.objects.create(
                    Consignment=consignment_obj,
                    file=document
                )

            for fabric_form in fabric_formset:
                fabric_obj = fabric_form.save(commit=False)
                fabric=consignment_models.ConsignmentFabrics()
                fabric.Consignment = consignment_obj
                fabric.pi_fabric = fabric_obj
                fabric.save()

            for accessory_form in accessory_formset:
                accessory_obj = accessory_form.save(commit=False)
                accessory=consignment_models.ConsignmentAccessories()
                accessory.Consignment = consignment_obj
                accessory.pi_accessories = accessory_obj
                accessory.save()
            messages.success(request, 'Success: consignment Create!!')
            return redirect('consignment_index')
            # if documents_obj:
            #     for doc in documents_obj:
            #         consignment_models.ConsignmentDocuments.objects.create(Consignment=consignment_obj,file=doc)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}") 
                return redirect('consignment_index')
    context = {
        'user_module_list':user_module_list,
        'form':form,
        'pi_form':pi_form,
        'doc_form':doc_form,
        'FabricFormset':fabric_formset,
        'AccessoryFormset':accessory_formset,
        }
    return render(request, 'commercial_app/consignment/pi/create.html', context)



@login_required
def ajax_consignment_item_load(request):
    id = request.GET.get('consignment_id')
    print('id',id)
    consignment_obj=consignment_models.Consignments.objects.get(id=id)
    fabric_item_pi=consignment_models.ConsignmentFabrics.objects.filter(Consignment=consignment_obj)
    print('fabric_item_pi',fabric_item_pi)
    accessory_item_pi=consignment_models.ConsignmentAccessories.objects.filter(Consignment=consignment_obj)
    # sample = sample_models.Samples.objects.get(id=id)
  
    context = {
        'consignment_obj':consignment_obj,
        'fabric_item_pi':fabric_item_pi,
        'accessory_item_pi':accessory_item_pi
    }
    return render(request, 'commercial_app/consignment/pi/consignment_item_load.html',context)


@login_required
def consignment_sales_contract_wise_create_view(request):
    user_module_list=user_global_function.com_user_permission_check(request)
    form=consignment_forms.ConsignmentSalasContractCreateForm()
    sales_form=consignment_forms.ConsignmentSalesContractCreateForm()

    doc_form=consignment_forms.ConsignmentDocumentCreateForm()
    FabricFormset = modelformset_factory(fabric_models.ConsolidatedFabricBudgets, form=consignment_forms.ConsignmentsalesContractFabicCreateForm, extra=0)

    fabric_formset = FabricFormset(queryset=fabric_models.ConsolidatedFabricBudgets.objects.none(),prefix='fabric_formset')
    AccessoryFormset = modelformset_factory(accessory_models.ConsolidatedAccessoryBudgets, form=consignment_forms.ConsignmentsalesContractAccessoryCreateForm, extra=0)
    accessory_formset = AccessoryFormset(queryset= accessory_models.ConsolidatedAccessoryBudgets.objects.none(),prefix='accessory_formset')
    if request.method == "POST":
        form=consignment_forms.ConsignmentSalasContractCreateForm(request.POST)
        sales_form=consignment_forms.ConsignmentSalesContractCreateForm(request.POST)
        doc_form=consignment_forms.ConsignmentDocumentCreateForm(request.POST,request.FILES)
        fabric_formset = FabricFormset(request.POST,prefix='fabric_formset')
        accessory_formset = AccessoryFormset(request.POST,prefix='accessory_formset')
        if form.is_valid() and doc_form.is_valid() and fabric_formset.is_valid() and accessory_formset:
            consignment_obj=form.save()
            print('consignment_obj',consignment_obj)
            documents_obj=request.FILES.getlist('file')
            selected_sales = request.POST.getlist('sales_contract')
            for sales in selected_sales:
                consignment_models.ConsignmentSalesContracts.objects.create(
                    Consignment=consignment_obj,

                    sales_contract=sales_contract_models.BuyerSalesContracts.objects.get(id=int(sales))
                )
            for document in documents_obj:
                consignment_models.ConsignmentDocuments.objects.create(
                    Consignment=consignment_obj,
                    file=document
                )

            for fabric_form in fabric_formset:
                fabric_obj = fabric_form.save(commit=False)
                fabric=consignment_models.ConsignmentFOCFabrics()
                fabric.Consignment = consignment_obj
                fabric.budgeted_fabric = fabric_obj
                if fabric_form.cleaned_data['receive_quantity'] is not None:
                    fabric.receive_quantity = fabric_form.cleaned_data['receive_quantity']
                    fabric.save()

            for accessory_form in accessory_formset:
                accessory_obj = accessory_form.save(commit=False)
                accessory=consignment_models.ConsignmentFOCAccessories()
                accessory.Consignment = consignment_obj
                accessory.budgeted_accessories = accessory_obj
                if accessory_form.cleaned_data['receive_quantity'] is not None:
                    accessory.receive_quantity = accessory_form.cleaned_data['receive_quantity']
                    accessory.save()
            messages.success(request, 'Success: consignment Create!!')
            return redirect('consignment_index')
            # if documents_obj:
            #     for doc in documents_obj:
            #         consignment_models.ConsignmentDocuments.objects.create(Consignment=consignment_obj,file=doc)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}") 
                return redirect('consignment_index')



    context = {
        'user_module_list':user_module_list,
        'form':form,
        'sales_form':sales_form,
        'doc_form':doc_form,
        'FabricFormset':fabric_formset,
        'AccessoryFormset':accessory_formset,
        }
    return render(request, 'commercial_app/consignment/sales_contract/create.html', context)



@login_required
def sales_contract_wise_item_load(request):
    sales_contract_id= request.GET.getlist('sales_contract[]')
    budget_id_list=sales_contract_models.SalesContractBudgets.objects.filter(sales_contract__id__in=list(sales_contract_id)).values_list('budget',flat=True)
    fabric_item_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id__in=list(budget_id_list))
    FabricFormset = modelformset_factory(fabric_models.ConsolidatedFabricBudgets, form=consignment_forms.ConsignmentsalesContractFabicCreateForm, extra=0)
    fabric_formset = FabricFormset(queryset=fabric_item_obj,prefix='fabric_formset')
    # accessory_pi_item_obj=pi_upload_models.SupplierPIAccessories.objects.filter(pi__id__in=list(pi_id))
    accessory_item_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id__in=list(budget_id_list))
    AccessoryFormset = modelformset_factory(accessory_models.ConsolidatedAccessoryBudgets, form=consignment_forms.ConsignmentsalesContractAccessoryCreateForm, extra=0)
    accessory_formset = AccessoryFormset(queryset=accessory_item_obj,prefix='accessory_formset')
  
    context = {
       'FabricFormset':fabric_formset,
       'AccessoryFormset':accessory_formset,
    }
    return render(request, 'commercial_app/consignment/ajax/sales_contract_item_load.html', context)



def consignment_delete(request,id):
    consignment_obj=consignment_models.Consignments.objects.get(id=id)
  
    try:
        with transaction.atomic():
            fabric_obj=consignment_models.ConsignmentFabrics.objects.filter(Consignment=consignment_obj).delete()
            fabric_foc_obj=consignment_models.ConsignmentFOCFabrics.objects.filter(Consignment=consignment_obj).delete()
            accessory_obj=consignment_models.ConsignmentAccessories.objects.filter(Consignment=consignment_obj).delete()
            accessory_foc_obj=consignment_models.ConsignmentFOCAccessories.objects.filter(Consignment=consignment_obj).delete()
            doc_obj=consignment_models.ConsignmentDocuments.objects.filter(Consignment=consignment_obj).delete()
            pi_obj=consignment_models.ConsignmentPIs.objects.filter(Consignment=consignment_obj).delete()
            sales_obj=consignment_models.ConsignmentSalesContracts.objects.filter(Consignment=consignment_obj).delete()
            consignment_obj.delete()
    except:
        messages.error(request, 'Delete is not possible')
        return redirect('consignment_index')
    
    
    messages.success(request, 'Success: Pi Upload Is Deleted')
    return redirect('consignment_index')



def consignment_details(request,id):
    user_module_list=user_global_function.com_user_permission_check(request)
    consignment_obj=consignment_models.Consignments.objects.get(id=id)
    fabric_obj=consignment_models.ConsignmentFabrics.objects.filter(Consignment=consignment_obj)
    fabric_foc_obj=consignment_models.ConsignmentFOCFabrics.objects.filter(Consignment=consignment_obj).delete()
    accessory_obj=consignment_models.ConsignmentAccessories.objects.filter(Consignment=consignment_obj).delete()
    accessory_foc_obj=consignment_models.ConsignmentFOCAccessories.objects.filter(Consignment=consignment_obj).delete()
    doc_obj=consignment_models.ConsignmentDocuments.objects.filter(Consignment=consignment_obj).delete()
    pi_obj=consignment_models.ConsignmentPIs.objects.filter(Consignment=consignment_obj).delete()
    sales_obj=consignment_models.ConsignmentSalesContracts.objects.filter(Consignment=consignment_obj).delete()
    context={
        'consignment_obj':consignment_obj,
        'fabric_obj': fabric_obj,
        'fabric_foc_obj':fabric_foc_obj,
        'accessory_obj':accessory_obj,
        'accessory_foc_obj':accessory_foc_obj,
        'doc_obj':doc_obj,
        'pi_obj':pi_obj,
        'sales_obj':sales_obj,
        'user_module_list':user_module_list
    }
    return render(request, 'commercial_app/consignment/details.html', context)




@login_required

def search_consignment_view(request):
    search_input= request.GET.get('search_input')        

    consignment_obj=consignment_models.Consignments.objects.all()
    if search_input == None:
        messages.warning(request, "Please enter a value to search")
        return redirect("consignment_index")
    consignment_obj = consignment_models.Consignments.objects.filter(Consignment_no__icontains=search_input)

    return render(request, 'commercial_app/consignment/search.html', {'consignment_obj':consignment_obj})