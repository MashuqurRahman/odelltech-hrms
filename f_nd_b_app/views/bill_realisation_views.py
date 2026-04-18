from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from f_nd_b_app.models import back_to_back_models,files_models,f_nd_b_export_request_models,advance_payment_receiving_models,bill_realisation_models,beneficiary_companies
from f_nd_b_app.forms import bill_realisation_forms
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
# @login_required
# def bill_realisation_list(request):
#     realisations = bill_realisation_models.BillsRealisation.objects.select_related('fdbc').prefetch_related(
#         'fund_allocations__account__ac_type'
#     ).order_by('-payment_date')

#     account_types = beneficiary_companies.AccountType.objects.order_by('priority')
#     account_types_list = [ac.ac_head for ac in account_types]  # ['FC Held', 'Central', ...]

#     data = []

#     for r in realisations:
#         allocations = (
#             r.fund_allocations
#             .values('account__ac_type__ac_head')
#             .annotate(total=Sum('amount'))
#         )

#         # helper: return allocation amount by ac_head
#         def alloc(ac_head):
#             for a in allocations:
#                 if a['account__ac_type__ac_head'] == ac_head:
#                     return a['total']
#             return 0

#         # fixed BillsRealisation fields
#         print(' r.realised_value', r.realised_value)
#         row = {
#             'id':r.id,
#             'payment_date': r.payment_date,
#             'realised_date': r.realised_date,
#             'file_no': r.file,
#             'bank_sl_no': r.file.bank_sl_no,
#             'fdbc_no': r.fdbc if r.fdbc else '',
#             'actual_bill': r.realised_value,
#             'adjusted_against': r.bill_collcation.adjusted_value,
#             'submitted': r.bill_collcation.bill_submitted_value,
#             'realised': r.realised_value,
#             'short': (r.bill_collcation.bill_submitted_value - float(r.realised_value)),
#             'fac': r.fac,
#             'lac': r.lac,
#             'air': r.air_freight,
#             'fc': 0,
#             'fdbc': r.fdbc,
#             'remarks': r.remarks,
#         }

#         # dynamic account type columns (all account types)
#         for ac in account_types_list:
#             row[ac] = alloc(ac)

#         data.append(row)
#     total_columns_for_dollar = (
#         + 5  # Bills Realisation columns
#         + len(account_types_list)  # dynamic account types
#         # + 9  # Adjusted from Margin
#     )

#     # range(0, total_columns_for_dollar) পাঠানো
#     dollar_range = range(total_columns_for_dollar)
#     return render(
#         request,
#         'f_nd_b_app/bill_realisation/index.html',
#         {
#             'data': data,
#             'account_types': account_types_list,  # pass to template
#             'dollar_range': dollar_range,
#         }
#     )
@login_required
def bill_realisation_list(request):

    realisations_qs = bill_realisation_models.BillsRealisation.objects.select_related('fdbc').prefetch_related(
        'fund_allocations__account__ac_type'
    ).order_by('-id')[:5]
    # .order_by('-payment_date')[:5]
    # ---------------- FILTER PART (LOOP + IF) ----------------
    if request.method == "POST":
        form = bill_realisation_forms.BillCollectionFilterForm(request.POST)
        if form.is_valid():
            file_instance = form.cleaned_data.get('file')
            order_instance = form.cleaned_data.get('order_no')
            buyer_instance = form.cleaned_data.get('buyer_name')
            from_date = form.cleaned_data.get('from_date')
            company = form.cleaned_data.get('company')
            to_date = form.cleaned_data.get('to_date')
            print('com',company)
            if from_date and to_date and from_date > to_date:
                messages.error(request, "From Date cannot be after To Date.")
                return redirect('bill_realisation_index')
            realisations_qs = bill_realisation_models.BillsRealisation.objects.select_related('fdbc').prefetch_related(
        'fund_allocations__account__ac_type'
    ).order_by('-payment_date')
            filtered_realisations = []

            for r in realisations_qs:

                # file filter
                if file_instance and r.file and r.file != file_instance:
                    continue

                # order filter
                if (
                    order_instance and
                    r.bill_collcation and
                    r.bill_collcation.file_info and
                    r.bill_collcation.file_info.order_no != order_instance
                ):
                    continue

                # buyer filter
                if (
                    buyer_instance and
                    r.bill_collcation and
                    r.bill_collcation.file_info and
                    r.bill_collcation.file_info.export_request.budget.buyer_name != buyer_instance
                ):
                    continue
                if (company and r.file.beneficiary_company and r.file.beneficiary_company != company):
                    continue
                # from date
                if from_date and (not r.payment_date or r.payment_date < from_date):
                    continue

                # to date
                if to_date and (not r.payment_date or r.payment_date > to_date):
                    continue

                filtered_realisations.append(r)

            realisations = filtered_realisations
        else:
            realisations = realisations_qs
    else:
        form = bill_realisation_forms.BillCollectionFilterForm()
        realisations = realisations_qs

    # ---------------- DATA BUILD PART ----------------
    account_types = beneficiary_companies.AccountType.objects.order_by('priority')
    account_types_list = [ac.ac_head for ac in account_types]
    grand = {
        'actual_bill': 0,
        'adjusted': 0,
        'submitted': 0,
        'realised': 0,
        'fac': 0,
        'lac': 0,
        'air': 0,
        'short': 0,
        'due': 0,
    }

    grand_accounts = {ac: 0 for ac in account_types_list}
    data = []

    for r in realisations:

        allocations = (
            r.fund_allocations
            .values('account__ac_type__ac_head')
            .annotate(total=Sum('amount'))
        )

        def alloc(ac_head):
            for a in allocations:
                if a['account__ac_type__ac_head'] == ac_head:
                    return a['total']
            return 0
        
        row = {
            'id': r.id,
            'payment_date': r.payment_date,
            'realised_date': r.realised_date,
            'file_no': r.file,
            'bank_sl_no': r.file.bank_sl_no,
            'fdbc_no': r.fdbc if r.fdbc else '',
            'actual_bill': r.bill_collcation.actual_bill_value,
            'adjusted_against': r.bill_collcation.adjusted_value,
            'submitted': r.bill_collcation.bill_submitted_value,
            'realised': r.realised_value,
            'short': r.short,
            'fac': r.fac,
            'lac': r.lac,
            'air': r.air_freight,
            'remarks': r.remarks,
            'is_exceptional': r.is_exceptional,
            'due':float(r.due)
        }

        grand['actual_bill'] += row['actual_bill']
        grand['adjusted'] += row['adjusted_against']
        grand['submitted'] += row['submitted']
        grand['realised'] += row['realised']
        grand['fac'] += row['fac']
        grand['lac'] += row['lac']
        grand['air'] += row['air']
        grand['short'] += row['short']
        grand['due'] += row['due']

        for ac in account_types_list:
            amount = alloc(ac)
            row[ac] = amount
            grand_accounts[ac] += amount

        data.append(row)

    total_columns_for_dollar = 5 + len(account_types_list)
    dollar_range = range(total_columns_for_dollar)

    return render(
        request,
        'f_nd_b_app/bill_realisation/index.html',
        {
            'data': data,
            'account_types': account_types_list,
            'dollar_range': dollar_range,
            'form': form,
            'grand': grand,
            'grand_accounts': grand_accounts,
        }
    )
from django.db.models import Q
@login_required
def bill_collection_views(request):
    bill_collection_obj=f_nd_b_export_request_models.FnbBExportRequests.objects.filter(submit_to_bill_realistion='submitted',bill_collcation_realisation__isnull=True,actual_due_date__isnull=False).order_by('actual_due_date')

    grand_actual = 0
    grand_adjusted = 0
    grand_bank_submit = 0
    flag=False

    # bill_collection_obj = (
    #     f_nd_b_export_request_models.FnbBExportRequests.objects
    #     .filter(
    #         submit_to_bill_realistion='submitted',
    #         actual_due_date__isnull=False
    #     )
    #     .filter(
    #         Q(bill_collcation_realisation__isnull=True) |
    #         Q(bill_collcation_realisation__is_exceptional=True)
    #     )
    #     .order_by('actual_due_date')
    # )
    # Handle POST filter
    if request.method == "POST":
        form = bill_realisation_forms.BillCollectionFilterForm(request.POST)
        if form.is_valid():

            flag=True

            file_instance = form.cleaned_data.get('file')
            company = form.cleaned_data.get('company')
            order_instance = form.cleaned_data.get('order_no')
            from_date = form.cleaned_data.get('from_date')
            to_date = form.cleaned_data.get('to_date')
            buyer_instance = form.cleaned_data.get('buyer_name')

            if from_date and to_date and from_date > to_date:
                messages.error(request, "From Date cannot be after To Date.")
                return redirect('bill_collection_index')
            filtered_list = []
            for obj in bill_collection_obj:
                if file_instance and obj.file_info and obj.file_info.file_no != file_instance:
                    continue
                if company and obj.file_info and obj.file_info.file_no.beneficiary_company != company:
                    continue
                if order_instance and obj.file_info and obj.file_info.order_no != order_instance:
                    continue
                if buyer_instance and obj.file_info and obj.file_info.export_request.budget.buyer_name != buyer_instance:
                    continue
                if from_date and (not obj.actual_due_date or obj.actual_due_date < from_date):
                    continue
                if to_date and (not obj.actual_due_date or obj.actual_due_date > to_date):
                    continue
                # if buyer_instance and obj.file_info and obj.file_info.export_request.budget.buyer_name != buyer_instance:
                #     continue
                filtered_list.append(obj)

            bill_collection_obj = filtered_list

            grand_actual = sum(obj.actual_bill_value or 0 for obj in bill_collection_obj)
            grand_adjusted = sum(obj.adjusted_value or 0 for obj in bill_collection_obj)
            grand_bank_submit = sum(obj.bill_submitted_value or 0 for obj in bill_collection_obj)


    else:
        # GET request → show all
        form = bill_realisation_forms.BillCollectionFilterForm()

    # --- Step 2: Calculate grand totals ---

    # grand_actual = sum(obj.actual_bill_value or 0 for obj in bill_collection_obj)
    # grand_adjusted = sum(obj.adjusted_value or 0 for obj in bill_collection_obj)
    if flag:
        grand_bank_submit=grand_bank_submit
    else:
        totals = bill_collection_obj.aggregate(
                    grand_bank_submit=Sum('bill_submitted_value')
                )
        grand_bank_submit=totals['grand_bank_submit'] or 0

    context = {
        'bill_collection_obj': bill_collection_obj,
        'form': form,
        'grand_actual': grand_actual,
        'grand_adjusted': grand_adjusted,
        'grand_bank_submit': grand_bank_submit,

        'flag':flag

    }
    return render(request,'f_nd_b_app/bill_realisation/bill_collection_index.html',context)
from django.http import JsonResponse
def update_actual_due_date(request, pk):
    obj = get_object_or_404(f_nd_b_export_request_models.FnbBExportRequests, id=pk)

    if request.method == "POST":
        form = bill_realisation_forms.ActualDueDateForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
    else:
        form = bill_realisation_forms.ActualDueDateForm(instance=obj)

    return render(request, "f_nd_b_app/bill_realisation/update_due_date_modal.html", {
        "form": form,
        "obj": obj
    })

def back_to_commercial_view(request, pk):

    obj = get_object_or_404(
        f_nd_b_export_request_models.FnbBExportRequests,
        id=pk
    )

    if request.method == "POST":
        comment = request.POST.get("comment")

        # 🔴 validation
        if not comment:
            messages.error(request, "Comment is required!")
            return redirect(request.META.get('HTTP_REFERER'))

        # ✅ update
        obj.submit_to_bill_realistion = "back_to_com"
        obj.comment = comment
        obj.save()

        messages.success(request, "Successfully sent back to commercial with comment")

    return redirect('bill_collection_index')
# @login_required
# def bill_collection_actual_due_date_views(request):
#     bill_collection_obj=f_nd_b_export_request_models.FnbBExportRequests.objects.filter(submit_to_bill_realistion='submitted',bill_collcation_realisation__isnull=True,actual_due_date__isnull=True)
#     context={
#         'bill_collection_obj':bill_collection_obj
#     }
#     return render(request,'f_nd_b_app/bill_realisation/due_date_pending.html',context)

@login_required
def bill_collection_actual_due_date_views(request):
    # Base queryset: all pending due dates
    bill_collection_obj = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(
        submit_to_bill_realistion='submitted',
        bill_collcation_realisation__isnull=True,
        actual_due_date__isnull=True
    ).order_by('expected_due_date')

    # Handle POST filter
    if request.method == "POST":
        form = bill_realisation_forms.BillCollectionFilterForm(request.POST)
        if form.is_valid():
            file_instance = form.cleaned_data.get('file')
            order_instance = form.cleaned_data.get('order_no')
            # print('order_instance',order_instance)
            from_date = form.cleaned_data.get('from_date')
            to_date = form.cleaned_data.get('to_date')
            buyer_instance = form.cleaned_data.get('buyer_name')
            if from_date and to_date and from_date > to_date:
                messages.error(request, "From Date cannot be after To Date.")
                return redirect('actual_due_date_bill_realisation_index')
            filtered_list = []
            for obj in bill_collection_obj:
                if file_instance and obj.file_info and obj.file_info.file_no != file_instance:
                    continue
                if order_instance and obj.file_info and obj.file_info.order_no != order_instance:
                    continue
                if buyer_instance and obj.file_info and obj.file_info.export_request.budget.buyer_name != buyer_instance:
                    continue
                if from_date and (not obj.expected_due_date or obj.expected_due_date < from_date):
                    continue
                if to_date and (not obj.expected_due_date or obj.expected_due_date > to_date):
                    continue
                # if buyer_instance and obj.file_info and obj.file_info.export_request.budget.buyer_name != buyer_instance:
                #     continue
                filtered_list.append(obj)

            bill_collection_obj = filtered_list
    else:
        # GET request → show all
        form = bill_realisation_forms.BillCollectionFilterForm()

    # --- Step 2: Calculate grand totals ---
    grand_actual = sum(obj.actual_bill_value or 0 for obj in bill_collection_obj)
    grand_adjusted = sum(obj.adjusted_value or 0 for obj in bill_collection_obj)
    grand_bank_submit = sum(obj.bill_submitted_value or 0 for obj in bill_collection_obj)

    context = {
        'bill_collection_obj': bill_collection_obj,
        'form': form,
        'grand_actual': grand_actual,
        'grand_adjusted': grand_adjusted,
        'grand_bank_submit': grand_bank_submit,
    }

    return render(request, 'f_nd_b_app/bill_realisation/due_date_pending.html', context)

@login_required
def bills_realisation_create_views(request, pk):
    export_request = get_object_or_404(
        f_nd_b_export_request_models.FnbBExportRequests, id=pk
    )

    file_obj = files_models.Files.objects.get(
        id=export_request.file_info.file_no.id
    )
    order_obj=files_models.BacklogBudgets.objects.get(id=export_request.file_info.order_no.id)
    beneficiary_company = file_obj.beneficiary_company

    bank_accounts = beneficiary_companies.BankAccount.objects.filter(
        finance_company=beneficiary_company,
        is_active=True
    )

    # 🔥 initial data
    initial_data = [
        {
            'account_id': acc.id,
            'account_number': acc,
        }
        for acc in bank_accounts
    ]

    if request.method == 'POST':
        form = bill_realisation_forms.BillsRealisationForm(request.POST)
        formset = bill_realisation_forms.FundAllocationFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            realisation = form.save(commit=False)
            realisation.file = file_obj
            realisation.bill_collcation = export_request
            realisation.order_no = order_obj
            realisation.fdbc = export_request.fdbc_no

            realisation.save()

            for f in formset:
                amount = f.cleaned_data.get('amount')
                if amount:
                    bill_realisation_models.FundAllocation.objects.create(
                        realisation=realisation,
                        account_id=f.cleaned_data['account_id'],
                        amount=amount
                    )

            messages.success(request, "Bill realisation saved successfully")
            return redirect('bill_realisation_index')

    else:
        form = bill_realisation_forms.BillsRealisationForm(initial={
            'file': file_obj,
            'bank_sl': file_obj.bank_sl_no,
            'fdbc': export_request.fdbc_no,
            'ac_bill_value': export_request.actual_bill_value or 0,
            'bank_submitted_value': export_request.bill_submitted_value or 0,
            'adjusted_value':export_request.adjusted_value or 0,
        })

        formset = bill_realisation_forms.FundAllocationFormSet(
            initial=initial_data
        )

    context = {
        'form': form,
        'formset': formset,
        'obj':export_request
    }
    return render(request, 'f_nd_b_app/bill_realisation/create.html', context)

def bill_realisation_delete(request, pk):
    bill_realisation = get_object_or_404(bill_realisation_models.BillsRealisation, pk=pk)

    # 1️⃣ First delete related FundAllocation
    bill_realisation_models.FundAllocation.objects.filter(realisation=bill_realisation).delete()

    # 2️⃣ Then delete BillsRealisation
    bill_realisation.delete()

    messages.success(request, "Bill realisation deleted successfully.")

    return redirect('bill_realisation_index')





# def bank_account_balance_index(request):
#     qs = beneficiary_companies.BankAccount.objects.all().order_by('-created_at')
#     return render(request, 'f_nd_b_app/bank_account/index.html', {
#         'bank_accounts': qs
#     })

def bank_account_balance_index(request):

    qs = beneficiary_companies.BankAccount.objects.all().order_by('-created_at')
    form = bill_realisation_forms.BankAccountFilterForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        finance_company = form.cleaned_data.get('finance_company')

        if finance_company:
            qs = qs.filter(finance_company=finance_company)

    return render(request, 'f_nd_b_app/bank_account_balance/index.html', {
        'bank_accounts': qs,
        'form': form
    })

@login_required
def bills_realisation_update_view(request, pk):
    realisation = get_object_or_404(
        bill_realisation_models.BillsRealisation, id=pk
    )
    
    export_request = realisation.bill_collcation
    file_obj = realisation.file
    beneficiary_company = file_obj.beneficiary_company
    order_obj=files_models.BacklogBudgets.objects.get(id=export_request.file_info.order_no.id)
    bank_accounts = beneficiary_companies.BankAccount.objects.filter(
        finance_company=beneficiary_company,
        is_active=True
    )

    allocation_map = {
        fa.account.id: fa.amount
        for fa in bill_realisation_models.FundAllocation.objects.filter(
            realisation=realisation
        )
        
    }

    initial_data = []
    for acc in bank_accounts:
        initial_data.append({
            'account_id': acc.id,
            'account_number': acc,
            'amount': allocation_map.get(acc.id, 0)
        })

    if request.method == 'POST':
        form = bill_realisation_forms.BillsRealisationForm(
            request.POST,
            instance=realisation
        )
        formset = bill_realisation_forms.FundAllocationFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            realisation = form.save(commit=False)
            realisation.order_no = order_obj
            realisation = form.save()

            # 🔥 clear old allocations
            bill_realisation_models.FundAllocation.objects.filter(
                realisation=realisation
            ).delete()

            # 🔥 save again
            for f in formset:
                amount = f.cleaned_data.get('amount', 0)
                bill_realisation_models.FundAllocation.objects.create(
                    realisation=realisation,
                    account_id=f.cleaned_data['account_id'],
                    amount=amount
                )

            messages.success(request, "Bill realisation updated successfully")
            return redirect('bill_realisation_index')

    else:
        form = bill_realisation_forms.BillsRealisationForm(
            instance=realisation,
            initial={
                'file': file_obj,
                'bank_sl': file_obj.bank_sl_no,
                'fdbc': export_request.fdbc_no,
                'ac_bill_value': export_request.actual_bill_value or 0,
                'bank_submitted_value': export_request.bill_submitted_value or 0,
                'adjusted_value': export_request.adjusted_value or 0,
            }
        )
        formset = bill_realisation_forms.FundAllocationFormSet(
            initial=initial_data
        )

    context = {
        'form': form,
        'formset': formset,
        'realisation': realisation
    }
    return render(
        request,
        'f_nd_b_app/bill_realisation/update.html',
        context
    )