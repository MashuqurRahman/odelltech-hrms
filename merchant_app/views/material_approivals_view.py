from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from merchant_app.models import material_approvals_models, purchase_order_models, fabric_models, lot_number_models, accessory_models
from merchant_app.forms import material_approval_forms
from django.contrib import messages

@login_required

def order_checklist_index_view(request):
    style_form = material_approval_forms.StyleFilterForm()
    if request.method == "POST":
        style_form = material_approval_forms.StyleFilterForm(request.POST)
        if style_form.is_valid():
            style = style_form.cleaned_data['style']
            fabric_material_approvals = material_approvals_models.FabricOrderCheckLists.objects.filter(item__style = style).order_by('item__id')

    else:       
        fabric_material_approvals = material_approvals_models.FabricOrderCheckLists.objects.all().order_by('item__id')

    context = {
        'fabric_material_approvals' : fabric_material_approvals,
        'style_form':style_form
    }

    return render(request, 'merchant_app/order_checklist/index.html', context)

@login_required

def order_checklist_create_view(request):
    form = material_approval_forms.FabricMaterialApprovalForm()
    feed_back_form = material_approval_forms.FabricMaterialApprovalFormSet()

    if request.method == 'POST':
        form = material_approval_forms.FabricMaterialApprovalForm(request.POST)
        feed_back_form = material_approval_forms.FabricMaterialApprovalFormSet(request.POST)

        if form.is_valid() and feed_back_form.is_valid():
            style = form.cleaned_data['style']
            item_fabric = form.cleaned_data['item']
            purchase_order_list = list(purchase_order_models.PurchaseOrders.objects.filter(style=style).values_list('id', flat=True))

            if len(purchase_order_list) == 0:
                messages.warning(request, 'Fabric material approval creation is not possible because of no purchase order is given')
                return redirect('merchant_app_order_checklist_index')

            lot_shipment_list = list(lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=purchase_order_list).values_list('shipment_date', flat=True))

            for item in feed_back_form:
                material_approvals_models.FabricOrderCheckLists.objects.create(item = item_fabric, style = style, color= item.cleaned_data['color'], development_status = item.cleaned_data['development_status'], buyer_status = item.cleaned_data['buyer_status'], buyer_feedback = item.cleaned_data['buyer_feedback'], buyer_feedback_date = item.cleaned_data['buyer_feedback_date'], tentative_feedback_date = item.cleaned_data['tentative_feedback_date'], feedback_dead_line = min(lot_shipment_list))            
            
            messages.success(request, 'Fabric material approval data is inserted!!!')
            return redirect('merchant_app_order_checklist_index')
        else:
            messages.error(request, "Data is not saved.Error {} {}".format(form.errors,feed_back_form.errors))

    context = {
        'form' : form,
        'feed_back_form' : feed_back_form
    }

    return render(request, 'merchant_app/order_checklist/create.html', context)

@login_required

def ajax_fabric_item_load_view(request):
    style_id = request.GET.get('style')
    fabric_materials = fabric_models.FabricMaterials.objects.filter(style__id=style_id, fabric_order_check_lists_fabric_materials__isnull=True)

    context = {
        'fabric_materials' : fabric_materials
    }

    return render(request, 'merchant_app/order_checklist/fabric_item_load.html', context)    

@login_required

def order_checklist_delete_view(request,id):
    selected_item = material_approvals_models.FabricOrderCheckLists.objects.get(id=id)

    try:
        selected_item.delete()
        messages.success(request, 'Fabric material approval data is deleted!!!')

    except:
        messages.warning(request, 'Fabric material approval data can not be deleted!!!')

    return redirect('merchant_app_order_checklist_index')

@login_required

def order_checklist_edit_view(request, id):
    selected_item = material_approvals_models.FabricOrderCheckLists.objects.get(id=id)
    form = material_approval_forms.FabricMaterialApprovalMultipleForm(instance=selected_item)

    if request.method == 'POST':        
        form = material_approval_forms.FabricMaterialApprovalMultipleForm(request.POST, instance=selected_item)

        if form.is_valid():
            form.save()
            messages.success(request, 'Fabric material approval data is updated!!!')
            return redirect('merchant_app_order_checklist_index')
        
    context = {
        'form' : form
    }

    return render(request, 'merchant_app/order_checklist/update.html', context)

@login_required

def order_checklist_addmore_view(request, id):
    selected_item = material_approvals_models.FabricOrderCheckLists.objects.get(id=id)
    feed_back_form = material_approval_forms.FabricMaterialApprovalFormSet()

    if request.method == 'POST':
        feed_back_form = material_approval_forms.FabricMaterialApprovalFormSet(request.POST)

        if feed_back_form.is_valid():

            for item in feed_back_form:
                material_approvals_models.FabricOrderCheckLists.objects.create(item = selected_item.item, style = selected_item.style, color= item.cleaned_data['color'], development_status = item.cleaned_data['development_status'], buyer_status = item.cleaned_data['buyer_status'], buyer_feedback = item.cleaned_data['buyer_feedback'], buyer_feedback_date = item.cleaned_data['buyer_feedback_date'], tentative_feedback_date = item.cleaned_data['tentative_feedback_date'], feedback_dead_line = selected_item.feedback_dead_line)            
            
            messages.success(request, 'Fabric material approval data is added more!!!')
            return redirect('merchant_app_order_checklist_index')

    context = {
        'feed_back_form' : feed_back_form
    }

    return render(request, 'merchant_app/order_checklist/add_more.html', context)

@login_required

def order_checklist_accessory_index_view(request):    
    accessory_material_approvals = material_approvals_models.AccessoryOrderCheckLists.objects.all().order_by('item__id')

    context = {
        'accessory_material_approvals' : accessory_material_approvals
    }

    return render(request, 'merchant_app/order_checklist/accessory/index.html', context)

@login_required

def order_checklist_accessory_create_view(request):
    form = material_approval_forms.AccessoryMaterialApprovalForm()
    feed_back_form = material_approval_forms.AccessoryMaterialApprovalFormSet()

    if request.method == 'POST':
        form = material_approval_forms.AccessoryMaterialApprovalForm(request.POST)
        feed_back_form = material_approval_forms.AccessoryMaterialApprovalFormSet(request.POST)

        if form.is_valid() and feed_back_form.is_valid():
            style = form.cleaned_data['style']
            item_accessory = form.cleaned_data['item']
            purchase_order_list = list(purchase_order_models.PurchaseOrders.objects.filter(style=style).values_list('id', flat=True))

            if len(purchase_order_list) == 0:
                messages.warning(request, 'Fabric material approval creation is not possible because of no purchase order is given')
                return redirect('merchant_app_order_checklist_accessory_index')

            lot_shipment_list = list(lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=purchase_order_list).values_list('shipment_date', flat=True))

            for item in feed_back_form:
                material_approvals_models.AccessoryOrderCheckLists.objects.create(item = item_accessory, style = style, color= item.cleaned_data['color'], development_status = item.cleaned_data['development_status'], buyer_status = item.cleaned_data['buyer_status'], buyer_feedback = item.cleaned_data['buyer_feedback'], buyer_feedback_date = item.cleaned_data['buyer_feedback_date'], tentative_feedback_date = item.cleaned_data['tentative_feedback_date'], feedback_dead_line = min(lot_shipment_list))            
            
            messages.success(request, 'Accessory material approval data is inserted!!!')
            return redirect('merchant_app_order_checklist_accessory_index')

    context = {
        'form' : form,
        'feed_back_form' : feed_back_form
    }

    return render(request, 'merchant_app/order_checklist/accessory/create.html', context)

@login_required

def ajax_accessory_item_load_view(request):
    style_id = request.GET.get('style')
    accessory_materials = accessory_models.AccesoriesMaterials.objects.filter(style__id=style_id, accessory_order_check_lists_accessory_materials__isnull=True)

    context = {
        'accessory_materials' : accessory_materials
    }

    return render(request, 'merchant_app/order_checklist/accessory/accessory_item_load.html', context)

@login_required

def order_checklist_accessory_delete_view(request,id):
    selected_item = material_approvals_models.AccessoryOrderCheckLists.objects.get(id=id)

    try:
        selected_item.delete()
        messages.success(request, 'Accessory material approval data is deleted!!!')

    except:
        messages.warning(request, 'Accessory material approval data can not be deleted!!!')

    return redirect('merchant_app_order_checklist_accessory_index')

@login_required

def order_checklist_accessory_edit_view(request, id):
    selected_item = material_approvals_models.AccessoryOrderCheckLists.objects.get(id=id)
    form = material_approval_forms.AccessoryMaterialApprovalMultipleForm(instance=selected_item)

    if request.method == 'POST':        
        form = material_approval_forms.AccessoryMaterialApprovalMultipleForm(request.POST, instance=selected_item)

        if form.is_valid():
            form.save()
            messages.success(request, 'Accessory material approval data is updated!!!')
            return redirect('merchant_app_order_checklist_accessory_index')
        
    context = {
        'form' : form
    }

    return render(request, 'merchant_app/order_checklist/accessory/update.html', context)

@login_required

def order_checklist_accessory_addmore_view(request, id):
    selected_item = material_approvals_models.AccessoryOrderCheckLists.objects.get(id=id)
    feed_back_form = material_approval_forms.AccessoryMaterialApprovalFormSet()

    if request.method == 'POST':
        feed_back_form = material_approval_forms.AccessoryMaterialApprovalFormSet(request.POST)

        if feed_back_form.is_valid():

            for item in feed_back_form:
                material_approvals_models.AccessoryOrderCheckLists.objects.create(item = selected_item.item, style = selected_item.style, color= item.cleaned_data['color'], development_status = item.cleaned_data['development_status'], buyer_status = item.cleaned_data['buyer_status'], buyer_feedback = item.cleaned_data['buyer_feedback'], buyer_feedback_date = item.cleaned_data['buyer_feedback_date'], tentative_feedback_date = item.cleaned_data['tentative_feedback_date'], feedback_dead_line = selected_item.feedback_dead_line)            
            
            messages.success(request, 'Accessory material approval data is added more!!!')
            return redirect('merchant_app_order_checklist_accessory_index')

    context = {
        'feed_back_form' : feed_back_form
    }

    return render(request, 'merchant_app/order_checklist/accessory/add_more.html', context)