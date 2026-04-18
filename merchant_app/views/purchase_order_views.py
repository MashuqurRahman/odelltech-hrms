from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from merchant_app.models import lot_number_models, merchant_team_user_models, style_models, purchase_order_models, budget_models, size_scale_models, export_request_models
from django.contrib import messages
from merchant_app.forms import purchase_order_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from collections import defaultdict

@login_required

def purchase_order_index_views(request):

          
    if request.user.is_superuser == True:
        lot_number_list = lot_number_models.LotNumbers.objects.all().order_by('-id', 'purchase_number__style__style_number', 'purchase_number__purchase_order_number')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        lot_number_list = lot_number_models.LotNumbers.objects.all().order_by('-id', 'purchase_number__style__style_number', 'purchase_number__purchase_order_number')
        #lot_number_list = lot_number_models.LotNumbers.objects.filter(mother_organization__id = request.user.mother_organization.id).order_by('-id')

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        lot_number_list = lot_number_models.LotNumbers.objects.all().order_by('-id', 'purchase_number__style__style_number', 'purchase_number__purchase_order_number')
        #lot_number_list = lot_number_models.LotNumbers.objects.filter(sister_organization__id = request.user.sister_organization.id).order_by('-id')
    
    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__style__team__id__in = list(teams)).order_by('-id', 'purchase_number__style__style_number', 'purchase_number__purchase_order_number')

    grouped_data = []
    style_po_dict = defaultdict(lambda: defaultdict(list))

    for lot in lot_number_list:
        style_number = lot.purchase_number.style.style_number
        po_number = lot.purchase_number.purchase_order_number
        style_po_dict[style_number][po_number].append(lot)

    for style_number, po_dict in style_po_dict.items():
        po_list = []
        for po_number, lots in po_dict.items():
            po_list.append({
                'po_number': po_number,
                'lots': lots,
                'po_rowspan': len(lots),
                'unit_price': lots[0].purchase_number.confirm_unit_price if lots else 0
            })

        total_lots = sum(po['po_rowspan'] for po in po_list)
        grouped_data.append({
            'style_number': style_number,
            'lot_count': total_lots,
            'purchase_orders': po_list
        })


    paginator = Paginator(grouped_data, 20)  # Show 10 bookings per page
    page = request.GET.get('page')  # Get the page number from the URL

    try:
        lot_number = paginator.page(page)
    except PageNotAnInteger:
        lot_number = paginator.page(1)  # If page is not an integer, deliver the first page
    except EmptyPage:
        lot_number = paginator.page(paginator.num_pages)  

    context = {
        'lot_number_list': lot_number
    }

    return render(request, 'merchant_app/purchase_orders/index.html', context)

@login_required

def update_page_lot_create_views(request,pk):
    print("test lot create")
    form=purchase_order_forms.LotNumberForm()
    purchase_order=purchase_order_models.PurchaseOrders.objects.get(id=pk)
    if not budget_models.BudgetPOS.objects.filter(purchase_order__id = pk).exists():
        if request.method == 'POST':
            form=purchase_order_forms.LotNumberForm(request.POST)
            if form.is_valid():
                fri_date=form.cleaned_data['fri_date']
                shipment_date=form.cleaned_data['shipment_date']
                quantity=form.cleaned_data['quantity']
                po_receive_date=purchase_order.po_receive_date
                if po_receive_date > fri_date:
                    messages.error(request, 'Error: Please Entry Po Receive Date Less Then Fri Date')
                    return redirect('merchant_purchase_order_create')
                elif fri_date>shipment_date:
                    messages.error(request, 'Error: Please Entry Fri Datee less Then Shipment Date')
                    return redirect('merchant_purchase_order_create')
                form = form.save(commit=False)
                form.purchase_number = purchase_order
                form.create_by_user = request.user
                form.mother_organization = purchase_order.style.mother_organization
                form.sister_organization = purchase_order.style.sister_organization
                form.branch = purchase_order.style.branch
                form.value=purchase_order.confirm_unit_price*quantity
                form.save()
                messages.success(request, 'Success: Lot created')
                return redirect('merchant_purchase_order_index')
    else:
        messages.error(request, 'This PO is already budgeted.No Lot can be added.')
        return redirect('merchant_purchase_order_index')

    context={
        'form':form
    }
    return render(request, 'merchant_app/purchase_orders/lot_create.html', context)

@login_required

def purchase_order_create_views(request):
    
    if request.method == 'POST':
        purchase_form = purchase_order_forms.PurchaseOrderForm(request.POST)
        LOTNumberFormSet = purchase_order_forms.LotNumberFormSet(request.POST)
        po_document_form = purchase_order_forms.PurchaseOrderFileForm(request.POST, request.FILES)

        if purchase_form.is_valid():
            get_style = int(request.POST['style'])
            style = style_models.Styles.objects.get(id=get_style)
        else:
            messages.error(request, 'Error: Purchase Order form is not Valid')
            return redirect('merchant_purchase_order_create') 
        if purchase_form.is_valid() and LOTNumberFormSet.is_valid() and po_document_form.is_valid():
            cost_per_unit= purchase_form.cleaned_data['confirm_unit_price']
            po_receive_date=purchase_form.cleaned_data['po_receive_date']
            purchase_form = purchase_form.save(commit=False)
            purchase_form.create_by_user = request.user
            purchase_form.mother_organization = style.mother_organization
            purchase_form.sister_organization = style.sister_organization
            purchase_form.branch = style.branch

            for form in LOTNumberFormSet:
                print('form',form)
                fri_date=form.cleaned_data.get('fri_date')
                shipment_date=form.cleaned_data.get('shipment_date')
                if fri_date is not None and shipment_date is not None:
                    if po_receive_date > fri_date:
                        messages.error(request, 'Error: Please Entry Po Receive Date Less Then Fri Date')
                        return redirect('merchant_purchase_order_create')
                    elif fri_date>shipment_date:
                        messages.error(request, 'Error: Please Entry Fri Datee less Then Shipment Date')
                        return redirect('merchant_purchase_order_create')
            purchase_form.save()

            files = request.FILES.getlist('po_documents')
            for f in files:
               purchase_order_models.PurchaseOrderFiles.objects.create(po=purchase_form, file=f)


            
            for form in LOTNumberFormSet:
                quantity= form.cleaned_data.get('quantity')
                if quantity is not None:
                    form = form.save(commit=False)
                    form.purchase_number = purchase_form
                    form.create_by_user = request.user
                    form.mother_organization = style.mother_organization
                    form.sister_organization = style.sister_organization
                    form.branch = style.branch
                    form.value=cost_per_unit*quantity
                    form.save()
            
            messages.success(request, 'Success: Purchase order created')
            return redirect('merchant_purchase_order_index')
        
        else:
            messages.error(request, 'Error: Purchase order is not created due to wrong type of information entry')
            return redirect('merchant_purchase_order_index')
            
    purchase_form = purchase_order_forms.PurchaseOrderForm()
    po_document_form = purchase_order_forms.PurchaseOrderFileForm()
    
    if request.user.is_superuser == True:
        purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', sister_organization__id = request.user.sister_organization.id)
    
    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', team__id__in=list(teams))
        
    LOTNumberFormSet = purchase_order_forms.LotNumberFormSet()
    lot_number_list = lot_number_models.LotNumbers.objects.all().order_by('-id')
    
    context = {
        'purchase_form': purchase_form,
        'lot_number_list': lot_number_list,
        'LOTNumberFormSet': LOTNumberFormSet,
        'po_document_form':po_document_form
    }
    
    return render(request, 'merchant_app/purchase_orders/create.html', context)

@login_required

def purchase_order_search_views(request):
    search_input = request.GET.get('search_input')
    print(' search_input', search_input)
    if request.user.is_superuser == True:
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input) | lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input) | lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input)
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input) | lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input)
    
    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input, purchase_number__style__team__id__in = list(teams)) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input, purchase_number__style__team__id__in = list(teams)) | lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input, purchase_number__style__team__id__in = list(teams))

    context = {
        'lot_number_list' : lot_number_list
    }

    return render(request, 'merchant_app/purchase_orders/search.html', context)

@login_required

def purchase_order_update_views(request, id, pk):
    budget_list=budget_models.BudgetPOS.objects.filter(purchase_order__id=id,budget_name__budget_submit_status='Approved')
    if budget_list:
        messages.error(request, 'Error: This Purchase order Budget Allredy Approved ')
        return redirect('merchant_purchase_order_index')
    else:
        get_purchase = purchase_order_models.PurchaseOrders.objects.get(id = id)
        lot =lot_number_models.LotNumbers.objects.get(id = pk)
        purchase_form = purchase_order_forms.PurchaseOrderForm(instance=get_purchase)
        lotform = purchase_order_forms.LotNumberForm(instance=lot)
        po_files = purchase_order_models.PurchaseOrderFiles.objects.filter(po__id=id)
        
        if request.user.is_superuser == True:
            purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved')
        
        elif request.user.marchant_user_type == 'merchant_mother_admin':
            purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', mother_organization__id = request.user.mother_organization.id)
        
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', sister_organization__id = request.user.sister_organization.id)
        
        else:
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
            purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', team__id__in=list(teams))
        
        if request.method == 'POST':
            purchase_form = purchase_order_forms.PurchaseOrderForm(request.POST, request.FILES,instance=get_purchase)
            lotform = purchase_order_forms.LotNumberForm(request.POST,instance=lot)
            get_style = int(request.POST['style'])
            style = style_models.Styles.objects.get(id=get_style)
            
            if purchase_form.is_valid() and lotform.is_valid():
                confirm_unit_price = purchase_form.cleaned_data.get('confirm_unit_price')
                quantity = lotform.cleaned_data.get('quantity')
                purchase_form = purchase_form.save(commit=False)
                lotform = lotform.save(commit=False)
                purchase_form.create_by_user = request.user
                purchase_form.mother_organization = style.mother_organization
                purchase_form.sister_organization = style.sister_organization
                purchase_form.branch = style.branch
                lotform.value = confirm_unit_price * quantity
                purchase_form.save()
                lotform.save()
                messages.success(request, 'Success: Purchase order Updated')
                return redirect('merchant_purchase_order_index')
            else:
                print("Errors", purchase_form.errors, lotform.errors)
            
        

        context = {
            'purchase_form': purchase_form,
            'lotform': lotform,
            'get_purchase':get_purchase,
            'po_files':po_files,
            'purchase_order':get_purchase,
            'lot':lot
        }
        
        return render(request, 'merchant_app/purchase_orders/update.html', context)

@login_required

def purchase_order_details_view(request, id):
    if request.user.is_superuser == True or request.user.marchant_user_type in ['merchant_mother_admin', 'merchant_sister_admin']:
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__id=id)
    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__id=id, purchase_number__style__team__id__in = list(teams))
        
    file_list = purchase_order_models.PurchaseOrderFiles.objects.filter(po__id=id)
    purchase_order = purchase_order_models.PurchaseOrders.objects.get(id = id)
    
    if lot_number_list.exists():
        style = lot_number_list.first().purchase_number.style
    else:
        messages.warning(request, 'Warning: No lot numbers found for this purchase order.')
        return redirect('merchant_purchase_order_index')
    
    context = {
        'lot_number_list': lot_number_list,
        'style': style,
        'file_list':file_list,
        'purchase_order':purchase_order
    }
           
    return render(request, 'merchant_app/purchase_orders/details.html', context)

@login_required

def purchase_order_delete_view(request, id, pk):
    
    if request.user.is_superuser == True:
        
        try:
            if not budget_models.BudgetPOS.objects.filter(purchase_order__id=id).exists():
        
                lot_number = lot_number_models.LotNumbers.objects.get(id = pk)
                lot_number.delete()
                if not lot_number_models.LotNumbers.objects.filter(purchase_number__id = id):
                    purchase_order=purchase_order_models.PurchaseOrders.objects.get(id=id).delete()
            
                messages.success(request, 'Success: Purchase order is deleted')
                return redirect('merchant_purchase_order_index')
                
            else:
                messages.warning(request, 'Warning: This lot is added in budget.Can not be deleted.')
                return redirect('merchant_purchase_order_index')
            
        except Exception as e:
            messages.warning(request, 'Warning: Purchase order is not deleted . Error {}'.format(e))
            return redirect('merchant_purchase_order_index')

    elif request.user.marchant_user_type == 'merchant_mother_admin':
        
        
        try:
            if not budget_models.BudgetPOS.objects.filter(purchase_order__id=id).exists():
                lot_number = lot_number_models.LotNumbers.objects.get(id = pk)
                lot_number.delete()
                if not lot_number_models.LotNumbers.objects.filter(purchase_number__id = id):
                    purchase_order=purchase_order_models.PurchaseOrders.objects.get(id=id).delete()
            
                messages.success(request, 'Success: Purchase order is deleted'.format(e))
                return redirect('merchant_purchase_order_index')
            else:
                messages.warning(request, 'Warning: This lot is added in budget.Can not be deleted.')
                return redirect('merchant_purchase_order_index')
            
                  
        
        except Exception as e:
            messages.warning(request, 'Warning: Purchase order is not deleted'.format(e))
            return redirect('merchant_purchase_order_index')

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        
        try:
            if not budget_models.BudgetPOS.objects.filter(purchase_order__id=id).exists():
                lot_number = lot_number_models.LotNumbers.objects.get(id = pk)
                lot_number.delete()
                if not lot_number_models.LotNumbers.objects.filter(purchase_number__id = id):
                    purchase_order=purchase_order_models.PurchaseOrders.objects.get(id=id).delete()
                messages.success(request, 'Success: Purchase order is deleted')
                return redirect('merchant_purchase_order_index')
            else:
                messages.warning(request, 'Warning: This lot is added in budget.Can not be deleted.')
                return redirect('merchant_purchase_order_index')
            
            
           
        
        except Exception as e:
                messages.warning(request, 'Warning: Purchase order is not deleted'.format(e))
                return redirect('merchant_purchase_order_index')

    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        
        try:
            if not budget_models.BudgetPOS.objects.filter(purchase_order__id=id).exists():
                lot_number = lot_number_models.LotNumbers.objects.get(id = pk)
                lot_number.delete()
                if not lot_number_models.LotNumbers.objects.filter(purchase_number__id = id):
                    purchase_order=purchase_order_models.PurchaseOrders.objects.get(id=id).delete()
                messages.success(request, 'Success: Purchase order is deleted')
                return redirect('merchant_purchase_order_index')
            else:
                messages.warning(request, 'Warning: This lot is added in budget.Can not be deleted.')
                return redirect('merchant_purchase_order_index')
                
              
        
        except Exception as e:
            messages.warning(request, 'Warning: Purchase order is not deleted. Error '.format(e))
            return redirect('merchant_purchase_order_index')
        

@login_required
def po_file_delete_view(request,id,lot_id,po_id):
    file = purchase_order_models.PurchaseOrderFiles.objects.get(id= id)
    file.delete()
    messages.success(request,"File Deleted.")
    return redirect('merchant_purchase_order_update',  po_id, lot_id)

@login_required
def po_file_create_view(request,lot_id,po_id):
    purchase_order = purchase_order_models.PurchaseOrders.objects.get(id=po_id)
    if request.method == 'POST':
        po_document_form = purchase_order_forms.PurchaseOrderFileForm(request.POST, request.FILES)
        if po_document_form.is_valid():

            files = request.FILES.getlist('po_documents')
            for f in files:
                purchase_order_models.PurchaseOrderFiles.objects.create(po=purchase_order, file=f)

        messages.success(request,"File Added")
        return redirect('merchant_purchase_order_update',  po_id, lot_id)
    else:
        po_document_form = purchase_order_forms.PurchaseOrderFileForm()
    context={
        'form':po_document_form 
    }

    return render(request, 'merchant_app/purchase_orders/file_create.html',context )
    

# LOT DIVISON

@login_required
def lot_division_create_view(request):
    form = purchase_order_forms.LotDivisionForm()
    LotDivisionSizeScaleFormSet = purchase_order_forms.LotDivisionSizeScaleFormSet
    formset = LotDivisionSizeScaleFormSet(queryset=size_scale_models.SizeScales.objects.none())
    form.fields['purchase_number'].queryset = purchase_order_models.PurchaseOrders.objects.none()
    form.fields['lot_no'].queryset = lot_number_models.LotNumbers.objects.none()

    if request.user.is_superuser or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.all()
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(team__id__in=list(teams))
        form.fields['style'].queryset = style_models.Styles.objects.filter(team__id__in=list(teams))
    
    if request.method == "POST":
        lot_no_id = request.POST.get("lot_no")
        style_id = request.POST.get("style")
        budget_id = request.POST.get("budget")
        purchase_number = request.POST.get("purchase_number")
        size_scale_queryset = size_scale_models.SizeScales.objects.filter(lot_number=lot_no_id)
        form = purchase_order_forms.LotDivisionForm(request.POST)
        formset = LotDivisionSizeScaleFormSet(request.POST, queryset=size_scale_queryset)

        if request.user.is_superuser or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.all()
            form.fields['purchase_number'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style__id=style_id)
            form.fields['lot_no'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number__id=purchase_number)
            if budget_id:
                obj_budget_list = budget_models.Budgets.objects.filter(budget_name__id=budget_id).values_list('style',flat=True)
                form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(obj_budget_list))
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            obj_budget_list = budget_models.Budgets.objects.filter(budget_name__id=budget_id).values_list('style',flat=True)
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(team__id__in=list(teams)) 
            form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(obj_budget_list))
            form.fields['purchase_number'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style__id=style_id)
            form.fields['lot_no'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number__id=purchase_number)
        
        if form.is_valid() and formset.is_valid():
            lot_no = form.cleaned_data.get('lot_no')
            purchase_number = form.cleaned_data.get('purchase_number')
            new_quantity = form.cleaned_data.get('quantity')
            new_lot_no = form.cleaned_data.get('lot_number')
            new_fri_date = form.cleaned_data.get('fri_date')
            new_shipment_date = form.cleaned_data.get('shipment_date')
            po_obj = purchase_number

            total_new_qty = sum(
                f.cleaned_data.get('new_quantity') or 0
                for f in formset if f.cleaned_data
            )

            validation_errors = False
            has_valid_size_scale = False

            if new_quantity >= lot_no.quantity:
                messages.error(request, "New quantity must be less than existing lot quantity.")
                validation_errors = True
            
            for temp in formset:
                if not temp.cleaned_data:
                    continue

                size_scale_obj = temp.instance
                new_qty = temp.cleaned_data.get('new_quantity') or 0
                has_valid_size_scale = True

                if new_qty > size_scale_obj.balance:
                    messages.error(request, "In size-scale, new quantity must be less than or equal to the balance.")
                    validation_errors = True
            
            if has_valid_size_scale and total_new_qty != new_quantity:
                messages.error(request, f"Total new size-scale quantity ({total_new_qty}) must be equal to the new inserted quantity ({new_quantity}).")
                validation_errors = True

            if not validation_errors:
                lot_no.quantity -= new_quantity
                
                new_lot = form.save(commit=False)
                new_lot.purchase_number = po_obj
                new_lot.lot_number = new_lot_no
                new_lot.fri_date = new_fri_date
                new_lot.shipment_date = new_shipment_date
                new_lot.quantity = new_quantity
                new_lot.value = new_quantity * po_obj.confirm_unit_price
                lot_no.value -= new_lot.value
                lot_no.save()
                new_lot.save()

                for temp in formset:
                    if not temp.cleaned_data:
                        continue
                    
                    new_qty = temp.cleaned_data.get('new_quantity')
                    if new_qty is None:
                        continue

                    size_scale_obj = temp.instance                  
                    original_qty = size_scale_obj.quantity
                    updated_quantity = original_qty - new_qty

                    if export_request_models.ExportSizewiseQuantity.objects.filter(size_scales=size_scale_obj).exists():
                        if new_qty <= size_scale_obj.balance:
                            size_scale_obj.quantity = updated_quantity
                            size_scale_obj.save()

                            size_scale_models.SizeScales.objects.create(
                                style_number=size_scale_obj.style_number,
                                purchase_order_number=size_scale_obj.purchase_order_number,
                                lot_number=new_lot,
                                color=size_scale_obj.color,
                                size=size_scale_obj.size,
                                quantity=new_qty,
                                unit_price=size_scale_obj.unit_price,
                                inseam=size_scale_obj.inseam
                            )
                    else:
                        if updated_quantity <= 0:
                            size_scale_obj.delete()
                        else:
                            size_scale_obj.quantity = updated_quantity
                            size_scale_obj.save()

                        size_scale_models.SizeScales.objects.create(
                            style_number=size_scale_obj.style_number,
                            purchase_order_number=size_scale_obj.purchase_order_number,
                            lot_number=new_lot,
                            color=size_scale_obj.color,
                            size=size_scale_obj.size,
                            quantity=new_qty,
                            unit_price=size_scale_obj.unit_price,
                            inseam=size_scale_obj.inseam
                        )

                messages.success(request, "Lot and Size Scales segregated successfully!")
                return redirect("merchant_purchase_order_index")
            else:
                messages.warning(request, "Please fix the above errors before saving.")


    context = {
        'form': form
    }
    return render(request, 'merchant_app/purchase_orders/lot_division_create.html', context)
    
