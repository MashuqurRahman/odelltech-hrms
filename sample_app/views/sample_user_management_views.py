from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from sample_app.models import sample_section_models, sample_department_models,sample_user_management_models
from sample_app.forms import sample_user_management_forms
from django.contrib import messages
from hr_app.models import employee_models
from registration_app.models import user_models

@login_required

def sample_user_index_view(request):

    if request.user.is_superuser == True:
        sample_user = sample_user_management_models.SampleUsers.objects.all()

        context = {
            'sample_user' : sample_user
        }

        return render(request, 'sample_app/user/index.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def sample_user_create_view(request):

    if request.user.is_superuser == True:
        form = sample_user_management_forms.SampleUserForm()

        if request.method == 'POST':
            form = sample_user_management_forms.SampleUserForm(request.POST)
            if form.is_valid():
                user=form.cleaned_data['user']
                user_type=form.cleaned_data['user_type']
                user_obj=user_models.Users.objects.filter(id=user.id).update(sample_user_type=user_type)
                form = form.save(commit=False)
                form.save()
                messages.success(request, 'Sample user is added successfully!!')
                return redirect('sample_app_user_index')

        context = {
            'form' : form
        }

        return render(request, 'sample_app/user/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def sample_section_update_view(request, id):

    if request.user.is_superuser == True:
        section = sample_user_management_models.SampleUsers.objects.get(id = id)
        form = sample_user_management_forms.SampleUserForm(instance=section)

        if request.method == 'POST':
            form = sample_user_management_forms.SampleUserForm(request.POST, instance=section)

            if form.is_valid():
                form.save()
                messages.success(request, 'Sample user is updated successfully!!')
                return redirect('sample_app_user_index')

        context = {
            'form' : form
        }

        return render(request, 'sample_app/user/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required

def sample_user_delete_view(request, id):

    if request.user.is_superuser == True:
        user_obj = sample_user_management_models.SampleUsers.objects.get(id = id)
        
        try:
            user=user_models.Users.objects.filter(id=user_obj.user.id).update(sample_user_type='sample_not_user')
            user_obj .delete()
            messages.success(request, 'Sample User is deleted successfully!!')
            return redirect('sample_app_user_index')
        
        except:
            messages.error(request, 'Sample User can not be deleted successfully!!')
            return redirect('sample_app_user_index')
    
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    


# Ajax Call
@login_required
def search_sample_user_view(request):
    if request.user.is_superuser == True:
        user_obj= request.GET.get('user_obj')
        sample_user = sample_user_management_models.SampleUsers.objects.filter(user__username__icontains=user_obj)|sample_user_management_models.SampleUsers.objects.filter(section__name__icontains=user_obj)
    return render(request, 'sample_app/user/search.html', {'sample_user': sample_user })
