from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, Page, EmptyPage, PageNotAnInteger
from  ...views import user_global_function
from django.contrib import messages
from django.db import transaction
from ...models import export_models
from merchant_app.models import export_request_models,buyer_info_models, purchase_order_models, lot_number_models
from django.db.models import Q, Sum
from commercial_app.forms import commercial_export_forms
from f_nd_b_app.forms import f_nd_b_bill_collection_forms
from f_nd_b_app.models import advance_payment_receiving_models,f_nd_b_export_request_models, files_models,bill_realisation_models
from commercial_app.models import export_models,user_managaement_models
from num2words import num2words
from django.db import IntegrityError
from django.db import transaction
@login_required
def export_index_view(request):
    user_module_list = user_global_function.com_user_permission_check(request) 
    if request.user.is_superuser == True:
        upcoming_export_request_obj = export_request_models.ExportRequests.objects.filter(Q(com_submission='not_submitted') |Q(com_submission__isnull=True)).order_by('-id')
        context = {
            'user_module_list': user_module_list,
            'upcoming_export_request_obj':upcoming_export_request_obj,
        }
        return render(request, 'commercial_app/export/index.html', context)
    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.role == 'admin':
        upcoming_export_request_obj = export_request_models.ExportRequests.objects.filter(Q(com_submission='not_submitted') |Q(com_submission__isnull=True)).order_by('-id')
        context = {
            'user_module_list': user_module_list,
            'upcoming_export_request_obj':upcoming_export_request_obj,
        }
        return render(request, 'commercial_app/export/index.html', context)
    elif user_obj.role == 'regular_user':
        budget_id=export_models.BudgetAlignCommercialUser.objects.filter(commercial_employee__user=request.user).values_list('budget__budget',flat=True)
        upcoming_export_request_obj = export_request_models.ExportRequests.objects.filter(Q(com_submission='not_submitted',budget__id__in=list(budget_id)) |Q(com_submission__isnull=True,budget__id__in=list(budget_id))).order_by('-id')
        context = {
            'user_module_list': user_module_list,
            'upcoming_export_request_obj':upcoming_export_request_obj,
        }
        return render(request, 'commercial_app/export/index.html', context)

@login_required
def export_archive_index_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        archive_export_request_obj = export_models.CommercialExportRequests.objects.filter(export_request__com_submission='submitted',is_archive=True).order_by('-id')
        context = {
            'user_module_list': user_module_list,
            'archive_export_request_obj':archive_export_request_obj
        }
        return render(request, 'commercial_app/export/archive_index.html', context)
    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.role == 'admin':
        archive_export_request_obj = export_models.CommercialExportRequests.objects.filter(export_request__com_submission='submitted',is_archive=True).order_by('-id')
        context = {
            'user_module_list': user_module_list,
            'archive_export_request_obj':archive_export_request_obj
        }
        return render(request, 'commercial_app/export/archive_index.html', context)
    elif user_obj.role == 'regular_user':
        budget_id=export_models.BudgetAlignCommercialUser.objects.filter(commercial_employee__user=request.user).values_list('budget__budget',flat=True)
        archive_export_request_obj = export_models.CommercialExportRequests.objects.filter(export_request__com_submission='submitted',is_archive=True,export_request__budget__id__in=list(budget_id)).order_by('-id')
        context = {
            'user_module_list': user_module_list,
            'archive_export_request_obj':archive_export_request_obj
        }
        return render(request, 'commercial_app/export/archive_index.html', context)
@login_required
def export_invoicing_index_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        invoicing_export_request_obj = None
        form=commercial_export_forms.InvoiceFilterForm()
        if request.method=="POST":
            form = commercial_export_forms.InvoiceFilterForm(request.POST)
            selected_files = request.POST.getlist('file')
            if selected_files:
                form.fields['order'].queryset = files_models.BacklogBudgets.objects.filter(
                    file__id__in=selected_files
                )
            if form.is_valid():
                files = form.cleaned_data.get('file')
                orders = form.cleaned_data.get('order')
                filtered_qs = export_models.CommercialExportRequests.objects.filter(
                    export_request__com_submission='submitted',
                ).order_by('-id')

                # ---------- FILE FILTER ----------
                if files:
                    temp_list = []
                    for obj in filtered_qs:
                        if obj.export_request.budget.file_name in files:
                            temp_list.append(obj)
                    filtered_qs = temp_list

                # ---------- ORDER FILTER ----------
                if orders:
                    budget_ids = [item.budget.id for item in orders if item.budget]
                    print('ggg',budget_ids)
                    filtered_qs = [
                        obj for obj in filtered_qs
                        if obj.export_request.budget.id in budget_ids
                    ]

                invoicing_export_request_obj = filtered_qs

        context = {
            'user_module_list': user_module_list,
            'invoicing_export_request_obj':invoicing_export_request_obj,
            'form':form,
        }
        return render(request, 'commercial_app/export/invoicing_index.html', context)
    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.role == 'admin':
        invoicing_export_request_obj = None
        form=commercial_export_forms.InvoiceFilterForm()
        if request.method=="POST":
            form = commercial_export_forms.InvoiceFilterForm(request.POST)
            selected_files = request.POST.getlist('file')
            if selected_files:
                form.fields['order'].queryset = files_models.BacklogBudgets.objects.filter(
                    file__id__in=selected_files
                )
            if form.is_valid():
                files = form.cleaned_data.get('file')
                orders = form.cleaned_data.get('order')
                filtered_qs = export_models.CommercialExportRequests.objects.filter(
                    export_request__com_submission='submitted',
                ).order_by('-id')

                # ---------- FILE FILTER ----------
                if files:
                    temp_list = []
                    for obj in filtered_qs:
                        if obj.export_request.budget.file_name in files:
                            temp_list.append(obj)
                    filtered_qs = temp_list

                # ---------- ORDER FILTER ----------
                if orders:
                    budget_ids = [item.budget.id for item in orders if item.budget]
                    filtered_qs = [
                        obj for obj in filtered_qs
                        if obj.export_request.budget.id in budget_ids
                    ]

                invoicing_export_request_obj = filtered_qs
        context = {
            'user_module_list': user_module_list,
            'invoicing_export_request_obj':invoicing_export_request_obj,
            'form':form,
        }
        return render(request, 'commercial_app/export/invoicing_index.html', context)
    elif user_obj.role == 'regular_user':
        budget_id=export_models.BudgetAlignCommercialUser.objects.filter(commercial_employee__user=request.user).values_list('budget__budget',flat=True)
        invoicing_export_request_obj = None
        form=commercial_export_forms.InvoiceFilterForm()
        if request.method=="POST":
            form = commercial_export_forms.InvoiceFilterForm(request.POST)
            selected_files = request.POST.getlist('file')
            if selected_files:
                form.fields['order'].queryset = files_models.BacklogBudgets.objects.filter(
                    file__id__in=selected_files
                )
            if form.is_valid():
                files = form.cleaned_data.get('file')
                orders = form.cleaned_data.get('order')
                filtered_qs = export_models.CommercialExportRequests.objects.filter(export_request__com_submission='submitted',is_archive=False,export_request__budget__id__in=list(budget_id)).order_by('-id')

                # ---------- FILE FILTER ----------
                if files:
                    temp_list = []
                    for obj in filtered_qs:
                        if obj.export_request.budget.file_name in files:
                            temp_list.append(obj)
                    filtered_qs = temp_list

                # ---------- ORDER FILTER ----------
                if orders:
                    budget_ids = [item.budget.id for item in orders if item.budget]
                    filtered_qs = [
                        obj for obj in filtered_qs
                        if obj.export_request.budget.id in budget_ids
                    ]

                invoicing_export_request_obj = filtered_qs
        context = {
            'user_module_list': user_module_list,
            'invoicing_export_request_obj':invoicing_export_request_obj,
            'form':form,
        }
        return render(request, 'commercial_app/export/invoicing_index.html', context)
@login_required
def export_request_upcoming_details_views(request, pk):
    user_module_list = user_global_function.com_user_permission_check(request)
    export_obj = get_object_or_404(export_request_models.ExportRequests, id=pk)
    queryset = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=export_obj)
  
    export_packing_list_obj = export_request_models.ExportPackingList.objects.filter(export_request=export_obj)

    context = {
        'export_obj': export_obj,
        'export_packing_list_obj': export_packing_list_obj,
        'queryset':queryset,
        'user_module_list': user_module_list,
    }

    return render(request, 'commercial_app/export/upcoming_details.html', context)


@login_required
def export_request_invoicing_billing_details_views(request, pk):
    
    user_module_list = user_global_function.com_user_permission_check(request)

    com_export_obj = get_object_or_404(export_models.CommercialExportRequests, id=pk)
    export_obj = get_object_or_404(export_request_models.ExportRequests,id=com_export_obj.export_request.id)
    try:
        commercial_doc_obj = get_object_or_404(export_models.CommercialDocumentChecklist, com_export_request=com_export_obj)
    except:
        commercial_doc_obj = None
    queryset = export_request_models.ExportSizewiseQuantity.objects.filter(
        export_request=export_obj
    ).order_by('size_scales__style_number', 'size_scales__color', 'size_scales__size')

    commercial_queryset = export_models.InvoiceSizewiseQuantity.objects.filter(
        export_request=export_obj,
        com_export_request=com_export_obj.id
    ).order_by('export_sizewise_qty__size_scales__style_number', 'export_sizewise_qty__size_scales__color', 'export_sizewise_qty__size_scales__size')

    totals = commercial_queryset.aggregate(
        total_ctn = Sum('com_ctn'),
        total_qty = Sum('com_qty'),
        total_value = Sum('com_value')
    )

    total_ctn = totals['total_ctn'] or 0
    total_qty = totals['total_qty'] or 0
    total_value = totals['total_value'] or 0


    extra_cost_obj=export_models.CommercialInvoiceExtraCost.objects.filter(com_export_request=com_export_obj)
    export_packing_list_obj = export_request_models.ExportPackingList.objects.filter(
        export_request=export_obj
    )

    ExportSizewiseQuantityFormSet = commercial_export_forms.CommercialExportSizewiseQuantityUpdateFormSet
    ExportExtraCostFormSet = commercial_export_forms.InvoiceExtraCostFormset
    invoice_extra_cost_formset = ExportExtraCostFormSet(queryset=export_models.InvoiceExtraCost.objects.filter(com_export_request=com_export_obj.id), prefix='extra_cost')
    if request.method == "POST":

        form = commercial_export_forms.CommercialExportRequestsForm(
            request.POST, request.FILES, instance=com_export_obj
        )
        commercial_doc_list_form = commercial_export_forms.CommercialDocumentChecklistForm(request.POST, instance=commercial_doc_obj)
        export_request_form = commercial_export_forms.ExportRequestFormforCommercial(request.POST, instance=export_obj)
        form.fields['forworder_name'].queryset = export_models.ForwarderName.objects.all()

        if com_export_obj.invoice_number:
            invoice_form = commercial_export_forms.InvoiceNumberForm(
                request.POST, request.FILES, instance=com_export_obj.invoice_number
            )
        else:
            invoice_form = commercial_export_forms.InvoiceNumberForm(
                request.POST,request.FILES,
            )
        
        formset = ExportSizewiseQuantityFormSet(request.POST, queryset=commercial_queryset)
        invoice_extra_cost_formset = ExportExtraCostFormSet(request.POST, prefix='extra_cost')
        if form.is_valid() and invoice_form.is_valid() and formset.is_valid() and export_request_form.is_valid() and commercial_doc_list_form.is_valid() and invoice_extra_cost_formset.is_valid():
            for cost_form in invoice_extra_cost_formset:
                head = cost_form.cleaned_data.get('head')
                cost = cost_form.cleaned_data.get('cost')
            if not any(
                form_item.cleaned_data.get('com_qty') is not None
                for form_item in formset.forms
            ):
                messages.warning(request, "Please enter at least one size scale qty!!!")
            elif any(
                (form_item.cleaned_data.get('com_qty') is not None and form_item.cleaned_data.get('com_qty') < 0)
                for form_item in formset.forms
            ):
                messages.warning(request, "Quantity must be positive!!!")
            elif any(
                (form_item.cleaned_data.get('com_ctn') is not None and form_item.cleaned_data.get('com_ctn') < 0)
                for form_item in formset.forms
            ):
                messages.warning(request, "CTN must be positive!!!")
            else:
                invoice_instance = invoice_form.save()
                com_export_instance = form.save(commit=False)
                com_export_instance.invoice_number = invoice_instance
                if commercial_doc_obj is not None:
                    commercial_doc_list_form.save()
                else:
                    commercial_doc_list_instance = commercial_doc_list_form.save(commit=False)
                    commercial_doc_list_instance.export_request = export_obj
                    commercial_doc_list_instance.save()

                com_export_instance.save()
                instances = invoice_extra_cost_formset.save(commit=False)
                for instance in instances:
                    if instance.head and instance.cost:
                        instance.export_request = export_obj
                        instance.com_export_request = com_export_instance
                        instance.save()

                for obj in invoice_extra_cost_formset.deleted_objects:
                    obj.delete()
                formset.save()
                export_request_form.save()
                messages.success(request, "Invoicing & billing details updated successfully.")
                # if form.cleaned_data.get('is_archive') is True:
                #     return redirect("export_index")
                return redirect("export_invoicing_billing_details", pk=pk)
        else:
            messages.error(request, "Please correct the errors.{} / {} / {}".format(form.errors,invoice_form.errors,formset.errors,export_request_form.errors,commercial_doc_list_form.errors))
            
    else:
        if com_export_obj.invoice_number:
            invoice_form = commercial_export_forms.InvoiceNumberForm(
                instance=com_export_obj.invoice_number
            )
        else:
            invoice_form = commercial_export_forms.InvoiceNumberForm()

        form = commercial_export_forms.CommercialExportRequestsForm(instance=com_export_obj)
        commercial_doc_list_form = commercial_export_forms.CommercialDocumentChecklistForm(instance=commercial_doc_obj)
        export_request_form = commercial_export_forms.ExportRequestFormforCommercial(instance=export_obj)
        export_request_form.fields['buyer_bank'].queryset = buyer_info_models.BuyerBanks.objects.filter(buyer=export_obj.budget.buyer_name)
        form.fields['forworder_name'].queryset = export_models.ForwarderName.objects.all()
        formset = ExportSizewiseQuantityFormSet(queryset=commercial_queryset)

    total_carton_qty = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=com_export_obj.export_request).aggregate(total=Sum('com_ctn'))['total'] or 0
    total_export_carton_qty = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=com_export_obj.export_request).aggregate(total=Sum('export_ctn'))['total'] or 0
    common_fields = [
        'dise_freight',
        'mode_of_shipment',
        'destination_country',
        'destination_port',
        'shipment_date',
        'cut_of_date',
        'ex_factory',
        'inspection_date',
        'ex_factory_date',
        'carton_qty',
        'weight',
        'cbm',
        'fri_date',
    ]
    changed_fields = {}

    if com_export_obj:
        for field in common_fields:
            exp_val = getattr(export_obj, field)
            com_val = getattr(com_export_obj, field)
            # print('exp_val',exp_val,'com_val',com_val)
            if exp_val != com_val:
                changed_fields[field] = True

    context = {
        "export_obj": export_obj,
        "export_packing_list_obj": export_packing_list_obj,
        "com_export_obj": com_export_obj,
        "queryset": queryset,
        "commercial_queryset": commercial_queryset,
        "user_module_list": user_module_list,
        "invoice_form": invoice_form,
        "form": form,
        'total_export_carton_qty': total_export_carton_qty,
        "commercial_doc_list_form": commercial_doc_list_form,
        "formset": formset,
        'invoice_extra_cost_formset': invoice_extra_cost_formset,
        'changed_fields': changed_fields,
        'extra_cost_obj':extra_cost_obj,
        'export_request_form': export_request_form,
        'total_carton_status': total_carton_qty == export_obj.carton_qty,
        'weight_status': (com_export_obj.invoice_number.total_net_weight == export_obj.weight if com_export_obj.invoice_number else False),
        'cbm_status': (com_export_obj.invoice_number.total_cbm == export_obj.cbm if com_export_obj.invoice_number else False )
    }

    return render(request,"commercial_app/export/invoicing_billing_details.html",context)

@login_required
def export_request_index_views(request):
    user_module_list = user_global_function.com_user_permission_check(request) 
    if request.user.is_superuser == True:

        total_gmt_qty=0
        grand_total_value=0
        shipped_qty=0
        shipped_value=0
        balance=0
        is_request_type = False
        export_request_obj = export_request_models.ExportRequests.objects.filter(com_submission='submitted',is_archive=False).order_by('-ex_factory_date')[:10]
        if request.method=="POST":
            filter_form = commercial_export_forms.ExportRequestFilterForm(request.POST)
            selected_files = request.POST.getlist('file')
            if selected_files:
                filter_form.fields['order'].queryset = files_models.BacklogBudgets.objects.filter(
                    file__id__in=selected_files
                )
            if filter_form.is_valid():
                request_type = filter_form.cleaned_data.get('request_type')
                files = filter_form.cleaned_data.get('file')
                orders = filter_form.cleaned_data.get('order')
                filtered_qs =  export_request_models.ExportRequests.objects.filter(com_submission='submitted',is_archive=False).order_by('-ex_factory_date')
                is_request_type = True
                if request_type == 'all':
                    filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted').order_by('-ex_factory_date')
                elif request_type == 'running':
                    filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted',is_archive=False).order_by('-ex_factory_date')
                elif request_type == 'archived':
                    filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted',is_archive=True).order_by('-ex_factory_date')
                # Files filter (for loop version)
                if files:
                    temp_list = []
                    for obj in filtered_qs:
                        if obj.budget.file_name in files:
                            temp_list.append(obj)
                    filtered_qs = temp_list

                # Orders filter (queryset filter)
                if orders:
                    budget_ids = [item.budget.id for item in orders]
                    filtered_qs = [obj for obj in filtered_qs if obj.budget.id in budget_ids]

                export_request_obj = filtered_qs

            counted_budgets = set()  # track added budgets by id

            for item in export_request_obj:
                budget_id = item.budget.id
                shipped_qty+=item.shipped_qty
                shipped_value+=float(item.shipped_value)
                balance+=item.remaining_export_balance
                if budget_id not in counted_budgets:
                    total_gmt_qty += item.budget.total_qty_value['total_gmt_qty']
                    grand_total_value +=item.budget.total_qty_value['grand_total_value']
                    counted_budgets.add(budget_id)

        else:
            filter_form = commercial_export_forms.ExportRequestFilterForm()


            page = request.GET.get('page', 1)
            paginator = Paginator(export_request_obj, 10)

            try:
                export_request_obj = paginator.page(page)
            except PageNotAnInteger:
                export_request_obj = paginator.page(1)
            except EmptyPage:
                export_request_obj = paginator.page(paginator.num_pages)
        context = {
            'user_module_list': user_module_list,
            'export_request_obj':export_request_obj,
            'filter_form':filter_form,
            'is_request_type' : is_request_type,

            'total_gmt_qty':total_gmt_qty,
            'grand_total_value':grand_total_value,
            'shipped_qty':shipped_qty,
            'shipped_value':shipped_value,
            'balance':balance

            
        }
        return render(request, 'commercial_app/export/export_request_index.html', context)
    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.role == 'admin':

        total_gmt_qty=0
        grand_total_value=0
        shipped_qty=0
        shipped_value=0
        balance=0
        is_request_type = False
        export_request_obj = export_request_models.ExportRequests.objects.filter(com_submission='submitted',is_archive=False).order_by('-ex_factory_date')[:10]
        if request.method=="POST":
            filter_form = commercial_export_forms.ExportRequestFilterForm(request.POST)
            selected_files = request.POST.getlist('file')
            if selected_files:
                filter_form.fields['order'].queryset = files_models.BacklogBudgets.objects.filter(
                    file__id__in=selected_files
                )
            if filter_form.is_valid():
                request_type = filter_form.cleaned_data.get('request_type')
                files = filter_form.cleaned_data.get('file')
                orders = filter_form.cleaned_data.get('order')
                # শুরুতে queryset
                filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted').order_by('-ex_factory_date')
                is_request_type = True
                if request_type == 'all':
                    
                    filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted').order_by('-ex_factory_date')
                elif request_type == 'running':
                    filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted',is_archive=False).order_by('-ex_factory_date')
                elif request_type == 'archived':
                    filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted',is_archive=True).order_by('-ex_factory_date')

                # Files filter (for loop version)
                if files:
                    temp_list = []
                    for obj in filtered_qs:
                        if obj.budget.file_name in files:
                            temp_list.append(obj)
                    filtered_qs = temp_list

                # Orders filter (queryset filter)
                if orders:
                    budget_ids = [item.budget.id for item in orders]
                    filtered_qs = [obj for obj in filtered_qs if obj.budget.id in budget_ids]

                export_request_obj = filtered_qs

            counted_budgets = set()  # track added budgets by id

            for item in export_request_obj:
                budget_id = item.budget.id
                shipped_qty+=item.shipped_qty
                shipped_value+=float(item.shipped_value)
                balance+=item.remaining_export_balance
                if budget_id not in counted_budgets:
                    total_gmt_qty += item.budget.total_qty_value['total_gmt_qty']
                    grand_total_value +=item.budget.total_qty_value['grand_total_value']
                    counted_budgets.add(budget_id)



        else:
            filter_form = commercial_export_forms.ExportRequestFilterForm()

            page = request.GET.get('page', 1)
            paginator = Paginator(export_request_obj, 10)

            try:
                export_request_obj = paginator.page(page)
            except PageNotAnInteger:
                export_request_obj = paginator.page(1)
            except EmptyPage:
                export_request_obj = paginator.page(paginator.num_pages)
        context = {
            'user_module_list': user_module_list,
            'export_request_obj':export_request_obj,
            'filter_form':filter_form,
            'is_request_type' : is_request_type,

            'total_gmt_qty':total_gmt_qty,
            'grand_total_value':grand_total_value,
            'shipped_qty':shipped_qty,
            'shipped_value':shipped_value,
            'balance':balance


            
        }
        return render(request, 'commercial_app/export/export_request_index.html', context)
    elif user_obj.role == 'regular_user':

        total_gmt_qty=0
        grand_total_value=0
        shipped_qty=0
        shipped_value=0
        balance=0
        is_request_type = False
        budget_id=export_models.BudgetAlignCommercialUser.objects.filter(commercial_employee__user=request.user).values_list('budget__budget',flat=True)
        export_request_obj = export_request_models.ExportRequests.objects.filter(com_submission='submitted',budget__id__in=list(budget_id),is_archive=False).order_by('-id')[:10]
        if request.method=="POST":
            filter_form = commercial_export_forms.ExportRequestFilterForm(request.POST)
            selected_files = request.POST.getlist('file')
            if selected_files:
                filter_form.fields['order'].queryset = files_models.BacklogBudgets.objects.filter(
                    file__id__in=selected_files
                )
            if filter_form.is_valid():
                request_type = filter_form.cleaned_data.get('request_type')
                files = filter_form.cleaned_data.get('file')
                orders = filter_form.cleaned_data.get('order')
                filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted',budget__id__in=list(budget_id),is_archive=False).order_by('-id')
                is_request_type = True
                if request_type == 'all':
                    filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted').order_by('-ex_factory_date')
                elif request_type == 'running':
                    filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted',is_archive=False).order_by('-ex_factory_date')
                elif request_type == 'archived':
                    filtered_qs = export_request_models.ExportRequests.objects.filter(com_submission='submitted',is_archive=True).order_by('-ex_factory_date')

                if files:
                    temp_list = []
                    for obj in filtered_qs:
                        if obj.budget.file_name in files:
                            temp_list.append(obj)
                    filtered_qs = temp_list

                if orders:
                    budget_ids = [item.budget.id for item in orders]
                    filtered_qs = [obj for obj in filtered_qs if obj.budget.id in budget_ids]

                export_request_obj = filtered_qs
                counted_budgets = set()  # track added budgets by id

                for item in export_request_obj:
                    budget_id = item.budget.id
                    shipped_qty+=item.shipped_qty
                    shipped_value+=float(item.shipped_value)
                    balance+=item.remaining_export_balance
                    if budget_id not in counted_budgets:
                        total_gmt_qty += item.budget.total_qty_value['total_gmt_qty']
                        grand_total_value +=item.budget.total_qty_value['grand_total_value']
                        counted_budgets.add(budget_id)




        else:
            filter_form = commercial_export_forms.ExportRequestFilterForm()
            budget_id=export_models.BudgetAlignCommercialUser.objects.filter(commercial_employee__user=request.user).values_list('budget__budget',flat=True)
            export_request_obj = export_request_models.ExportRequests.objects.filter(com_submission='submitted',budget__id__in=list(budget_id)).order_by('-id')

            page = request.GET.get('page', 1)
            paginator = Paginator(export_request_obj, 10)

            try:
                export_request_obj = paginator.page(page)
            except PageNotAnInteger:
                export_request_obj = paginator.page(1)
            except EmptyPage:
                export_request_obj = paginator.page(paginator.num_pages)
        context = {
            'user_module_list': user_module_list,
            'export_request_obj':export_request_obj,
            'filter_form':filter_form,
            'is_request_type' : is_request_type,

            'total_gmt_qty':total_gmt_qty,
            'grand_total_value':grand_total_value,
            'shipped_qty':shipped_qty,
            'shipped_value':shipped_value,
            'balance':balance


            
        }

        return render(request, 'commercial_app/export/export_request_index.html', context)
    
@login_required
def add_commercial_export_request(request, pk):
    user_module_list = user_global_function.com_user_permission_check(request)

    export_obj = get_object_or_404(export_request_models.ExportRequests, id=pk)
    com_export_obj = export_models.CommercialExportRequests.objects.filter(export_request__id=pk).first()
    form = commercial_export_forms.CommercialExportRequestsForm()
    commercial_doc_list_form = commercial_export_forms.CommercialDocumentChecklistForm()
    export_request_form = commercial_export_forms.ExportRequestFormforCommercial(instance=export_obj)
    invoice_form = commercial_export_forms.InvoiceNumberForm()
    ExportSizewiseQuantityFormSet = commercial_export_forms.CommercialExportSizewiseQuantityFormSet
    
    ExportExtraCostFormSet = commercial_export_forms.InvoiceExtraCostFormset
    invoice_extra_cost_formset = ExportExtraCostFormSet(queryset=export_models.InvoiceExtraCost.objects.none(), prefix='extra_cost')
    invoice_queryset = export_models.InvoiceSizewiseQuantity.objects.filter(export_request=export_obj)
    queryset = export_request_models.ExportSizewiseQuantity.objects.filter(
        export_request=export_obj
    ).order_by('size_scales__style_number', 'size_scales__color', 'size_scales__size')
    

    total_export_carton_qty = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=export_obj.id).aggregate(total=Sum('export_ctn'))['total'] or 0
        
    formset = ExportSizewiseQuantityFormSet(queryset=queryset)
    extraCost_formset = commercial_export_forms.CommercialInvoiceExtarcostFormSet(
        queryset=export_request_models.CommercialExtraCostAdjustments.objects.filter(export_request=export_obj),
        prefix='adj_cost'
    )

    if request.method == "POST":
        form = commercial_export_forms.CommercialExportRequestsForm(request.POST, request.FILES)
        commercial_doc_list_form = commercial_export_forms.CommercialDocumentChecklistForm(request.POST)
        export_request_form = commercial_export_forms.ExportRequestFormforCommercial(request.POST, instance=export_obj)
        invoice_form = commercial_export_forms.InvoiceNumberForm(request.POST, request.FILES)
        invoice_extra_cost_formset = ExportExtraCostFormSet(request.POST, prefix='extra_cost')
        extraCost_formset = commercial_export_forms.CommercialInvoiceExtarcostFormSet(
            request.POST,
            queryset=export_request_models.CommercialExtraCostAdjustments.objects.filter(export_request=export_obj),
            prefix='adj_cost'
        )
        formset = ExportSizewiseQuantityFormSet(request.POST, queryset=queryset)
        if form.is_valid() and invoice_form.is_valid() and formset.is_valid() and export_request_form.is_valid() and commercial_doc_list_form.is_valid() and invoice_extra_cost_formset.is_valid() and extraCost_formset.is_valid():
            packing_list = commercial_doc_list_form.cleaned_data.get('packing_list')

            
            if not any(
                form_item.cleaned_data.get('com_qty') is not None
                for form_item in formset.forms
            ):
                messages.warning(request, "Please enter at least one size scale qty!!!")
            elif any(
                (form_item.cleaned_data.get('com_qty') is not None and form_item.cleaned_data.get('com_qty') < 0)
                for form_item in formset.forms
            ):
                messages.warning(request, "Quantity must be positive!!!")
            elif any(
                (form_item.cleaned_data.get('com_ctn') is not None and form_item.cleaned_data.get('com_ctn') < 0)
                for form_item in formset.forms
            ):
                messages.warning(request, "CTN must be positive!!!")
            else:
                try:
                    with transaction.atomic():
                        invoice_instance = invoice_form.save()
                        com_export_instance = form.save(commit=False)
                        com_export_instance.invoice_number = invoice_instance
                        com_export_instance.export_request = export_obj
                        com_export_instance.save()

                        commercial_doc_list_instance = commercial_doc_list_form.save(commit=False)
                        commercial_doc_list_instance.export_request = export_obj
                        commercial_doc_list_instance.com_export_request = com_export_instance
                        commercial_doc_list_instance.save()

                        instances = invoice_extra_cost_formset.save(commit=False)
                        for instance in instances:
                            if instance.head and instance.cost:
                                instance.export_request = export_obj
                                instance.com_export_request = com_export_instance
                                instance.save()

                        for obj in invoice_extra_cost_formset.deleted_objects:
                            obj.delete()

                        com_export_instance.save()

                        for data in formset:
                            if data.cleaned_data.get('com_qty') is not None:
                                export_models.InvoiceSizewiseQuantity.objects.create(
                                    export_request=export_obj,
                                    com_export_request=com_export_instance,
                                    export_sizewise_qty=data.instance,
                                    com_qty= data.cleaned_data.get('com_qty'),
                                    com_value= data.cleaned_data.get('com_value'),
                                    billing_unit_price= data.instance.billing_unit_price,
                                    adjustment_price=data.instance.adjustment_price,
                                    export_ctn=data.cleaned_data.get('export_ctn'),
                                    com_ctn=data.cleaned_data.get('com_ctn'),
                                    export_sku=data.cleaned_data.get('export_sku'),
                                    com_sku=data.cleaned_data.get('com_sku'),
                                    com_hs_code=data.cleaned_data.get('com_hs_code'),
                                    export_hs_code=data.cleaned_data.get('export_hs_code')
                                )
                        for extra_cost in extraCost_formset:
                            if extra_cost.cleaned_data.get('cost') is not None:
                                export_models.CommercialInvoiceExtraCost.objects.create(
                                    export_request=export_obj,
                                    com_export_request=com_export_instance,
                                    merchant_request=extra_cost.instance,
                                    head=extra_cost.cleaned_data.get('head'),
                                    cost=extra_cost.cleaned_data.get('cost'),
                                )
                        export_request_form.save()

                        messages.success(request, "Commercial Export Request Created Successfully!!!")
                        return redirect("commercial_export_request_details", pk=pk)
                except Exception as e:
                    messages.error(request, f"Request is not created. Error: {str(e)}")
        else:
            print(request.POST)
            print(formset.management_form.cleaned_data)
            print(formset.errors)
            print("erroer", formset.errors)
            messages.error(request, "Please correct the errors.{} / {} / {}".format(form.errors, invoice_form.errors, formset.errors, export_request_form.errors, commercial_doc_list_form.errors))


    context = {
        "export_obj": export_obj,
        "user_module_list": user_module_list,
        'form': form,
        "commercial_doc_list_form": commercial_doc_list_form,
        'export_request_form': export_request_form,
        "queryset": queryset,
        'total_export_carton_qty': total_export_carton_qty,
        'invoice_extra_cost_formset': invoice_extra_cost_formset,
        "formset": formset,
        "invoice_form": invoice_form,
        'extraCost_formset': extraCost_formset
    }
    return render(request,"commercial_app/export/add_commercial_request.html",context)


    
# @login_required
# def add_commercial_export_request(request, pk):
#     user_module_list = user_global_function.com_user_permission_check(request)

#     export_obj = get_object_or_404(export_request_models.ExportRequests, id=pk)
#     com_export_obj = export_models.CommercialExportRequests.objects.filter(export_request__id=pk).first()
#     form = commercial_export_forms.CommercialExportRequestsForm()
#     commercial_doc_list_form = commercial_export_forms.CommercialDocumentChecklistForm()
#     export_request_form = commercial_export_forms.ExportRequestFormforCommercial(instance=export_obj)
#     invoice_form = commercial_export_forms.InvoiceNumberForm()
#     ExportSizewiseQuantityFormSet = commercial_export_forms.CommercialExportSizewiseQuantityFormSet
#     ExportExtraCostFormSet = commercial_export_forms.InvoiceExtraCostFormset
#     invoice_extra_cost_formset = ExportExtraCostFormSet(queryset=export_models.InvoiceExtraCost.objects.filter(export_request=export_obj.id), prefix='extra_cost')
#     invoice_queryset = export_models.InvoiceSizewiseQuantity.objects.filter(export_request=export_obj)
#     queryset = export_request_models.ExportSizewiseQuantity.objects.filter(
#         export_request=export_obj
#     ).order_by('size_scales__style_number', 'size_scales__color', 'size_scales__size')
    

#     total_export_carton_qty = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=export_obj.id).aggregate(total=Sum('export_ctn'))['total'] or 0
        
#     formset = ExportSizewiseQuantityFormSet(queryset=queryset)
#     commercial_invoice_ExtraCost_FormSet=commercial_export_forms.CommercialInvoiceExtarcostFormSet
#     extraCost_formset=commercial_invoice_ExtraCost_FormSet(queryset=export_request_models.CommercialExtraCostAdjustments.objects.filter(export_request=export_obj))
#     if request.method == "POST":
#         form = commercial_export_forms.CommercialExportRequestsForm(request.POST, request.FILES)
#         commercial_doc_list_form = commercial_export_forms.CommercialDocumentChecklistForm(request.POST)
#         export_request_form = commercial_export_forms.ExportRequestFormforCommercial(request.POST, instance=export_obj)
#         invoice_form = commercial_export_forms.InvoiceNumberForm(request.POST, request.FILES)
#         formset = ExportSizewiseQuantityFormSet(request.POST, queryset=queryset)
#         extraCost_formset=commercial_invoice_ExtraCost_FormSet(request.POST, queryset=export_request_models.CommercialExtraCostAdjustments.objects.filter(export_request=export_obj))
#         invoice_extra_cost_formset = ExportExtraCostFormSet(request.POST, prefix='extra_cost')

#         if form.is_valid() and invoice_form.is_valid() and formset.is_valid() and export_request_form.is_valid() and commercial_doc_list_form.is_valid() and invoice_extra_cost_formset.is_valid() and extraCost_formset.is_valid():
#             packing_list = commercial_doc_list_form.cleaned_data.get('packing_list')

            
#             if not any(
#                 form_item.cleaned_data.get('com_qty') is not None
#                 for form_item in formset.forms
#             ):
#                 messages.warning(request, "Please enter at least one size scale qty!!!")
#             elif any(
#                 (form_item.cleaned_data.get('com_qty') is not None and form_item.cleaned_data.get('com_qty') < 0)
#                 for form_item in formset.forms
#             ):
#                 messages.warning(request, "Quantity must be positive!!!")
#             elif any(
#                 (form_item.cleaned_data.get('com_ctn') is not None and form_item.cleaned_data.get('com_ctn') < 0)
#                 for form_item in formset.forms
#             ):
#                 messages.warning(request, "CTN must be positive!!!")
#             else:
#                 try:
#                     with transaction.atomic():
#                         invoice_instance = invoice_form.save()
#                         com_export_instance = form.save(commit=False)
#                         com_export_instance.invoice_number = invoice_instance
#                         com_export_instance.export_request = export_obj
#                         com_export_instance.save()

#                         commercial_doc_list_instance = commercial_doc_list_form.save(commit=False)
#                         commercial_doc_list_instance.export_request = export_obj
#                         commercial_doc_list_instance.com_export_request = com_export_instance
#                         commercial_doc_list_instance.save()

#                         instances = invoice_extra_cost_formset.save(commit=False)
#                         for instance in instances:
#                             if instance.head and instance.cost:
#                                 instance.export_request = export_obj
#                                 instance.com_export_request = com_export_instance
#                                 instance.save()

#                         for obj in invoice_extra_cost_formset.deleted_objects:
#                             obj.delete()

#                         com_export_instance.save()

#                         for data in formset:
#                             if data.cleaned_data.get('com_qty') is not None:
#                                 export_models.InvoiceSizewiseQuantity.objects.create(
#                                     export_request=export_obj,
#                                     com_export_request=com_export_instance,
#                                     export_sizewise_qty=data.instance,
#                                     com_qty= data.cleaned_data.get('com_qty'),
#                                     com_value= data.cleaned_data.get('com_value'),
#                                     billing_unit_price= data.instance.billing_unit_price,
#                                     adjustment_price=data.instance.adjustment_price,
#                                     export_ctn=data.cleaned_data.get('export_ctn'),
#                                     com_ctn=data.cleaned_data.get('com_ctn'),
#                                     export_sku=data.cleaned_data.get('export_sku'),
#                                     com_sku=data.cleaned_data.get('com_sku'),
#                                     com_hs_code=data.cleaned_data.get('com_hs_code'),
#                                     export_hs_code=data.cleaned_data.get('export_hs_code')
#                                 )

#                         for extra_cost in extraCost_formset:
#                             if extra_cost.cleaned_data.get('cost') is not None:
#                                 export_models.CommercialInvoiceExtraCost.objects.create(
#                                     export_request=export_obj,
#                                     com_export_request=com_export_instance,
#                                     head=extra_cost.cleaned_data.get('head'),
#                                     cost=extra_cost.cleaned_data.get('cost'),
#                                 )
#                         export_request_form.save()

#                         messages.success(request, "Commercial Export Request Created Successfully!!!")
#                         return redirect("commercial_export_request_index")
#                 except Exception as e:
#                     messages.error(request, f"Request is not created. Error: {str(e)}")
#         else:
#             print("erroer", formset.errors)
#             messages.error(request, "Please correct the errors.{} / {} / {}".format(form.errors, invoice_form.errors, formset.errors, export_request_form.errors, commercial_doc_list_form.errors))


#     context = {
#         "export_obj": export_obj,
#         "user_module_list": user_module_list,
#         'form': form,
#         "commercial_doc_list_form": commercial_doc_list_form,
#         'export_request_form': export_request_form,
#         "queryset": queryset,
#         'total_export_carton_qty': total_export_carton_qty,
#         'invoice_extra_cost_formset': invoice_extra_cost_formset,
#         "formset": formset,
#         "invoice_form": invoice_form,
#         'extraCost_formset':extraCost_formset
#     }

#     return render(request,"commercial_app/export/add_commercial_request.html",context)


@login_required
def commercial_export_request_details_view(request, pk):
    # print('hhdsh ',request.user.commercial_permissions)
    user_module_list = user_global_function.com_user_permission_check(request)
    com_export_obj = export_models.CommercialExportRequests.objects.filter(export_request__id=pk).order_by('-id')
    export_obj = export_request_models.ExportRequests(id=pk)

    commercial_queryset_grouped = {}

    for com_objects in com_export_obj:
        qs = export_models.InvoiceSizewiseQuantity.objects.filter(
            export_request=export_obj,
            com_export_request=com_objects.id
        )

        # com_objects.commercial_queryset = qs

        totals = qs.aggregate(
            total_ctn=Sum('com_ctn'),
            total_qty=Sum('com_qty'),
            total_value=Sum('com_value'),
        )

        com_objects.total_ctn = totals['total_ctn'] or 0
        com_objects.total_qty = totals['total_qty'] or 0
        com_objects.total_value = totals['total_value'] or 0
    back_to_merchant_form = commercial_export_forms.BackToMerchantForm()
    if request.method == "POST":
        back_to_merchant_from = commercial_export_forms.BackToMerchantForm(request.POST)
        if back_to_merchant_from.is_valid():
            comment = back_to_merchant_from.cleaned_data['commercial_comment']
            status = request.POST.get('check')
            if comment:
                if 'export_request_back_to_merchant' in request.user.commercial_permissions:
  
                    if status == 'true':

                        bils_ids=f_nd_b_export_request_models.BillOfExchange.objects.filter(com_request__export_request__id=export_obj.id).values_list('f_nd_b_request',flat=True)
                        if  bils_ids and not request.user.is_superuser:
                            messages.warning(request, "Please Delete This Bill Of Exchange Under Request")
                            return redirect("commercial_export_request_details", pk=pk)
                        else:
                            f_nd_b_export_request_models.BillOfExchange.objects.filter(com_request__export_request__id=export_obj.id).delete()
                            f_nd_b_export_request_models.FnbBExportRequests.objects.filter(id__in=list(bils_ids)).delete()
                            export_models.CommercialDocumentChecklist.objects.filter(export_request__id=export_obj.id).delete()
                            export_models.CommercialInvoiceExtraCost.objects.filter(export_request__id=export_obj.id).delete()
                            export_models.InvoiceSizewiseQuantity.objects.filter(export_request__id=export_obj.id).delete()
                            export_models.CommercialExportRequests.objects.filter(export_request__id=export_obj.id).delete()
                            export_request_models.ExportRequests.objects.filter(id=export_obj.id).update(
                                commercial_comment=comment,
                                com_submission = 'back_to_merchant'
                            )
                    messages.success(request, "Information updated")
                    return redirect("commercial_export_request_index")
                else:
                    if export_models.InvoiceSizewiseQuantity.objects.filter(export_request__id=export_obj.id).exists():
                        messages.warning(request, "Please Delete This Invoice Under Request")
                        return redirect("commercial_export_request_details", pk=pk)
                    else:
                        export_request_models.ExportRequests.objects.filter(id=export_obj.id).update(
                            commercial_comment=comment,
                            com_submission = 'back_to_merchant'
                        )
                        messages.success(request, "Information updated")
                        return redirect("commercial_export_request_index")
            else:
                messages.warning(request, "Please add a reason!!!")
            
        else:
            print(back_to_merchant_from.errors)
    context = {
        "user_module_list": user_module_list,
        'com_export_obj': com_export_obj,
        'commercial_queryset_grouped': commercial_queryset_grouped,
        'export_obj':export_obj,
        'back_to_merchant_form':back_to_merchant_form
    }
    return render(request, "commercial_app/export/com_request_details.html", context)



@login_required
def delete_commercial_export_request(request, pk):
    try:
        com_export_request_obj = get_object_or_404(export_models.CommercialExportRequests, id=pk)
        invoice_doc_list_obj = export_models.InvoiceSizewiseQuantity.objects.filter(com_export_request=com_export_request_obj.id, export_request=com_export_request_obj.export_request.id)
        with transaction.atomic():
            try:
                invoice_extra_cost_obj = export_models.InvoiceExtraCost.objects.filter(com_export_request=com_export_request_obj)
                invoice_extra_cost_obj.delete()
            except:
                pass
            try:
                commercial_doc_obj = export_models.CommercialDocumentChecklist.objects.get(export_request=com_export_request_obj.export_request.id, com_export_request=com_export_request_obj.id)
                commercial_doc_obj.delete()
            except:
                pass
            try:
                commercial_invoice_extra_obj=export_models.CommercialInvoiceExtraCost.objects.filter(com_export_request=com_export_request_obj)
                commercial_invoice_extra_obj.delete()
            except:
                pass
            try:
                f_nd_b_export_request_models.FnbBExportRequests.objects.filter(com_request=com_export_request_obj).delete()
            except:
                pass
        
            
            invoice_doc_list_obj.delete()
            com_export_request_obj.delete()

            messages.success(request, "Commercial request deleted successfully!!!")
            return redirect("commercial_export_request_details", pk=com_export_request_obj.export_request.id)
    except Exception as e:
        messages.error(request, f"Delete is not possible. Error: {str(e)}")
        return redirect("commercial_export_request_details", pk=com_export_request_obj.export_request.id)


@login_required
def export_request_invoicing_archive_details_views(request, pk):
    user_module_list = user_global_function.com_user_permission_check(request)

    com_export_obj = export_models.CommercialExportRequests.objects.get(id=pk) 
    export_obj = get_object_or_404(export_request_models.ExportRequests,id=com_export_obj.export_request.id)
    extra_cost_obj=export_models.CommercialInvoiceExtraCost.objects.filter(export_request=export_obj,com_export_request__id=pk)
    invoice_extra_cost_obj = export_models.InvoiceExtraCost.objects.filter(export_request=export_obj.id, com_export_request=com_export_obj)
    try:
        commercial_doc_obj = export_models.CommercialDocumentChecklist.objects.get(com_export_request=com_export_obj)
    except:
        commercial_doc_obj = None
    merchant_queryset = export_request_models.ExportSizewiseQuantity.objects.filter(
        export_request=export_obj
    ).order_by('size_scales__style_number', 'size_scales__color', 'size_scales__size')

    queryset = export_models.InvoiceSizewiseQuantity.objects.filter(
        export_request=export_obj,
        com_export_request=com_export_obj.id
    ).order_by('export_sizewise_qty__size_scales__style_number', 'export_sizewise_qty__size_scales__color', 'export_sizewise_qty__size_scales__size')

    totals = queryset.aggregate(
        total_ctn = Sum('com_ctn'),
        total_qty = Sum('com_qty'),
        total_value = Sum('com_value')
    )

    total_ctn = totals['total_ctn'] or 0
    total_qty = totals['total_qty'] or 0
    total_value = totals['total_value'] or 0

    export_packing_list_obj = export_request_models.ExportPackingList.objects.filter(
        export_request=export_obj
    )

    total_carton_qty = export_models.InvoiceSizewiseQuantity.objects.filter(export_request=export_obj).aggregate(total=Sum('com_ctn'))['total'] or 0
    total_export_carton_qty = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=com_export_obj.export_request).aggregate(total=Sum('export_ctn'))['total'] or 0

    back_to_merchant_form = commercial_export_forms.BackToMerchantForm()
    if request.method == "POST":
        back_to_merchant_from = commercial_export_forms.BackToMerchantForm(request.POST)
        if back_to_merchant_from.is_valid():
            comment = back_to_merchant_from.cleaned_data['commercial_comment']
            status = request.POST.get('check')
            if comment:
                export_request_models.ExportRequests.objects.filter(id=export_obj.id).update(
                        commercial_comment=comment,
                        com_submission = 'not_submitted'
                    )
                if status == 'true':
                    f_nd_b_export_request_models.FnbBExportRequests.objects.get(export_request=export_obj.id).delete()
                    export_models.CommercialExportRequests.objects.get(id=pk).delete()
                messages.success(request, "Information updated")
                return redirect("export_invoicing_index")
            else:
                messages.warning(request, "Please add a reason!!!")
            
        else:
            print(back_to_merchant_from.errors)

    common_fields = [
        'dise_freight',
        'mode_of_shipment',
        'destination_country',
        'destination_port',
        'shipment_date',
        'cut_of_date',
        'ex_factory',
        'inspection_date',
        'ex_factory_date',
        'carton_qty',
        'weight',
        'cbm',
    ]
    changed_fields = {}

    if com_export_obj:
        for field in common_fields:
            exp_val = getattr(export_obj, field)
            com_val = getattr(com_export_obj, field)
            # print('exp_val',exp_val,'com_val',com_val)
            if exp_val != com_val:
                changed_fields[field] = True
  
    context = {
        "export_obj": export_obj,
        "export_packing_list_obj": export_packing_list_obj,
        "queryset": queryset,
        "total_ctn": total_ctn,
        "total_qty": total_qty,
        "total_value": total_value,
        "merchant_queryset": merchant_queryset,
        "user_module_list": user_module_list,
        'com_export_obj':com_export_obj,
        'changed_fields': changed_fields,
        'total_export_carton_qty': total_export_carton_qty,
        'back_to_merchant_form': back_to_merchant_form,
        'extra_cost_obj': extra_cost_obj,
        'invoice_extra_cost_obj': invoice_extra_cost_obj,
        'commercial_doc_obj': commercial_doc_obj,
        'total_carton_qty': total_carton_qty,
        'total_carton_status': total_carton_qty == export_obj.carton_qty,
        'weight_status': (com_export_obj.invoice_number.total_net_weight == export_obj.weight if com_export_obj.invoice_number else False),
        'cbm_status': (com_export_obj.invoice_number.total_cbm == export_obj.cbm if com_export_obj.invoice_number else False )
    }

    return render(request,"commercial_app/export/archive_details.html",context)


@login_required
def export_request_advance_payment_adjustment_views(request, pk,action):
    com_obj=export_models.CommercialExportRequests.objects.get(export_request__id=pk)
    try:
        advance_payment_obj = advance_payment_receiving_models.AdvancePaymentReceivings.objects.get(
            order__budget=com_obj.export_request.budget
        )
    except advance_payment_receiving_models.AdvancePaymentReceivings.DoesNotExist:
        messages.error(request, "Advance payment record not found.")
        return redirect("export_invoicing_billing_details", pk=com_obj.id)
    sizewise_obj = export_request_models.ExportSizewiseQuantity.objects.filter(
        export_request=com_obj.export_request
    )
    if action == 'adjusted':
        for obj in sizewise_obj:
            obj.billing_unit_price=(obj.size_scales.unit_price-advance_payment_obj.adjustment_rate)
            obj.save()
        com_obj.is_advance_adjusted=True
        com_obj.save()
        messages.success(request, "Advance payment adjusted successfully.")
    elif action == 'regain':
        for obj in sizewise_obj:
            obj.billing_unit_price=obj.size_scales.unit_price
            obj.save()
        com_obj.is_advance_adjusted=False
        com_obj.save()
        messages.success(request, "Advance payment regained successfully.")
    else:
        messages.error(request, "Invalid action.")
    return redirect("export_invoicing_billing_details", pk=com_obj.id)


@login_required
def export_bulk_action(request, action_type):
    selected_ids = request.POST.getlist('selected_ids')

    if not selected_ids:
        messages.warning(request, "No items selected.")
        if action_type == "fnb":
            return redirect('export_bill_collection_invoicing_index')
        elif action_type == "com":
            return redirect('export_invoicing_index')

        elif action_type == "mrd_req":
            return redirect('commercial_export_request_index')
    if action_type == "mrd_req":
        request_obj=export_request_models.ExportRequests.objects.filter(id__in=selected_ids)
        for obj in request_obj:
            if obj.is_archive == False:
                obj.is_archive=True
                obj.save()
            else:
                obj.is_archive=False
                obj.save()
        messages.success(request, f"{len(selected_ids)} Request Running/Archived.")
        return redirect('commercial_export_request_index')

    if action_type == "fnb":
        # If checkbox is sending FnbBExportRequests IDs
        f_nd_b_export_request_models.FnbBExportRequests.objects.filter(id__in=selected_ids).update(is_archive=True)
        messages.success(request, f"{len(selected_ids)} FNB records archived.")
        return redirect('export_bill_collection_invoicing_index')

    elif action_type == "com":
        # If checkbox is sending CommercialExportRequests IDs
        export_models.CommercialExportRequests.objects.filter(id__in=selected_ids).update(is_archive=True)
        messages.success(request, f"{len(selected_ids)} COM records archived.")
        return redirect('export_invoicing_index')

    else:
        messages.error(request, "Invalid action type.")
        return redirect('export_invoicing_index')
    


from django.http import JsonResponse
import math
def calculate_trucks(request):
    total_cbm = float(request.GET.get("total_cbm", 0))

    truck_types = {
        "Small Truck (18 CBM)": 18,
        "Medium Truck (30 CBM)": 30,
        "Large Truck (70 CBM)": 70,
    }

    results = {}
    for name, capacity in truck_types.items():
        # results[name] = math.ceil(total_cbm / capacity) if total_cbm > 0 else 0
        results[name] = (total_cbm / capacity) if total_cbm > 0 else 0

    return JsonResponse(results)


# COMMERCIAL INVOICE
@login_required
def commercial_invoice_view(request, pk):
    user_module_list = user_global_function.com_user_permission_check(request)
    com_obj=export_models.CommercialExportRequests.objects.get(id=pk)
    notif_obj=buyer_info_models.BuyerNotifiers.objects.filter(buyer=com_obj.export_request.budget.buyer_name)
    size_qty_obj=export_request_models.ExportSizewiseQuantity.objects.filter(export_request=com_obj.export_request)
    extra_cost_obj=export_request_models.CommercialExtraCostAdjustments.objects.filter(export_request=com_obj.export_request)
    shipped_value_in_words=amount_in_words(com_obj.shipped_value)

    sizescale_obj = size_qty_obj.values_list("size_scales__purchase_order_number", flat=True)
    order_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(sizescale_obj)).aggregate(total=Sum('quantity'))['total'] or 0



    context={
        'com_obj':com_obj,
        'notif_obj':notif_obj,
        "user_module_list": user_module_list,
        'size_qty_obj':size_qty_obj,
        'extra_cost_obj':extra_cost_obj,
        'shipped_value_in_words':shipped_value_in_words,
        'order_qty': order_qty,
        'short_over_qty': order_qty - com_obj.shipped_qty
    }
    return render(request,"commercial_app/export/commercial_invoice.html",context)

def amount_in_words(number):
    # Split integer and decimal parts
    integer_part = int(number)
    decimal_part = round((number - integer_part) * 100)

    # Convert integer part
    words = num2words(integer_part, lang='en').upper()

    # Handle decimal part if present
    if decimal_part > 0:
        words += " AND " + num2words(decimal_part, lang='en').upper()
    
    return words + " ONLY"


# FORWARDER NAME START

@login_required
def forwarder_name_index_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        
        obj_list = export_models.ForwarderName.all_objects.all().order_by('-id')
        
        page = request.GET.get('page')
        paginator = Paginator(obj_list, 30)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list,
            'user_module_list': user_module_list,
        }
        return render(request,"commercial_app/forwarder_name/index.html", context)
    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
        
    if user_obj.role == 'admin' or user_obj.role == 'regular_user':
        obj_list = export_models.ForwarderName.all_objects.all().order_by('-id')

    page = request.GET.get('page')
    paginator = Paginator(obj_list, 30)
    try:
        obj_list = paginator.page(page)
    except PageNotAnInteger:
        obj_list = paginator.page(1)
    except EmptyPage:
        obj_list = paginator.page(paginator.num_pages)

    context = {
        'obj_list': obj_list,
        'user_module_list': user_module_list,
        'user_obj': user_obj
    }
    return render(request,"commercial_app/forwarder_name/index.html", context)

@login_required
def forwarder_name_create_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        if request.method == "POST":
            form = commercial_export_forms.ForwarderNameForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Forwarder Name Created Successfully!!!")
                return redirect('forwarder_name_index')
            else:
                messages.error("Invalid form")
                return redirect('forwarder_name_index')
        else:
            form = commercial_export_forms.ForwarderNameForm()

    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.role == 'admin' or user_obj.role == 'regular_user':
        if request.method == "POST":
            form = commercial_export_forms.ForwarderNameForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Forwarder Name Created Successfully!!!")
                return redirect('forwarder_name_index')
            else:
                messages.error("Invalid form")
                return redirect('forwarder_name_index')
        else:
            form = commercial_export_forms.ForwarderNameForm()
        
    context = {
        'form': form,
        'user_module_list': user_module_list,
        'user_obj': user_obj
    }
    return render(request,"commercial_app/forwarder_name/create.html",context)

@login_required
def forwarder_name_update_view(request, pk):
    user_module_list = user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        get_obj = export_models.ForwarderName.all_objects.get(id=pk)
    if request.user.is_superuser == True:
        if request.method == "POST":
            form = commercial_export_forms.ForwarderNameForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Forwarder Name Updated Successfully!!!")
                return redirect('forwarder_name_index')
            else:
                messages.error("Invalid form")
                return redirect('forwarder_name_index')
        else:
            form = commercial_export_forms.ForwarderNameForm(instance=get_obj)

    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.role == 'admin' or user_obj.role == 'regular_user':
 
        get_obj = export_models.ForwarderName.all_objects.get(id=pk)

        if request.method == "POST":
            form = commercial_export_forms.ForwarderNameForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Forwarder Name Created Successfully!!!")
                return redirect('forwarder_name_index')
            else:
                messages.error("Invalid form")
                return redirect('forwarder_name_index')
        else:
            form = commercial_export_forms.ForwarderNameForm(instance=get_obj)
        
    context = {
        'form': form,
        'user_module_list': user_module_list,
        'user_obj': user_obj
    }
    return render(request,"commercial_app/forwarder_name/update.html",context)

@login_required
def forwarder_name_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(export_models.ForwarderName, id=pk)
        get_obj.delete()
        messages.success(request, "Forwarder Name Deleted Successfully!!!")
        return redirect('forwarder_name_index')
    except:
        messages.warning(request, "Delete is not possible")
        return redirect('forwarder_name_index')

@login_required
def forwarder_name_search_view(request):
    search_id = request.GET.get('search_id')
    if request.user.is_superuser:
        obj_list = (
            export_models.ForwarderName.all_objects.filter(name__icontains=search_id)|
            export_models.ForwarderName.all_objects.filter(contact__icontains=search_id)|
            export_models.ForwarderName.all_objects.filter(address__icontains=search_id)
        )
    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
       pass
    if user_obj.role == 'admin':
        obj_list = (
            export_models.ForwarderName.all_objects.filter(name__icontains=search_id)|
            export_models.ForwarderName.all_objects.filter(contact__icontains=search_id)|
            export_models.ForwarderName.all_objects.filter(address__icontains=search_id)
        )
    else:
        obj_list = (
            export_models.ForwarderName.objects.filter(name__icontains=search_id)|
            export_models.ForwarderName.objects.filter(contact__icontains=search_id)|
            export_models.ForwarderName.objects.filter(address__icontains=search_id)
        )
    context = {
        'obj_list': obj_list
    }
    return render(request,"commercial_app/forwarder_name/search.html",context)


@login_required
def bill_of_exchange_index_view(request):


    user_module_list = user_global_function.com_user_permission_check(request)

    status_filter = Q(submit_to_bill_realistion='not_submitted') | \
                    Q(submit_to_bill_realistion__isnull=True) | \
                    Q(submit_to_bill_realistion='back_to_com')
    if request.user.is_superuser == True:
        is_request_type = False

        grand_total_bill_submitted_value=0
        total_number_of_obj=0
        if request.method=="POST":
            filter_form = commercial_export_forms.BillOfExchangeFilterForm(request.POST)
            selected_files = request.POST.getlist('file')
            if selected_files:
                filter_form.fields['order'].queryset = files_models.BacklogBudgets.objects.filter(
                    file__id__in=selected_files
                )
            if filter_form.is_valid():
                request_type = filter_form.cleaned_data.get('request_type')
                files = filter_form.cleaned_data.get('file')
                orders = filter_form.cleaned_data.get('order')
                request_type = filter_form.cleaned_data.get('request_type')
                files = filter_form.cleaned_data.get('file')
                orders = filter_form.cleaned_data.get('order')

                # Base queryset
                qs = f_nd_b_export_request_models.FnbBExportRequests.objects.all().order_by('-id')

                # Request type filter
                if request_type == 'running':
                    qs = qs.filter(submit_to_bill_realistion__in=['not_submitted', None])
                elif request_type == 'archived':
                    qs = qs.filter(submit_to_bill_realistion__in=['submitted'])

                # File filter
                if files:
                    bill_ids = [] 
                    bill_of_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(
                        f_nd_b_request__in=qs,
                    )
                    for obj in bill_of_obj: 
                        if obj.com_request.export_request.budget.file_name in files: 
                            bill_ids.append(obj.f_nd_b_request.id)
                    qs = qs.filter(id__in=bill_ids)

                # Order filter
                if orders:
                    budget_ids = [item.budget.id for item in orders if item.budget]
                    bill_of_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(
                        f_nd_b_request__in=qs,
                    )
                    bill_ids = [] 
                    for obj in bill_of_obj: 
                        if obj.com_request.export_request.budget.id in budget_ids:
                            bill_ids.append(obj.f_nd_b_request.id)
                    qs = qs.filter(id__in=bill_ids)
            
                bill_collection_export_request_obj = qs
                grand_total_bill_submitted_value = qs.aggregate(total=Sum('bill_submitted_value'))['total'] or 0
                total_number_of_obj = qs.count()


        else:
            filter_form = commercial_export_forms.BillOfExchangeFilterForm()
            bill_collection_export_request_obj = (
            f_nd_b_export_request_models.FnbBExportRequests.objects
            .filter(status_filter)
            .order_by('-id')
        )
            total_number_of_obj = bill_collection_export_request_obj.count()
            page = request.GET.get('page', 1)
            paginator = Paginator(bill_collection_export_request_obj, 20)
            try:
                bill_collection_export_request_obj = paginator.page(page)
            except PageNotAnInteger:
                bill_collection_export_request_obj = paginator.page(1)
            except EmptyPage:
                bill_collection_export_request_obj = paginator.page(paginator.num_pages)



        context = {
            'user_module_list': user_module_list,
            'invoicing_export_request_obj':bill_collection_export_request_obj,
            'total_number_of_obj':total_number_of_obj,
            'filter_form': filter_form,

            'is_request_type' :is_request_type ,
            'grand_total_bill_submitted_value':grand_total_bill_submitted_value,

        }
        return render(request, 'commercial_app/bill_of_exchange/bill_of_exchange_index.html', context)


    try:
        user_obj = user_managaement_models.CommercialUsers.objects.get(
            user=request.user,
            module__module='Export'
        )
    except user_managaement_models.CommercialUsers.DoesNotExist:
        return render(
            request,
            'permission_app/permission_denied/account_index.html'
        )

    # ================= ADMIN =================
    if user_obj.role == 'admin':
        is_request_type = False

        grand_total_bill_submitted_value=0
        if request.method=="POST":
            filter_form = commercial_export_forms.BillOfExchangeFilterForm(request.POST)
            selected_files = request.POST.getlist('file')
            if selected_files:
                filter_form.fields['order'].queryset = files_models.BacklogBudgets.objects.filter(
                    file__id__in=selected_files
                )
            if filter_form.is_valid():
                request_type = filter_form.cleaned_data.get('request_type')
                files = filter_form.cleaned_data.get('file')
                orders = filter_form.cleaned_data.get('order')

                # Base queryset
                qs = f_nd_b_export_request_models.FnbBExportRequests.objects.all().order_by('-id')

                # Request type filter
                if request_type == 'running':
                    qs = qs.filter(submit_to_bill_realistion__in=['not_submitted', None])
                elif request_type == 'archived':
                    qs = qs.filter(submit_to_bill_realistion__in=['submitted'])

                # File filter
                if files:
                    bill_ids = [] 
                    bill_of_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(
                        f_nd_b_request__in=qs,
                    )
                    for obj in bill_of_obj: 
                        if obj.com_request.export_request.budget.file_name in files: 
                            bill_ids.append(obj.f_nd_b_request.id)
                    qs = qs.filter(id__in=bill_ids)

                # Order filter
                if orders:
                    budget_ids = [item.budget.id for item in orders if item.budget]
                    bill_of_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(
                        f_nd_b_request__in=qs,
                    )
                    bill_ids = [] 
                    for obj in bill_of_obj: 
                        if obj.com_request.export_request.budget.id in budget_ids:
                            bill_ids.append(obj.f_nd_b_request.id)
                    qs = qs.filter(id__in=bill_ids)
            
                bill_collection_export_request_obj = qs
                grand_total_bill_submitted_value = qs.aggregate(total=Sum('bill_submitted_value'))['total'] or 0
                total_number_of_obj = qs.count()





        else:
            filter_form = commercial_export_forms.BillOfExchangeFilterForm()
            bill_collection_export_request_obj = (
            f_nd_b_export_request_models.FnbBExportRequests.objects
            .filter(status_filter)
            .order_by('-id')
        )
            total_number_of_obj = bill_collection_export_request_obj.count()
            page = request.GET.get('page', 1)
            paginator = Paginator(bill_collection_export_request_obj, 20)
            try:
                bill_collection_export_request_obj = paginator.page(page)
            except PageNotAnInteger:
                bill_collection_export_request_obj = paginator.page(1)
            except EmptyPage:
                bill_collection_export_request_obj = paginator.page(paginator.num_pages)



        context = {
            'user_module_list': user_module_list,
            'invoicing_export_request_obj':bill_collection_export_request_obj,
            'total_number_of_obj':total_number_of_obj,
            'filter_form': filter_form,

            'is_request_type' :is_request_type ,
            'grand_total_bill_submitted_value':grand_total_bill_submitted_value,

        }
        return render(request, 'commercial_app/bill_of_exchange/bill_of_exchange_index.html', context)

    # ================= REGULAR USER =================
    elif user_obj.role == 'regular_user':
        budget_id = export_models.BudgetAlignCommercialUser.objects.filter(
            commercial_employee__user=request.user
        ).values_list('budget__id', flat=True)

        f_nd_b_request_id = f_nd_b_export_request_models.BillOfExchange.objects.filter(
            f_nd_b_request__export_request__budget__id__in=budget_id
        ).values_list('f_nd_b_request_id', flat=True)


        is_request_type = False

        grand_total_bill_submitted_value=0
        if request.method=="POST":
            filter_form = commercial_export_forms.BillOfExchangeFilterForm(request.POST)
            selected_files = request.POST.getlist('file')
            if selected_files:
                filter_form.fields['order'].queryset = files_models.BacklogBudgets.objects.filter(
                    file__id__in=selected_files
                )
            if filter_form.is_valid():
                # if filter_form.cleaned_data['request_type'] == 'all':
                #     is_request_type = True
                #     bill_collection_export_request_obj = (
                #     f_nd_b_export_request_models.FnbBExportRequests.objects
                #     .filter(
                #         status_filter,
                #         id__in=f_nd_b_request_id
                #     )
                #     .order_by('-id')
                #      )
                #     total_number_of_obj = bill_collection_export_request_obj.count()
                request_type = filter_form.cleaned_data.get('request_type')
                files = filter_form.cleaned_data.get('file')
                orders = filter_form.cleaned_data.get('order')

                # Base queryset
                qs = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(id__in=f_nd_b_request_id).order_by('-id')

                # Request type filter
                if request_type == 'running':
                    qs = qs.filter(submit_to_bill_realistion__in=['not_submitted', None])
                elif request_type == 'archived':
                    qs = qs.filter(submit_to_bill_realistion__in=['submitted'])

                if files:
                    bill_ids = [] 
                    bill_of_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(
                        f_nd_b_request__in=qs,
                    )
                    for obj in bill_of_obj: 
                        if obj.com_request.export_request.budget.file_name in files: 
                            bill_ids.append(obj.f_nd_b_request.id)
                    qs = qs.filter(id__in=bill_ids)

                # Order filter
                if orders:
                    budget_ids = [item.budget.id for item in orders if item.budget]
                    bill_of_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(
                        f_nd_b_request__in=qs,
                    )
                    bill_ids = [] 
                    for obj in bill_of_obj: 
                        if obj.com_request.export_request.budget.id in budget_ids:
                            bill_ids.append(obj.f_nd_b_request.id)
                    qs = qs.filter(id__in=bill_ids)
            
                bill_collection_export_request_obj = qs
                grand_total_bill_submitted_value = qs.aggregate(total=Sum('bill_submitted_value'))['total'] or 0
                total_number_of_obj = qs.count()





        else:
            filter_form = commercial_export_forms.BillOfExchangeFilterForm()
            bill_collection_export_request_obj = (
            f_nd_b_export_request_models.FnbBExportRequests.objects
            .filter(
                status_filter,
                id__in=f_nd_b_request_id
            )
            .order_by('-id')
            )
            total_number_of_obj = bill_collection_export_request_obj.count()
            page = request.GET.get('page', 1)
            paginator = Paginator(bill_collection_export_request_obj, 20)
            try:
                bill_collection_export_request_obj = paginator.page(page)
            except PageNotAnInteger:
                bill_collection_export_request_obj = paginator.page(1)
            except EmptyPage:
                bill_collection_export_request_obj = paginator.page(paginator.num_pages)



        context = {
            'user_module_list': user_module_list,
            'invoicing_export_request_obj':bill_collection_export_request_obj,
            'total_number_of_obj':total_number_of_obj,
            'filter_form': filter_form,

            'is_request_type' :is_request_type ,
            'grand_total_bill_submitted_value':grand_total_bill_submitted_value,

        }
        return render(request, 'commercial_app/bill_of_exchange/bill_of_exchange_index.html', context)













        
@login_required
def bill_of_exchange_index_archive_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        
        bill_collection_export_request_obj = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(submit_to_bill_realistion='submitted').order_by('-id')

        context = {
            'user_module_list': user_module_list,
            'invoicing_export_request_obj':bill_collection_export_request_obj,
#             'total_number_of_obj':total_number_of_obj,
#             'filter_form': filter_form,
#             'is_request_type' :is_request_type 
        }
        return render(request, 'commercial_app/bill_of_exchange/archive_bill_of_exchange_index.html', context)
    try:
        user_obj=user_managaement_models.CommercialUsers.objects.get(user=request.user,module__module='Export')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.role == 'admin':
        bill_collection_export_request_obj = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(submit_to_bill_realistion='submitted').order_by('-id')

        context = {
            'user_module_list': user_module_list,
            'invoicing_export_request_obj':bill_collection_export_request_obj,
#             'total_number_of_obj':total_number_of_obj,
#             'filter_form': filter_form,
#             'is_request_type' :is_request_type 
        }
        return render(request, 'commercial_app/bill_of_exchange/archive_bill_of_exchange_index.html', context)
    elif  user_obj.role == 'regular_user':
        budget_id=export_models.BudgetAlignCommercialUser.objects.filter(commercial_employee__user=request.user).values_list('budget__budget',flat=True)
        f_nd_b_request_id=f_nd_b_export_request_models.BillOfExchange.objects.filter(f_nd_b_request__export_request__budget__id__in=list(budget_id)).values_list('f_nd_b_request',flat=True)
        bill_collection_export_request_obj = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(submit_to_bill_realistion='submitted',id__in=list(f_nd_b_request_id)).order_by('-id')
        context = {
            'user_module_list': user_module_list,
            'invoicing_export_request_obj':bill_collection_export_request_obj,
#             'total_number_of_obj':total_number_of_obj,
#             'filter_form': filter_form,
#             'is_request_type' :is_request_type 
        }
        return render(request, 'commercial_app/bill_of_exchange/archive_bill_of_exchange_index.html', context)
@login_required
def add_export_bill_collection_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    if request.method == "POST":
        form = f_nd_b_bill_collection_forms.FnbBExportRequestsCreateForm(request.POST, request.FILES)

        fdbc_form = f_nd_b_bill_collection_forms.FDBCForm(request.POST)
        if form.is_valid() and fdbc_form.is_valid():
            invoice_no = form.cleaned_data['invoice_no']
            # bl_dates = set(invoice.bl_date for invoice in invoice_no)
            # if len(bl_dates) > 1:
            #     messages.error(request, "All selected invoices must have the same BL date!")
            #     return redirect('bill_of_exchange_list')
            try:
                with transaction.atomic():
                    instance = form.save(commit=False)
                    if fdbc_form.cleaned_data['fdbc']:
                        fdbc_instance = advance_payment_receiving_models.FDBC.objects.create(
                            fdbc=fdbc_form.cleaned_data['fdbc']
                        )
                        
                        instance.fdbc_no = fdbc_instance
                    instance.save()

                    if invoice_no:
                        for invoice in invoice_no:
                            f_nd_b_export_request_models.BillOfExchange.objects.create(
                                f_nd_b_request=instance,
                                com_request=invoice
                            )


                    messages.success(request, "Bill Collection Created Successfully!!!")
                    if form.cleaned_data.get('export_bill_collection_index') is True:
                        return redirect("export_index")
                    return redirect('bill_of_exchange_list')

            except Exception as e:
                messages.warning(request, f"Error: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")

            for field, errors in fdbc_form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            return redirect('bill_of_exchange_list')
    else:
        fdbc_form = f_nd_b_bill_collection_forms.FDBCForm()
        form = f_nd_b_bill_collection_forms.FnbBExportRequestsCreateForm()

    context = {
        'user_module_list': user_module_list,
        "fdbc_form": fdbc_form,
        "form": form,
    }

    return render(request,"commercial_app/bill_of_exchange/add_bill_collection.html", context)
@login_required
def add_export_bill_collection_new_view(request,pk):
    user_module_list = user_global_function.com_user_permission_check(request)

    if request.method == "POST":
        fnb_obj=f_nd_b_export_request_models.FnbBExportRequests.objects.get(id=pk)
        form = f_nd_b_bill_collection_forms.FnbBExportRequestsCreateForm(
            request.POST, request.FILES
        )

        if form.is_valid():
            # instance = form.save(commit=False)
            commercial_invoice=form.cleaned_data['invoice_no']
            for invoice_no in commercial_invoice:
                f_nd_b_export_request_models.BillOfExchange.objects.create(f_nd_b_request= fnb_obj,com_request=invoice_no)
    
            messages.success(
                request,
                "Export Bill Collection created successfully!"
            )
            return redirect("export_bill_collection_details", pk=pk)
        else:
            messages.error(request, "Please correct the errors below.")

    else:
        form = f_nd_b_bill_collection_forms.FnbBExportRequestsCreateForm()

    context = {
        "user_module_list": user_module_list,
        "form": form,
    }

    return render(
        request,
        "commercial_app/bill_of_exchange/add_bill_single_collection.html",
        context
    )

@login_required
def export_bill_collection_details_views(request, pk):
   
    user_module_list = user_global_function.com_user_permission_check(request)
    bill_collection_export_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(f_nd_b_request__id = pk).first()
    fnb_obj = get_object_or_404(f_nd_b_export_request_models.FnbBExportRequests, id=bill_collection_export_obj.f_nd_b_request.id)
    export_obj = get_object_or_404(export_request_models.ExportRequests,id=bill_collection_export_obj.com_request.export_request.id)
    queryset = export_request_models.ExportSizewiseQuantity.objects.filter(
        export_request=export_obj
    )
    export_packing_list_obj = export_request_models.ExportPackingList.objects.filter(
        export_request=export_obj
    )

    total_export_qty = queryset.aggregate(total=Sum('export_qty'))['total'] or 0
    total_export_value = queryset.aggregate(total=Sum('export_value'))['total'] or 0

    if request.method == "POST":
        form = f_nd_b_bill_collection_forms.FnbBExportRequestsForm(request.POST, request.FILES, instance=fnb_obj)
        if fnb_obj.fdbc_no:
            fdbc_form=f_nd_b_bill_collection_forms.FDBCForm(request.POST,instance=fnb_obj.fdbc_no)
        else:
            fdbc_form=f_nd_b_bill_collection_forms.FDBCForm(request.POST)
        if form.is_valid() and fdbc_form.is_valid():
            instance = form.save(commit=False)
            fdbc_instance=fdbc_form.save()
            
            instance.fdbc_no = fdbc_instance
            instance.save()

            messages.success(request, "Bill Collection updated successfully!!!")
            if form.cleaned_data.get('export_bill_collection_index') is True:
                return redirect("export_index")
            return redirect("export_bill_collection_details", pk=pk)
        else:
            messages.error(request, "Please correct the errors below.")
            return redirect("export_bill_collection_details", pk=pk)
    else:
        form = f_nd_b_bill_collection_forms.FnbBExportRequestsForm(instance=fnb_obj)
        if fnb_obj.fdbc_no:
            fdbc_form=f_nd_b_bill_collection_forms.FDBCForm(instance=fnb_obj.fdbc_no)
        else:
            fdbc_form=f_nd_b_bill_collection_forms.FDBCForm()
    bill_of_exchange_obj=f_nd_b_export_request_models.BillOfExchange.objects.filter(f_nd_b_request=fnb_obj)

    context = {
        "user_module_list": user_module_list,
        "export_obj": export_obj,
        "export_packing_list_obj": export_packing_list_obj,
        "queryset": queryset,
        "form": form,
        "fnd_obj": fnb_obj,
        'bill_collection_export_obj':bill_collection_export_obj,
        'total_export_qty': total_export_qty,
        'total_export_value': total_export_value,
        'bill_of_exchange_obj':bill_of_exchange_obj,
        'fdbc_form':fdbc_form
    }

    return render(request,"commercial_app/bill_of_exchange/bill_collection_details.html",context)

@login_required
def delete_bill_of_exchange(request, pk):
    bill = get_object_or_404(f_nd_b_export_request_models.BillOfExchange, pk=pk)

    # Optional permission check
    # if not request.user.has_perm("commercial_app.delete_billofexchange"):
    #     messages.error(request, "Permission denied")
    #     return redirect("dashboard")
    f_nd_b_obj=bill.f_nd_b_request
    temp_obj=f_nd_b_export_request_models.BillOfExchange.objects.filter(f_nd_b_request=f_nd_b_obj)
    if len(temp_obj)>1:
        bill.delete()
        messages.success(request, "Bill of Exchange deleted successfully")

        return redirect("export_bill_collection_details", pk=bill.f_nd_b_request.id)
    else:
        bill.delete()
        f_nd_b_obj.delete()
        messages.success(request, "Bill of Exchange deleted successfully")

        return redirect("bill_of_exchange_list")

@login_required
def export_bill_collection_archive_details_views(request, pk):
    user_module_list = user_global_function.com_user_permission_check(request)
    bill_collection_export_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(f_nd_b_request__id = pk).first()
    fnb_obj = get_object_or_404(f_nd_b_export_request_models.FnbBExportRequests, id=pk)
    try:
        export_obj = get_object_or_404(export_request_models.ExportRequests,id=bill_collection_export_obj.com_request.export_request.id)
    except:
        export_obj=None

    #com_export_obj= get_object_or_404(export_models.CommercialExportRequests, export_request=export_obj.id)
    com_export_obj= export_models.CommercialExportRequests.objects.filter(export_request=export_obj).values_list('export_request', flat=True)
    invoice_ids=f_nd_b_export_request_models.BillOfExchange.objects.filter(f_nd_b_request__id = pk).values_list('com_request',flat=True)
    com_export_obj_list=export_models.CommercialExportRequests.objects.filter(id__in=list(invoice_ids))
    try:
        commercial_doc_obj = get_object_or_404(export_models.CommercialDocumentChecklist, export_request=export_obj)
    except:
        commercial_doc_obj = None
    extra_cost_obj = export_request_models.CommercialExtraCostAdjustments.objects.filter(export_request=export_obj)
    queryset = export_request_models.ExportSizewiseQuantity.objects.filter(
        export_request=export_obj
    )
    export_packing_list_obj = export_request_models.ExportPackingList.objects.filter(
        export_request=export_obj
    )
    total_carton_qty = export_request_models.ExportSizewiseQuantity.objects.filter(export_request__id__in=list(com_export_obj)).aggregate(total=Sum('com_qty'))['total'] or 0
    total_export_value = export_request_models.ExportSizewiseQuantity.objects.filter(export_request__id__in=list(com_export_obj)).aggregate(total=Sum('com_value'))['total'] or 0
    total_carton_qty_merchant = queryset.aggregate(total=Sum('export_qty'))['total'] or 0
    total_export_value_merchant = queryset.aggregate(total=Sum('export_value'))['total'] or 0
    
    context = {
        "user_module_list": user_module_list,
        "export_obj": export_obj,
        "export_packing_list_obj": export_packing_list_obj,
        "queryset": queryset,
        'bill_collection_export_obj':fnb_obj,
        'com_export_obj':com_export_obj,
        'total_carton_qty': total_carton_qty,
        'extra_cost_obj': extra_cost_obj,
        'total_export_value': total_export_value,
        'commercial_doc_obj': commercial_doc_obj,
        'total_carton_qty_merchant': total_carton_qty_merchant,
        'total_export_value_merchant': total_export_value_merchant,
        'com_export_obj_list':com_export_obj_list,
    }

    return render(request,"commercial_app/bill_of_exchange/bill_collection_archive_details.html",context)

# @login_required
# def bill_collection_delete_view(request, pk):
#     # try:
#         bill_collection_export_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(f_nd_b_request__id = pk)
#         f_nd_b_request_obj = bill_collection_export_obj.values_list('f_nd_b_request', flat=True)
#         fnb_obj = get_object_or_404(f_nd_b_export_request_models.FnbBExportRequests, id__in=list(f_nd_b_request_obj))
#         fdbc_obj = get_object_or_404(advance_payment_receiving_models.FDBC, id=fnb_obj.fdbc_no.id)
    
#         with transaction.atomic():
#             bill_collection_export_obj.delete()
#             fnb_obj.delete()
#             if fdbc_obj:
#                 fdbc_obj.delete()
            
#             messages.success(request, "Bill Collection Deleted Successfully!!!")
#             return redirect('bill_of_exchange_list')
        
#     # except Exception as e:
#     #     messages.error(request, f"Delete is not Possible. Error: {str(e)}")
#     #     return redirect('bill_of_exchange_list')
@login_required
def bill_collection_delete_view(request, pk):
    try:
        bill_collection_export_qs = (
            f_nd_b_export_request_models.BillOfExchange.objects
            .filter(f_nd_b_request__id=pk)
        )

        f_nd_b_request_ids = bill_collection_export_qs.values_list(
            'f_nd_b_request', flat=True
        )

        fnb_obj = get_object_or_404(
            f_nd_b_export_request_models.FnbBExportRequests,
            id=pk
        )

        # ✅ SAFE: fdbc_no may be None
        fdbc_obj = None
        if fnb_obj.fdbc_no:
            fdbc_obj = advance_payment_receiving_models.FDBC.objects.filter(
                id=fnb_obj.fdbc_no.id
            ).first()

        with transaction.atomic():
            # if fdbc_obj:
            #     fdbc_obj.delete()
            bill_collection_export_qs.delete()
            fnb_obj.delete()



        messages.success(request, "Bill Collection Deleted Successfully!!!")
        return redirect('bill_of_exchange_list')      
    except Exception as e:
        messages.error(request, f"Delete is not Possible. Error: {str(e)}")
        return redirect('bill_of_exchange_list')

def ajax_load_invoice_no_from_order(request):
    order_id = request.GET.get('order_id')
    budget_ids = files_models.BacklogBudgets.objects.filter(id=order_id).values_list('budget', flat=True)
    if request.user.is_superuser:
        export_request_obj = export_models.CommercialExportRequests.objects.filter(export_request__budget__id__in=list(budget_ids),com_f_nd_b_export_request_bill_of_exchange__isnull=True,bl_date__isnull=False).order_by('-id')
        return render(request,"commercial_app/bill_of_exchange/load_invoice_no.html", {'export_request_obj': export_request_obj})
    try:
        user_obj = user_managaement_models.CommercialUsers.objects.get(
            user=request.user,
            module__module='Export'
        )
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')

    # ===== Admin =====
    if user_obj.role == 'admin':
        export_request_obj = export_models.CommercialExportRequests.objects.filter(export_request__budget__id__in=list(budget_ids),com_f_nd_b_export_request_bill_of_exchange__isnull=True,bl_date__isnull=False).order_by('-id')
    elif user_obj.role == 'regular_user':
        user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
            commercial_employee__user=request.user
        ).values_list('budget__budget', flat=True)
        export_request_obj = export_models.CommercialExportRequests.objects.filter(
            export_request__budget__id__in=list(user_budget_ids),
            com_f_nd_b_export_request_bill_of_exchange__isnull=True,bl_date__isnull=False
        ).order_by('-id')
    else:
        export_request_obj = export_models.CommercialExportRequests.objects.none()
    return render(request,"commercial_app/bill_of_exchange/load_invoice_no.html", {'export_request_obj': export_request_obj})