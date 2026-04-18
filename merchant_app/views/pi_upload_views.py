from ..forms import pi_upload_forms
from django.shortcuts import render,redirect, get_object_or_404
from merchant_app.models import procurement_models,fabric_models,merchant_team_models,accessory_models,wash_models, supplier_models,merchant_team_user_models,pi_upload_models,sales_contract_models,budget_models
from django.contrib.auth.decorators import login_required
from django.db.models import Sum,F
from django.shortcuts import redirect
from django.db import transaction
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from f_nd_b_app.models import files_models
from django.contrib import messages
from . import global_function
from django.http import HttpResponse
from datetime import date
from django.http import JsonResponse
from django.db import IntegrityError
from django.db.models import Q
from f_nd_b_app.models import files_models
from django.forms import modelformset_factory
from f_nd_b_app.forms import pi_forms
@login_required
def booking_load(request):
    budget = request.GET.getlist('budget[]')
    bookings = procurement_models.Bookings.objects.filter(budget__id__in=list(budget))
    context = {
       'bookings': bookings
    }
    return render(request, 'merchant_app/pi/booking_load.html', context)
@login_required
def sales_contract_load(request):
    budget = request.GET.getlist('budget[]')
    sales_contract_id = sales_contract_models.SalesContractBudgets.objects.filter(budget__id__in=list(budget)).values_list('sales_contract',flat=True)
    sales_contract=sales_contract_models.BuyerSalesContracts.objects.filter(id__in=list(sales_contract_id))
    if request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        sales_contract=sales_contract_models.BuyerSalesContracts.objects.filter(id__in=list(sales_contract_id),team__id__in=list(teams))
    context = {
       'sales_contract': sales_contract
    }
    return render(request, 'merchant_app/pi/sales_contract.html', context)

@login_required
def booking_item_load(request):
    booking= request.GET.getlist('booking[]')
    fabric_item_obj=procurement_models.FabricBookingsSpecification.objects.filter(fabric_booking__bookings__id__in=list(booking))
    FabricFormset = modelformset_factory(procurement_models.FabricBookingsSpecification, form=pi_upload_forms.SuperUserCreateFabricBookingPIForm, extra=0)
    fabric_formset = FabricFormset(queryset=fabric_item_obj,prefix='fabric_formset')
    accessory_item_obj=procurement_models.AccessoryBookingsSpecification.objects.filter(accessory_booking__bookings__id__in=list(booking))
    AccessoryFormset = modelformset_factory(procurement_models.AccessoryBookingsSpecification, form=pi_upload_forms.SuperUserCreateAccessoryBookingPIForm, extra=0)
    accessory_formset = AccessoryFormset(queryset=accessory_item_obj,prefix='accessory_formset')
    wash_obj=procurement_models.WashBookings.objects.filter(bookings__id__in=list(booking)).exclude(quantity=None)
    WashFormset=modelformset_factory(procurement_models.WashBookings,form=pi_upload_forms.SuperUserCreateWashBookingPIForm,extra=0)
    wash_formset=WashFormset(queryset=wash_obj,prefix='wash_formset')
    print_obj=procurement_models.PrintBookings.objects.filter(bookings__id__in=list(booking)).exclude(quantity=None)
    PrintFormset=modelformset_factory(procurement_models.PrintBookings,form=pi_upload_forms.SuperUserCreatePrintBookingPIForm,extra=0)
    print_formset=PrintFormset(queryset=print_obj,prefix='print_formset')
    Embroidery_obj=procurement_models.EmbroideryBookings.objects.filter(bookings__id__in=list(booking)).exclude(quantity=None)
    EmbroideryFormset=modelformset_factory(procurement_models.EmbroideryBookings,form=pi_upload_forms.SuperUserCreateFabricBookingPIForm,extra=0)
    embroidery_formset=EmbroideryFormset(queryset=Embroidery_obj,prefix='embroidery_formset')
    context = {
       'fabric_item_obj': fabric_item_obj,
       'FabricFormset':fabric_formset,
       'AccessoryFormset':accessory_formset,
       'WashFormset':wash_formset,
       'PrintFormset':print_formset,
       'EmbroideryFormset':embroidery_formset,
       'wash_obj':wash_obj,
       'print_obj':print_obj,
       'Embroidery_obj':Embroidery_obj

    }
    return render(request, 'merchant_app/pi/booking_item_load.html', context)

@login_required
def pi_upload_create_views(request):
    

    form=pi_upload_forms.SuperUserPiUploadForm()
    if request.user.is_superuser == True:
        form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved").order_by('-id')
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved").order_by('-id')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved").order_by('-id')
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",team__id__in=list(teams)).order_by('-id')
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(id__in=list(teams))
    FabricFormset = modelformset_factory(procurement_models.FabricBookingsSpecification, form=pi_upload_forms.SuperUserCreateFabricBookingPIForm, extra=0)
    fabric_formset = FabricFormset(queryset=procurement_models.FabricBookingsSpecification.objects.none(),prefix='fabric_formset')
    AccessoryFormset = modelformset_factory(procurement_models.AccessoryBookingsSpecification, form=pi_upload_forms.SuperUserCreateAccessoryBookingPIForm, extra=0)
    accessory_formset = AccessoryFormset(queryset=procurement_models.AccessoryBookingsSpecification.objects.none(),prefix='accessory_formset')
    WashFormset=modelformset_factory(procurement_models.WashBookings,form=pi_upload_forms.SuperUserCreateWashBookingPIForm,extra=0)
    wash_formset=WashFormset(queryset=procurement_models.WashBookings.objects.none(),prefix='wash_formset')
    PrintFormset=modelformset_factory(procurement_models.PrintBookings,form=pi_upload_forms.SuperUserCreatePrintBookingPIForm,extra=0)
    print_formset=PrintFormset(queryset=procurement_models.PrintBookings.objects.none(),prefix='print_formset')
    EmbroideryFormset=modelformset_factory(procurement_models.EmbroideryBookings,form=pi_upload_forms.SuperUserCreateEmbroideryBookingPIForm,extra=0)
    embroidery_formset=EmbroideryFormset(queryset=procurement_models.EmbroideryBookings.objects.none(),prefix='embroidery_formset')
    if request.method == "POST":
        form=pi_upload_forms.SuperUserPiUploadForm(request.POST,request.FILES)
        fabric_formset = FabricFormset(request.POST,prefix='fabric_formset')
        accessory_formset = AccessoryFormset(request.POST,prefix='accessory_formset')
        wash_formset=WashFormset(request.POST,prefix='wash_formset')
        print_formset=PrintFormset(request.POST,prefix='print_formset')
        embroidery_formset=EmbroideryFormset(request.POST,prefix='embroidery_formset')
       
        if form.is_valid():
            
            pi_value=form.cleaned_data['pi_value']
            if len(accessory_formset)!=0 or len(fabric_formset) !=0 or len(print_formset) !=0:
                pi_obj=pi_upload_models.SupplierPIs.objects.create(pi_no=form.cleaned_data['pi_no'],pi_value=form.cleaned_data['pi_value'],pi_receive_date=form.cleaned_data['pi_receive_date'],supplier=form.cleaned_data['supplier'],supplier_type=form.cleaned_data['supplier_type'],tenor=form.cleaned_data['tenor'],team=form.cleaned_data['team'])
                # pi_obj=form.save()
                budget_obj=form.cleaned_data['budget']
                sales_contract_obj=form.cleaned_data['sales_contract']
                booking_obj=form.cleaned_data['booking']
                documents_obj=request.FILES.getlist('documents')

                if budget_obj:
                    for budget in budget_obj:
                        pi_upload_models.SupplierBudget.objects.create(pi=pi_obj,budget=budget)
                if sales_contract_obj:
                    for sales_contract in sales_contract_obj:
                        pi_upload_models.SupplierSalesContract.objects.create(pi=pi_obj,sales_contract=sales_contract)
                if documents_obj:
                    for documents in documents_obj:
                        pi_upload_models.SupplierDocuments.objects.create(pi=pi_obj,documents=documents)
                if booking_obj:
                    for booking in booking_obj:
                       pi_upload_models.SupplierBooking.objects.create(pi=pi_obj,booking=booking)
        else:
            # Add form errors to messages
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"PI No is already Exist")
                return redirect('pi-index')
        if accessory_formset.is_valid() and form.is_valid():
            for form in accessory_formset:
                
                quality = form.cleaned_data.get('quantity')
                if quality is not None:
                    booking_object = form.save(commit=False)
                    accessory = pi_upload_models.SupplierPIAccessories()
                    accessory.accessory=booking_object.accessory_booking
                    accessory.accessory_specification=booking_object
                    accessory.budgeted_accessory=booking_object.accessory_booking.accessory_item
                    accessory.received_qty=quality
                    accessory.unit=booking_object.accessory_booking.accessory_item.converted_unit
                    accessory.pi=pi_obj
                    accessory.save()
        if fabric_formset.is_valid() and form.is_valid():
            for form in fabric_formset:
                quality = form.cleaned_data.get('quantity')
                if quality is not None:
                    booking_object = form.save(commit=False)
                    fabric = pi_upload_models.SupplierPiFabrics()
                    fabric.fabric=booking_object.fabric_booking
                    fabric.fabric_specification=booking_object
                    fabric.budgeted_fabric=booking_object.fabric_booking.fabric_item
                    fabric.received_qty=quality
                    fabric.unit=booking_object.fabric_booking.fabric_item.converted_unit
                    fabric.pi=pi_obj
                    fabric.save()
        if wash_formset.is_valid():
            for form in wash_formset:
                quality = form.cleaned_data.get('quantity')
                if quality is not None:
                    booking_obj=form.save(commit=False)
                    wash=pi_upload_models.SupplierPIWash()
                    wash.wash=booking_obj
                    wash.pi=pi_obj
                    wash.gmts_qty=quality
                    wash.budgeted_wash=booking_obj.wash_item
                    wash.save()
        if print_formset.is_valid():
            for form in print_formset:
                quality = form.cleaned_data.get('quantity')
                if quality is not None:
                    booking_obj=form.save(commit=False)
                    item=pi_upload_models.SupplierPIPrint()
                    item.print=booking_obj
                    item.pi=pi_obj
                    item.gmts_qty=quality
                    item.budgeted_print=booking_obj.print_item
                    item.save()
        if embroidery_formset.is_valid():
            for form in embroidery_formset:
                quality = form.cleaned_data.get('quantity')
           
                if quality is not None:
                    booking_obj=form.save(commit=False)
                    item=pi_upload_models.SupplierPIEmbroidery()
                    item.embroidery=booking_obj
                    item.pi=pi_obj
                    item.gmts_qty=quality
                    item.budgeted_embroidery=booking_obj.embroidery_item
                    item.save()
        messages.success(request, 'Success: PI is Added')
        return redirect('pi-index')
    context={
        'form':form,
        'FabricFormset':fabric_formset,
        'AccessoryFormset':accessory_formset,
        'WashFormset':wash_formset,
        'PrintFormset':print_formset,
        'accessory_formset_length':len(accessory_formset),
        'fabric_formset_length':len(fabric_formset)
    }
    return render(request, 'merchant_app/pi/create.html', context)

@login_required
def pi_upload_index_views(request):

    
    # files_models.BacklogPI.objects.all().update(is_uploaded=True,manager_approval_status='Approved',file=F('parent_file'), order_no=F('parent_order'),f_nd_b_submission='Approved', management_status='Approved', f_nd_b_approval_status='Approved',)
    # print("this is working")
    
    if request.user.is_superuser == True:
        pi_obj=files_models.BacklogPI.objects.filter(~Q(is_uploaded = True)).order_by('-id')
        manager_approval_obj=files_models.BacklogPI.objects.filter(~Q(is_uploaded = True),manager_approval_status='submitted').order_by('-id')
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        pi_obj=files_models.BacklogPI.objects.filter(~Q(is_uploaded = True)).order_by('-id')
        if 'supplier_pi_manager_approval' in request.user.merchant_permissions:
            manager_approval_obj=files_models.BacklogPI.objects.filter(~Q(is_uploaded = True),manager_approval_status='submitted').order_by('-id')
        else:
            manager_approval_obj=None
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        pi_obj=files_models.BacklogPI.objects.filter(~Q(is_uploaded = True)).order_by('-id')
        if 'supplier_pi_manager_approval' in request.user.merchant_permissions:
            manager_approval_obj=files_models.BacklogPI.objects.filter(~Q(is_uploaded = True),manager_approval_status='submitted').order_by('-id')
        else:
            manager_approval_obj=None
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':  
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        pi_obj=files_models.BacklogPI.objects.filter(~Q(is_uploaded = True), budget__team__id__in=list(teams)).order_by('-id')
        if 'supplier_pi_manager_approval' in request.user.merchant_permissions:
            manager_approval_obj=files_models.BacklogPI.objects.filter(~Q(is_uploaded = True),manager_approval_status='submitted',budget__team__id__in=list(teams)).order_by('-id')
        else:
            manager_approval_obj=None
    paginator = Paginator(pi_obj, 50)  # Show 10 items per page
    page_number = request.GET.get('page')  # Get the current page number from the request
    page_obj = paginator.get_page(page_number)  # Get the page object for the current page
    context={
        # 'pi_obj':pi_obj_list,
        'page_obj':page_obj,
        'manager_approval_obj':manager_approval_obj,
        'total_manager_obj':len(manager_approval_obj) if manager_approval_obj is not None else 0
    }
    return render(request, 'merchant_app/pi/index.html', context)

@login_required
def ajax_search_pi(request):
    search_item = request.GET.get('pi')
    if search_item == "Not Submitted":
        search_item = "not_submitted"
    elif search_item == "Submitted":
        search_item = "submitted"
    if request.user.is_superuser == True or request.user.marchant_user_type == 'merchant_sister_admin' or request.user.marchant_user_type == 'merchant_mother_admin':
        pi_obj = (
            files_models.BacklogPI.objects.filter(pi_no__icontains=search_item)|
            files_models.BacklogPI.objects.filter(supplier__supplier_name__icontains=search_item)|
            files_models.BacklogPI.objects.filter(budget__name__icontains=search_item)|
            files_models.BacklogPI.objects.filter(parent_file__name__icontains=search_item)|
            files_models.BacklogPI.objects.filter(f_nd_b_submission=search_item)
        ).order_by('-id')
    else:
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        pi_obj = (
            files_models.BacklogPI.objects.filter(pi_no__icontains=search_item,budget__team__id__in=list(teams))|
            files_models.BacklogPI.objects.filter(supplier__supplier_name__icontains=search_item,budget__team__id__in=list(teams))|
            files_models.BacklogPI.objects.filter(budget__name__icontains=search_item,budget__team__id__in=list(teams))|
            files_models.BacklogPI.objects.filter(parent_file__name__icontains=search_item,budget__team__id__in=list(teams))|
            files_models.BacklogPI.objects.filter(f_nd_b_submission=search_item,budget__team__id__in=list(teams))
        ).order_by('-id')

    context = {
        'pi_obj': pi_obj
    }
    return render(request, 'merchant_app/pi/pi_search.html', context)




@login_required
def pi_upload_details_views(request,pk):
    
    pi_object = files_models.BacklogPI.objects.get(id=pk)
    pi_document_obj = files_models.BacklogPIDocument.objects.filter(backlog_pi=pi_object.id)
    pi_pos = files_models.BacklogPO.objects.filter(pi=pi_object)
    pi_breakdowns = files_models.BacklogPIBreakdown.objects.filter(pi=pi_object)
    if request.method == 'POST':
        form = pi_upload_forms.ManagerApprovalStatusForm(request.POST)
        if form.is_valid():
            status = form.cleaned_data['manager_approval_status']
            comment = form.cleaned_data['manager_comment']
            pi_object.manager_approval_status = status
            pi_object.manager_comment = comment
            if status == 'Approved':
                pi_object.f_nd_b_submission = 'submitted'
                pi_object.management_status = 'not_submitted'
            pi_object.save()
            messages.success(request, "Information Updated!!!")
            return redirect("pi-index")
    else:
        form = pi_upload_forms.ManagerApprovalStatusForm(request.POST)
    context={
        'pi_obj':pi_object,
        'pi_pos':pi_pos,
        'pi_breakdowns':pi_breakdowns,
        'pi_document_obj': pi_document_obj,
        'form':form
    }
    return render(request, 'merchant_app/pi/details.html', context)

@login_required
def pi_upload_details_update_view(request, pk):
    get_obj = files_models.BacklogPI.objects.get(id=pk)
    documents = get_obj.documents.all()
    form = pi_upload_forms.BacklogPIUpdateForm(instance = get_obj)
    if request.method == "POST":
        form = pi_upload_forms.BacklogPIUpdateForm(request.POST, request.FILES, instance=get_obj)
        if form.is_valid():
            pi_instance = form.save()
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
            return redirect("pi-details", get_obj.id)
        else:
            print(form.errors)
    context = {
        'form': form,
        'documents': documents
    }
    return render(request, 'merchant_app/pi/pi_details_update.html', context)

@login_required
def materials_details_create_view(request, pk):
    get_obj = files_models.BacklogPI.objects.get(id=pk)
    form = pi_upload_forms.BacklogPIBreakdownForm()
    # pi_backlog_budget_id=files_models.BacklogPIBreakdown.objects.filter(pi=pk).values_list('backlog_budget_costing__order_no',flat=True)
    form.fields['backlog_budget_costing'].queryset = files_models.BacklogBudgetCosting.objects.filter(order_no__id=get_obj.parent_order.id)
    if request.method == "POST":
        form = pi_upload_forms.BacklogPIBreakdownForm(request.POST)
        form.fields['backlog_budget_costing'].queryset = files_models.BacklogBudgetCosting.objects.filter(order_no__id=get_obj.parent_order.id)
        if form.is_valid():
            breakdown_form = form.save(commit=False)
            breakdown_form.pi = get_obj
            try:
                breakdown_form.save()
                messages.success(request, "Material Details Info Saved Successfully!!!")
                return redirect("pi-details", get_obj.id)
            except IntegrityError:
                messages.error(request, "This Item already exists for this PI.")
        else:
            print(form.errors)
    context = {
        'form': form
    }
    return render(request, 'merchant_app/pi/material_details_create.html', context)
            
                

@login_required
def materials_details_update_view(request, pk):
    get_obj = files_models.BacklogPIBreakdown.objects.get(id=pk)
    form = pi_upload_forms.BacklogPIBreakdownUpdateForm(instance=get_obj)
    if request.method == "POST":
        form = pi_upload_forms.BacklogPIBreakdownUpdateForm(request.POST, instance=get_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Material Details Updated Successfullly!!!")
            return redirect("pi-details", get_obj.pi.id)
        else:
            print(form.errors)
    context = {
        'form': form,
        'get_obj':get_obj
    }
    return render(request, 'merchant_app/pi/material_details_update.html', context)


@login_required
def materials_details_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(files_models.BacklogPIBreakdown, id=pk)
        get_obj.delete()
        messages.success(request, "Materials Details Deleted Successfully!!!")
        return redirect("pi-details", get_obj.pi.id)
    except:
        messages.error(request, "Delete is not possible.")
        return redirect("pi-details", get_obj.pi.id)

@login_required
def po_wise_garments_details_create_view(request, pk):
    get_obj = files_models.BacklogPI.objects.get(id=pk)
    related_budget = get_obj.budget
    po_obj_list=files_models.BacklogPO.objects.filter(pi=pk).values_list('budgeted_po',flat=True)
    if request.method == "POST":
        form = pi_upload_forms.BacklogPOSCreateForm(request.POST, budget=related_budget)
        form.fields['budgeted_po'].queryset= budget_models.BudgetPOS.objects.filter(budget_name=related_budget).exclude(id__in=list(po_obj_list))
        if form.is_valid():
            backlog_pos = form.save(commit=False)
            backlog_pos.pi = get_obj
            try:
                backlog_pos.save()
                messages.success(request, "Material Details Info Saved Successfully!!!")
                return redirect("pi-details", get_obj.id)
            except IntegrityError:
                messages.error(request, "This budgeted PO already exists for this PI.")

        else:
            print(form.errors)
    else:
        form = pi_upload_forms.BacklogPOSCreateForm(budget=related_budget)
        form.fields['budgeted_po'].queryset= budget_models.BudgetPOS.objects.filter(budget_name=related_budget).exclude(id__in=list(po_obj_list))
    context = {
        'form': form
    }
    return render(request, 'merchant_app/pi/po_details_create.html', context)

@login_required
def po_wise_garments_details_update_view(request, pk):
    get_obj = files_models.BacklogPO.objects.get(id=pk)
    related_budget = get_obj.pi.budget
    form = pi_upload_forms.BacklogPOSForm(instance=get_obj, budget=related_budget)
    if request.method == "POST":
        form = pi_upload_forms.BacklogPOSForm(request.POST, instance=get_obj, budget=related_budget)
        if form.is_valid():
            form.save()
            messages.success(request, "PO Details Updated Successfullly!!!")
            return redirect("pi-details", get_obj.pi.id)
        else:
            print(form.errors)
    context = {
        'form': form
    }
    return render(request, 'merchant_app/pi/po_details_update.html', context)

@login_required
def po_wise_garments_details_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(files_models.BacklogPO, id=pk)
        get_obj.delete()
        messages.success(request, "PO Details Deleted Successfully!!!")
        return redirect("pi-details", get_obj.pi.id)
    except:
        messages.error(request, "Delete is not possible.")
        return redirect("pi-details", get_obj.pi.id)


@login_required
def pi_upload_delete_views(request,pk):
    pi_obj=files_models.BacklogPI.objects.get(id=pk)
    try:
        with transaction.atomic():
            files_models.BacklogPO.objects.filter(pi=pi_obj).delete()
            files_models.BacklogPIBreakdown.objects.filter(pi=pi_obj).delete()
            selected_pi_obj = get_object_or_404(files_models.BacklogPI, id = pk)   
            selected_pi_obj.delete()
    except:
        messages.error(request, 'Delete is not possible')
        return redirect('pi-index')
    
    
    messages.success(request, 'Success: PI Upload Is Deleted')
    return redirect('pi-index')

@login_required
def pi_create_views(request):
   
    form=pi_upload_forms.BacklogPICreateForm()
    if request.user.is_superuser == True:
        form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=False).order_by('-id')
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=False).order_by('-id')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=False).order_by('-id')
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=False, team__id__in=list(teams)).order_by('-id')
       
    BacklogPOFormFormset = modelformset_factory(budget_models.BudgetPOS, form=pi_upload_forms.BacklogPOForm,extra=0)
    PIMaterialMaFormset = modelformset_factory(files_models.BacklogBudgetCosting, form=pi_forms.BacklogBudgetCostingPIForm,extra=0)

    if request.method == "POST":
        budget_id = request.POST.getlist('budget', None)
        form=pi_upload_forms.BacklogPICreateForm(request.POST,request.FILES)
        backlog_po_formset = BacklogPOFormFormset(request.POST,prefix='po_formset')
        BacklogPOFormSet_formset = BacklogPOFormFormset(request.POST, queryset=budget_models.BudgetPOS.objects.filter(budget_name__id__in=budget_id).order_by('purchase_order__style').select_related('purchase_order'), prefix='po_formset')
        pi_material_formset =PIMaterialMaFormset(request.POST,prefix='material_formset')

        if request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=False, team__id__in=list(teams)).order_by('-id')
    
        if form.is_valid() and backlog_po_formset.is_valid() and pi_material_formset.is_valid():
            if not any(
                form.cleaned_data.get('pi_value') is not None and
                form.cleaned_data.get('pi_qty') is not None and
                form.cleaned_data.get('hs_code')
                for form in pi_material_formset.forms 
            ):
                messages.warning(request, "Please added at least one item in PI")
            else:
                try:
                    with transaction.atomic():
                        backlog_pi_instance = form.save(commit=False)
                        manager_approval_status=form.cleaned_data['manager_approval_status']
                        documents = request.FILES.getlist('document')
                        order = files_models.BacklogBudgets.objects.get(budget=backlog_pi_instance.budget)
                        backlog_pi_instance.parent_file = order.file
                        backlog_pi_instance.parent_order = order
                        if manager_approval_status:
                            backlog_pi_instance.manager_approval_status=manager_approval_status
                        backlog_pi_instance.save()

                        for document in documents:
                            files_models.BacklogPIDocument.objects.create(
                                backlog_pi= backlog_pi_instance,
                                document=document
                            )
                        
                        for form in backlog_po_formset:
                            if form.cleaned_data['gmt_qty'] is not None:
                                files_models.BacklogPO.objects.create(pi=backlog_pi_instance,budgeted_po=form.cleaned_data['id'],gmt_qty=form.cleaned_data['gmt_qty'])
                            else:
                                pass


                        for form in pi_material_formset:
                            if form.cleaned_data['pi_value'] is not None and form.cleaned_data['pi_qty'] is not None and form.cleaned_data['hs_code']:
                                files_models.BacklogPIBreakdown.objects.create(pi=backlog_pi_instance, backlog_budget_costing=form.cleaned_data['id'],pi_value=form.cleaned_data['pi_value'],qty=form.cleaned_data['pi_qty'],hs_code =  form.cleaned_data['hs_code'])

                        messages.success(request, "PI Uploded Successfully!!!")
                        return redirect('pi-index')
                except Exception as e:
                    messages.error(request, 'PI is not saved. Error {}'.format(e))
                    return redirect('pi-index')


        else:

            if form.errors:
                for field, errors in form.errors.items():
                    label = form.fields.get(field).label if field in form.fields else field.title()
                    for error in errors:
                        messages.error(request, f"{error}")

            if backlog_po_formset.errors:
                for i, subform in enumerate(backlog_po_formset.forms):
                    if subform.errors:
                        for field, error_list in subform.errors.items():
                            label = subform.fields.get(field).label if field in subform.fields else field.title()
                            for error in error_list:
                                messages.error(request, f"(In PO Form Row no: {i + 1}) {label}: {error}")

            if pi_material_formset.errors:
                for i, subform in enumerate(pi_material_formset.forms):
                    if subform.errors:
                        for field, error_list in subform.errors.items():
                            label = subform.fields.get(field).label if field in subform.fields else field.title()
                            for error in error_list:
                                messages.error(request, f"(In Material Form Row no: {i + 1}) {label}: {error}")

            return render(request, 'merchant_app/pi/pi_upload_create.html',{
                'form': form,
                'pi_material_formset': pi_material_formset,
                'LC_OpenedRequestFormset': BacklogPOFormSet_formset,
            })

            
    context={
        'form':form,
        # 'backlog_po_formset':backlog_po_formset,
        # 'pi_material_formset':pi_material_formset
        # 'FabricFormset':fabric_formset,
        # 'AccessoryFormset':accessory_formset,
        # 'WashFormset':wash_formset,
        # 'PrintFormset':print_formset,
        # 'accessory_formset_length':len(accessory_formset),
        # 'fabric_formset_length':len(fabric_formset)
    }
    return render(request, 'merchant_app/pi/pi_upload_create.html', context)


@login_required
def pi_index_views(request):
    # if request.user.is_superuser == True:
    #     pi_obj=pi_upload_models.SupplierPIs.objects.all().order_by('-id')
    # elif request.user.marchant_user_type == 'merchant_mother_admin':
    #     pi_obj=pi_upload_models.SupplierPIs.objects.all().order_by('-id')
    # elif request.user.marchant_user_type == 'merchant_sister_admin':
    #     pi_obj=pi_upload_models.SupplierPIs.objects.all().order_by('-id')
    # elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':  
    #     teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
    #     pi_obj=pi_upload_models.SupplierPIs.objects.filter(team__id__in=list(teams)).order_by('-id')
    # paginator = Paginator(pi_obj, 20)  # Show 10 items per page
    # page_number = request.GET.get('page')  # Get the current page number from the request
    # page_obj = paginator.get_page(page_number)  # Get the page object for the current page

    # pi_obj_list=[]
    # for pi in page_obj:
    #     print('pi',pi)
    #     temp=[]
    #     temp.append(pi)
    #     budget=pi_upload_models.SupplierBudget.objects.filter(pi=pi)
    #     temp.append(budget)
    #     booking=pi_upload_models.SupplierBooking.objects.filter(pi=pi)
    #     temp.append(booking)
    #     sales_contract=pi_upload_models.SupplierSalesContract.objects.filter(pi=pi)
    #     temp.append(sales_contract)
    #     pi_obj_list.append(temp)

    # context={
    #     'pi_obj':pi_obj_list,
    #     'page_obj':page_obj,
    # }
    return render(request, 'merchant_app/pi/pi_upload_index.html')