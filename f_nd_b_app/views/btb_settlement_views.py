from django.shortcuts import render
from f_nd_b_app.forms import btb_settlement_forms
from f_nd_b_app.models import back_to_back_models,beneficiary_companies,btb_settlement_models,bill_realisation_models
from merchant_app.models import btb_opening_request_models,budget_models,lot_number_models
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from . import global_functions
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from commercial_app.models import export_models
from django.db.models import Min, Max
@login_required
def btb_payment_settlement_approval_view(request):

    form = btb_settlement_forms.SetelmentFilterForm(request.POST or None)

    # Base queryset
    payments_qs = back_to_back_models.BTBPayments.objects.filter(
        due_date__isnull=False,
        is_payment_done=False,
        management_approval="not_submitted"
    ).order_by('due_date')
    grand_total_consignment_value=0
    grand_total_remaining_value=0
    payments = payments_qs
    page_obj = None

    # 🔹 POST → NO PAGINATION
    if request.method == "POST" and form.is_valid():

        action = request.POST.get("action")

        company = form.cleaned_data.get('company')
        file = form.cleaned_data.get('file')
        supplier = form.cleaned_data.get('supplier')
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        btb_payment_approval=request.POST.getlist('btb_payment_approval')
        sod_approval=request.POST.getlist('sod_approval')
        print('btb_payment_approval',sod_approval)
        if from_date and to_date:
            if from_date > to_date:
                messages.error(request, "From Date cannot be greater than To Date")
                return redirect('btb_payment_settlement_approval')
        if company:
            payments = payments.filter(
                btb_lc__parent_file__beneficiary_company=company
            )

        if file:
            payments = payments.filter(
                btb_lc__parent_file=file
            )

        if supplier:
            payments = payments.filter(
                btb_lc__supplier=supplier
            )

        if from_date and to_date:
            payments = payments.filter(
                due_date__range=(from_date, to_date)
            )

        if btb_payment_approval and action == "approve":
            back_to_back_models.BTBPayments.objects.filter(id__in=list(btb_payment_approval)).update(management_approval='Approved')
        if sod_approval and action == "approve":

            back_to_back_models.BTBPayments.objects.filter(id__in=list(sod_approval)).update(management_approval='Approved',is_sod=True)
        if btb_payment_approval or sod_approval:
            messages.success(request, "BTB Settlement Approved successfully")
            return redirect('btb_payment_settlement_approval')
        for item in payments:
            grand_total_consignment_value +=item.acceptance_value
            grand_total_remaining_value +=item.payment_pending
    # 🔹 GET → PAGINATION ENABLE
    else:
        paginator = Paginator(payments_qs, 20)  # 20 per page
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        payments = page_obj

    return render(request, "f_nd_b_app/btb_setelment/approval_index.html", {
        "form": form,
        "payments": payments,
        "page_obj": page_obj,
        'grand_total_consignment_value':grand_total_consignment_value,
        'grand_total_remaining_value':grand_total_remaining_value
    })
def btb_payment_settlement_view(request):

    form = btb_settlement_forms.SetelmentFilterForm(request.POST or None)

    # Base queryset
    payments_qs = back_to_back_models.BTBPayments.objects.filter(
        due_date__isnull=False,
        is_payment_done=False,
        management_approval="Approved"
    ).order_by('due_date')
    grand_total_consignment_value=0
    grand_total_remaining_value=0
    payments = payments_qs
    page_obj = None

    # 🔹 POST → NO PAGINATION
    if request.method == "POST" and form.is_valid():

        company = form.cleaned_data.get('company')
        file = form.cleaned_data.get('file')
        supplier = form.cleaned_data.get('supplier')
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        btb_payment_approval=request.POST.getlist('btb_payment_approval')
        if from_date and to_date:
            if from_date > to_date:
                messages.error(request, "From Date cannot be greater than To Date")
                return redirect('btb_payment_settlement')
        if company:
            payments = payments.filter(
                btb_lc__parent_file__beneficiary_company=company
            )

        if file:
            payments = payments.filter(
                btb_lc__parent_file=file
            )

        if supplier:
            payments = payments.filter(
                btb_lc__supplier=supplier
            )

        if from_date and to_date:
            payments = payments.filter(
                due_date__range=(from_date, to_date)
            )
        if btb_payment_approval:
            back_to_back_models.BTBPayments.objects.filter(id__in=list(btb_payment_approval)).update(management_approval='not_submitted',is_sod=False)
            messages.success(request, "BTB Settlement Successfully Returned to Management")
            return redirect('btb_payment_settlement')
        for item in payments:
            grand_total_consignment_value +=item.acceptance_value
            grand_total_remaining_value +=item.payment_pending
    # 🔹 GET → PAGINATION ENABLE
    else:
        paginator = Paginator(payments_qs, 20)  # 20 per page
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        payments = page_obj

    return render(request, "f_nd_b_app/btb_setelment/pending_index.html", {
        "form": form,
        "payments": payments,
        "page_obj": page_obj,
        'grand_total_consignment_value':grand_total_consignment_value,
        'grand_total_remaining_value':grand_total_remaining_value
    })

@login_required
def btb_settlement_create_views(request, pk):

    payment_obj = get_object_or_404(
        back_to_back_models.BTBPayments,
        id=pk
    )
    bank_accounts = beneficiary_companies.BankAccount.objects.filter(
        finance_company=payment_obj.btb_lc.parent_file.beneficiary_company,
        ac_type__purpose='btb'
    )
    # if request.user.is_superuser:
    #     old_payment_dene_obj=back_to_back_models.BTBPayments.objects.filter(due_date__isnull=False,
    #         is_payment_done=True)
    #     for temp in old_payment_dene_obj:

    breakdowns = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(
        payment_request_id=payment_obj.payment_request
    )
    order_obj=files_models.BacklogBudgets.objects.get(id=payment_obj.order_no_obj.id)


    initial_data = []
    for b in breakdowns:
        file_account_value = bill_realisation_models.FundAllocation.objects.filter(
            realisation__order_no__id=b.pi_breakdown.pi.parent_order.id,
            account=bank_accounts.first()
        ).aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')

        # file_total_payment_obj=btb_settlement_models.BTBSettlement.objects.filter(account=bank_accounts.first(),order__id=b.pi_breakdown.pi.parent_order.id)
        # order_total_payment=0
        # for item in file_total_payment_obj:
        #     order_total_payment +=item.final_payment
        order_total_payment=btb_settlement_models.BTBSettlementPI.objects.filter(btb_setelment__account=bank_accounts.first(),payment_pi_breakdown__pi_breakdown__pi__parent_order__id=b.pi_breakdown.pi.parent_order.id).aggregate(
                total=Sum('payment_value')
            )['total'] or 0
        order_balance = float(file_account_value) - order_total_payment
        initial_data.append({
            'payment_pi_breakdown': b.id,
            'pi_number': str(b.pi_breakdown.pi.pi_no),
            'received_qty': b.received_qty,
            'consignment_value': b.consignment_value,
            'balance':round(b.balance,2),
            'payment_value': 0,
            'file':f"{b.pi_breakdown.pi.parent_file}({b.pi_breakdown.pi.parent_order.order_no})",
            'order_balance':round(order_balance,2),
        })

    if request.method == "POST":

        form = btb_settlement_forms.BTBSettlementForm(
            request.POST,
            request.FILES
        )
        form.fields['account'].queryset = bank_accounts

        formset = btb_settlement_forms.BTBSettlementPIFormSet(
            request.POST
        )

        if form.is_valid() and formset.is_valid():

            settlement = form.save(commit=False)
            settlement.btb_payment_request = payment_obj
            settlement.order = order_obj
            settlement.file = payment_obj.btb_lc.parent_file
            settlement.save()

            for f in formset:
                if not f.cleaned_data:
                    continue

                pv = f.cleaned_data.get('payment_value')
                bid = f.cleaned_data.get('payment_pi_breakdown')

                if pv and pv > 0:
                    btb_settlement_models.BTBSettlementPI.objects.create(
                        btb_setelment=settlement,
                        payment_pi_breakdown_id=bid,
                        payment_value=pv
                    )

            documents = request.FILES.getlist('documents')

            if documents:
                for doc in documents:
                    btb_settlement_models.BTBSettlementDocument.objects.create(
                        btb_setelment=settlement,
                        document=doc
                    )

            messages.success(request, "BTB Settlement created successfully")
            return redirect('btb_payment_settlement_payment')

        else:
            print("FORM ERRORS:", form.errors)
            print("FORMSET ERRORS:", formset.errors)

    else:
        form = btb_settlement_forms.BTBSettlementForm(initial={
            'file': payment_obj.btb_lc.parent_file,
            'company': payment_obj.btb_lc.parent_file.beneficiary_company,
            'account': bank_accounts.first(),
            'company_balance': round(bank_accounts.first().balance,2) if bank_accounts.exists() else 0,
            'btb_payment_request': payment_obj.payment_request,
            'order_no':order_obj.order_no
        })
        form.fields['account'].queryset = bank_accounts

        formset = btb_settlement_forms.BTBSettlementPIFormSet(
            initial=initial_data
        )

    return render(
        request,
        "f_nd_b_app/btb_setelment/create.html",
        {
            'form': form,
            'formset': formset,
            'payment_obj': payment_obj,
            'order_obj':order_obj
        }
    )


@login_required
def btb_settlement_update_view(request, pk):

    settlement = get_object_or_404(
        btb_settlement_models.BTBSettlement,
        id=pk
    )

    payment_obj = settlement.btb_payment_request

    bank_accounts = beneficiary_companies.BankAccount.objects.filter(
        finance_company=settlement.file.beneficiary_company,
        ac_type__purpose='btb'
    )

    breakdowns = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(
        payment_request_id=payment_obj.payment_request
    )

    # existing PI settlement data
    existing_pi = btb_settlement_models.BTBSettlementPI.objects.filter(
        btb_setelment=settlement
    )

    initial_data = []

    for b in breakdowns:
        existing = existing_pi.filter(payment_pi_breakdown=b.id).first()
        file_account_value = bill_realisation_models.FundAllocation.objects.filter(
            realisation__order_no__id=b.pi_breakdown.pi.parent_order.id,
            account=bank_accounts.first()
        ).aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')

        # file_total_payment_obj=btb_settlement_models.BTBSettlement.objects.filter(account=bank_accounts.first(),order__id=b.pi_breakdown.pi.parent_order.id)
        # order_total_payment=0
        # for item in file_total_payment_obj:
        #     order_total_payment +=item.final_payment
        order_total_payment=btb_settlement_models.BTBSettlementPI.objects.filter(btb_setelment__account=bank_accounts.first(),payment_pi_breakdown__pi_breakdown__pi__parent_order__id=b.pi_breakdown.pi.parent_order.id).aggregate(
                total=Sum('payment_value')
            )['total'] or 0
        order_balance = float(file_account_value) - order_total_payment
        initial_data.append({
            'payment_pi_breakdown': b.id,
            'pi_number': str(b.pi_breakdown.pi.pi_no),
            'received_qty': b.received_qty,
            'consignment_value': b.consignment_value,
            'balance': b.balance,
            'payment_value': existing.payment_value if existing else 0,
            'file':f"{b.pi_breakdown.pi.parent_file}({b.pi_breakdown.pi.parent_order.order_no})",
            'order_balance':round(order_balance,2),
        })

    if request.method == "POST":

        form = btb_settlement_forms.BTBSettlementForm(
            request.POST,
            request.FILES,
            instance=settlement
        )

        form.fields['account'].queryset = bank_accounts

        formset = btb_settlement_forms.BTBSettlementPIFormSet(
            request.POST
        )

        if form.is_valid() and formset.is_valid():
            settlement = form.save(commit=False)
    
            settlement.save()
          


            # পুরানো PI settlement delete
            existing_pi.delete()

            for f in formset:
                if not f.cleaned_data:
                    continue

                pv = f.cleaned_data.get('payment_value')
                bid = f.cleaned_data.get('payment_pi_breakdown')

                if pv and pv > 0:
                    btb_settlement_models.BTBSettlementPI.objects.create(
                        btb_setelment=settlement,
                        payment_pi_breakdown_id=bid,
                        payment_value=pv
                    )

            # new documents add
            documents = request.FILES.getlist('documents')
            print('documents',documents)
            if documents:
                for doc in documents:
                    btb_settlement_models.BTBSettlementDocument.objects.create(
                        btb_setelment=settlement,
                        document=doc
                    )

            messages.success(request, "BTB Settlement updated successfully")
            return redirect('btb_payment_settlement_payment')

        else:
            print("FORM ERRORS:", form.errors)
            print("FORMSET ERRORS:", formset.errors)

    else:

        form = btb_settlement_forms.BTBSettlementForm(
            instance=settlement,
            initial={
                'order_no': settlement.order.order_no,
                'documents':settlement.document
            }
        )

        form.fields['account'].queryset = bank_accounts

        formset = btb_settlement_forms.BTBSettlementPIFormSet(
            initial=initial_data
        )

    return render(
        request,
        "f_nd_b_app/btb_setelment/update.html",
        {
            'form': form,
            'formset': formset,
            'payment_obj': payment_obj,
            'settlement': settlement,
            'order_obj': settlement.order,
            'existing_documents': settlement.btbsetelment_pi_doc.all()
        }
    )

@login_required
def btb_settlement_doc_delete(request, pk):
    doc = get_object_or_404(
        btb_settlement_models.BTBSettlementDocument,
        pk=pk
    )

    settlement_id = doc.btb_setelment.id

    # optional: physical file delete
    if doc.document:
        doc.document.delete(save=False)

    doc.delete()

    messages.success(request, "Document deleted successfully")
    return redirect('btb_payment_settlement_update', pk=settlement_id)

@login_required
def btb_settlement_delete(request, pk):
    # Main settlement object
    settlement = get_object_or_404(btb_settlement_models.BTBSettlement, pk=pk)

    # 1️⃣ Delete related PI entries
    btb_settlement_models.BTBSettlementPI.objects.filter(btb_setelment=settlement).delete()

    # 2️⃣ Delete related documents
    btb_settlement_models.BTBSettlementDocument.objects.filter(btb_setelment=settlement).delete()

    # 3️⃣ Delete the settlement itself
    back_to_back_models.BTBPayments.objects.filter(id=settlement.btb_payment_request.id).update(is_payment_done=False)
    settlement.delete()

    messages.success(request, "BTB Settlement deleted successfully.")
    return redirect('btb_payment_settlement_payment')
@login_required
def btb_settlement_index(request):

    form = btb_settlement_forms.BTBSettlementIndexFilterForm(
        request.POST or None
    )
    base_qs = btb_settlement_models.BTBSettlement.objects.select_related(
        'company',
        'file',
        'account',
        'order',
        'btb_payment_request',
        'btb_payment_request__btb_lc',
        'btb_payment_request__btb_lc__supplier'
    ).order_by('-payment_date')

    settlements = None
    page_obj = None
    grand_total = 0

    # 🔹 POST → FILTER ONLY (NO PAGINATION)
    if request.method == "POST" and form.is_valid():

        settlements = base_qs

        company = form.cleaned_data.get('company')
        file = form.cleaned_data.get('file')
        supplier = form.cleaned_data.get('supplier')
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        if from_date and to_date:
            if from_date > to_date:
                messages.error(request, "From Date cannot be greater than To Date")
                return redirect('btb_payment_settlement_payment')
        if company:
            settlements = settlements.filter(company=company)

        if file:
            settlements = settlements.filter(file=file)

        if supplier:
            settlements = settlements.filter(
                btb_payment_request__btb_lc__supplier=supplier
            )

        if from_date and to_date:
            settlements = settlements.filter(
                payment_date__range=(from_date, to_date)
            )
        elif from_date:
            settlements = settlements.filter(payment_date__gte=from_date)
        elif to_date:
            settlements = settlements.filter(payment_date__lte=to_date)

        # 🔥 Grand total (POST full data)
        for obj in settlements:
            grand_total +=obj.final_payment
        # grand_total = settlements.aggregate(
        #     total=Sum('final_payment')
        # )['total'] or 0

    # 🔹 GET → PAGINATION ENABLE
    else:
        paginator = Paginator(base_qs, 20)  # 20 rows per page
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        settlements = page_obj

        # 🔥 Page-wise total (optional)
        # grand_total = base_qs.aggregate(
        #     total=Sum('final_payment')
        # )['total'] or 0

    return render(
        request,
        'f_nd_b_app/btb_setelment/btb_settlement_index.html',
        {
            'form': form,
            'settlements': settlements,
            'page_obj': page_obj,
            'grand_total': grand_total
        }
    )

from f_nd_b_app.models import files_models
# @login_required
# def order_financial_summary_modal_load(request,id):
#     payment_obj = get_object_or_404(
#         back_to_back_models.BTBPayments,
#         id=id
#     )
#     paymnet_req_obj=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=payment_obj.payment_request)
#     for item in paymnet_req_obj:
#         order = files_models.BacklogBudgets.objects.get(id=item.pi_breakdown.pi.parent_order.id)
#         order_summary = global_functions.orderwise_financial_summary(order)
#         btb_account_obj=beneficiary_companies.BankAccount.objects.filter(finance_company=order.file.beneficiary_company,ac_type__purpose='btb')
#         data ={
#             'pi':item.pi_breakdown.pi,
#             'file':order_summary['file'],
#             'order_no':order_summary['order_no'],  
#             'order_value':order_summary['order_value'],
#             'btb_budget':order_summary['btb_budget'],
#             'gmt_qty':order_summary['gmt_qty'],
#             'submitted_export_request':order_summary['submitted_export_request'],
#             'invoiced_value':order_summary['invoiced_value'],
#             'bill_of_exchange':order_summary['bill_of_exchange'],
#             'realization':order_summary['realization'],
#             'balance':order_summary['balance'],
#             'btb_budget':order_summary['btb_budget'],
#             'total_document_requested':order_summary['total_document_requested'],
#             'paid_amount':order_summary['paid_amount'],
#             # 'btb_account_obj':btb_account_obj,
#             'total_btb_open':order_summary['total_btb_open']


#         }
#     context={
#         'data':data
#     }
#     return render(request,'f_nd_b_app/btb_setelment/order_financial_summary_modal_load.html',context)
    
@login_required
def order_financial_summary_modal_load(request, id):
    payment_obj = get_object_or_404(
        back_to_back_models.BTBPayments,
        id=id
    )

    paymnet_req_qs = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(
        payment_request=payment_obj.payment_request
    )

    data_list = []
    
    for item in paymnet_req_qs:
        grand_total_order_wise_acceptance_value=0
        grand_total_order_wise_maturity_value=0
        order = files_models.BacklogBudgets.objects.get(
            id=item.pi_breakdown.pi.parent_order.id
        )
        order_summary = global_functions.orderwise_financial_summary(order)
        temp_obj=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi__parent_order__id=order.id,payment_request__btb_payment_req__maturity_date__isnull=False)
        for payment in temp_obj:
            grand_total_order_wise_maturity_value+=payment.consignment_value
        # obj=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi__parent_order__id=order.id,payment_request__btb_payment_req__maturity_date__isnull=True,)
        obj=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi__parent_order__id=order.id,payment_request__f_nd_b_submission='doc_approved_management',)
        for item in obj:
            grand_total_order_wise_acceptance_value += item.consignment_value
        btb_account_obj = beneficiary_companies.BankAccount.objects.filter(
            finance_company=order.file.beneficiary_company,
            ac_type__purpose='btb'
        ).first()
        file_gmt=files_models.BudgetExtraInfo.objects.filter(order__file=item.pi_breakdown.pi.parent_order.file,heading='gmt_qty').aggregate(heading_value=Sum('heading_value'))['heading_value'] or 0
        budget_id=files_models.BacklogBudgets.objects.filter(file=order.file).values_list('budget',flat=True)
        invoiced_value_obj = export_models.CommercialExportRequests.objects.filter(export_request__budget__id__in=list(budget_id))
        export_qty=0
        for temp in invoiced_value_obj:
            export_qty+=temp.actual_total_qty

        # invoiced_value = export_models.InvoiceSizewiseQuantity.objects.filter(export_request__budget=budget).aggregate(invoice_value=Sum('com_value'))['invoice_value'] or 0
        # extra_invoiced_value = export_models.InvoiceExtraCost.objects.filter(export_request__budget=budget).aggregate(invoice_extra_cost=Sum('cost'))['invoice_extra_cost'] or 0
        budget_style_list=budget_models.Budgets.objects.filter(budget_name__id__in=list(budget_id)).values_list('style',flat=True)
        file_shipment_start_date, file_shipment_end_date = lot_number_models.LotNumbers.objects.filter(
            purchase_number__style__id__in=list(budget_style_list)
        ).aggregate(
            Min('shipment_date'),
            Max('shipment_date')
        ).values()
        if not file_shipment_start_date or not file_shipment_end_date:
            file_shipment_start_date = None
            file_shipment_end_date = None

        data_list.append({
            'pi':item.pi_breakdown.pi,
            'file': order_summary['file'],
            'order_no': order_summary['order_no'],
            'order_value': order_summary['order_value'],
            'btb_budget': order_summary['btb_budget'],
            'gmt_qty': int(order_summary['gmt_qty']),
            'order_export_qty': int(order_summary['export_qty']),
            'order_export_qty_balance': int(order_summary['gmt_qty']-order_summary['export_qty']),
            'submitted_export_request': order_summary['submitted_export_request'],
            'invoiced_value': order_summary['invoiced_value'],
            'bill_of_exchange': order_summary['bill_of_exchange'],
            'realization': order_summary['realization'],
            'balance': order_summary['balance'],
            'total_document_requested': order_summary['total_document_requested'],
            'paid_amount': order_summary['paid_amount'],
            'total_btb_open': order_summary['total_btb_open'],
            'btb_account_obj': btb_account_obj,
            'shipment_end_date':order_summary.get('shipment_end_date', None),
            'shipment_start_date':order_summary.get('shipment_start_date', None),
            'grand_total_order_wise_maturity_value':grand_total_order_wise_maturity_value,
            'grand_total_order_wise_acceptance_value':grand_total_order_wise_acceptance_value,
            'file_gmt':int(file_gmt),
            'export_qty':int(export_qty),
            'balance_qty':int(file_gmt-export_qty),
            'file_shipment_start_date':file_shipment_start_date,
            'file_shipment_end_date':file_shipment_end_date

        })

    context = {
        'data_list': data_list
    }

    return render(
        request,
        'f_nd_b_app/btb_setelment/order_financial_summary_modal_load.html',
        context
    )
@login_required
def pi_order_financial_summary_modal_load(request, id):
    data_list = []

    order = files_models.BacklogBudgets.objects.get(
        id=id
    )
    order_summary = global_functions.orderwise_financial_summary(order)
    grand_total_order_wise_maturity_value=0
    grand_total_order_wise_acceptance_value=0
    temp_obj=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi__parent_order__id=order.id,payment_request__btb_payment_req__maturity_date__isnull=False)
    for payment in temp_obj:
        grand_total_order_wise_maturity_value+=payment.consignment_value
    # obj=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi__parent_order__id=order.id,payment_request__btb_payment_req__maturity_date__isnull=True,)
    obj=btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi__parent_order__id=order.id,payment_request__f_nd_b_submission='doc_approved_management',)
    for item in obj:
        grand_total_order_wise_acceptance_value += item.consignment_value
    btb_account_obj = beneficiary_companies.BankAccount.objects.filter(
        finance_company=order.file.beneficiary_company,
        ac_type__purpose='btb'
    ).first()
    file_gmt=files_models.BudgetExtraInfo.objects.filter(order__file=order.file,heading='gmt_qty').aggregate(heading_value=Sum('heading_value'))['heading_value'] or 0
    budget_id=files_models.BacklogBudgets.objects.filter(file=order.file).values_list('budget',flat=True)
    invoiced_value_obj = export_models.CommercialExportRequests.objects.filter(export_request__budget__id__in=list(budget_id))
    export_qty=0
    for temp in invoiced_value_obj:
        export_qty+=temp.actual_total_qty

    # invoiced_value = export_models.InvoiceSizewiseQuantity.objects.filter(export_request__budget=budget).aggregate(invoice_value=Sum('com_value'))['invoice_value'] or 0
    # extra_invoiced_value = export_models.InvoiceExtraCost.objects.filter(export_request__budget=budget).aggregate(invoice_extra_cost=Sum('cost'))['invoice_extra_cost'] or 0
    budget_style_list=budget_models.Budgets.objects.filter(budget_name__id__in=list(budget_id)).values_list('style',flat=True)
    file_shipment_start_date, file_shipment_end_date = lot_number_models.LotNumbers.objects.filter(
        purchase_number__style__id__in=list(budget_style_list)
    ).aggregate(
        Min('shipment_date'),
        Max('shipment_date')
    ).values()
    if not file_shipment_start_date or not file_shipment_end_date:
        file_shipment_start_date = None
        file_shipment_end_date = None
    data_list.append({
        'pi':None,
        'file': order_summary['file'],
        'order_no': order_summary['order_no'],
        'order_value': order_summary['order_value'],
        'btb_budget': order_summary['btb_budget'],
        'gmt_qty': order_summary['gmt_qty'],
        'order_export_qty': int(order_summary['export_qty']),
        'order_export_qty_balance': int(order_summary['gmt_qty']-order_summary['export_qty']),
        'submitted_export_request': order_summary['submitted_export_request'],
        'invoiced_value': order_summary['invoiced_value'],
        'bill_of_exchange': order_summary['bill_of_exchange'],
        'realization': order_summary['realization'],
        'balance': order_summary['balance'],
        'total_document_requested': order_summary['total_document_requested'],
        'paid_amount': order_summary['paid_amount'],
        'total_btb_open': order_summary['total_btb_open'],
        'btb_account_obj': btb_account_obj,
        'shipment_end_date':order_summary.get('shipment_end_date', None),
        'shipment_start_date':order_summary.get('shipment_start_date', None),
        'grand_total_order_wise_maturity_value':grand_total_order_wise_maturity_value,
        'grand_total_order_wise_acceptance_value':grand_total_order_wise_acceptance_value,
        'file_gmt':int(file_gmt),
        'export_qty':int(export_qty),
        'balance_qty':int(file_gmt-export_qty),
        'file_shipment_start_date':file_shipment_start_date,
        'file_shipment_end_date':file_shipment_end_date

    })

    context = {
        'data_list': data_list
    }

    return render(
        request,
        'f_nd_b_app/btb_setelment/order_financial_summary_modal_load.html',
        context
    )
from django.http import JsonResponse
from decimal import Decimal
from django.db.models import Sum
def get_account_balance_ajax(request):
    account_id = request.GET.get('account_id')

    company_balance = Decimal('0.00')

    if account_id:
        try:
            account = beneficiary_companies.BankAccount.objects.get(id=account_id)

            current_balance = beneficiary_companies.AccountCurrentBalance.objects.filter(
                bank_account=account
            ).first()

            initial = current_balance.initial_amount if current_balance else Decimal('0.00')

            company_value = account.fund_allocations_amount.aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0.00')

            total_payment_obj=btb_settlement_models.BTBSettlement.objects.filter(account=account)
            total_payment=0
            for item in total_payment_obj:
                total_payment +=item.final_payment

            company_balance =round(float(company_value + initial) - total_payment,2)

        except:
            pass

    return JsonResponse({
        'company_balance': str(company_balance),
    })

def get_file_order_balance_ajax_temp(request):
    file_id = request.GET.get('file_id')
    account_id = request.GET.get('account_id')
    order_id = request.GET.get('order_id')

    file_balance = Decimal('0.00')
    order_balance = Decimal('0.00')
    print('a',account_id)
    if account_id:

        account = beneficiary_companies.BankAccount.objects.get(id=account_id)

        # -------- ORDER BALANCE --------
        if order_id:
            file_account_value = bill_realisation_models.FundAllocation.objects.filter(
                realisation__order_no__id=order_id,
                account=account
            ).aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0.00')

            order_total_payment=btb_settlement_models.BTBSettlementPI.objects.filter(btb_setelment__account=account,payment_pi_breakdown__pi_breakdown__pi__parent_order__id=order_id).aggregate(
                total=Sum('payment_value')
            )['total'] or 0

            # for item in file_total_payment_obj:
            #     order_total_payment +=item.final_payment
            order_balance = round(float(file_account_value) - order_total_payment,2)


        # -------- FILE BALANCE --------
        if file_id:
            file_account_value = bill_realisation_models.FundAllocation.objects.filter(
                realisation__file__id=file_id,
                account=account
            ).aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0.00')

            file_total_payment_obj=btb_settlement_models.BTBSettlement.objects.filter(account=account,file__id=file_id)
            file_total_payment=0
            for item in file_total_payment_obj:
                file_total_payment +=item.final_payment

            file_balance = round(float(file_account_value) - file_total_payment,2)


    return JsonResponse({
        'file_balance': str(file_balance),
        'order_balance': str(order_balance),
    })
# def get_balances_ajax(request):
#     company_id = request.GET.get('company_id')
#     file_id = request.GET.get('file_id')
#     account_id = request.GET.get('account_id')
#     order_id = request.GET.get('order_id')

#     file_balance = Decimal('0.00')
#     order_balance = Decimal('2.00')
#     company_balance = Decimal('0.00')
#     # print('account_id',account_id)
#     if order_id:
#         # print('order',order_id)
#         try:
#             account = beneficiary_companies.BankAccount.objects.get(id=account_id)
#             file = files_models.Files.objects.get(id=file_id)
#             file_acount_value = bill_realisation_models.FundAllocation.objects.filter(realisation__order_no__id=order_id,account__id=account_id).aggregate(
#                 total=Sum('amount')
#             )['total'] or Decimal('0.00')
#             file_total_payment_obj=btb_settlement_models.BTBSettlement.objects.filter(account=account,order__id=order_id)
#             file_total_payment=0
#             for item in file_total_payment_obj:
#                 file_total_payment +=item.final_payment
#             order_balance=(float(file_acount_value)-file_total_payment)
#             # print(' order_balance', order_balance)
#         except:
#             pass
#     if file_id:
#         try:
#             account = beneficiary_companies.BankAccount.objects.get(id=account_id)
#             file = files_models.Files.objects.get(id=file_id)
#             file_acount_value = bill_realisation_models.FundAllocation.objects.filter(realisation__file=file,account__id=account_id).aggregate(
#                 total=Sum('amount')
#             )['total'] or Decimal('0.00')
#             file_total_payment_obj=btb_settlement_models.BTBSettlement.objects.filter(account=account,file=file)
#             file_total_payment=0
#             for item in file_total_payment_obj:
#                 file_total_payment +=item.final_payment
#             file_balance=(float(file_acount_value)-file_total_payment)
#         except:
#             pass
#     # print('88888888',file_balance)
#     # print('account_id',account_id)
#     if account_id:
#         # try:
#             account = beneficiary_companies.BankAccount.objects.get(id=account_id)
#             current_balance = beneficiary_companies.AccountCurrentBalance.objects.filter(
#                 bank_account=account   # ⚠️ ধরে নিচ্ছি FK আছে
#             ).first()

#             initial = current_balance.initial_amount if current_balance else Decimal('0.00')

#             company_value = account.fund_allocations_amount.aggregate(
#                 total=Sum('amount')
#             )['total'] or Decimal('0.00')

#             total_payment_obj=btb_settlement_models.BTBSettlement.objects.filter(account=account)
#             total_payment=0
#             for item in total_payment_obj:
#                 total_payment +=item.final_payment
#             company_balance=(float(company_value+initial))-total_payment
#         # except:
#         #     pass

#     return JsonResponse({
#         'file_balance': str(file_balance),
#         'company_balance': str(company_balance),
#         'order_balance':str(order_balance)
#     })

def account_load_ajax(request):
    company_id = request.GET.get('company_id')
    bank_obj=beneficiary_companies.BankAccount.objects.filter(finance_company__id=company_id,ac_type__purpose='btb')
    context={
        'bank_obj':bank_obj
    }
    return render(request,'f_nd_b_app/btb_setelment/load_account.html',context)
def all_account_load_ajax(request):
    company_id = request.GET.get('company_id')
    bank_obj=beneficiary_companies.BankAccount.objects.filter(finance_company__id=company_id)
    context={
        'bank_obj':bank_obj
    }
    return render(request,'f_nd_b_app/btb_setelment/load_account.html',context)
def file_load_ajax(request):
    company_id = request.GET.get('company_id')
    file_obj=files_models.Files.objects.filter(beneficiary_company__id=company_id)
    context={
        'file_obj':file_obj
    }
    return render(request,'f_nd_b_app/btb_setelment/load_file.html',context)

def many_file_load_ajax(request):
    company_id = request.GET.getlist('company_id')
    file_obj=files_models.Files.objects.filter(beneficiary_company__id__in=company_id,is_active=True)
    context={
        'file_obj':file_obj
    }
    return render(request,'f_nd_b_app/btb_setelment/load_file.html',context)




def account_statement_report(request):

    form = btb_settlement_forms.AccountStatementFilterForm()
    
    statements = []
    opening_balance = 0
    total_cash_in = 0
    total_cash_out = 0
    closing_balance = 0
    show_report = False
    account=None
    from_date=None
    to_date=None
    if request.method == "POST":
        form = btb_settlement_forms.AccountStatementFilterForm(request.POST)

        if form.is_valid():
            show_report = True

            account = form.cleaned_data['account']
            from_date = form.cleaned_data['from_date']
            to_date = form.cleaned_data['to_date']
            if from_date and to_date:
                if from_date > to_date:
                    messages.error(request, "From Date cannot be greater than To Date")
                    return redirect('account_statement_report')
            # 🔹 Opening Balance
            previous_transactions = btb_settlement_models.AccountStatement.objects.filter(
                account=account,
                date__lt=from_date
            )

            total_in = previous_transactions.filter(
                cash_flow='cash_in'
            ).aggregate(Sum('amount'))['amount__sum'] or 0

            total_out = previous_transactions.filter(
                cash_flow='cash_out'
            ).aggregate(Sum('amount'))['amount__sum'] or 0
            inital_balance=0
            inital_balance_obj=beneficiary_companies.AccountCurrentBalance.objects.filter(bank_account=account).first()
            if inital_balance_obj:
                inital_balance=inital_balance_obj.initial_amount
            opening_balance = (total_in - total_out) + float(inital_balance)
            running_balance = opening_balance

            # 🔹 Current Transactions
            queryset = btb_settlement_models.AccountStatement.objects.filter(
                account=account,
                date__range=[from_date, to_date]
            ).order_by('date', 'id')

            for obj in queryset:

                if obj.cash_flow == 'cash_in':
                    running_balance += obj.amount
                    total_cash_in += obj.amount
                elif obj.cash_flow == 'cash_out':
                    running_balance -= obj.amount
                    total_cash_out += obj.amount

                statements.append({
                    'date': obj.date,
                    'narration': obj.narration,
                    'transaction': obj.transaction_type,
                    'debit': obj.amount if obj.cash_flow == 'cash_out' else '',
                    'credit': obj.amount if obj.cash_flow == 'cash_in' else '',
                    'balance': running_balance
                })

            closing_balance = running_balance

    context = {
        'form': form,
        'statements': statements,
        'opening_balance': opening_balance,
        'total_debit': total_cash_out,     # debit = টাকা গেছে
        'total_credit': total_cash_in,    # credit = টাকা এসেছে
        'closing_balance': closing_balance,
        'show_report': show_report,
        'account':account,
        'from_date':from_date,
        'to_date':to_date,
        'now':timezone.localtime(timezone.now()) + timedelta(hours=6)
    }

    return render(request, 'f_nd_b_app/btb_setelment/account_statement_report.html', context)
# def file_order_statement_report(request):

#     form = btb_settlement_forms.AccountStatementFileOrderFilterForm()
    
#     statements = []
#     opening_balance = 0
#     total_cash_in = 0
#     total_cash_out = 0
#     closing_balance = 0
#     show_report = False
#     account=None
#     from_date=None
#     to_date=None
#     if request.method == "POST":
#         form = btb_settlement_forms.AccountStatementFileOrderFilterForm(request.POST)

#         if form.is_valid():
#             show_report = True

#             account = form.cleaned_data['account']
#             from_date = form.cleaned_data['from_date']
#             to_date = form.cleaned_data['to_date']
#             if from_date and to_date:
#                 if from_date > to_date:
#                     messages.error(request, "From Date cannot be greater than To Date")
#                     return redirect('account_statement_report')
#             # 🔹 Opening Balance
#             previous_transactions = btb_settlement_models.AccountStatement.objects.filter(
#                 account=account,
#                 date__lt=from_date
#             )

#             total_in = previous_transactions.filter(
#                 cash_flow='cash_in'
#             ).aggregate(Sum('amount'))['amount__sum'] or 0

#             total_out = previous_transactions.filter(
#                 cash_flow='cash_out'
#             ).aggregate(Sum('amount'))['amount__sum'] or 0
#             inital_balance=0
#             inital_balance_obj=beneficiary_companies.AccountCurrentBalance.objects.filter(bank_account=account).first()
#             if inital_balance_obj:
#                 inital_balance=inital_balance_obj.initial_amount
#             opening_balance = (total_in - total_out) + float(inital_balance)
#             running_balance = opening_balance

#             # 🔹 Current Transactions
#             queryset = btb_settlement_models.AccountStatement.objects.filter(
#                 account=account,
#                 date__range=[from_date, to_date]
#             ).order_by('date', 'id')

#             for obj in queryset:

#                 if obj.cash_flow == 'cash_in':
#                     running_balance += obj.amount
#                     total_cash_in += obj.amount
#                 elif obj.cash_flow == 'cash_out':
#                     running_balance -= obj.amount
#                     total_cash_out += obj.amount

#                 statements.append({
#                     'date': obj.date,
#                     'narration': obj.narration,
#                     'transaction': obj.transaction_type,
#                     'debit': obj.amount if obj.cash_flow == 'cash_out' else '',
#                     'credit': obj.amount if obj.cash_flow == 'cash_in' else '',
#                     'balance': running_balance
#                 })

#             closing_balance = running_balance

#     context = {
#         'form': form,
#         'statements': statements,
#         'opening_balance': opening_balance,
#         'total_debit': total_cash_out,     # debit = টাকা গেছে
#         'total_credit': total_cash_in,    # credit = টাকা এসেছে
#         'closing_balance': closing_balance,
#         'show_report': show_report,
#         'account':account,
#         'from_date':from_date,
#         'to_date':to_date,
#         'now':timezone.localtime(timezone.now()) + timedelta(hours=6)
#     }

#     return render(request, 'f_nd_b_app/btb_setelment/file_order_statement_report.html', context)

def file_order_statement_report(request):

    form = btb_settlement_forms.AccountStatementFileOrderFilterForm()

    statements = []
    opening_balance = 0
    total_cash_in = 0
    total_cash_out = 0
    closing_balance = 0
    show_report = False
    account = None

    if request.method == "POST":
        form = btb_settlement_forms.AccountStatementFileOrderFilterForm(request.POST)

        if form.is_valid():
            show_report = True

            account = form.cleaned_data['account']
            file = form.cleaned_data.get('file')
            order_no = form.cleaned_data.get('order_no')

            # 🔹 Initial Balance
            initial_balance = 0
            balance_obj = beneficiary_companies.AccountCurrentBalance.objects.filter(
                bank_account=account
            ).first()

            if balance_obj:
                initial_balance = balance_obj.initial_amount
            if file or order_no:
                opening_balance = 0
            else:
                opening_balance = float(initial_balance)
            running_balance = opening_balance

            # 🔹 All Transactions (no date filter)
            queryset = btb_settlement_models.AccountStatement.objects.filter(
                account=account
            )

            if file:
                queryset = queryset.filter(file=file)

            if order_no:
                queryset = queryset.filter(order=order_no)

            queryset = queryset.order_by('date', 'id')

            for obj in queryset:
                if obj.cash_flow == 'cash_in':
                    running_balance += obj.amount
                    total_cash_in += obj.amount
                else:
                    running_balance -= obj.amount
                    total_cash_out += obj.amount

                statements.append({
                    'date': obj.date,
                    'narration': obj.narration,
                    'transaction': obj.transaction_type,
                    'debit': obj.amount if obj.cash_flow == 'cash_out' else '',
                    'credit': obj.amount if obj.cash_flow == 'cash_in' else '',
                    'balance': running_balance
                })

            closing_balance = running_balance

    context = {
        'form': form,
        'statements': statements,
        'opening_balance': opening_balance,
        'total_debit': total_cash_out,
        'total_credit': total_cash_in,
        'closing_balance': closing_balance,
        'show_report': show_report,
        'account': account,
        'now': timezone.localtime(timezone.now())
    }

    return render(
        request,
        'f_nd_b_app/btb_setelment/file_order_statement_report.html',
        context
    )


