from django.shortcuts import redirect, render, get_list_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from f_nd_b_app.models import files_models
from commercial_app.models import export_models
from merchant_app.models import advance_adjustment_models
from ..forms import report_forms
from ..views import user_global_function
from commercial_app.models import export_models,user_managaement_models
@login_required
def export_file_wise_summary_report(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    form = report_forms.FileWiseSummaryReportForm()
    if request.method == "POST":
        form = report_forms.FileWiseSummaryReportForm(request.POST)
        if form.is_valid():
            file = form.cleaned_data.get('file')
            try:
                replace_details_list, replace_value_sum, replace_qty_sum  = [], 0, 0
                file_obj = files_models.FilesSalesContracts.objects.get(file__id=file.id)

                file_budget_obj = files_models.FileBudgets.objects.filter(file__id=file.id).prefetch_related('mdr_file_budgets')
                budget_ids = file_budget_obj.values_list('budget', flat=True)
                size_scale_obj = export_models.InvoiceSizewiseQuantity.objects.filter(com_export_request__export_request__budget__id__in=list(budget_ids))
                com_request_obj = export_models.CommercialExportRequests.objects.filter(export_request__budget__id__in=list(budget_ids))
                advance_adj_cost = advance_adjustment_models.AdvanceAdjustmentRequests.objects.filter(budget__id__in=list(budget_ids), fnb_status='approved').aggregate(total=Sum('adjusted_value'))['total'] or 0


                total_export_qty = size_scale_obj.aggregate(total=Sum('com_qty'))['total'] or 0
                total_export_value = size_scale_obj.aggregate(total=Sum('com_value'))['total'] or 0
                dise_freight = com_request_obj.aggregate(total=Sum('dise_freight'))['total'] or 0
                bill_value = sum(obj.actual_value or 0 for obj in com_request_obj)

                for budget in file_budget_obj:
                    replace_qty_sum += budget.budget.total_qty_value['total_gmt_qty']
                    for mdr in budget.mdr_file_budgets.all():
                        sales_contract = mdr.mdr_sales_contract.sales_contract_no
                        replace_value_sum += mdr.replaced_value
                        replace_details_list.append({'sales_contract': sales_contract})

                context = {
                    "user_module_list": user_module_list,
                    "file": file,
                    'form': form,
                    'file_obj': file_obj,
                    'file_budget_obj': file_budget_obj,
                    'replace_details_list': replace_details_list,
                    'replace_value_sum': replace_value_sum,
                    'replace_qty_sum': replace_qty_sum,
                    'total_export_qty': total_export_qty,
                    'total_export_value': total_export_value,
                    'bill_value': bill_value,
                    'balance_value': replace_value_sum - total_export_value,
                    'balance_qty': replace_qty_sum - total_export_qty,
                    'total_charges': advance_adj_cost + dise_freight,
                }
                return render(request, 'commercial_app/report/file_wise_summary_report.html', context)
            except Exception as e:
                print(f"Error: str{e}")
                messages.error(request, f"Error: {e}")    
    return render(request, 'commercial_app/report/file_wise_summary_report.html', {'form': form, "user_module_list": user_module_list})


@login_required
def document_pending_report_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    is_superuser = request.user.is_superuser

    # ================= USER CHECK =================
    user_obj = None
    if not is_superuser:
        try:
            user_obj = user_managaement_models.CommercialUsers.objects.get(
                user=request.user,
                module__module='Export'
            )
        except:
            return render(
                request,
                'permission_app/permission_denied/account_index.html'
            )

    # ================= FORM SELECT =================
    if is_superuser or user_obj.role == 'admin':
        form_class = report_forms.BLDocumentPendingReportForm
    else:
        form_class = report_forms.BLRegularDocumentPendingReportForm

    form = form_class(request.POST or None)

    com_request_obj = []
    totals = {
        'total_actual_value': 0,
        'tota_disc_freight': 0,
        'total_final_bill': 0,
        'total_bil_not_yet_value': 0
    }

    # ================= BASE QUERYSET =================
    # ================= USER WISE BUDGET =================


    # ================= POST =================
    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data.get('file')
        status = form.cleaned_data.get('status')
        start_from = form.cleaned_data.get('start_from')
        commercial_employee = form.cleaned_data.get('commercial_employee', None)
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        base_qs = export_models.CommercialExportRequests.objects.filter(
        bl_date__isnull=False,
        bl_collect_date__isnull=False,)
        if not is_superuser and user_obj.role == 'regular_user':
            user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
            commercial_employee__user=request.user
        ).values_list('budget__budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=user_budget_ids
            )

        # ---------- DATE FIELD ----------
        if status == 'pending':
            date_field = 'bl_collect_date' if start_from == 'bl_collect' else 'ex_factory_date'
        else:
            date_field = 'com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__filanl_bills_sub_to_bank_date'

        if from_date and to_date:
            base_qs = base_qs.filter(**{
                f"{date_field}__range": (from_date, to_date)
            })

        # ---------- COMMERCIAL EMPLOYEE ----------
        if commercial_employee:
            emp_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee=commercial_employee
            ).values_list('budget__budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=emp_budget_ids
            )

        # ---------- FILE ----------
        if file:
            file_budget_ids = files_models.FileBudgets.objects.filter(
                file=file
            ).values_list('budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=file_budget_ids
            )

        # ---------- STATUS ----------
        if status == 'pending':
            base_qs = base_qs.filter(
                com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__filanl_bills_sub_to_bank_date__isnull=True
            )
        else:
            base_qs = base_qs.filter(
                com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__filanl_bills_sub_to_bank_date__isnull=False
            )
        # ---------- FINAL ----------
        com_request_obj = base_qs.distinct()
        if not com_request_obj.exists():
            messages.warning(request, "Data is not found")

        # ---------- TOTALS ----------
        totals['total_actual_value'] = sum(o.actual_value or 0 for o in com_request_obj)
        totals['tota_disc_freight'] = sum(o.disc_freight or 0 for o in com_request_obj)
        totals['total_final_bill'] = sum(o.shipped_value or 0 for o in com_request_obj)
        totals['total_bil_not_yet_value'] = sum(
            o.bill_not_yet_submitted_value or 0 for o in com_request_obj
        )

    # ================= CONTEXT =================
    context = {
        'user_module_list': user_module_list,
        'form': form,
        'com_request_obj': com_request_obj,
        'status': form.cleaned_data.get('status') if form.is_valid() else None,
        'file': form.cleaned_data.get('file') if form.is_valid() else None,
        'user_obj': user_obj,
        **totals
    }

    return render(
        request,
        'commercial_app/report/docs_pending_report.html',
        context
    )

# @login_required
# def bl_pending_report_view(request):
#     user_module_list = user_global_function.com_user_permission_check(request)
#     form = report_forms.BLPendingReportForm()
#     if request.method == "POST":
#         form = report_forms.BLPendingReportForm(request.POST)
#         if form.is_valid():
#             file = form.cleaned_data.get('file')
#             try:
#                 file_budget_obj, com_request_obj = [], []
#                 if file:
#                     file_budget_obj = files_models.FileBudgets.objects.filter(file__id=file.id)
#                     for budget in file_budget_obj:
#                         com_request_obj = export_models.CommercialExportRequests.objects.filter(
#                             bl_date__isnull=True, 
#                             bl_collect_date__isnull=True, 
#                             export_request__budget=budget.budget.id
#                         )
#                     if not com_request_obj:
#                         messages.warning(request,"Data is not found")

#                 else:
#                     com_request_obj = export_models.CommercialExportRequests.objects.filter(
#                         bl_date__isnull=True, 
#                         bl_collect_date__isnull=True
#                     )
#                     if not com_request_obj:
#                         messages.warning(request,"Data is not found")
                    
#                 total_actual_value = sum(obj.actual_value for obj in com_request_obj)
#                 tota_disc_freight = sum(obj.disc_freight for obj in com_request_obj)
#                 total_final_bill = sum(obj.shipped_value for obj in com_request_obj)
#                 total_bil_not_yet_value = sum(obj.bill_not_yet_submitted_value for obj in com_request_obj)

                    
#                 context = {
#                     'user_module_list': user_module_list,
#                     'form': form,
#                     'file': file,
#                     'file_budget_obj': file_budget_obj,
#                     'com_request_obj': com_request_obj,
#                     'total_actual_value': total_actual_value,
#                     'tota_disc_freight': tota_disc_freight,
#                     'total_final_bill': total_final_bill,
#                     'total_bil_not_yet_value': total_bil_not_yet_value,
#                 }
#                 return render(request, 'commercial_app/report/bl_pending_report.html', context)
#             except Exception as e:
#                 print(f"Error: {str(e)}")
#                 messages.error(request, f"Error: {str(e)}")
#     return render(request, 'commercial_app/report/bl_pending_report.html', {'form': form, "user_module_list": user_module_list})

@login_required
def bl_pending_report_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    is_superuser = request.user.is_superuser

    # ================= USER CHECK =================
    user_obj = None
    if not is_superuser:
        try:
            user_obj = user_managaement_models.CommercialUsers.objects.get(
                user=request.user,
                module__module='Export'
            )
        except:
            return render(
                request,
                'permission_app/permission_denied/account_index.html'
            )

    # ================= FORM SELECT =================
    if is_superuser or user_obj.role == 'admin':
        form_class = report_forms.BLPendingReportForm
    else:
        form_class = report_forms.BLRegularPendingReportForm

    form = form_class(request.POST or None)

    com_request_obj = []
    totals = {
        'total_actual_value': 0,
        'tota_disc_freight': 0,
        'total_final_bill': 0,
        'total_bil_not_yet_value': 0
    }

    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data.get('file')
        status = form.cleaned_data.get('status')
        commercial_employee = form.cleaned_data.get('commercial_employee', None)
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        if status == 'pending':
            base_qs = export_models.CommercialExportRequests.objects.filter(
            bl_date__isnull=True,
            bl_collect_date__isnull=True,)
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
        else:
            base_qs = export_models.CommercialExportRequests.objects.filter(
            bl_date__isnull=False,
            bl_collect_date__isnull=False,)
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
       

        # ---------- DATE FIELD ----------
        if status == 'pending':
            date_field = 's_b_date'
        else:
            date_field = 'bl_date'

        if from_date and to_date:
            base_qs = base_qs.filter(**{
                f"{date_field}__range": (from_date, to_date)
            })

        # ---------- COMMERCIAL EMPLOYEE ----------
        if commercial_employee:
            emp_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee=commercial_employee
            ).values_list('budget__budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=emp_budget_ids
            )

        # ---------- FILE ----------
        if file:
            file_budget_ids = files_models.FileBudgets.objects.filter(
                file=file
            ).values_list('budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=file_budget_ids
            )

        # ---------- STATUS ----------

        # ---------- FINAL ----------
        com_request_obj = base_qs.distinct()
        if not com_request_obj.exists():
            messages.warning(request, "Data is not found")

        # ---------- TOTALS ----------
        totals['total_actual_value'] = sum(o.actual_value or 0 for o in com_request_obj)
        totals['tota_disc_freight'] = sum(o.disc_freight or 0 for o in com_request_obj)
        totals['total_final_bill'] = sum(o.shipped_value or 0 for o in com_request_obj)
        totals['total_bil_not_yet_value'] = sum(
            o.bill_not_yet_submitted_value or 0 for o in com_request_obj
        )

    # ================= CONTEXT =================
    context = {
        'user_module_list': user_module_list,
        'form': form,
        'com_request_obj': com_request_obj,
        'status': form.cleaned_data.get('status') if form.is_valid() else None,
        'file': form.cleaned_data.get('file') if form.is_valid() else None,
        'user_obj': user_obj,
        **totals
    }

    return render(
        request,
        'commercial_app/report/bl_pending_report.html',
        context
    )

@login_required
def bl_collect_pending_report_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    is_superuser = request.user.is_superuser

    # ================= USER CHECK =================
    user_obj = None
    if not is_superuser:
        try:
            user_obj = user_managaement_models.CommercialUsers.objects.get(
                user=request.user,
                module__module='Export'
            )
        except:
            return render(
                request,
                'permission_app/permission_denied/account_index.html'
            )

    # ================= FORM SELECT =================
    if is_superuser or user_obj.role == 'admin':
        form_class = report_forms.BLPendingReportForm
    else:
        form_class = report_forms.BLRegularPendingReportForm

    form = form_class(request.POST or None)

    com_request_obj = []
    totals = {
        'total_actual_value': 0,
        'tota_disc_freight': 0,
        'total_final_bill': 0,
        'total_bil_not_yet_value': 0
    }

    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data.get('file')
        status = form.cleaned_data.get('status')
        commercial_employee = form.cleaned_data.get('commercial_employee', None)
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        if status == 'pending':
            base_qs = export_models.CommercialExportRequests.objects.filter(
            bl_date__isnull=False,
            bl_collect_date__isnull=True,)
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
        else:
            base_qs = export_models.CommercialExportRequests.objects.filter(
            bl_date__isnull=False,
            bl_collect_date__isnull=False,)
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
       

        # ---------- DATE FIELD ----------
        if status == 'pending':
            date_field = 'bl_date'
        else:
            date_field = 'bl_collect_date'

        if from_date and to_date:
            base_qs = base_qs.filter(**{
                f"{date_field}__range": (from_date, to_date)
            })

        # ---------- COMMERCIAL EMPLOYEE ----------
        if commercial_employee:
            emp_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee=commercial_employee
            ).values_list('budget__budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=emp_budget_ids
            )

        # ---------- FILE ----------
        if file:
            file_budget_ids = files_models.FileBudgets.objects.filter(
                file=file
            ).values_list('budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=file_budget_ids
            )

        # ---------- STATUS ----------

        # ---------- FINAL ----------
        com_request_obj = base_qs.distinct()
        if not com_request_obj.exists():
            messages.warning(request, "Data is not found")

        # ---------- TOTALS ----------
        totals['total_actual_value'] = sum(o.actual_value or 0 for o in com_request_obj)
        totals['tota_disc_freight'] = sum(o.disc_freight or 0 for o in com_request_obj)
        totals['total_final_bill'] = sum(o.shipped_value or 0 for o in com_request_obj)
        totals['total_bil_not_yet_value'] = sum(
            o.bill_not_yet_submitted_value or 0 for o in com_request_obj
        )

    # ================= CONTEXT =================
    context = {
        'user_module_list': user_module_list,
        'form': form,
        'com_request_obj': com_request_obj,
        'status': form.cleaned_data.get('status') if form.is_valid() else None,
        'file': form.cleaned_data.get('file') if form.is_valid() else None,
        'user_obj': user_obj,
        **totals
    }

    return render(
        request,
        'commercial_app/report/bl_collect_pending_report.html',
        context
    )


@login_required
def bill_of_export_pending_report_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    is_superuser = request.user.is_superuser

    # ================= USER CHECK =================
    user_obj = None
    if not is_superuser:
        try:
            user_obj = user_managaement_models.CommercialUsers.objects.get(
                user=request.user,
                module__module='Export'
            )
        except:
            return render(
                request,
                'permission_app/permission_denied/account_index.html'
            )

    # ================= FORM SELECT =================
    if is_superuser or user_obj.role == 'admin':
        form_class = report_forms.BLPendingReportForm
    else:
        form_class = report_forms.BLRegularPendingReportForm

    form = form_class(request.POST or None)

    com_request_obj = []
    totals = {
        'total_actual_value': 0,
        'tota_disc_freight': 0,
        'total_final_bill': 0,
        'total_bil_not_yet_value': 0
    }

    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data.get('file')
        status = form.cleaned_data.get('status')
        commercial_employee = form.cleaned_data.get('commercial_employee', None)
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        if status == 'pending':
            base_qs = export_models.CommercialExportRequests.objects.filter(
            s_b_date__isnull=True,
            )
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
        else:
            base_qs = export_models.CommercialExportRequests.objects.filter(
            s_b_date__isnull=False,)
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
       

        # ---------- DATE FIELD ----------
        if status == 'pending':
            date_field = 'ex_factory_date'

        else:
            date_field = 's_b_date'
            

        if from_date and to_date:
            base_qs = base_qs.filter(**{
                f"{date_field}__range": (from_date, to_date)
            })

        # ---------- COMMERCIAL EMPLOYEE ----------
        if commercial_employee:
            emp_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee=commercial_employee
            ).values_list('budget__budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=emp_budget_ids
            )

        # ---------- FILE ----------
        if file:
            file_budget_ids = files_models.FileBudgets.objects.filter(
                file=file
            ).values_list('budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=file_budget_ids
            )

        # ---------- STATUS ----------

        # ---------- FINAL ----------
        com_request_obj = base_qs.distinct()
        if not com_request_obj.exists():
            messages.warning(request, "Data is not found")

        # ---------- TOTALS ----------
        totals['total_actual_value'] = sum(o.actual_value or 0 for o in com_request_obj)
        totals['tota_disc_freight'] = sum(o.disc_freight or 0 for o in com_request_obj)
        totals['total_final_bill'] = sum(o.shipped_value or 0 for o in com_request_obj)
        totals['total_bil_not_yet_value'] = sum(
            o.bill_not_yet_submitted_value or 0 for o in com_request_obj
        )

    # ================= CONTEXT =================
    context = {
        'user_module_list': user_module_list,
        'form': form,
        'com_request_obj': com_request_obj,
        'status': form.cleaned_data.get('status') if form.is_valid() else None,
        'file': form.cleaned_data.get('file') if form.is_valid() else None,
        'user_obj': user_obj,
        **totals
    }

    return render(
        request,
        'commercial_app/report/bill_of_export_pending_report.html',
        context
    )

@login_required
def fdbc_pending_report_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    is_superuser = request.user.is_superuser

    # ================= USER CHECK =================
    user_obj = None
    if not is_superuser:
        try:
            user_obj = user_managaement_models.CommercialUsers.objects.get(
                user=request.user,
                module__module='Export'
            )
        except:
            return render(
                request,
                'permission_app/permission_denied/account_index.html'
            )

    # ================= FORM SELECT =================
    if is_superuser or user_obj.role == 'admin':
        form_class = report_forms.BLPendingReportForm
    else:
        form_class = report_forms.BLRegularPendingReportForm

    form = form_class(request.POST or None)

    com_request_obj = []
    totals = {
        'total_actual_value': 0,
        'tota_disc_freight': 0,
        'total_final_bill': 0,
        'total_bil_not_yet_value': 0
    }

    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data.get('file')
        status = form.cleaned_data.get('status')
        commercial_employee = form.cleaned_data.get('commercial_employee', None)
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        if status == 'pending':
            base_qs = export_models.CommercialExportRequests.objects.filter(
            com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__fdbc_no__isnull=True,
            )
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
        else:
            base_qs = export_models.CommercialExportRequests.objects.filter(
            com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__fdbc_no__isnull=False,)
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
       

        # ---------- DATE FIELD ----------
        if status == 'pending':
            date_field = 's_b_date'

        else:
            date_field = 'com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__fdbc_date'
            

        if from_date and to_date:
            base_qs = base_qs.filter(**{
                    f"{date_field}__range": (from_date, to_date)
                })

        # ---------- COMMERCIAL EMPLOYEE ----------
        if commercial_employee:
            emp_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee=commercial_employee
            ).values_list('budget__budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=emp_budget_ids
            )

        # ---------- FILE ----------
        if file:
            file_budget_ids = files_models.FileBudgets.objects.filter(
                file=file
            ).values_list('budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=file_budget_ids
            )

        # ---------- STATUS ----------

        # ---------- FINAL ----------
        com_request_obj = base_qs.distinct()
        if not com_request_obj.exists():
            messages.warning(request, "Data is not found")

        # ---------- TOTALS ----------
        totals['total_actual_value'] = sum(o.actual_value or 0 for o in com_request_obj)
        totals['tota_disc_freight'] = sum(o.disc_freight or 0 for o in com_request_obj)
        totals['total_final_bill'] = sum(o.shipped_value or 0 for o in com_request_obj)
        totals['total_bil_not_yet_value'] = sum(
            o.bill_not_yet_submitted_value or 0 for o in com_request_obj
        )

    # ================= CONTEXT =================
    context = {
        'user_module_list': user_module_list,
        'form': form,
        'com_request_obj': com_request_obj,
        'status': form.cleaned_data.get('status') if form.is_valid() else None,
        'file': form.cleaned_data.get('file') if form.is_valid() else None,
        'user_obj': user_obj,
        **totals
    }

    return render(
        request,
        'commercial_app/report/fdbc_pending_report.html',
        context
    )
@login_required
def maturity_pending_report_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    is_superuser = request.user.is_superuser

    # ================= USER CHECK =================
    user_obj = None
    if not is_superuser:
        try:
            user_obj = user_managaement_models.CommercialUsers.objects.get(
                user=request.user,
                module__module='Export'
            )
        except:
            return render(
                request,
                'permission_app/permission_denied/account_index.html'
            )

    # ================= FORM SELECT =================
    if is_superuser or user_obj.role == 'admin':
        form_class = report_forms.BLPendingReportForm
    else:
        form_class = report_forms.BLRegularPendingReportForm

    form = form_class(request.POST or None)

    com_request_obj = []
    totals = {
        'total_actual_value': 0,
        'tota_disc_freight': 0,
        'total_final_bill': 0,
        'total_bil_not_yet_value': 0
    }

    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data.get('file')
        status = form.cleaned_data.get('status')
        commercial_employee = form.cleaned_data.get('commercial_employee', None)
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        if status == 'pending':
            base_qs = export_models.CommercialExportRequests.objects.filter(
            com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__actual_due_date__isnull=True,
            )
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
        else:
            base_qs = export_models.CommercialExportRequests.objects.filter(
            com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__actual_due_date__isnull=False,)
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
       

        # ---------- DATE FIELD ----------
        if status == 'pending':
            date_field = 'courier_date'

        else:
            date_field = 'actual_due_date'
            

        if from_date and to_date:
            base_qs = base_qs.filter(**{
                    f"com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__{date_field}__range": (from_date, to_date)
                })

        # ---------- COMMERCIAL EMPLOYEE ----------
        if commercial_employee:
            emp_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee=commercial_employee
            ).values_list('budget__budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=emp_budget_ids
            )

        # ---------- FILE ----------
        if file:
            file_budget_ids = files_models.FileBudgets.objects.filter(
                file=file
            ).values_list('budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=file_budget_ids
            )

        # ---------- STATUS ----------

        # ---------- FINAL ----------
        com_request_obj = base_qs.distinct()
        if not com_request_obj.exists():
            messages.warning(request, "Data is not found")

        # ---------- TOTALS ----------
        totals['total_actual_value'] = sum(o.actual_value or 0 for o in com_request_obj)
        totals['tota_disc_freight'] = sum(o.disc_freight or 0 for o in com_request_obj)
        totals['total_final_bill'] = sum(o.shipped_value or 0 for o in com_request_obj)
        totals['total_bil_not_yet_value'] = sum(
            o.bill_not_yet_submitted_value or 0 for o in com_request_obj
        )

    # ================= CONTEXT =================
    context = {
        'user_module_list': user_module_list,
        'form': form,
        'com_request_obj': com_request_obj,
        'status': form.cleaned_data.get('status') if form.is_valid() else None,
        'file': form.cleaned_data.get('file') if form.is_valid() else None,
        'user_obj': user_obj,
        **totals
    }

    return render(
        request,
        'commercial_app/report/maturity_pending_report.html',
        context
    )
@login_required
def payement_pending_report_view(request):
    user_module_list = user_global_function.com_user_permission_check(request)
    is_superuser = request.user.is_superuser

    # ================= USER CHECK =================
    user_obj = None
    if not is_superuser:
        try:
            user_obj = user_managaement_models.CommercialUsers.objects.get(
                user=request.user,
                module__module='Export'
            )
        except:
            return render(
                request,
                'permission_app/permission_denied/account_index.html'
            )

    # ================= FORM SELECT =================
    if is_superuser or user_obj.role == 'admin':
        form_class = report_forms.BLPendingReportForm
    else:
        form_class = report_forms.BLRegularPendingReportForm

    form = form_class(request.POST or None)

    com_request_obj = []
    totals = {
        'total_actual_value': 0,
        'tota_disc_freight': 0,
        'total_final_bill': 0,
        'total_bil_not_yet_value': 0
    }

    if request.method == "POST" and form.is_valid():
        file = form.cleaned_data.get('file')
        status = form.cleaned_data.get('status')
        commercial_employee = form.cleaned_data.get('commercial_employee', None)
        from_date = form.cleaned_data.get('from_date')
        to_date = form.cleaned_data.get('to_date')
        if status == 'pending':
            base_qs = export_models.CommercialExportRequests.objects.filter(
            com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__payment_rcvd_date__isnull=True,
            )
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
        else:
            base_qs = export_models.CommercialExportRequests.objects.filter(
            com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__payment_rcvd_date__isnull=False,)
            if not is_superuser and user_obj.role == 'regular_user':
                user_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee__user=request.user
            ).values_list('budget__budget', flat=True)

                base_qs = base_qs.filter(
                    export_request__budget__id__in=user_budget_ids
                )
       

        # ---------- DATE FIELD ----------
        if status == 'pending':
            date_field = 'actual_due_date'

        else:
            date_field = 'payment_rcvd_date'
            

        if from_date and to_date:
            base_qs = base_qs.filter(**{
                    f"com_f_nd_b_export_request_bill_of_exchange__f_nd_b_request__{date_field}__range": (from_date, to_date)
                })

        # ---------- COMMERCIAL EMPLOYEE ----------
        if commercial_employee:
            emp_budget_ids = export_models.BudgetAlignCommercialUser.objects.filter(
                commercial_employee=commercial_employee
            ).values_list('budget__budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=emp_budget_ids
            )

        # ---------- FILE ----------
        if file:
            file_budget_ids = files_models.FileBudgets.objects.filter(
                file=file
            ).values_list('budget', flat=True)

            base_qs = base_qs.filter(
                export_request__budget__id__in=file_budget_ids
            )

        # ---------- STATUS ----------

        # ---------- FINAL ----------
        com_request_obj = base_qs.distinct()
        if not com_request_obj.exists():
            messages.warning(request, "Data is not found")

        # ---------- TOTALS ----------
        totals['total_actual_value'] = sum(o.actual_value or 0 for o in com_request_obj)
        totals['tota_disc_freight'] = sum(o.disc_freight or 0 for o in com_request_obj)
        totals['total_final_bill'] = sum(o.shipped_value or 0 for o in com_request_obj)
        totals['total_bil_not_yet_value'] = sum(
            o.bill_not_yet_submitted_value or 0 for o in com_request_obj
        )

    # ================= CONTEXT =================
    context = {
        'user_module_list': user_module_list,
        'form': form,
        'com_request_obj': com_request_obj,
        'status': form.cleaned_data.get('status') if form.is_valid() else None,
        'file': form.cleaned_data.get('file') if form.is_valid() else None,
        'user_obj': user_obj,
        **totals
    }

    return render(
        request,
        'commercial_app/report/payment_pending_report.html',
        context
    )


    # user_module_list = user_global_function.com_user_permission_check(request)
    # form = report_forms.DocumentPendingReportForm()
    # if request.method == "POST":
    #     form = report_forms.DocumentPendingReportForm(request.POST)
    #     if form.is_valid():
    #         file = form.cleaned_data.get('file')
    #         try:
    #             file_budget_obj, com_request_obj = [], []
    #             if file:
    #                 file_budget_obj = files_models.FileBudgets.objects.filter(file__id=file.id)
    #                 for budget in file_budget_obj:
    #                     com_request_obj = export_models.CommercialExportRequests.objects.filter(
    #                         bl_date__isnull=False, 
    #                         bl_collect_date__isnull=True, 
    #                         export_request__budget=budget.budget.id
    #                     )
    #                 if not com_request_obj:
    #                     messages.warning(request,"Data is not found")

    #             else:
    #                 com_request_obj = export_models.CommercialExportRequests.objects.filter(
    #                     bl_date__isnull=False, 
    #                     bl_collect_date__isnull=True, 
    #                 )
    #                 if not com_request_obj:
    #                     messages.warning(request,"Data is not found")
                    
    #             total_actual_value = sum(obj.actual_value for obj in com_request_obj)
    #             tota_disc_freight = sum(obj.disc_freight for obj in com_request_obj)
    #             total_final_bill = sum(obj.shipped_value for obj in com_request_obj)
    #             total_bil_not_yet_value = sum(obj.bill_not_yet_submitted_value for obj in com_request_obj)

                    
    #             context = {
    #                 'user_module_list': user_module_list,
    #                 'form': form,
    #                 'file': file,
    #                 'file_budget_obj': file_budget_obj,
    #                 'com_request_obj': com_request_obj,
    #                 'total_actual_value': total_actual_value,
    #                 'tota_disc_freight': tota_disc_freight,
    #                 'total_final_bill': total_final_bill,
    #                 'total_bil_not_yet_value': total_bil_not_yet_value,
    #             }
    #             return render(request, 'commercial_app/report/bl_collect_pending_report.html', context)
    #         except Exception as e:
    #             print(f"Error: {str(e)}")
    #             messages.error(request, f"Error: {str(e)}")
    # return render(request, 'commercial_app/report/bl_collect_pending_report.html', {'form': form, "user_module_list": user_module_list})