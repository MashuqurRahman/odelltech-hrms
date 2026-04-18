from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.contrib import messages

from ..models import production_request_models
from ..forms import production_request_forms
from ie_app.views import global_functions
from merchant_app.views import global_function
from merchant_app.models import budget_models, purchase_order_models, lot_number_models, procurement_models, merchant_team_user_models, fabric_models

@login_required
def production_request_index_view(request):
    if request.user.is_superuser == True or request.user.marchant_special_users == True:
        obj_list = production_request_models.ProductionRequests.objects.all().order_by('-id')
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        obj_list = production_request_models.ProductionRequests.objects.all().order_by('-id')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        obj_list = production_request_models.ProductionRequests.objects.all().order_by('-id')
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True) 
        obj_list = production_request_models.ProductionRequests.objects.filter(budget__team__id__in=list(teams)).order_by('-id')
    
    page = request.GET.get('page', 1)
    paginator = Paginator(obj_list, 30)
    try:
        obj_list = paginator.page(page)
    except PageNotAnInteger:
        obj_list = paginator.page(1)
    except EmptyPage:
        obj_list = paginator.page(paginator.num_pages)

    # style_obj = obj_list.style.style
    # print("style_obj", style_obj)
    # total_quantity = lot_number_models.LotNumbers.objects.filter(purchase_number__style=obj_list.style.style_id).aggregate(total_qty=Sum('quantity'))['total_qty'] or 0
    
    context = {
        'obj_list': obj_list,
    }
    return render(request, 'merchant_app/production_request/index.html', context)

@login_required
def production_request_create_view(request):
    if request.method == "POST":
        budget_id = request.POST.get('budget')
        style_id = request.POST.get('style')
        pos_ids = request.POST.getlist('pos')
        form = production_request_forms.ProductionRequestsForm(request.POST, user=request.user)
        if request.user.is_superuser or request.user.marchant_special_users == True:
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved")
        elif request.user.marchant_user_type == 'merchant_mother_admin':
            form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(team__mother_organization__id = request.user.mother_organization.id, management_budget_submit_status="Approved").order_by('-id')
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(team__sister_organization__id = request.user.sister_organization.id, management_budget_submit_status="Approved").order_by('-id')
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(team__id__in=list(teams), management_budget_submit_status="Approved").order_by('-id')
        
        if budget_id:
            form.fields['style'].queryset = budget_models.Budgets.objects.filter(budget_name_id=budget_id)
        if style_id:
            budget = get_object_or_404(budget_models.Budgets, id=style_id)
            form.fields['pos'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style=budget.style)
        if pos_ids:
            form.fields['lots'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number_id__in=pos_ids, production_request_lot_no__isnull=True)
 

        if form.is_valid():
            lots = form.cleaned_data['lots']
            try:
                instance = form.save()
                for lot in lots:
                    production_request_models.ProductionRequestLots.objects.create(
                        lot_number=lot,
                        production_request=instance
                    )
                messages.success(request, "Production Request Created Successfully!!!")
                return redirect("production_request_index")
            except Exception as e:
                global_functions.add_validation_errors_to_form(form, e)
    else:
        form = production_request_forms.ProductionRequestsForm(user=request.user)
        if request.user.is_superuser or request.user.marchant_special_users == True:
            form.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved")
        elif request.user.marchant_user_type == 'merchant_mother_admin':
            form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(team__mother_organization__id = request.user.mother_organization.id, management_budget_submit_status="Approved").order_by('-id')
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(team__sister_organization__id = request.user.sister_organization.id, management_budget_submit_status="Approved").order_by('-id')
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(team__id__in=list(teams), management_budget_submit_status="Approved").order_by('-id')

        form.fields['style'].queryset = budget_models.Budgets.objects.none()
        form.fields['pos'].queryset = purchase_order_models.PurchaseOrders.objects.none()
        form.fields['lots'].queryset = lot_number_models.LotNumbers.objects.none()
    context = {
        'form': form
    }
    return render(request, 'merchant_app/production_request/create.html', context)

@login_required
def production_request_update_view(request, pk):
    get_obj = production_request_models.ProductionRequests.objects.get(id=pk)
    form = production_request_forms.ProductionRequestsUpdateForm(instance=get_obj, user=request.user)
    form.fields['style'].queryset = budget_models.Budgets.objects.filter(budget_name=get_obj.budget)
    if request.method == "POST":
        form = production_request_forms.ProductionRequestsUpdateForm(request.POST, user=request.user, instance=get_obj)
        form.fields['style'].queryset = budget_models.Budgets.objects.filter(budget_name=get_obj.budget)
        if form.is_valid():
            try:
                instance = form.save(commit=False)
                instance.budget = get_obj.budget
                instance.style = get_obj.style
                instance.save()
                messages.success(request, "Production Request Updated Successfully!!!")
                return redirect("production_request_index")
            except Exception as e:
                global_functions.add_validation_errors_to_form(form, e)
    context = {
        'form': form
    }
    return render(request, 'merchant_app/production_request/update.html', context)

@login_required
def production_request_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(production_request_models.ProductionRequests, id=pk)
        get_obj.delete()
        messages.success(request, "Production Request Deleted Successfully!!!")
        return redirect("production_request_index")
    except:
        messages.error(request, "Delete is not possible.")
        return redirect("production_request_index")
    
@login_required
def production_request_details_view(request, pk):
    get_obj = production_request_models.ProductionRequests.objects.get(id=pk)
    lot_obj = production_request_models.ProductionRequestLots.objects.filter(production_request=get_obj.id).select_related('lot_number').order_by('-id')
    lot_ids = lot_obj.values_list('lot_number__id', flat=True)
    style_obj = get_obj.style.style

    cost_summary = global_function.costing_summary_calculation(style_obj.id)
    if style_obj.mode_of_price=='FOB':
        total_cost = cost_summary['fob']
    
    ttl_value = lot_number_models.LotNumbers.objects.filter(id__in=lot_ids).aggregate(total_value=Sum('quantity'))['total_value'] or 0
    total_quantity = lot_number_models.LotNumbers.objects.filter(purchase_number__style=style_obj).aggregate(total_qty=Sum('quantity'))['total_qty'] or 0
    total_value = total_cost * ttl_value
    
    fabric_compositions = fabric_models.FabricMaterials.objects.filter(style=style_obj).select_related('fabric').values_list('fabric__composition', flat=True)
    fabrication = ','.join(filter(None, fabric_compositions))

    if request.method == 'POST':
        new_status = request.POST.get('submit_status')
        if new_status:
            get_obj.submit_status = new_status
            get_obj.save()
            messages.success(request, "FNB Submission status updated.")
    submission_choices = production_request_models.ProductionRequests._meta.get_field('submit_status').choices
    context = {
        'get_obj': get_obj,
        'lot_obj': lot_obj,
        'fob': round(total_cost, 4),
        'fabrication': fabrication,
        'ttl_value': ttl_value,
        'total_value': round(total_value, 4),
        'gmt': total_quantity,
        'submission_choices': submission_choices
    }
    return render(request, 'merchant_app/production_request/details.html', context)

@login_required
def production_request_add_lot_number_view(request, pk):
    get_obj = production_request_models.ProductionRequests.objects.get(id=pk)
    all_pos = purchase_order_models.PurchaseOrders.objects.filter(style=get_obj.style.style)
    valid_pos = []
    for po in all_pos:
        lots = lot_number_models.LotNumbers.objects.filter(purchase_number=po)
        lot_ids = lots.values_list('id', flat=True)
        used_lot_ids = production_request_models.ProductionRequestLots.objects.filter(lot_number__in=lot_ids).values_list('lot_number', flat=True).distinct()
        if set(lot_ids) - set(used_lot_ids):
            valid_pos.append(po)

    if request.method == "POST":
        form = production_request_forms.ProductionRequestLotNumberForm(request.POST)
        form.fields['pos'].queryset = purchase_order_models.PurchaseOrders.objects.filter(id__in=[po.id for po in valid_pos])
        form.fields['lots'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number__style=get_obj.style.style, production_request_lot_no__isnull=True)
        if form.is_valid():
            lots = form.cleaned_data['lots']
            for lot in lots:
                production_request_models.ProductionRequestLots.objects.create(
                    production_request=get_obj,
                    lot_number=lot
                )
            messages.success(request, "Lot Number Added Successfully!!!")
            return redirect("production_request_details", get_obj.id)
        else:
            print(form.errors)
    else:
        form = production_request_forms.ProductionRequestLotNumberForm()
        form.fields['pos'].queryset = purchase_order_models.PurchaseOrders.objects.filter(id__in=[po.id for po in valid_pos])
        form.fields['lots'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number__style=get_obj.style.style, production_request_lot_no__isnull=True)
    context = {
        'form': form
    }
    return render(request, 'merchant_app/production_request/add_lot.html', context)

@login_required
def production_request_delete_lot_number_view(request, pk):
    get_obj = get_object_or_404(production_request_models.ProductionRequestLots, id=pk)
    get_obj.delete()
    messages.success(request, "Lot Number Deleted Successfully!!!")
    return redirect("production_request_details", get_obj.production_request.id)

@login_required
def production_request_search_view(request):
    search_id = request.GET.get('search_id')
    print(search_id)
    if search_id == 'Submitted':
        search_id = 'submitted'
    elif search_id == 'Not Submitted':
        search_id = 'not_submitted'
    obj_list = (
        production_request_models.ProductionRequests.objects.filter(style__style__style_number__icontains=search_id)|
        production_request_models.ProductionRequests.objects.filter(submit_status__icontains=search_id)|
        production_request_models.ProductionRequests.objects.filter(budget__buyer_name__icontains=search_id)
    )
    return render(request, 'merchant_app/production_request/search.html', {'obj_list': obj_list})