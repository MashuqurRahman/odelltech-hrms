from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models
from payroll_app.models import payroll_models,benefites_models,bonus_models
from hr_app.models import employee_models
from payroll_app.forms import payroll_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
# from hr_app.forms import global_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from ..forms import global_forms,atttendance_bonus_forms
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from permission_app.views.permission_function import has_permissions


@login_required 
def attendance_bonus_index_view(request):
    user_permission_list = has_permissions(request)
    if 'Attendance_bonus' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = atttendance_bonus_forms.SuperUserAttendanceBonusForm(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    year=form.cleaned_data['year']
                    month=form.cleaned_data['month']
                    employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,year=year,month=month,late_time=0,absent_day=0,cl=0,ml=0,ol=0,el=0,sl=0,ul=0)
                    attendance_bonus_all=[]
                    for employee in employee_list:
                        attendance_bonus=[]
                        attendance_bonus.append(employee)
                        attendance_bonus.append(employee.employee.designation)
                        attendance_bonus_list=benefites_models.Benefits.objects.get(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,designation=employee.employee.designation,benefit_type__name='attendence_bouns')
                        if attendance_bonus_list.benefit_type.is_percent == True:
                            if attendance_bonus_list.benefit_type.which_percent=='gross':
                                attendance_bonus_amount=(employee.gross_salary*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount)
                                attendance_bonus.append(attendance_bonus_amount)
                            elif attendance_bonus_list.benefit_type.which_percent=='basic':
                                basic=global_function.basic_calculation(employee)
                                if basic == -1:
                                    basic=0
                                attendance_bonus_amount=(basic*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount)
                                attendance_bonus.append(attendance_bonus_amount)
                            elif attendance_bonus_list.benefit_type.which_percent =='gorss_without_benefit':
                                food=global_function.food_allowance(employee)
                                medical=global_function.medical_allowance(employee)
                                conveyance=global_function.conveyance_allowance(employee)
                                gross_without_benefit=employee.gross_salary-food-medical-conveyance   
                                attendance_bonus_amount=(gross_without_benefit*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount) 
                                attendance_bonus.append(attendance_bonus_amount)
                        elif attendance_bonus_list.benefit_type.is_percent == False:
                            attendance_bonus_amount=attendance_bonus_list.benefit_type.amount
                            attendance_bonus.append(attendance_bonus_amount)
                        attendance_bonus_all.append(attendance_bonus)
                        try:
                            bonus_conut=bonus_models.Bonus.objects.filter(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,employee__id =employee.employee.id,year=year,month=month,bonus_type='attendance_bouns')
                        except:
                            bonus_conut=False
                        if bonus_conut:
                            print('Sorry This Month attendance Bonus Alrady Exist')
                            # messages.success(request, 'Success: Sorry This Month attendance Bonus Alrady Exist!!')
                        else:
                            create_bonus=bonus_models.Bonus.objects.create(
                                employee=employee.employee,employee_name=employee.employee.name_en,amount=attendance_bonus_amount,bonus_type='attendance_bouns',month=month,mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year
                            )
                    page = request.GET.get('page', 1)
                    paginator = Paginator( attendance_bonus_all, 100)
                    try:
                        attendance_bonus_all = paginator.page(page)
                    except PageNotAnInteger:
                        attendance_bonus_all = paginator.page(1)
                    except EmptyPage:
                        attendance_bonus_all = paginator.page(paginator.num_pages)

                    context = {
                        'attendance_bonus_all':attendance_bonus_all,
                        'form': form
                    }
                    return render(request,'payroll/attendance_bonus/index.html',context)
            else:
                form = atttendance_bonus_forms.SuperUserAttendanceBonusForm()
                context={
                    'form': form
                }
            return render(request,'payroll/attendance_bonus/index.html',context)
        
        elif request.user.user_type=='Mother_Organization_admin':
            
            if request.method == 'POST':
                form = atttendance_bonus_forms.MotherUserAttendanceBonusForm(request.POST)
                if form.is_valid():
                    mother_organization_id=request.user.mother_organization_id
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    year=form.cleaned_data['year']
                    month=form.cleaned_data['month']
                    employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,year=year,month=month,late_time=0,absent_day=0,cl=0,ml=0,ol=0,el=0,sl=0,ul=0)
                    attendance_bonus_all=[]
                    for employee in employee_list:
                        attendance_bonus=[]
                        attendance_bonus.append(employee)
                        attendance_bonus.append(employee.employee.designation)
                        attendance_bonus_list=benefites_models.Benefits.objects.get(mother_organization__id = request.user.mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,designation=employee.employee.designation,benefit_type__name='attendence_bouns')
                        if attendance_bonus_list.benefit_type.is_percent == True:
                            if attendance_bonus_list.benefit_type.which_percent=='gross':
                                attendance_bonus_amount=(employee.gross_salary*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount)
                                attendance_bonus.append(attendance_bonus_amount)
                            elif attendance_bonus_list.benefit_type.which_percent=='basic':
                                basic=global_function.basic_calculation(employee)
                                if basic == -1:
                                    basic=0
                                attendance_bonus_amount=(basic*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount)
                                attendance_bonus.append(attendance_bonus_amount)
                            elif attendance_bonus_list.benefit_type.which_percent =='gorss_without_benefit':
                                food=global_function.food_allowance(employee)
                                medical=global_function.medical_allowance(employee)
                                conveyance=global_function.conveyance_allowance(employee)
                                gross_without_benefit=employee.gross_salary-food-medical-conveyance   
                                attendance_bonus_amount=(gross_without_benefit*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount) 
                                attendance_bonus.append(attendance_bonus_amount)
                        elif attendance_bonus_list.benefit_type.is_percent == False:
                            attendance_bonus_amount=attendance_bonus_list.benefit_type.amount
                            attendance_bonus.append(attendance_bonus_amount)
                        attendance_bonus_all.append(attendance_bonus)
                        try:
                            bonus_conut=bonus_models.Bonus.objects.filter(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,employee__id =employee.employee.id,year=year,month=month,bonus_type='attendance_bouns')
                        except:
                            bonus_conut=False
                        if bonus_conut:
                            print('Sorry This Month attendance Bonus Alrady Exist')
                            # messages.success(request, 'Success: Sorry This Month attendance Bonus Alrady Exist!!')
                        else:
                            create_bonus=bonus_models.Bonus.objects.create(
                                employee=employee.employee,employee_name=employee.employee.name_en,amount=attendance_bonus_amount,bonus_type='attendance_bouns',month=month,mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year
                            )
                    page = request.GET.get('page', 1)
                    paginator = Paginator( attendance_bonus_all, 100)
                    try:
                        attendance_bonus_all = paginator.page(page)
                    except PageNotAnInteger:
                        attendance_bonus_all = paginator.page(1)
                    except EmptyPage:
                        attendance_bonus_all = paginator.page(paginator.num_pages)

                    context = {
                        'attendance_bonus_all':attendance_bonus_all,
                        'form': form
                    }
                    return render(request,'payroll/attendance_bonus/index.html',context)
            else:
                form = atttendance_bonus_forms.MotherUserAttendanceBonusForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context={
                    'form': form
                }
            return render(request,'payroll/attendance_bonus/index.html',context)
        elif request.user.user_type== 'Sister_Organization_admin':
                
            if request.method == 'POST':
                form = atttendance_bonus_forms.SisterUserAttendanceBonusForm(request.POST)
                if form.is_valid():
                    mother_organization_id=request.user.mother_organization_id
                    sister_organization_id = request.user.sister_organization_id,
                    branch_id = form.cleaned_data['branch']
                    year=form.cleaned_data['year']
                    month=form.cleaned_data['month']
                    employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id, branch__id = branch_id.id,year=year,month=month,late_time=0,absent_day=0,cl=0,ml=0,ol=0,el=0,sl=0,ul=0)
                    attendance_bonus_all=[]
                    for employee in employee_list:
                        attendance_bonus=[]
                        attendance_bonus.append(employee)
                        attendance_bonus.append(employee.employee.designation)
                        attendance_bonus_list=benefites_models.Benefits.objects.get(mother_organization__id = request.user.mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id.id,designation=employee.employee.designation,benefit_type__name='attendence_bouns')
                        if attendance_bonus_list.benefit_type.is_percent == True:
                            if attendance_bonus_list.benefit_type.which_percent=='gross':
                                attendance_bonus_amount=(employee.gross_salary*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount)
                                attendance_bonus.append(attendance_bonus_amount)
                            elif attendance_bonus_list.benefit_type.which_percent=='basic':
                                basic=global_function.basic_calculation(employee)
                                if basic == -1:
                                    basic=0
                                attendance_bonus_amount=(basic*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount)
                                attendance_bonus.append(attendance_bonus_amount)
                            elif attendance_bonus_list.benefit_type.which_percent =='gorss_without_benefit':
                                food=global_function.food_allowance(employee)
                                medical=global_function.medical_allowance(employee)
                                conveyance=global_function.conveyance_allowance(employee)
                                gross_without_benefit=employee.gross_salary-food-medical-conveyance   
                                attendance_bonus_amount=(gross_without_benefit*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount) 
                                attendance_bonus.append(attendance_bonus_amount)
                        elif attendance_bonus_list.benefit_type.is_percent == False:
                            attendance_bonus_amount=attendance_bonus_list.benefit_type.amount
                            attendance_bonus.append(attendance_bonus_amount)
                        attendance_bonus_all.append(attendance_bonus)
                        try:
                            bonus_conut=bonus_models.Bonus.objects.filter(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,employee__id =employee.employee.id,year=year,month=month,bonus_type='attendance_bouns')
                        except:
                            bonus_conut=False
                        if bonus_conut:
                            print('Sorry This Month attendance Bonus Alrady Exist')
                            # messages.success(request, 'Success: Sorry This Month attendance Bonus Alrady Exist!!')
                        else:
                            create_bonus=bonus_models.Bonus.objects.create(
                                employee=employee.employee,employee_name=employee.employee.name_en,amount=attendance_bonus_amount,bonus_type='attendance_bouns',month=month,mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year
                            )
                    page = request.GET.get('page', 1)
                    paginator = Paginator( attendance_bonus_all, 100)
                    try:
                        attendance_bonus_all = paginator.page(page)
                    except PageNotAnInteger:
                        attendance_bonus_all = paginator.page(1)
                    except EmptyPage:
                        attendance_bonus_all = paginator.page(paginator.num_pages)

                    context = {
                        'attendance_bonus_all':attendance_bonus_all,
                        'form': form
                    }
                    return render(request,'payroll/attendance_bonus/index.html',context)
            else:
                form = atttendance_bonus_forms.SisterUserAttendanceBonusForm()
                form.fields['branch'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')
                context={
                    'form': form
                }
            return render(request,'payroll/attendance_bonus/index.html',context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = atttendance_bonus_forms.AttendanceBonusForm(request.POST)
                if form.is_valid():
                    mother_organization_id=request.user.mother_organization_id
                    sister_organization_id = request.user.sister_organization_id,
                    branch_id = request.user.branch_id
                    year=form.cleaned_data['year']
                    month=form.cleaned_data['month']
                    employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id, branch__id = branch_id,year=year,month=month,late_time=0,absent_day=0,cl=0,ml=0,ol=0,el=0,sl=0,ul=0)
                    attendance_bonus_all=[]
                    for employee in employee_list:
                        attendance_bonus=[]
                        attendance_bonus.append(employee)
                        attendance_bonus.append(employee.employee.designation)
                        attendance_bonus_list=benefites_models.Benefits.objects.get(mother_organization__id = request.user.mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id,designation=employee.employee.designation,benefit_type__name='attendence_bouns')
                        if attendance_bonus_list.benefit_type.is_percent == True:
                            if attendance_bonus_list.benefit_type.which_percent=='gross':
                                attendance_bonus_amount=(employee.gross_salary*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount)
                                attendance_bonus.append(attendance_bonus_amount)
                            elif attendance_bonus_list.benefit_type.which_percent=='basic':
                                basic=global_function.basic_calculation(employee)
                                if basic == -1:
                                    basic=0
                                attendance_bonus_amount=(basic*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount)
                                attendance_bonus.append(attendance_bonus_amount)
                            elif attendance_bonus_list.benefit_type.which_percent =='gorss_without_benefit':
                                food=global_function.food_allowance(employee)
                                medical=global_function.medical_allowance(employee)
                                conveyance=global_function.conveyance_allowance(employee)
                                gross_without_benefit=employee.gross_salary-food-medical-conveyance   
                                attendance_bonus_amount=(gross_without_benefit*attendance_bonus_list.benefit_type.how_much)/100
                                attendance_bonus_amount=round(attendance_bonus_amount) 
                                attendance_bonus.append(attendance_bonus_amount)
                        elif attendance_bonus_list.benefit_type.is_percent == False:
                            attendance_bonus_amount=attendance_bonus_list.benefit_type.amount
                            attendance_bonus.append(attendance_bonus_amount)
                        attendance_bonus_all.append(attendance_bonus)
                        try:
                            bonus_conut=bonus_models.Bonus.objects.filter(mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,employee__id =employee.employee.id,year=year,month=month,bonus_type='attendance_bouns')
                        except:
                            bonus_conut=False
                        if bonus_conut:
                            print('Sorry This Month attendance Bonus Alrady Exist')
                            # messages.success(request, 'Success: Sorry This Month attendance Bonus Alrady Exist!!')
                        else:
                            create_bonus=bonus_models.Bonus.objects.create(
                                employee=employee.employee,employee_name=employee.employee.name_en,amount=attendance_bonus_amount,bonus_type='attendance_bouns',month=month,mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year
                            )
                    page = request.GET.get('page', 1)
                    paginator = Paginator( attendance_bonus_all, 100)
                    try:
                        attendance_bonus_all = paginator.page(page)
                    except PageNotAnInteger:
                        attendance_bonus_all = paginator.page(1)
                    except EmptyPage:
                        attendance_bonus_all = paginator.page(paginator.num_pages)

                    context = {
                        'attendance_bonus_all':attendance_bonus_all,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'payroll/attendance_bonus/index.html',context)
            else:
                form = atttendance_bonus_forms.AttendanceBonusForm()
                # form.fields['branch'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')
                context={
                    'form': form,
                    'notification':notification,
                }
            return render(request,'payroll/attendance_bonus/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


def search_attendance_bonus_view(request):
    if request.user.is_superuser == True:
        attendance_bonus= request.GET.get('attendance_bonus')
        attendance_bonus_list=bonus_models.Bonus.objects.filter(employee_name__icontains=attendance_bonus,bonus_type='attendance_bonus')|bonus_models.Bonus.objects.filter(employee__designation__name_en__icontains=attendance_bonus,bonus_type='attendance_bonus')|bonus_models.Bonus.objects.filter(amount__icontains=attendance_bonus,bonus_type='attendance_bonus')
    elif request.user.user_type == 'Mother_Organization_admin': 
        attendance_bonus= request.GET.get('attendance_bonus')
        attendance_bonus_list=bonus_models.Bonus.objects.filter(employee_name__icontains=attendance_bonus,bonus_type='attendance_bonus',mother_organization=request.user.mother_organization)|bonus_models.Bonus.objects.filter(employee__designation__name_en__icontains=attendance_bonus,bonus_type='attendance_bonus',mother_organization=request.user.mother_organization)|bonus_models.Bonus.objects.filter(amount__icontains=attendance_bonus,bonus_type='attendance_bonus',mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin': 
        attendance_bonus= request.GET.get('attendance_bonus')
        attendance_bonus_list=bonus_models.Bonus.objects.filter(employee_name__icontains=attendance_bonus,bonus_type='attendance_bonus',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|bonus_models.Bonus.objects.filter(employee__designation__name_en__icontains=attendance_bonus,bonus_type='attendance_bonus',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|bonus_models.Bonus.objects.filter(amount__icontains=attendance_bonus,bonus_type='attendance_bonus',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular': 
        attendance_bonus= request.GET.get('attendance_bonus')
        attendance_bonus_list=bonus_models.Bonus.objects.filter(employee_name__icontains=attendance_bonus,bonus_type='attendance_bonus',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|bonus_models.Bonus.objects.filter(employee__designation__name_en__icontains=attendance_bonus,bonus_type='attendance_bonus',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|bonus_models.Bonus.objects.filter(amount__icontains=attendance_bonus,bonus_type='attendance_bonus',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)   
    return render(request, 'payroll/attendance_bonus/search.html', {'attendance_bonus_list':attendance_bonus_list })