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
from ..forms import employee_projection_forms
from ..models import machine_models, user_management_models
from ie_app.views import global_functions
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
@login_required
def ie_employee_projections_report(request):
    if request.user.is_superuser or request.user.central_management_user:
        form = employee_projection_forms.CentralmanagementProjectionForm(request.POST or None)

        if request.method == "POST" and form.is_valid():
            branch_id = form.cleaned_data['parent_branch']
            company_info = branch_id  # No need to refetch, already a Branches instance

            all_branch = combined_branch_models.CombinedBranches.objects.filter(
                parent_branch=branch_id
            ).order_by('priority')

            if not all_branch.exists():
                messages.warning(request, "No combined branches found under the selected parent branch.")
                return render(request, 'central_management/employee_projection/report.html', {'form': form})

            all_results = []

            for item in all_branch:
                result = {
                    'branch': item,
                    'is_factory': item.is_factory,
                    'head_office_department': [],
                    'head_office_grant_total': 0,
                    'non_prodactive_non_ot_department': [],
                    'non_prodactive_ot_department': [],
                    'prodactive_non_ot_department': [],
                    'prodactive_ot_department': [],
                    'non_prodactive_non_ot_grant_total': 0,
                    'non_prodactive_ot_grant_total': 0,
                    'prodactive_non_ot_grant_total': 0,
                    'prodactive_ot_grant_total': 0,
                    'manpower': 0,
                }
                if not item.is_factory:
                    ho_departments = department_models.Departments.objects.filter(
                        branch_id=item.combined_brach.id
                    ).order_by('priority')

                    (
                        result['head_office_department'],
                        result['head_office_grant_total']
                    ) = global_functions.get_department_data(
                        ho_departments, item.combined_brach.id
                    )

                else:
                    def get_departments_by_filter(filter_kwargs):
                        dept_ids = designation_models.Designations.objects.filter(
                            branch_id=item.combined_brach, **filter_kwargs
                        ).values_list('department_id', flat=True).distinct()

                        return department_models.Departments.objects.filter(
                            id__in=dept_ids, branch_id=item.combined_brach
                        ).order_by('priority')

                    # Group-wise department fetching
                    result['non_prodactive_non_ot_department'], result['non_prodactive_non_ot_grant_total'] = global_functions.get_department_data(
                        get_departments_by_filter({'productivity': 'non_productive', 'ot_type': 'non_ot'}), item.combined_brach.id,{'productivity': 'non_productive', 'ot_type': 'non_ot'})

                    result['non_prodactive_ot_department'], result['non_prodactive_ot_grant_total'] = global_functions.get_department_data(
                        get_departments_by_filter({'productivity': 'non_productive', 'ot_type': 'ot'}), item.combined_brach.id,{'productivity': 'non_productive', 'ot_type': 'ot'})

                    result['prodactive_non_ot_department'], result['prodactive_non_ot_grant_total'] = global_functions.get_department_data(
                        get_departments_by_filter({'productivity': 'productive', 'ot_type': 'non_ot'}), item.combined_brach.id,{'productivity': 'productive', 'ot_type': 'non_ot'})

                    result['prodactive_ot_department'], result['prodactive_ot_grant_total'] = global_functions.get_department_data(
                        get_departments_by_filter({'productivity': 'productive', 'ot_type': 'ot'}), item.combined_brach.id,{'productivity': 'productive', 'ot_type': 'ot'})
                total_manpower = (
                    result['head_office_grant_total'] +
                    result['non_prodactive_non_ot_grant_total'] +
                    result['non_prodactive_ot_grant_total'] +
                    result['prodactive_non_ot_grant_total'] +
                    result['prodactive_ot_grant_total']
                )
                result['manpower'] = total_manpower
                all_results.append(result)
            grand_total_manpower = sum(res['manpower'] for res in all_results)

            context = {
                'form': form,
                'company_info': company_info,
                'results': all_results,
                'total_manpower': grand_total_manpower,
            }
            return render(request, 'central_management/employee_projection/report.html', context)
        return render(request, 'central_management/employee_projection/report.html', {'form': form})
    messages.error(request, "You are not authorized to view this report.")
    return render(request, 'central_management/employee_projection/report.html', {})


# @login_required
# def ie_employee_projections_report(request):
#     if request.user.is_superuser or request.user.central_management_user:
#         form = employee_projection_forms.CentralmanagementProjectionForm(request.POST or None)

#         if request.method == "POST" and form.is_valid():
#             branch_id = form.cleaned_data['parent_branch']
#             company_info = branch_models.Branches.objects.get(id=branch_id.id)
#             all_branch = combined_branch_models.CombinedBranches.objects.filter(parent_branch=branch_id)

#             all_results = []

#             for item in all_branch:
#                 print('item',item)
#                 result = {
#                     'branch': item,
#                     'is_factory': item.is_factory,  # ✅ is_factory added here
#                     'head_office_department': [],
#                     'head_office_grant_total': 0,
#                     'non_prodactive_non_ot_department': [],
#                     'non_prodactive_ot_department': [],
#                     'prodactive_non_ot_department': [],
#                     'prodactive_ot_department': [],
#                     'non_prodactive_non_ot_grant_total': 0,
#                     'non_prodactive_ot_grant_total': 0,
#                     'prodactive_non_ot_grant_total': 0,
#                     'prodactive_ot_grant_total': 0,
#                     'manpower': 0,
#                 }

#                 # Head Office Departments (only if not a factory)
#                 if item.is_factory == False:
#                     ho_departments = department_models.Departments.objects.filter(
#                         branch_id=item.combined_brach.id
#                     ).order_by('priority')

#                     (
#                         result['head_office_department'],
#                         result['head_office_grant_total']
#                     ) = global_functions.get_department_data(ho_departments, item.combined_brach.id)
#                     # print('result',result)
#                 else:
#                     # Helper to fetch departments based on filters
#                     def get_dept(filter_kwargs):
#                         dept_ids = designation_models.Designations.objects.filter(
#                             branch_id=item.combined_brach, **filter_kwargs
#                         ).values_list('department_id', flat=True).distinct()
#                         print('get_dept',dept_ids)
#                         return department_models.Departments.objects.filter(
#                             id__in=dept_ids,
#                             branch_id=item.combined_brach
#                         ).order_by('priority')

#                     # Get each department group by productivity and OT
#                     non_prodactive_non_ot_dept = get_dept({'productivity': 'non_productive', 'ot_type': 'non_ot'})
#                     non_prodactive_ot_dept     = get_dept({'productivity': 'non_productive', 'ot_type': 'ot'})
#                     prodactive_non_ot_dept     = get_dept({'productivity': 'productive', 'ot_type': 'non_ot'})
#                     prodactive_ot_dept         = get_dept({'productivity': 'productive', 'ot_type': 'ot'})

#                     # Grant totals per group
#                     result['non_prodactive_non_ot_department'], result['non_prodactive_non_ot_grant_total'] = global_functions.get_department_data(non_prodactive_non_ot_dept, branch_id.id)
#                     result['non_prodactive_ot_department'],     result['non_prodactive_ot_grant_total']     = global_functions.get_department_data(non_prodactive_ot_dept, branch_id.id)
#                     result['prodactive_non_ot_department'],     result['prodactive_non_ot_grant_total']     = global_functions.get_department_data(prodactive_non_ot_dept, branch_id.id)
#                     result['prodactive_ot_department'],         result['prodactive_ot_grant_total']         = global_functions.get_department_data(prodactive_ot_dept, branch_id.id)
#                     # print('result2',result)
#                     result['manpower']=(
#                         result['non_prodactive_non_ot_grant_total'] +
#                         result['non_prodactive_ot_grant_total'] +
#                         result['prodactive_non_ot_grant_total'] +
#                         result['prodactive_ot_grant_total']
#                         )
#                 # Total manpower calculation
#                 total_manpower = (
#                     result['head_office_grant_total'] +
#                     result['non_prodactive_non_ot_grant_total'] +
#                     result['non_prodactive_ot_grant_total'] +
#                     result['prodactive_non_ot_grant_total'] +
#                     result['prodactive_ot_grant_total']
#                 )

#                 all_results.append(result)
#             # print('all_results',all_results)
#             # Render the report
#             context = {
#                 'form': form,
#                 'company_info': company_info,
#                 'results': all_results,
#                 'total_manpower':total_manpower,
#             }

#             return render(request, 'central_management/employee_projection/report.html', context)

#         else:
#             # GET or invalid form
#             context = {
#                 'form': form
#             }
#             return render(request, 'central_management/employee_projection/report.html', context)


# @login_required
# def ie_employee_projections_report(request,link=None):
#     if request.user.is_superuser == True or request.user.central_management_user == True:
#         if request.method == "POST":
#             if link == "ie":
#                 form = employee_projection_forms.SuperUserProjectionForm(request.POST)
#             else:
#                 form = employee_projection_forms.CentralmanagementProjectionForm(request.POST)
#             if form.is_valid():
#                 if link == "ie":
#                     branch_id = form.cleaned_data['production_unit'].branch
#                 else:
#                     branch_id = form.cleaned_data['parent_branch']
#                 print('branch_id',branch_id)
#                 company_info = branch_models.Branches.objects.get(id=branch_id.id)

#                 head_office_department = []
#                 head_office_grant_total = 0

#                 if company_info.corresponding_headoffice_branch:
#                     ho_departments = department_models.Departments.objects.filter(
#                         branch_id=company_info.corresponding_headoffice_branch.id
#                     ).order_by('priority')
#                     head_office_department, head_office_grant_total = global_functions.get_department_data(ho_departments)

#                 def get_dept(filter_kwargs):
#                     dept_ids = designation_models.Designations.objects.filter(
#                         branch_id=branch_id.id, **filter_kwargs
#                     ).values_list('department_id', flat=True).distinct()

#                     return department_models.Departments.objects.filter(
#                         id__in=dept_ids, branch_id=branch_id.id
#                     ).order_by('priority')

#                 non_prodactive_non_ot_dept = get_dept({'productivity': 'non_productive', 'ot_type': 'non_ot'})
#                 non_prodactive_ot_dept = get_dept({'productivity': 'non_productive', 'ot_type': 'ot'})
#                 prodactive_non_ot_dept = get_dept({'productivity': 'productive', 'ot_type': 'non_ot'})
#                 prodactive_ot_dept = get_dept({'productivity': 'productive', 'ot_type': 'ot'})

#                 non_prodactive_non_ot_department, non_prodactive_non_ot_grant_total = global_functions.get_department_data(non_prodactive_non_ot_dept, branch_id.id)
#                 non_prodactive_ot_department, non_prodactive_ot_grant_total = global_functions.get_department_data(non_prodactive_ot_dept, branch_id.id)
#                 prodactive_non_ot_department, prodactive_non_ot_grant_total = global_functions.get_department_data(prodactive_non_ot_dept, branch_id.id)
#                 prodactive_ot_department, prodactive_ot_grant_total = global_functions.get_department_data(prodactive_ot_dept, branch_id.id)

#                 total_manpower = (
#                     head_office_grant_total +
#                     non_prodactive_non_ot_grant_total +
#                     non_prodactive_ot_grant_total +
#                     prodactive_non_ot_grant_total +
#                     prodactive_ot_grant_total
#                 )

#                 context = {
#                     'form': form,
#                     'company_info': company_info,
#                     'head_office_department': head_office_department,
#                     'head_office_grant_total': head_office_grant_total,
#                     'non_prodactive_non_ot_department': non_prodactive_non_ot_department,
#                     'non_prodactive_ot_department': non_prodactive_ot_department,
#                     'prodactive_non_ot_department': prodactive_non_ot_department,
#                     'prodactive_ot_department': prodactive_ot_department,
#                     'non_prodactive_non_ot_grant_total': non_prodactive_non_ot_grant_total,
#                     'non_prodactive_ot_grant_total': non_prodactive_ot_grant_total,
#                     'prodactive_non_ot_grant_total': prodactive_non_ot_grant_total,
#                     'prodactive_ot_grant_total': prodactive_ot_grant_total,
#                     'total_manpowr': total_manpower
#                 }
#                 if link == 'ie':
#                     return render(request, 'ie_app/employee_projection/report.html', context)
#                 else:
#                     return render(request, 'central_management/employee_projection/report.html', context)

#         else:
#             if link == 'ie':
#                 form =employee_projection_forms.SuperUserProjectionForm()
#             else:
#                 form =employee_projection_forms.CentralmanagementProjectionForm()
#             context = {
#                 'form': form,
#             }
#             if link == 'ie':
#                 return render(request, 'ie_app/employee_projection/report.html', context)
#             else:
#                 return render(request, 'central_management/employee_projection/report.html', context)
#     try:
#         user_obj = user_management_models.IEUsers.objects.get(user=request.user)
#     except:
#         return render(request, 'permission_app/permission_denied/account_index.html')
#     if  request.user.ie_support_user == True or user_obj.user_type == 'central_user':
#         if request.method == "POST":
#             form = employee_projection_forms.SuperUserProjectionForm(request.POST)

#             if form.is_valid():
#                 branch_id = form.cleaned_data['production_unit'].branch
#                 company_info = branch_models.Branches.objects.get(id=branch_id.id)

#                 head_office_department = []
#                 head_office_grant_total = 0

#                 if company_info.corresponding_headoffice_branch:
#                     ho_departments = department_models.Departments.objects.filter(
#                         branch_id=company_info.corresponding_headoffice_branch.id
#                     ).order_by('priority')
#                     head_office_department, head_office_grant_total = global_functions.get_department_data(ho_departments)

#                 def get_dept(filter_kwargs):
#                     dept_ids = designation_models.Designations.objects.filter(
#                         branch_id=branch_id.id, **filter_kwargs
#                     ).values_list('department_id', flat=True).distinct()

#                     return department_models.Departments.objects.filter(
#                         id__in=dept_ids, branch_id=branch_id.id
#                     ).order_by('priority')

#                 non_prodactive_non_ot_dept = get_dept({'productivity': 'non_productive', 'ot_type': 'non_ot'})
#                 non_prodactive_ot_dept = get_dept({'productivity': 'non_productive', 'ot_type': 'ot'})
#                 prodactive_non_ot_dept = get_dept({'productivity': 'productive', 'ot_type': 'non_ot'})
#                 prodactive_ot_dept = get_dept({'productivity': 'productive', 'ot_type': 'ot'})

#                 non_prodactive_non_ot_department, non_prodactive_non_ot_grant_total = global_functions.get_department_data(non_prodactive_non_ot_dept, branch_id.id)
#                 non_prodactive_ot_department, non_prodactive_ot_grant_total = global_functions.get_department_data(non_prodactive_ot_dept, branch_id.id)
#                 prodactive_non_ot_department, prodactive_non_ot_grant_total = global_functions.get_department_data(prodactive_non_ot_dept, branch_id.id)
#                 prodactive_ot_department, prodactive_ot_grant_total = global_functions.get_department_data(prodactive_ot_dept, branch_id.id)

#                 total_manpower = (
#                     head_office_grant_total +
#                     non_prodactive_non_ot_grant_total +
#                     non_prodactive_ot_grant_total +
#                     prodactive_non_ot_grant_total +
#                     prodactive_ot_grant_total
#                 )

#                 context = {
#                     'form': form,
#                     'company_info': company_info,
#                     'head_office_department': head_office_department,
#                     'head_office_grant_total': head_office_grant_total,
#                     'non_prodactive_non_ot_department': non_prodactive_non_ot_department,
#                     'non_prodactive_ot_department': non_prodactive_ot_department,
#                     'prodactive_non_ot_department': prodactive_non_ot_department,
#                     'prodactive_ot_department': prodactive_ot_department,
#                     'non_prodactive_non_ot_grant_total': non_prodactive_non_ot_grant_total,
#                     'non_prodactive_ot_grant_total': non_prodactive_ot_grant_total,
#                     'prodactive_non_ot_grant_total': prodactive_non_ot_grant_total,
#                     'prodactive_ot_grant_total': prodactive_ot_grant_total,
#                     'total_manpowr': total_manpower
#                 }
#                 return render(request, 'ie_app/employee_projection/report.html', context)
  


#         else:
#             form =employee_projection_forms.SuperUserProjectionForm()
#             context = {
#                 'form': form,
#             }
#             return render(request, 'ie_app/employee_projection/report.html', context)
#     else:
#         return render(request, 'permission_app/permission_denied/account_index.html')
    

