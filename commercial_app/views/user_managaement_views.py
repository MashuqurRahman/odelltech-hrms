from django.shortcuts import render,redirect, get_object_or_404
from ..models import module_models,user_managaement_models
from ..forms import module_forms,user_managaement_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
# from ..views import global_function
from permission_app.views.permission_function import has_permissions
from .. views import user_global_function
from registration_app.models import user_models
@login_required
def commercial_user_create_view(request):
    user_module_list=user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        form = user_managaement_forms.CommercialUserCreateForm()
        if request.method == 'POST':
            form = user_managaement_forms.CommercialUserCreateForm(request.POST)
            if form.is_valid():
                user_id=form.cleaned_data['user'].id
                user_models.Users.objects.filter(id=user_id).update(commercial_user_type=True)
                form.save()
                messages.success(request, 'Success: Commercial User Create!!')
                return redirect('com-user-index')
        context = {
            'form': form,
            'user_module_list':user_module_list
        }
        return render(request, 'commercial_app/user/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def commercial_user_index_view(request):
    user_module_list=user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        commercial_user_list = user_managaement_models.CommercialUsers.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(commercial_user_list, 100)
        try:
            commercial_user = paginator.page(page)
        except PageNotAnInteger:
            commercial_user = paginator.page(1)
        except EmptyPage:
            commercial_user = paginator.page(paginator.num_pages)
            
        context = {
            'commercial_user_list':commercial_user,
            'user_module_list':user_module_list
        }
        return render(request, 'commercial_app/user/index.html', context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def commercial_user_update_view(request, id):
    user_module_list=user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        get_commercial_user = user_managaement_models.CommercialUsers.objects.get(id=id)
        form = user_managaement_forms.CommercialUserCreateForm(instance=get_commercial_user)
        if request.method == 'POST':
            form =user_managaement_forms.CommercialUserCreateForm(request.POST, instance=get_commercial_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Commercial User Update!!')
                return redirect('com-user-index')
        context = {
            'form': form,
            'user_module_list':user_module_list
        }
        return render(request, 'commercial_app/user/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def commercial_user_delete_view(request,pk):
    # user_module_list=user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        try:
            selected_commercial_user = get_object_or_404(user_managaement_models.CommercialUsers, id = pk)   
            selected_commercial_user.delete()
            messages.success(request, 'Commercial User Deleted !!')
            return redirect('com-user-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('com-user-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')