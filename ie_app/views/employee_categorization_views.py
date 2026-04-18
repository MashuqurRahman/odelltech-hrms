from django.shortcuts import render, redirect
from ..forms import employee_categorization_forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required 
from hr_app.models import department_models,designation_models
from ..models import ie_organization_models,employee_categorization_models
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import ProtectedError
from django.db.models import Q
@login_required
def department_load(request):
    obj_id = request.GET.get('branch')
    branch=ie_organization_models.ProductionUnits.objects.get(id=obj_id)
    departments = department_models.Departments.all_objects.filter(branch__id=branch.branch.id).order_by('name_en')
    return render(request, 'hr_app/department/load_data/load_department.html', {'departments': departments})

def load_designation(request):
    print('request.GET',request.GET.get('departmentID'))
    department_id = request.GET.get('departmentID')
    designation_list = designation_models.Designations.objects.filter(department__id=department_id,employee_categorizations_designation__isnull=True).order_by('name_en')
    print('designation_list',designation_list)
    return render(request, 'hr_app/employee/designation_dropdown_list_options.html', {'designation_list': designation_list})

@login_required
def add_employee_categorization(request):
    if request.method == "POST":
        form = employee_categorization_forms.EmployeeCategorizationsForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Employee Categorization added successfully.')
            return redirect("employee_categorization_index")
        else:
            print(form.errors)
    else:
        form =  form = employee_categorization_forms.EmployeeCategorizationsForm()
    
    context = {
        'form': form
    }
    return render(request, 'ie_app/employee_categorization/create.html', context)


@login_required
def employee_categorization_index_view(request):
    emplyee_obj = employee_categorization_models.EmployeeCategorizations.objects.all().order_by('-id')
    page = request.GET.get('page', 1)
    paginator = Paginator(emplyee_obj, 20)
    try:
        emplyee_obj = paginator.page(page)
    except PageNotAnInteger:
        emplyee_obj = paginator.page(1)
    except EmptyPage:
        emplyee_obj = paginator.page(paginator.num_pages)
    
    context = {
        'emplyee_obj': emplyee_obj
    }
    return render(request, 'ie_app/employee_categorization/index.html', context)


@login_required
def employee_categorization_delete_view(request, pk):
    obj = get_object_or_404(employee_categorization_models.EmployeeCategorizations, pk=pk)
    try:
        obj.delete()
        messages.success(request, "Employee Categorization deleted successfully!")
    except ProtectedError:
        messages.error(request, "Cannot delete because it is protected or used elsewhere.")
    except Exception as e:
        messages.error(request, f"Delete failed: {str(e)}")
    return redirect("employee_categorization_index")


@login_required
def update_employee_categorization(request, pk):
    instance = get_object_or_404(employee_categorization_models.EmployeeCategorizations, pk=pk)
    if request.method == "POST":
        form = employee_categorization_forms.EmployeeCategorizationsUpdateForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Employee Categorization updated successfully.')
            return redirect("employee_categorization_index")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = employee_categorization_forms.EmployeeCategorizationsUpdateForm(instance=instance)
    
    return render(request, 'ie_app/employee_categorization/update.html', {'form': form})


@login_required
def employee_categorization_search_view(request):
    search_word = request.GET.get('search')
    if search_word:
        categorization_obj = employee_categorization_models.EmployeeCategorizations.objects.filter(
        working_type__icontains=search_word)|employee_categorization_models.EmployeeCategorizations.objects.filter(productivity__icontains=search_word)|employee_categorization_models.EmployeeCategorizations.objects.filter(
        ot_type__icontains=search_word)|employee_categorization_models.EmployeeCategorizations.objects.filter(
        employee_type__icontains=search_word)|employee_categorization_models.EmployeeCategorizations.objects.filter(
        designation__name_en__icontains=search_word)|employee_categorization_models.EmployeeCategorizations.objects.filter(
        department__name_en__icontains=search_word)|employee_categorization_models.EmployeeCategorizations.objects.filter(
        production_unit__branch__name_en__icontains=search_word)
    context = {
        'emplyee_obj': categorization_obj,
        'search_word': search_word
    }
    return render(request, 'ie_app/employee_categorization/search.html', context)