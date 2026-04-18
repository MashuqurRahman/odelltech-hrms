from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from f_nd_b_app.forms import budgets_forms
from f_nd_b_app.models import files_models
from merchant_app.models import budget_models
from merchant_app.models import budget_models
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from f_nd_b_app.views import global_functions
@login_required
def budgets_views(request):
  
    budgets = budget_models.BudgetNames.objects.filter(file_budget_merchant_app__isnull=True,management_budget_submit_status='Approved').order_by('-id')
    # budget_archive=budget_models.BudgetNames.objects.filter(file_budget_merchant_app__isnull=False,management_budget_submit_status='Approved').order_by('-id')
    budget_archive = files_models.FileBudgets.objects.all().order_by('-file_id','order_no','-id')
    page = request.GET.get('page', 1)
    paginator = Paginator(budget_archive, 100)
    try:
        budget_archive = paginator.page(page)
    except PageNotAnInteger:
        budget_archive = paginator.page(1)
    except EmptyPage:
        budget_archive = paginator.page(paginator.num_pages)       
    context = {
        'budgets': budgets,
        'budget_archive': budget_archive
    }
    return render(request, 'f_nd_b_app/budgets/budgets.html', context)
from django.shortcuts import render, get_object_or_404
from merchant_app.views import global_function as merchant_global_function
def budget_files_modal(request, budget_id, company_id):

    # 🔹 budget (optional validation)
    budget = get_object_or_404(budget_models.BudgetNames, id=budget_id)
    quotation_costing_summary = merchant_global_function.style_wise_quotation_costing_summary(budget_id)

    grand_quotation_summary = quotation_costing_summary['grand_summary']
    grand_total_budget_value = grand_quotation_summary['grand_total_quoted_value']
    files_obj = files_models.Files.objects.filter(beneficiary_company__id=company_id,is_active=True)
    files=[]
    for file in files_obj:
    
        file_value = file.value if file.value else 0
        summary_list, grand_totals = global_functions.calculate_order_summary(file)

        # total_replaced = file.replacement_details['total_replaced']
        # total_budget = file.total_budget_info_file['total_budget']
        
        total_budget = grand_totals['grand_total_sc_value']
        available_value=(file_value-total_budget)
        if grand_total_budget_value <= (file_value-total_budget):
            files.append({
                    'obj': file,
                    'available_value': available_value
                })
    context = {
        'files': files,
        'budget': budget,
        'grand_total_budget_value':grand_total_budget_value
    }

    return render(request, 'f_nd_b_app/budgets/budget_files_modal.html', context)

@login_required
def budget_search_views(request):
    search_input= request.GET.get('search_input')
   
    budgets = budget_models.BudgetNames.objects.filter(name__icontains=search_input, management_budget_submit_status='Approved').order_by('-id')
        
    context = {
        'budgets': budgets,
    }
    return render(request, 'f_nd_b_app/budgets/budgets_search.html', context)