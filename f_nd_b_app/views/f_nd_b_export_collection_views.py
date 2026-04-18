from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import f_nd_b_export_request_models,advance_payment_receiving_models
from merchant_app.models import export_request_models
from django.db.models import Q, Sum
from commercial_app.views import user_global_function
from f_nd_b_app.forms import f_nd_b_bill_collection_forms
from commercial_app.models import export_models
@login_required
def export_bill_collection_index_view(request):
    upcoming_export_request_obj = export_request_models.ExportRequests.objects.filter(com_submission='not_submitted').order_by('-id')
    context = {
        'upcoming_export_request_obj':upcoming_export_request_obj,
    }
    return render(request, 'f_nd_b_app/export/index.html', context)

@login_required
def export_bill_collection_archive_index_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    archive_export_request_obj = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(export_request__com_submission='submitted',is_archive=True).order_by('-id')
    context = {
        'user_module_list': user_module_list,
        'archive_export_request_obj':archive_export_request_obj
    }
    return render(request, 'f_nd_b_app/export/archive_index.html', context)

@login_required
def export_bill_collection_invoicing_index_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    bill_collection_export_request_obj = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(export_request__com_submission='submitted',is_archive=False).order_by('-id')
    context = {
        'user_module_list': user_module_list,
        'invoicing_export_request_obj':bill_collection_export_request_obj,
    }
    return render(request, 'f_nd_b_app/export/invoicing_index.html', context)

@login_required
def export_request_upcoming_details_views(request, pk):
    export_obj = get_object_or_404(export_request_models.ExportRequests, id=pk)
    queryset = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=export_obj)
    export_packing_list_obj = export_request_models.ExportPackingList.objects.filter(export_request=export_obj)
    context = {
        'export_obj': export_obj,
        'export_packing_list_obj': export_packing_list_obj,
        'queryset':queryset,
    }

    return render(request, 'f_nd_b_app/export/upcoming_details.html', context)

@login_required
def export_request_bill_collection_details_views(request, pk):
    bill_collection_export_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(f_nd_b_request__id = pk).first()
    fnd_obj = get_object_or_404(f_nd_b_export_request_models.FnbBExportRequests, id=bill_collection_export_obj.f_nd_b_request.id)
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
        form = f_nd_b_bill_collection_forms.FnbBExportRequestsForm(request.POST, request.FILES, instance=fnd_obj)

        fdbc_form = f_nd_b_bill_collection_forms.FDBCForm(request.POST)
        if form.is_valid() and fdbc_form.is_valid():
            instance = form.save(commit=False)
            if fdbc_form.cleaned_data['fdbc']:
                fdbc_instance = advance_payment_receiving_models.FDBC.objects.create(
                    fdbc=fdbc_form.cleaned_data['fdbc']
                    # Add other fields here
                )
                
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

        fdbc_form = f_nd_b_bill_collection_forms.FDBCForm()

        form = f_nd_b_bill_collection_forms.FnbBExportRequestsForm(instance=fnd_obj)

   

    context = {
        "export_obj": export_obj,
        "export_packing_list_obj": export_packing_list_obj,
        "queryset": queryset,
        "fdbc_form": fdbc_form,
        "form": form,
        'bill_collection_export_obj':bill_collection_export_obj,
        'total_export_qty': total_export_qty,
        'total_export_value': total_export_value
    }

    return render(request,"f_nd_b_app/export/bill_collection_details.html",context)



@login_required
def export_request_bill_collection_archive_details_views(request, pk):

    #bill_collection_export_obj = get_object_or_404(f_nd_b_export_request_models.FnbBExportRequests, id=pk)
    #export_obj = get_object_or_404(export_request_models.ExportRequests,id=bill_collection_export_obj.export_request.id)

    bill_collection_export_obj = f_nd_b_export_request_models.BillOfExchange.objects.filter(f_nd_b_request__id = pk).first()
    fnd_obj = get_object_or_404(f_nd_b_export_request_models.FnbBExportRequests, id=bill_collection_export_obj.f_nd_b_request.id)
    export_obj = get_object_or_404(export_request_models.ExportRequests,id=bill_collection_export_obj.com_request.export_request.id)
    com_export_obj= get_object_or_404(export_models.CommercialExportRequests, export_request=export_obj.id)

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
    total_carton_qty = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=com_export_obj.export_request).aggregate(total=Sum('com_ctn'))['total'] or 0
    total_export_value = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=export_obj).aggregate(total=Sum('com_value'))['total'] or 0
    context = {
        "export_obj": export_obj,
        "export_packing_list_obj": export_packing_list_obj,
        "queryset": queryset,
        'bill_collection_export_obj':fnd_obj,
        'com_export_obj':com_export_obj,
        'total_carton_qty': total_carton_qty,
        'extra_cost_obj': extra_cost_obj,
        'total_export_value': total_export_value,
        'commercial_doc_obj': commercial_doc_obj
    }

    return render(request,"f_nd_b_app/export/bill_collection_archive_details.html",context)



@login_required
def fnb_export_bill_collection_details_views(request, pk):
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
        form = f_nd_b_bill_collection_forms.FnbBExportRequestsActualDueDateForm(request.POST, request.FILES, instance=fnb_obj)

        if form.is_valid():
            obj = form.save(commit=False)

            # শুধু form এর field গুলো update হবে
            update_fields = [
                'remarks',
                'actual_due_date',
                'maturity_copy',
            ]

            # ✅ status থাকলে তবেই update
            status = form.cleaned_data.get('status')
            if status:
                obj.submit_to_bill_realistion = status
                update_fields.append('submit_to_bill_realistion')

            obj.save(update_fields=update_fields)
            messages.success(request, "Bill Collection updated successfully!!!")
            if form.cleaned_data.get('export_bill_collection_index') is True:
                return redirect("export_index")
            return redirect("actual_due_date_bill_realisation_index")
        else:
            messages.error(request, "Please correct the errors below.")
            return redirect("actual_due_date_bill_realisation_index")
    else:
        form = f_nd_b_bill_collection_forms.FnbBExportRequestsActualDueDateForm(instance=fnb_obj)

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
        'bill_of_exchange_obj':bill_of_exchange_obj
    }

    # return render(request,"commercial_app/bill_of_exchange/bill_collection_details.html",context)
    return render(request,"f_nd_b_app/export/actual_due_date_add.html",context)