from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from sample_app.models import sample_section_models, sample_department_models
from sample_app.forms import sample_section_forms
from django.contrib import messages
from hr_app.models import employee_models
from registration_app.models import user_models

@login_required

def sample_section_index_view(request):

    if request.user.is_superuser == True:
        sample_section = sample_section_models.SampleSections.objects.all()

        context = {
            'sample_section' : sample_section
        }

        return render(request, 'sample_app/settings/section/index.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def sample_section_create_view(request):

    if request.user.is_superuser == True:
        form = sample_section_forms.SampleSectionForm()

        if request.method == 'POST':
            form = sample_section_forms.SampleSectionForm(request.POST)

            if form.is_valid():
                form.save()
                messages.success(request, 'Sample Section is added successfully!!')
                return redirect('sample_app_section_index')

        context = {
            'form' : form
        }

        return render(request, 'sample_app/settings/section/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def sample_section_update_view(request, id):

    if request.user.is_superuser == True:
        section = sample_section_models.SampleSections.objects.get(id = id)
        form = sample_section_forms.SampleSectionForm(instance=section)

        if request.method == 'POST':
            form = sample_section_forms.SampleSectionForm(request.POST, instance=section)

            if form.is_valid():
                form.save()
                messages.success(request, 'Sample Section is updated successfully!!')
                return redirect('sample_app_section_index')

        context = {
            'form' : form
        }

        return render(request, 'sample_app/settings/section/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def sample_section_delete_view(request, id):

    if request.user.is_superuser == True:
        section = sample_section_models.SampleSections.objects.get(id = id)
        
        try:
            section.delete()
            messages.success(request, 'Sample Section is deleted successfully!!')
            return redirect('sample_app_section_index')
        
        except:
            messages.error(request, 'Sample Section can not be deleted successfully!!')
            return redirect('sample_app_section_index')
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def sample_section_employee_index_view(request):

    if request.user.is_superuser == True:
        # sample_section = sample_section_models.SampleSections.objects.all()
        sample_section_employee = sample_section_models.SampleEmployee.objects.all()

        context = {
            'sample_section_employee' : sample_section_employee
        }

        # return render(request, 'sample_app/settings/section/index.html', context)
        return render(request, 'sample_app/settings/employee/index.html', context)

    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')



@login_required

def sample_section_employee_create_view(request):

    if request.user.is_superuser == True:
        form = sample_section_forms.SampleSectionEmployeeForm()

        if request.method == 'POST':
            form = sample_section_forms.SampleSectionEmployeeForm(request.POST)

            if form.is_valid():
                form.save()
                messages.success(request, 'Sample Section Employee is added successfully!!')
                return redirect('sample_section_employee_index')

        context = {
            'form' : form
        }

        return render(request, 'sample_app/settings/employee/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    


@login_required

def sample_section_employee_delete_view(request, id):

    if request.user.is_superuser == True:
        section_employee = sample_section_models.SampleEmployee.objects.get(id = id)
        
        try:
            section_employee.delete()
            messages.success(request, 'Sample Section Employee is deleted successfully!!')
            return redirect('sample_section_employee_index')
        
        except:
            messages.error(request, 'Sample Section Employee can not be deleted successfully!!')
            return redirect('sample_section_employee_index')
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')