from django.shortcuts import redirect, render, get_object_or_404
from django.core.paginator import Page, PageNotAnInteger, Paginator, EmptyPage
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import date, timedelta
from odelltech_app.models import development_planning_models
from odelltech_app.forms import development_planning_forms
from django.db.models import Q

@login_required
def development_planning_index_view(request):
    form = development_planning_forms.developmentPlanningFilterForm()
    obj_list = development_planning_models.DevelopmentPlannings.objects.all().order_by('tentitive_release_date')
    
    if request.method == "POST":
        form = development_planning_forms.developmentPlanningFilterForm(request.POST)
        if form.is_valid():
            dev_planning_qs = development_planning_models.DevelopmentPlannings.objects.all().order_by('tentitive_release_date')
            
            status = form.cleaned_data['task_status']
            start_date = form.cleaned_data.get('start_date')
            end_date = form.cleaned_data.get('end_date')
            dev_code = form.cleaned_data.get('dev_code')
            
            if status:
                dev_planning_qs = dev_planning_qs.filter(task_status=status)
            if dev_code:
                dev_planning_qs = dev_planning_qs.filter(id=int(dev_code.id))
            if start_date:
                dev_planning_qs = dev_planning_qs.filter(tentitive_release_date__gte = start_date)
            if end_date:
                dev_planning_qs = dev_planning_qs.filter(tentitive_release_date__lte = end_date)

            obj_list = dev_planning_qs
         


            
           
            
    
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
        'form': form
    }
    return render(request, "odelltech_app/development_planning/index.html", context)
from django.forms.models import modelformset_factory
@login_required
def development_planning_create_view(request):
    InitialRequirementsFormset = modelformset_factory(development_planning_models.InitialRequirements, form=development_planning_forms.DevPlanAddToInitalRequirementsForm, extra=0,)

    

    if request.user.is_superuser or request.user.odelltech_user:
        if request.method == "POST":
            form = development_planning_forms.DevelopmentPlanningForm(request.POST, request.FILES)
            init_req_formset = InitialRequirementsFormset(request.POST, )
            init_req_ids = request.POST.getlist('init_req_ids')
            
           
            if form.is_valid():
                form = form.save()
              
               
                development_planning_models.InitialRequirements.objects.filter(id__in=list(init_req_ids)).update(dev_planning=form,task_status='added_for_dev')
            
                messages.success(request, "Development Planning Task Added Succesfully!!!")
                return redirect("development_planning_index")
            else:
                messages.error(request, "Invalid form")
        else:
            
            init_req_formset = InitialRequirementsFormset(queryset=development_planning_models.InitialRequirements.objects.filter(dev_planning=None),prefix='new_req_add_formset')
            form = development_planning_forms.DevelopmentPlanningForm()
           
           
            

        context = {
            'form': form,
            
            'init_req_formset':init_req_formset
        }
        return render(request, "odelltech_app/development_planning/create.html", context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def development_planning_update_view(request, pk):
    InitialRequirementsFormset = modelformset_factory(development_planning_models.InitialRequirements, form=development_planning_forms.DevPlanAddToInitalRequirementsForm, extra=0)

    InitialRequirementsFormsetRelease = modelformset_factory(development_planning_models.InitialRequirements, form=development_planning_forms.DevPlanAddToInitalRequirementsFormRelease, extra=0)

    if request.user.is_superuser or request.user.odelltech_user:
        dev_form_instance = get_object_or_404(development_planning_models.DevelopmentPlannings, id=pk)
     
        dev_form = development_planning_forms.DevelopmentPlanningForm(instance=dev_form_instance)
        
        init_req_formset = InitialRequirementsFormset(queryset=development_planning_models.InitialRequirements.objects.filter(Q(task_status='open')|Q(task_status='added_for_dev', dev_planning=dev_form_instance)|Q(task_status='close', dev_planning=dev_form_instance)),prefix='new_req_add_formset')
        this_dev_req_list =list( development_planning_models.InitialRequirements.objects.filter(dev_planning=dev_form_instance).values_list('id',flat=True))

        initial_requirements_formset_release = InitialRequirementsFormsetRelease(queryset=development_planning_models.InitialRequirements.objects.filter(dev_planning=dev_form_instance),prefix='intial_req_release',)

        if request.method == "POST":
            dev_form = development_planning_forms.DevelopmentPlanningForm(request.POST, request.FILES, instance=dev_form_instance)
            
            
            init_req_formset = InitialRequirementsFormset(request.POST)
            init_req_ids = list(request.POST.getlist('init_req_ids'))
            initial_requirements_formset_release = InitialRequirementsFormsetRelease(request.POST,prefix='intial_req_release')
            if dev_form.is_valid()  and initial_requirements_formset_release.is_valid():
                dev_planning_instance = dev_form.save()
                
                initial_requirements_formset_release.save()
                init_reqs=development_planning_models.InitialRequirements.objects.filter(dev_planning=dev_form_instance)
                for item in init_reqs:
                    item.dev_planning = None
                    item.task_status='open'
                    item.save()

                if dev_planning_instance.task_status != 'close':
                    print("HTRR",init_req_ids)
                    development_planning_models.InitialRequirements.objects.filter(id__in =init_req_ids).update(dev_planning=dev_form_instance,task_status='added_for_dev')
                else:
                    development_planning_models.InitialRequirements.objects.filter(id__in =init_req_ids ).update(dev_planning=dev_form_instance,task_status='close')


                messages.success(request, "Development Planning Task Updated Successfully!!!")
                return redirect("development_planning_index")
            else:
                messages.error(request, "Invalid form submission.")
        print("this_dev_req_list",this_dev_req_list)
        context = {
            'form': dev_form,
            
            'init_req_formset':init_req_formset,
            'this_dev_req_list':this_dev_req_list,
            'initial_requirements_formset_release':initial_requirements_formset_release,
        }
        return render(request, "odelltech_app/development_planning/update.html", context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def development_plannig_details_view(request, pk):
    object = development_planning_models.DevelopmentPlannings.objects.get(id=pk)
    initial_requirements = development_planning_models.InitialRequirements.objects.filter(dev_planning=object)
   

    context = {
        'object': object,
        'obj_list':initial_requirements
        
    }
    return render(request, "odelltech_app/development_planning/details.html", context)

@login_required
def development_planning_delete_view(request, pk):
    if request.user.is_superuser or request.user.odelltech_user:
        try:
            get_obj = get_object_or_404(development_planning_models.DevelopmentPlannings, id=pk)
            get_obj.delete()
            messages.success(request, "Development Planning Task Deleted Successfully!!!")
            return redirect("development_planning_index")
        except:
            messages.error(request, "Delete is not possible.")
            return redirect("development_planning_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def reshedule_planning_index_view(request):
    if request.user.is_superuser or request.user.odelltech_user:
        obj_list = development_planning_models.Planning.objects.all().exclude(document='', description='').select_related('development').order_by('development__tentitive_release_date')
        if request.method == "POST":
            form = development_planning_forms.DateUpDownForm(request.POST)
            if form.is_valid():
                status = form.cleaned_data['up_down']
                days = form.cleaned_data['days']
                plans = request.POST.getlist('development_plans')
                plan_ids = development_planning_models.DevelopmentPlannings.objects.filter(id__in=plans)
                if status and days:
                    for obj in plan_ids:
                        if obj.actual_release_date and obj.dev_start_date and obj.dev_end_date:
                            if status == 'up':
                                development_planning_models.DevelopmentPlannings.objects.filter(id=obj.id).update(
                                tentitive_release_date = obj.tentitive_release_date + timedelta(days=days),
                                dev_start_date = obj.dev_start_date + timedelta(days=days),
                                dev_end_date = obj.dev_end_date + timedelta(days=days),
                                actual_release_date = obj.actual_release_date + timedelta(days=days)
                            )
                            elif status == 'down':
                                development_planning_models.DevelopmentPlannings.objects.filter(id=obj.id).update(
                                    tentitive_release_date = obj.tentitive_release_date - timedelta(days=days),
                                    dev_start_date = obj.dev_start_date - timedelta(days=days),
                                    dev_end_date = obj.dev_end_date - timedelta(days=days),
                                    actual_release_date = obj.actual_release_date - timedelta(days=days)
                            )
                        else:
                            messages.warning(request, "Please enter all date fields!!!")
                                
                else:
                    messages.error(request, "Invalid form!! Please select the both fields.")

            form = development_planning_forms.DateUpDownForm()
        else:
            form = development_planning_forms.DateUpDownForm()
                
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
            'form': form
        }
        return render(request, "odelltech_app/development_planning/reshedule_index.html", context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def reshedule_planning_update_view(request, pk):
    if request.user.is_superuser or request.user.odelltech_user:
        get_obj = get_object_or_404(development_planning_models.DevelopmentPlannings, id=pk)
        form = development_planning_forms.ResheduleDevelopmentPlanningForm(instance=get_obj)
        if request.method == "POST":
            old_tentative_release_date = get_obj.tentitive_release_date
            old_dev_start_date = get_obj.dev_start_date
            old_dev_end_date = get_obj.dev_end_date
            old_actual_release_date = get_obj.actual_release_date

            form = development_planning_forms.ResheduleDevelopmentPlanningForm(request.POST, instance=get_obj)
            if form.is_valid():
                instance = form.save(commit=False)
                new_tentative_release_date = form.cleaned_data['tentitive_release_date']
                difference = new_tentative_release_date - old_tentative_release_date

                if old_dev_start_date:
                    instance.dev_start_date = old_dev_start_date + difference
                if old_dev_end_date:
                    instance.dev_end_date = old_dev_end_date + difference
                if old_actual_release_date:
                    instance.actual_release_date = old_actual_release_date + difference

                instance.save()

                messages.success(request, "Development Planning Resheduled Successfully!!!")
                return redirect("reshedule_index")
            else:
                print(form.errors)
                messages.error(request, "Invalid form submission.")
            
        context = {
            'form': form,
        }
        return render(request, "odelltech_app/development_planning/reshedule_update.html", context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')