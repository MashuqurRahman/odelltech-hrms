from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Page, Paginator, PageNotAnInteger, EmptyPage
from odelltech_app.models import development_planning_models
from odelltech_app.forms import development_planning_forms
from django.http import JsonResponse
from django.db.models import Q
from registration_app.models import user_models
@login_required
def initial_requirements_index_view(request):
    if request.user.is_superuser or request.user.odelltech_user:
        obj_list = development_planning_models.InitialRequirements.objects.all().order_by("-id")
        filter_form = development_planning_forms.InitialPlanningFilterForm()

        if request.method == "POST":
            filter_form = development_planning_forms.InitialPlanningFilterForm(request.POST)
            if filter_form.is_valid():
                user_id = filter_form.cleaned_data['user']
                task_type = filter_form.cleaned_data['task_type']
                module_id = filter_form.cleaned_data['module']
                submodule_id = filter_form.cleaned_data['sub_module']
                task_status = filter_form.cleaned_data['task_status']
                start_date = filter_form.cleaned_data.get('start_date')
                end_date = filter_form.cleaned_data.get('end_date')
                if user_id:
                    obj_list = obj_list.filter(Q(client_user=user_id)|Q(created_by=user_id)|Q(assigned_delivery_engineer=user_id)|Q(updated_by=user_id))
                if task_type:
                    obj_list = obj_list.filter(task_type=task_type)
                if module_id:
                    obj_list = obj_list.filter(module__id=module_id.id)
                if submodule_id:
                    obj_list = obj_list.filter(sub_module__id=submodule_id.id)
                if task_status:
                    obj_list = obj_list.filter(task_status=task_status)
                if start_date:
                    obj_list = obj_list.filter(dev_planning__tentitive_release_date__gte = start_date)
                if end_date:
                    obj_list = obj_list.filter(dev_planning__tentitive_release_date__lte = end_date)



        page = request.GET.get('page')
        paginator = Paginator(obj_list, 30)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)

        context = {
            'obj_list': obj_list,
            'filter_form': filter_form

        }
        return render(request, "odelltech_app/initial_requirements/index.html", context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def initial_requirements_create_view(request):
    if request.user.is_superuser or request.user.odelltech_user:
        if request.method == "POST":
            form = development_planning_forms.InitialRequirementsForm(request.POST, request.FILES)
            planning_form = development_planning_forms.PlanningForm(request.POST, request.FILES)
            form.fields['sub_module'].queryset = development_planning_models.SubModule.objects.all()
            if form.is_valid() and planning_form.is_valid():
                req = form.save(commit=False)
                req.created_by = request.user
                req.save()
                planning_form = planning_form.save(commit=False)
                planning_form.initial_req = req
                planning_form.save()

                messages.success(request, "New Requirements added successfully!!!")
                return redirect("initial_requirements_index")
            else:
                messages.error(request, "Invalid form.Error {} {}".format(form.errors,planning_form.errors))
        else:
            form = development_planning_forms.InitialRequirementsForm()
            planning_form = development_planning_forms.PlanningForm()
            form.fields['sub_module'].queryset = development_planning_models.SubModule.objects.none()
            
        context = {
            'form': form,
            'planning_form':planning_form
        }
        return render(request, "odelltech_app/initial_requirements/create.html", context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def initial_requirements_update_view(request, pk):
    if request.user.is_superuser or request.user.odelltech_user:
        get_obj = get_object_or_404(development_planning_models.InitialRequirements, id=pk)
        form = development_planning_forms.InitialRequirementsForm(instance=get_obj)
        try:
           planning_obj = development_planning_models.Planning.objects.get(initial_req__id=get_obj.id)
           
        except:
            planning_obj = None
        planning_form = development_planning_forms.PlanningForm(instance=planning_obj)
      
        
        if request.method == "POST":
            form = development_planning_forms.InitialRequirementsForm(request.POST, request.FILES, instance=get_obj)

            planning_form = development_planning_forms.PlanningForm(request.POST, request.FILES,instance=planning_obj)
            if form.is_valid() and planning_form.is_valid():
                req = form.save(commit=False)
                req.updated_by = request.user
                req.save()
                if not planning_obj:
                    planning_form = planning_form.save(commit=False)
                    planning_form.initial_req = req
                
                planning_form.save()

                messages.success(request, "New Requirements updated successfully!!!")
                return redirect("initial_requirements_index")
            else:
                messages.error(request, "Invalid form.{}".format(form.errors))
        context = {
            'form': form,
            'planning_form':planning_form
        }
        return render(request, "odelltech_app/initial_requirements/update.html", context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def initial_requirements_delete_view(request, pk):
    if request.user.is_superuser or request.user.odelltech_user:
        try:
            get_obj = get_object_or_404(development_planning_models.InitialRequirements, id=pk)
            get_obj.delete()
            messages.success(request, "New Requirements deleted successfully!!!")
            return redirect("initial_requirements_index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("initial_requirements_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required    
def initial_requirements_details(request,id):
    if request.user.is_superuser or request.user.odelltech_user:
        req = development_planning_models.InitialRequirements.objects.get(id=id)
        try:
            planning = development_planning_models.Planning.objects.get(initial_req__id=id)
        except:
            planning = False
        context = {
            'object':req,
            'planning_object':planning
        }
        return render(request, "odelltech_app/initial_requirements/details.html", context)

    else:
        return render(request, 'permission_app/permission_denied/account_index.html')






@login_required
def userwise_initial_requirements_index_view(request):
    
        obj_list = development_planning_models.InitialRequirements.objects.filter(Q(client_user=request.user)|Q(created_by=request.user)|Q(updated_by=request.user)|Q(assigned_delivery_engineer=request.user)).order_by("-id")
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
        return render(request, "odelltech_app/initial_requirements/userwise_requirements/index.html", context)
    
