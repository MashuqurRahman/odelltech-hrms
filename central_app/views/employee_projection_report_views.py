import pandas 
from django.shortcuts import render
from report_app.forms import attedance_general_report_forms, global_forms,eid_bonus_report_forms,intime_outtime_missing_report_forms,absent_report_forms,bank_salary_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from attendance_app.models import attendance_log_models
from hr_app.models import holiday_setup_models, leave_models, department_models,designation_models,employee_projection_models
from payroll_app.models import payroll_models,lunch_bill_models,el_payment_models
from mother_organization_app.models import branch_models, sister_organization_models,combined_branch_models
from django.urls import reverse
from permission_app.views import permission_function
from django.contrib import messages
from django.http import HttpResponseRedirect
import math
from ie_app.forms import employee_projection_forms

from ie_app.views import global_functions
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
# @login_required
# def central_employee_projections_report(request):
#     if request.user.is_superuser or request.user.central_management_user:
#         form = employee_projection_forms.CentralmanagementProjectionForm(request.POST or None)

#         if request.method == "POST" and form.is_valid():
#             branch_id = form.cleaned_data['parent_branch']
#             company_info = branch_id  # No need to refetch, already a Branches instance

#             all_branch = combined_branch_models.CombinedBranches.objects.filter(
#                 parent_branch=branch_id
#             ).order_by('priority')

#             if not all_branch.exists():
#                 messages.warning(request, "No combined branches found under the selected parent branch.")
#                 return render(request, 'central_management/employee_projection/report.html', {'form': form})

#             all_results = []

#             for item in all_branch:
#                 result = {
#                     'branch': item,
#                     'is_factory': item.is_factory,
#                     'head_office_department': [],
#                     'head_office_grant_total': 0,
#                     'non_ot_department': [],
#                     'ot_department': [],
#                     'non_ot_grant_total': 0,
#                     'ot_grant_total': 0,
#                     'manpower': 0,
#                 }
#                 if not item.is_factory:
#                     ho_departments = department_models.Departments.objects.filter(
#                         branch_id=item.combined_brach.id
#                     ).order_by('priority')

#                     (
#                         result['head_office_department'],
#                         result['head_office_grant_total']
#                     ) = global_functions.central_get_department_data(
#                         ho_departments, item.combined_brach.id
#                     )

#                 else:
#                     def get_departments_by_filter(filter_kwargs):
#                         dept_ids = designation_models.Designations.objects.filter(
#                             branch_id=item.combined_brach, **filter_kwargs
#                         ).values_list('department_id', flat=True).distinct()

#                         return department_models.Departments.objects.filter(
#                             id__in=dept_ids, branch_id=item.combined_brach
#                         ).order_by('priority')

#                     # Group-wise department fetching
#                     result['non_ot_department'], result['non_ot_grant_total'] = global_functions.central_get_department_data(
#                         get_departments_by_filter({'ot_type': 'non_ot'}), item.combined_brach.id,{ 'ot_type': 'non_ot'})

#                     result['ot_department'], result['ot_grant_total'] = global_functions.central_get_department_data(
#                         get_departments_by_filter({'ot_type': 'ot'}), item.combined_brach.id,{ 'ot_type': 'ot'})

#                     # result['prodactive_non_ot_department'], result['prodactive_non_ot_grant_total'] = global_functions.central_get_department_data(
#                     #     get_departments_by_filter({'productivity': 'productive', 'ot_type': 'non_ot'}), item.combined_brach.id,{'productivity': 'productive', 'ot_type': 'non_ot'})

#                     # result['prodactive_ot_department'], result['prodactive_ot_grant_total'] = global_functions.central_get_department_data(
#                     #     get_departments_by_filter({'productivity': 'productive', 'ot_type': 'ot'}), item.combined_brach.id,{'productivity': 'productive', 'ot_type': 'ot'})
#                 total_manpower = (
#                     result['head_office_grant_total'] +
#                     result['non_ot_grant_total'] +
#                     result['ot_grant_total'] 
#                 )
#                 result['manpower'] = total_manpower
#                 all_results.append(result)
#             print('all_results',all_results)
#             grand_total_manpower = sum(res['manpower'] for res in all_results)

#             context = {
#                 'form': form,
#                 'company_info': company_info,
#                 'results': all_results,
#                 'total_manpower': grand_total_manpower,
#             }
#             return render(request, 'central_app/employee_projection_report/index.html', context)
#         return render(request, 'central_app/employee_projection_report/index.html', {'form': form})
#     messages.error(request, "You are not authorized to view this report.")
#     return render(request, 'central_app/employee_projection_report/index.html', {})

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.contrib import messages

@login_required
def central_employee_projections_report(request):
    if request.user.is_superuser or request.user.central_management_user:
        form = employee_projection_forms.CentralmanagementProjectionForm(request.POST or None)

        if request.method == "POST" and form.is_valid():
            branch_id = form.cleaned_data['parent_branch']
            company_info = branch_id  # Already a Branches instance

            all_branch = combined_branch_models.CombinedBranches.objects.filter(
                parent_branch=branch_id
            ).order_by('priority')

            if not all_branch.exists():
                messages.warning(request, "No combined branches found under the selected parent branch.")
                return render(request, 'central_app/employee_projection_report/index.html', {'form': form})

            all_results = []

            for item in all_branch:
                result = {
                    'branch': item,
                    'is_factory': item.is_factory,
                    'head_office_department': [],
                    'head_office_grant_total': 0,
                    'non_ot_department': [],
                    'ot_department': [],
                    'non_ot_grant_total': 0,
                    'ot_grant_total': 0,
                    'manpower': 0,
                }

                if not item.is_factory:
                    ho_departments = department_models.Departments.objects.filter(
                        branch_id=item.combined_brach.id
                    ).order_by('priority')

                    (
                        result['head_office_department'],
                        result['head_office_grant_total']
                    ) = global_functions.central_get_department_data(
                        ho_departments, item.combined_brach.id
                    )

                else:
                    # Helper to get departments by ot_type
                    def get_departments_by_ot_type(ot_type):
                        dept_ids = designation_models.Designations.objects.filter(
                            branch_id=item.combined_brach,
                            ot_type=ot_type
                        ).values_list('department_id', flat=True).distinct()

                        return department_models.Departments.objects.filter(
                            id__in=dept_ids,
                            branch_id=item.combined_brach
                        ).order_by('priority')

                    # Non-OT departments (merged: productive + non-productive)
                    result['non_ot_department'], result['non_ot_grant_total'] = global_functions.central_get_department_data(
                        get_departments_by_ot_type('non_ot'), item.combined_brach.id, {'ot_type': 'non_ot'}
                    )

                    # OT departments (merged: productive + non-productive)
                    result['ot_department'], result['ot_grant_total'] = global_functions.central_get_department_data(
                        get_departments_by_ot_type('ot'), item.combined_brach.id, {'ot_type': 'ot'}
                    )

                # Total manpower
                result['manpower'] = (
                    result['head_office_grant_total'] +
                    result['non_ot_grant_total'] +
                    result['ot_grant_total']
                )

                all_results.append(result)

            grand_total_manpower = sum(res['manpower'] for res in all_results)

            context = {
                'form': form,
                'company_info': company_info,
                'results': all_results,
                'total_manpower': grand_total_manpower,
            }
            return render(request, 'central_app/employee_projection_report/index.html', context)

        return render(request, 'central_app/employee_projection_report/index.html', {'form': form})

    messages.error(request, "You are not authorized to view this report.")
    return render(request, 'central_app/employee_projection_report/index.html', {})
