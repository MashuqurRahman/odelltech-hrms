from ..models import loading_plans_models, user_management_models, line_list_models, ie_organization_models
from ..forms import loading_plans_forms
from django.http import HttpResponseRedirect
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
from merchant_app.models import budget_models
from django.db.models import Sum
from django.template.loader import render_to_string
from django.utils import timezone
from merchant_app.models import finance_companies_models
from mother_organization_app.models import branch_models

@login_required
def loading_plans_index(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'central_user':
        plan_lists = loading_plans_models.LoadingPlans.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(plan_lists, 100)
        try:
            plan_lists = paginator.page('page')
        except PageNotAnInteger:
            plan_lists = paginator.page(1)
        except EmptyPage:
            plan_lists = paginator.page(paginator.num_pages)
        
        context = {'plan_lists': plan_lists}
        return render(request, 'ie_app/loading_plans/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def loading_plans_create_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type =='central_user':
        if request.method == 'POST':
            plan_form = loading_plans_forms.BranchUserLoadingPlansForms(request.POST)
            po_form = loading_plans_forms.BranchUserPlannedPOsForms(request.POST)

            if plan_form.is_valid() and po_form.is_valid():
                plans = plan_form.save()
                pos = po_form.save(False)

                pos.loading_plans = plans
                pos.save()

                messages.success(request, "Plans are created!")
                return redirect('loading_plans_index')
            else:
                print("Invalid form")
                print(plan_form.errors)

        else:
            plan_form = loading_plans_forms.BranchUserLoadingPlansForms()
            po_form = loading_plans_forms.BranchUserPlannedPOsForms()
        args = {}
        args['plan_form'] = plan_form
        args['po_form'] = po_form
        
        return render(request, 'ie_app/loading_plans/create.html', args)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def loading_plan_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        return render(request, 'permission_app/permission_denied/account_index.html')

    if user_obj.user_type == 'central_user':
        try:
            group_obj = loading_plans_models.LoadingPlans.objects.get(id=pk)
        except loading_plans_models.LoadingPlans.DoesNotExist:
            messages.error(request, "The specified plan does not exist.")
            return redirect('loading_plans_index')

        po_instance = group_obj.pos_loading_plans.first() if group_obj.pos_loading_plans.exists() else None

        if request.method == 'POST':
            plan_form = loading_plans_forms.BranchUserLoadingPlansForms(request.POST, instance=group_obj)
            po_form = loading_plans_forms.BranchUserPlannedPOsForms(request.POST, instance=po_instance)

            if plan_form.is_valid() and po_form.is_valid():
                plans = plan_form.save()
                pos = po_form.save(commit=False)
                pos.loading_plans = plans
                pos.save()

                messages.success(request, "Plans updated successfully!")
                return redirect('loading_plans_index')
            else:
                print("Invalid form")
                print(plan_form.errors)
                print(po_form.errors)
        else:
            plan_form = loading_plans_forms.BranchUserLoadingPlansForms(instance=group_obj)
            po_form = loading_plans_forms.BranchUserPlannedPOsForms(instance=po_instance)

        context = {
            'plan_form': plan_form,
            'po_form': po_form
        }

        return render(request, 'ie_app/loading_plans/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def loading_plan_delete(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user = request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'central_user':
        try:
            selected_plan = get_object_or_404(loading_plans_models.LoadingPlans, id = pk)
            selected_plan.delete()
            messages.success(request, "Plan is deleted !!!")
            return redirect('loading_plans_index')
        except Exception as e:
            messages.error(request, "Delete is not possible.")
            return redirect('loading_plans_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


def showSingleDetailsLoadingPlan(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'central_user':
        try:
            group_obj = loading_plans_models.LoadingPlans.objects.get(id=pk)
        except loading_plans_models.LoadingPlans.DoesNotExist:
            messages.error(request, "The specified plan does not exist.")
            return redirect('loading_plans_index')
        
        current_date = timezone.now().date()
        loading_plan_lists = []

        selected_month = current_date.month
        selected_year = current_date.year

        form = loading_plans_forms.YearMontWiseForm()
        if request.method == "POST":
            form = loading_plans_forms.YearMontWiseForm(request.POST)
            if form.is_valid():
                selected_month = form.cleaned_data['month']
                selected_year = form.cleaned_data['year']

        branch_lines = line_list_models.Line.objects.filter(branch__id=group_obj.id)

        for line in branch_lines:
            factory_wise_plans = loading_plans_models.LoadingPlans.objects.filter(
                line_no__name=line,
                input_date__month=selected_month, 
                input_date__year=selected_year,
                pcd__month=selected_month,
                pcd__year=selected_year
            )

            total_planned_quantity = factory_wise_plans.aggregate(Sum('planned_qty'))['planned_qty__sum'] or 0
            loading_plan_lists.append({
                'line':line,
                'plan':factory_wise_plans,
                'total_planned_quantity':total_planned_quantity
            }) 
            
        context = {
            'form':form,
            'plan_list':group_obj,
            'loading_plan_lists':loading_plan_lists
        }

        return render(request, 'ie_app/loading_plans/single_details.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    

@login_required
def loading_plan_search(request):
    search_id = request.GET.get('plan_list')
    if search_id == None:
        messages.warning(request, "Please enter related value to search")
        return redirect('loading_plans_index')
    else:
        plan_lists = branch_models.Branches.objects.filter(name_en__icontains=search_id)
        context = {'plan_lists':plan_lists}
    return render(request, 'ie_app/loading_plans/search.html', context)


def load_style(request):
    budget_id = request.GET.get('budget_id')
    styles = budget_models.Budgets.objects.filter(budget_name_id=budget_id)

    context={'styles':styles}
    return render(request, 'ie_app/loading_plans/loading_style.html', context)

def load_po(request):
    style_id = request.GET.get('style_id')
    budget_style = budget_models.Budgets.objects.get(id = style_id)
    pos = budget_models.BudgetPOS.objects.filter(purchase_order__style__id=budget_style.style.id)

    context={'pos':pos}
    return render(request, 'ie_app/loading_plans/loading_pos.html',context)




