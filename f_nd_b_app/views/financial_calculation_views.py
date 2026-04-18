from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models

from ..forms import back_to_back_forms,f_nd_b_report_forms, financial_calculation_forms,btb_settlement_forms
from ..models import files_models,back_to_back_models,dummy_sales_contract_models,financial_calculation_models,bill_realisation_models,beneficiary_companies,btb_settlement_models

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
from datetime import datetime 
from merchant_app.models import budget_models,btb_opening_request_models,procurement_models,purchase_order_models,supplier_models,fabric_models, pi_upload_models,sales_contract_models
from accounts_app.models import f_nd_b_user_models
from django.db import transaction

from decimal import Decimal
from django.forms import modelformset_factory

@login_required
def financial_calculation_create_view(request):
    if request.user.is_superuser == True:
        form = financial_calculation_forms.FinancialCalculationForm()
        if request.method =="POST":
            form = financial_calculation_forms.FinancialCalculationForm(request.POST,request.FILES)

            selected_files = request.POST.get('file')
            selected_company = request.POST.get('finance_company')
            if selected_files:
                form.fields['order_no'].queryset=files_models.BacklogBudgets.objects.filter(file=selected_files)
            if selected_company:
                form.fields['file'].queryset=files_models.Files.objects.filter(beneficiary_company=selected_company)
                form.fields['account'].queryset=beneficiary_companies.BankAccount.objects.filter(finance_company=selected_company)
            if form.is_valid():
                receivable_tk = form.cleaned_data['value_tk']
                dollar_rate = form.cleaned_data['conversion_rate']

                receivable_dollar = round(receivable_tk / dollar_rate, 2)
                form = form.save(commit=False)

                form.save()
                bill_realisation_models.FundAllocation.objects.create(ecc_pcc=form,account=form.account,amount=receivable_dollar,type='ecc_pcc')

                messages.success(request, "Financial Calculation Added Successfully!!!")
                return redirect("financial-caclulation-index")
            else:
                print("Errors", form.errors)

        context ={
            'form':form
        }

        return render(request, 'f_nd_b_app/financial_calculations/ecc_pcc/create.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        form = financial_calculation_forms.DeptAdminFinancialCalculationForm(user_obj=user_obj)
        if request.method =="POST":
            form = financial_calculation_forms.DeptAdminFinancialCalculationForm(request.POST, request.FILES, user_obj=user_obj)

            selected_files = request.POST.get('file')
            selected_company = request.POST.get('finance_company')
            if selected_files:
                form.fields['order_no'].queryset=files_models.BacklogBudgets.objects.filter(file=selected_files)
            if selected_company:
                form.fields['file'].queryset=files_models.Files.objects.filter(beneficiary_company=selected_company)
                form.fields['account'].queryset=beneficiary_companies.BankAccount.objects.filter(finance_company=selected_company)
            if form.is_valid():
                receivable_tk = form.cleaned_data['value_tk']
                dollar_rate = form.cleaned_data['conversion_rate']

                receivable_dollar = round(receivable_tk / dollar_rate, 2)
                form = form.save(commit=False)

                form.save()
                bill_realisation_models.FundAllocation.objects.create(ecc_pcc=form,account=form.account,amount=receivable_dollar,type='ecc_pcc')

                messages.success(request, "Financial Calculation Added Successfully!!!")
                return redirect("financial-caclulation-index")
            else:
                print("Errors", form.errors)
        context ={
            'form':form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/financial_calculations/ecc_pcc/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
def ajax_financial_calculation_search(request):
    search_id = request.GET.get('search_id','').strip()
    search_words = search_id.split()
    if request.user.is_superuser == True:
        for words in search_words:

            financial_calculations = financial_calculation_models.FinancialCalculations.objects.filter(finance_company__company__name__icontains=words)|financial_calculation_models.FinancialCalculations.objects.filter(head__icontains=words)|financial_calculation_models.FinancialCalculations.objects.filter(purpose__icontains=words)|financial_calculation_models.FinancialCalculations.objects.filter(ld_no__icontains=words)|financial_calculation_models.FinancialCalculations.objects.filter(value_tk__icontains=words).order_by('-id') 

        context={
            'financial_calculations': financial_calculations  
        }
        return render(request, 'f_nd_b_app/financial_calculations/ecc_pcc/search.html',context )

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        for words in search_words:
            financial_calculations = financial_calculation_models.FinancialCalculations.objects.filter(file__name__icontains=words, file__department=user_obj.department)|financial_calculation_models.FinancialCalculations.objects.filter(file_budget__budget__name__icontains=words, file__department=user_obj.department)|financial_calculation_models.FinancialCalculations.objects.filter(head__icontains=words, file__department=user_obj.department)|financial_calculation_models.FinancialCalculations.objects.filter(head__icontains=words, file__department=user_obj.department) |financial_calculation_models.FinancialCalculations.objects.filter(purpose__icontains=words, file__department=user_obj.department).order_by('-id') 
        context={
            'financial_calculations': financial_calculations  
        }
        return render(request, 'f_nd_b_app/financial_calculations/ecc_pcc/search.html',context )

@login_required
def financial_calculation_index_view(request):
    if request.user.is_superuser == True:
        financial_calculations = financial_calculation_models.FinancialCalculations.objects.all().order_by("-id")

        if request.method=="POST":
            ld_ids=request.POST.getlist('ld_ids')
            if ld_ids:
                ld_ids = ",".join(ld_ids)
                return redirect('ld_settlement_create', ld_ids)


        context ={
            'financial_calculations':financial_calculations
        }
        return render(request, 'f_nd_b_app/financial_calculations/ecc_pcc/index.html',context )
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        financial_calculations = financial_calculation_models.FinancialCalculations.objects.filter(file__department=user_obj.department).order_by('-id')
        if request.method=="POST":
            ld_ids=request.POST.getlist('ld_ids')
            if ld_ids:
                ld_ids = ",".join(ld_ids)
                return redirect('ld_settlement_create', ld_ids)
        context={
            'financial_calculations': financial_calculations
        }
        return render(request, 'f_nd_b_app/financial_calculations/ecc_pcc/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def financial_calculation_update_view(request, pk):
    if request.user.is_superuser == True:
        get_obj = financial_calculation_models.FinancialCalculations.objects.get(id=pk)
        form = financial_calculation_forms.FinancialCalculationUpdateForm(instance=get_obj)

        form.fields['file'].queryset=files_models.Files.objects.filter(beneficiary_company=get_obj.finance_company)
        form.fields['order_no'].queryset=files_models.BacklogBudgets.objects.filter(file=get_obj.file)
        form.fields['account'].queryset=beneficiary_companies.BankAccount.objects.filter(finance_company=get_obj.finance_company)
        if request.method == "POST":
            form = financial_calculation_forms.FinancialCalculationUpdateForm(request.POST,request.FILES, instance=get_obj)
            budget_id=files_models.FileBudgets.objects.filter(file=get_obj.file).values_list('budget_id',flat=True)
            if form.is_valid():
                receivable_tk = form.cleaned_data['value_tk']
                dollar_rate = form.cleaned_data['conversion_rate']

                receivable_dollar = round(receivable_tk / dollar_rate, 2)
                form = form.save(commit=False)

                form.save()
                fund_obj = bill_realisation_models.FundAllocation.objects.filter(ecc_pcc=form).first()

                if fund_obj:
                    fund_obj.account = form.account
                    fund_obj.amount = receivable_dollar
                    fund_obj.save()   # ✅ signal fire
                else:
                    bill_realisation_models.FundAllocation.objects.create(
                        ecc_pcc=form,
                        account=form.account,
                        amount=receivable_dollar,
                        type='ecc_pcc'
                    )  #


                messages.success(request, "Financial Calculation Updated Successfully!!!")
                return redirect("financial-caclulation-index")
            else:
                print(form.errors)
        context={
            'form': form
        }
        return render(request, 'f_nd_b_app/financial_calculations/ecc_pcc/update.html',context)
    

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')

    if user_obj.user_type == 'dept_admin':
        get_obj = financial_calculation_models.FinancialCalculations.objects.get(id=pk)
        form = financial_calculation_forms.DeptAdminFinancialCalculationUpdateForm(instance=get_obj, user_obj=user_obj) 

        form.fields['file'].queryset=files_models.Files.objects.filter(beneficiary_company=get_obj.finance_company)
        form.fields['order_no'].queryset=files_models.BacklogBudgets.objects.filter(file=get_obj.file)
        form.fields['account'].queryset=beneficiary_companies.BankAccount.objects.filter(finance_company=get_obj.finance_company)
        if request.method == "POST":
            form = financial_calculation_forms.DeptAdminFinancialCalculationUpdateForm(request.POST,request.FILES, instance=get_obj, user_obj=user_obj)

            if form.is_valid():
                receivable_tk = form.cleaned_data['value_tk']
                dollar_rate = form.cleaned_data['conversion_rate']

                receivable_dollar = round(receivable_tk / dollar_rate, 2)
                form = form.save(commit=False)

                form.save()
                fund_obj = bill_realisation_models.FundAllocation.objects.filter(ecc_pcc=form).first()

                if fund_obj:
                    fund_obj.account = form.account
                    fund_obj.amount = receivable_dollar
                    fund_obj.save()   # ✅ signal fire
                else:
                    bill_realisation_models.FundAllocation.objects.create(
                        ecc_pcc=form,
                        account=form.account,
                        amount=receivable_dollar,
                        type='ecc_pcc'
                    )  #



                messages.success(request, "Financial Calculation Updated Successfully!!!")
                return redirect("financial-caclulation-index")
            else:
                print(form.errors)

        context={
            'form': form,
            'user_obj': user_obj
        }
        return render(request, 'f_nd_b_app/financial_calculations/ecc_pcc/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

def financial_calculation_delete_view(request, pk):
    if request.user.is_superuser == True:
        try:
            selected_group = get_object_or_404(financial_calculation_models.FinancialCalculations, id=pk)

            bill_realisation_models.FundAllocation.objects.filter(ecc_pcc=selected_group).delete()

            selected_group.delete()

            messages.success(request, "Financial Calculation Deleted Successfully!!!")
            return redirect("financial-caclulation-index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("financial-caclulation-index")
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        try:
            selected_group = get_object_or_404(financial_calculation_models.FinancialCalculations, id=pk)

            bill_realisation_models.FundAllocation.objects.filter(ecc_pcc=selected_group).delete()

            selected_group.delete()

            messages.success(request, "Financial Calculation Deleted Successfully!!!")
            return redirect("financial-caclulation-index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("financial-caclulation-index")
    else:

        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def force_loan_create_view(request,pk):
    if request.user.is_superuser == True:
        doc_obj=back_to_back_models.BTBPayments.objects.get(id=pk)
        form = financial_calculation_forms.ForceLoanForm(initial={
                'file': doc_obj.btb_lc.parent_file,
                'finance_company':doc_obj.btb_lc.parent_file.beneficiary_company,
                'btb_lc':doc_obj.btb_lc,

               
            })
        breakdowns = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(
        payment_request_id=doc_obj.payment_request
        )
        order_obj=files_models.BacklogBudgets.objects.get(id=doc_obj.order_no_obj.id)
        bank_accounts = beneficiary_companies.BankAccount.objects.filter(
            finance_company=doc_obj.btb_lc.parent_file.beneficiary_company,
            ac_type__purpose='btb'
        )

        initial_data = []
        for b in breakdowns:
            file_account_value = bill_realisation_models.FundAllocation.objects.filter(
                realisation__order_no__id=b.pi_breakdown.pi.parent_order.id,
                account=bank_accounts.first()
            ).aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0.00')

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
                'payment_value': b.consignment_value,
                'file':f"{b.pi_breakdown.pi.parent_file}({b.pi_breakdown.pi.parent_order.order_no})",
                'order_balance':round(order_balance,2),
            })
        formset = btb_settlement_forms.BTBSettlementPIFormSet(
            initial=initial_data
        )

        if request.method =="POST":
            form = financial_calculation_forms.ForceLoanForm(request.POST,request.FILES)
            formset = btb_settlement_forms.BTBSettlementPIFormSet(
            request.POST
        )
            if form.is_valid() and formset.is_valid():
                receivable_tk = form.cleaned_data['value_tk']
                dollar_rate = form.cleaned_data['conversion_rate']

                receivable_dollar = round(receivable_tk / dollar_rate, 2)
                form = form.save(commit=False)
                form.btb_payment=doc_obj
                form.head='ecc'
                form.finance_company=doc_obj.btb_lc.parent_file.beneficiary_company
                form.file=doc_obj.btb_lc.parent_file
                form.purpose='force_loan'
                form.save()
                bill_realisation_models.FundAllocation.objects.create(ecc_pcc=form,account=form.account,amount=receivable_dollar,type='ecc_pcc')
                settlement = btb_settlement_models.BTBSettlement.objects.create(company=doc_obj.btb_lc.parent_file.beneficiary_company,file=doc_obj.btb_lc.parent_file,account=form.account,order=order_obj,payment_date=form.loan_create_date,btb_payment_request=doc_obj,is_payment_done=True)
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

                documents = request.FILES.getlist('payment_documents')

                if documents:
                    for doc in documents:
                        btb_settlement_models.BTBSettlementDocument.objects.create(
                            btb_setelment=settlement,
                            document=doc
                        )
                messages.success(request, "Financial Calculation Added Successfully!!!")
                return redirect("btb_payment_settlement")
            else:
                print("Errors", form.errors)

        context ={
            'form':form,
            'formset':formset
        }

        return render(request, 'f_nd_b_app/force_loan/create.html', context)
    
    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name ='f_nd_b')
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'dept_admin':
        doc_obj=back_to_back_models.BTBPayments.objects.get(id=pk)
        form = financial_calculation_forms.ForceLoanForm(initial={
                'file': doc_obj.btb_lc.parent_file,
                'finance_company':doc_obj.btb_lc.parent_file.beneficiary_company,
                'btb_lc':doc_obj.btb_lc,

               
            })
        breakdowns = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(
        payment_request_id=doc_obj.payment_request
        )
        order_obj=files_models.BacklogBudgets.objects.get(id=doc_obj.order_no_obj.id)
        bank_accounts = beneficiary_companies.BankAccount.objects.filter(
            finance_company=doc_obj.btb_lc.parent_file.beneficiary_company,
            ac_type__purpose='btb'
        )

        initial_data = []
        for b in breakdowns:
            file_account_value = bill_realisation_models.FundAllocation.objects.filter(
                realisation__order_no__id=b.pi_breakdown.pi.parent_order.id,
                account=bank_accounts.first()
            ).aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0.00')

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
                'payment_value': b.consignment_value,
                'file':f"{b.pi_breakdown.pi.parent_file}({b.pi_breakdown.pi.parent_order.order_no})",
                'order_balance':round(order_balance,2),
            })
        formset = btb_settlement_forms.BTBSettlementPIFormSet(
            initial=initial_data
        )

        if request.method =="POST":
            form = financial_calculation_forms.ForceLoanForm(request.POST,request.FILES)
            formset = btb_settlement_forms.BTBSettlementPIFormSet(
            request.POST
        )
            if form.is_valid() and formset.is_valid():
                receivable_tk = form.cleaned_data['value_tk']
                dollar_rate = form.cleaned_data['conversion_rate']

                receivable_dollar = round(receivable_tk / dollar_rate, 2)
                form = form.save(commit=False)
                form.btb_payment=doc_obj
                form.head='ecc'
                form.finance_company=doc_obj.btb_lc.parent_file.beneficiary_company
                form.file=doc_obj.btb_lc.parent_file
                form.purpose='force_loan'
                form.save()
                bill_realisation_models.FundAllocation.objects.create(ecc_pcc=form,account=form.account,amount=receivable_dollar,type='ecc_pcc')
                settlement = btb_settlement_models.BTBSettlement.objects.create(company=doc_obj.btb_lc.parent_file.beneficiary_company,file=doc_obj.btb_lc.parent_file,account=form.account,order=order_obj,payment_date=form.loan_create_date,btb_payment_request=doc_obj,is_payment_done=True)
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

                documents = request.FILES.getlist('payment_documents')

                if documents:
                    for doc in documents:
                        btb_settlement_models.BTBSettlementDocument.objects.create(
                            btb_setelment=settlement,
                            document=doc
                        )
                messages.success(request, "Financial Calculation Added Successfully!!!")
                return redirect("btb_payment_settlement")
            else:
                print("Errors", form.errors)

        context ={
            'form':form,
            'formset':formset
        }

        return render(request, 'f_nd_b_app/force_loan/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def force_loan_update_view(request, pk):

    obj = financial_calculation_models.FinancialCalculations.objects.get(id=pk)
    company = obj.finance_company
    try:
        order_obj = obj.btb_payment.order_no_obj
    except:
       order_obj=None 
    # 🔥 Related objects ধরো
    fund_obj = bill_realisation_models.FundAllocation.objects.filter(ecc_pcc=obj).first()
    settlement = btb_settlement_models.BTBSettlement.objects.filter(
        btb_payment_request=obj.btb_payment
    ).first()
 
    if request.method == "POST":

        form = financial_calculation_forms.UpdateForceLoanForm(
            request.POST,
            request.FILES,
            instance=obj,
        )

        formset = btb_settlement_forms.BTBSettlementPIFormSet(request.POST)

        if form.is_valid() and formset.is_valid():

            receivable_tk = form.cleaned_data['value_tk']
            dollar_rate = form.cleaned_data['conversion_rate']
            receivable_dollar = round(receivable_tk / dollar_rate, 2)

            updated_obj = form.save(commit=False)

            # 🔹 Ensure btb_payment & finance_company are always set
            updated_obj.btb_payment = obj.btb_payment
            updated_obj.finance_company = obj.finance_company
            updated_obj.head = 'ecc'
            updated_obj.purpose = 'force_loan'
            
            updated_obj.save()

            # 🔥 1️⃣ FundAllocation Update
            if fund_obj:
                fund_obj.account = updated_obj.account
                fund_obj.amount = receivable_dollar
                fund_obj.save()
            else:
                bill_realisation_models.FundAllocation.objects.create(
                    ecc_pcc=updated_obj,
                    account=updated_obj.account,
                    amount=receivable_dollar,
                    type='ecc_pcc'
                )

            # 🔥 2️⃣ Settlement Update
            if settlement:
                settlement.account = updated_obj.account
                settlement.payment_date = updated_obj.loan_create_date
                settlement.save()

                # পুরানো PI গুলো delete করে নতুন add
                settlement.btbsetelment_pi.all().delete()

            else:
                settlement = btb_settlement_models.BTBSettlement.objects.create(
                    company=company,
                    file=updated_obj.file,
                    account=updated_obj.account,
                    order=order_obj,
                    payment_date=updated_obj.loan_create_date,
                    is_payment_done=True
                )

            # 🔥 3️⃣ Settlement PI recreate
            for f in formset:
                if f.cleaned_data:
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
            messages.success(request, "Force Loan Updated Successfully")
            return redirect("financial-caclulation-index")

    else:
        form = financial_calculation_forms.UpdateForceLoanForm(instance=obj,initial={
            'btb_lc':obj.btb_payment.btb_lc
        })

        # 🔥 Existing PI data load
        existing_pis = []
        existing_pi = btb_settlement_models.BTBSettlementPI.objects.filter(
        btb_setelment=settlement)
        if settlement:
            for pi in existing_pi:
                existing = existing_pi.filter(payment_pi_breakdown=pi.id).first()
                file_account_value = bill_realisation_models.FundAllocation.objects.filter(
                    realisation__order_no__id=pi.payment_pi_breakdown.pi_breakdown.pi.parent_order.id,
                    account=settlement.account
                ).aggregate(
                    total=Sum('amount')
                )['total'] or Decimal('0.00')

                order_total_payment=btb_settlement_models.BTBSettlementPI.objects.filter(btb_setelment__account=settlement.account,payment_pi_breakdown__pi_breakdown__pi__parent_order__id=pi.payment_pi_breakdown.pi_breakdown.pi.parent_order.id).aggregate(
                        total=Sum('payment_value')
                    )['total'] or 0
                order_balance = float(file_account_value) - order_total_payment
                existing_pis.append({
                    'payment_pi_breakdown': pi.payment_pi_breakdown_id,
                    'payment_value': pi.payment_value,
                    'pi_number': str(pi.payment_pi_breakdown.pi_breakdown.pi.pi_no),
                    'received_qty': pi.payment_pi_breakdown.received_qty,
                    'consignment_value': pi.payment_pi_breakdown.consignment_value,
                    'balance':round(pi.payment_pi_breakdown.balance,2),
                    'file':f"{pi.payment_pi_breakdown.pi_breakdown.pi.parent_file}({pi.payment_pi_breakdown.pi_breakdown.pi.parent_order.order_no})",
                    'order_balance':round(order_balance,2),
                })

        formset = btb_settlement_forms.BTBSettlementPIFormSet(initial=existing_pis)

    return render(request, 'f_nd_b_app/force_loan/update.html', {
        'form': form,
        'formset': formset
    })

# @login_required
# def force_loan_delete_view(request, pk):
#     try:
#         obj = get_object_or_404(financial_calculation_models.FinancialCalculations, id=pk)
#         bill_realisation_models.FundAllocation.objects.filter(ecc_pcc=obj).delete()

#         settlement = btb_settlement_models.BTBSettlement.objects.filter(btb_payment_request=obj.btb_payment).first()
#         if settlement:
#             settlement.btbsetelment_pi.all().delete()
#             btb_settlement_models.BTBSettlementDocument.objects.filter(btb_setelment=settlement).delete()
#             payment_obj=back_to_back_models.BTBPayments.objects.get(id=obj.btb_payment.id)
#             payment_obj.is_payment_done=False
#             payment_obj.save()
#             settlement.delete()
#         obj.delete()

#         messages.success(request, "Force Loan Deleted Successfully!!!")
#         return redirect("financial-caclulation-index")
#     except:
#         messages.error(request, "Delete is not possible.")
#         return redirect("financial-caclulation-index")
from django.db import transaction

@login_required
def force_loan_delete_view(request, pk):
    try:
        with transaction.atomic():  # ✅ START TRANSACTION

            obj = get_object_or_404(
                financial_calculation_models.FinancialCalculations, id=pk
            )

            # 🔹 Delete Fund Allocation
            bill_realisation_models.FundAllocation.objects.filter(
                ecc_pcc=obj
            ).delete()

            # 🔹 Get settlement
            settlement = btb_settlement_models.BTBSettlement.objects.filter(
                btb_payment_request=obj.btb_payment
            ).first()

            if settlement:
                # 🔹 Delete settlement related PI
                settlement.btbsetelment_pi.all().delete()

                # 🔹 Delete documents
                btb_settlement_models.BTBSettlementDocument.objects.filter(
                    btb_setelment=settlement
                ).delete()

                # 🔹 Update payment
                payment_obj = back_to_back_models.BTBPayments.objects.get(
                    id=obj.btb_payment.id
                )
                payment_obj.is_payment_done = False
                payment_obj.save()

                # 🔹 Delete settlement
                settlement.delete()

            # 🔹 Finally delete main object
            obj.delete()

        messages.success(request, "Force Loan Deleted Successfully!!!")

    except Exception as e:
        print("ERROR:", str(e))  # optional debug
        messages.error(request, "Delete is not possible.")

    return redirect("financial-caclulation-index")
    
@login_required
def financial_calculation_modal_view(request, pk):
    item = get_object_or_404(financial_calculation_models.FinancialCalculations, id=pk)
    settlement_obj=financial_calculation_models.EccPccSettlement.objects.filter(ld_no=item)
    total_settled = settlement_obj.aggregate(
            total=Sum('principle')
        )['total'] or 0
    paid_interest = settlement_obj.aggregate(
            total=Sum('interset')
        )['total'] or 0
    return render(request, "f_nd_b_app/force_loan/financial_calculation_modal.html", {"item": item,'settlement_obj':settlement_obj,'total_settled':total_settled,'paid_interest':paid_interest})
@login_required
def financial_calculation_view(request, pk):
    item = get_object_or_404(financial_calculation_models.FinancialCalculations, id=pk)
    settlement_obj=financial_calculation_models.EccPccSettlement.objects.filter(ld_no=item)
    total_settled = settlement_obj.aggregate(
            total=Sum('principle')
        )['total'] or 0
    paid_interest = settlement_obj.aggregate(
            total=Sum('interset')
        )['total'] or 0
    return render(request, "f_nd_b_app/force_loan/financial_calculation_details.html", {"item": item,'settlement_obj':settlement_obj,'total_settled':total_settled,'paid_interest':paid_interest})


def ld_settlement_create(request, ld_ids):

    id_list = ld_ids.split(",")

    ld_objects = financial_calculation_models.FinancialCalculations.objects.filter(id__in=id_list)

    initial_data = []

    for obj in ld_objects:
        initial_data.append({
            "ld_no": obj.id,
            "ld_no_obj": obj,
            "principle": obj.remaining_principle,
            'interset':obj.due_interest
        })

    # ⭐ Dynamic formset
    SettlementFormSet = modelformset_factory(
        financial_calculation_models.EccPccSettlement,
        form=financial_calculation_forms.EccPccSettlementForm,
        extra=len(initial_data)   # ⭐ IMPORTANT
    )

    if request.method == "POST":

        formset = SettlementFormSet(request.POST)

        if formset.is_valid():
            instances = formset.save(commit=False)

            # for instance in instances:

            #     instance.save()
            for form, instance in zip(formset.forms, instances):

                cleaned_data = form.cleaned_data

                is_done = cleaned_data.get('is_settlement_done', False)
                if is_done:
                    ld_objects=instance.ld_no
                    ld_objects.is_settlement_done = is_done
                    ld_objects.save()
                instance.save()


            messages.success(request, "Settlement Successfully Created")
            return redirect("financial-caclulation-index")

        else:
            print(formset.errors)

    else:

        formset = SettlementFormSet(
            queryset=financial_calculation_models.EccPccSettlement.objects.none(),
            initial=initial_data
        )

    context = {
        "formset": formset,
        "ld_objects": ld_objects
    }

    return render(request, "f_nd_b_app/ld_settlement/create.html", context)

@login_required
def ld_settlement_update(request, pk):

    settlement = get_object_or_404(
        financial_calculation_models.EccPccSettlement,
        id=pk
    )

    if request.method == "POST":
        form = financial_calculation_forms.EccPccSettlementForm(
            request.POST,
            instance=settlement
        )

        if form.is_valid():
            form.save()

            messages.success(request, "Settlement Successfully Updated")
            return redirect("financial-calculation-details", settlement.ld_no.id)

    else:
        form = financial_calculation_forms.EccPccSettlementForm(instance=settlement)

    context = {
        "form": form,
        "settlement": settlement
    }

    return render(request, "f_nd_b_app/ld_settlement/update.html", context)

@login_required
def ld_settlement_delete_view(request, pk):
    try:
        settlement = get_object_or_404(
            financial_calculation_models.EccPccSettlement,
            id=pk
        )
        ld_id = settlement.ld_no.id

        settlement.delete()

        messages.success(request, "Settlement Deleted Successfully!!!")

        return redirect("financial-calculation-details", ld_id)

    except Exception:
        messages.error(request, "Delete is not possible.")

        return redirect("financial-caclulation-index")

