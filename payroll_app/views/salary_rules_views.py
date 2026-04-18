from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Page, PageNotAnInteger, EmptyPage, Paginator

from ..models import salary_rules_models
from ..forms import salary_rules_forms

@login_required
def salary_rules_index_view(request):
    if request.user.is_superuser:
        object_list = salary_rules_models.SalaryRules.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(object_list, 30)
        try:
            object_list = paginator.page(page)
        except PageNotAnInteger:
            object_list = paginator.page(1)
        except EmptyPage:
            object_list = paginator.page(paginator.num_pages)
        
        context = {
            'obj_list': object_list
        }
        return render(request, 'payroll/salary_rules/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def salary_rules_create_view(request):
    if request.user.is_superuser:
        if request.method == "POST":
            form = salary_rules_forms.SalaryRulesForms(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Salary Rules Created Successfully!!!")
                return redirect('salary_rules_index')
            else:
                messages.error(request, "Invalid Form")
        else:
            form = salary_rules_forms.SalaryRulesForms()
        
        context = {
            'form': form
        }
        return render(request, 'payroll/salary_rules/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def salary_rules_update_view(request, pk):
    if request.user.is_superuser:
        get_instance = salary_rules_models.SalaryRules.objects.get(id=pk)
        form = salary_rules_forms.SalaryRulesForms(instance = get_instance)
        if request.method == "POST":
            form = salary_rules_forms.SalaryRulesForms(request.POST, instance = get_instance)
            if form.is_valid():
                form.save()
                messages.success(request, "Salary Rules Updated Successfully!!!")
                return redirect('salary_rules_index')
            else:
                messages.error(request, "Invalid Form")
        context = {
            'form': form
        }
        return render(request, 'payroll/salary_rules/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def salary_rules_delete_view(request, pk):
    try:
        if request.user.is_superuser:
            get_object = get_object_or_404(salary_rules_models.SalaryRules, id=pk)
            get_object.delete()
            messages.success(request, "Salary Rules Deleted Successfully!!!")
            return redirect("salary_rules_index")
        else:
            messages.success(request, "Delete is not possible!")
            return redirect("salary_rules_index")
    except:
        messages.success(request, "Delete is not possible!")
        return redirect("salary_rules_index")