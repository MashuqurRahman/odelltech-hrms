import datetime
from django.shortcuts import render
from hr_app.models import employee_models, designation_models
from ..forms import attendance_report_forms, global_forms,night_bonus_report_forms
# from hr_app.views import global_function
from report_app.views import global_function
from mother_organization_app.models import branch_models
from django.contrib.auth.decorators import login_required
from mother_organization_app.models import branch_models,sister_organization_models
from payroll_app.models import bonus_models
from permission_app.views.permission_function import has_permissions



@login_required
def night_bonus_reports_index(request):
    user_permission_list = has_permissions(request)
    if 'Night_Bonus_Report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                search_form = night_bonus_report_forms.SuperUserNightBonusReportForm(request.POST)
                form = night_bonus_report_forms.SuperUserNightBonusReportTimeForm(request.POST)
                if form.is_valid() and search_form.is_valid():
                    mother_organization=search_form.cleaned_data['mother_organization']
                    sister_organization=search_form.cleaned_data['sister_organization']
                    branch=search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    month = int(form.cleaned_data['month'])
                    report_month=month
                    report_year=year
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,id=branch.id)
                    bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,branch__id=branch.id,month=month,year=year,bonus_type='night_bonus')
                    context={
                        'form':form,
                        'search_form':search_form,
                        'company_info':company_info,
                        'bonus_list':bonus_list,
                        'report_month':datetime.date(1900, report_month, 1).strftime('%B'),
                        'report_year':report_year,
                    }
                    return render(request, 'report_app/night_bonus_report/index.html',context)
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                search_form = night_bonus_report_forms.MotherUserNightBonusReportForm(request.POST)
                form = night_bonus_report_forms.SuperUserNightBonusReportTimeForm(request.POST)

                if form.is_valid() and search_form.is_valid():
                    mother_organization=request.user.mother_organization_id
                    sister_organization=search_form.cleaned_data['sister_organization']
                    branch=search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    month = int(form.cleaned_data['month'])
                    report_month=month
                    report_year=year
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization,sister_organization__id=sister_organization.id,id=branch.id)
                    bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization.id,branch__id=branch.id,month=month,year=year,bonus_type='night_bonus')
                    context={
                        'form':form,
                        'search_form':search_form,
                        'company_info':company_info,
                        'bonus_list':bonus_list,
                        'report_month':datetime.date(1900, report_month, 1).strftime('%B'),
                        'report_year':report_year,
                    }
                    return render(request, 'report_app/night_bonus_report/index.html',context)
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                search_form = night_bonus_report_forms.SisterUserNightBonusReportForm(request.POST)
                form = night_bonus_report_forms.SuperUserNightBonusReportTimeForm(request.POST)

                if form.is_valid() and search_form.is_valid():
                    mother_organization=request.user.mother_organization_id
                    sister_organization=request.user.sister_organization_id
                    branch=search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    month = int(form.cleaned_data['month'])
                    report_month=month
                    report_year=year
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization,sister_organization__id=sister_organization,id=branch.id)
                    bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization,branch__id=branch.id,month=month,year=year,bonus_type='night_bonus')
                    context={
                        'form':form,
                        'search_form':search_form,
                        'company_info':company_info,
                        'bonus_list':bonus_list,
                        'report_month':datetime.date(1900, report_month, 1).strftime('%B'),
                        'report_year':report_year,
                    }
                    return render(request, 'report_app/night_bonus_report/index.html',context)
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = night_bonus_report_forms.SuperUserNightBonusReportTimeForm(request.POST)
            
                if form.is_valid():
                    notification=global_function.notifications(request)
                    mother_organization=request.user.mother_organization_id
                    sister_organization=request.user.sister_organization_id
                    branch=request.user.branch_id
                    year = int(form.cleaned_data['year'])
                    month = int(form.cleaned_data['month'])
                    report_month=month
                    report_year=year
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization,sister_organization__id=sister_organization,id=branch)
                    bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization,branch__id=branch,month=month,year=year,bonus_type='night_bonus')
                    context={
                        'form':form,
                        'company_info':company_info,
                        'bonus_list':bonus_list,
                        'report_month':datetime.date(1900, report_month, 1).strftime('%B'),
                        'report_year':report_year,
                        'notification':notification,
                    }
                    return render(request, 'report_app/night_bonus_report/index.html',context)
                else:
                    print("form invalid")
        else:
            if request.user.is_superuser==True:
                search_form = night_bonus_report_forms.SuperUserNightBonusReportForm()
                form = night_bonus_report_forms.SuperUserNightBonusReportTimeForm()
                context = {
                    'form': form,
                    'search_form':search_form
                    }
            elif request.user.user_type=='Mother_Organization_admin':
                search_form = night_bonus_report_forms.MotherUserNightBonusReportForm()
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                form = night_bonus_report_forms.SuperUserNightBonusReportTimeForm()
                context = {
                    'form': form,
                    'search_form':search_form
                    }
            elif request.user.user_type=='Sister_Organization_admin':
                search_form = night_bonus_report_forms.SisterUserNightBonusReportForm()
                search_form.fields['branch'].queryset =branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                form = night_bonus_report_forms.SuperUserNightBonusReportTimeForm()
                context = {
                    'form': form,
                    'search_form':search_form
                    }
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                form = night_bonus_report_forms.SuperUserNightBonusReportTimeForm()
                context = {
                    'form': form,
                    'notification':notification,
                    }
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {
            'form': form,
            'notification':notification,
            }
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'search_form':search_form}
    
        return render(request, 'report_app/night_bonus_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
