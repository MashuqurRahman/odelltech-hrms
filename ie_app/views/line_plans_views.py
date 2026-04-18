from django.forms import inlineformset_factory
from ..models import user_management_models,line_plans_models
from ..forms import line_plans_forms
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required

@login_required
def line_plans_index(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "Branch":
        line_plan_lists = line_plans_models.LinePlannings.objects.all()  
        context = {'line_plan_lists': line_plan_lists}
        return render(request, 'ie_app/line_plans/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


def line_plans_create_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        return render(request, 'permission_app/permission_denied/account_index.html')

    if user_obj.user_type == 'Branch':
        LineQCsFormSet = inlineformset_factory(
            line_plans_models.LinePlannings,
            line_plans_models.LineQCs,
            form=line_plans_forms.LineQCsForms,
            extra=1,
            can_delete=True
        )
        line_planning_form = line_plans_forms.LinePlanningsForms()
        line_qcs_formset = LineQCsFormSet()

        if request.method == 'POST':
            line_planning_form = line_plans_forms.LinePlanningsForms(request.POST)
            line_qcs_formset = LineQCsFormSet(request.POST)

            if line_planning_form.is_valid() and line_qcs_formset.is_valid():
                line_planning_instance = line_planning_form.save()

                for form in line_qcs_formset:
                    if form.is_valid(): 
                        qc_instance = form.save(commit=False)
                        qc_instance.plan = line_planning_instance
                        qc_instance.save()

                selected_lines = line_planning_form.cleaned_data.get('lines')
                for line in selected_lines:
                    line_plans_models.PlannedLines.objects.create(
                        plan=line_planning_instance,
                        line=line
                    )

                messages.success(request, "Line plans have been created successfully!")
                return redirect('line_plans_index')
            else:
                print("Invalid form")
                print(line_planning_form.errors)
                print(line_qcs_formset.errors)

        context = {
            'line_planning_form': line_planning_form,
            'line_qcs_formset': line_qcs_formset
        }
        return render(request, 'ie_app/line_plans/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



def line_plans_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except user_management_models.IEUsers.DoesNotExist:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'Branch':
        try:
            line_planning_instance = line_plans_models.LinePlannings.objects.get(id=pk)
        except line_plans_models.LinePlannings.DoesNotExist:
            messages.error(request, "Line planning not found.")
            return redirect('line_plans_index')

        LineQCsFormSet = inlineformset_factory(
            line_plans_models.LinePlannings,
            line_plans_models.LineQCs,
            form=line_plans_forms.LineQCsForms,
            extra=0,
            can_delete=True
        )

        line_planning_form = line_plans_forms.LinePlanningsForms(instance=line_planning_instance)
        line_qcs_formset = LineQCsFormSet(instance=line_planning_instance)

        if request.method == 'POST':
            line_planning_form = line_plans_forms.LinePlanningsForms(request.POST, instance=line_planning_instance)
            line_qcs_formset = LineQCsFormSet(request.POST, instance=line_planning_instance)

            if line_planning_form.is_valid() and line_qcs_formset.is_valid():
                line_planning_instance = line_planning_form.save()

                for form in line_qcs_formset:
                    qc_instance = form.save(commit=False) 
                    qc_instance.plan = line_planning_instance
                    qc_instance.save()

                selected_lines = line_planning_form.cleaned_data.get('lines')
                line_plans_models.PlannedLines.objects.filter(plan=line_planning_instance).delete()  # Clear existing planned lines
                for line in selected_lines:
                    line_plans_models.PlannedLines.objects.create(
                        plan=line_planning_instance,
                        line=line
                    )

                messages.success(request, "Line plans have been updated successfully!")
                return redirect('line_plans_index')
            else:
                print("Invalid forms:")
                print("Line Planning Form Errors:", line_planning_form.errors)
                print("Line QCs Formset Errors:", line_qcs_formset.errors)

        context = {
            'line_planning_form': line_planning_form,
            'line_qcs_formset': line_qcs_formset,
            'line_planning_instance': line_planning_instance
        }
        return render(request, 'ie_app/line_plans/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')



@login_required
def line_plans_delete(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type=='Branch':
        try:
            selected_line = get_object_or_404(line_plans_models.LinePlannings, id=pk)
            selected_line.delete()
            messages.success(request, "Line plans is deleted !!!")
            return redirect('line_plans_index')
        except:
            messages.error("Delete is not possible!!")
            return redirect('line_list_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
