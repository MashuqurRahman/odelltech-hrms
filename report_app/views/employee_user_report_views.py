from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from report_app.forms import employee_user_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from permission_app.views.permission_function import has_permissions

@login_required
def employee_user_list(request):
    if request.method == "POST":
        form= employee_user_report_forms.SuperUseremployeeUserForm(request.POST)
        print(form)
        if form.is_valid():
            mother_organization_id = form.cleaned_data['mother_organization']
            sister_organization_id = form.cleaned_data['sister_organization']
            branch_id = form.cleaned_data['branch']
            biometric_ids = employee_models.BiometricIDs.objects.filter(mother_organization__id = mother_organization_id.id, sister_organization__id=sister_organization_id.id, branch__id=branch_id.id).order_by('-id')
            user_list=[]
            for id in biometric_ids:
                user=[]
                user.append(id.employee.name_en)
                if id.employee.employee_code:
                    user.append(id.employee.employee_code)
                else:
                    user.append(id.employee.auto_employee_code)
                user.append(id.employee.department)
                user.append(id.employee.designation)
                user.append(id.employee.user)
                user.append(id.biometric_id)
                user_list.append(user)
            # print(user_list)
            context = {'form': form,'user_list':user_list}
            return render(request, 'report_app/employee_user_report/index.html',context)
    else:
        form = employee_user_report_forms.SuperUseremployeeUserForm()
        context = {'form': form}
        return render(request, 'report_app/employee_user_report/index.html', context)