import datetime
from django.shortcuts import render
from hr_app.models import employee_models, designation_models,working_place_models
from ..forms import attendance_report_forms, global_forms,night_bonus_report_forms,eid_bonus_report_forms
# from hr_app.views import global_function
from report_app.views import global_function
from mother_organization_app.models import branch_models
from django.contrib.auth.decorators import login_required
from mother_organization_app.models import branch_models,sister_organization_models
from payroll_app.models import bonus_models
from permission_app.views import permission_function



@login_required
def eid_bonus_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'Night_Bonus_Report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                search_form = eid_bonus_report_forms.SuperUserEidBonusReportForm(request.POST)
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)

                if form.is_valid() and search_form.is_valid():
                    mother_organization=search_form.cleaned_data['mother_organization']
                    sister_organization=search_form.cleaned_data['sister_organization']
                    branch=search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    cateroty=form.cleaned_data['category']
                    report_year=year
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,id=branch.id)
                    if cateroty:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,branch__id=branch.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,day=cateroty).order_by('employee__department').order_by('employee__employee_code')
                    else:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,branch__id=branch.id,year=year,bonus_type='eid_bouns',eid_name=eid_name).order_by('employee__department').order_by('employee__employee_code')
                    # print(eid_bonus_list)
                    report=[]
                    grand_total=0
                    for eid in eid_bonus_list:
                        temp=[]
                        temp.append(eid.employee.name_en)
                        temp.append(eid.employee.employee_code)
                        temp.append(eid.employee.grade)
                        temp.append(eid.employee.joining_date)
                        temp.append(eid.employee.designation)
                        temp.append(eid.employee.gross_salary)
                        basic = global_function.basic_calculation(eid.employee)
                        temp.append(round(basic))
                        HR = global_function.house_rent(eid.employee)
                        temp.append(round(HR))
                        FA = global_function.food_allowance(eid.employee)
                        temp.append(round(FA))
                        MA = global_function.medical_allowance(eid.employee)
                        temp.append(round(MA))
                        CA = global_function.conveyance_allowance(eid.employee)
                        temp.append(round(CA))
                        temp.append(eid.amount)
                        report.append(temp)
                        grand_total+=eid.amount
                    context={
                        'form':form,
                        'search_form':search_form,
                        'company_info':company_info,
                        'grand_total':grand_total,
                        'report':report,
                        'report_year':report_year,
                        'eid_name':eid_name
                    }
                    return render(request, 'report_app/eid_bonus_report/index.html',context)
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                search_form = eid_bonus_report_forms.MotherUserEidBonusReportForm(request.POST)
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)

                if form.is_valid() and search_form.is_valid():
                    mother_organization=request.user.mother_organization_id
                    sister_organization=search_form.cleaned_data['sister_organization']
                    branch=search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    cateroty=form.cleaned_data['category']
                    report_year=year
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization,sister_organization__id=sister_organization.id,id=branch.id)
                    if cateroty:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization.id,branch__id=branch.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,day=cateroty).order_by('employee__department').order_by('employee__employee_code')
                    else:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization.id,branch__id=branch.id,year=year,bonus_type='eid_bouns',eid_name=eid_name).order_by('employee__department').order_by('employee__employee_code')
                    # print(eid_bonus_list)
                    report=[]
                    grand_total=0
                    for eid in eid_bonus_list:
                        temp=[]
                        temp.append(eid.employee.name_en)
                        temp.append(eid.employee.employee_code)
                        temp.append(eid.employee.grade)
                        temp.append(eid.employee.joining_date)
                        temp.append(eid.employee.designation)
                        temp.append(eid.employee.gross_salary)
                        basic = global_function.basic_calculation(eid.employee)
                        temp.append(round(basic))
                        HR = global_function.house_rent(eid.employee)
                        temp.append(round(HR))
                        FA = global_function.food_allowance(eid.employee)
                        temp.append(round(FA))
                        MA = global_function.medical_allowance(eid.employee)
                        temp.append(round(MA))
                        CA = global_function.conveyance_allowance(eid.employee)
                        temp.append(round(CA))
                        temp.append(eid.amount)
                        report.append(temp)
                        grand_total+=eid.amount
                    context={
                        'form':form,
                        'search_form':search_form,
                        'company_info':company_info,
                        'grand_total':grand_total,
                        'report':report,
                        'report_year':report_year,
                        'eid_name':eid_name
                    }
                    return render(request, 'report_app/eid_bonus_report/index.html',context)
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                search_form = eid_bonus_report_forms.SisterUserEidBonusReportForm(request.POST)
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)

                if form.is_valid() and search_form.is_valid():
                    mother_organization=request.user.mother_organization_id
                    sister_organization=request.user.sister_organization_id
                    branch=search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    cateroty=form.cleaned_data['category']
                    report_year=year
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization,sister_organization__id=sister_organization,id=branch.id)
                    if cateroty:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization,branch__id=branch.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,day=cateroty).order_by('employee__department').order_by('employee__employee_code')
                    else:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization,branch__id=branch.id,year=year,bonus_type='eid_bouns',eid_name=eid_name).order_by('employee__department').order_by('employee__employee_code')
                    # print(eid_bonus_list)
                    grand_total=0
                    report=[]
                    for eid in eid_bonus_list:
                        temp=[]
                        temp.append(eid.employee.name_en)
                        temp.append(eid.employee.employee_code)
                        temp.append(eid.employee.grade)
                        temp.append(eid.employee.joining_date)
                        temp.append(eid.employee.designation)
                        temp.append(eid.employee.gross_salary)
                        basic = global_function.basic_calculation(eid.employee)
                        temp.append(round(basic))
                        HR = global_function.house_rent(eid.employee)
                        temp.append(round(HR))
                        FA = global_function.food_allowance(eid.employee)
                        temp.append(round(FA))
                        MA = global_function.medical_allowance(eid.employee)
                        temp.append(round(MA))
                        CA = global_function.conveyance_allowance(eid.employee)
                        temp.append(round(CA))
                        temp.append(eid.amount)
                        report.append(temp)
                        grand_total+=eid.amount
                    context={
                        'form':form,
                        'search_form':search_form,
                        'company_info':company_info,
                        'grand_total':grand_total,
                        'report':report,
                        'report_year':report_year,
                        'eid_name':eid_name
                    }
                    return render(request, 'report_app/eid_bonus_report/index.html',context)
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch':
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
                form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                
                notification=global_function.notifications(request)
                if form.is_valid():
                    mother_organization=request.user.mother_organization_id
                    sister_organization=request.user.sister_organization_id
                    branch=request.user.branch_id
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    cateroty=form.cleaned_data['category']
                    work_place=form.cleaned_data['work_place']
                    # print('work_place',work_place.id)
                    report_year=year
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization,sister_organization__id=sister_organization,id=branch)
                    if cateroty and work_place :
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization,branch__id=branch,year=year,bonus_type='eid_bouns',eid_name=eid_name,day=cateroty,employee__working_place__id=work_place.id).order_by('employee__department').order_by('employee__employee_code')
                    elif cateroty:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization,branch__id=branch,year=year,bonus_type='eid_bouns',eid_name=eid_name,day=cateroty).order_by('employee__department').order_by('employee__employee_code')
                    else:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization,branch__id=branch,year=year,bonus_type='eid_bouns',eid_name=eid_name).order_by('employee__department').order_by('employee__employee_code')
                    # print(eid_bonus_list)
                    
                    grand_total=0
                    report=[]
                    for eid in eid_bonus_list:
                        temp=[]
                        temp.append(eid.employee.name_en)
                        temp.append(eid.employee.employee_code)
                        temp.append(eid.employee.grade)
                        temp.append(eid.employee.joining_date)
                        temp.append(eid.employee.designation)
                        temp.append(eid.employee.gross_salary)
                        basic = global_function.basic_calculation(eid.employee)
                        temp.append(round(basic))
                        HR = global_function.house_rent(eid.employee)
                        temp.append(round(HR))
                        FA = global_function.food_allowance(eid.employee)
                        temp.append(round(FA))
                        MA = global_function.medical_allowance(eid.employee)
                        temp.append(round(MA))
                        CA = global_function.conveyance_allowance(eid.employee)
                        temp.append(round(CA))
                        temp.append(eid.amount)
                        report.append(temp)
                        grand_total+=eid.amount
                    context={
                        'form':form,
                        'company_info':company_info,
                        'report':report,
                        'eid_name':eid_name,
                        'grand_total':grand_total,
                        'report_year':report_year,
                        'notification':notification,
                        'work_place':work_place,
                        'user_permission_list':user_permission_list
                    }
                    return render(request, 'report_app/eid_bonus_report/index.html',context)
                else:
                    print("form invalid")
        else:
            if request.user.is_superuser==True:
                search_form = eid_bonus_report_forms.SuperUserEidBonusReportForm()
                form = eid_bonus_report_forms.EidBonusReportForm()
                context = {
                    'form': form,
                    'search_form':search_form
                    }
            elif request.user.user_type=='Mother_Organization_admin':
                search_form = eid_bonus_report_forms.MotherUserEidBonusReportForm()
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                form = eid_bonus_report_forms.EidBonusReportForm()
                context = {
                    'form': form,
                    'search_form':search_form
                    }
            elif request.user.user_type=='Sister_Organization_admin':
                search_form = eid_bonus_report_forms.SisterUserEidBonusReportForm()
                search_form.fields['branch'].queryset =branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                form = eid_bonus_report_forms.EidBonusReportForm()
                context = {
                    'form': form,
                    'search_form':search_form
                    }
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                form = eid_bonus_report_forms.EidBonusReportForm()
                form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                context = {
                    'form': form,
                    'notification':notification,
                    'user_permission_list':user_permission_list
                    }
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {
            'form': form,
            'notification':notification,
            'user_permission_list':user_permission_list
            }
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'search_form':search_form}
    
        return render(request, 'report_app/eid_bonus_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
