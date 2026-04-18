from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import advance_payment_receiving_models
from ..forms import advance_payment_receiving_forms
from merchant_app.models import advance_adjustment_models,lot_number_models,export_request_models
# # Advance Payment Receiving Start
from merchant_app.forms import advance_adjustment_forms
from django.forms import modelformset_factory
from django import forms
from django.utils import timezone
@login_required
def advance_adjustment_index_view(request):
    # obj_list = advance_payment_receiving_models.AdvancePaymentReceivings.objects.all()
    archive_obj=advance_adjustment_models.AdvanceAdjustmentRequests.objects.prefetch_related(
        'lot_advance_request__lot'
    ).filter(fnb_status="approved")
    pending_obj=advance_adjustment_models.AdvanceAdjustmentRequests.objects.prefetch_related(
        'lot_advance_request__lot'
    ).filter(fnb_status='submitted')
    context = {
        'archive_obj': archive_obj,
        'pending_obj':pending_obj,
    }
    return render(request, 'f_nd_b_app/advance_adjustment/index.html', context)
@login_required
def advance_adjustment_detail_view(request, pk=None):
    adjustment_obj = None
    editable = True

    if pk:
        adjustment_obj = get_object_or_404(advance_adjustment_models.AdvanceAdjustmentRequests, id=pk)
        editable = adjustment_obj.fnb_status == 'submitted' or adjustment_obj.fnb_status == 'approved'

    # LotNumber FormSet for adjustment price

    LotFormSet = modelformset_factory(
        advance_adjustment_models.AdvanceAdjustmentLot,
        fields=("adjustment_price",),
        widgets={
            "adjustment_price": forms.NumberInput(
                attrs={"class": "form-control text-end", "placeholder": "Enter adjustment price"}
            )
        },
        extra=0,
        can_delete=False,
    )

    if request.method == "POST":
        form = advance_adjustment_forms.AdvanceAdjustmentDetailsFnbForm(request.POST, initial={
            'to_be_adjusted': adjustment_obj.to_be_adjusted if adjustment_obj else None,
            'received_date': adjustment_obj.recive_date if adjustment_obj else timezone.now().date(),
            # 'fnb_status': adjustment_obj.fnb_status if adjustment_obj else 'not_submitted',
        })

        formset = LotFormSet(request.POST)
        print('form',form.errors)
        print('form',formset.errors)
        if form.is_valid() and formset.is_valid():
            # Update AdvanceAdjustmentRequests
            if adjustment_obj:
                adjustment_obj.to_be_adjusted = form.cleaned_data['to_be_adjusted']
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
            return redirect('advance_adjustment_index_fnb')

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
        form = advance_adjustment_forms.AdvanceAdjustmentDetailsFnbForm(initial={
            'to_be_adjusted': adjustment_obj.to_be_adjusted if adjustment_obj else None,
            'received_date': adjustment_obj.recive_date if adjustment_obj else timezone.now().date(),
            'till_shipped_adjusted_value':till_shipped_value
            # 'fnb_status': adjustment_obj.fnb_status if adjustment_obj else 'not_submitted',
        })

        formset = LotFormSet(queryset=adjustment_obj.lot_advance_request.all() if adjustment_obj else lot_number_models.LotNumbers.objects.none())

    context = {
        'form': form,
        'formset': formset,
        'adjustment_obj': adjustment_obj,
        'editable': editable,
    }
    return render(request, "f_nd_b_app/advance_adjustment/details.html", context)
# @login_required
# def advance_payment_receiving_create_view(request):
#     if request.method == "POST":
#         form = advance_payment_receiving_forms.AdvancePaymentReceivingForm(request.POST, request.FILES)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Advance Payment Receivings Created Successfully!!!")
#             return redirect('advance_payment_receiving_index')
#         else:
#             messages.error(request, "Invalid Form")
#     else:
#         form = advance_payment_receiving_forms.AdvancePaymentReceivingForm()
#     context = {
#         'form': form
#     }
#     return render(request, 'f_nd_b_app/advance_payment_receiving/create.html', context)

# @login_required
# def advance_payment_receiving_update_view(request, pk):
#     get_obj = advance_payment_receiving_models.AdvancePaymentReceivings.objects.get(id=pk)
#     form = advance_payment_receiving_forms.AdvancePaymentReceivingForm(instance = get_obj)
#     if request.method == "POST":
#         form = advance_payment_receiving_forms.AdvancePaymentReceivingForm(request.POST, request.FILES, instance=get_obj)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Advance Payment Receivings Updated Successfully!!!")
#             return redirect('advance_payment_receiving_index')
#         else:
#             messages.error(request, "Invalid Form")
#     context = {
#         'form': form
#     }
#     return render(request, 'f_nd_b_app/advance_payment_receiving/update.html', context)

# @login_required
# def advance_payment_receiving_details_view(request, pk):
#     get_obj = advance_payment_receiving_models.AdvancePaymentReceivings.objects.get(id=pk)
#     revision_list = advance_payment_receiving_models.AdvancePaymentRevisions.objects.filter(adv_payment_receiving=get_obj.id)
#     form = advance_payment_receiving_forms.AdvancePaymentRevisionForm()
#     if request.method == "POST":
#         form = advance_payment_receiving_forms.AdvancePaymentRevisionForm(request.POST)
#         if form.is_valid():
#             instance = form.save(commit=False)
#             instance.adv_payment_receiving = get_obj
#             instance.save()
#             messages.success(request, "Revision Added Successfully!!!")
#             return redirect("advance_payment_receiving_details", get_obj.id)
#         else:
#             messages.error(request, "Invalid form")
#             return redirect("advance_payment_receiving_details", get_obj.id)
#     context = {
#         'get_obj': get_obj,
#         'form': form,
#         'obj_list': revision_list
#     }
#     return render(request, 'f_nd_b_app/advance_payment_receiving/details.html', context)

# @login_required
# def advance_payment_receiving_delete_view(request, pk):
#     try:
#         get_obj = get_object_or_404(advance_payment_receiving_models.AdvancePaymentReceivings, id=pk)
#         get_obj.delete()
#         messages.success(request, "Advance Payment Receivings Deleted Successfully!!!")
#         return redirect('advance_payment_receiving_index')
#     except:
#         messages.error(request, "Delete is not possible")
#         return redirect('advance_payment_receiving_index')
    

# @login_required
# def advance_payment_receiving_search_view(request):
#     adv_payment_rcv_id = request.GET.get('adv_payment_rcv_id')
#     obj_list = (advance_payment_receiving_models.AdvancePaymentReceivings.objects.filter(order__file__name__icontains=adv_payment_rcv_id)|
#                 advance_payment_receiving_models.AdvancePaymentReceivings.objects.filter(order__budget__name__icontains=adv_payment_rcv_id)|
#                 advance_payment_receiving_models.AdvancePaymentReceivings.objects.filter(order__order_no__icontains=adv_payment_rcv_id)|
#                 advance_payment_receiving_models.AdvancePaymentReceivings.objects.filter(amount__icontains=adv_payment_rcv_id)|
#                 advance_payment_receiving_models.AdvancePaymentReceivings.objects.filter(remarks__icontains=adv_payment_rcv_id)
#             ).order_by('-id')
    
#     return render(request, 'f_nd_b_app/advance_payment_receiving/search.html', {'obj_list': obj_list})
    
# # Advance Payment Receiving end

# # Advance Payment Revision start

# @login_required
# def advance_payment_revision_update_view(request, pk):
#     get_obj = advance_payment_receiving_models.AdvancePaymentRevisions.objects.get(id=pk)
#     form = advance_payment_receiving_forms.AdvancePaymentRevisionForm(instance = get_obj)
#     if request.method == "POST":
#         form = advance_payment_receiving_forms.AdvancePaymentRevisionForm(request.POST, instance=get_obj)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Advance Payment Revision Updated Successfully!!!")
#             return redirect('advance_payment_receiving_details', get_obj.adv_payment_receiving.id)
#         else:
#             messages.error(request, "Invalid Form")
#     context = {
#         'form': form
#     }
#     return render(request, 'f_nd_b_app/advance_pyment_revision/update.html', context)

# @login_required
# def advance_payment_revision_delete_view(request, pk):
#     try:
#         get_obj = get_object_or_404(advance_payment_receiving_models.AdvancePaymentRevisions, id=pk)
#         get_obj.delete()
#         messages.success(request, "Advance Payment Revision Deleted Successfully!!!")
#         return redirect('advance_payment_receiving_details', get_obj.adv_payment_receiving.id)
#     except:
#         messages.error(request, "Delete is not possible")
#         return redirect('advance_payment_receiving_details', get_obj.adv_payment_receiving.id)

# # Advance Payment Revision End

# #  FDBC Start

@login_required
def fdbc_index_view(request):
    obj_list = advance_payment_receiving_models.FDBC.objects.all()
    context = {
        'obj_list': obj_list
    }
    return render(request, 'f_nd_b_app/FDBC/index.html', context)

@login_required
def fdbc_create_view(request):
    if request.method == "POST":
        form = advance_payment_receiving_forms.FDBCForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "FDBC Created Successfully!!!")
            return redirect('fdbc_index')
        else:
            messages.error(request, "Invalid Form")
    else:
        form = advance_payment_receiving_forms.FDBCForm()
    context = {
        'form': form
    }
    return render(request, 'f_nd_b_app/FDBC/create.html', context)

@login_required
def fdbc_update_view(request, pk):
    get_obj = advance_payment_receiving_models.FDBC.objects.get(id=pk)
    form = advance_payment_receiving_forms.FDBCForm(instance = get_obj)
    if request.method == "POST":
        form = advance_payment_receiving_forms.FDBCForm(request.POST, instance=get_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "FDBC Updated Successfully!!!")
            return redirect('fdbc_index')
        else:
            messages.error(request, "Invalid Form")
    context = {
        'form': form
    }
    return render(request, 'f_nd_b_app/FDBC/update.html', context)

@login_required
def fdbc_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(advance_payment_receiving_models.FDBC, id=pk)
        get_obj.delete()
        messages.success(request, "FDBC Deleted Successfully!!!")
        return redirect('fdbc_index')
    except:
        messages.error(request, "Delete is not possible")
        return redirect('fdbc_index')
    
@login_required
def fdbc_search_view(request):
    fdbc_id = request.GET.get('fdbc_id')
    obj_list = advance_payment_receiving_models.FDBC.objects.filter(fdbc__icontains=fdbc_id).order_by('-id')
    return render(request, 'f_nd_b_app/FDBC/search.html', {'obj_list': obj_list})


#  FDBC End