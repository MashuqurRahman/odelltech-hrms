from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import files_models,dummy_sales_contract_models
from datetime import date
from ..forms import file_forms, dummy_contract_forms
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
from django.forms import modelformset_factory
from django.db import transaction
from django.http import JsonResponse

@login_required
def dummy_sales_contract_index_views(request):
   
    if request.user.is_superuser == True:
        dummy_contract_list = dummy_sales_contract_models.DummySalesContracts.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(dummy_contract_list, 20)
        try:
            contract = paginator.page(page)
        except PageNotAnInteger:
            contract = paginator.page(1)
        except EmptyPage:
            contract = paginator.page(paginator.num_pages)

        context={
            'contract_list':contract,
            'dummy_contract_list': dummy_contract_list
        }

        return render(request, 'f_nd_b_app/dummy_contract/contract_filing/index.html', context)
    try:
        temp_user=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user,module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if temp_user.user_type =='branch_admin':
        dummy_contract_list = dummy_sales_contract_models.DummySalesContracts.objects.all().order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(dummy_contract_list, 20)
        try:
            contract = paginator.page(page)
        except PageNotAnInteger:
            contract = paginator.page(1)
        except EmptyPage:
            contract = paginator.page(paginator.num_pages)

        context={
            'contract_list':contract,
            'dummy_contract_list': dummy_contract_list
        }

        return render(request, 'f_nd_b_app/dummy_contract/contract_filing/index.html', context)
        
    else:

        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def dummy_contract_create_views(request):
    
    if request.user.is_superuser ==True:
        contract_form = dummy_contract_forms.DummyContractCreateForm()
        GarmentFormset = modelformset_factory(dummy_sales_contract_models.GarmentInformations, form=dummy_contract_forms.DummyContractGarmentsDetailsForm, extra=1)
        garment_formset = GarmentFormset(queryset=dummy_sales_contract_models.GarmentInformations.objects.none(), prefix="garment_formset")
        ContractDetailsFormset = modelformset_factory(dummy_sales_contract_models.DummyContractDetails, form = dummy_contract_forms.DummyContractGarmentsDetailsForm, extra=1)
        contract_details_formset = ContractDetailsFormset(queryset=dummy_sales_contract_models.DummyContractDetails.objects.none(),prefix='contract_details')

        if request.method =="POST":

            garment_formset = GarmentFormset(request.POST,prefix='garment_formset')
            contract_details_formset = ContractDetailsFormset(request.POST,prefix='contract_details')
            contract_form = dummy_contract_forms.DummyContractCreateForm(request.POST)

            if garment_formset.is_valid() and contract_form.is_valid() and contract_details_formset.is_valid():
                with transaction.atomic():
                    dummy_contract = contract_form.save(commit=False)
                    dummy_contract.create_by_user = request.user
                    dummy_contract.created_date = date.today()
                    dummy_contract.save()
                    for form in garment_formset:
                        
                    
                            gmt_info= form.save(commit=False)
                            gmt_info.dummy_contract = dummy_contract
                            gmt_info.created_date = date.today()
                            gmt_info.save()

                    for form in contract_details_formset:
                        
                            details = form.save(commit=False)
                            details.dummy_contract = dummy_contract
                            details.created_date = date.today()
                            details.save()

                    return redirect('dummy-contract-index')
            


                    

            else:
                print("garment_formset",garment_formset.errors)
                print("contract_details_formset",contract_details_formset.errors)
                print("contract_form",contract_form.errors)

        context ={
            'contract_form': contract_form,
            'garment_formset':garment_formset,
            'contract_details_formset':contract_details_formset

        }

        return render(request, 'f_nd_b_app/dummy_contract/contract_filing/create.html', context)
    else:

        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def dummy_contract_details_views(request,pk):
    if request.user.is_superuser ==True:
        dummy_contract = dummy_sales_contract_models.DummySalesContracts.objects.get(id=pk)
        dummy_contract_details = dummy_sales_contract_models.DummyContractDetails.objects.filter(dummy_contract=dummy_contract)
        garments_details = dummy_sales_contract_models.GarmentInformations.objects.filter(dummy_contract=dummy_contract)

        context={
            'dummy_contract':dummy_contract,
            'dummy_contract_details':dummy_contract_details,
            'garments_details':garments_details
        }

        return render(request,'f_nd_b_app/dummy_contract/contract_filing/details.html',context)
    else:

        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def dummy_contract_delete_views(request,pk):   
    dummy_contract = dummy_sales_contract_models.DummySalesContracts.objects.get(id=pk)
    dummy_contract.delete()
    messages.success(request,"Contract is deleted")  
    return redirect('dummy-contract-index')


@login_required
def dummy_btb_index_view(request,file_id,contract_id):
    dummy_btbs = dummy_sales_contract_models.DummyBTBs.objects.filter(file__id=file_id,dummy_contract__id=contract_id )

    file = files_models.Files.objects.get(id=file_id)
    dummy_contract = dummy_sales_contract_models.DummySalesContracts.objects.get(id=contract_id)

    dummy_btb_form = dummy_contract_forms.DummyBTBCreateForm()
    amendment_form = dummy_contract_forms.DummyBTBAmendmentForm()
    
    
    if request.method == "POST":
        amendment_form = dummy_contract_forms.DummyBTBAmendmentForm(request.POST)
        dummy_btb_form= dummy_contract_forms.DummyBTBCreateForm(request.POST)
        if dummy_btb_form.is_valid() and  amendment_form.is_valid():
            with transaction.atomic():
                dummy_btb = dummy_btb_form.save(commit=False)
                dummy_btb.file = file
                dummy_btb.dummy_contract = dummy_contract
                dummy_btb.save()

                amendment_value = amendment_form.save(commit=False)
                amendment_value.dummy_btb = dummy_btb
                amendment_value.save()
                return JsonResponse({'success': True})
            
        else:
            if not dummy_btb_form.is_valid():
                errors = dummy_btb_form.errors.as_json()
                return JsonResponse({'success': False, 'errors': errors})
            else:
                errors = amendment_form.errors.as_json()
                return JsonResponse({'success': False, 'errors': errors})




    context = {
        'dummy_btbs':dummy_btbs,
        'dummy_btb_form':dummy_btb_form,
        'amendment_form':amendment_form,
        'file_id':file_id,
        'contract_id':contract_id

    }
    return render(request,'f_nd_b_app/dummy_contract/dummy_btb/index.html',context)



   

