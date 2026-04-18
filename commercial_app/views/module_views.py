from django.shortcuts import render,redirect, get_object_or_404
from ..models import module_models
from ..forms import module_forms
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
def module_create_view(request):
    user_module_list=user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        form = module_forms.ModulesCreateForm()
        if request.method == 'POST':
            form = module_forms.ModulesCreateForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Module Create!!')
                return redirect('module-index')
        context = {
            'form': form,
            'user_module_list':user_module_list
        }
        return render(request, 'commercial_app/module/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def module_index_view(request):
    user_module_list=user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        module_list = module_models.ModuleEnlistment.objects.all()
        page = request.GET.get('page', 1)
        paginator = Paginator(module_list, 100)
        try:
            modules = paginator.page(page)
        except PageNotAnInteger:
            modules = paginator.page(1)
        except EmptyPage:
            modules = paginator.page(paginator.num_pages)
            
        context = {
            'module_list':modules,
            'user_module_list':user_module_list
            
        }
        return render(request, 'commercial_app/module/index.html', context)
        
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def module_update_view(request, id):
    user_module_list=user_global_function.com_user_permission_check(request)
    if request.user.is_superuser == True:
        get_module = module_models.ModuleEnlistment.objects.get(id=id)
        form = module_forms.ModulesCreateForm(instance=get_module)
        if request.method == 'POST':
            form =module_forms.ModulesCreateForm(request.POST, instance=get_module)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Module Update!!')
                return redirect('module-index')
        context = {
            'form': form,
            'user_module_list':user_module_list
        }
        return render(request, 'commercial_app/module/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def module_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_module = get_object_or_404(module_models.ModuleEnlistment, id = pk)   
            selected_module.delete()
            messages.success(request, 'Module Deleted !!')
            return redirect('module-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('module-index'))
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')