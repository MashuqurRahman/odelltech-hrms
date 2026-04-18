from django.shortcuts import redirect, render, get_object_or_404
from django.core.paginator import Page, PageNotAnInteger, Paginator, EmptyPage
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import date, timedelta
from odelltech_app.models import development_planning_models,sprint_models
from odelltech_app.forms import sprint_forms
from django.db import transaction

@login_required
def sprint_index_views(request):
    pending_developments = development_planning_models.InitialRequirements.objects.filter(task_status='open',task_type='new',sprint_initial_req__isnull=True).order_by('module')
    pending_change_requests = development_planning_models.InitialRequirements.objects.filter(task_status='open',task_type='change',sprint_initial_req__isnull=True).order_by('module')
    pending_issues = development_planning_models.InitialRequirements.objects.filter(task_status='open',task_type='bug',sprint_initial_req__isnull=True).order_by('module')
    sprint_form = sprint_forms.SprintForm()

    sprint_form.fields['per_day_cost'].initial = sprint_models.OdellTechPerdayCost.objects.all().first().cost
    # sprint_form.fields['per_day_cost'].disabled = True

    if request.method=="POST":
        requirement_ids = list(request.POST.getlist('requirement_id'))
        requirement_ids = list(dict.fromkeys(filter(lambda x: x != 'on', requirement_ids)))
        if len(requirement_ids)==0:
            messages.error(request, "Sprint Without any Task can not be saved.")
            return redirect('sprint_index')

        sprint_form = sprint_forms.SprintForm(request.POST)
        if sprint_form.is_valid():
            try:
                with transaction.atomic():
                    if sprint_form.cleaned_data['sprint'] is None:
                        sprint_obj = sprint_form.save()
                        for req_id in requirement_ids:
                            sprint_models.SprintDevelopments.objects.create(sprint=sprint_obj,requirement_id=req_id)
                        messages.success(request, "Sprint saved successfully")
                    else:
                        sprint_obj = sprint_models.OdelltechSprints.objects.get(id=sprint_form.cleaned_data['sprint'].id)
                        for req_id in requirement_ids:
                            sprint_models.SprintDevelopments.objects.create(sprint=sprint_obj,requirement_id=req_id)
                        messages.success(request, "Requirements Added Sucessfully")
                        
                        
                

            except Exception as e:
                messages.error(request, "Sprint can not be saved. Error : {}".format(e))

    sprints = sprint_models.OdelltechSprints.objects.all()


            
    context = {
        'pending_developments':pending_developments,
        'pending_change_requests':pending_change_requests,
        'pending_issues': pending_issues,
        'sprints':sprints,
        'sprint_form':sprint_form


    }
    return render(request, "odelltech_app/sprints/sprint_index.html", context)


@login_required
def sprint_details_views(request,pk):
    sprint = sprint_models.OdelltechSprints.objects.get(id=pk)
    sprint_form = sprint_forms.SprintForm(instance=sprint)
    sprint_developments = sprint_models.SprintDevelopments.objects.filter(sprint=sprint)

    if request.method=="POST":
        sprint_form = sprint_forms.SprintForm(request.POST, instance=sprint)
        sprint_form.save()


    context ={
        'sprint_form':sprint_form,
        'sprint_developments':sprint_developments
        
    }
    return render(request, "odelltech_app/sprints/sprint_details.html", context)

@login_required
def sprint_delete_views(request,pk):
    sprint = sprint_models.OdelltechSprints.objects.get(id=pk)
    sprint.delete()
    return redirect('sprint_index')

@login_required
def sprint_req_delete_views(request,pk,id):
    requirement = sprint_models.SprintDevelopments.objects.get(id=pk)

    requirement.delete()
    return redirect('sprint_details',id)
