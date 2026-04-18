from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models

from ..forms import back_to_back_forms,f_nd_b_report_forms,file_forms,report_forms

from ..models import files_models,back_to_back_models,dummy_sales_contract_models
from accounts_app.models import f_nd_b_user_models, organization_models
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
from datetime import datetime, timedelta, date 
from merchant_app.models import budget_models,btb_opening_request_models,procurement_models,purchase_order_models,supplier_models,fabric_models, pi_upload_models
from django.db import transaction
import pandas as pd
from django.forms import modelformset_factory
from merchant_app.models import btb_opening_request_models
from django.db.models import Q
from merchant_app.forms import btb_opening_request_forms
from django.utils import timezone
@login_required
def file_load_budget(request):
    file_id = request.GET.get('file')

    file_list = files_models.FileBudgets.objects.filter(file_id=file_id)
    return render(request, 'f_nd_b_app/sale_contract/load_file_budget.html', {'file_list': file_list})



@login_required
def ajax_file_file_load(request):
    branch_id = request.GET.get('branch')
    file_list = files_models.Files.objects.filter(branch_id=branch_id)
    return render(request, 'f_nd_b_app/btb/load_file.html', {'file_list': file_list})

@login_required
def ajax_pi_load(request):
    supplier_id = request.GET.get('supplier')
    pi_list=[]
    if request.user.is_superuser==True:
        opening_request = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
        
        opening_request_ids = [obj.id for obj in opening_request if obj.file_name != 'No file' ]
        pi_list = btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier_id=supplier_id,id__in=opening_request_ids)
    #pi_list = btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier_id=supplier_id, Lcs_opening_request__isnull=True)
    else:
        try:
            user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
        except:
            pass
        opening_request = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)

        opening_request_ids = [obj.id for obj in opening_request if obj.file_name != 'No file' and obj.file_name.department == user_obj.department ]
        pi_list = btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=opening_request_ids,supplier_id=supplier_id)

    
    return render(request, 'f_nd_b_app/btb/pi_load.html', {'pi_list': pi_list})


# BTB LCS

@login_required
def btb_lc_index_view(request):
    if request.user.is_superuser == True:
        total_without_amendments_lc_value=0
        total_lc_value=0

        payment_balance=0

        btb_lc_lists = back_to_back_models.BTBLCs.objects.all().order_by('-id')
        filter_form = back_to_back_forms.BTBLCFilterForm()

        if request.method == 'POST':
            filter_form = back_to_back_forms.BTBLCFilterForm(request.POST)
            
            if filter_form.is_valid():
                files = filter_form.cleaned_data.get('file')
                file_ids= [file.id for file in files]
                btb_lc = filter_form.cleaned_data['btb_lc']
                lc_type = filter_form.cleaned_data['lc_type']
                opening_confirmation = filter_form.cleaned_data['opening_confirmation']
                start_date = filter_form.cleaned_data['start_date']
                end_date = filter_form.cleaned_data['end_date']
                supplier = filter_form.cleaned_data['supplier']
                if len(file_ids)>0:
                    btb_lc_lists = btb_lc_lists.filter(parent_file__id__in=file_ids)
                  
                if btb_lc is not None:
                    btb_lc_lists = btb_lc_lists.filter(id=btb_lc.id)
                
                
                if lc_type:
                   
                    btb_lc_lists = btb_lc_lists.filter(lc_type=lc_type)
                  
            
                if opening_confirmation:
                    if opening_confirmation == 'applied_lc':
                        btb_lc_lists = btb_lc_lists.filter(lc_no=None)
                    elif opening_confirmation == 'applied_amendment':
                        applied_amendment_lc_ids =[]
                        for item in btb_lc_lists:
                            if item.is_applied_amendment_present:
                                applied_amendment_lc_ids.append(item.id)
                     
                        btb_lc_lists = btb_lc_lists.filter(id__in=applied_amendment_lc_ids)
                    elif opening_confirmation == 'pending_applications':
                        applied_amendment_lc_ids =[]
                        for item in btb_lc_lists:
                            if item.is_applied_amendment_present:
                                applied_amendment_lc_ids.append(item.id)
                        btb_lc_lists = btb_lc_lists.filter(lc_no=None)|btb_lc_lists.filter(id__in=applied_amendment_lc_ids)


              
                
                if start_date:
                    btb_lc_lists = btb_lc_lists.filter(opening_date__gte=start_date)

                if end_date:
                    btb_lc_lists = btb_lc_lists.filter(opening_date__lte=end_date)
            
                if supplier:
                    btb_lc_lists = btb_lc_lists.filter(supplier=supplier)

                



                

                        # btb_lc_lists = btb_lc_lists.filter(lc_no=None)

                for btb_lc in btb_lc_lists:
                    total_without_amendments_lc_value+=btb_lc.value_without_amendments
                    total_lc_value+=btb_lc.lc_value['total_lc_value']

                    payment_balance+=btb_lc.lc_value['balance']


        else:
       
            page = request.GET.get('page', 1)

            paginator = Paginator(btb_lc_lists, 50)

            try:
                btb_lc_lists = paginator.page(page)
            except PageNotAnInteger:
                btb_lc_lists = paginator.page(1)
            except EmptyPage:
                btb_lc_lists = paginator.page(paginator.num_pages)

        context = {
            'btb_lc_lists': btb_lc_lists,
            'filter_form': filter_form,
            'total_without_amendments_lc_value':total_without_amendments_lc_value,

            'total_lc_value':total_lc_value,
            'payment_balance':payment_balance,

            #'lc_opened_requests': lc_opened_requests,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/index.html', context)
    


    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    ##### Dept admin #####

    if user_obj.user_type == 'dept_admin':
        total_without_amendments_lc_value=0
        total_lc_value=0

        payment_balance=0

        btb_lc_lists = back_to_back_models.BTBLCs.objects.all().order_by('-id')
        filter_form = back_to_back_forms.BTBLCFilterForm()
        if request.method == 'POST':
            filter_form = back_to_back_forms.BTBLCFilterForm(request.POST)
            
            if filter_form.is_valid():
                files = filter_form.cleaned_data.get('file')
                file_ids= [file.id for file in files]
                btb_lc = filter_form.cleaned_data['btb_lc']
                lc_type = filter_form.cleaned_data['lc_type']
                opening_confirmation = filter_form.cleaned_data['opening_confirmation']
                start_date = filter_form.cleaned_data['start_date']
                end_date = filter_form.cleaned_data['end_date']
                supplier = filter_form.cleaned_data['supplier']

                if opening_confirmation:
                    if opening_confirmation == 'applied_lc':
                        btb_lc_lists = btb_lc_lists.filter(lc_no=None)
                    elif opening_confirmation == 'applied_amendment':
                        applied_amendment_lc_ids =[]
                        for item in btb_lc_lists:
                            if item.is_applied_amendment_present:
                                applied_amendment_lc_ids.append(item.id)
                     
                        btb_lc_lists = btb_lc_lists.filter(id__in=applied_amendment_lc_ids)
                    elif opening_confirmation == 'pending_applications':
                        applied_amendment_lc_ids =[]
                        for item in btb_lc_lists:
                            if item.is_applied_amendment_present:
                                applied_amendment_lc_ids.append(item.id)
                        btb_lc_lists = btb_lc_lists.filter(lc_no=None)|btb_lc_lists.filter(id__in=applied_amendment_lc_ids)
                    elif opening_confirmation == 'all_btb_lc':
                        btb_lc_lists = btb_lc_lists


                if len(file_ids)>0:
                    btb_lc_lists = btb_lc_lists.filter(parent_file__id__in=file_ids)
                  
                if btb_lc is not None:
                    btb_lc_lists = btb_lc_lists.filter(id=btb_lc.id)
                
                
                if lc_type:
                   
                    btb_lc_lists = btb_lc_lists.filter(lc_type=lc_type)
                  
            
                


              
                
                if start_date:
                    btb_lc_lists = btb_lc_lists.filter(opening_date__gte=start_date)

                if end_date:
                    btb_lc_lists = btb_lc_lists.filter(opening_date__lte=end_date)
            
                if supplier:
                    btb_lc_lists = btb_lc_lists.filter(supplier=supplier)

                for btb_lc in btb_lc_lists:
                    total_without_amendments_lc_value+=btb_lc.value_without_amendments
                    total_lc_value+=btb_lc.lc_value['total_lc_value']

                    payment_balance+=btb_lc.lc_value['balance']

        else:
            page = request.GET.get('page', 1)
            paginator = Paginator(btb_lc_lists, 50)
            try:
                btb_lc_lists = paginator.page(page)
            except PageNotAnInteger:
                btb_lc_lists = paginator.page(1)
            except EmptyPage:
                btb_lc_lists = paginator.page(paginator.num_pages)
        context = {
            'btb_lc_lists': btb_lc_lists,
            'filter_form': filter_form,
            'total_without_amendments_lc_value':total_without_amendments_lc_value,

            'total_lc_value':total_lc_value,
            'payment_balance':payment_balance,
                

            # 'lc_opened_requests': lc_opened_requests,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/index.html', context)


    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

    
@login_required
def running_btb_lc_and_amendments(request, pi_id):
    pi = files_models.BacklogPI.objects.get(id=pi_id)
    supplier_id=pi.supplier.id
    start_date = date.today() - timedelta(days=90)  
    end_date = date.today()                        
    btb_lc_lists = back_to_back_models.BTBLCs.objects.filter(
        supplier__id=supplier_id,
        opening_date__range=[start_date, end_date]

    ).values_list('id', flat=True)

    running_lc_with_amendments = back_to_back_models.BTBLCAmendments.objects.filter(
        btb_lc__supplier__id=supplier_id,
        date__range=[start_date, end_date]
    ).values_list('btb_lc', flat=True)


    all_btb_lcs = list(set(list(btb_lc_lists)+list(running_lc_with_amendments)))
    
    btb_lc_lists=back_to_back_models.BTBLCs.objects.filter(id__in = all_btb_lcs)

    context = {

        'btb_lc_lists': btb_lc_lists,
        'pi':pi
    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/running_btb_lc.html', context)




@login_required
def btb_lc_create_view(request):
     
    if request.user.is_superuser == True:
        form = back_to_back_forms.BTBLCsForms()
        LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=0)
        lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
        if request.method == "POST":
            form = back_to_back_forms.BTBLCsForms(request.POST, request.FILES)
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST,prefix='lc_opened_request_formset',)

            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():
                        btb_lc = form.save(commit=False)
                        btb_lc.created_date = datetime.today()
                        btb_lc.create_by_user=request.user
                        btb_lc.finance_file=form.cleaned_data['parent_file']
                        btb_lc.save()
                        has_valid_entry = False
                        for form in lc_opened_request_formset:
                            # print('form',form)
                            new_pi = form.cleaned_data.get('request')
                            old_pi = form.cleaned_data.get('old_request')
                            value = form.cleaned_data.get('value')
                            new_parent_budget = form.cleaned_data.get('new_parent_budget')
                            old_parent_budget = form.cleaned_data.get('old_parent_budget')
                            new_finance_budget = form.cleaned_data.get('new_finance_budget')
                            old_finance_budget = form.cleaned_data.get('old_finance_budget')
                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue  # Skip empty form
                
                            has_valid_entry = True
                            if new_pi is not None and old_pi is not None:
                                btb_lc.delete()
                                messages.error(request, "only One PI insert!!!")
                                return redirect('btb_lc_create')
                            elif new_parent_budget is not None and old_parent_budget is not None:
                                btb_lc.delete()
                                messages.error(request, "only One parent budget insert!!!")
                                return redirect('btb_lc_create')
                            elif new_finance_budget is not None and old_finance_budget is not None:
                                btb_lc.delete()
                                messages.error(request, "only One finance budget insert!!!")
                                return redirect('btb_lc_create')
                            elif value is not None :
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_lc,
                                    value=value,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_pi.parent_order,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,

                                )
                        if not has_valid_entry:
                            btb_lc.delete()
                            messages.error(request, "Please fill up the PI form. This is required field!!!")
                            return redirect('btb_lc_create')
                    messages.success(request,"BTB LC is created successfully!!!")
                    return redirect('btb_lc_index')
                
                except IntegrityError as e:
                    messages.error(request, "This PI already exists!!!")
                    print("IntegrityError:", e)
            
            else:
                messages.error(request, "This PI already exists!!!")
                return redirect('btb_lc_index')
        else:
            form = back_to_back_forms.BTBLCsForms()
        context = {
            'form':form,
            'LC_OpenedRequestFormset':lc_opened_request_formset,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/create.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    ####### Dept Admin #######

    if user_obj.user_type == 'dept_admin':
        form = back_to_back_forms.DeptAdminBTBLCsCreateForm(user=request.user,user_obj=user_obj)
        LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=0)
        lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
        if request.method == "POST":
            form = back_to_back_forms.DeptAdminBTBLCsCreateForm(request.POST, user_obj=user_obj, user=request.user)
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST,prefix='lc_opened_request_formset',)

            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():
                        btb_lc = form.save(commit=False)
                        btb_lc.created_date = datetime.today()
                        btb_lc.create_by_user = request.user
                        btb_lc.finance_file=form.cleaned_data['parent_file']
                        btb_lc.save()
                        has_valid_entry = False
                        for form in lc_opened_request_formset:
                            # print('form',form)
                            new_pi = form.cleaned_data.get('request')
                            old_pi = form.cleaned_data.get('old_request')
                            value = form.cleaned_data.get('value')
                            new_parent_budget = form.cleaned_data.get('new_parent_budget')
                            old_parent_budget = form.cleaned_data.get('old_parent_budget')
                            new_finance_budget = form.cleaned_data.get('new_finance_budget')
                            old_finance_budget = form.cleaned_data.get('old_finance_budget')
                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue  # Skip empty form
                
                            has_valid_entry = True
                            if new_pi is not None and old_pi is not None:
                                btb_lc.delete()
                                messages.error(request, "only One PI insert!!!")
                                return redirect('btb_lc_create')
                            elif new_parent_budget is not None and old_parent_budget is not None:
                                btb_lc.delete()
                                messages.error(request, "only One parent budget insert!!!")
                                return redirect('btb_lc_create')
                            elif new_finance_budget is not None and old_finance_budget is not None:
                                btb_lc.delete()
                                messages.error(request, "only One finance budget insert!!!")
                                return redirect('btb_lc_create')
                            elif value is not None :
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_lc,
                                    value=value,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_pi.parent_order,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,

                                )
                        if not has_valid_entry:
                            btb_lc.delete()
                            messages.error(request, "No valid data found in formset. BTB LC was not created.")
                            return redirect('btb_lc_create')
                        messages.success(request, "BTB LC Created Successfully!!!")
                        return redirect("btb_lc_index")
                except IntegrityError as e:
                    messages.error(request, "This PI already exists!!!")
                    print("IntegrityError:", e)
            else:
                print(form.errors)
            
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    




@login_required
def forward_btb_lc_create_view(request,btb_opening_pis):
    if request.user.is_superuser == True:
        if not btb_opening_pis:
            messages.error(request, "No PI selected.")
            return redirect('btb_lc_index')
        btb_opening_pi_list = [int(id_str) for id_str in btb_opening_pis.split(',') if id_str.isdigit()]
        form = back_to_back_forms.BTBLCsForms()
        supplier_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pi_list).values_list('supplier', flat=True).distinct()
        file_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pi_list).values_list('parent_file', flat=True).distinct()
        parent_ids=files_models.BacklogPI.objects.filter(id__in=btb_opening_pi_list).values_list('file', flat=True).distinct()

        if supplier_ids:
            supplier_id = supplier_ids[0]
            form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id=supplier_ids[0])
            form.fields['supplier'].queryset = supplier_models.Suppliers.objects.filter(id=supplier_id)
        if file_ids:
            form.fields['finance_file'].initial=files_models.Files.objects.filter(id__in=list(file_ids))
            form.fields['finance_file'].queryset=files_models.Files.objects.filter(id__in=list(file_ids))
        if parent_ids:
            form.fields['parent_file'].initial=files_models.Files.objects.get(id=parent_ids[0])
            form.fields['parent_file'].queryset=files_models.Files.objects.filter(id=parent_ids[0])
            try:
                form.fields['file_sales_contract'].initial=files_models.FilesSalesContracts.objects.get(file__id=parent_ids[0])
            except:
                messages.warning(request,"Please add sales contract to this file.")
                return redirect("backlog_pi_index")

        LCOpenedRequestFormset = modelformset_factory(
            back_to_back_models.LCOpenedRequests,
            form=back_to_back_forms.LCOpenedRequestFormsetForm,
            extra=len(btb_opening_pi_list)
        )
        lc_opened_request_formset = LCOpenedRequestFormset(
            queryset=back_to_back_models.LCOpenedRequests.objects.none(),
            prefix='lc_opened_request_formset'
        )
        for form_item, pi_id in zip(lc_opened_request_formset.forms, btb_opening_pi_list):
            try:
                pi_obj = files_models.BacklogPI.objects.select_related('order_no').get(id=pi_id)
                form_item.fields['old_request'].queryset = files_models.BacklogPI.objects.filter(id=pi_id)
                form_item.fields['old_request'].initial = pi_obj
                form_item.fields['value'].initial = round(pi_obj.pi_value,2)
                form_item.fields['value'].widget.attrs['readonly'] = True
                form_item.fields['old_finance_budget'].initial = pi_obj.order_no
                form_item.fields['old_finance_budget'].queryset = files_models.BacklogBudgets.objects.filter(id=pi_obj.order_no.id)
            except files_models.BacklogPI.DoesNotExist:
                messages.error(request, f"PI ID {pi_id} not found.")
                return redirect('btb_lc_create')
        if request.method == "POST":
            form = back_to_back_forms.BTBLCsForms(request.POST, request.FILES)
            lc_opened_request_formset = LCOpenedRequestFormset(request.POST, prefix='lc_opened_request_formset')

            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():
                        btb_lc = form.save(commit=False)
                        btb_lc.created_date = datetime.today()
                        btb_lc.create_by_user = request.user
                        btb_lc.finance_file = form.cleaned_data['parent_file']
                        btb_lc.file_sales_contract = files_models.FilesSalesContracts.objects.get(file__id=parent_ids[0])
                        btb_lc.save()
                        has_valid_entry = False

                        for form_item in lc_opened_request_formset:
                            cleaned = form_item.cleaned_data
                            new_pi = cleaned.get('request')
                            old_pi = cleaned.get('old_request')
                            value = cleaned.get('value')
                            new_parent_budget = cleaned.get('new_parent_budget')
                            old_parent_budget = cleaned.get('old_parent_budget')
                            new_finance_budget = cleaned.get('new_finance_budget')
                            old_finance_budget = cleaned.get('old_finance_budget')

                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue  # Skip empty forms

                            # Check if both new and old fields are set
                            if new_pi and old_pi:
                                btb_lc.delete()
                                messages.error(request, "Only one PI type (new or old) allowed per row.")
                                return redirect('forward_btb_lc_create', btb_opening_pis)
                            if new_parent_budget and old_parent_budget:
                                btb_lc.delete()
                                messages.error(request, "Only one parent budget type allowed.")
                                return redirect('forward_btb_lc_create', btb_opening_pis)
                            if new_finance_budget and old_finance_budget:
                                btb_lc.delete()
                                messages.error(request, "Only one finance budget type allowed.")
                                return redirect('forward_btb_lc_create', btb_opening_pis)

                            if value is not None:
                                has_valid_entry = True
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_lc,
                                    value=value,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_pi.parent_order if old_pi else None,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,
                                )

                        if not has_valid_entry:
                            btb_lc.delete()
                            messages.error(request, "No valid entries in formset.")
                            return redirect('forward_btb_lc_create', btb_opening_pis)

                        messages.success(request, "BTB LC created successfully.")
                        return redirect('btb_lc_index')

                except IntegrityError as e:
                    messages.error(request, "This PI already exists or a database error occurred.")
                    print("IntegrityError:", e)
            else:
                messages.error(request, "Form validation failed.{} {}".format(form.errors, lc_opened_request_formset.errors))
                return redirect('forward_btb_lc_create', btb_opening_pis)

        # Render on GET
        context = {
            'form': form,
            'LC_OpenedRequestFormset': lc_opened_request_formset,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/forward_create.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    ####### Dept Admin #######

    if user_obj.user_type == 'dept_admin':
        if not btb_opening_pis:
            messages.error(request, "No PI selected.")
            return redirect('btb_lc_index')

        btb_opening_pi_list = [int(id_str) for id_str in btb_opening_pis.split(',') if id_str.isdigit()]
        LCOpenedRequestFormset = modelformset_factory(
            back_to_back_models.LCOpenedRequests,
            form=back_to_back_forms.LCOpenedRequestFormsetForm,
            extra=len(btb_opening_pi_list)
        )
        lc_opened_request_formset = LCOpenedRequestFormset(
            queryset=back_to_back_models.LCOpenedRequests.objects.none(),
            prefix='lc_opened_request_formset'
        )
        form = back_to_back_forms.DeptAdminBTBLCsCreateForm(user=request.user, user_obj=user_obj)

        # Set initial supplier
        supplier_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pi_list).values_list('supplier', flat=True).distinct()
        # Set initial finance file if only one
        file_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pi_list).values_list('parent_file', flat=True).distinct()
        parent_ids=files_models.BacklogPI.objects.filter(id__in=btb_opening_pi_list).values_list('file', flat=True).distinct()
        if supplier_ids:
            supplier_id = supplier_ids[0]
            form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id=supplier_ids[0])
            form.fields['supplier'].queryset = supplier_models.Suppliers.objects.filter(id=supplier_id)
        if file_ids:
            form.fields['finance_file'].initial=files_models.Files.objects.filter(id__in=list(file_ids))
            form.fields['finance_file'].queryset=files_models.Files.objects.filter(id__in=list(file_ids))
        if parent_ids:
            form.fields['parent_file'].initial=files_models.Files.objects.get(id=parent_ids[0])
            form.fields['parent_file'].queryset=files_models.Files.objects.filter(id=parent_ids[0])
            try:
                form.fields['file_sales_contract'].initial=files_models.FilesSalesContracts.objects.get(file__id=parent_ids[0])
            except:
                messages.warning(request,"Please add sales contract to this file.")
                return redirect("backlog_pi_index")
            
        # Build empty formset
        lc_opened_request_formset = LCOpenedRequestFormset(
            queryset=back_to_back_models.LCOpenedRequests.objects.none(),
            prefix='lc_opened_request_formset'
        )

        # Prepopulate fields per PI
        for form_item, pi_id in zip(lc_opened_request_formset.forms, btb_opening_pi_list):
            try:
                pi_obj = files_models.BacklogPI.objects.select_related('order_no').get(id=pi_id)
                form_item.fields['old_request'].queryset = files_models.BacklogPI.objects.filter(id=pi_id)
                form_item.fields['old_request'].initial = pi_obj
                form_item.fields['value'].initial =  round(pi_obj.pi_value,2)
                form_item.fields['value'].widget.attrs['readonly'] = True
                form_item.fields['old_finance_budget'].initial = pi_obj.order_no
                form_item.fields['old_finance_budget'].queryset = files_models.BacklogBudgets.objects.filter(id=pi_obj.order_no.id)
            except files_models.BacklogPI.DoesNotExist:
                messages.error(request, f"PI ID {pi_id} not found.")
                return redirect('btb_lc_create')

        # Handle POST submission
        if request.method == "POST":
            form = back_to_back_forms.DeptAdminBTBLCsCreateForm(request.POST, request.FILES, user=request.user, user_obj=user_obj)
            supplier_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pi_list).values_list('supplier', flat=True).distinct()
            file_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pi_list).values_list('parent_file', flat=True).distinct()
            parent_ids=files_models.BacklogPI.objects.filter(id__in=btb_opening_pi_list).values_list('file', flat=True).distinct()
            if supplier_ids:
                supplier_id = supplier_ids[0]
                form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id=supplier_ids[0])
                form.fields['supplier'].queryset = supplier_models.Suppliers.objects.filter(id=supplier_id)
            if file_ids:
                form.fields['finance_file'].initial=files_models.Files.objects.filter(id__in=list(file_ids))
                form.fields['finance_file'].queryset=files_models.Files.objects.filter(id__in=list(file_ids))
            if parent_ids:
                form.fields['parent_file'].initial=files_models.Files.objects.get(id=parent_ids[0])
                form.fields['parent_file'].queryset=files_models.Files.objects.filter(id=parent_ids[0])
                try:
                    form.fields['file_sales_contract'].initial=files_models.FilesSalesContracts.objects.get(file__id=parent_ids[0])
                except:
                    messages.warning(request,"Please add sales contract to this file.")
                    return redirect("backlog_pi_index")

            lc_opened_request_formset = LCOpenedRequestFormset(request.POST, prefix='lc_opened_request_formset')

            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():
                        btb_lc = form.save(commit=False)
                        btb_lc.created_date = datetime.today()
                        btb_lc.create_by_user = request.user
                        btb_lc.finance_file = form.cleaned_data['parent_file']
                        btb_lc.file_sales_contract = files_models.FilesSalesContracts.objects.get(file__id=parent_ids[0])
                        btb_lc.save()

                        has_valid_entry = False
                        for form_item in lc_opened_request_formset:
                            cleaned = form_item.cleaned_data
                            new_pi = cleaned.get('request')
                            old_pi = cleaned.get('old_request')
                            value = cleaned.get('value')
                            new_parent_budget = cleaned.get('new_parent_budget')
                            old_parent_budget = cleaned.get('old_parent_budget')
                            new_finance_budget = cleaned.get('new_finance_budget')
                            old_finance_budget = cleaned.get('old_finance_budget')

                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue

                            if new_pi and old_pi:
                                btb_lc.delete()
                                messages.error(request, "Only one PI type (new or old) allowed per row.")
                                return redirect('forward_btb_lc_create', btb_opening_pis)
                            if new_parent_budget and old_parent_budget:
                                btb_lc.delete()
                                messages.error(request, "Only one parent budget type allowed.")
                                return redirect('forward_btb_lc_create', btb_opening_pis)
                            if new_finance_budget and old_finance_budget:
                                btb_lc.delete()
                                messages.error(request, "Only one finance budget type allowed.")
                                return redirect('forward_btb_lc_create', btb_opening_pis)

                            if value is not None:
                                has_valid_entry = True
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_lc,
                                    value=value,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_pi.parent_order if old_pi else None,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,
                                )

                        if not has_valid_entry:
                            btb_lc.delete()
                            messages.error(request, "No valid data found in formset. BTB LC was not created.")
                            return redirect('forward_btb_lc_create', btb_opening_pis)

                        messages.success(request, "BTB LC Created Successfully!")
                        return redirect("btb_lc_index")

                except IntegrityError as e:
                    messages.error(request, "This PI already exists!")
                    print("IntegrityError:", e)

            else:
                messages.error(request, "Form validation failed.{} {}".format(form.errors, lc_opened_request_formset.errors))
                return redirect('forward_btb_lc_create', btb_opening_pis)

            # Render on GET
        context = {
            'form': form,
            'LC_OpenedRequestFormset': lc_opened_request_formset,
            'user_obj': user_obj if not request.user.is_superuser else None
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/forward_create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    







@login_required
def btb_lc_update_view(request, pk):
    if request.user.is_superuser == True:
        btb_lc = back_to_back_models.BTBLCs.objects.get(id=pk)
        form = back_to_back_forms.BTBLCUpdateForms(instance = btb_lc)
        form.fields['finance_file'].initial = files_models.Files.objects.filter(id=btb_lc.finance_file.id)
        try:
            supplier_id=btb_lc.supplier.id
        except:
            supplier_id=174
        parent_file_id = btb_lc.parent_file.id
        finance_file_id = btb_lc.finance_file.id
        LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=5)
        lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
        parent_budget_queryset=files_models.FileBudgets.objects.all()
        finance_budget_queryset=files_models.FileBudgets.objects.all()
        old_parent_order_queryset=files_models.BacklogBudgets.objects.all()
        old_finance_order_queryset=files_models.BacklogBudgets.objects.filter(file__id=parent_file_id)
        pi_requests=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=supplier_id,Lcs_opening_request__isnull=True)
        parent_file_pi_list=[]
        for pi_request in pi_requests:
            if pi_request.file_name != 'No file':
                # if pi_request.file_name.id == int(parent_file_id):
                    parent_file_pi_list.append(pi_request.id)
        pi_request_obj=btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=parent_file_pi_list)
        old_pi_obj=files_models.BacklogPI.objects.filter(supplier__id=supplier_id,btb_lc_file_old_pi__isnull=True,management_status="Approved")

        for lc_opened_form in lc_opened_request_formset:
            lc_opened_form.fields['new_parent_budget'].queryset = parent_budget_queryset
            lc_opened_form.fields['new_finance_budget'].queryset = finance_budget_queryset
            lc_opened_form.fields['request'].queryset=pi_request_obj
            lc_opened_form.fields['old_request'].queryset=old_pi_obj
            lc_opened_form.fields['old_parent_budget'].queryset=old_parent_order_queryset
            lc_opened_form.fields['old_finance_budget'].queryset=old_finance_order_queryset
        if request.method == "POST":
            form = back_to_back_forms.BTBLCUpdateForms(request.POST, request.FILES, instance=btb_lc)
            form.fields['finance_file'].initial = files_models.Files.objects.filter(id=btb_lc.finance_file.id)
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST,prefix='lc_opened_request_formset',)
            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():
                        btb_lc = form.save(commit=False)
                        btb_lc.created_date = datetime.today()
                        btb_lc.create_by_user = request.user
                        btb_lc.save()      
                        has_valid_entry = False
                        for form in lc_opened_request_formset:
                            new_pi = form.cleaned_data.get('request')
                            old_pi = form.cleaned_data.get('old_request')
                            value = form.cleaned_data.get('value')
                            new_parent_budget = form.cleaned_data.get('new_parent_budget')
                            old_parent_budget = form.cleaned_data.get('old_parent_budget')
                            new_finance_budget = form.cleaned_data.get('new_finance_budget')
                            old_finance_budget = form.cleaned_data.get('old_finance_budget')
                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue  # Skip empty form
                
                            has_valid_entry = True
                            if new_pi is not None and old_pi is not None:
                                messages.error(request, "only One PI insert!!!")
                                return redirect('btb_lc_update', btb_lc.id)
                            elif new_parent_budget is not None and old_parent_budget is not None:
                                messages.error(request, "only One parent budget insert!!!")
                                return redirect('btb_lc_update', btb_lc.id)
                            elif new_finance_budget is not None and old_finance_budget is not None:
                                messages.error(request, "only One finance budget insert!!!")
                                return redirect('btb_lc_update', btb_lc.id)
                            elif value is not None :
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_lc,
                                    value=value,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_parent_budget,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,

                                )
                        if not has_valid_entry:
                            messages.success(request, "BTB LC Updated Successfully!!!")
                            return redirect('btb_lc_amendments_details', btb_lc.id)               
                        messages.success(request, "BTB LC Updated Successfully!!!")
                        return redirect('btb_lc_amendments_details', btb_lc.id)
                except IntegrityError as e:
                    messages.error(request, f'Error in updating BTB LC. Error: {e}')
                    print("IntegrityError: ", e)
            else:
                print(form.errors)
        context = {
            'form': form,
            'LC_OpenedRequestFormset':lc_opened_request_formset,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/update.html', context)
    

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    # Dept admin

    if user_obj.user_type == "dept_admin":
        btb_lc = back_to_back_models.BTBLCs.objects.get(id=pk)
        form = back_to_back_forms.DeptAdminBTBLCUpdateForm(instance=btb_lc, user_obj = user_obj)
        form.fields['finance_file'].initial = files_models.Files.objects.filter(id=btb_lc.finance_file.id)
        
        try:
            supplier_id=btb_lc.supplier.id
        except:
            supplier_id=174
        parent_file_id = btb_lc.parent_file.id
        finance_file_id = btb_lc.finance_file.id
        LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=5)
        lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
        parent_budget_queryset=files_models.FileBudgets.objects.all()
        finance_budget_queryset=files_models.FileBudgets.objects.all()
        old_parent_order_queryset=files_models.BacklogBudgets.objects.all()
        # old_finance_order_queryset=files_models.BacklogBudgets.objects.all()
        old_finance_order_queryset=files_models.BacklogBudgets.objects.filter(file__id=parent_file_id)
        pi_requests=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=supplier_id,Lcs_opening_request__isnull=True)
        parent_file_pi_list=[]
        for pi_request in pi_requests:
            if pi_request.file_name != 'No file':
                # if pi_request.file_name.id == int(parent_file_id):
                    parent_file_pi_list.append(pi_request.id)
        pi_request_obj=btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=parent_file_pi_list)
        old_pi_obj=files_models.BacklogPI.objects.filter(supplier__id=supplier_id,btb_lc_file_old_pi__isnull=True,management_status="Approved")

        for lc_opened_form in lc_opened_request_formset:
            lc_opened_form.fields['new_parent_budget'].queryset = parent_budget_queryset
            lc_opened_form.fields['new_finance_budget'].queryset = finance_budget_queryset
            lc_opened_form.fields['request'].queryset=pi_request_obj
            lc_opened_form.fields['old_request'].queryset=old_pi_obj
            lc_opened_form.fields['old_parent_budget'].queryset=old_parent_order_queryset
            lc_opened_form.fields['old_finance_budget'].queryset=old_finance_order_queryset
        if request.method == "POST":
            form = back_to_back_forms.DeptAdminBTBLCUpdateForm(request.POST, request.FILES, instance=btb_lc, user_obj = user_obj)
            form.fields['finance_file'].initial = files_models.Files.objects.filter(id=btb_lc.finance_file.id)
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST,prefix='lc_opened_request_formset',)
            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():
                        btb_lc = form.save(commit=False)
                        btb_lc.created_date = datetime.today()
                        btb_lc.create_by_user = request.user
                        btb_lc.save()      
                        has_valid_entry = False
                        for form in lc_opened_request_formset:
                            new_pi = form.cleaned_data.get('request')
                            old_pi = form.cleaned_data.get('old_request')
                            value = form.cleaned_data.get('value')
                            new_parent_budget = form.cleaned_data.get('new_parent_budget')
                            old_parent_budget = form.cleaned_data.get('old_parent_budget')
                            new_finance_budget = form.cleaned_data.get('new_finance_budget')
                            old_finance_budget = form.cleaned_data.get('old_finance_budget')
                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue  # Skip empty form
                
                            has_valid_entry = True
                            if new_pi is not None and old_pi is not None:
                                messages.error(request, "only One PI insert!!!")
                                return redirect('btb_lc_update', btb_lc.id)
                            elif new_parent_budget is not None and old_parent_budget is not None:
                                messages.error(request, "only One parent budget insert!!!")
                                return redirect('btb_lc_update', btb_lc.id)
                            elif new_finance_budget is not None and old_finance_budget is not None:
                                messages.error(request, "only One finance budget insert!!!")
                                return redirect('btb_lc_update', btb_lc.id)
                            elif value is not None :
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_lc,
                                    value=value,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_parent_budget,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,

                                )
                        if not has_valid_entry:
                            messages.success(request, "BTB LC Updated Successfully!!!")
                            return redirect('btb_lc_amendments_details', btb_lc.id)               
                        messages.success(request, "BTB LC Updated Successfully!!!")
                        return redirect('btb_lc_amendments_details', btb_lc.id)
                except IntegrityError as e:
                    messages.error(request, f'Error in updating BTB LC. Error: {e}')
                    print("IntegrityError: ", e)
            else:
                print(form.errors)
        context={
            'form': form,
            'user_obj': user_obj,
            'LC_OpenedRequestFormset':lc_opened_request_formset,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def btb_amendments_update_view(request, pk):
    if request.user.is_superuser == True:
        btb_amendments = back_to_back_models.BTBLCAmendments.objects.get(id=pk)
        form = back_to_back_forms.BTBAmendmentsUpdateForms(instance=btb_amendments)
        supplier_id=btb_amendments.btb_lc.supplier.id
        parent_file_id = btb_amendments.btb_lc.parent_file.id
        finance_file_id = btb_amendments.btb_lc.finance_file.id
        LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=5)
        lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
        parent_budget_queryset=files_models.FileBudgets.objects.all()
        finance_budget_queryset=files_models.FileBudgets.objects.all()
        old_parent_order_queryset=files_models.BacklogBudgets.objects.all()
        old_finance_order_queryset=files_models.BacklogBudgets.objects.all()
        pi_requests=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=supplier_id,Lcs_opening_request__isnull=True)
        parent_file_pi_list=[]
        for pi_request in pi_requests:
            if pi_request.file_name != 'No file':
                # if pi_request.file_name.id == int(parent_file_id):
                    parent_file_pi_list.append(pi_request.id)
        pi_request_obj=btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=parent_file_pi_list)
        old_pi_obj=files_models.BacklogPI.objects.filter(supplier__id=supplier_id,btb_lc_file_old_pi__isnull=True,management_status="Approved")
        form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id=btb_amendments.btb_lc.supplier.id)

        for lc_opened_form in lc_opened_request_formset:
            lc_opened_form.fields['new_parent_budget'].queryset = parent_budget_queryset
            lc_opened_form.fields['new_finance_budget'].queryset = finance_budget_queryset
            lc_opened_form.fields['request'].queryset=pi_request_obj
            lc_opened_form.fields['old_request'].queryset=old_pi_obj
            lc_opened_form.fields['old_parent_budget'].queryset=old_parent_order_queryset
            lc_opened_form.fields['old_finance_budget'].queryset=old_finance_order_queryset
        if request.method == "POST":
            form = back_to_back_forms.BTBAmendmentsUpdateForms(request.POST, request.FILES, instance=btb_amendments)
            form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id=btb_amendments.btb_lc.supplier.id)
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST,prefix='lc_opened_request_formset',)
            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():
                        btb_amendments_obj = form.save(commit=False)
                        btb_amendments_obj.created_date = datetime.today()
                        btb_amendments_obj.create_by_user = request.user
                        btb_amendments_obj.btb_lc=btb_amendments.btb_lc
                        btb_amendments_obj.save()
                        has_valid_entry = False
                        for form in lc_opened_request_formset:
                            new_pi = form.cleaned_data.get('request')
                            old_pi = form.cleaned_data.get('old_request')
                            value = form.cleaned_data.get('value')
                            new_parent_budget = form.cleaned_data.get('new_parent_budget')
                            old_parent_budget = form.cleaned_data.get('old_parent_budget')
                            new_finance_budget = form.cleaned_data.get('new_finance_budget')
                            old_finance_budget = form.cleaned_data.get('old_finance_budget')
                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue  # Skip empty form
                
                            has_valid_entry = True
                            if new_pi is not None and old_pi is not None:
                                messages.error(request, "only One PI insert!!!")
                                return redirect('btb_amendments_update', pk)
                            elif new_parent_budget is not None and old_parent_budget is not None:
                                messages.error(request, "only One parent budget insert!!!")
                                return redirect('btb_amendments_update', pk)
                            elif new_finance_budget is not None and old_finance_budget is not None:
                                messages.error(request, "only One finance budget insert!!!")
                                return redirect('btb_amendments_update', pk)
                            elif value is not None :
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_amendments.btb_lc,
                                    value=value,
                                    btb_ammendment=btb_amendments,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_parent_budget,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,

                                )
                        if not has_valid_entry:
                            messages.success(request, 'BTB Amendments Updated Successfully!!!')
                            return redirect('btb_lc_amendments_details', btb_amendments.btb_lc.id)
                        messages.success(request, 'BTB Amendments Updated Successfully!!!')
                        return redirect('btb_lc_amendments_details', btb_amendments.btb_lc.id)
                except IntegrityError as e:
                    messages.error(request, f'Error in updating BTB Amendments. Error {e}')
                    print("IntegrityError: ", e)
            else:
                print(form.errors)
        context = {
            'form': form,
            'LC_OpenedRequestFormset':lc_opened_request_formset,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_ammendments/update.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        btb_amendments = back_to_back_models.BTBLCAmendments.objects.get(id=pk)
        form = back_to_back_forms.BTBAmendmentsUpdateForms(instance=btb_amendments)
        supplier_id=btb_amendments.btb_lc.supplier.id
        parent_file_id = btb_amendments.btb_lc.parent_file.id
        finance_file_id = btb_amendments.btb_lc.finance_file.id
        LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=5)
        lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
        parent_budget_queryset=files_models.FileBudgets.objects.all()
        finance_budget_queryset=files_models.FileBudgets.objects.all()
        old_parent_order_queryset=files_models.BacklogBudgets.objects.all()
        old_finance_order_queryset=files_models.BacklogBudgets.objects.all()
        pi_requests=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=supplier_id,Lcs_opening_request__isnull=True)
        parent_file_pi_list=[]
        for pi_request in pi_requests:
            if pi_request.file_name != 'No file':
                # if pi_request.file_name.id == int(parent_file_id):
                    parent_file_pi_list.append(pi_request.id)
        pi_request_obj=btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=parent_file_pi_list)
        old_pi_obj=files_models.BacklogPI.objects.filter(supplier__id=supplier_id,btb_lc_file_old_pi__isnull=True,management_status="Approved")
        form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id=btb_amendments.btb_lc.supplier.id)

        for lc_opened_form in lc_opened_request_formset:
            lc_opened_form.fields['new_parent_budget'].queryset = parent_budget_queryset
            lc_opened_form.fields['new_finance_budget'].queryset = finance_budget_queryset
            lc_opened_form.fields['request'].queryset=pi_request_obj
            lc_opened_form.fields['old_request'].queryset=old_pi_obj
            lc_opened_form.fields['old_parent_budget'].queryset=old_parent_order_queryset
            lc_opened_form.fields['old_finance_budget'].queryset=old_finance_order_queryset
        if request.method == "POST":
            form = back_to_back_forms.BTBAmendmentsUpdateForms(request.POST, request.FILES, instance=btb_amendments)
            form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id=btb_amendments.btb_lc.supplier.id)
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST,prefix='lc_opened_request_formset',)
            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():
                        btb_amendments_obj = form.save(commit=False)
                        btb_amendments_obj.created_date = datetime.today()
                        btb_amendments_obj.create_by_user = request.user
                        btb_amendments_obj.btb_lc=btb_amendments.btb_lc
                        btb_amendments_obj.save()
                        has_valid_entry = False
                        for form in lc_opened_request_formset:
                            new_pi = form.cleaned_data.get('request')
                            old_pi = form.cleaned_data.get('old_request')
                            value = form.cleaned_data.get('value')
                            new_parent_budget = form.cleaned_data.get('new_parent_budget')
                            old_parent_budget = form.cleaned_data.get('old_parent_budget')
                            new_finance_budget = form.cleaned_data.get('new_finance_budget')
                            old_finance_budget = form.cleaned_data.get('old_finance_budget')
                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue  # Skip empty form
                
                            has_valid_entry = True
                            if new_pi is not None and old_pi is not None:
                                messages.error(request, "only One PI insert!!!")
                                return redirect('btb_amendments_update', pk)
                            elif new_parent_budget is not None and old_parent_budget is not None:
                                messages.error(request, "only One parent budget insert!!!")
                                return redirect('btb_amendments_update', pk)
                            elif new_finance_budget is not None and old_finance_budget is not None:
                                messages.error(request, "only One finance budget insert!!!")
                                return redirect('btb_amendments_update', pk)
                            elif value is not None :
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_amendments_obj.btb_lc,
                                    value=value,
                                    btb_ammendment=btb_amendments,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_parent_budget,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,

                                )
                        if not has_valid_entry:
                            messages.success(request, 'BTB Amendments Updated Successfully!!!')
                            return redirect('btb_lc_amendments_details', btb_amendments.btb_lc.id)
                        messages.success(request, 'BTB Amendments Updated Successfully!!!')
                        return redirect('btb_lc_amendments_details', btb_amendments.btb_lc.id)
                except IntegrityError as e:
                    messages.error(request, f'Error in updating BTB Amendments. Error {e}')
                    print("IntegrityError: ", e)
            else:
                print(form.errors)
        context = {
            'form': form,
            'user_obj': user_obj,
            'LC_OpenedRequestFormset':lc_opened_request_formset,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_ammendments/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def btb_lc_amendments_details(request, pk):
    if request.user.is_superuser == True:
        btb_lc = back_to_back_models.BTBLCs.objects.get(id=pk)
        amendments = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=pk)

        lc_openRequest_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc,btb_ammendment = None)

        cumulative_total = [amendment.value is not None for amendment in amendments if amendment.value]
        total_lc_value = btb_lc.value_without_amendments + sum(cumulative_total)



        amendments_pi_obj = []
        btb_amendments_obj = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=pk)
        for amendment_obj in btb_amendments_obj:
            opening_request_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_ammendment=amendment_obj)

            amendments_pi_obj.append({
                'amendment': amendment_obj,
                'opening_request': opening_request_obj
            })

        context = {
                'btb_lc': btb_lc,
                'amendments': amendments,
                'cumulative_total': cumulative_total,
                'total_lc_value': total_lc_value,
                'lc_openRequest_obj': lc_openRequest_obj,
                'amendments_pi_obj': amendments_pi_obj,
                'rqst':request
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/details.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    ####### Dept Admin #######

    if user_obj.user_type == 'dept_admin':
        btb_lc = back_to_back_models.BTBLCs.objects.get(id=pk)
        print("btb", btb_lc.btb_document)
        amendments = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=pk)

        lc_openRequest_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc,btb_ammendment = None)

        cumulative_total = [amendment.value is not None for amendment in amendments if amendment.value]
        total_lc_value = btb_lc.value + sum(cumulative_total)


        amendments_pi_obj = []
        btb_amendments_obj = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=pk)
        for amendment_obj in btb_amendments_obj:
            opening_request_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_ammendment=amendment_obj)

            amendments_pi_obj.append({
                'amendment': amendment_obj,
                'opening_request': opening_request_obj
            })

        context = {
                'btb_lc': btb_lc,
                'amendments': amendments,
                'cumulative_total': cumulative_total,
                'total_lc_value': total_lc_value,
                'lc_openRequest_obj': lc_openRequest_obj,
                'amendments_pi_obj': amendments_pi_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/details.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
@login_required
def btb_lc_amendments_report_details(request, pk):
    if request.user.is_superuser == True:
        btb_lc = back_to_back_models.BTBLCs.objects.get(id=pk)
        amendments = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=pk)

        lc_openRequest_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc,btb_ammendment = None)

        cumulative_total = [amendment.value is not None for amendment in amendments if amendment.value]
        total_lc_value = btb_lc.value + sum(cumulative_total)



        amendments_pi_obj = []
        btb_amendments_obj = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=pk)
        for amendment_obj in btb_amendments_obj:
            opening_request_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_ammendment=amendment_obj)

            amendments_pi_obj.append({
                'amendment': amendment_obj,
                'opening_request': opening_request_obj
            })

        context = {
                'btb_lc': btb_lc,
                'amendments': amendments,
                'cumulative_total': cumulative_total,
                'total_lc_value': total_lc_value,
                'lc_openRequest_obj': lc_openRequest_obj,
                'amendments_pi_obj': amendments_pi_obj,
                'rqst':request
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/report_details.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    ####### Dept Admin #######

    if user_obj.user_type == 'dept_admin':
        btb_lc = back_to_back_models.BTBLCs.objects.get(id=pk)
        print("btb", btb_lc.btb_document)
        amendments = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=pk)

        lc_openRequest_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc,btb_ammendment = None)

        cumulative_total = [amendment.value is not None for amendment in amendments if amendment.value]
        total_lc_value = btb_lc.value + sum(cumulative_total)


        amendments_pi_obj = []
        btb_amendments_obj = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=pk)
        for amendment_obj in btb_amendments_obj:
            opening_request_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_ammendment=amendment_obj)

            amendments_pi_obj.append({
                'amendment': amendment_obj,
                'opening_request': opening_request_obj
            })

        context = {
                'btb_lc': btb_lc,
                'amendments': amendments,
                'cumulative_total': cumulative_total,
                'total_lc_value': total_lc_value,
                'lc_openRequest_obj': lc_openRequest_obj,
                'amendments_pi_obj': amendments_pi_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/report_details.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def btb_lc_delete(request, pk):
   
    try:
        btb_lc = get_object_or_404(back_to_back_models.BTBLCs, id=pk)
        btb_lc.delete()

        messages.success(request, "BTB LCs Deleted Successfully !!!")
        return redirect('btb_lc_index')
    except Exception as e:
        messages.error(request, "Delete is not Possible.")
        return redirect('btb_lc_index')

@login_required
def btb_amendment_delete(request, pk,id):
    # if request.user.is_superuser == True:
        try:
            amendment = get_object_or_404(back_to_back_models.BTBLCAmendments, id=pk)
            amendment.delete()

            messages.success(request, "Amendment Deleted Successfully !!!")
            return redirect('btb_lc_amendments_details', id)
        except Exception as e:
            messages.error(request, "Delete is not Possible.Error: {}".format(e))
            return redirect('btb_lc_amendments_details', id)


@login_required #user is handled from the form
def btb_lc_pi_add_views(request,pk):
    
    btb_lc = back_to_back_models.BTBLCs.objects.get(id=pk)
    
    form = back_to_back_forms.BTBLCPIAddForms(user=request.user,btb_lc=btb_lc)
    if request.method == "POST":
        form = back_to_back_forms.BTBLCPIAddForms(request.POST,user=request.user,btb_lc=btb_lc)
        
        if form.is_valid():
            pi_req = form.cleaned_data['pi']
            try:
                back_to_back_models.LCOpenedRequests.objects.create(request=pi_req,btb_lc=btb_lc)
            except Exception as e:
                messages.error(request,"Data is not saved. Error {}".format(e))

            return redirect('btb_lc_amendments_details',btb_lc.id)
        
    context = {
        'form': form,
        'btb_lc':btb_lc
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_lc/btb_lc_pi_add.html', context)


@login_required #user is handled from the form
def btb_lc_amendment_pi_add_views(request,pk):
    
    btb_lc = back_to_back_models.BTBLCs.objects.get(id=pk)
    form = back_to_back_forms.BTBLCAmendmentPIAddForms(user=request.user,btb_lc=btb_lc)
    form.fields['amendment'].queryset = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=btb_lc)
    if request.method == "POST":
        form = back_to_back_forms.BTBLCAmendmentPIAddForms(request.POST,user=request.user,btb_lc=btb_lc)
        if form.is_valid():
            pi_req = form.cleaned_data['pi']
            btb_ammendment = form.cleaned_data['amendment']
            try:
                back_to_back_models.LCOpenedRequests.objects.create(request=pi_req,btb_lc=btb_lc,btb_ammendment=btb_ammendment)
            except Exception as e:
                messages.error(request,"Data is not saved. Error {}".format(e))

            return redirect('btb_lc_amendments_details',btb_lc.id)
        
    context = {
        'form': form,
        'btb_lc':btb_lc
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_lc/btb_lc_amendment_pi_add.html', context)


@login_required
def btb_lc_pi_delete(request, pk):
    if request.user.is_superuser == True:
        try:
            selected_group = get_object_or_404(back_to_back_models.LCOpenedRequests, id=pk)
            selected_group.delete()

            messages.success(request, "BTB LCs PI Deleted Successfully !!!")
            return redirect('btb_lc_amendments_details', selected_group.btb_lc.id)
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect('btb_lc_amendments_details', selected_group.btb_lc.id)
        
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        try:
            selected_group = get_object_or_404(back_to_back_models.LCOpenedRequests, id=pk)
            selected_group.delete()

            messages.success(request, "BTB LCs PI Deleted Successfully !!!")
            return redirect('btb_lc_amendments_details', selected_group.btb_lc.id)
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect('btb_lc_amendments_details', selected_group.btb_lc.id)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def btb_amendments_delete(request, pk):    
    if request.user.is_superuser == True:
        try:
            selected_group = get_object_or_404(back_to_back_models.LCOpenedRequests, id=pk)

            btb_lc_id = selected_group.btb_lc.id

            selected_group.delete()

            messages.success(request, "BTB Amendments Deleted Successfully!!!")
            return redirect('btb_lc_amendments_details', btb_lc_id)
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect('btb_lc_amendments_details', btb_lc_id )
        
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    # Dept admin

    if user_obj.user_type == 'dept_admin':
        try:
            selected_group = get_object_or_404(back_to_back_models.LCOpenedRequests, id=pk)

            btb_lc_id = selected_group.btb_lc.id

            selected_group.delete()

            messages.success(request, "BTB Amendments Deleted Successfully!!!")
            return redirect('btb_lc_amendments_details', btb_lc_id)
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect('btb_lc_amendments_details', btb_lc_id )
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

        
def calculate_pi_value(request):
    pi_ids = request.GET.getlist('pi_ids[]')
    if pi_ids:
        value = btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=list(pi_ids)).aggregate(Sum('pi__pi_value'))['pi__pi_value__sum']
        print("Value",value)
    return JsonResponse({'pi_value_sum': value})


# BTB Ammendments

@login_required
def btb_ammendments_create_view(request):
    if request.user.is_superuser == True:
        LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=0)
        lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
        form = back_to_back_forms.BTBLCAmendmentsForms()
        
        if request.method == "POST":
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST,prefix='lc_opened_request_formset',)
            form = back_to_back_forms.BTBLCAmendmentsForms(request.POST)
            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():

                        btb_ammendments = form.save(commit=False)
                        btb_ammendments.created_date = datetime.today()
                        btb_ammendments.create_by_user = request.user
                        btb_ammendments.save()
                        has_valid_entry = False
                        for form in lc_opened_request_formset:
                            print('form',form)
                            new_pi = form.cleaned_data.get('request')
                            old_pi = form.cleaned_data.get('old_request')
                            value = form.cleaned_data.get('value')
                            new_parent_budget = form.cleaned_data.get('new_parent_budget')
                            old_parent_budget = form.cleaned_data.get('old_parent_budget')
                            new_finance_budget = form.cleaned_data.get('new_finance_budget')
                            old_finance_budget = form.cleaned_data.get('old_finance_budget')
                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue  # Skip empty form
                
                            has_valid_entry = True
                            if new_pi is not None and old_pi is not None:
                                messages.error(request, "only One PI insert!!!")
                                return redirect('btb_ammendments_create')
                            elif new_parent_budget is not None and old_parent_budget is not None:
                                messages.error(request, "only One parent budget insert!!!")
                                return redirect('btb_ammendments_create')
                            elif new_finance_budget is not None and old_finance_budget is not None:
                                messages.error(request, "only One finance budget insert!!!")
                                return redirect('btb_ammendments_create')
                            elif value is not None :
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_ammendments.btb_lc,
                                    value=value,
                                    btb_ammendment = btb_ammendments,
                                    is_ammendment=True,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_parent_budget,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,

                                )
                        if not has_valid_entry:
                            btb_ammendments.delete()
                            messages.error(request, "No valid data found in formset. BTB Ammendments  was not created.")
                            return redirect('btb_ammendments_create')
                    messages.success(request, "BTB Amendments  Created Successfully !!!")
                    form = back_to_back_forms.BTBLCAmendmentsForms()
                    return redirect('btb_lc_index')
                
                except IntegrityError as e:
                    messages.error(request,"There was an error saving the BTB Ammendments.")
                    print("IntegrityError", e)

            else:
                print("Invalid form:", form.errors)
        
        else:
            form = back_to_back_forms.BTBLCAmendmentsForms()
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.all().order_by('-id')

        context={
            'form':form
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_ammendments/create.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    ####### Dept Admin #######

    if user_obj.user_type == "dept_admin":
        # form = back_to_back_forms.DeptAdminBTBLCsAmendmentsCreateForm(user=request.user, user_obj=user_obj)
        form = back_to_back_forms.DeptAdminBTBLCsAmendmentsCreateForm(user=request.user, user_obj=user_obj)
        LCOpenedRequestFormset = modelformset_factory(back_to_back_models.LCOpenedRequests, form=back_to_back_forms.LCOpenedRequestFormsetForm, extra=0)
        lc_opened_request_formset = LCOpenedRequestFormset(queryset=back_to_back_models.LCOpenedRequests.objects.none(),prefix='lc_opened_request_formset')
        if request.method == "POST":
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST,prefix='lc_opened_request_formset',)
            form = back_to_back_forms.DeptAdminBTBLCsAmendmentsCreateForm(request.POST, user=request.user, user_obj=user_obj)
            if form.is_valid() and lc_opened_request_formset.is_valid():
                try:
                    with transaction.atomic():

                        btb_ammendments = form.save(commit=False)
                        btb_ammendments.created_date = datetime.today()
                        btb_ammendments.create_by_user = request.user
                        btb_ammendments.save()
                        has_valid_entry = False
                        for form in lc_opened_request_formset:
                            print('form',form)
                            new_pi = form.cleaned_data.get('request')
                            old_pi = form.cleaned_data.get('old_request')
                            value = form.cleaned_data.get('value')
                            new_parent_budget = form.cleaned_data.get('new_parent_budget')
                            old_parent_budget = form.cleaned_data.get('old_parent_budget')
                            new_finance_budget = form.cleaned_data.get('new_finance_budget')
                            old_finance_budget = form.cleaned_data.get('old_finance_budget')
                            if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                                continue  # Skip empty form
                
                            has_valid_entry = True
                            if new_pi is not None and old_pi is not None:
                                messages.error(request, "only One PI insert!!!")
                                return redirect('btb_ammendments_create')
                            elif new_parent_budget is not None and old_parent_budget is not None:
                                messages.error(request, "only One parent budget insert!!!")
                                return redirect('btb_ammendments_create')
                            elif new_finance_budget is not None and old_finance_budget is not None:
                                messages.error(request, "only One finance budget insert!!!")
                                return redirect('btb_ammendments_create')
                            elif value is not None :
                                back_to_back_models.LCOpenedRequests.objects.create(
                                    request=new_pi,
                                    old_request=old_pi,
                                    btb_lc=btb_ammendments.btb_lc,
                                    value=value,
                                    btb_ammendment = btb_ammendments,
                                    is_ammendment=True,
                                    new_parent_budget=new_parent_budget,
                                    old_parent_budget=old_parent_budget,
                                    new_finance_budget=new_finance_budget,
                                    old_finance_budget=old_finance_budget,

                                )
                        if not has_valid_entry:
                            btb_ammendments.delete()
                            messages.error(request, "No valid data found in formset. BTB Ammendments  was not created.")
                            return redirect('btb_ammendments_create')

                    messages.success(request, "BTB Amendments Created Successfully !!!")
                    form = back_to_back_forms.BTBLCAmendmentsForms()
                    return redirect('btb_lc_index')
                
                except IntegrityError as e:
                    messages.error(request,"There was an error saving the BTB Ammendments.")
                    print("IntegrityError", e)

            else:
                print("Invalid form:", form.errors)

        context={
            'form':form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_ammendments/create.html', context) 
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def forward_btb_ammendments_create_view(request,btb_opening_pis_amendments):
    if request.user.is_superuser == True:
        if not btb_opening_pis_amendments:
            messages.error(request, "No PI selected.")
            return redirect('btb_lc_index')
        btb_opening_pis_amendments_pi_list = [int(id_str) for id_str in btb_opening_pis_amendments.split(',') if id_str.isdigit()]
        form = back_to_back_forms.BTBLCAmendmentsForms()
        supplier_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_amendments_pi_list).values_list('supplier', flat=True).distinct()
        file_ids=files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_amendments_pi_list).values_list('file', flat=True).distinct()
        LCOpenedRequestFormset = modelformset_factory(
            back_to_back_models.LCOpenedRequests,
            form=back_to_back_forms.LCOpenedRequestFormsetForm,
            extra=len(btb_opening_pis_amendments_pi_list)
        )
        lc_opened_request_formset = LCOpenedRequestFormset(
            queryset=back_to_back_models.LCOpenedRequests.objects.none(),
            prefix='lc_opened_request_formset'
        )
        for form_item, pi_id in zip(lc_opened_request_formset.forms, btb_opening_pis_amendments_pi_list):
            try:
                pi_obj = files_models.BacklogPI.objects.select_related('order_no').get(id=pi_id)
                form_item.fields['old_request'].queryset = files_models.BacklogPI.objects.filter(id=pi_id)
                form_item.fields['old_request'].initial = pi_obj
                form_item.fields['value'].initial = pi_obj.pi_value
                form_item.fields['value'].widget.attrs['readonly'] = True
                form_item.fields['old_finance_budget'].initial = pi_obj.order_no
                form_item.fields['old_finance_budget'].queryset = files_models.BacklogBudgets.objects.filter(id=pi_obj.order_no.id)
            except files_models.BacklogPI.DoesNotExist:
                messages.error(request, f"PI ID {pi_id} not found.")
                return redirect('btb_lc_create')
        if request.method == "POST":
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST, request.FILES, prefix='lc_opened_request_formset',)
            form = back_to_back_forms.BTBLCAmendmentsForms(request.POST,request.FILES,)
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(supplier__id__in=list(supplier_ids),finance_file__id__in=list(file_ids)).exclude(lc_no__isnull=True).order_by('-id')
            form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id__in=list(supplier_ids))
            # for form_item, pi_id in zip(lc_opened_request_formset.forms, btb_opening_pis_amendments_pi_list):
            #     try:
            #         pi_obj = files_models.BacklogPI.objects.select_related('order_no').get(id=pi_id)
            #         form_item.fields['old_request'].queryset = files_models.BacklogPI.objects.filter(id=pi_id)
            #         form_item.fields['old_request'].initial = pi_obj
            #         form_item.fields['value'].initial = pi_obj.pi_value
            #         form_item.fields['value'].widget.attrs['readonly'] = True
            #         form_item.fields['old_finance_budget'].initial = pi_obj.order_no
            #         form_item.fields['old_finance_budget'].queryset = files_models.BacklogBudgets.objects.filter(id=pi_obj.order_no.id)
            #     except files_models.BacklogPI.DoesNotExist:
            #         messages.error(request, f"PI ID {pi_id} not found.")
            #         return redirect('forward_btb_ammendments_create')
                
            if form.is_valid() and lc_opened_request_formset.is_valid():
                with transaction.atomic():
                    btb_ammendments = form.save(commit=False)
                    btb_ammendments.created_date = datetime.today()
                    btb_ammendments.create_by_user = request.user
                    btb_ammendments.save()

                    has_valid_entry = False
                    form_errors = False
                    error_message = ""

                    for form_item in lc_opened_request_formset:
                        cleaned = form_item.cleaned_data
                        new_pi = cleaned.get('request')
                        old_pi = cleaned.get('old_request')
                        print("old", old_pi)
                        value = cleaned.get('value')
                        print("value", value)
                        new_parent_budget = cleaned.get('new_parent_budget')
                        old_parent_budget = cleaned.get('old_parent_budget')
                        new_finance_budget = cleaned.get('new_finance_budget')
                        old_finance_budget = cleaned.get('old_finance_budget')

                        if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                            continue

                        if new_pi and old_pi:
                            form_errors = True
                            error_message = "Only one PI type (new or old) allowed per row."
                            break
                        if new_parent_budget and old_parent_budget:
                            form_errors = True
                            error_message = "Only one parent budget type allowed."
                            break
                        if new_finance_budget and old_finance_budget:
                            form_errors = True
                            error_message = "Only one finance budget type allowed."
                            break

                        if value is not None:
                            has_valid_entry = True
                            back_to_back_models.LCOpenedRequests.objects.create(
                                request=new_pi,
                                old_request=old_pi,
                                btb_lc=btb_ammendments.btb_lc,
                                btb_ammendment = btb_ammendments,
                                value=value,
                                new_parent_budget=new_parent_budget,
                                old_parent_budget=old_pi.parent_order if old_pi else None,
                                new_finance_budget=new_finance_budget,
                                old_finance_budget=old_finance_budget,
                            )

                    if form_errors:
                        btb_ammendments.delete()
                        messages.error(request, error_message)
                        return redirect('btb_ammendments_create')

                    if not has_valid_entry:
                        btb_ammendments.delete()
                        print("Error", lc_opened_request_formset.errors)
                        print("Msin Error", form.errors)
                        messages.error(request, "No valid data found...")
                        return redirect('btb_ammendments_create')

                    messages.success(request, "BTB Amendments Created Successfully!")
                    return redirect('btb_lc_index')

            else:
                print("Invalid form:", form.errors)
        
        else:
            form = back_to_back_forms.BTBLCAmendmentsForms()
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(supplier__id__in=list(supplier_ids),finance_file__id__in=list(file_ids)).exclude(lc_no__isnull=True).order_by('-id')
            form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id__in=list(supplier_ids))

        context={
            'form':form,
            'LC_OpenedRequestFormset': lc_opened_request_formset,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_ammendments/forward_create.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    ####### Dept Admin #######

    if user_obj.user_type == "dept_admin":
        # form = back_to_back_forms.DeptAdminBTBLCsAmendmentsCreateForm(user=request.user, user_obj=user_obj)

        if not btb_opening_pis_amendments:
            messages.error(request, "No PI selected.")
            return redirect('btb_lc_index')
        btb_opening_pis_amendments_pi_list = [int(id_str) for id_str in btb_opening_pis_amendments.split(',') if id_str.isdigit()]
        supplier_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_amendments_pi_list).values_list('supplier', flat=True).distinct()
        file_ids=files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_amendments_pi_list).values_list('file', flat=True).distinct()
        form = back_to_back_forms.BTBLCAmendmentsForms()
        form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(supplier__id__in=list(supplier_ids),finance_file__id__in=list(file_ids)).exclude(lc_no__isnull=True).order_by('-id')
        form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id__in=list(supplier_ids))
        LCOpenedRequestFormset = modelformset_factory(
            back_to_back_models.LCOpenedRequests,
            form=back_to_back_forms.LCOpenedRequestFormsetForm,
            extra=len(btb_opening_pis_amendments_pi_list)
        )
        lc_opened_request_formset = LCOpenedRequestFormset(
            queryset=back_to_back_models.LCOpenedRequests.objects.none(),
            prefix='lc_opened_request_formset'
        )
        for form_item, pi_id in zip(lc_opened_request_formset.forms, btb_opening_pis_amendments_pi_list):
            try:
                pi_obj = files_models.BacklogPI.objects.select_related('order_no').get(id=pi_id)
                form_item.fields['old_request'].queryset = files_models.BacklogPI.objects.filter(id=pi_id)
                form_item.fields['old_request'].initial = pi_obj
                form_item.fields['value'].initial = pi_obj.pi_value
                form_item.fields['value'].widget.attrs['readonly'] = True
                form_item.fields['old_finance_budget'].initial = pi_obj.order_no
                form_item.fields['old_finance_budget'].queryset = files_models.BacklogBudgets.objects.filter(id=pi_obj.order_no.id)
            except files_models.BacklogPI.DoesNotExist:
                messages.error(request, f"PI ID {pi_id} not found.")
                return redirect('forward_btb_ammendments_create')
        if request.method == "POST":
            lc_opened_request_formset  =LCOpenedRequestFormset(request.POST, request.FILES, prefix='lc_opened_request_formset',)
            form = back_to_back_forms.BTBLCAmendmentsForms(request.POST,request.FILES)
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(supplier__id__in=list(supplier_ids),finance_file__id__in=list(file_ids)).exclude(lc_no__isnull=True).order_by('-id')
            form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id__in=list(supplier_ids))
            # for form_item, pi_id in zip(lc_opened_request_formset.forms, btb_opening_pis_amendments_pi_list):
            #     try:
            #         pi_obj = files_models.BacklogPI.objects.select_related('order_no').get(id=pi_id)
            #         form_item.fields['old_request'].queryset = files_models.BacklogPI.objects.filter(id=pi_id)
            #         form_item.fields['old_request'].initial = pi_obj
            #         form_item.fields['value'].initial = pi_obj.pi_value
            #         form_item.fields['value'].widget.attrs['readonly'] = True
            #         form_item.fields['old_finance_budget'].initial = pi_obj.order_no
            #         form_item.fields['old_finance_budget'].queryset = files_models.BacklogBudgets.objects.filter(id=pi_obj.order_no.id)
            #     except files_models.BacklogPI.DoesNotExist:
            #         messages.error(request, f"PI ID {pi_id} not found.")
            #         return redirect('forward_btb_ammendments_create')
                
            if form.is_valid() and lc_opened_request_formset.is_valid():
                with transaction.atomic():
                    btb_ammendments = form.save(commit=False)
                    btb_ammendments.created_date = datetime.today()
                    btb_ammendments.create_by_user = request.user
                    btb_ammendments.save()

                    has_valid_entry = False
                    form_errors = False
                    error_message = ""

                    for form_item in lc_opened_request_formset:
                        cleaned = form_item.cleaned_data
                        new_pi = cleaned.get('request')
                        old_pi = cleaned.get('old_request')
                        value = cleaned.get('value')
                        new_parent_budget = cleaned.get('new_parent_budget')
                        old_parent_budget = cleaned.get('old_parent_budget')
                        new_finance_budget = cleaned.get('new_finance_budget')
                        old_finance_budget = cleaned.get('old_finance_budget')

                        if not any([new_pi, old_pi, value, new_parent_budget, old_parent_budget, new_finance_budget, old_finance_budget]):
                            continue

                        if new_pi and old_pi:
                            form_errors = True
                            error_message = "Only one PI type (new or old) allowed per row."
                            break
                        if new_parent_budget and old_parent_budget:
                            form_errors = True
                            error_message = "Only one parent budget type allowed."
                            break
                        if new_finance_budget and old_finance_budget:
                            form_errors = True
                            error_message = "Only one finance budget type allowed."
                            break

                        if value is not None:
                            has_valid_entry = True
                            back_to_back_models.LCOpenedRequests.objects.create(
                                request=new_pi,
                                old_request=old_pi,
                                btb_lc=btb_ammendments.btb_lc,
                                btb_ammendment = btb_ammendments,
                                value=value,
                                new_parent_budget=new_parent_budget,
                                old_parent_budget=old_pi.parent_order if old_pi else None,
                                new_finance_budget=new_finance_budget,
                                old_finance_budget=old_finance_budget,
                            )

                    if form_errors:
                        btb_ammendments.delete()
                        messages.error(request, error_message)
                        return redirect('btb_ammendments_create')

                    if not has_valid_entry:
                        btb_ammendments.delete()
                        messages.error(request, "No valid data found...")
                        return redirect('btb_ammendments_create')

                    messages.success(request, "BTB Amendments Created Successfully!")
                    return redirect('btb_lc_index')

            else:
                print("Invalid form:", form.errors)
        
        context={
            'form':form,
            'LC_OpenedRequestFormset': lc_opened_request_formset,
            'user_obj':user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_ammendments/forward_create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

def ajax_btb_lc_load(request):
    supplier_id = request.GET.get('supplier_id')
    lcs = back_to_back_models.BTBLCs.objects.filter(supplier__id=supplier_id)
    context={'lcs':lcs}
    return render(request, 'f_nd_b_app/back_to_back/btb_ammendments/load_btb_lc.html', context)
def ajax_file_btb_lc_load(request):
    file_id = request.GET.get('file_id')
    lcs = back_to_back_models.BTBLCs.objects.filter(parent_file__id=file_id)
    context={'lcs':lcs}
    return render(request, 'f_nd_b_app/back_to_back/btb_ammendments/load_btb_lc.html', context)


def get_orginal_lc_value(request):
    lc_id = request.GET.get('lc_id')
    data = {'orginal_lc_value': 0}
    if lc_id:
        try:  
            btb_lc = back_to_back_models.BTBLCs.objects.get(id=lc_id)
            data['orginal_lc_value'] = btb_lc.value
        except back_to_back_models.BTBLCs.DoesNotExist:
            data['error'] = "BTB LC does not found"
    return JsonResponse(data)


def get_total_lc_value(request):
    btb_lc_id = request.GET.get('btb_lc_id')
    data = {'total_lc_value': 0, 'error': None}

    if btb_lc_id:
        try:
            btb_lc = get_object_or_404(back_to_back_models.BTBLCs, id=btb_lc_id)
            
            amendments_total = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=btb_lc).aggregate(total_value=Sum('value'))['total_value'] or 0
            total_lc_values = btb_lc.value + amendments_total
            data['total_lc_value'] = total_lc_values
        except back_to_back_models.BTBLCs.DoesNotExist:
            data['error'] = "BTB LC not found"
    else:
        data['error'] = "BTB LC ID not provided"

    return JsonResponse(data)

# Searching

@login_required
def search_btb_lc(request):
    if request.user.is_superuser == True:

        user_objs = request.GET.get('user_obj', '').strip()
        user_obj = user_objs.split()
        
        for words in user_obj:
            btb_lc_queryset = back_to_back_models.BTBLCs.objects.filter(lc_no__icontains=str(words))|back_to_back_models.BTBLCs.objects.filter(finance_file__name__icontains=str(words))|back_to_back_models.BTBLCs.objects.filter(supplier__supplier_name__icontains=str(words))|back_to_back_models.BTBLCs.objects.filter(parent_file__name__icontains=str(words)).order_by('-id')
            property_list = []
            # for obj in back_to_back_models.BTBLCs.objects.all(): 
            #     # parent_file = obj.parent_file  # Retrieve the parent_file
            #     # if parent_file and str(user_obj) in parent_file.name:  # Check for None and match
            #         property_list.append(obj)
            # btb_lc_queryset = list(set(list(btb_lc_queryset)+list(property_list)))


            context = {
            'lc_opened_requests': btb_lc_queryset,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/search.html', context)
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type == 'dept_admin':

        user = user_obj
        user_objs = request.GET.get('user_obj', '').strip()
        user_obj = user_objs.split()
        
        dept_admin_btb_lc_id = [obj.id for obj in back_to_back_models.BTBLCs.objects.all() if obj.finance_file.department==user.department]
        dept_file_btb_lc_queryset = back_to_back_models.BTBLCs.objects.filter(id__in=dept_admin_btb_lc_id)
        for search_words in user_obj:
            btb_lc_queryset = dept_file_btb_lc_queryset.filter(lc_no__icontains=str(search_words))|dept_file_btb_lc_queryset.filter(finance_file__name__icontains=str(search_words))|dept_file_btb_lc_queryset.filter(supplier__supplier_name__icontains=str(search_words))|back_to_back_models.BTBLCs.objects.filter(parent_file__name__icontains=str(search_words)).order_by('-id')
            property_list = []
            # for obj in back_to_back_models.BTBLCs.objects.all():
            #     # parent_file = obj.parent_file  # Retrieve the parent_file
            #     # if parent_file and str(user_obj) in parent_file.name:  # Check for None and match
            #         property_list.append(obj)
            # btb_lc_queryset = list(set(list(btb_lc_queryset)+list(property_list)))

        lc_opened_requests = []
        for btb_lc in btb_lc_queryset:
            requests_pi_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc)
            request_data = []
            total_pi_value = 0
            for lc_request in requests_pi_obj:
                pi = lc_request.request_pi['request']
                supplier = lc_request.btb_lc.supplier.supplier_name
                if lc_request.request_pi['type'] == "New":
                    pi_no=lc_request.request.pi
                else:
                    pi_no = pi.pi_no if pi else "N/A"
                request_data.append({'pi_no': pi_no, 'supplier': supplier})
                total_pi_value+=lc_request.value

            amendments = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=btb_lc)
            amendment_values = amendments.values_list('value', flat=True)
            if amendment_values:
                cumulative_amendments = list(amendment_values) 
                cumulative_total = sum(cumulative_amendments)
            else:
                cumulative_amendments = []  
                cumulative_total = 0  

            total_lc_value = btb_lc.value + cumulative_total

            lc_opened_requests.append((
                btb_lc,
                request_data,
                cumulative_amendments,
                cumulative_total, 
                total_lc_value,
                total_pi_value
            ))
        context = {
            'lc_opened_requests': lc_opened_requests,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/search.html', context)

#btb payment position view

@login_required
def btb_payment_position_index_view(request):
    if request.user.is_superuser == True:
        #btb_payments_total=btb_payments = back_to_back_models.BTBPayments.objects.filter(payment_request__f_nd_b_submission='doc_approved_management',is_payment_done=True)|back_to_back_models.BTBPayments.objects.filter(is_payment_done=True)
        
        btb_payments_total=btb_payments = back_to_back_models.BTBPayments.objects.filter(is_payment_done=True).order_by("-id")


        doc_receiving_obj = btb_opening_request_models.BtbPaymentRequests.objects.filter(Q(f_nd_b_submission='submitted_from_merchant') |Q(f_nd_b_submission='received_by_f_nd_b') | Q(f_nd_b_submission='back_to_f_nd_b'))

        doc_approval_obj=btb_opening_request_models.BtbPaymentRequests.objects.filter(f_nd_b_submission='submitted_for_doc_approvals')
        doc_acceptance_obj=back_to_back_models.BTBPayments.objects.filter(payment_request__f_nd_b_submission='doc_approved_management').exclude(is_payment_done=True).order_by('-id')[:20]
        doc_approved_obj=back_to_back_models.BTBPayments.objects.filter(payment_request__f_nd_b_submission='doc_approved_management').exclude(is_payment_done=True).order_by('-id')
        form = report_forms.AcceptanceFilterForm(request.GET or None)
        if request.method == "POST":

            form = report_forms.AcceptanceFilterForm(request.POST)

            if form.is_valid():
                file = form.cleaned_data.get('file')
                filter_type = form.cleaned_data.get('type')
                from_date = form.cleaned_data.get('from_date')
                to_date = form.cleaned_data.get('to_date')
                supplier = form.cleaned_data.get('supplier')
                btb_lc = form.cleaned_data.get('btb_lc')
                status = form.cleaned_data.get('status')
                order_no=form.cleaned_data.get('order_no')
                if file:
                    form.fields['btb_lc'].queryset=back_to_back_models.BTBLCs.objects.filter(parent_file__id=file.id)
                    form.fields['order_no'].queryset=files_models.BacklogBudgets.objects.filter(file=file.id)
                if from_date and to_date:
                    if from_date > to_date:
                        messages.error(request, "From Date cannot be greater than To Date")
                        return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_acceptance_obj':doc_acceptance_obj,'form':form})
                doc_acceptance_obj=back_to_back_models.BTBPayments.objects.filter(payment_request__f_nd_b_submission='doc_approved_management').exclude(is_payment_done=True).order_by('-id')
                if file:
                    doc_acceptance_obj=doc_acceptance_obj.filter(btb_lc__finance_file=file)
                if supplier:
                    
                    doc_acceptance_obj = doc_acceptance_obj.filter(
                        btb_lc__supplier=supplier
                    )

                if btb_lc:
                    doc_acceptance_obj = doc_acceptance_obj.filter(
                        btb_lc=btb_lc
                    )
                if filter_type and from_date and to_date:
                    
                    if filter_type == 'opening_date':
                        doc_acceptance_obj = doc_acceptance_obj.filter(
                            **{f"btb_lc__{filter_type}__range": (from_date, to_date)}
                        )
                    elif filter_type == 'maturity_value' or filter_type == 'payment_value':
                        print('maturity_value',filter_type)
                    else:
                        doc_acceptance_obj = doc_acceptance_obj.filter(
                            **{f"{filter_type}__range": (from_date, to_date)}
                        )

                if filter_type and status:
                    if filter_type != 'opening_date':
                        if status == 'completed':
                            doc_acceptance_obj = doc_acceptance_obj.filter(**{f"{filter_type}__isnull":False})
                        else:
                            doc_acceptance_obj = doc_acceptance_obj.filter(**{f"{filter_type}__isnull":True})
                if order_no:
                    filtered_ids = []

                    for obj in doc_acceptance_obj:
                        if obj.order_no_obj == order_no:
                            filtered_ids.append(obj.id)

                
                    doc_acceptance_obj = back_to_back_models.BTBPayments.objects.filter(id__in=filtered_ids)
            # paginator = Paginator(btb_payments, 1000) 
        # page_number = request.GET.get('page')
        # try:
        #     btb_payments = paginator.page(page_number)
        # except PageNotAnInteger:
        #     btb_payments = paginator.page(1)
        # except EmptyPage:
        #     btb_payments = paginator.page(paginator.num_pages)

        next = request.GET.get('next')
        if next == 'doc-receiving':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_receiving_obj': doc_receiving_obj})
        elif next == 'doc-approval':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_approval_obj':doc_approval_obj})
        elif next == 'btb-acceptance':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_acceptance_obj':doc_acceptance_obj,'form':form})
        elif next == 'approved-docs':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_approved_obj':doc_approved_obj})
        elif next == 'archived':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'btb_payments': btb_payments})
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        #btb_payments_total=btb_payments = back_to_back_models.BTBPayments.objects.filter(payment_request__f_nd_b_submission='doc_approved_management',is_payment_done=True)|back_to_back_models.BTBPayments.objects.filter(is_payment_done=True)
        btb_payments_total=btb_payments = back_to_back_models.BTBPayments.objects.filter(is_payment_done=True).order_by("-id")

        doc_receiving_obj = btb_opening_request_models.BtbPaymentRequests.objects.filter(Q(f_nd_b_submission='submitted_from_merchant') |Q(f_nd_b_submission='received_by_f_nd_b') | Q(f_nd_b_submission='back_to_f_nd_b'))
       
        doc_acceptance_obj=back_to_back_models.BTBPayments.objects.filter(payment_request__f_nd_b_submission='doc_approved_management').exclude(is_payment_done=True).order_by('-id')[:20]

        if 'doc_approvals_management' in request.user.f_nd_b_permissions:
            doc_approval_obj=btb_opening_request_models.BtbPaymentRequests.objects.filter(f_nd_b_submission='submitted_for_doc_approvals')
            doc_approved_obj=back_to_back_models.BTBPayments.objects.filter(payment_request__f_nd_b_submission='doc_approved_management').exclude(is_payment_done=True).order_by('-id')
        else:
            doc_approval_obj=btb_opening_request_models.BtbPaymentRequests.objects.filter(f_nd_b_submission='submitted_for_doc_approvals')
            doc_approved_obj=None
        form = report_forms.AcceptanceFilterForm(request.GET or None)
        if request.method == "POST":

            form = report_forms.AcceptanceFilterForm(request.POST)

            if form.is_valid():
                file = form.cleaned_data.get('file')
                filter_type = form.cleaned_data.get('type')
                from_date = form.cleaned_data.get('from_date')
                to_date = form.cleaned_data.get('to_date')
                supplier = form.cleaned_data.get('supplier')
                btb_lc = form.cleaned_data.get('btb_lc')
                status = form.cleaned_data.get('status')
                order_no=form.cleaned_data.get('order_no')
                if file:
                    form.fields['btb_lc'].queryset=back_to_back_models.BTBLCs.objects.filter(parent_file__id=file.id)
                    form.fields['order_no'].queryset=files_models.BacklogBudgets.objects.filter(file=file.id)
                if from_date and to_date:
                    if from_date > to_date:
                        messages.error(request, "From Date cannot be greater than To Date")
                        return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_acceptance_obj':doc_acceptance_obj,'form':form})
                doc_acceptance_obj=back_to_back_models.BTBPayments.objects.filter(payment_request__f_nd_b_submission='doc_approved_management').exclude(is_payment_done=True).order_by('-id')
                if file:
                    doc_acceptance_obj=doc_acceptance_obj.filter(btb_lc__finance_file=file)
                if supplier:
                    
                    doc_acceptance_obj = doc_acceptance_obj.filter(
                        btb_lc__supplier=supplier
                    )

                if btb_lc:
                    doc_acceptance_obj = doc_acceptance_obj.filter(
                        btb_lc=btb_lc
                    )
                if filter_type and from_date and to_date:
                    
                    if filter_type == 'opening_date':
                        doc_acceptance_obj = doc_acceptance_obj.filter(
                            **{f"btb_lc__{filter_type}__range": (from_date, to_date)}
                        )
                    elif filter_type == 'maturity_value' or filter_type == 'payment_value':
                        print('maturity_value',filter_type)
                    else:
                        doc_acceptance_obj = doc_acceptance_obj.filter(
                            **{f"{filter_type}__range": (from_date, to_date)}
                        )

                if filter_type and status:
                    if filter_type != 'opening_date':
                        if status == 'completed':
                            doc_acceptance_obj = doc_acceptance_obj.filter(**{f"{filter_type}__isnull":False})
                        else:
                            doc_acceptance_obj = doc_acceptance_obj.filter(**{f"{filter_type}__isnull":True})
                if order_no:
                    filtered_ids = []

                    for obj in doc_acceptance_obj:
                        if obj.order_no_obj == order_no:
                            filtered_ids.append(obj.id)

                
                    doc_acceptance_obj = back_to_back_models.BTBPayments.objects.filter(id__in=filtered_ids)
        # paginator = Paginator(btb_payments, 1000)  
        # page_number = request.GET.get('page')
        # try:
        #     btb_payments = paginator.page(page_number)
        # except PageNotAnInteger:
        #     btb_payments = paginator.page(1)
        # except EmptyPage:
        #     btb_payments = paginator.page(paginator.num_pages)

        next = request.GET.get('next')
        if next == 'doc-receiving':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_receiving_obj': doc_receiving_obj})
        elif next == 'doc-approval':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_approval_obj':doc_approval_obj})
        elif next == 'btb-acceptance':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_acceptance_obj':doc_acceptance_obj,'form':form})
        elif next == 'approved-docs':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'doc_approved_obj':doc_approved_obj})
        elif next == 'archived':
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/index.html', {'btb_payments': btb_payments})
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def btb_payment_doc_receiving_details_view(request, pk):
    btb_payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.get(id=pk)
    try:
        doc_obj = btb_opening_request_models.BTBPaymentDocumentChecklists.objects.get(payment_request=btb_payment_request_obj)
    except:
        pass
    pids=btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=btb_payment_request_obj).values_list('pi',flat=True).distinct()
    pi_details = files_models.BacklogPI.objects.filter(id__in=list(pids)).prefetch_related("documents")
    # pi_details = files_models.BacklogPI.objects.filter(id=btb_payment_request_obj.pi.id)
    # pi_documents = files_models.BacklogPIDocument.objects.filter(backlog_pi_id__in=list(pi_details))
    payment_breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=btb_payment_request_obj)
    lc_obj_id=back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(pids)).values_list('btb_lc',flat=True)
    btb_obj=back_to_back_models.BTBLCs.objects.get(id=lc_obj_id[0])
    doc_form = file_forms.FnBBTBPaymentDocumentChecklistForm(instance=doc_obj)
    back_to_merchant_form = file_forms.PaymentBackToMerchantForm()
    try:
        btb_paymant_obj=back_to_back_models.BTBPayments.objects.get(payment_request=pk)
    except:
        btb_paymant_obj=None
    if btb_paymant_obj:
        fnb_form = back_to_back_forms.FnbDocBTBPaymentUpdateForm(instance=btb_paymant_obj)
    else:
        fnb_form = back_to_back_forms.FnbDocBTBPaymentUpdateForm(payment_request=btb_payment_request_obj)

    if request.method == 'POST':
        action = request.POST.get("action")
        if action == "back_to_merchant":
            back_to_merchant_form = file_forms.PaymentBackToMerchantForm(request.POST)
            if back_to_merchant_form.is_valid():
                comment = back_to_merchant_form.cleaned_data['rejection_comment']
                btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(
                    rejection_comment=comment,
                    manager_approval_status='not_submitted',
                    f_nd_b_submission='back_to_merchant',
                    submiting_time=timezone.now()
                )
                if btb_paymant_obj:
                    btb_paymant_obj.delete()
                messages.success(request, "Sent back to merchant.")

                return redirect(f"{reverse('payment-index')}?next=doc-receiving")

            else:
                messages.error(request, "Invalid remark form.")

        elif action in ["receive", "submit_to_management"]:
            doc_form = file_forms.FnBBTBPaymentDocumentChecklistForm(request.POST, instance=doc_obj)
            
            if btb_paymant_obj:
                fnb_form = back_to_back_forms.FnbDocBTBPaymentUpdateForm(request.POST,instance=btb_paymant_obj)
            else:
                fnb_form = back_to_back_forms.FnbDocBTBPaymentUpdateForm(request.POST,payment_request=btb_payment_request_obj)

            doc_valid = doc_form.is_valid()
            fnb_valid = fnb_form.is_valid()

            if doc_valid and fnb_valid:
                doc_form.save()
                form = fnb_form.save(commit=False)
                form.payment_request = btb_payment_request_obj
                form.btb_lc = btb_obj
                form.save()
                if action == 'receive':
                    btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(f_nd_b_submission='received_by_f_nd_b',fnb_receiver=request.user,submiting_time=timezone.now())
                    messages.success(request, "Document Checklist and BTB Info updated.")
                else:
                    btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(f_nd_b_submission='submitted_for_doc_approvals',fnb_receiver=request.user)
                    messages.success(request, "Document Checklist and BTB Info Submitted To Management.")
                    
                return redirect(f"{reverse('payment-index')}?next=doc-receiving")
            else:
                if not doc_valid:
                    messages.error(request, "Document Checklist form has errors.")
                if not fnb_valid:
                    messages.error(request, "BTB Info form has errors.")
    items_in_consignments = []
    for item in payment_breakdown_obj:
        items_in_consignments.append(btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown=item.pi_breakdown))

    context = {
        "get_obj": btb_payment_request_obj,
        "payment_breakdown_obj": payment_breakdown_obj,
        "pi_details": pi_details ,
        "doc_obj": doc_obj,
        "doc_form": doc_form,
        "back_to_merchant_from": back_to_merchant_form,
        "fnb_form": fnb_form,
        "btb_paymant_obj":btb_paymant_obj,
        'items_in_consignments':items_in_consignments
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_payment/doc_receiving_details.html', context)
@login_required
def btb_payment_doc_approved_details_view(request, pk):
    btb_payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.get(id=pk)
    doc_obj = btb_opening_request_models.BTBPaymentDocumentChecklists.objects.get(payment_request=btb_payment_request_obj)
    pids=btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=btb_payment_request_obj).values_list('pi',flat=True).distinct()
    pi_details = files_models.BacklogPI.objects.filter(id__in=list(pids)).prefetch_related("documents")
    payment_breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=btb_payment_request_obj)
    lc_obj_id=back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(pids)).values_list('btb_lc',flat=True)
    try:
        btb_obj=back_to_back_models.BTBLCs.objects.get(id=lc_obj_id[0])
    except:
        pass
    doc_form = file_forms.FnBBTBPaymentDocumentChecklistForm(instance=doc_obj)
    back_to_merchant_form = file_forms.PaymentBackToMerchantApprovalsForm()
    try:
        btb_paymant_obj=back_to_back_models.BTBPayments.objects.get(payment_request=pk)
    except:
        btb_paymant_obj=None
   
    fnb_form = back_to_back_forms.FnbDocApprovalBTBPaymentUpdateForm(instance=btb_paymant_obj)


    if request.method == 'POST':
        action = request.POST.get("action")
        print(' action', action)



        if action == "back_to_merchant":
            back_to_merchant_form = file_forms.PaymentBackToMerchantApprovalsForm(request.POST)
            if back_to_merchant_form.is_valid():
                comment = back_to_merchant_form.cleaned_data['rejection_comment']
                status = back_to_merchant_form.cleaned_data['status']

                if btb_payment_request_obj.is_fnb_created == False:
                    approval_status='not_submitted'
                    status=status
                else:
                    approval_status= 'Approved'
                    status='received_by_f_nd_b'
                if status == 'back_to_merchant':
                    if btb_paymant_obj:
                        btb_paymant_obj.delete()
                    btb_opening_request_models.BTBPaymentDocumentChecklists.objects.filter(payment_request=btb_payment_request_obj).update(fnb_bill_of_exchange=None,fnb_delivery_challan=None,fnb_mushak=None,fnb_pi=None,fnb_btb=None)
                    btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(
                        rejection_comment=comment,
                        f_nd_b_submission=status,
                        manager_approval_status=approval_status,
                        submiting_time=timezone.now()
                    )
                    messages.success(request, "Sent back to merchant.")
                else:
                    btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(
                        rejection_comment=comment,
                        f_nd_b_submission=status,
                        submiting_time=timezone.now()
                    )
                # if status == 'back_to_merchant':
                #     if btb_paymant_obj:
                #         btb_paymant_obj.delete()
                #     btb_opening_request_models.BTBPaymentDocumentChecklists.objects.filter(payment_request=btb_payment_request_obj).update(fnb_bill_of_exchange=None,fnb_delivery_challan=None,fnb_mushak=None,fnb_pi=None,fnb_btb=None)
                #     btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(
                #         rejection_comment=comment,
                #         manager_approval_status='not_submitted',
                #         f_nd_b_submission=status,
                #         submiting_time=timezone.now()
                #     )
                #     messages.success(request, "Sent back to merchant.")
                # else:
                #     btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(
                #         rejection_comment=comment,
                #         f_nd_b_submission=status,
                #         submiting_time=timezone.now()
                #     )
                    messages.success(request, "Sent back to FnB.")
                return redirect(f"{reverse('payment-index')}?next=approved-docs")
            else:
                messages.error(request, "Invalid remark form.")

        elif action in ["approve"]:
            doc_form = file_forms.FnBBTBPaymentDocumentChecklistForm(request.POST, instance=doc_obj)
            

            fnb_form = back_to_back_forms.FnbDocApprovalBTBPaymentUpdateForm(request.POST,instance=btb_paymant_obj)


            doc_valid = doc_form.is_valid()
            fnb_valid = fnb_form.is_valid()

            if doc_valid and fnb_valid:
                doc_form.save()
                form = fnb_form.save(commit=False)
                form.save()
                btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(f_nd_b_submission='doc_approved_management')
              
                messages.success(request, "✅ Both Document Checklist and BTB Info have been successfully Approved.")
                return redirect(f"{reverse('payment-index')}?next=approved-docs")
            else:
                if not doc_valid:
                    messages.error(request, "Document Checklist form has errors.")
                if not fnb_valid:
                    messages.error(request, "BTB Info form has errors.")


    items_in_consignments = []
    for item in payment_breakdown_obj:
        items_in_consignments.append(btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown=item.pi_breakdown))
    context = {
        "get_obj": btb_payment_request_obj,
        "payment_breakdown_obj": payment_breakdown_obj,
        "pi_details": pi_details,
        "doc_obj": doc_obj,
        "doc_form": doc_form,
        "back_to_merchant_from": back_to_merchant_form,
        "fnb_form": fnb_form,
        'items_in_consignments':items_in_consignments
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_payment/doc_approved.html', context)
@login_required
def btb_payment_doc_approvals_details_view(request, pk):
    btb_payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.get(id=pk)
    doc_obj = btb_opening_request_models.BTBPaymentDocumentChecklists.objects.get(payment_request=btb_payment_request_obj)
    # pi_details = files_models.BacklogPI.objects.filter(id=btb_payment_request_obj.pi.id)
    # pi_documents = files_models.BacklogPIDocument.objects.filter(backlog_pi_id__in=list(pi_details))
    pids=btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=btb_payment_request_obj).values_list('pi',flat=True).distinct()
    pi_details = files_models.BacklogPI.objects.filter(id__in=list(pids)).prefetch_related("documents")
    payment_breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=btb_payment_request_obj)
    lc_obj_id=back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(pids)).values_list('btb_lc',flat=True)
    btb_obj=back_to_back_models.BTBLCs.objects.get(id=lc_obj_id[0])
    doc_form = file_forms.FnBBTBPaymentDocumentChecklistForm(instance=doc_obj)
    back_to_merchant_form = file_forms.PaymentBackToMerchantApprovalsForm()
    try:
        btb_paymant_obj=back_to_back_models.BTBPayments.objects.get(payment_request=pk)
    except:
        btb_paymant_obj=None
   
    fnb_form = back_to_back_forms.FnbDocApprovalBTBPaymentUpdateForm(instance=btb_paymant_obj)


    if request.method == 'POST':
        action = request.POST.get("action")



        if action == "back_to_merchant":
            back_to_merchant_form = file_forms.PaymentBackToMerchantApprovalsForm(request.POST)
            if back_to_merchant_form.is_valid():
                comment = back_to_merchant_form.cleaned_data['rejection_comment']
                status = back_to_merchant_form.cleaned_data['status']
                if btb_payment_request_obj.is_fnb_created == False:
                    approval_status='not_submitted'
                    status=status
                else:
                    approval_status= 'Approved'
                    status='received_by_f_nd_b'
                if status == 'back_to_merchant':
                    if btb_paymant_obj:
                        btb_paymant_obj.delete()
                    btb_opening_request_models.BTBPaymentDocumentChecklists.objects.filter(payment_request=btb_payment_request_obj).update(fnb_bill_of_exchange=None,fnb_delivery_challan=None,fnb_mushak=None,fnb_pi=None,fnb_btb=None)
                    btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(
                        rejection_comment=comment,
                        f_nd_b_submission=status,
                        manager_approval_status=approval_status,
                        submiting_time=timezone.now()
                    )
                    messages.success(request, "Sent back to merchant.")
                else:
                    btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(
                        rejection_comment=comment,
                        f_nd_b_submission=status,
                        submiting_time=timezone.now()
                    )
                    messages.success(request, "Sent back to FnB.")
                
                return redirect(f"{reverse('payment-index')}?next=doc-approval")
            else:
                messages.error(request, "Invalid remark form.")

        elif action in ["approve"]:
            doc_form = file_forms.FnBBTBPaymentDocumentChecklistForm(request.POST, instance=doc_obj)
            

            fnb_form = back_to_back_forms.FnbDocApprovalBTBPaymentUpdateForm(request.POST,instance=btb_paymant_obj)


            doc_valid = doc_form.is_valid()
            fnb_valid = fnb_form.is_valid()

            if doc_valid and fnb_valid:
                doc_form.save()
                form = fnb_form.save(commit=False)
                form.save()
                btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(f_nd_b_submission='doc_approved_management')
              
                messages.success(request, "✅ Both Document Checklist and BTB Info have been successfully Approved")
                return redirect(f"{reverse('payment-index')}?next=doc-approval")
            else:
                if not doc_valid:
                    messages.error(request, "Document Checklist form has errors.")
                if not fnb_valid:
                    messages.error(request, "BTB Info form has errors.")

    items_in_consignments = []
    for item in payment_breakdown_obj:
        items_in_consignments.append(btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown=item.pi_breakdown))

    context = {
        "get_obj": btb_payment_request_obj,
        "payment_breakdown_obj": payment_breakdown_obj,
        "pi_details": pi_details,
        "doc_obj": doc_obj,
        "doc_form": doc_form,
        "back_to_merchant_from": back_to_merchant_form,
        "fnb_form": fnb_form,
        'items_in_consignments':items_in_consignments
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_payment/doc_approvals.html', context)
@login_required
def btb_payment_doc_acceptance_details_view(request, pk):
    btb_payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.get(id=pk)
    doc_obj = btb_opening_request_models.BTBPaymentDocumentChecklists.objects.get(payment_request=btb_payment_request_obj)
    pids=btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=btb_payment_request_obj).values_list('pi',flat=True).distinct()
    pi_details = files_models.BacklogPI.objects.filter(id__in=list(pids)).prefetch_related("documents")
    payment_breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=btb_payment_request_obj)
    try:
        btb_paymant_obj=back_to_back_models.BTBPayments.objects.get(payment_request=pk)
    except:
        btb_paymant_obj=None
    print('btb_paymant_obj',btb_paymant_obj.maturity_copy)
    fnb_form = back_to_back_forms.FnbDocAcceptanceBTBPaymentUpdateForm(instance=btb_paymant_obj)


    if request.method == 'POST':
        action = request.POST.get("action")
        if action in ["save"]:
            print('ttty',request.FILES)

            fnb_form = back_to_back_forms.FnbDocAcceptanceBTBPaymentUpdateForm(request.POST,request.FILES,instance=btb_paymant_obj)
            # print('hdshdsh',fnb_form)
            fnb_valid = fnb_form.is_valid()

            if  fnb_valid:
                payment_done=fnb_form.cleaned_data['is_payment_done']
                form = fnb_form.save(commit=False)
                form.save()
                btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(f_nd_b_submission='doc_approved_management')

                
                if payment_done:
                    messages.success(request, "BTB Info Payment Done successfully")
                else:
                    messages.success(request, "BTB Info have been successfully Updated")
                return redirect(f"{reverse('payment-index')}?next=btb-acceptance")
            else:
                messages.error(request, "BTB Info form has errors.")

    items_in_consignments = []
    for item in payment_breakdown_obj:
        items_in_consignments.append(btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown=item.pi_breakdown))
 
 

    context = {
        "get_obj": btb_payment_request_obj,
        "payment_breakdown_obj": payment_breakdown_obj,
        "pi_details": pi_details,
        "doc_obj": doc_obj,
        "fnb_form": fnb_form,
        'items_in_consignments':items_in_consignments
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_payment/doc_acceptance.html', context)
def btb_payment_doc_archived_details_view(request, pk):
    btb_payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.get(id=pk)
    f_nd_b_created = btb_payment_request_obj.is_fnb_created
    doc_obj = btb_opening_request_models.BTBPaymentDocumentChecklists.objects.get(payment_request=btb_payment_request_obj)
    pids=btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=btb_payment_request_obj).values_list('pi',flat=True).distinct()
    pi_details = files_models.BacklogPI.objects.filter(id__in=list(pids)).prefetch_related("documents")
    payment_breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=btb_payment_request_obj)
    try:
        btb_paymant_obj=back_to_back_models.BTBPayments.objects.get(payment_request=pk)
    except:
        btb_paymant_obj=None
   
    fnb_form = back_to_back_forms.FnbDocArchivedBTBPaymentUpdateForm(instance=btb_paymant_obj)
    back_to_merchant_form = file_forms.PaymentBackToMerchantApprovalsForm(f_nd_b_created_obj = f_nd_b_created)
    if request.method == 'POST':
        action = request.POST.get("action")
        if action == "back_to_merchant":
            back_to_merchant_form = file_forms.PaymentBackToMerchantApprovalsForm(request.POST, f_nd_b_created_obj = f_nd_b_created)
            if back_to_merchant_form.is_valid():
                comment = back_to_merchant_form.cleaned_data['rejection_comment']
                status = back_to_merchant_form.cleaned_data['status']
                if status == 'back_to_merchant':
                    if btb_paymant_obj:
                        btb_paymant_obj.delete()
                    btb_opening_request_models.BTBPaymentDocumentChecklists.objects.filter(payment_request=btb_payment_request_obj).update(fnb_bill_of_exchange=None,fnb_delivery_challan=None,fnb_mushak=None,fnb_pi=None,fnb_btb=None)
                    btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(
                        rejection_comment=comment,
                        manager_approval_status='not_submitted',
                        f_nd_b_submission=status,
                        submiting_time=timezone.now()
                    )
                    messages.success(request, "Sent back to merchant.")
                else:
                    btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(
                        rejection_comment=comment,
                        f_nd_b_submission = 'back_to_f_nd_b',
                        submiting_time=timezone.now()
                    )
                    back_to_back_models.BTBPayments.objects.filter(payment_request=btb_payment_request_obj).update(is_payment_done=False)
                    messages.success(request, "Sent back to FnB.")
                return redirect(f"{reverse('payment-index')}?next=archived")
            else:
                messages.error(request, "Invalid remark form.")

        elif action in ["save"]:
            

            fnb_form = back_to_back_forms.FnbDocArchivedBTBPaymentUpdateForm(request.POST,instance=btb_paymant_obj)
            fnb_valid = fnb_form.is_valid()

            if  fnb_valid:
                form = fnb_form.save(commit=False)
                form.save()
                btb_opening_request_models.BtbPaymentRequests.objects.filter(id=pk).update(f_nd_b_submission='doc_approved_management')
              
                messages.success(request, "✅ Both Document Checklist and BTB Info have been successfully submitted to Management.")
                return redirect(f"{reverse('payment-index')}?next=archived")
            else:
                messages.error(request, "BTB Info form has errors.")


    items_in_consignments = []
    for item in payment_breakdown_obj:
        items_in_consignments.append(btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown=item.pi_breakdown))
 
    context = {
        "get_obj": btb_payment_request_obj,
        "payment_breakdown_obj": payment_breakdown_obj,
        "pi_details": pi_details,
        "doc_obj": doc_obj,
        "fnb_form": fnb_form,
        "back_to_merchant_form":back_to_merchant_form,
        'items_in_consignments':items_in_consignments
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_payment/doc_archived.html', context)

@login_required
def btb_payment_create_view(request):
    if request.user.is_superuser == True:
        form = back_to_back_forms.BTBPaymentForms()

        form.fields['payment_request'].queryset=btb_opening_request_models.BtbPaymentRequests.objects.filter(btb_payment_req__isnull=True,f_nd_b_submission='submitted')
        if request.method == 'POST':
            form = back_to_back_forms.BTBPaymentForms(request.POST)
            if form.is_valid():
                btb_instance = form.save(commit=False)
                pi=form.cleaned_data['payment_request'].pi
                btb_instance.old_payment_pi=pi
                btb_instance.save()
                messages.success(request, "BTB Payments Created Successfully!!!")
                return redirect('payment-index')
            else:
                print("Errors", form.errors)
        
        
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/create.html', context)

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')

    # Dept Admin
    
    if user_obj.user_type == 'dept_admin':
        form = back_to_back_forms.DeptAdminBTBPaymentForms(user_obj=user_obj)
        form.fields['payment_request'].queryset=btb_opening_request_models.BtbPaymentRequests.objects.filter(btb_payment_req__isnull=True,f_nd_b_submission='submitted')
        if request.method == "POST":
            form = back_to_back_forms.DeptAdminBTBPaymentForms(request.POST, user_obj=user_obj)
            if form.is_valid():
                btb_instance = form.save(commit=False)
                pi=form.cleaned_data['payment_request'].pi
                btb_instance.old_payment_pi=pi
                btb_instance.save()

                messages.success(request, "BTB Payments Created Successfully!!!")
                return redirect('payment-index')
            else:
                print(form.errors)
        context={
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')




@login_required
def old_btb_payment_create_view(request):
    if request.user.is_superuser == True:
        form = back_to_back_forms.OldBTBPaymentForms()
        PaymentRequestBreakdownFormset = modelformset_factory(files_models.BacklogPIBreakdown, form=btb_opening_request_forms.PaymentRequestBreakdownForm,extra=0)
        pi_material_formset = PaymentRequestBreakdownFormset(prefix='pi_material_formset')
        form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.none()
        form.fields['pi'].queryset = files_models.BacklogPI.objects.none()
        if request.method == 'POST':
            action = request.POST.get('action')
            file_id = request.POST.get('file')
            supplier = request.POST.get('supplier')
            btb_lc = request.POST.get('btb_lc')
            is_payment_done = request.POST.get('is_payment_done')
            lcs_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc).values_list('old_request', flat=True)

            form = back_to_back_forms.OldBTBPaymentForms(request.POST)
            pi_material_formset = PaymentRequestBreakdownFormset(request.POST,prefix='pi_material_formset')
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(parent_file__id=file_id, supplier=supplier)
            form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(id__in=list(lcs_obj), management_status='Approved', btb_lc_file_old_pi__isnull=False)
            if form.is_valid() and pi_material_formset.is_valid():
                bl_date = form.cleaned_data.get('bl_date')
                good_rcv_date = form.cleaned_data.get('good_rcv_date')
                doc_rcv_date = form.cleaned_data.get('doc_rcv_date')
                expected_doc_release_date = form.cleaned_data.get('expected_doc_release_date')
                try:
                    with transaction.atomic():
                        pis = form.cleaned_data['pi']
                        btb_instance = form.save(commit=False) 
                        
                        if action == 'save':
                            payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.create(
                                f_nd_b_submission='received_by_f_nd_b',
                                is_fnb_created = True
                            )
                        else:
                            if bl_date is None and good_rcv_date is None and doc_rcv_date is None and expected_doc_release_date is None:
                                messages.warning(request, "Please fill up the payment info from.")
                                context = {
                                    'form': form,
                                    'pi_material_formset': pi_material_formset,
                                }
                                return render(request, 'f_nd_b_app/back_to_back/btb_payment/old_btb_payment_create.html', context)
                            
                            payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.create(
                                f_nd_b_submission='submitted_for_doc_approvals',
                                is_fnb_created = True
                            )

                        btb_opening_request_models.BTBPaymentDocumentChecklists.objects.create(
                            payment_request=payment_request_obj
                        )

                        for pi in pis:
                            btb_opening_request_models.BtbPaymentPIs.objects.create(
                                payment_request=payment_request_obj,
                                pi=pi
                            )
                        
                        has_material_entry = False
                        for material_form in pi_material_formset:
                            if(material_form.cleaned_data.get('rcv_qty') is not None and material_form.cleaned_data.get('consignment_value') is not None):
                                has_material_entry = True
                                break
                        if not has_material_entry:
                            messages.error(request, "Please add at least one item in materials.")
                            return redirect("old-btb-payment-create")

                        for form in pi_material_formset:
                            if form.cleaned_data['rcv_qty'] is not None and form.cleaned_data['consignment_value'] is not None:
                                if hasattr(form, 'balance_alert'):
                                    btb_opening_request_models.BTBPaymentBreakdown.objects.create(payment_request=payment_request_obj,pi_breakdown = form.cleaned_data['id'], received_qty = form.cleaned_data['rcv_qty'], consignment_value = form.cleaned_data['consignment_value'], is_overruled = True)
                                    messages.warning(request, form.balance_alert)
                                else:
                                    btb_opening_request_models.BTBPaymentBreakdown.objects.create(payment_request=payment_request_obj,pi_breakdown = form.cleaned_data['id'], received_qty = form.cleaned_data['rcv_qty'], consignment_value = form.cleaned_data['consignment_value'])

                        btb_instance.payment_request = payment_request_obj
                        btb_instance.is_fnb_created = True
                        btb_instance.save()
                        if is_payment_done:
                            messages.success(request, "BTB Payments Done Successfully!!!")
                        else:
                            messages.success(request, "BTB Payments Created Successfully!!!")
                        if action == 'save':
                            return redirect(f"{reverse('payment-index')}?next=doc-receiving")
                        else:
                            return redirect(f"{reverse('payment-index')}?next=doc-approval")
                except:
                    print(form.errors)
                    messages.error(request, "Payments Request is not created")
            else:
                for pi_form in pi_material_formset:
                    for field, errors in pi_form.errors.items():
                        for error in errors:
                            messages.error(request, f"{error}")
                print("Errors", pi_material_formset.errors)
        
        
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/old_btb_payment_create.html', context)

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')

    # Dept Admin
    
    if user_obj.user_type == 'dept_admin':
        form = back_to_back_forms.OldBTBPaymentForms()
        PaymentRequestBreakdownFormset = modelformset_factory(files_models.BacklogPIBreakdown, form=btb_opening_request_forms.PaymentRequestBreakdownForm,extra=0)
        pi_material_formset = PaymentRequestBreakdownFormset(prefix='pi_material_formset')
        form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.none()
        form.fields['pi'].queryset = files_models.BacklogPI.objects.none()
        if request.method == 'POST':
            action = request.POST.get('action')
            file_id = request.POST.get('file')
            supplier = request.POST.get('supplier')
            btb_lc = request.POST.get('btb_lc')
            is_payment_done = request.POST.get('is_payment_done')
            lcs_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc).values_list('old_request', flat=True)

            form = back_to_back_forms.OldBTBPaymentForms(request.POST)
            pi_material_formset = PaymentRequestBreakdownFormset(request.POST,prefix='pi_material_formset')
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(parent_file__id=file_id, supplier=supplier)
            form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(id__in=list(lcs_obj), management_status='Approved', btb_lc_file_old_pi__isnull=False)
            if form.is_valid() and pi_material_formset.is_valid():
                bl_date = form.cleaned_data.get('bl_date')
                good_rcv_date = form.cleaned_data.get('good_rcv_date')
                doc_rcv_date = form.cleaned_data.get('doc_rcv_date')
                expected_doc_release_date = form.cleaned_data.get('expected_doc_release_date')
                try:
                    with transaction.atomic():
                        pis = form.cleaned_data['pi']
                        btb_instance = form.save(commit=False) 
                        
                        if action == 'save':
                            payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.create(
                                f_nd_b_submission='received_by_f_nd_b',
                                is_fnb_created = True
                            )
                        else:
                            if bl_date is None and good_rcv_date is None and doc_rcv_date is None and expected_doc_release_date is None:
                                messages.warning(request, "Please fill up the payment info from.")
                                context = {
                                    'form': form,
                                    'user_obj': user_obj,
                                    'pi_material_formset': pi_material_formset,
                                }
                                return render(request, 'f_nd_b_app/back_to_back/btb_payment/old_btb_payment_create.html', context)
                            payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.create(
                                f_nd_b_submission='submitted_for_doc_approvals',
                                is_fnb_created = True
                            )

                        btb_opening_request_models.BTBPaymentDocumentChecklists.objects.create(
                            payment_request=payment_request_obj
                        )

                        for pi in pis:
                            btb_opening_request_models.BtbPaymentPIs.objects.create(
                                payment_request=payment_request_obj,
                                pi=pi
                            )

                        has_material_entry = False
                        for material_form in pi_material_formset:
                            if(material_form.cleaned_data.get('rcv_qty') is not None and material_form.cleaned_data.get('consignment_value') is not None):
                                has_material_entry = True
                                break
                        if not has_material_entry:
                            messages.error(request, "Please add at least one item in materials.")
                            return redirect("old-btb-payment-create")

                        for form in pi_material_formset:
                            if form.cleaned_data['rcv_qty'] is not None and form.cleaned_data['consignment_value'] is not None:
                                if hasattr(form, 'balance_alert'):
                                    btb_opening_request_models.BTBPaymentBreakdown.objects.create(payment_request=payment_request_obj,pi_breakdown = form.cleaned_data['id'], received_qty = form.cleaned_data['rcv_qty'], consignment_value = form.cleaned_data['consignment_value'], is_overruled = True)
                                    messages.warning(request, form.balance_alert)
                                else:
                                    btb_opening_request_models.BTBPaymentBreakdown.objects.create(payment_request=payment_request_obj,pi_breakdown = form.cleaned_data['id'], received_qty = form.cleaned_data['rcv_qty'], consignment_value = form.cleaned_data['consignment_value'])

                        btb_instance.payment_request=payment_request_obj
                        btb_instance.is_fnb_created = True
                        btb_instance.save()
                        if is_payment_done:
                            messages.success(request, "BTB Payments Done Successfully!!!")
                        else:
                            messages.success(request, "BTB Payments Created Successfully!!!")

                        if action == 'save':
                            return redirect(f"{reverse('payment-index')}?next=doc-receiving")
                        else:
                            return redirect(f"{reverse('payment-index')}?next=doc-approval")
                        
                except Exception as e:
                    print(f"Error: {str(e)}")
                    messages.error(request, "Payments Request is not created")
            else:
                for pi_form in pi_material_formset:
                    for field, errors in pi_form.errors.items():
                        for error in errors:
                            messages.error(request, f"{error}")
                print("Errors", form.errors)
        context={
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/old_btb_payment_create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def old_btb_payment_update_view(request, pk):
    if request.user.is_superuser == True:
        get_obj = get_object_or_404(btb_opening_request_models.BtbPaymentRequests, id=pk)
        payment_request_obj = get_obj
        payment_obj = back_to_back_models.BTBPayments.objects.get(payment_request=get_obj.id)
        breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=payment_request_obj)
        pi_details = btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=get_obj)

        form = back_to_back_forms.OldBTBPaymentUpdateForms(instance=payment_obj)
        # lcs_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=get_obj.btb_lc).values_list('old_request', flat=True)
        # form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(id__in=list(lcs_obj), management_status='Approved', btb_lc_file_old_pi__isnull=False)
        # form.fields['pi'].initial = files_models.BacklogPI.objects.filter(id__in=list(lcs_obj), management_status='Approved', btb_lc_file_old_pi__isnull=False)

        if request.method == 'POST':
            form = back_to_back_forms.OldBTBPaymentUpdateForms(request.POST, instance=payment_obj)
            
            if form.is_valid():
                is_payment_done = form.cleaned_data.get('is_payment_done')
                try:
                    with transaction.atomic():
                        btb_instance = form.save(commit=False)                     
                        
                        btb_instance.payment_request = payment_request_obj
                        btb_instance.btb_lc = get_obj.btb_lc
                        # btb_instance.is_fnb_created = True
                        btb_instance.save()
                        if is_payment_done:
                            messages.success(request, "BTB Payments Done Successfully!!!")
                        else:
                            messages.success(request, "BTB Payments Updated Successfully!!!")
                        return redirect(f"{reverse('payment-index')}?next=doc-receiving")
                except:
                    print(form.errors)
                    messages.error(request, "Payments Request is not updated")
            else:
                print("Errors", form.errors)
        
        
        context = {
            'form': form,
            'get_obj': get_obj,
            'pi_details': pi_details,
            'breakdown_obj': breakdown_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/old_payment_update.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        get_obj = get_object_or_404(btb_opening_request_models.BtbPaymentRequests, id=pk)
        payment_request_obj = get_obj
        payment_obj = back_to_back_models.BTBPayments.objects.get(payment_request=get_obj.id)
        breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=payment_request_obj)
        pi_details = btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=get_obj)

        form = back_to_back_forms.OldBTBPaymentUpdateForms(instance=payment_obj)
        # lcs_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=get_obj.btb_lc).values_list('old_request', flat=True)
        # form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(id__in=list(lcs_obj), management_status='Approved', btb_lc_file_old_pi__isnull=False)
        # form.fields['pi'].initial = files_models.BacklogPI.objects.filter(id__in=list(lcs_obj), management_status='Approved', btb_lc_file_old_pi__isnull=False)

        if request.method == 'POST':
            form = back_to_back_forms.OldBTBPaymentUpdateForms(request.POST, instance=payment_obj)
            
            if form.is_valid():
                is_payment_done = form.cleaned_data.get('is_payment_done')
                try:
                    with transaction.atomic():
                        btb_instance = form.save(commit=False)                     
                        
                        btb_instance.payment_request = payment_request_obj
                        btb_instance.btb_lc = get_obj.btb_lc
                        # btb_instance.is_fnb_created = True
                        btb_instance.save()
                        if is_payment_done:
                            messages.success(request, "BTB Payments Done Successfully!!!")
                        else:
                            messages.success(request, "BTB Payments Updated Successfully!!!")
                        return redirect(f"{reverse('payment-index')}?next=doc-receiving")
                except:
                    print(form.errors)
                    messages.error(request, "Payments Request is not updated")
            else:
                print("Errors", form.errors)
        
        
        context = {
            'form': form,
            'get_obj': get_obj,
            'pi_details': pi_details,
            'breakdown_obj': breakdown_obj,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/old_payment_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def old_btb_payment_delete_view(request, pk):
    try:
        with transaction.atomic():
            get_obj = get_object_or_404(back_to_back_models.BTBPayments, payment_request_id=pk)
            payment_request_obj = get_obj.payment_request
            btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=payment_request_obj).delete()
            btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=get_obj.payment_request).delete()
            get_obj.delete()
            btb_opening_request_models.BtbPaymentRequests.objects.filter(id=get_obj.payment_request.id).delete()
            messages.success(request, "BTB Payments Deleted Successfully!!!")
            return redirect(f"{reverse('payment-index')}?next=doc-receiving")
    except Exception as e:
        messages.error(request, f"Delete is not possible.{str(e)}")
        return redirect(f"{reverse('payment-index')}?next=doc-receiving")


    


@login_required
def old_payment_material_details_update_view(request, pk):
    if request.user.is_superuser == True:
        get_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.get(id=pk)
        btb_payment_obj = back_to_back_models.BTBPayments.objects.filter(payment_request=get_obj.payment_request).first()
        form = back_to_back_forms.oldPaymentMaterialsUpdateForm(instance=get_obj)
        if request.method == "POST":
            form = back_to_back_forms.oldPaymentMaterialsUpdateForm(request.POST, instance=get_obj)
            if form.is_valid():
                try:
                    with transaction.atomic():
                        form.save()
                        total_acceptance_value = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=get_obj.payment_request).aggregate(total=Sum('consignment_value'))['total'] or 0
                        btb_payment_obj.acceptance_value = total_acceptance_value
                        btb_payment_obj.save(update_fields=['acceptance_value'])

                        messages.success(request, "Value Updated Successfully!!!")
                        return redirect("old_btb_payment_update", pk=get_obj.payment_request.id)
                except Exception as e:
                    messages.error(request, f"Errors: {str(e)}")
            else:
                print(form.errors)
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/old_materials_update.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        get_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.get(id=pk)
        btb_payment_obj = back_to_back_models.BTBPayments.objects.filter(payment_request=get_obj.payment_request).first()
        print("obj", btb_payment_obj)
        form = back_to_back_forms.oldPaymentMaterialsUpdateForm(instance=get_obj)
        if request.method == "POST":
            form = back_to_back_forms.oldPaymentMaterialsUpdateForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                total_acceptance_value = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=get_obj.payment_request).aggregate(total=Sum('consignment_value'))['total'] or 0
                btb_payment_obj.acceptance_value = total_acceptance_value
                btb_payment_obj.save(update_fields=['acceptance_value'])
                
                messages.success(request, "Value Updated Successfully!!!")
                return redirect("old_btb_payment_update", pk=get_obj.payment_request.id)
            else:
                print(form.errors)
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/old_materials_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def add_old_payment_materials_view(request, pk):
    if request.user.is_superuser == True:
        obj = get_object_or_404(btb_opening_request_models.BtbPaymentRequests, id=pk)
        get_obj = get_object_or_404(back_to_back_models.BTBPayments, payment_request=obj)
        
        print("obj", get_obj.old_payment_pi)
        pi_ids = btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=pk).values_list('pi', flat=True)

        lcs_obj = files_models.BacklogPI.objects.filter(id__in=list(pi_ids)).values_list('id', flat=True)



        PaymentRequestBreakdownFormset = modelformset_factory(
            files_models.BacklogPIBreakdown,
            form=btb_opening_request_forms.PaymentRequestBreakdownForm,
            extra=0
        )

        if request.method == "POST":
            form = back_to_back_forms.AddoldPaymentMaterialsForm(request.POST, lcs_obj=lcs_obj)
            pi_material_formset = PaymentRequestBreakdownFormset(request.POST, prefix='pi_material_formset')
            
            if form.is_valid() and pi_material_formset.is_valid():
                if not any(
                    form.cleaned_data.get('rcv_qty') is not None and
                    form.cleaned_data.get('consignment_value') is not None
                    for form in pi_material_formset.forms 
                ):
                    messages.error(request, "Form Error!! Please Enter Receive Quantity and Consignment Value.")
                else:
                    try:
                        with transaction.atomic():
                            pis = form.cleaned_data['pi']
                            for pi in pis:
                                exists = btb_opening_request_models.BtbPaymentPIs.objects.filter(
                                    payment_request=get_obj.payment_request,
                                    pi=pi
                                ).exists()
                                if not exists:
                                    btb_opening_request_models.BtbPaymentPIs.objects.create(
                                        payment_request=get_obj.payment_request,
                                        pi=pi
                                    )

                            for material_form in pi_material_formset:
                                if material_form.cleaned_data.get('rcv_qty') is not None and material_form.cleaned_data.get('consignment_value') is not None:
                                    if hasattr(material_form, 'balance_alert'):
                                        btb_opening_request_models.BTBPaymentBreakdown.objects.create(
                                            payment_request=get_obj.payment_request,
                                            pi_breakdown=material_form.cleaned_data['id'],
                                            received_qty=material_form.cleaned_data['rcv_qty'],
                                            consignment_value=material_form.cleaned_data['consignment_value'],
                                            is_overruled=True
                                        )
                                        messages.warning(request, material_form.balance_alert)
                                    else:
                                        btb_opening_request_models.BTBPaymentBreakdown.objects.create(
                                            payment_request=get_obj.payment_request,
                                            pi_breakdown=material_form.cleaned_data['id'],
                                            received_qty=material_form.cleaned_data['rcv_qty'],
                                            consignment_value=material_form.cleaned_data['consignment_value']
                                        )

                            acceptance_value = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=get_obj.payment_request).aggregate(total=Sum('consignment_value'))['total'] or 0
                            back_to_back_models.BTBPayments.objects.update(acceptance_value=acceptance_value)

                            messages.success(request, "Materials Added Successfully!!!")
                            return redirect('old_btb_payment_update',pk)

                    except Exception as e:
                        print("ERROR:", e)
                        messages.error(request, "Payments Request is not created")
            else:
                for pi_form in pi_material_formset:
                    for field, errors in pi_form.errors.items():
                        for error in errors:
                            messages.error(request, f"{error}")
                print(form.errors)
        else:
            form = back_to_back_forms.AddoldPaymentMaterialsForm(lcs_obj=lcs_obj)

        context = {
            'form': form,
            'get_obj': get_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/add_old_material.html', context)

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        obj = get_object_or_404(btb_opening_request_models.BtbPaymentRequests, id=pk)
        get_obj = get_object_or_404(back_to_back_models.BTBPayments, payment_request=obj)
        
        print("obj", get_obj.old_payment_pi)
        pi_ids = btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=pk).values_list('pi', flat=True)

        lcs_obj = files_models.BacklogPI.objects.filter(id__in=list(pi_ids)).values_list('id', flat=True)

        PaymentRequestBreakdownFormset = modelformset_factory(
            files_models.BacklogPIBreakdown,
            form=btb_opening_request_forms.PaymentRequestBreakdownForm,
            extra=0
        )

        if request.method == "POST":
            form = back_to_back_forms.AddoldPaymentMaterialsForm(request.POST, lcs_obj=lcs_obj)
            pi_material_formset = PaymentRequestBreakdownFormset(request.POST, prefix='pi_material_formset')
            
            if form.is_valid() and pi_material_formset.is_valid():
                if not any(
                    form.cleaned_data.get('rcv_qty') is not None and
                    form.cleaned_data.get('consignment_value') is not None
                    for form in pi_material_formset.forms 
                ):
                    messages.error(request, "Form Error!! Please Enter Receive Quantity and Consignment Value.")
                else:
                    try:
                        with transaction.atomic():
                            pis = form.cleaned_data['pi']
                            for pi in pis:
                                exists = btb_opening_request_models.BtbPaymentPIs.objects.filter(
                                    payment_request=get_obj.payment_request,
                                    pi=pi
                                ).exists()
                                if not exists:
                                    btb_opening_request_models.BtbPaymentPIs.objects.create(
                                        payment_request=get_obj.payment_request,
                                        pi=pi
                                    )

                            for material_form in pi_material_formset:
                                if material_form.cleaned_data.get('rcv_qty') is not None and material_form.cleaned_data.get('consignment_value') is not None:
                                    if hasattr(material_form, 'balance_alert'):
                                        btb_opening_request_models.BTBPaymentBreakdown.objects.create(
                                            payment_request=get_obj.payment_request,
                                            pi_breakdown=material_form.cleaned_data['id'],
                                            received_qty=material_form.cleaned_data['rcv_qty'],
                                            consignment_value=material_form.cleaned_data['consignment_value'],
                                            is_overruled=True
                                        )
                                        messages.warning(request, material_form.balance_alert)
                                    else:
                                        btb_opening_request_models.BTBPaymentBreakdown.objects.create(
                                            payment_request=get_obj.payment_request,
                                            pi_breakdown=material_form.cleaned_data['id'],
                                            received_qty=material_form.cleaned_data['rcv_qty'],
                                            consignment_value=material_form.cleaned_data['consignment_value']
                                        )

                            acceptance_value = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=get_obj.payment_request).aggregate(total=Sum('consignment_value'))['total'] or 0
                            back_to_back_models.BTBPayments.objects.update(acceptance_value=acceptance_value)

                            messages.success(request, "Materials Added Successfully!!!")
                            return redirect('old_btb_payment_update',pk)

                    except Exception as e:
                        print("ERROR:", e)
                        messages.error(request, "Payments Request is not created")
            else:
                for pi_form in pi_material_formset:
                    for field, errors in pi_form.errors.items():
                        for error in errors:
                            messages.error(request, f"{error}")
                print(form.errors)
        else:
            form = back_to_back_forms.AddoldPaymentMaterialsForm(lcs_obj=lcs_obj)

        context = {
            'form': form,
            'get_obj': get_obj,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/add_old_material.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def old_payment_materials_delete_view(request, pk):
    if request.user.is_superuser == True:
        try:
            breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.get(id=pk)
            payment_request = breakdown_obj.payment_request
            pi_breakdown = breakdown_obj.pi_breakdown

            related_pi = pi_breakdown.pi
            deleted_value = breakdown_obj.consignment_value or 0
            breakdown_obj.delete()

            remaining_breakdown = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi=related_pi, payment_request=payment_request)
            if not remaining_breakdown.exists():
                btb_payment_pi_obj = btb_opening_request_models.BtbPaymentPIs.objects.filter(pi=related_pi, payment_request=payment_request).first()
                if btb_payment_pi_obj:
                    btb_payment_pi_obj.delete()
                    btb_payment_obj = back_to_back_models.BTBPayments.objects.filter(payment_request=payment_request).delete()
                    breakdown_obj.payment_request.delete()
                    messages.success(request, "Material is deleted successfully!!!")
                    return redirect(f"{reverse('payment-index')}?next=doc-receiving")
            btb_payment_obj = back_to_back_models.BTBPayments.objects.filter(payment_request=payment_request).first()
            if btb_payment_obj:
                total_value = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=payment_request).aggregate(total=Sum('consignment_value'))['total'] or 0
                btb_payment_obj.acceptance_value = total_value
                btb_payment_obj.save(update_fields=['acceptance_value'])

            messages.success(request, "Material is deleted successfully!!!")
            return redirect("old_btb_payment_update", pk=breakdown_obj.payment_request.pk)
        
        except:
            messages.error(request, "Delete is not possible")
            return redirect("old_btb_payment_update", pk=breakdown_obj.payment_request.pk)
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        try:
            breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.get(id=pk)
            payment_request = breakdown_obj.payment_request
            pi_breakdown = breakdown_obj.pi_breakdown

            related_pi = pi_breakdown.pi
            deleted_value = breakdown_obj.consignment_value or 0
            breakdown_obj.delete()

            remaining_breakdown = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi=related_pi, payment_request=payment_request)
            if not remaining_breakdown.exists():
                btb_payment_pi_obj = btb_opening_request_models.BtbPaymentPIs.objects.filter(pi=related_pi, payment_request=payment_request).first()
                if btb_payment_pi_obj:
                    btb_payment_pi_obj.delete()
                    btb_payment_obj = back_to_back_models.BTBPayments.objects.filter(payment_request=payment_request).delete()
                    breakdown_obj.payment_request.delete()
                    messages.success(request, "Material is deleted successfully!!!")
                    return redirect(f"{reverse('payment-index')}?next=doc-receiving")
            
            btb_payment_obj = back_to_back_models.BTBPayments.objects.filter(payment_request=payment_request).first()
            if btb_payment_obj:
                total_value = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=payment_request).aggregate(total=Sum('consignment_value'))['total'] or 0
                btb_payment_obj.acceptance_value = total_value
                btb_payment_obj.save(update_fields=['acceptance_value'])
                
            messages.success(request, "Material is deleted successfully!!!")
            return redirect("old_btb_payment_update", pk=breakdown_obj.payment_request.pk)
        
        except:
            messages.error(request, "Delete is not possible")
            return redirect("old_btb_payment_update", pk=breakdown_obj.payment_request.pk)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')    












#ajax call
@login_required
def btb_lc_payment_archived_search(request):
    search_id = request.GET.get('search_id')

    if request.user.is_superuser:
        btb_payments = (
            back_to_back_models.BTBPayments.objects.filter(
                payment_request__old_pi__pi_no__icontains=search_id, is_payment_done=True
            ) |
            back_to_back_models.BTBPayments.objects.filter(
                btb_lc__finance_file__name__icontains=search_id, is_payment_done=True
            ) |
            back_to_back_models.BTBPayments.objects.filter(
                btb_lc__lc_no__icontains=search_id, is_payment_done=True
            ) |
            back_to_back_models.BTBPayments.objects.filter(
                btb_lc__supplier__supplier_type__icontains=search_id, is_payment_done=True
            ) |
            back_to_back_models.BTBPayments.objects.filter(
                btb_lc__supplier__supplier_name__icontains=search_id, is_payment_done=True
            )
        ).order_by('-id')

        context = {'payments': btb_payments}
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/ajax/payment_archived.html', context)

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')

    if user_obj.user_type == "dept_admin":
        dept = user_obj.department
        btb_payments = (
            back_to_back_models.BTBPayments.objects.filter(
                btb_lc__finance_file__name__icontains=search_id,
                btb_lc__finance_file__department=dept,
                is_payment_done=True
            ) |
            back_to_back_models.BTBPayments.objects.filter(
                btb_lc__lc_no__icontains=search_id,
                btb_lc__finance_file__department=dept,
                is_payment_done=True
            ) |
            back_to_back_models.BTBPayments.objects.filter(
                btb_lc__supplier__supplier_type__icontains=search_id,
                btb_lc__finance_file__department=dept,
                is_payment_done=True
            ) |
            back_to_back_models.BTBPayments.objects.filter(
                btb_lc__supplier__supplier_name__icontains=search_id,
                btb_lc__finance_file__department=dept,
                is_payment_done=True
            )
        ).order_by('-id')

        context = {'payments': btb_payments}
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/ajax/payment_archived.html', context)

#ajax call
@login_required
def btb_lc_payment_search(request):
    if request.user.is_superuser:
        search_id = request.GET.get('search_id')
        btb_payments = back_to_back_models.BTBPayments.objects.filter(
            Q(btb_lc__finance_file__name__icontains=search_id) & Q(is_payment_done=False) |
            Q(btb_lc__lc_no__icontains=search_id) & Q(is_payment_done=False) |
            Q(btb_lc__supplier__supplier_type__icontains=search_id) & Q(is_payment_done=False) |
            Q(btb_lc__supplier__supplier_name__icontains=search_id) & Q(is_payment_done=False)
        ).order_by('-id')
        btb_payments = btb_payments.filter(is_payment_done=False)
        context = {'payments': btb_payments}
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/ajax/btb_payment_search.html', context)

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')

    if user_obj.user_type == "dept_admin":
        search_id = request.GET.get('search_id')
        dept = user_obj.department

        btb_payments = back_to_back_models.BTBPayments.objects.filter(
            Q(btb_lc__finance_file__name__icontains=search_id, btb_lc__finance_file__department=dept, is_payment_done=False) |
            Q(btb_lc__lc_no__icontains=search_id, btb_lc__finance_file__department=dept, is_payment_done=False) |
            Q(btb_lc__supplier__supplier_type__icontains=search_id, btb_lc__finance_file__department=dept, is_payment_done=False) |
            Q(btb_lc__supplier__supplier_name__icontains=search_id, btb_lc__finance_file__department=dept, is_payment_done=False)
        ).order_by('-id')
        btb_payments = btb_payments.filter(is_payment_done=False)
        context = {'payments': btb_payments}
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/ajax/btb_payment_search.html', context)
    

@login_required
def btb_lc_load_from_payment_request(request):
    btb_payment_request_id = request.GET.get('requestID')
    print("btb", btb_payment_request_id)
    pi_id=btb_opening_request_models.BtbPaymentRequests.objects.get(id=btb_payment_request_id)
    pi_id_list=back_to_back_models.LCOpenedRequests.objects.filter(old_request=pi_id.pi).values_list('btb_lc', flat=True)
    btb_lc = back_to_back_models.BTBLCs.objects.filter(id__in=list(pi_id_list))
    print("btb_lc", btb_lc)
    context = {
        'btb_lc':btb_lc
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_payment/ajax/load_btb_lc.html', context)

@login_required
def btb_lc_load_from_old_pi_payment(request):
    old_pi_payment_pi_id = request.GET.get('requestID')
    
    
    btb_lc = back_to_back_models.LCOpenedRequests.objects.filter(old_request__id=old_pi_payment_pi_id).first()
    context = {
        'btb_lc':btb_lc
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_payment/ajax/load_btb_lc_from_old_pi.html', context)


@login_required
def btb_lc_information_load(request):
    
    lc_id = int(request.GET.get('lcID'))
    print('lc_id ',lc_id )
    payment_request = int(request.GET.get('requestID'))
    

    lc = back_to_back_models.BTBLCs.objects.get(id=lc_id)
    pi_id=btb_opening_request_models.BtbPaymentRequests.objects.get(id=payment_request)
    # btb_payment_request = btb_opening_request_models.BtbPaymentRequests.objects.get(id=payment_request)
    pi = back_to_back_models.LCOpenedRequests.objects.get(old_request=pi_id.pi)


    context = {
        'lc':lc,
        'pi':pi,
        'btb_payment_request': pi
    }
    
    return render(request, 'f_nd_b_app/back_to_back/btb_payment/ajax/btb_lc_information_load.html',context )


@login_required
def dummy_btb_lc_create_view(request):
    if request.user.is_superuser == True:
        form = back_to_back_forms.DummyBTBLCForm()
        if request.method =="POST":
            form = back_to_back_forms.DummyBTBLCForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "BTB Added Successfully!!!")
                return redirect("dummy_btb_lc_index")

        context ={
            'form':form
        }
        return render(request, 'f_nd_b_app/back_to_back/dummy_btb/create.html',context )
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    # Dept Admin
    if user_obj.user_type == 'dept_admin':
        form = back_to_back_forms.DeptAdminDummyBTBLCForm(user_obj=user_obj)
        if request.method =="POST":
            form = back_to_back_forms.DeptAdminDummyBTBLCForm(request.POST, user_obj=user_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "BTB Added Successfully!!!")
                return redirect("dummy_btb_lc_index")

        context ={
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/dummy_btb/create.html',context )
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

def ajax_dummy_btb_lc_search(request):
    search_id = request.GET.get('search_id', '').strip()
    search_words = search_id.split()
    if request.user.is_superuser == True:
        for words in search_words:
            dummy_btb_lcs = back_to_back_models.DummyBTBLCs.objects.filter(file__name__icontains=words)|back_to_back_models.DummyBTBLCs.objects.filter(head__icontains=words)|back_to_back_models.DummyBTBLCs.objects.filter(supplier__supplier_name__icontains=words).order_by('-id')
        print("dummyLcList:", dummy_btb_lcs)
        context={
            'dummy_btb_lcs': dummy_btb_lcs
        }
        return render(request, 'f_nd_b_app/back_to_back/dummy_btb/search.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        for words in search_words:
            dummy_btb_lcs = back_to_back_models.DummyBTBLCs.objects.filter(file__name__icontains=words, file__department=user_obj.department)|back_to_back_models.DummyBTBLCs.objects.filter(head__icontains=words, file__department=user_obj.department)|back_to_back_models.DummyBTBLCs.objects.filter(supplier__supplier_name__icontains=words, file__department=user_obj.department).order_by('-id')
            print("dummyLcList:", dummy_btb_lcs)
            context={
                'dummy_btb_lcs': dummy_btb_lcs
            }
            return render(request, 'f_nd_b_app/back_to_back/dummy_btb/search.html', context)



@login_required
def dummy_btb_lc_index_view(request):
    if request.user.is_superuser == True:
        dummy_lcs = back_to_back_models.DummyBTBLCs.objects.all().order_by("-id")
        context ={
            'dummy_btb_lcs':dummy_lcs
        }
        return render(request, 'f_nd_b_app/back_to_back/dummy_btb/index.html',context )
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    #Dept Admin

    if user_obj.user_type == 'dept_admin':
        dummy_lcs = back_to_back_models.DummyBTBLCs.objects.filter(file__department = user_obj.department).order_by('-id')
        context={
            'dummy_btb_lcs': dummy_lcs
        }
        return render(request, 'f_nd_b_app/back_to_back/dummy_btb/index.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def agent_commission_btb_lc_create_view(request):
    if request.user.is_superuser == True:
        form = back_to_back_forms.AgentCommissionBTBLCForm()
        if request.method =="POST":
            form = back_to_back_forms.AgentCommissionBTBLCForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Commission BTB added successfully!!!")
                return redirect("agent_commission_btb_lc_index")

        context ={
            'form': form
        }
        return render(request, 'f_nd_b_app/back_to_back/agent_commission_btb/create.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        form = back_to_back_forms.DeptAdminAgentCommissionBTBLCForm(user_obj=user_obj)
        if request.method == "POST":
            form = back_to_back_forms.DeptAdminAgentCommissionBTBLCForm(request.POST, user_obj=user_obj)
            if form.is_valid():
                form.save()

                messages.success(request, "Commission BTB added successfully!!!")
                return redirect("agent_commission_btb_lc_index")
            else:
                print(form.errors)
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/agent_commission_btb/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
def ajax_agent_commission_search(request):
    if request.user.is_superuser == True:
        search_id = request.GET.get('search_id','').strip()
        search_words = search_id.split()
        for words in search_words:
            agent_commission_lcs = back_to_back_models.AgentCommissionBTBLCs.objects.filter(file__name__icontains=words)|back_to_back_models.AgentCommissionBTBLCs.objects.filter(file_budget__budget__name__icontains=words)|back_to_back_models.AgentCommissionBTBLCs.objects.filter(payment_mode__icontains=words)|back_to_back_models.AgentCommissionBTBLCs.objects.filter(agent__icontains=words).order_by('-id')
        context={
            'agent_commission_lcs': agent_commission_lcs
        }
        return render(request, 'f_nd_b_app/back_to_back/agent_commission_btb/search.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        search_id = request.GET.get('search_id','').strip()
        search_words = search_id.split()
        for words in search_words:
            agent_commission_lcs = (
                back_to_back_models.AgentCommissionBTBLCs.objects.filter(
                    file__name__icontains=words,
                    file__department=user_obj.department
                    )|
                back_to_back_models.AgentCommissionBTBLCs.objects.filter(
                    file_budget__budget__name__icontains=words,
                    file__department=user_obj.department
                    )|
                back_to_back_models.AgentCommissionBTBLCs.objects.filter(
                    payment_mode__icontains=words,
                    file__department=user_obj.department
                    )|
                back_to_back_models.AgentCommissionBTBLCs.objects.filter(
                    agent__icontains=words,
                    file__department=user_obj.department
                    ).order_by('-id')
            )
        context={
            'agent_commission_lcs': agent_commission_lcs
        }
        return render(request, 'f_nd_b_app/back_to_back/agent_commission_btb/search.html', context)
    
@login_required
def agent_commission_btb_lc_index_view(request):
    if request.user.is_superuser == True:
        agent_commission_lcs = back_to_back_models.AgentCommissionBTBLCs.objects.all().order_by("-id")
        context ={
            'agent_commission_lcs':agent_commission_lcs
        }
        return render(request, 'f_nd_b_app/back_to_back/agent_commission_btb/index.html',context )
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        agent_commission_lcs = back_to_back_models.AgentCommissionBTBLCs.objects.filter(file__department=user_obj.department).order_by('-id')
        context={
            'agent_commission_lcs': agent_commission_lcs
        }
        return render(request, 'f_nd_b_app/back_to_back/agent_commission_btb/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def cash_payment_create_view(request,btb_opening_pis_cash):
    if request.user.is_superuser == True:
        if not btb_opening_pis_cash:
            messages.error(request, "No PI selected.")
            return redirect('btb_lc_index')
        btb_opening_pis_cash_pi_list = [int(id_str) for id_str in btb_opening_pis_cash.split(',') if id_str.isdigit()]
        supplier_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_cash_pi_list).values_list('supplier', flat=True).distinct()
        total_value=0
        pi_obj=files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_cash_pi_list)
        for pi in pi_obj:
            total_value+=pi.pi_value
        form = back_to_back_forms.CashPaymentForm()
        form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id__in=list(supplier_ids))
        form.fields['value_dollar'].initial = total_value
        if request.method =="POST":
            form = back_to_back_forms.CashPaymentForm(request.POST)
            if form.is_valid():
                form = form.save(commit=False)
                form.supplier=supplier_models.Suppliers.objects.get(id__in=list(supplier_ids))
                form.save()
                for pi in pi_obj:
                    back_to_back_models.CashPaymentPI.objects.create(cash_payment=form,pi=pi)
                messages.success(request, "Cash Payment Added Successfully!!!")
                return redirect("cash_payment_index")
            else:
                print(form.errors)
        context ={
            'form':form,
            'pi_obj':pi_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/cash_payments/create.html',context )
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        if not btb_opening_pis_cash:
            messages.error(request, "No PI selected.")
            return redirect('btb_lc_index')
        btb_opening_pis_cash_pi_list = [int(id_str) for id_str in btb_opening_pis_cash.split(',') if id_str.isdigit()]
        supplier_ids = files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_cash_pi_list).values_list('supplier', flat=True).distinct()
        total_value=0
        pi_obj=files_models.BacklogPI.objects.filter(id__in=btb_opening_pis_cash_pi_list)
        for pi in pi_obj:
            total_value+=pi.pi_value
        form = back_to_back_forms.DeptAdminCashPaymentForm(user_obj=user_obj)
        form.fields['supplier'].initial = supplier_models.Suppliers.objects.get(id__in=list(supplier_ids))
        form.fields['value_dollar'].initial = total_value
        if request.method =="POST":
            form = back_to_back_forms.DeptAdminCashPaymentForm(request.POST, user_obj=user_obj)
            if form.is_valid():
                form = form.save(commit=False)
                form.supplier=supplier_models.Suppliers.objects.get(id__in=list(supplier_ids))
                form.save()
                for pi in pi_obj:
                    back_to_back_models.CashPaymentPI.objects.create(cash_payment=form,pi=pi)
                messages.success(request, "Cash Payment Added Successfully!!!")
                return redirect("cash_payment_index")
            else:
                print(form.errors)
        context ={
            'form':form,
            'user_obj': user_obj,
            'pi_obj':pi_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/cash_payments/create.html',context )
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

def ajax_cash_payment_search(request):
    search_id = request.GET.get('search_id', '').strip()
    search_words = search_id.split()
    if request.user.is_superuser == True:
        for words in search_words:
            cash_payments = back_to_back_models.CashPayments.objects.filter(payment_mode__icontains=words)|back_to_back_models.CashPayments.objects.filter(supplier__supplier_name__icontains=words)|back_to_back_models.CashPayments.objects.filter(payment_mode__icontains=words).order_by('-id')
        context={
            'cash_payments': cash_payments
        }
        return render(request, 'f_nd_b_app/back_to_back/cash_payments/search.html', context)

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        for words in search_words:
            cash_payments = (
                back_to_back_models.CashPayments.objects.filter(
                    supplier__supplier_name__icontains=words,
               
                    )|
                back_to_back_models.CashPayments.objects.filter(
                    payment_mode__icontains=words,
                 
                )|
                back_to_back_models.CashPayments.objects.filter(
                    payment_mode__icontains=words,
                   
                    ).order_by('-id')
            )
        context={
            'cash_payments': cash_payments
        }
        return render(request, 'f_nd_b_app/back_to_back/cash_payments/search.html', context)

@login_required
def cash_payment_index_view(request):
    if request.user.is_superuser == True:
        cash_payments = back_to_back_models.CashPayments.objects.all().order_by("-id")
        context ={
            'cash_payments':cash_payments
        }
        return render(request, 'f_nd_b_app/back_to_back/cash_payments/index.html',context )
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        cash_payments = back_to_back_models.CashPayments.objects.all().order_by("-id")
        context ={
            'cash_payments':cash_payments
        }
        return render(request, 'f_nd_b_app/back_to_back/cash_payments/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


# Office Head Update and Delete

@login_required
def office_head_update_views(request, pk):
    if request.user.is_superuser == True:
        get_obj = back_to_back_models.DummyBTBLCs.objects.get(id=pk)
        form = back_to_back_forms.DummyBTBLCUpdateForm(instance=get_obj)
        if request.method == "POST":
            form = back_to_back_forms.DummyBTBLCUpdateForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()

                messages.success(request, 'Dummy BTB Updated Successfully!!!')
                return redirect('dummy_btb_lc_index')
            else:
                print(form.errors)
        context={
            'form': form
        }
        return render(request, 'f_nd_b_app/back_to_back/dummy_btb/update.html', context)

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    # Dept admin

    if user_obj.user_type == 'dept_admin':
        get_obj = back_to_back_models.DummyBTBLCs.objects.get(id=pk)
        form = back_to_back_forms.DeptAdminDummyBTBLCUpdateForm(instance=get_obj, user_obj=user_obj)
        if request.method == "POST":
            form = back_to_back_forms.DeptAdminDummyBTBLCUpdateForm(request.POST, instance=get_obj, user_obj=user_obj)
            if form.is_valid():
                form.save()

                messages.success(request, 'Dummy BTB Updated Successfully!!!')
                return redirect('dummy_btb_lc_index')
            else:
                print(form.errors)
        context={
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/dummy_btb/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def office_head_delete_views(request, pk):
    if request.user.is_superuser == True:
        try:
            selected_obj = back_to_back_models.DummyBTBLCs.objects.get(id=pk)
            selected_obj.delete()

            messages.success(request, "BTB Head Deleted Successfully!!!")
            return redirect("dummy_btb_lc_index")
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect('dummy_btb_lc_index')
        
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        try:
            selected_obj = back_to_back_models.DummyBTBLCs.objects.get(id=pk)
            selected_obj.delete()

            messages.success(request, "BTB Head Deleted Successfully!!!")
            return redirect("dummy_btb_lc_index")
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect('dummy_btb_lc_index')
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

# Agent commission BTB LCs Update and Delete

@login_required
def agent_commission_update_views(request, pk):
    if request.user.is_superuser == True:
        get_obj = back_to_back_models.AgentCommissionBTBLCs.objects.get(id=pk)
        form = back_to_back_forms.AgentCommissionBTBLCUpdateForm(instance=get_obj)
        if request.method == "POST":
            form = back_to_back_forms.AgentCommissionBTBLCUpdateForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()

                messages.success(request, "Agent Commission Updated Successfully!!!")
                return redirect('agent_commission_btb_lc_index')
            else:
                print(form.errors)
        context = {
            'form': form
        }
        return render(request, 'f_nd_b_app/back_to_back/agent_commission_btb/update.html',context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        get_obj = back_to_back_models.AgentCommissionBTBLCs.objects.get(id=pk)
        form = back_to_back_forms.DeptAdminAgentCommissionBTBLCUpdateForm(instance=get_obj, user_obj=user_obj)
        if request.method == "POST":
            form = back_to_back_forms.DeptAdminAgentCommissionBTBLCUpdateForm(request.POST, instance=get_obj, user_obj=user_obj)
            if form.is_valid():
                form.save()

                messages.success(request, "Agent Commission Updated Successfully!!!")
                return redirect('agent_commission_btb_lc_index')
            else:
                print(form.errors)
        context = {
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/agent_commission_btb/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')       




@login_required
def agent_commission_delete_views(request, pk):
    if request.user.is_superuser == True:
        try:
            selected_obj = back_to_back_models.AgentCommissionBTBLCs.objects.get(id=pk)
            selected_obj.delete()

            messages.success(request, "Agent Commission Deleted Successfully!!!")
            return redirect('agent_commission_btb_lc_index')
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect('agent_commission_btb_lc_index')
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        try:
            selected_obj = back_to_back_models.AgentCommissionBTBLCs.objects.get(id=pk)
            selected_obj.delete()

            messages.success(request, "Agent Commission Deleted Successfully!!!")
            return redirect('agent_commission_btb_lc_index')
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect('agent_commission_btb_lc_index')

# BTB Payment Update and Delete

@login_required
def btb_payment_update_views(request, pk):
    if request.user.is_superuser == True:
        get_obj = back_to_back_models.BTBPayments.objects.get(id=pk)
        if get_obj.old_payment_pi == None:
            form = back_to_back_forms.BTBPaymentUpdateForm(instance=get_obj)
            if request.method == "POST":
                form = back_to_back_forms.BTBPaymentUpdateForm(request.POST, instance=get_obj)
                if form.is_valid():
                    form.save()

                    messages.success(request, "BTB Payments Updated Successfully!!!")
                    return redirect("payment-index")
                else:
                    print(form.errors)
            context={
                'form': form,
                'get_obj':get_obj
            }
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/update.html', context)
        else:
            form = back_to_back_forms.OldBTBPaymentUpdateForms(instance=get_obj)
            if request.method == "POST":
                form = back_to_back_forms.OldBTBPaymentUpdateForms(request.POST, instance=get_obj)
                if form.is_valid():
                    form.save()

                    messages.success(request, "BTB Payments Updated Successfully!!!")
                    return redirect("payment-index")
                else:
                    print(form.errors)
            context={
                'form': form,
                'get_obj':get_obj
            }
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/update.html', context)
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        get_obj = back_to_back_models.BTBPayments.objects.get(id=pk)
        if get_obj.old_payment_pi == None:
            form = back_to_back_forms.DeptAdminBTBPaymentUpdateForm(instance=get_obj, user_obj=user_obj)
            if request.method == "POST":
                form = back_to_back_forms.DeptAdminBTBPaymentUpdateForm(request.POST, instance=get_obj, user_obj=user_obj)
                if form.is_valid():
                    form.save()

                    messages.success(request, "BTB Payments Updated Successfully!!!")
                    return redirect("payment-index")
                else:
                    print(form.errors)
            context={
                'form': form,
                'user_obj': user_obj,
                'get_obj':get_obj
            }
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/update.html', context)
        else:
            form = back_to_back_forms.OldDeptAdminBTBPaymentUpdateForms(instance=get_obj, user_obj=user_obj)
            if request.method == "POST":
                form = back_to_back_forms.OldDeptAdminBTBPaymentUpdateForms(request.POST, instance=get_obj, user_obj=user_obj)
                if form.is_valid():
                    form.save()

                    messages.success(request, "BTB Payments Updated Successfully!!!")
                    return redirect("payment-index")
                else:
                    print(form.errors)
            context={
                'form': form,
                'user_obj': user_obj,
                'get_obj':get_obj
            }
            return render(request, 'f_nd_b_app/back_to_back/btb_payment/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def btb_payment_delete_view(request, pk):
    if request.user.is_superuser == True:
        try:
            selected_obj = back_to_back_models.BTBPayments.objects.filter(id=pk)
            selected_obj.delete()

            messages.success(request, "BTB Payment Deleted Successfully!!!")
            return redirect("payment-index")
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect("payment-index")
        
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        try:
            selected_obj = back_to_back_models.BTBPayments.objects.filter(id=pk)
            selected_obj.delete()

            messages.success(request, "BTB Payment Deleted Successfully!!!")
            return redirect("payment-index")
        except:
            messages.error(request, "Delete is not Possible.")
            return redirect("payment-index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

# Cash Payment Update and Delete

@login_required
def cash_payment_update_view(request, pk):
    if request.user.is_superuser == True:
        get_obj = back_to_back_models.CashPayments.objects.get(id=pk)
        pi_obj=back_to_back_models.CashPaymentPI.objects.filter(cash_payment=get_obj)
        form = back_to_back_forms.CashPaymentUpdateForm(instance=get_obj)
        if request.method == "POST":
            form = back_to_back_forms.CashPaymentUpdateForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()

                messages.success(request, "Cash Payment Updated Successfully!!!")
                return redirect("cash_payment_index")
            else:
                print(form.errors)
        context={
            'form': form,
            'pi_obj':pi_obj,
            'get_obj':get_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/cash_payments/update.html', context)

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        get_obj = back_to_back_models.CashPayments.objects.get(id=pk)
        pi_obj=back_to_back_models.CashPaymentPI.objects.filter(cash_payment=get_obj)
        form = back_to_back_forms.DeptAdminCashPaymentUpdateForm(instance=get_obj, user_obj=user_obj)

        if request.method == "POST":
            form = back_to_back_forms.DeptAdminCashPaymentUpdateForm(request.POST, instance=get_obj, user_obj=user_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Cash Payment Updated Successfully!!!")
                return redirect("cash_payment_index")
            else:
                print(form.errors)
        context={
            'form': form,
            'user_obj': user_obj,
            'pi_obj':pi_obj,
            'get_obj':get_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/cash_payments/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def cash_payment_delete_view(request, pk):
    if request.user.is_superuser == True:
        try:
            selected_obj = back_to_back_models.CashPayments.objects.get(id=pk)
            selected_obj.delete()

            messages.success(request, "Cash Payments Deleted Successfully!!!")
            return redirect("cash_payment_index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("cash_payment_index")
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        try:
            selected_obj = back_to_back_models.CashPayments.objects.get(id=pk)
            selected_obj.delete()

            messages.success(request, "Cash Payments Deleted Successfully!!!")
            return redirect("cash_payment_index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("cash_payment_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
@login_required
def cash_payment_pi_delete_view(request, pk,id):
    if request.user.is_superuser == True:
        try:
            obj=back_to_back_models.CashPaymentPI.objects.filter(cash_payment__id=id)
            if len(obj) !=1:
                selected_obj = back_to_back_models.CashPaymentPI.objects.get(id=pk)
                selected_obj.delete()

                messages.success(request, "Cash Payments PI Deleted Successfully!!!")
                return redirect("cash_payment_update", pk=id)
            elif len(obj) == 1:
                selected_obj = back_to_back_models.CashPaymentPI.objects.get(id=pk)
                selected_obj.delete()
                back_to_back_models.CashPayments.objects.filter(id=id).delete()
                messages.success(request, "Cash Payments Deleted Successfully!!!")
                return redirect("cash_payment_index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("cash_payment_index")
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "dept_admin":
        try:
            obj=back_to_back_models.CashPaymentPI.objects.filter(cash_payment__id=id)
            if len(obj) !=1:
                selected_obj = back_to_back_models.CashPaymentPI.objects.get(id=pk)
                selected_obj.delete()

                messages.success(request, "Cash Payments PI Deleted Successfully!!!")
                return redirect("cash_payment_update", pk=id)
            elif len(obj) == 1:
                selected_obj = back_to_back_models.CashPaymentPI.objects.get(id=pk)
                selected_obj.delete()
                back_to_back_models.CashPayments.objects.filter(id=id).delete()
                messages.success(request, "Cash Payments Deleted Successfully!!!")
                return redirect("cash_payment_index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("cash_payment_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def cash_payment_pi_add_view(request, pk):
    get_obj = back_to_back_models.CashPayments.objects.get(id=pk)
    print('asdscds')
    if request.method == "POST":
        form = back_to_back_forms.CashPaymentPIAddForm(request.POST)
        form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(
            supplier=get_obj.supplier,
            payment_type='cash',cash_payment_old_pi__isnull=True,
        )
        if form.is_valid():
            cash_payment_pi = form.save(commit=False)
            cash_payment_pi.cash_payment = get_obj  # link to CashPayments
            cash_payment_pi.save()
            messages.success(request, "Cash Payments PI ADD Successfully!!!")
            return redirect("cash_payment_index")  # adjust URL name
    else:
        form = back_to_back_forms.CashPaymentPIAddForm()
        form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(
            supplier=get_obj.supplier,
            payment_type='cash',cash_payment_old_pi__isnull=True,
        )

    context = {
        "form": form,
        "cash_payment": get_obj,
    }
    return render(request, 'f_nd_b_app/back_to_back/cash_payments/single_pi_add.html', context)

@login_required
def btb_lc_open_request_update_view(request, pk):
    if request.user.is_superuser == True:
        lc_request_obj = back_to_back_models.LCOpenedRequests.objects.get(id=pk)
        form = back_to_back_forms.LCOpenedRequestsUpdateForms(instance = lc_request_obj)
        btb_request_obj=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=lc_request_obj.btb_lc.supplier.id)
        temp=[]
        for item in btb_request_obj:
            # if item.file_name == lc_request_obj.btb_lc.parent_file:
                temp.append(item.id)
        form.fields['request'].queryset=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=lc_request_obj.btb_lc.supplier.id,id__in=list(temp))
        form.fields['old_request'].queryset=files_models.BacklogPI.objects.filter(supplier__id=lc_request_obj.btb_lc.supplier.id,management_status="Approved")
        form.fields['new_parent_budget'].queryset=files_models.FileBudgets.objects.all()
        form.fields['new_finance_budget'].queryset=files_models.FileBudgets.objects.all()
        form.fields['old_parent_budget'].queryset=files_models.BacklogBudgets.objects.all()
        form.fields['old_finance_budget'].queryset=files_models.BacklogBudgets.objects.all()
        if request.method == "POST":
            form = back_to_back_forms.LCOpenedRequestsUpdateForms(request.POST, instance=lc_request_obj)
            if form.is_valid():
                try:
                    with transaction.atomic():
                        lc_request = form.save(commit=False)
                        new_pi = form.cleaned_data['request']
                        old_pi = form.cleaned_data['old_request']
                        new_parent_budget = form.cleaned_data['new_parent_budget']
                        old_parent_budget = form.cleaned_data['old_parent_budget']
                        new_finance_budget = form.cleaned_data['new_finance_budget']
                        old_finance_budget = form.cleaned_data['old_finance_budget']
                        if new_pi is not None and old_pi is not None:
                            messages.error(request, "only One PI insert!!!")
                            return redirect('lc_open_request_update', pk)
                        elif new_parent_budget is not None and old_parent_budget is not None:
                            messages.error(request, "only One parent budget insert!!!")
                            return redirect('lc_open_request_update', pk)
                        elif new_finance_budget is not None and old_finance_budget is not None:
                            messages.error(request, "only One finance budget insert!!!")
                            return redirect('lc_open_request_update', pk)
                        else:
                            lc_request.created_date = datetime.today()
                            lc_request.create_by_user = request.user
                            lc_request.save()      
                            messages.success(request, "BTB LC PI Updated Successfully!!!")
                            return redirect('btb_lc_amendments_details', lc_request_obj.btb_lc.id)
                except IntegrityError as e:
                    messages.error(request, f'Error in updating BTB LC. Error: {e}')
                    print("IntegrityError: ", e)
            else:
                print(form.errors)
        context = {
            'form': form,
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/ammendments_pi_update.html', context)
    

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    # Dept admin

    if user_obj.user_type == "dept_admin":
        lc_request_obj = back_to_back_models.LCOpenedRequests.objects.get(id=pk)
        form = back_to_back_forms.LCOpenedRequestsUpdateForms(instance = lc_request_obj)
        btb_request_obj=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=lc_request_obj.btb_lc.supplier.id)
        temp=[]
        for item in btb_request_obj:
            # if item.file_name == lc_request_obj.btb_lc.parent_file:
                temp.append(item.id)
        form.fields['request'].queryset=btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=lc_request_obj.btb_lc.supplier.id,id__in=list(temp))
        form.fields['old_request'].queryset=files_models.BacklogPI.objects.filter(supplier__id=lc_request_obj.btb_lc.supplier.id,management_status="Approved")
        form.fields['new_parent_budget'].queryset=files_models.FileBudgets.objects.all()
        form.fields['new_finance_budget'].queryset=files_models.FileBudgets.objects.all()
        form.fields['old_parent_budget'].queryset=files_models.BacklogBudgets.objects.all()
        form.fields['old_finance_budget'].queryset=files_models.BacklogBudgets.objects.all()
        if request.method == "POST":
            form = back_to_back_forms.LCOpenedRequestsUpdateForms(request.POST, instance=lc_request_obj)
            if form.is_valid():
                try:
                    with transaction.atomic():
                        lc_request = form.save(commit=False)
                        new_pi = form.cleaned_data['request']
                        old_pi = form.cleaned_data['old_request']
                        new_parent_budget = form.cleaned_data['new_parent_budget']
                        old_parent_budget = form.cleaned_data['old_parent_budget']
                        new_finance_budget = form.cleaned_data['new_finance_budget']
                        old_finance_budget = form.cleaned_data['old_finance_budget']
                        if new_pi is not None and old_pi is not None:
                            messages.error(request, "only One PI insert!!!")
                            return redirect('lc_open_request_update', pk)
                        elif new_parent_budget is not None and old_parent_budget is not None:
                            messages.error(request, "only One parent budget insert!!!")
                            return redirect('lc_open_request_update', pk)
                        elif new_finance_budget is not None and old_finance_budget is not None:
                            messages.error(request, "only One finance budget insert!!!")
                            return redirect('lc_open_request_update', pk)
                        else:
                            lc_request.created_date = datetime.today()
                            lc_request.create_by_user = request.user
                            lc_request.save()      
                            messages.success(request, "BTB LC PI Updated Successfully!!!")
                            return redirect('btb_lc_amendments_details', lc_request_obj.btb_lc.id)
                except IntegrityError as e:
                    messages.error(request, f'Error in updating BTB LC. Error: {e}')
                    print("IntegrityError: ", e)
            else:
                print(form.errors)
        context = {
            'form': form,
            'user_obj':user_obj
        }
        return render(request, 'f_nd_b_app/back_to_back/btb_lc/ammendments_pi_update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



# @login_required
# def old_btb_payment_upload_view(request):
#     if request.method == "POST":
#         form = back_to_back_forms.FileUploadForm(request.POST, request.FILES)
#         if form.is_valid():
#             excel_file = request.FILES["file"]

#             # Validate file type
#             if not (excel_file.name.endswith('.xls') or excel_file.name.endswith('.xlsx')):
#                 messages.error(request, "Invalid file format. Please upload an Excel file.")
#                 return redirect("upload_page")  # Redirect back to upload page

#             try:
#                 df = pd.read_excel(excel_file, engine='openpyxl')

#                 for _, row in df.iterrows():
#                     print(row)
#                     try:
#                         btb_lc_instance = back_to_back_models.BTBLCs.objects.get(lc_no=row['btb_lc'])  

#                         # Convert date fields safely
#                         def safe_date(value):
#                             if pd.notna(value):
#                                 return pd.to_datetime(value, errors='coerce').date()  # Converts to date only
#                             return None
#                         def clean_currency(value):
#                             if isinstance(value, str):
#                                 return float(value.replace("$", "").replace(",", "").strip()) if value.replace("$", "").replace(",", "").strip().isdigit() else 0
#                             return float(value) if pd.notna(value) else 0
#                         back_to_back_models.BTBPayments.objects.create(
#                         btb_lc=btb_lc_instance,
#                         acceptance_date=safe_date(row.get('acceptance_date')),
#                         acceptance_value=clean_currency(row.get('acceptance_value')),
#                         maturity_date=safe_date(row.get('maturity_date')),
#                         maturity_value=clean_currency(row.get('maturity_value')),
#                         payment_value=clean_currency(row.get('payment_value')),
#                         bl_date=safe_date(row.get('bl_date')),
#                         good_rcv_date=safe_date(row.get('good_rcv_date')),
#                         doc_rcv_date=safe_date(row.get('doc_rcv_date')),
#                         due_date=safe_date(row.get('due_date')),
#                         payment_date=safe_date(row.get('payment_date')),
#                         remarks=row.get('remarks', ""),
#                         rcv_con_qty=row.get('rcv_con_qty', 0),
#                         rcv_con_value=clean_currency(row.get('rcv_con_value')),
#                        )
#                     except back_to_back_models.BTBLCs.DoesNotExist:
#                         messages.warning(request, f"BTBLCs with ID {row['btb_lc_id']} not found. Skipping row.")
#                         continue  
#                     except Exception as e:
#                         messages.error(request, f"Error processing row {row.to_dict()}: {e}")
#                         continue  

#                 messages.success(request, "File uploaded and processed successfully.")
#                 return redirect("old-btb-payment-Upload")  

#             except Exception as e:
#                 messages.error(request, f"Error reading file: {e}")
#                 return redirect("old-btb-payment-Upload")  

#     else:
#         form = back_to_back_forms.FileUploadForm()

#     context = {'form': form}
#     return render(request, 'f_nd_b_app/back_to_back/btb_payment/upload.html', context)

@login_required
def old_btb_payment_upload_view(request):
    if request.method == "POST":
        form = back_to_back_forms.FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            excel_file = request.FILES["file"]

            # Validate file type
            if not (excel_file.name.endswith('.xls') or excel_file.name.endswith('.xlsx')):
                messages.error(request, "Invalid file format. Please upload an Excel file.")
                return redirect("upload_page")  # Redirect back to upload page
            def safe_date(value):
                return pd.to_datetime(value, errors='coerce') if pd.notna(value) else None

            def clean_currency(value):
                if pd.isna(value):  # Check for NaN or missing values
                    return 0
                if isinstance(value, str):
                    # Remove special characters like "$" and ",", then try to convert to float
                    cleaned_value = value.replace("$", "").replace(",", "").strip()
                    return float(cleaned_value) if cleaned_value.isdigit() else 0
                return float(value) if pd.notna(value) else 0
            df = pd.read_excel(excel_file, engine='openpyxl',dtype={'btb_lc': str})

            for _, row in df.iterrows():
                btb_lc_id = row.get('btb_lc')
                print('btb_lc_id',row.get('rcv_con_qty'))
                try:
                    btb_lc_instance = back_to_back_models.BTBLCs.objects.get(lc_no=str(btb_lc_id)) 
                    lc_obj=back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc_instance).first()
                    print('btb_lc_instance',btb_lc_instance)
                    print(safe_date(row.get('acceptance_date')))

                    back_to_back_models.BTBPayments.objects.create(
                            btb_lc=btb_lc_instance,
                            old_payment_pi=lc_obj.old_request,
                            acceptance_date=safe_date(row.get('acceptance_date')),
                            acceptance_value=row.get('acceptance_value',0),
                            maturity_date=safe_date(row.get('maturity_date')),
                            maturity_value=clean_currency(row.get('maturity_value')),
                            payment_value=clean_currency(row.get('payment_value')),
                            bl_date=safe_date(row.get('bl_date')),
                            # good_rcv_date=safe_date(row.get('good_rcv_date')),
                            doc_rcv_date=safe_date(row.get('doc_rcv_date')),
                            due_date=safe_date(row.get('due_date')),
                            payment_date=safe_date(row.get('payment_date')),
                            remarks=row.get('remarks', ""),
                            rcv_con_qty=row.get('rcv_con_qty', 0),
                            rcv_con_value=row.get('rcv_con_value',0),
                            is_payment_done=True
                        )
                except back_to_back_models.BTBLCs.DoesNotExist:
                        messages.warning(request, f"BTBLCs with ID {btb_lc_id} not found. Skipping row.")
                        continue  
            messages.success(request, "File uploaded and processed successfully.")
            return redirect("old-btb-payment-Upload")  

            # except Exception as e:
            #     messages.error(request, f"Error reading file: {e}")
            #     return redirect("old-btb-payment-Upload")  

    else:
        form = back_to_back_forms.FileUploadForm()

    context = {'form': form}
    return render(request, 'f_nd_b_app/back_to_back/btb_payment/upload.html', context)


@login_required
def btb_payment_file_wise_delete_views(request):
    if request.user.is_superuser == True:
        form = back_to_back_forms.BtbPaymentDeleteForm()
        form.fields['file'].queryset=files_models.Files.objects.all()
        if request.method == "POST":
            form = back_to_back_forms.BtbPaymentDeleteForm(request.POST)
            form.fields['file'].queryset=files_models.Files.objects.all()
            if form.is_valid():
                file = form.cleaned_data['file']
            deleted_count, _ = back_to_back_models.BTBPayments.objects.filter(
                btb_lc__parent_file=file
            ).delete()

            if deleted_count:
                messages.success(request, f'{deleted_count} BTB Payment(s) deleted successfully.')
            else:
                messages.info(request, 'No BTB Payments found for the selected file.')
            return redirect('payment-index')
        context = {'form':form}
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/delete.html', context)
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    print('user_obj',user_obj)
    if user_obj.user_type == "dept_admin":
        form = back_to_back_forms.BtbPaymentDeleteForm()
        form.fields['file'].queryset=files_models.Files.objects.filter(department=user_obj.department)
        if request.method == "POST":
            form = back_to_back_forms.BtbPaymentDeleteForm(request.POST)
            form.fields['file'].queryset=files_models.Files.objects.filter(department=user_obj.department)
            if form.is_valid():
                file = form.cleaned_data['file']

            deleted_count, _ = back_to_back_models.BTBPayments.objects.filter(
                btb_lc__parent_file=file
            ).delete()

            if deleted_count:
                messages.success(request, f'{deleted_count} BTB Payment(s) deleted successfully.')
            else:
                messages.info(request, 'No BTB Payments found for the selected file.')
            return redirect('payment-index')
        context = {'form':form}
        return render(request, 'f_nd_b_app/back_to_back/btb_payment/delete.html', context)
    

@login_required
def btb_forwording_letter_print_view(request, pk):
    get_obj = back_to_back_models.BTBLCs.objects.get(id=pk)
    address = (
        str(get_obj.parent_file.beneficiary_company.company.section_address or '') + ', ' +
        str(get_obj.parent_file.beneficiary_company.company.thana if get_obj.parent_file.beneficiary_company.company.thana else '') + ', ' +
        str(get_obj.parent_file.beneficiary_company.company.district if get_obj.parent_file.beneficiary_company.company.district else '')
    )
    context = {
        'get_obj': get_obj,
        'address': address,
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_lc/forwording_letter.html', context)

@login_required
def amendment_forwording_letter_print_view(request, pk):
    print()
    amendment_obj=back_to_back_models.BTBLCAmendments.objects.get(id=pk)
    print('amendment_obj',amendment_obj)
    get_obj = back_to_back_models.BTBLCs.objects.get(id=amendment_obj.btb_lc.id)
    address = (
        str(get_obj.parent_file.beneficiary_company.company.section_address or '') + ', ' +
        str(get_obj.parent_file.beneficiary_company.company.thana if get_obj.parent_file.beneficiary_company.company.thana else '') + ', ' +
        str(get_obj.parent_file.beneficiary_company.company.district if get_obj.parent_file.beneficiary_company.company.district else '')
    )
    lc_value=get_obj.value_without_amendments
    without_this_amendment_obj=back_to_back_models.BTBLCAmendments.objects.filter(btb_lc__id=amendment_obj.btb_lc.id,id__lt=pk)
    for item in without_this_amendment_obj:
        lc_value+=item.value
    amendment_pi_obj=back_to_back_models.LCOpenedRequests.objects.filter(btb_ammendment=amendment_obj, btb_lc=get_obj)
    context = {
        'get_obj': get_obj,
        'address': address,
        'amendment_obj':amendment_obj,
        'lc_value':lc_value,
        'total_lc_value':lc_value+amendment_obj.value,
        'amendment_pi_obj':amendment_pi_obj,
    }
    return render(request, 'f_nd_b_app/back_to_back/btb_lc/amendment_letter.html', context)

@login_required
def bank_report_view(request, pk):
    get_obj = back_to_back_models.BTBLCs.objects.get(id=pk)
    address = (
        str(get_obj.parent_file.beneficiary_company.company.section_address or '') + ', ' +
        str(get_obj.parent_file.beneficiary_company.company.thana if get_obj.parent_file.beneficiary_company.company.thana else '') + ', ' +
        str(get_obj.parent_file.beneficiary_company.company.district if get_obj.parent_file.beneficiary_company.company.district else '')
    )
    lc_type = get_obj.lc_type
    if lc_type == 'local':
        via = 'Road'
    else:
        via = "Air/Sea"
    context = {
        'get_obj': get_obj,
        'address': address,
        'via': via,
    }
    return render(request, 'f_nd_b_app/report/bank_report.html', context)




def btb_document_print_view(request,id):
    amendments = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc__id = id)
    context = {
        'btb_id':id,
        'amendments':amendments
    }
    return render(request,'f_nd_b_app/back_to_back/btb_lc/btb_document_print.html',context)