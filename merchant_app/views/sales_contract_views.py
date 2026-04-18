from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from sample_app.models import sample_models, sample_size_quantity_models, fabric_samples_models, accessory_samples_models, print_sample_models, wash_sample_models, embroidery_sample_models
from merchant_app.models import merchant_team_user_models, style_models, fabric_models, accessory_models, wash_models, print_models, embroidery_models,accessory_unit_models,budget_models,purchase_order_models,sales_contract_models,merchant_team_models, terms_condition_models, buyer_info_models
from merchant_app.models import merchant_team_user_models, style_models, fabric_models, accessory_models, wash_models, print_models, embroidery_models,accessory_unit_models,budget_models,purchase_order_models,sales_contract_models,merchant_team_models, terms_condition_models,buyer_info_models
from merchant_app.forms import sample_forms,sales_contract_forms
from django.db import transaction
from django.http import JsonResponse
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.utils import timezone
from django.core.paginator import Paginator
@login_required

def budget_style_load_views(request):
    budget = request.GET.getlist('budget')
    print('budget',budget)
    style_id_list=budget_models.Budgets.objects.filter(budget_name__id__in=list(budget)).values_list('style',flat=True)
    print('style',style_id_list)
    style = style_models.Styles.objects.filter(id__in=list(style_id_list))
    return render(request, 'merchant_app/sale_contract/style_load.html', {'style': style})


@login_required

def purchase_order_sale_contract_load_views(request):
    style_id = request.GET.getlist('style[]')
    purchase_orders = purchase_order_models.PurchaseOrders.objects.filter(style__id__in=list(style_id))
    
    for item in purchase_orders:
        print(f'po number {item} style {item.style}')
    
    return render(request, 'merchant_app/budget/purchase_order_load.html', {'purchase_orders': purchase_orders})
@login_required
def salecontract_create_views(request):
    form=sales_contract_forms.SaleContractForm(user=request.user)
    if request.user.is_superuser == True:
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(sale_contract_budget__isnull=True).order_by('-id')
        form.fields['payment_terms'].queryset = terms_condition_models.PaymentTerms.objects.filter(type='export')
        form.fields['lc_issuing_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
    if request.user.marchant_user_type == 'merchant_mother_admin':
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(sale_contract_budget__isnull=True).order_by('-id')
        form.fields['payment_terms'].queryset = terms_condition_models.PaymentTerms.objects.filter(type='export')
        form.fields['lc_issuing_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(sale_contract_budget__isnull=True).order_by('-id')
        form.fields['payment_terms'].queryset = terms_condition_models.PaymentTerms.objects.filter(type='export')
        form.fields['lc_issuing_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user': 
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(team__id__in=list(teams), sale_contract_budget__isnull=True).order_by('-id')
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(id__in=list(teams))
        form.fields['payment_terms'].queryset = terms_condition_models.PaymentTerms.objects.filter(type='export')
        form.fields['lc_issuing_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
    sale_form = sales_contract_forms.SaleContactDocumentFormset()
    if request.method == 'POST':
        
        form=sales_contract_forms.SaleContractForm(request.POST, user=request.user)
        if request.user.is_superuser == True:
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(sale_contract_budget__isnull=True).order_by('-id')
            form.fields['lc_issuing_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
        elif request.user.marchant_user_type == 'merchant_mother_admin':
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(sale_contract_budget__isnull=True).order_by('-id')
            form.fields['lc_issuing_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(sale_contract_budget__isnull=True).order_by('-id')
            form.fields['lc_issuing_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user': 
            teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(team__id__in=list(teams), sale_contract_budget__isnull=True).order_by('-id')
            form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(id__in=list(teams))
            form.fields['lc_issuing_bank'].queryset = buyer_info_models.BuyerBanks.objects.all()
        sale_form = sales_contract_forms.SaleContactDocumentFormset(request.POST,request.FILES)
        if form.is_valid() and sale_form.is_valid():
            style_list = list(request.POST.getlist('style'))
            po_list = list(request.POST.getlist('po'))
            budget_list=list(request.POST.getlist('budget'))
            total_value=form.cleaned_data['total_value']
            delivery_terms = form.cleaned_data['delivery_terms']
            payment_terms = form.cleaned_data['payment_terms']
            lc_ship_date = form.cleaned_data['lc_ship_date']
            lc_experty_date = form.cleaned_data['lc_experty_date']
            export_date = form.cleaned_data['export_date']
            team=form.cleaned_data['team']

            sales_contract_no=form.cleaned_data['sales_contract_no']

            sales_contract_obj=sales_contract_models.BuyerSalesContracts.objects.create(
                total_value = total_value,
                sales_contract_no = sales_contract_no,
                team = team,
                delivery_terms = delivery_terms,
                payment_terms = payment_terms,
                lc_ship_date = lc_ship_date,
                lc_experty_date = lc_experty_date,
                export_date = export_date
            )
            duplicate_po_found = False
            for po in po_list:
                po_obj=purchase_order_models.PurchaseOrders.objects.get(id=po)
                try:
                    sales_contract_models.SalesContractPOs.objects.create(sales_contract=sales_contract_obj,po=po_obj)
                except IntegrityError:
                    form = sales_contract_forms.SaleContractForm()
                    sale_form = sales_contract_forms.SaleContactDocumentFormset()
                    messages.warning(request, f"This PO is already exists!!!")
                    duplicate_po_found = True
                    break

            
            if duplicate_po_found:
                sales_contract_obj.delete()
                return render(request, 'merchant_app/sale_contract/create.html', {'form': form, 'sale_form': sale_form})
            for item in budget_list:
                budget_obj=budget_models.BudgetNames.objects.get(id=int(item))
                sales_contract_models.SalesContractBudgets.objects.create(sales_contract=sales_contract_obj,budget=budget_obj)
            for style in style_list:
                style_obj=style_models.Styles.objects.get(id=style)
                sales_contract_models.SalesContractStyles.objects.create(sales_contract=sales_contract_obj,style=style_obj)

            try:
                for item in sale_form:
                    if item.cleaned_data['document_type']:
                        doc_type=sales_contract_models.SalesContractDocumentTypes.objects.create(sales_contract=sales_contract_obj,type=item.cleaned_data['document_type'])
                    if item.cleaned_data['document_no'] and item.cleaned_data['document_type']:
                        # sales_contract_models.SalesContractDocumentTypes.objects.create(sales_contract=sales_contract_obj,)
                        sales_contract_models.SalesContractDocuments.objects.create(sales_contract=sales_contract_obj,document_type=doc_type,documnent=item.cleaned_data['documnent'],terms_condition=item.cleaned_data['terms_condition'],document_no=item.cleaned_data['document_no'])
            except KeyError as e:
                messages.warning(request, f"Missing field in formset: {str(e)}")

            messages.success(request, 'Sales Contract Created Successfully!!!')
            return redirect('sale_contract_index')      
    context = {
        'form':form,
        'sale_form':sale_form,
    }
    
    return render(request, 'merchant_app/sale_contract/create.html', context)

@login_required
def salecontract_index_views(request):
    if request.user.is_superuser == True:
        sales_contract_obj=sales_contract_models.BuyerSalesContracts.objects.all().order_by('-id')
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        sales_contract_obj=sales_contract_models.BuyerSalesContracts.objects.all().order_by('-id')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        sales_contract_obj=sales_contract_models.BuyerSalesContracts.objects.all().order_by('-id')
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        sales_contract_obj=sales_contract_models.BuyerSalesContracts.objects.filter(team__id__in=list(teams)).order_by('-id')
    paginator = Paginator(sales_contract_obj, 20)  # Show 10 items per page
    page_number = request.GET.get('page')  # Get the current page number from the request
    page_obj = paginator.get_page(page_number)  # Get the page object for the current page

    sales_contract=[]
    for item in page_obj:
        temp=[]
        temp.append(item.total_value)
        budget_list=sales_contract_models.SalesContractBudgets.objects.filter(sales_contract=item).values_list('budget__name',flat=True)
        temp.append(budget_list)
        style_list=sales_contract_models.SalesContractStyles.objects.filter(sales_contract=item).values_list('style__style_number',flat=True)
        temp.append(style_list)
        po_list=sales_contract_models.SalesContractPOs.objects.filter(sales_contract=item).values_list('po__purchase_order_number',flat=True)
        temp.append(po_list)
        doc_type=sales_contract_models.SalesContractDocumentTypes.objects.filter(sales_contract=item).values_list('type',flat=True)
        temp.append(doc_type)
        temp.append(item.id)
        temp.append(item)
        po_style_no=sales_contract_models.SalesContractPOs.objects.filter(sales_contract=item).values_list('po__style__style_number',flat=True)
        temp.append(po_style_no)
        sales_contract.append(temp)
    context={
        'sales_contract':sales_contract,
        'page_obj':page_obj,
    }
    return render(request, 'merchant_app/sale_contract/index.html',context)


@login_required
def salecontract_details_views(request,pk):
    sales_contract_obj=sales_contract_models.BuyerSalesContracts.objects.get(id=pk)
    sales_contract_temp=sales_contract_models.BuyerSalesContracts.objects.filter(id=pk)
    po_obj=sales_contract_models.SalesContractPOs.objects.filter(sales_contract__id=pk)
    sales_contract=[]
    for item in sales_contract_temp:
        temp=[]
        temp.append(item.total_value)
        budget_list=sales_contract_models.SalesContractBudgets.objects.filter(sales_contract=item).values_list('budget__name',flat=True)
        temp.append(budget_list)
        style_list=sales_contract_models.SalesContractStyles.objects.filter(sales_contract=item).values_list('style__style_number',flat=True)
        temp.append(style_list)
        po_list=sales_contract_models.SalesContractPOs.objects.filter(sales_contract=item).values_list('po__purchase_order_number',flat=True)
        temp.append(po_list)
        doc_type=sales_contract_models.SalesContractDocumentTypes.objects.filter(sales_contract=item).values_list('type',flat=True)
        temp.append(doc_type)
        temp.append(item.id)
        temp.append(item)
        sales_contract.append(temp)
    doc_obj=sales_contract_models.SalesContractDocuments.objects.filter(sales_contract=sales_contract_obj)
    context={
        'sales_contract_obj':sales_contract_obj,
        'sales_contract':sales_contract,
        'po_obj':po_obj,
        'doc_obj':doc_obj,
    }
    return render(request, 'merchant_app/sale_contract/details.html',context)

@login_required
def sales_contract_update_view(request, pk):
    get_obj = sales_contract_models.BuyerSalesContracts.objects.get(id=pk)
    form = sales_contract_forms.UpdateSalesContract(instance = get_obj)
    budget_id_list = sales_contract_models.SalesContractBudgets.objects.filter(sales_contract=get_obj).values_list('budget', flat=True)
    budget_obj = budget_models.BudgetNames.objects.filter(id__in=list(budget_id_list)).values_list('buyer_name', flat=True)
    form.fields['lc_issuing_bank'].queryset = buyer_info_models.BuyerBanks.objects.filter(buyer__id__in=list(budget_obj))
    if request.method == "POST":
        form = sales_contract_forms.UpdateSalesContract(request.POST, instance = get_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Sales Contract Updated Successfully!!!")
            return redirect("sale_contract_details", get_obj.id)
        else:
            messages.error("Invalid form.")
    context = {
        'form': form
    }
    return render(request, 'merchant_app/sale_contract/update.html',context)

@login_required
def salecontract_po_delete_view(request,id):
    po_obj = sales_contract_models.SalesContractPOs.objects.get(id= id)
    po_obj.delete()
    messages.success(request,"PO Deleted Successfully!!!")
    return redirect('sale_contract_details',  po_obj.sales_contract.id)

@login_required
def salecontract_po_create_view(request,id):
    sales_contract=sales_contract_models.BuyerSalesContracts.objects.get(id=id)
    sales_contract_budget=sales_contract_models.SalesContractBudgets.objects.filter(sales_contract__id=id).values_list('budget',flat=True)
    # print('sales_contract_budget',sales_contract_budget)
    budget_style_id=budget_models.Budgets.objects.filter(budget_name__id__in=list(sales_contract_budget)).values_list('style',flat=True)
    # print('budget_style_id',budget_style_id)
    form=sales_contract_forms.SalecontractCreatePOForm()
    form.fields['po'].queryset =purchase_order_models.PurchaseOrders.objects.filter(style__id__in=budget_style_id, sale_contract__isnull=True)
    if request.method == 'POST':
        form=sales_contract_forms.SalecontractCreatePOForm(request.POST)
        form.fields['po'].queryset =purchase_order_models.PurchaseOrders.objects.filter(style__id__in=budget_style_id, sale_contract__isnull=True)
        if form.is_valid():
            form = form.save(commit=False)
            form.sales_contract=sales_contract
            form.save()
            messages.success(request,"PO Added Successfully!!!")
            return redirect('sale_contract_details',  sales_contract.id)
    context={
        'form':form,
    }
    return render(request, 'merchant_app/sale_contract/po_create.html',context)


@login_required
def salecontract_doc_delete_view(request,id):
    doc_obj = sales_contract_models.SalesContractDocuments.objects.get(id= id)
    doc_obj.delete()
    doc_type_obj=sales_contract_models.SalesContractDocumentTypes.objects.filter(id=doc_obj.document_type.id).delete()
    messages.success(request,"Document Is Deleted Successfully!!!")
    return redirect('sale_contract_details',  doc_obj.sales_contract.id)


@login_required
def salecontract_doc_create_view(request,id):
    sales_contract=sales_contract_models.BuyerSalesContracts.objects.get(id=id)
    form=sales_contract_forms.SalecontractCreateForm()
    if request.method == 'POST':
        form=sales_contract_forms.SalecontractCreateForm(request.POST,request.FILES)
        if form.is_valid():
            doc_type=form.cleaned_data['document_type']
            doc_type_obj=sales_contract_models.SalesContractDocumentTypes.objects.create(sales_contract=sales_contract,type=doc_type)
            form = form.save(commit=False)
            form.sales_contract=sales_contract
            form.document_type=doc_type_obj
            form.save()
            messages.success(request,"Document Is Added Successfully!!!")
            return redirect('sale_contract_details',  sales_contract.id)
    context={
        'form':form,
    }
    return render(request, 'merchant_app/sale_contract/doc_create.html',context)
@login_required
def salecontract_all_delete_view(request,id):
    try:
        with transaction.atomic():
            sale_obj = sales_contract_models.BuyerSalesContracts.objects.get(id= id)
            budget_obj=sales_contract_models.SalesContractBudgets.objects.filter(sales_contract=sale_obj)
            budget_obj.delete()
            style=sales_contract_models.SalesContractStyles.objects.filter(sales_contract=sale_obj)
            style.delete()
            po=sales_contract_models.SalesContractPOs.objects.filter(sales_contract=sale_obj)
            po.delete()
        
            doc=sales_contract_models.SalesContractDocuments.objects.filter(sales_contract=sale_obj)
            doc.delete()
            doc_type=sales_contract_models.SalesContractDocumentTypes.objects.filter(sales_contract=sale_obj)
            doc_type.delete()
            sale_obj.delete()
            messages.success(request,"Sales Contract Deleted Successfully!!!")
            return redirect('sale_contract_index')
    except:
        messages.error(request, 'Delete is not possible')
        return redirect('sale_contract_index')