from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.contrib import messages
from ..forms import advance_adjustment_forms
from merchant_app.models import lot_number_models, purchase_order_models,budget_models,advance_adjustment_models,merchant_team_user_models,export_request_models
from f_nd_b_app.  models import files_models
from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.forms import modelformset_factory
from django import forms
from decimal import Decimal
from django.contrib.auth.decorators import login_required

@login_required
def advance_adjustment_index_view(request):
    # base queryset
    adjustment_obj = advance_adjustment_models.AdvanceAdjustmentRequests.objects.prefetch_related(
        'lot_advance_request__lot'
    ).none()
    if request.user.is_superuser:
        adjustment_obj = advance_adjustment_models.AdvanceAdjustmentRequests.objects.prefetch_related(
            'lot_advance_request__lot'
        ).order_by('-id')

    elif request.user.marchant_user_type == 'merchant_mother_admin':
        adjustment_obj = advance_adjustment_models.AdvanceAdjustmentRequests.objects.prefetch_related(
            'lot_advance_request__lot'
        ).order_by('-id')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        adjustment_obj = advance_adjustment_models.AdvanceAdjustmentRequests.objects.filter(
            budget__team__sister_organization__id=request.user.sister_organization.id
        ).prefetch_related(
            'lot_advance_request__lot'
        ).order_by('-id')
    elif request.user.marchant_user_type in ['merchant_team_admin', 'merchant_team_regular_user']:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(
            user=request.user
        ).values_list('team', flat=True)
        adjustment_obj = advance_adjustment_models.AdvanceAdjustmentRequests.objects.filter(
            budget__team__id__in=list(teams)
        ).prefetch_related(
            'lot_advance_request__lot'
        ).order_by('-id')

    context = {
        'adjustment_obj': adjustment_obj
    }
    return render(request, "merchant_app/advance_adjustment/advance_adjustment_index.html", context)

@login_required
def advance_adjustment_delete_view(request, pk):
    adjustment_obj = get_object_or_404(advance_adjustment_models.AdvanceAdjustmentRequests, id=pk)
    # Superuser can delete everything
    if request.user.is_superuser:
        advance_adjustment_models.AdvanceAdjustmentLot.objects.filter(advance_request=adjustment_obj).delete()
        adjustment_obj.delete()
        messages.success(request, "Adjustment request deleted successfully!")
        return redirect("advance-adjustment-index")

    # Other users: only delete if fnb_status is 'not_submitted'
    if adjustment_obj.fnb_status == "not_submitted" or adjustment_obj.fnb_status == "back_to_merchant" :
        advance_adjustment_models.AdvanceAdjustmentLot.objects.filter(advance_request=adjustment_obj).delete()
        adjustment_obj.delete()
        messages.success(request, "Adjustment request deleted successfully!")
    else:
        messages.error(request, "You cannot delete this adjustment request because it has already been submitted/approved.")

    return redirect("advance-adjustment-index")
def advance_adjustment_view(request):
    if request.method == "POST":
        form = advance_adjustment_forms.AdvanceAdjustmentForm(request.POST)
        formset = advance_adjustment_forms.LotNumberFormSet(request.POST,)
        if form.is_valid() and formset.is_valid():
            fnb_status = form.cleaned_data["fnb_status"]
            adjusted_value = form.cleaned_data["adjusted_value"]
            to_be_adjusted=form.cleaned_data['to_be_adjusted']
            till_shipped_adjusted_value=form.cleaned_data['till_shipped_adjusted_value']
            if fnb_status == "submitted":
                # 1. Adjusted values must match
                if to_be_adjusted != (adjusted_value + till_shipped_adjusted_value):
                    messages.error(
                        request,
                        "For submitted adjustments, Adjusted Value must equal To Be Adjusted."
                    )
                    return redirect("advance-adjustment")

                # 2. At least one adjustment_price must be filled
                has_adj_price = any(
                    f.cleaned_data.get("adjustment_price") not in [None, "", 0]
                    for f in formset
                    if f.cleaned_data and not f.cleaned_data.get("DELETE", False)
                )
                if not has_adj_price:
                    messages.error(
                        request,
                        "For submitted adjustments, you must enter at least one Adjustment Price in Lot details."
                    )
                    return redirect("advance-adjustment")
            advance_request = advance_adjustment_models.AdvanceAdjustmentRequests.objects.create(
                budget=form.cleaned_data["budget"],
                adjusted_value=form.cleaned_data["adjusted_value"],
                recive_date=form.cleaned_data["received_date"],
                fnb_status=form.cleaned_data["fnb_status"],
                mrd_remarks=form.cleaned_data["remarks"],
                to_be_adjusted=form.cleaned_data['to_be_adjusted']
            )
            # 2️⃣ Loop through each form in formset
            for f in formset:
                lot_id = f.instance.id   
                adjustment_price = f.cleaned_data.get("adjustment_price")

                if lot_id and adjustment_price is not None:
                    try:
                        lot_obj = lot_number_models.LotNumbers.objects.get(id=lot_id)
                        advance_adjustment_models.AdvanceAdjustmentLot.objects.create(
                            advance_request=advance_request,
                            lot=lot_obj,
                            adjustment_price=adjustment_price,
                        )
                    except lot_number_models.LotNumbers.DoesNotExist:
                        continue  # skip invalid lot

            messages.success(request, "Adjustment submitted successfully!")
            return redirect("advance-adjustment-index")
    else:
        form = advance_adjustment_forms.AdvanceAdjustmentForm()
        if request.user.is_superuser or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['budget'].queryset=budget_models.BudgetNames.objects.all().order_by('-id')
        elif request.user.marchant_user_type in ['merchant_team_admin', 'merchant_team_regular_user']:
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(
                user=request.user
            ).values_list('team', flat=True)
            form.fields['budget'].queryset=budget_models.BudgetNames.objects.filter(team__id__in=list(teams)).order_by('-id')
        formset = advance_adjustment_forms.LotNumberFormSet(queryset=lot_number_models.LotNumbers.objects.none())

    return render(request, "merchant_app/advance_adjustment/advance_adjustment_form.html", {"form": form, "formset": formset})


def load_lotnumbers_formset(request):
    if request.method == "POST":
        po_ids = request.POST.getlist("po_ids[]")
        queryset = lot_number_models.LotNumbers.objects.filter(purchase_number_id__in=po_ids,lot_request_for_advance__isnull=True).order_by('purchase_number','-id')
        formset = advance_adjustment_forms.LotNumberFormSet(queryset=queryset)
        html = render_to_string("merchant_app/advance_adjustment/lotnumber_formset.html", {"formset": formset}, request=request)
        return JsonResponse({"formset_html": html})
    return JsonResponse({"error": "Invalid request"}, status=400)


def load_budgets(request):
    file_id = request.GET.get("file_id")

    # get budget ids linked to this file
    budget_ids = files_models.FileBudgets.objects.filter(
        file__id=file_id
    ).values_list('budget', flat=True)

    # base queryset
    budgets = budget_models.BudgetNames.objects.none()

    # user-based filtering
    if request.user.is_superuser:
        budgets = budget_models.BudgetNames.all_objects.filter(
            id__in=list(budget_ids),
        ).order_by('-id')

    elif request.user.marchant_user_type == 'merchant_mother_admin':
        budgets = budget_models.BudgetNames.objects.filter(
            id__in=list(budget_ids),
        ).order_by('-id')

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        budgets = budget_models.BudgetNames.objects.filter(
            id__in=list(budget_ids),
        ).order_by('-id')

    elif request.user.marchant_user_type in ['merchant_team_admin', 'merchant_team_regular_user']:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(
            user=request.user
        ).values_list('team', flat=True)
        budgets = budget_models.BudgetNames.objects.filter(
            id__in=list(budget_ids),
            team__id__in=list(teams),
        ).order_by('-id')

    return render(
        request,
        "merchant_app/advance_adjustment/budget_dropdown.html",
        {"budgets": budgets}
    )


def load_purchase_orders(request):
    budget_id = request.GET.get("budget_id")
    po_ids=budget_models.BudgetPOS.objects.filter(budget_name__id=budget_id).values_list('purchase_order',flat=True)
    pos = purchase_order_models.PurchaseOrders.objects.filter(id__in=list(po_ids))
    return render(request, "merchant_app/advance_adjustment/po_dropdown.html", {"pos": pos})


@login_required
def advance_adjustment_detail_view(request, pk=None):
    adjustment_obj = None
    editable = True

    if pk :
        adjustment_obj = get_object_or_404(advance_adjustment_models.AdvanceAdjustmentRequests, id=pk)
        editable = adjustment_obj.fnb_status == 'not_submitted' or adjustment_obj.fnb_status == 'back_to_merchant' 
    if request.user.is_superuser or "advance_adjustment_approval" in request.user.merchant_permissions:
        editable = True
    # LotNumber FormSet for adjustment price

    LotFormSet = modelformset_factory(
        advance_adjustment_models.AdvanceAdjustmentLot,
        fields=("adjustment_price",),
        widgets={
            "adjustment_price": forms.NumberInput(
                attrs={"class": "form-control text-end", "placeholder": "Enter adjustment price","min": "0.01"}
            )
        },
        extra=0,
        can_delete=False,
    )

    if request.method == "POST":
        form = advance_adjustment_forms.AdvanceAdjustmentDetailsForm(request.POST, initial={
            'to_be_adjusted': adjustment_obj.to_be_adjusted if adjustment_obj else None,
            'received_date': adjustment_obj.recive_date if adjustment_obj else timezone.now().date(),
            'fnb_status': adjustment_obj.fnb_status if adjustment_obj else 'not_submitted',
        })

        formset = LotFormSet(request.POST)

        if form.is_valid() and formset.is_valid() and editable:
            # Update AdvanceAdjustmentRequests
            fnb_status = form.cleaned_data["fnb_status"]
            adjusted_value = form.cleaned_data["adjusted_value"]
            to_be_adjusted=form.cleaned_data['to_be_adjusted']
            till_shipped_adjusted_value=form.cleaned_data['till_shipped_adjusted_value'] 
            if fnb_status == "submitted":
                # 1. Adjusted values must match
                if to_be_adjusted != (adjusted_value + till_shipped_adjusted_value):
                    messages.error(
                        request,
                        "For submitted adjustments, Adjusted Value must equal To Be Adjusted."
                    )
                    return redirect("advance-adjustment-detail",pk=pk)

                # 2. At least one adjustment_price must be filled
                has_adj_price = any(
                    f.cleaned_data.get("adjustment_price") not in [None, "", 0]
                    for f in formset
                    if f.cleaned_data and not f.cleaned_data.get("DELETE", False)
                )
                if not has_adj_price:
                    messages.error(
                        request,
                        "For submitted adjustments, you must enter at least one Adjustment Price in Lot details."
                    )
                    return redirect("advance-adjustment-detail",pk=pk)
            if adjustment_obj:
                adjustment_obj.to_be_adjusted = form.cleaned_data['to_be_adjusted']
                adjustment_obj.adjusted_value = form.cleaned_data['adjusted_value']
                adjustment_obj.recive_date = form.cleaned_data['received_date']
                adjustment_obj.fnb_status = form.cleaned_data['fnb_status']
                adjustment_obj.save()

            # Save Lot adjustment prices
            for f in formset:
                lot_obj = f.instance
                adjustment_price = f.cleaned_data.get('adjustment_price')
                if lot_obj and adjustment_price is not None:
                    lot_obj.adjustment_price = adjustment_price
                    lot_obj.save()

            messages.success(request, "Advance Adjustment saved successfully!")
            return redirect('advance-adjustment-index')

        else:
            messages.error(request, "Please fix the errors below.")

    else:
        # GET request
        till_shipped_value=0
        lot_obj=adjustment_obj.lot_advance_request.all()
        for lot in lot_obj:
            size_obj=export_request_models.ExportSizewiseQuantity.objects.filter(size_scales__lot_number=lot.lot)
            for size in size_obj:
                till_shipped_value+=size.com_qty*size.adjustment_price
        form = advance_adjustment_forms.AdvanceAdjustmentDetailsForm(initial={
            'to_be_adjusted': adjustment_obj.to_be_adjusted if adjustment_obj else None,
            'received_date': adjustment_obj.recive_date if adjustment_obj else timezone.now().date(),
            'fnb_status': adjustment_obj.fnb_status if adjustment_obj else 'not_submitted',
            'till_shipped_adjusted_value':till_shipped_value
        })
        formset = LotFormSet(queryset=adjustment_obj.lot_advance_request.all().order_by('lot__purchase_number') if adjustment_obj else lot_number_models.LotNumbers.objects.none())
    
    context = {
        'form': form,
        'formset': formset,
        'adjustment_obj': adjustment_obj,
        'editable': editable,
    }
    return render(request, "merchant_app/advance_adjustment/advance_adjustment_detail.html", context)

@login_required
def advance_adjustment_lot_delete_view(request, lot_id):
    lot_obj = get_object_or_404(advance_adjustment_models.AdvanceAdjustmentLot, id=lot_id)
    parent_request = lot_obj.advance_request  # FK to AdvanceAdjustmentRequests

    # if parent_request.fnb_status not in ['not_submitted', 'back_to_merchant']:
    #     messages.error(request, "This adjustment cannot be modified anymore.")
    #     return redirect("advance-adjustment-detail", pk=parent_request.id)

    # Count how many lots are linked to this parent
    if parent_request.lot_advance_request.count() == 1:
        # If this is the last lot, delete parent as well
        lot_obj.delete()
        parent_request.delete()
        messages.success(request, "Lot adjustment and parent request deleted successfully!")
        return redirect("advance-adjustment-index")
    else:
        # Otherwise, just delete this lot
        lot_obj.delete()
        messages.success(request, "Lot adjustment deleted successfully!")
        return redirect("advance-adjustment-detail", pk=parent_request.id)
    
@login_required
def advance_adjustment_lot_entry_views(request,pk):
    adjustment_obj = get_object_or_404(advance_adjustment_models.AdvanceAdjustmentRequests, id=pk)
    runing_value=adjustment_obj.adjusted_value
    if request.method == "POST":
        form = advance_adjustment_forms.AdvanceAdjustmentLotEntryForm(request.POST)
        formset = advance_adjustment_forms.LotNumberFormSet(request.POST,)
        if form.is_valid() and formset.is_valid():
            total_value=0
            for f in formset:
                lot_id = f.instance.id     # hidden/input field
                adjustment_price = f.cleaned_data.get("adjustment_price")

                if lot_id and adjustment_price is not None:
                    try:
                        if adjustment_price !=0 :
                            lot_obj = lot_number_models.LotNumbers.objects.get(id=lot_id)
                            advance_adjustment_models.AdvanceAdjustmentLot.objects.create(
                                advance_request=adjustment_obj,
                                lot=lot_obj,
                                adjustment_price=adjustment_price,
                            )
                            total_value+=adjustment_price*lot_obj.balance_qty
                    except lot_number_models.LotNumbers.DoesNotExist:
                        continue  # skip invalid lot
            adjustment_obj.adjusted_value=runing_value+ Decimal(total_value)
            adjustment_obj.save()
            messages.success(request, "Adjustment submitted successfully!")
            return redirect("advance-adjustment-detail",pk)
    else:
        form = advance_adjustment_forms.AdvanceAdjustmentLotEntryForm()
        po_ids=budget_models.BudgetPOS.objects.filter(budget_name__id=adjustment_obj.budget.id).values_list('purchase_order',flat=True)
        form.fields['po'].queryset=purchase_order_models.PurchaseOrders.objects.filter(id__in=list(po_ids))
        formset = advance_adjustment_forms.LotNumberFormSet(queryset=lot_number_models.LotNumbers.objects.none())

    return render(request, "merchant_app/advance_adjustment/lot_entry.html", {"form": form, "formset": formset})