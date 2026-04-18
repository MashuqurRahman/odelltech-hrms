from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, get_object_or_404
from django.core.paginator import Paginator, Page, PageNotAnInteger, EmptyPage
from django.contrib import messages
from odelltech_app.models import accounts_models
from registration_app.models import user_models
from odelltech_app.forms import accounts_forms
from permission_app.views.permission_function import has_permissions

@login_required
def budgets_index_view(request):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    obj_list = accounts_models.Budgets.objects.all().order_by('-id')
    page = request.GET.get('page')
    paginator = Paginator(obj_list, 20)

    try:
        obj_list = paginator.page(page)
    except PageNotAnInteger:
        obj_list = paginator.page(1)
    except EmptyPage:
        obj_list = paginator.page(paginator.num_pages)

    context = {
        'obj_list': obj_list
    }
    return render(request, 'odelltech_app/budgets/index.html', context)


@login_required
def budgets_create_view(request):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.method == "POST":
        form = accounts_forms.BudgetsForm(request.POST)
        if form.is_valid():
            form = form.save(commit=False)
            form.created_by = request.user
            form.save()
            messages.success(request, "Budget Created Successfully!!!")
            return redirect('budget_index')
        else:
            messages.error(request, "Invalid form")
    else:
        form = accounts_forms.BudgetsForm()
    context = {
        'form': form
    }
    return render(request, 'odelltech_app/budgets/create.html', context) 

@login_required
def budgets_update_view(request, pk):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    get_obj = accounts_models.Budgets.objects.get(id=pk)
    if request.method == "POST":
        form = accounts_forms.BudgetsForm(request.POST, instance=get_obj)
        if form.is_valid():
            form = form.save(commit=False)
            form.updated_by = request.user
            form.save()
            messages.success(request, "Budget Updated Successfully!!!")
            return redirect('budget_index')
        else:
            messages.error(request, "Invalid form")
    else:
        form = accounts_forms.BudgetsForm(instance=get_obj)
    context = {
        'form': form
    }
    return render(request, 'odelltech_app/budgets/update.html', context)

@login_required()
def budgets_delete_view(request, pk):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    try:
        get_obj = get_object_or_404(accounts_models.Budgets, id=pk)
        get_obj.delete()
        messages.success(request, "Budget Deleted Successfully!!!")
        return redirect('budget_index')
    except:
        messages.error(request, "Delete is not possible")
        return redirect('budget_index')

@login_required
def budgets_search_view(request):
    search_words = request.GET.get('search_id')
    obj_list = (
        accounts_models.Budgets.objects.filter(name__icontains=search_words)|
        accounts_models.Budgets.objects.filter(year__icontains=search_words)|
        accounts_models.Budgets.objects.filter(created_by__username__icontains=search_words)
    )
    context = {
        'obj_list': obj_list
    }
    return render(request, 'odelltech_app/budgets/search.html', context)


# EARNINGS START

@login_required
def earnings_index_view(request):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    obj_list = accounts_models.Earnings.objects.all().order_by('-id')
    page = request.GET.get('page')
    paginator = Paginator(obj_list, 20)

    try:
        obj_list = paginator.page(page)
    except PageNotAnInteger:
        obj_list = paginator.page(1)
    except EmptyPage:
        obj_list = paginator.page(paginator.num_pages)

    context = {
        'obj_list': obj_list
    }
    return render(request, 'odelltech_app/earnings/index.html', context)

@login_required
def earnings_create_view(request):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.method == "POST":
        form = accounts_forms.EarningsForm(request.POST, request.FILES)
        if form.is_valid():
            form = form.save(commit=False)
            form.created_by = request.user
            form.save()
            messages.success(request, "Earning Created Successfully!!!")
            return redirect('earning_index')
        else:
            messages.error(request, "Invalid form")
    else:
        form = accounts_forms.EarningsForm()
    context = {
        'form': form
    }
    return render(request, 'odelltech_app/earnings/create.html', context) 


@login_required
def earnings_update_view(request, pk):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    get_obj = accounts_models.Earnings.objects.get(id=pk)
    if request.method == "POST":
        form = accounts_forms.EarningsForm(request.POST, request.FILES, instance=get_obj)
        if form.is_valid():
            form = form.save(commit=False)
            form.updated_by = request.user
            form.save()
            messages.success(request, "Earning Updated Successfully!!!")
            return redirect('earning_index')
        else:
            messages.error(request, "Invalid form")
    else:
        form = accounts_forms.EarningsForm(instance=get_obj)
    context = {
        'form': form
    }
    return render(request, 'odelltech_app/earnings/update.html', context)

@login_required
def earning_delete_view(request, pk):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    try:
        get_obj = get_object_or_404(accounts_models.Earnings, id=pk)
        get_obj.delete()
        messages.success(request, "Earning Deleted Successfully!!!")
        return redirect('earning_index')
    except:
        messages.error(request, "Delete is not possible")
        return redirect('earning_index')

@login_required
def earnings_search_view(request):
    search_words = request.GET.get('search_id')
    obj_list = (
        accounts_models.Earnings.objects.filter(budgets__name__icontains=search_words)|
        accounts_models.Earnings.objects.filter(client__icontains=search_words)|
        accounts_models.Earnings.objects.filter(amount__icontains=search_words)|
        accounts_models.Earnings.objects.filter(invoice_no__icontains=search_words)|
        accounts_models.Earnings.objects.filter(created_by__username__icontains=search_words)|
        accounts_models.Earnings.objects.filter(year__icontains=search_words)|
        accounts_models.Earnings.objects.filter(description__icontains=search_words)
    )
    context = {
        'obj_list': obj_list
    }
    return render(request, 'odelltech_app/earnings/search.html', context)


# EXPENSE BUDGET START

@login_required
def expense_budget_index(request):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    obj_list = accounts_models.ExpenseBudget.objects.all().order_by('-id')
    page = request.GET.get('page')
    paginator = Paginator(obj_list, 20)

    try:
        obj_list = paginator.page(page)
    except PageNotAnInteger:
        obj_list = paginator.page(1)
    except EmptyPage:
        obj_list = paginator.page(paginator.num_pages)

    context = {
        'obj_list': obj_list
    }
    return render(request, 'odelltech_app/expense_budget/index.html', context)

@login_required
def expense_budget_create(request):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.method == "POST":
        form = accounts_forms.ExpenseBudgetForm(request.POST)
        form.fields['responsible_person'].queryset = user_models.Users.objects.filter(odelltech_user=True)
        if form.is_valid():
            form = form.save(commit=False)
            form.created_by = request.user
            form.save()
            messages.success(request, "Expense Budget Created Successfully!!!")
            return redirect('expense_budget_index')
        else:
            messages.error(request, "Invalid form")
    else:
        form = accounts_forms.ExpenseBudgetForm()
        form.fields['responsible_person'].queryset = user_models.Users.objects.filter(odelltech_user=True)
    context = {
        'form': form
    }
    return render(request, 'odelltech_app/expense_budget/create.html', context)

@login_required
def expense_budget_update(request, pk):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    get_obj = accounts_models.ExpenseBudget.objects.get(id=pk)
    if request.method == "POST":
        form = accounts_forms.ExpenseBudgetForm(request.POST, instance=get_obj)
        form.fields['responsible_person'].queryset = user_models.Users.objects.filter(odelltech_user=True)
        if form.is_valid():
            form = form.save(commit=False)
            form.updated_by = request.user
            form.save()
            messages.success(request, "Expense Budget Updated Successfully!!!")
            return redirect('expense_budget_index')
        else:
            messages.error(request, "Invalid form")
    else:
        form = accounts_forms.ExpenseBudgetForm(instance=get_obj)
        form.fields['responsible_person'].queryset = user_models.Users.objects.filter(odelltech_user=True)
    context = {
        'form': form
    }
    return render(request, 'odelltech_app/expense_budget/update.html', context)

@login_required
def expense_budget_delete(request, pk):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    try:
        get_obj = get_object_or_404(accounts_models.ExpenseBudget, id=pk)
        get_obj.delete()
        messages.success(request, "Expense Budget Deleted Successfully!!!")
        return redirect('expense_budget_index')
    except:
        messages.error(request, "Delete is not possible")
        return redirect('expense_budget_index')

@login_required
def expense_budget_search(request):
    search_words = request.GET.get('search_id')
    obj_list = (
        accounts_models.ExpenseBudget.objects.filter(budgets__name__icontains=search_words)|
        accounts_models.ExpenseBudget.objects.filter(amount__icontains=search_words)|
        accounts_models.ExpenseBudget.objects.filter(created_by__username__icontains=search_words)|
        accounts_models.ExpenseBudget.objects.filter(responsible_person__username__icontains=search_words)|
        accounts_models.ExpenseBudget.objects.filter(year__icontains=search_words)|
        accounts_models.ExpenseBudget.objects.filter(description__icontains=search_words)
    )
    context = {
        'obj_list': obj_list
    }
    return render(request, 'odelltech_app/expense_budget/search.html', context)


# EXPENSE START

@login_required
def expense_index_view(request):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    obj_list = accounts_models.Expense.objects.all().order_by('-id')
    page = request.GET.get('page')
    paginator = Paginator(obj_list, 20)

    try:
        obj_list = paginator.page(page)
    except PageNotAnInteger:
        obj_list = paginator.page(1)
    except EmptyPage:
        obj_list = paginator.page(paginator.num_pages)

    context = {
        'obj_list': obj_list
    }
    return render(request, 'odelltech_app/expense/index.html', context)

@login_required
def expense_create_view(request):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.method == "POST":
        form = accounts_forms.ExpenseForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Expense Created Successfully!!!")
            return redirect('expense_index')
        else:
            messages.error(request, "Invalid form")
    else:
        form = accounts_forms.ExpenseForm()
    context = {
        'form': form
    }
    return render(request, 'odelltech_app/expense/create.html', context)

@login_required
def expense_update_view(request, pk):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    get_obj = accounts_models.Expense.objects.get(id=pk)
    if request.method == "POST":
        form = accounts_forms.ExpenseUpdateForm(request.POST, request.FILES, instance=get_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Expense Updated Successfully!!!")
            return redirect('expense_index')
        else:
            messages.error(request, "Invalid form")
    else:
        form = accounts_forms.ExpenseUpdateForm(instance=get_obj)
    context = {
        'form': form
    }
    return render(request, 'odelltech_app/expense/update.html', context)

@login_required
def expense_delete_view(request, pk):
    user_permission_list = has_permissions(request)
    has_access = (
        request.user.is_superuser or (request.user.user_type in ['Branch', 'Regular'] and 'department_add' in user_permission_list)
    )

    if not has_access:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    try:
        get_obj = get_object_or_404(accounts_models.Expense, id=pk)
        get_obj.delete()
        messages.success(request, "Expense Deleted Successfully!!!")
        return redirect('expense_index')
    except:
        messages.error(request, "Delete is not possible")
        return redirect('expense_index')

@login_required
def expense_budget_search(request):
    search_words = request.GET.get('search_id')
    obj_list = (
        accounts_models.Expense.objects.filter(expense_budget__budgets__name__icontains=search_words)|
        accounts_models.Expense.objects.filter(amount__icontains=search_words)|
        accounts_models.Expense.objects.filter(description__icontains=search_words)
    )
    context = {
        'obj_list': obj_list
    }
    return render(request, 'odelltech_app/expense/search.html', context)