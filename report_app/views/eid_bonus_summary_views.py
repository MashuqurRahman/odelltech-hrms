import datetime
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..forms import global_forms, salary_summary_forms,eid_bonus_report_forms
from payroll_app.models import payroll_models,bonus_models
from mother_organization_app.models import branch_models, sister_organization_models
from hr_app.models import employee_models, movement_models, department_models,working_place_models
from . import global_function
from permission_app.views import permission_function
import math
from django.http import HttpResponse
from django.db.models import Avg, Count, Min, Sum
from collections import defaultdict
def eid_bonus_summary_report(request):
    if request.user.user_type == 'Branch':
        user_permission_list = permission_function.has_permissions(request)
        search_form= eid_bonus_report_forms.EidBonusReportForm()
        if request.method=='POST':
            search_form= eid_bonus_report_forms.EidBonusReportForm(request.POST)
            if search_form.is_valid():
                year = int(search_form.cleaned_data['year'])
                eid_name=search_form.cleaned_data['eid_name']
                cateroty=search_form.cleaned_data['category']
                item_list = []
                grand_gross = 0
                grand_ot_hour = 0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_eid_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                department_list = department_models.Departments.objects.filter(branch = request.user.branch)
                for department in department_list:
                    row_context ={}
                    # if eid_name:
                    #     manpower = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Count('id'))
                    #     print('dskj',manpower)
                    #     dept_gross = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                    #     eid_bonus = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('amount'))
                    if eid_name and cateroty:
                        manpower = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year,day=cateroty).aggregate(Count('id'))
                        print('dskj',manpower)
                        dept_gross = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('employee__gross_salary'))
                        eid_bonus = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('amount'))
                    else:
                        manpower = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Count('id'))
                        print('dskj',manpower)
                        dept_gross = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                        eid_bonus = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('amount')) 
                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                    
                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    eid_bonus = eid_bonus['amount__sum'] if eid_bonus['amount__sum'] is not None else 0
                    grand_gross += dept_gross
                    grand_eid_bonus += eid_bonus
                    grand_manpower += manpower
                    row_context ={
                        'Department': department,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'eid_Bonus': eid_bonus,
                    }
                    item_list.append(row_context)

                return render(request,'report_app/eid_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'report_year':year,
                        'eid_name':eid_name,
                        'item_list':item_list,
                        'search_form':search_form,
                        'grand_gross' : grand_gross,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_eid_bonus' : grand_eid_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_payable_taka' :grand_payable_taka,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                        'user_permission_list':user_permission_list
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/eid_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'search_form':search_form,
                        'user_permission_list':user_permission_list
                    })
    elif request.user.user_type == 'Mother_Organization_admin':
        user_permission_list = permission_function.has_permissions(request)
        search_form= eid_bonus_report_forms.MotherUserEidBonusReportForm()
        form = eid_bonus_report_forms.EidBonusReportForm() 
        if request.method=='POST':
            search_form= eid_bonus_report_forms.MotherUserEidBonusReportForm(request.POST)
            form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
            if search_form.is_valid() and form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = search_form.cleaned_data['sister_organization']
                branch_id = search_form.cleaned_data['branch']
                year = int(form.cleaned_data['year'])
                eid_name=form.cleaned_data['eid_name']
                cateroty=form.cleaned_data['category']
                item_list = []
                grand_gross = 0
                grand_ot_hour = 0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_eid_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                department_list = department_models.Departments.objects.filter(branch = branch_id.id)
                for department in department_list:
                    row_context ={}
                    # if eid_name:
                    #     manpower = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Count('id'))
                    #     print('dskj',manpower)
                    #     dept_gross = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                    #     eid_bonus = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('amount'))
                    if eid_name and cateroty:
                        manpower = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year,day=cateroty).aggregate(Count('id'))
                        print('dskj',manpower)
                        dept_gross = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('employee__gross_salary'))
                        eid_bonus = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('amount'))
                    else:
                        manpower = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year).aggregate(Count('id'))
                        print('dskj',manpower)
                        dept_gross = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                        eid_bonus = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('amount')) 
                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                    
                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    eid_bonus = eid_bonus['amount__sum'] if eid_bonus['amount__sum'] is not None else 0
                    grand_gross += dept_gross
                    grand_eid_bonus += eid_bonus
                    grand_manpower += manpower
                    row_context ={
                        'Department': department,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'eid_Bonus': eid_bonus,
                    }
                    item_list.append(row_context)

                return render(request,'report_app/eid_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'report_year':year,
                        'eid_name':eid_name,
                        'item_list':item_list,
                        'search_form':search_form,
                        'form':form,
                        'grand_gross' : grand_gross,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_eid_bonus' : grand_eid_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_payable_taka' :grand_payable_taka,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                        'user_permission_list':user_permission_list
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/eid_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'search_form':search_form,
                        'form':form,
                        'user_permission_list':user_permission_list
                    })      
    elif request.user.user_type=='Sister_Organization_admin':
        user_permission_list = permission_function.has_permissions(request)
        search_form= eid_bonus_report_forms.SisterUserEidBonusReportForm()
        search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
        form = eid_bonus_report_forms.EidBonusReportForm() 
        if request.method=='POST':
            search_form= eid_bonus_report_forms.SisterUserEidBonusReportForm(request.POST)
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
            form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
            if search_form.is_valid() and form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = request.user.sister_organization
                branch_id = search_form.cleaned_data['branch']
                branch_obj=branch_models.Branches.objects.get(id=branch_id.id)
                year = int(form.cleaned_data['year'])
                eid_name=form.cleaned_data['eid_name']
                cateroty=form.cleaned_data['category']
                item_list = []
                grand_gross = 0
                grand_ot_hour = 0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_eid_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                department_list = department_models.Departments.objects.filter(branch = branch_id.id)
                for department in department_list:
                    row_context ={}
                    # if eid_name:
                    #     manpower = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Count('id'))
                    #     print('dskj',manpower)
                    #     dept_gross = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                    #     eid_bonus = bonus_models.Bonus.objects.filter(branch=request.user.branch,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('amount'))
                    if eid_name and cateroty:
                        manpower = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year,day=cateroty).aggregate(Count('id'))
                        print('dskj',manpower)
                        dept_gross = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('employee__gross_salary'))
                        eid_bonus = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('amount'))
                    else:
                        manpower = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year).aggregate(Count('id'))
                        print('dskj',manpower)
                        dept_gross = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                        eid_bonus = bonus_models.Bonus.objects.filter(branch=branch_id.id,employee__department=department, eid_name=eid_name,year=year).aggregate(Sum('amount')) 
                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                    
                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    eid_bonus = eid_bonus['amount__sum'] if eid_bonus['amount__sum'] is not None else 0
                    grand_gross += dept_gross
                    grand_eid_bonus += eid_bonus
                    grand_manpower += manpower
                    row_context ={
                        'Department': department,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'eid_Bonus': eid_bonus,
                    }
                    item_list.append(row_context)

                return render(request,'report_app/eid_summary_report/index.html',context={
                        'branch': branch_obj,
                        'item_list':item_list,
                        'report_year':year,
                        'eid_name':eid_name,
                        'search_form':search_form,
                        'form':form,
                        'grand_gross' : grand_gross,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_eid_bonus' : grand_eid_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_payable_taka' :grand_payable_taka,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                        'user_permission_list':user_permission_list
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/eid_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'search_form':search_form,
                        'form':form,
                        'user_permission_list':user_permission_list
                    }) 
    return HttpResponse("Only Branch admin and Mother Admin is at live")





def eid_bonus_head_office_summary_report(request):
    if request.user.user_type == 'Mother_Organization_admin':
        user_permission_list = permission_function.has_permissions(request)
        search_form= eid_bonus_report_forms.MotherUserEidBonusReportHeadofficeForm()
        form = eid_bonus_report_forms.EidBonusReportForm() 
        if request.method=='POST':
            search_form= eid_bonus_report_forms.MotherUserEidBonusReportHeadofficeForm(request.POST)
            form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
            if search_form.is_valid() and form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = search_form.cleaned_data['sister_organization']
                branch_id = search_form.cleaned_data['branch']
                year = int(form.cleaned_data['year'])
                eid_name=form.cleaned_data['eid_name']
                cateroty=form.cleaned_data['category']
                if branch_id == None:
                    item_list = []
                    grand_gross = 0
                    grand_ot_hour = 0
                    grand_ot_taka = 0
                    grand_stamp = 0
                    grand_eid_bonus = 0
                    grand_manpower = 0
                    grand_payable_taka = 0
                    grand_total_payable_taka_attendance_bonus=0
                    sister_organization_obj=sister_organization_models.SisterOrganizations.objects.get(id=sister_organization_id.id)
                    branch_list=branch_models.Branches.objects.filter(sister_organization_id=sister_organization_id)

                    for branch in branch_list:
                        print('branch',branch)
                        line_list=working_place_models.WorkingPlace.objects.filter(branch=branch)
                        for work_palce in line_list:

                            row_context ={}
                    
                            if eid_name and cateroty:
                                manpower = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Count('id'))
                                print('dskj',manpower)
                                dept_gross = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('employee__gross_salary'))
                                eid_bonus = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('amount'))
                            else:
                                manpower = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Count('id'))
                                print('dskj',manpower)
                                dept_gross = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                                eid_bonus = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Sum('amount')) 
                            manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                            
                            dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                            eid_bonus = eid_bonus['amount__sum'] if eid_bonus['amount__sum'] is not None else 0
                            grand_gross += dept_gross
                            grand_eid_bonus += eid_bonus
                            grand_manpower += manpower
                            row_context ={
                                'branch':branch,
                                'Department': work_palce,
                                'manpower':manpower,
                                'dept_gross':dept_gross,
                                'eid_Bonus': eid_bonus,
                            }
                            item_list.append(row_context)
                        grouped_data = process_data(item_list)

                    return render(request,'report_app/eid_summary_report/head_office_index.html',context={
                            # 'branch': branch_obj,
                            'sister_organization_obj':sister_organization_obj,
                            'grouped_data': dict(grouped_data),
                            'item_list':item_list,
                            'search_form':search_form,
                            'form':form,
                            'grand_gross' : grand_gross,
                            'grand_ot_hour' : grand_ot_hour,
                            'grand_ot_taka' : grand_ot_taka,
                            'grand_stamp' : grand_stamp,
                            'grand_eid_bonus' : grand_eid_bonus,
                            'grand_manpower' :grand_manpower,
                            'grand_payable_taka' :grand_payable_taka,
                            'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                            'eid_name':eid_name,
                            'year':year,
                            'user_permission_list':user_permission_list
                        })
                else:
                    item_list = []
                    grand_gross = 0
                    grand_ot_hour = 0
                    grand_ot_taka = 0
                    grand_stamp = 0
                    grand_eid_bonus = 0
                    grand_manpower = 0
                    grand_payable_taka = 0
                    grand_total_payable_taka_attendance_bonus=0
                    branch_obj=branch_models.Branches.objects.get(id=branch_id.id)
                    line_list=working_place_models.WorkingPlace.objects.filter(branch=branch_id)
                    branch=branch_id
                    for work_palce in line_list:

                        row_context ={}
                
                        if eid_name and cateroty:
                            manpower = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Count('id'))
                            print('dskj',manpower)
                            dept_gross = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('employee__gross_salary'))
                            eid_bonus = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('amount'))
                        else:
                            manpower = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Count('id'))
                            print('dskj',manpower)
                            dept_gross = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                            eid_bonus = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Sum('amount')) 
                        manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                        
                        dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                        eid_bonus = eid_bonus['amount__sum'] if eid_bonus['amount__sum'] is not None else 0
                        grand_gross += dept_gross
                        grand_eid_bonus += eid_bonus
                        grand_manpower += manpower
                        row_context ={
                            'branch':branch,
                            'Department': work_palce,
                            'manpower':manpower,
                            'dept_gross':dept_gross,
                            'eid_Bonus': eid_bonus,
                        }
                        item_list.append(row_context)
                    grouped_data = process_data(item_list)

                    return render(request,'report_app/eid_summary_report/head_office_index.html',context={
                            # 'branch': branch_obj,
                            'sister_organization_obj':branch_obj,
                            'grouped_data': dict(grouped_data),
                            'item_list':item_list,
                            'search_form':search_form,
                            'form':form,
                            'grand_gross' : grand_gross,
                            'grand_ot_hour' : grand_ot_hour,
                            'grand_ot_taka' : grand_ot_taka,
                            'grand_stamp' : grand_stamp,
                            'grand_eid_bonus' : grand_eid_bonus,
                            'grand_manpower' :grand_manpower,
                            'grand_payable_taka' :grand_payable_taka,
                            'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                            'eid_name':eid_name,
                            'year':year,
                            'user_permission_list':user_permission_list
                        })

            return HttpResponse("Form is not valid")
        return render(request,'report_app/eid_summary_report/head_office_index.html',context={
                        'branch': request.user.branch,
                        'search_form':search_form,
                        'form':form,
                        'user_permission_list':user_permission_list
                    })      
    elif request.user.user_type=='Sister_Organization_admin':
        user_permission_list = permission_function.has_permissions(request)
        search_form= eid_bonus_report_forms.SisterUserEidBonusReportHeadOfficeForm()
        search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
        form = eid_bonus_report_forms.EidBonusReportForm() 
        if request.method=='POST':
            search_form= eid_bonus_report_forms.SisterUserEidBonusReportHeadOfficeForm(request.POST)
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
            form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
            if search_form.is_valid() and form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = request.user.sister_organization
                branch_id = search_form.cleaned_data['branch']
                
              
                year = int(form.cleaned_data['year'])
                eid_name=form.cleaned_data['eid_name']
                cateroty=form.cleaned_data['category']
                if branch_id == None:
                    item_list = []
                    grand_gross = 0
                    grand_ot_hour = 0
                    grand_ot_taka = 0
                    grand_stamp = 0
                    grand_eid_bonus = 0
                    grand_manpower = 0
                    grand_payable_taka = 0
                    grand_total_payable_taka_attendance_bonus=0
                    sister_organization_obj=sister_organization_models.SisterOrganizations.objects.get(id=sister_organization_id.id)
                    branch_list=branch_models.Branches.objects.filter(sister_organization_id=sister_organization_id)

                    for branch in branch_list:
                        print('branch',branch)
                        line_list=working_place_models.WorkingPlace.objects.filter(branch=branch)
                        for work_palce in line_list:

                            row_context ={}
                    
                            if eid_name and cateroty:
                                manpower = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Count('id'))
                                print('dskj',manpower)
                                dept_gross = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('employee__gross_salary'))
                                eid_bonus = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('amount'))
                            else:
                                manpower = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Count('id'))
                                print('dskj',manpower)
                                dept_gross = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                                eid_bonus = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Sum('amount')) 
                            manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                            
                            dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                            eid_bonus = eid_bonus['amount__sum'] if eid_bonus['amount__sum'] is not None else 0
                            grand_gross += dept_gross
                            grand_eid_bonus += eid_bonus
                            grand_manpower += manpower
                            row_context ={
                                'branch':branch,
                                'Department': work_palce,
                                'manpower':manpower,
                                'dept_gross':dept_gross,
                                'eid_Bonus': eid_bonus,
                            }
                            item_list.append(row_context)
                        grouped_data = process_data(item_list)

                    return render(request,'report_app/eid_summary_report/head_office_index.html',context={
                            # 'branch': branch_obj,
                            'sister_organization_obj':sister_organization_obj,
                            'grouped_data': dict(grouped_data),
                            'item_list':item_list,
                            'search_form':search_form,
                            'form':form,
                            'grand_gross' : grand_gross,
                            'grand_ot_hour' : grand_ot_hour,
                            'grand_ot_taka' : grand_ot_taka,
                            'grand_stamp' : grand_stamp,
                            'grand_eid_bonus' : grand_eid_bonus,
                            'grand_manpower' :grand_manpower,
                            'grand_payable_taka' :grand_payable_taka,
                            'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                            'eid_name':eid_name,
                            'year':year,
                            'user_permission_list':user_permission_list
                        })
                else:
                    item_list = []
                    grand_gross = 0
                    grand_ot_hour = 0
                    grand_ot_taka = 0
                    grand_stamp = 0
                    grand_eid_bonus = 0
                    grand_manpower = 0
                    grand_payable_taka = 0
                    grand_total_payable_taka_attendance_bonus=0
                    branch_obj=branch_models.Branches.objects.get(id=branch_id.id)
                    line_list=working_place_models.WorkingPlace.objects.filter(branch=branch_id)
                    branch=branch_id
                    for work_palce in line_list:

                        row_context ={}
                
                        if eid_name and cateroty:
                            manpower = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Count('id'))
                            print('dskj',manpower)
                            dept_gross = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('employee__gross_salary'))
                            eid_bonus = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year,day=cateroty).aggregate(Sum('amount'))
                        else:
                            manpower = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Count('id'))
                            print('dskj',manpower)
                            dept_gross = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Sum('employee__gross_salary'))
                            eid_bonus = bonus_models.Bonus.objects.filter(branch=branch,employee__working_place=work_palce, eid_name=eid_name,year=year).aggregate(Sum('amount')) 
                        manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                        
                        dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                        eid_bonus = eid_bonus['amount__sum'] if eid_bonus['amount__sum'] is not None else 0
                        grand_gross += dept_gross
                        grand_eid_bonus += eid_bonus
                        grand_manpower += manpower
                        row_context ={
                            'branch':branch,
                            'Department': work_palce,
                            'manpower':manpower,
                            'dept_gross':dept_gross,
                            'eid_Bonus': eid_bonus,
                        }
                        item_list.append(row_context)
                    grouped_data = process_data(item_list)

                    return render(request,'report_app/eid_summary_report/head_office_index.html',context={
                            # 'branch': branch_obj,
                            'sister_organization_obj':branch_obj,
                            'grouped_data': dict(grouped_data),
                            'item_list':item_list,
                            'search_form':search_form,
                            'form':form,
                            'grand_gross' : grand_gross,
                            'grand_ot_hour' : grand_ot_hour,
                            'grand_ot_taka' : grand_ot_taka,
                            'grand_stamp' : grand_stamp,
                            'grand_eid_bonus' : grand_eid_bonus,
                            'grand_manpower' :grand_manpower,
                            'grand_payable_taka' :grand_payable_taka,
                            'eid_name':eid_name,
                            'year':year,
                            'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                            'user_permission_list':user_permission_list
                        })

            return HttpResponse("Form is not valid")
        return render(request,'report_app/eid_summary_report/head_office_index.html',context={
                        'branch': request.user.branch,
                        'search_form':search_form,
                        'form':form,
                        'user_permission_list':user_permission_list
                    }) 
    return HttpResponse("Only Branch admin and Mother Admin is at live")


def process_data(item_list):
    grouped_data = defaultdict(list)
    for item in item_list:
        branch = item['branch']
        grouped_data[branch].append(item)

    # Calculate subtotals
    for branch, items in grouped_data.items():
        subtotal = {
            'branch': branch,
            'Department': 'Sub Total',
            'manpower': sum(item['manpower'] for item in items),
            'dept_gross': sum(item['dept_gross'] for item in items),
            'eid_Bonus': sum(item['eid_Bonus'] for item in items),
        }
        grouped_data[branch].append(subtotal)

    return grouped_data