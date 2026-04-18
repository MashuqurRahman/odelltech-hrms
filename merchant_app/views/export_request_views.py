from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.forms import modelformset_factory, inlineformset_factory
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db import IntegrityError, transaction
from django.db.models import Sum, Q
from datetime import date, datetime
from collections import defaultdict

# Local imports
from merchant_app.models import export_request_models,size_scale_models,sales_contract_models, style_models, buyer_info_models,advance_adjustment_models
from merchant_app.forms import export_request_forms
from f_nd_b_app.forms import budgets_forms
from merchant_app.views import consolidated_item_views, global_function
from registration_app.models import user_models
from . import user_wise_permission
from f_nd_b_app.models import files_models,f_nd_b_export_request_models
from merchant_app.models import merchant_team_user_models, budget_models
from commercial_app.models import export_models
@login_required

def export_request_list(request):
    form = export_request_forms.FileBudgetForm(request.POST or None)
    if request.user.is_superuser or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin':
        export_requests = export_request_models.ExportRequests.objects.all().order_by('-id')
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        export_requests = export_request_models.ExportRequests.objects.filter(budget__team__id__in=list(teams)).order_by('-id')

    if request.method == 'POST':
        if request.user.is_superuser or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin':
            export_requests = export_request_models.ExportRequests.objects.all().order_by('-id')
            file_id = request.POST.get('file')
            budgets_id = files_models.FileBudgets.objects.filter(file__id=file_id).values_list('budget',flat=True)
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id__in=list(budgets_id)).order_by('-id')

        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            export_requests = export_request_models.ExportRequests.objects.filter(budget__team__id__in=list(teams)).order_by('-id')
            file_id = request.POST.get('file')
            budgets_id = files_models.FileBudgets.objects.filter(file__id=file_id).values_list('budget',flat=True)
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id__in=list(budgets_id)).order_by('-id')
            
        if form.is_valid():
            budget = form.cleaned_data.get('budget')
            file = form.cleaned_data.get('file')

            if budget:
                export_requests = export_requests.filter(budget=budget)
            elif file:
                budget_ids = files_models.FileBudgets.objects.filter(file=file).values_list('budget_id', flat=True)
                export_requests = export_requests.filter(budget_id__in=budget_ids)
        else:
            pass
    page = request.GET.get('page', 1)

    paginator = Paginator(export_requests, 30)

    try:
        export_requests = paginator.page(page)
    except PageNotAnInteger:
        export_requests = paginator.page(1)
    except EmptyPage:
        export_requests = paginator.page(paginator.num_pages)
    context={
        'form': form,
        'export_requests': export_requests
    }
    return render(request, 'merchant_app/export/index.html', context)


@login_required
def export_request_create(request):
    form=export_request_forms.ExportRequestCreate()
    SizeScalesFormSet = export_request_forms.SizeScalesFormSet
    formset = SizeScalesFormSet(queryset=size_scale_models.SizeScales.objects.none())
    cost_formset = export_request_forms.CommercialExtraCostAdjustmentsFormSet(
            queryset=export_request_models.CommercialExtraCostAdjustments.objects.none(),prefix="costs"
        )
    if request.user.is_superuser or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=False).order_by('-id')
        form.fields['buyer_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=False, team__id__in=list(teams)).order_by('-id')
        form.fields['buyer_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
    if request.method == 'POST':
        
        form = export_request_forms.ExportRequestCreate(request.POST, request.FILES)
        formset = SizeScalesFormSet(request.POST)
        cost_formset = export_request_forms.CommercialExtraCostAdjustmentsFormSet(
            request.POST, request.FILES, prefix="costs"
        )
        if request.user.is_superuser or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=False).order_by('-id')
            form.fields['buyer_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=False, team__id__in=list(teams)).order_by('-id')
            form.fields['buyer_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
        if form.is_valid() and formset.is_valid() and cost_formset.is_valid():
            budget=form.cleaned_data['budget']

            packing_list = request.FILES.getlist('packing_list')
            sales_contract_ids = sales_contract_models.SalesContractBudgets.objects.filter(
                budget=budget
            ).values_list('sales_contract', flat=True)
            sales_contract_obj = sales_contract_models.BuyerSalesContracts.objects.filter(
                id__in=sales_contract_ids
            ).first()

            action = request.POST.get("action")
            budget_status=global_function.budget_value_check_export_request(budget)
            if budget_status == 'no_sales_contract':
                messages.warning(request, 'No Sales Contract found.')
                return redirect('export_request_create')

            elif budget_status == 'no_size_scale':
                messages.warning(request, 'No Size Scale found.')
                return redirect('export_request_create')

            elif budget_status is True:
                if action == "save":
                    if not any(
                        form_item.cleaned_data.get('export_qty') is not None
                        for form_item in formset.forms
                    ):
                        messages.warning(request, "Please enter at least one size scale qty!!!")
                    elif any(
                        (form_item.cleaned_data.get('export_qty') is not None and form_item.cleaned_data.get('export_qty') < 0)
                        for form_item in formset.forms
                    ):
                        messages.warning(request, "Export Qty must be positive!!!")
                    elif any(
                        (form_item.cleaned_data.get('export_ctn') is not None and form_item.cleaned_data.get('export_ctn') < 0)
                        for form_item in formset.forms
                    ):
                        messages.warning(request, "CTN must be positive!!!")
                    else:
                        export_request = form.save(commit=False)
                        export_request.sc_lc_number = sales_contract_obj
                        export_request.com_submission = "not_submitted"
                        export_request.save()
                        
                        for file in packing_list:
                            export_request_models.ExportPackingList.objects.create(export_request=export_request, packing_list=file)
                        for temp in cost_formset:
                            if temp.cleaned_data.get("heading") and temp.cleaned_data.get("cost") and temp.cleaned_data.get("documents") is not None:
                                extra_cost = temp.save(commit=False)
                                extra_cost.export_request = export_request
                                extra_cost.save()

                        for temp in formset:
                            size_scale=temp.instance
                            lot=size_scale.lot_number
                            advance_obj=advance_adjustment_models.AdvanceAdjustmentLot.objects.filter(lot=lot,advance_request__fnb_status='approved').first()
                            if advance_obj:
                                billing_unit_price=size_scale.unit_price - advance_obj.adjustment_price
                                adjustment_price=advance_obj.adjustment_price
                            else:
                                billing_unit_price=size_scale.unit_price
                                adjustment_price=0
                            export_qty=temp.cleaned_data['export_qty']
                            export_value=temp.cleaned_data['export_value']
                            export_ctn=temp.cleaned_data['export_ctn']
                            export_sku=temp.cleaned_data['sku_no']
                            export_hs_code=temp.cleaned_data['export_hs_code']
                            com_value=(billing_unit_price or 0) * (export_qty or 0)
                            if export_qty and export_value:
                                export_request_models.ExportSizewiseQuantity.objects.create(export_request=export_request,size_scales=size_scale,export_qty=export_qty,export_value=export_value,com_qty=export_qty,com_value=com_value,export_ctn=export_ctn,com_ctn=export_ctn,export_sku=export_sku,com_sku=export_sku,export_hs_code=export_hs_code,com_hs_code=export_hs_code,adjustment_price=adjustment_price,billing_unit_price=billing_unit_price)
                        messages.success(request, 'Success:  Export Request Created')     
                        return redirect('export_request_index')

                
                else:
                    if not any(
                        form_item.cleaned_data.get('export_qty') is not None
                        for form_item in formset.forms
                    ):
                        messages.warning(request, "Please enter at least one size scale qty!!!")
                    elif any(
                        (form_item.cleaned_data.get('export_qty') is not None and form_item.cleaned_data.get('export_qty') < 0)
                        for form_item in formset.forms
                    ):
                        messages.warning(request, "Export Qty must be positive!!!")
                    elif any(
                        (form_item.cleaned_data.get('export_ctn') is not None and form_item.cleaned_data.get('export_ctn') < 0)
                        for form_item in formset.forms
                    ):
                        messages.warning(request, "CTN must be positive!!!")
                    else:
                        export_request = form.save(commit=False)
                        export_request.sc_lc_number = sales_contract_obj
                        export_request.com_submission = "submitted"
                        export_request.save()

                        for file in packing_list:
                            export_request_models.ExportPackingList.objects.create(export_request=export_request, packing_list=file)
                        for temp in cost_formset:
                            if temp.cleaned_data.get("heading") and temp.cleaned_data.get("cost") is not None:
                                extra_cost = temp.save(commit=False)
                                extra_cost.export_request = export_request
                                extra_cost.save()

                        for temp in formset:
                            size_scale=temp.instance
                            lot=size_scale.lot_number
                            advance_obj=advance_adjustment_models.AdvanceAdjustmentLot.objects.filter(lot=lot,advance_request__fnb_status='approved').first()
                            if advance_obj:
                                billing_unit_price=size_scale.unit_price - advance_obj.adjustment_price
                                adjustment_price=advance_obj.adjustment_price
                            else:
                                billing_unit_price=size_scale.unit_price
                                adjustment_price=0
                            export_qty=temp.cleaned_data['export_qty']
                            export_value=temp.cleaned_data['export_value']
                            export_ctn=temp.cleaned_data['export_ctn']
                            export_sku=temp.cleaned_data['sku_no']
                            export_hs_code=temp.cleaned_data['export_hs_code']
                            com_value=(billing_unit_price or 0) * (export_qty or 0)
                            if export_qty and export_value:
                                export_request_models.ExportSizewiseQuantity.objects.create(export_request=export_request,size_scales=size_scale,export_qty=export_qty,export_value=export_value,com_qty=export_qty,com_value=com_value,export_ctn=export_ctn,com_ctn=export_ctn,export_sku=export_sku,com_sku=export_sku,export_hs_code=export_hs_code,com_hs_code=export_hs_code,adjustment_price=adjustment_price,billing_unit_price=billing_unit_price)
                        messages.success(request, 'All Information Succesfully Submitted to Commercial')     
                        return redirect('export_request_index')

            else:
                # budget_status contains mismatch details (already formatted string from function)
                messages.error(request, budget_status)
                return redirect('export_request_create')
           
    context={
        'form':form,
        'formset': formset,
        'cost_formset':cost_formset
    }
    return render(request, 'merchant_app/export/create.html',context)


@login_required
def export_request_update_view(request, pk):
    if request.method == "POST":
        checkbox_value = request.POST.get("merchantCheck")  # "yes" if checked, None if not

        get_obj = export_request_models.ExportRequests.objects.get(id=pk)
        get_obj.com_submission = "not_submitted"
        if checkbox_value == "yes":
            try:
                f_nd_b_export_request_models.FnbBExportRequests.objects.get(export_request=get_obj).delete()
            except:
                pass
            try:
                export_models.CommercialExportRequests.objects.get(export_request=get_obj).delete()
            except:
                pass
        else:
            print("Checkbox was NOT checked")
        get_obj.save()
        return redirect("export_request_details", get_obj.id)
    
        


from django.db.models import Case, When

# def ajax_form_size_scale_view(request):
#     lot_number_id = request.GET.getlist('lot_number[]')

#     queryset = size_scale_models.SizeScales.objects.filter(
#         lot_number__id__in=list(lot_number_id)
#     ).order_by('inseam','color', 'style_number')

#     # Alphabetic custom size priority
#     alpha_order = ["W44","W42","W40","W38","W36","W34","W32","W30","W28","60R","58R","56R","54R","52R","50R","48R","46R","44R","42R","40R","38R","36R","7xl","6xl","5xl","4xl","4xl","3xl","2xl","1xl", "xxxl","xxl","xl", "l", "m", "s","xs","xxs",]

#     # Size sort key
#     def size_sort_key(obj):
#         s = (obj.size or "").strip().lower()

#         # numeric sizes
#         if s.isdigit():
#             return (0, int(s))

#         # alphabetical fixed order
#         if s in alpha_order:
#             return (1, alpha_order.index(s))

#         # unknown → last
#         return (2, s)

#     # ----------------------------------------------------
#     # COLOR WISE GROUPING + SIZE WISE SORT
#     # ----------------------------------------------------
#     final_sorted_list = []

#     # unique color list maintain order
#     colors = queryset.values_list("color", flat=True).distinct()

#     for col in colors:
#         group = queryset.filter(color=col)
#         group_sorted = sorted(group, key=size_sort_key)
#         final_sorted_list.extend(group_sorted)

#     # convert list to ordered queryset
#     final_ids = [obj.id for obj in final_sorted_list]

#     preserved_order = Case(
#         *[When(id=pk, then=pos) for pos, pk in enumerate(final_ids)]
#     )

#     ordered_queryset = size_scale_models.SizeScales.objects.filter(
#         id__in=final_ids
#     ).order_by(preserved_order)

#     AccessoryFormset = modelformset_factory(
#         size_scale_models.SizeScales,
#         form=export_request_forms.SizeScalesForm,
#         extra=0
#     )

#     formset = AccessoryFormset(queryset=ordered_queryset)

#     return render(
#         request,
#         'merchant_app/export/load_size_scale.html',
#         {'formset': formset}
#     )
def ajax_form_size_scale_view(request):
    lot_number_id = request.GET.getlist('lot_number[]')

    queryset = size_scale_models.SizeScales.objects.filter(
        lot_number__id__in=lot_number_id
    )

    # ----------------------------------------------------
    # CUSTOM SIZE PRIORITY
    # ----------------------------------------------------
    alpha_order = [
        "w44","w42","w40","w38","w36","w34","w32","w30","w28",
        "60r","58r","56r","54r","52r","50r","48r","46r","44r","42r","40r","38r","36r",
        "7xl","6xl","5xl","4xl","3xl","2xl","1xl",
        "xxxl","xxl","xl","l","m","s","xs","xxs"
    ]

    # ----------------------------------------------------
    # SORT KEY → Style → Lot → Color → Inseam → Size
    # ----------------------------------------------------
    def size_sort_key(obj):
        # inseam → smallest first
        try:
            inseam_key = int(obj.inseam)
        except (TypeError, ValueError):
            inseam_key = 9999

        s = (obj.size or "").strip().lower()

        # size priority
        if s.isdigit():
            size_key = (0, int(s))
        elif s in alpha_order:
            size_key = (1, alpha_order.index(s))
        else:
            size_key = (2, s)

        # style_number ordering
        style_key = obj.style_number.style_number.lower() if obj.style_number else ""

        # lot_number ordering (assuming numeric id)
        lot_key = obj.lot_number.id if obj.lot_number else 9999

        color_key = obj.color.lower() if obj.color else ""

        return (style_key, lot_key, color_key, inseam_key, size_key)

    # ----------------------------------------------------
    # SORT THE QUERYSET
    # ----------------------------------------------------
    final_sorted_list = sorted(queryset, key=size_sort_key)

    # ----------------------------------------------------
    # PRESERVE ORDER IN QUERYSET
    # ----------------------------------------------------
    final_ids = [obj.id for obj in final_sorted_list]

    preserved_order = Case(
        *[When(id=pk, then=pos) for pos, pk in enumerate(final_ids)]
    )

    ordered_queryset = size_scale_models.SizeScales.objects.filter(
        id__in=final_ids
    ).order_by(preserved_order)

    # ----------------------------------------------------
    # FORMSET
    # ----------------------------------------------------
    AccessoryFormset = modelformset_factory(
        size_scale_models.SizeScales,
        form=export_request_forms.SizeScalesForm,
        extra=0
    )

    formset = AccessoryFormset(queryset=ordered_queryset)

    return render(
        request,
        'merchant_app/export/load_size_scale.html',
        {'formset': formset}
    )
# def ajax_form_size_scale_view_add_style(request):
#     lot_number_id = request.GET.getlist('lot_number[]')
#     request_obj_id = request.GET.get('request_id')
#     size_scale_id_list = export_request_models.ExportSizewiseQuantity.objects.filter(export_request__id=request_obj_id).values_list('size_scales', flat=True)
#     queryset = size_scale_models.SizeScales.objects.filter(lot_number__id__in=list(lot_number_id)).exclude(id__in=list(size_scale_id_list)).order_by('style_number')
    
#     formset = export_request_forms.SizeScalesFormSet(queryset=queryset)

#     return render(request, 'merchant_app/export/load_size_scale.html', {'formset': formset})

def ajax_form_size_scale_view_add_style(request):
    lot_number_id = request.GET.getlist('lot_number[]')
    request_obj_id = request.GET.get('request_id')

    # already added size scales
    size_scale_id_list = export_request_models.ExportSizewiseQuantity.objects.filter(
        export_request__id=request_obj_id
    ).values_list('size_scales', flat=True)

    queryset = size_scale_models.SizeScales.objects.filter(
        lot_number__id__in=lot_number_id
    ).exclude(
        id__in=size_scale_id_list
    )

    # ----------------------------------------------------
    # CUSTOM SIZE PRIORITY
    # ----------------------------------------------------
    alpha_order = [
        "w44","w42","w40","w38","w36","w34","w32","w30","w28",
        "60r","58r","56r","54r","52r","50r","48r","46r","44r","42r","40r","38r","36r",
        "7xl","6xl","5xl","4xl","3xl","2xl","1xl",
        "xxxl","xxl","xl","l","m","s","xs","xxs"
    ]

    # ----------------------------------------------------
    # SORT KEY → Style → Lot → Color → Inseam → Size
    # ----------------------------------------------------
    def size_sort_key(obj):
        # inseam smallest first
        try:
            inseam_key = int(obj.inseam)
        except (TypeError, ValueError):
            inseam_key = 9999

        s = (obj.size or "").strip().lower()

        # size priority
        if s.isdigit():
            size_key = (0, int(s))
        elif s in alpha_order:
            size_key = (1, alpha_order.index(s))
        else:
            size_key = (2, s)

        # safer style_number key
        style_key = obj.style_number.style_number.lower() if obj.style_number else ""

        # lot_number key (assuming numeric id)
        lot_key = obj.lot_number.id if obj.lot_number else 9999

        color_key = obj.color.lower() if obj.color else ""

        return (style_key, lot_key, color_key, inseam_key, size_key)

    # ----------------------------------------------------
    # APPLY SORT (Python level)
    # ----------------------------------------------------
    sorted_list = sorted(queryset, key=size_sort_key)

    # ----------------------------------------------------
    # PRESERVE ORDER IN QUERYSET
    # ----------------------------------------------------
    final_ids = [obj.id for obj in sorted_list]

    preserved_order = Case(
        *[When(id=pk, then=pos) for pos, pk in enumerate(final_ids)]
    )

    ordered_queryset = size_scale_models.SizeScales.objects.filter(
        id__in=final_ids
    ).order_by(preserved_order)

    # ----------------------------------------------------
    # FORMSET
    # ----------------------------------------------------
    formset = export_request_forms.SizeScalesFormSet(
        queryset=ordered_queryset
    )

    return render(
        request,
        'merchant_app/export/load_size_scale.html',
        {'formset': formset}
    )
@login_required
def export_request_details_views(request, pk):
    # export_obj = get_object_or_404(export_request_models.ExportRequests, id=pk)

    
    # export_obj=export_request_models.ExportSizewiseQuantity.objects.filter(export_request__budget__id=157)
    # for obj in export_obj:
    #     # print('jsjcdslk')
    #     size_scale=obj.size_scales
    #     lot=size_scale.lot_number
    #     advance_obj=advance_adjustment_models.AdvanceAdjustmentLot.objects.filter(lot=lot,advance_request__fnb_status='approved').first()
    #     if advance_obj:
    #         print('size_scale.unit_price',size_scale.purchase_order_number,   size_scale.unit_price,'advance_obj.adjustment_price',advance_obj.adjustment_price)
    #         billing_unit_price=size_scale.unit_price - advance_obj.adjustment_price
    #         adjustment_price=advance_obj.adjustment_price
    #     else:
    #         billing_unit_price=size_scale.unit_price
    #         adjustment_price=0
    #     obj.billing_unit_price=billing_unit_price
    #     obj.export_value=size_scale.unit_price*obj.export_qty
    #     obj.com_value=billing_unit_price*obj.export_qty
    #     obj.adjustment_price=adjustment_price
    #     obj.save()
    # temp_obj=export_models.InvoiceSizewiseQuantity.objects.filter(export_sizewise_qty=obj)
    # for temp in temp_obj:
    #     temp.billing_unit_price=billing_unit_price
    #     temp.adjustment_price=adjustment_price
    #     temp.com_value=temp.com_qty*billing_unit_price
    #     temp.save()
# print('khdskdskds')

    export_obj = export_request_models.ExportRequests.objects.select_related('sc_lc_number').get(id=pk)
    com_export_obj = export_models.CommercialExportRequests.objects.filter(export_request=export_obj.id)
    queryset = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=export_obj).order_by('size_scales__style_number', 'size_scales__color', 'size_scales__size')
    extra_cost_obj=export_request_models.CommercialExtraCostAdjustments.objects.filter(export_request=export_obj)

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

    # commercial_queryset = export_models.InvoiceSizewiseQuantity.objects.filter(
    #     export_request=export_obj,
    # ).order_by('export_sizewise_qty__size_scales__style_number', 'export_sizewise_qty__size_scales__color', 'export_sizewise_qty__size_scales__size')


    weight_status, cbm_status, total_carton_status = False, False, False
    for obj in com_export_obj:
        weight_status = obj.invoice_number.total_net_weight == export_obj.weight if obj.invoice_number else False
        cbm_status = obj.invoice_number.total_cbm == export_obj.cbm if obj.invoice_number else False
        total_carton_status = obj.total_cartoon_qty == export_obj.carton_qty


    total_carton_qty = export_models.InvoiceSizewiseQuantity.objects.filter(export_request=export_obj).aggregate(total=Sum('com_ctn'))['total'] or 0

    ExportSizewiseQuantityFormSet = export_request_forms.lastExportSizewiseQuantityFormSet
    cost_FormSet=export_request_forms.CommercialExtraCostAdjustmentsFormSetUpdate
    try:
        com_queryset = export_request_models.ExportSizewiseQuantity.objects.filter(
        export_request=export_obj
    ).order_by('size_scales__style_number', 'size_scales__color', 'size_scales__size')
    except:
        com_queryset=None

    group_data = defaultdict(list)
    if com_queryset:
        for form in com_queryset:
            key = (
                form.size_scales.style_number.style_number,
                form.size_scales.purchase_order_number.purchase_order_number,
                form.size_scales.lot_number.lot_number,
            )
            group_data[key].append(form)

    group_forms = [
        {
            'style': style,
            'po': po,
            'lot': lot,
            'forms': forms
        }
        for (style, po, lot), forms in group_data.items()
    ]

    if request.method == 'POST':
        delete_ids = request.POST.getlist('delete_packing_list_ids')
        if delete_ids:
            for pid in delete_ids:
                try:
                    del_obj = export_request_models.ExportPackingList.objects.get(id=pid)
                    del_obj.packing_list.delete(save=False) 
                    del_obj.delete()
                except export_request_models.ExportPackingList.DoesNotExist:
                    pass

            messages.success(request, "Selected packing lists deleted successfully.")
            return redirect('export_request_details', pk=pk)
        
        try:
            export_packing_list_obj = export_request_models.ExportPackingList.objects.filter(export_request=export_obj)
        except export_request_models.ExportPackingList.DoesNotExist:
            export_packing_list_obj = None
        form = export_request_forms.ExportRequestUpdateForms(request.POST, request.FILES,  instance=export_obj)
        # formset = ExportSizewiseQuantityFormSet(request.POST, queryset=queryset)
        formset = ExportSizewiseQuantityFormSet(request.POST, instance=export_obj)
        cost_formset=cost_FormSet(request.POST, request.FILES, queryset=extra_cost_obj)
        if request.POST.get('packing_list-clear') == 'on' and export_packing_list_obj:
            export_packing_list_obj.packing_list.delete(save=False)
            export_packing_list_obj.packing_list = None
            export_packing_list_obj.save()
        if form.is_valid() and formset.is_valid() and cost_formset.is_valid():
            submit_status=form.cleaned_data['com_submission']
            if not any(
                form_item.cleaned_data.get('export_qty') is not None
                for form_item in formset.forms
            ):
                messages.warning(request, "Please enter at least one size scale qty!!!")
                return redirect('export_request_details', pk=pk)
            elif any(
                (form_item.cleaned_data.get('export_qty') is not None and form_item.cleaned_data.get('export_qty') < 0)
                for form_item in formset.forms
            ):
                messages.warning(request, "Export Qty must be positive!!!")
                return redirect('export_request_details', pk=pk)
            elif any(
                (form_item.cleaned_data.get('export_ctn') is not None and form_item.cleaned_data.get('export_ctn') < 0)
                for form_item in formset.forms   
            ):
                messages.warning(request, "CTN must be positive!!!")
                return redirect('export_request_details', pk=pk)
            elif any(
                    form_item.cleaned_data.get('export_qty') is None
                    for form_item in formset.forms
                ):
                    messages.warning(request, "Export Qty cannot be empty!")
                    return redirect('export_request_details', pk=pk)
            else:
                form=form.save(commit=False)

                instances = formset.save(commit=False)
                for instance in instances:
                    instance.export_request = export_obj
                    instance.com_qty = instance.export_qty
                    instance.com_value = instance.export_value
                    instance.save()
                formset.save_m2m()

                export_invoice_obj=export_request_models.ExportSizewiseQuantity.objects.filter(export_request=export_obj)
                for item in export_invoice_obj:
                    size_scale=item.size_scales
                    lot=item.size_scales.lot_number
                    advance_obj=advance_adjustment_models.AdvanceAdjustmentLot.objects.filter(lot=lot,advance_request__fnb_status='approved').first()
                    if advance_obj:
                        billing_unit_price=size_scale.unit_price - advance_obj.adjustment_price
                        adjustment_price=advance_obj.adjustment_price
                    else:
                        billing_unit_price=size_scale.unit_price
                        adjustment_price=0
                    item.billing_unit_price = billing_unit_price
                    item.adjustment_price
                    item.save()

                cost_instances = cost_formset.save(commit=False)
                for cost in cost_instances:
                    cost.export_request = export_obj
                    cost.save()
                cost_formset.save_m2m()
                new_files = request.FILES.getlist('packing_list')
                
                if new_files:
                    for f in new_files:
                        export_request_models.ExportPackingList.objects.create(
                            export_request=export_obj,
                            packing_list=f
                        )

                if submit_status == 'submitted':
                    form.com_submission = submit_status
                    form.save()
                    messages.success(request, "Export Request and Sizewise Quantities updated successfully.")
                    return redirect('export_request_details', pk=pk)
                    
                elif submit_status == 'not_submitted':
                    form.com_submission='not_submitted'
                    form.save()
                    messages.success(request, "Export Request and Sizewise Quantities updated successfully.")
                return redirect('export_request_details', pk=pk)


             
        else:
            all_errors = []

            # main form errors
            for field, errors in form.errors.items():
                for error in errors:
                    all_errors.append(f"{field}: {error}")

            # sizewise formset errors
            for i, f in enumerate(formset.forms):
                for field, errors in f.errors.items():
                    for error in errors:
                        all_errors.append(f"Sizewise form {i+1} - {field}: {error}")

            # cost formset errors
            for i, f in enumerate(cost_formset.forms):
                for field, errors in f.errors.items():
                    for error in errors:
                        all_errors.append(f"Cost form {i+1} - {field}: {error}")

            if all_errors:
                for err in all_errors:
                    messages.error(request, err)
            else:
                messages.error(request, "Please correct the errors below.")
    else:
        form = export_request_forms.ExportRequestUpdateForms(instance=export_obj)
        if export_obj.buyer_bank:
            form.fields['buyer_bank'].queryset = buyer_info_models.BuyerBanks.objects.filter(id=export_obj.buyer_bank.id)
        try:
            export_packing_list_obj = export_request_models.ExportPackingList.objects.filter(export_request=export_obj)
            #form.fields['packing_list'].initial = export_packing_list_obj.packing_list
        except export_request_models.ExportPackingList.DoesNotExist:
            export_packing_list_obj=None
        # formset = ExportSizewiseQuantityFormSet(queryset=queryset)
        formset = ExportSizewiseQuantityFormSet(instance=export_obj)
        cost_formset=cost_FormSet(queryset=extra_cost_obj)

    total_value = queryset.aggregate(total_export_qty=Sum('export_qty'), total_export_value=Sum('export_value'))
    total_export_qty = total_value['total_export_qty'] or 0
    total_export_value = total_value['total_export_value'] or 0
    extra_cost_obj_value = export_request_models.CommercialExtraCostAdjustments.objects.filter(
        export_request=export_obj
    ).aggregate(cost_value=Sum('cost'))
    total_cost_value = extra_cost_obj_value['cost_value'] or 0
   

    
    # common_fields = [
    #     'dise_freight',
    #     'mode_of_shipment',
    #     'destination_country',
    #     'destination_port',
    #     'shipment_date',
    #     'cut_of_date',
    #     'ex_factory',
    #     'inspection_date',
    #     'ex_factory_date',
    #     'carton_qty',
    #     'weight',
    #     'cbm',
    # ]
    # changed_fields = {}

    # if com_export_obj:
    #     for field in common_fields:
    #         exp_val = getattr(export_obj, field)
    #         com_val = getattr(com_export_obj, field)
    #         # print('exp_val',exp_val,'com_val',com_val)
    #         if exp_val != com_val:
    #             changed_fields[field] = True



    context = {
        'export_obj': export_obj,
        'form': form,
        'formset': formset,
        'export_packing_list_obj': export_packing_list_obj,
        'queryset':queryset,
        "commercial_queryset_grouped": commercial_queryset_grouped,
        'com_queryset':com_queryset,
        'total_export_qty': total_export_qty,
        'total_export_value': total_export_value,
        'total_carton_qty': total_carton_qty,
        'extra_cost_obj':extra_cost_obj,
        'cost_formset':cost_formset,
        'group_forms': group_forms,
        'com_export_obj': com_export_obj,
        'total_carton_status': total_carton_status,
        'weight_status': weight_status,
        'cbm_status': cbm_status
    }

    return render(request, 'merchant_app/export/details.html', context)

@login_required
def export_request_delete(request, pk):
    export_obj = get_object_or_404(export_request_models.ExportRequests, id=pk)
    if export_obj.com_submission != 'submitted':
        export_request_models.ExportPackingList.objects.filter(export_request=export_obj).delete()
        export_request_models.ExportSizewiseQuantity.objects.filter(export_request=export_obj).delete()
        export_request_models.CommercialExtraCostAdjustments.objects.filter(export_request=export_obj).delete()
        try:
            f_nd_b_export_request_models.FnbBExportRequests.objects.get(export_request=export_obj).delete()
            export_models.CommercialExportRequests.objects.get(export_request=export_obj).delete()
        except:
            pass
        export_obj.delete()
        messages.success(request, "Export Request deleted successfully.")
        return redirect('export_request_index') 
    messages.error(request, "This Export Request has already been submitted and cannot be deleted.")
    return redirect('export_request_index')  
    

@login_required
def add_style_to_export_request(request, pk):
    get_obj = export_request_models.ExportRequests.objects.get(id=pk)
    SizeScalesFormSet = export_request_forms.SizeScalesFormSet
    formset = SizeScalesFormSet(queryset=size_scale_models.SizeScales.objects.none())

    if request.method == "POST":
        form = export_request_forms.ExportAddStyleForm(request.POST)
        formset = SizeScalesFormSet(request.POST)
        obj_budget_list = budget_models.Budgets.objects.filter(budget_name__id=get_obj.budget_id).values_list('style',flat=True)
        form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(obj_budget_list))

        if form.is_valid() and formset.is_valid():
            if not any(
                form.cleaned_data.get('export_qty')
                for form in formset.forms
            ):
                messages.warning(request, "Please add at least one size scale quantity!!!")
            elif any(
                (form_item.cleaned_data.get('export_ctn') is not None and form_item.cleaned_data.get('export_ctn') < 0)
                for form_item in formset.forms
            ):
                messages.warning(request, "CTN must be positive")
            elif any(
                (form_item.cleaned_data.get('export_qty') is not None and form_item.cleaned_data.get('export_qty') < 0)
                for form_item in formset.forms
            ):
                messages.warning(request, "Export Qty must be positive!!!")
            else:
                
                for temp in formset:
                    size_scale=temp.instance

                    lot=size_scale.lot_number
                    advance_obj=advance_adjustment_models.AdvanceAdjustmentLot.objects.filter(lot=lot,advance_request__fnb_status='approved').first()
                    if advance_obj:
                        billing_unit_price=size_scale.unit_price - advance_obj.adjustment_price
                        adjustment_price=advance_obj.adjustment_price
                    else:
                        billing_unit_price=size_scale.unit_price
                        adjustment_price=0

                    export_qty=temp.cleaned_data['export_qty']
                    export_value=temp.cleaned_data['export_value']
                    export_ctn=temp.cleaned_data['export_ctn']
                    export_sku=temp.cleaned_data['sku_no']
                    export_hs_code=temp.cleaned_data['export_hs_code']
                    if export_qty and export_value:

                        export_request_models.ExportSizewiseQuantity.objects.create(export_ctn=export_ctn, com_ctn=export_ctn, export_request=get_obj,size_scales=size_scale,export_qty=export_qty,export_value=export_value,com_qty=export_qty,com_value=export_value, export_sku=export_sku, com_sku=export_sku, export_hs_code=export_hs_code, com_hs_code=export_hs_code)

                messages.success(request, "Style added successfully!!!")
                return redirect("export_request_details", get_obj.id)
        else:
            messages.error(request, "Invalid form")
            return redirect("add_style_to_export_request", get_obj.id)
    else:
        form = export_request_forms.ExportAddStyleForm()
        obj_budget_list = budget_models.Budgets.objects.filter(budget_name__id=get_obj.budget_id).values_list('style',flat=True)
        form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(obj_budget_list))
    context = {
        'form': form,
        'get_obj': get_obj
    }
    return render(request, 'merchant_app/export/add_style.html', context)

@login_required
def delete_style_to_export_request(request, pk):
    get_obj = get_object_or_404(export_request_models.ExportSizewiseQuantity, id=pk)
    get_obj.delete()
    messages.success(request, "Sizewise quantity deleted successfully!!")
    return redirect("export_request_details", get_obj.export_request.id)


@login_required
def commercial_extra_cost_delete(request, pk):
    extra_cost = get_object_or_404(
        export_request_models.CommercialExtraCostAdjustments,
        id=pk
    )
    export_request_id = extra_cost.export_request.id if extra_cost.export_request else None

    # Delete immediately
    extra_cost.delete()
    messages.success(request, "Extra cost adjustment deleted successfully.")

    if export_request_id:
        return redirect("export_request_details", pk=export_request_id)
    return redirect("export_request_index")  # fallback


@login_required
def commercial_extra_cost_create(request, export_request_id):
    # Get the related ExportRequests object
    export_request = get_object_or_404(export_request_models.ExportRequests, id=export_request_id)

    if request.method == "POST":
        form = export_request_forms.CommercialExtraCostAdjustmentsForm(request.POST, request.FILES)
        if form.is_valid():
            extra_cost = form.save(commit=False)
            extra_cost.export_request = export_request
            extra_cost.save()
            messages.success(request, "Extra cost adjustment added successfully.")
            return redirect("export_request_details", pk=export_request_id)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = export_request_forms.CommercialExtraCostAdjustmentsForm()

    context = {
        "form": form,
        "export_request": export_request,
    }
    return render(request, "merchant_app/export/extra_cost_create.html", context)