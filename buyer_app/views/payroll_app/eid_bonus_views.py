from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models,sister_organization_models
from payroll_app.models import payroll_models,benefites_models,bonus_models
from hr_app.models import employee_models
from payroll_app.forms import payroll_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
# from hr_app.forms import global_forms
from django.core.paginator import Paginator, EmptyPage,PageNotAnInteger
from django.urls import reverse
from payroll_app.forms import global_forms,atttendance_bonus_forms,eid_bonus_forms
from django.contrib import messages
from django.http import HttpResponseRedirect
from buyer_app.views.payroll_app import global_function
from django.core.exceptions import ObjectDoesNotExist
from permission_app.views.permission_function import has_permissions

@login_required 
def eid_bonus_index_view(request):
    user_permission_list = has_permissions(request)
    if 'Eid_bonus' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.is_superuser == True:
            
            if request.method == 'POST':
                form = eid_bonus_forms.SuperUserEidBonusForm(request.POST)
                date_form=eid_bonus_forms.EidBonusDateForm(request.POST)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    eid_name=date_form.cleaned_data['eid_name']
                    process=date_form.cleaned_data['process']
                    if process=='is_percent':
                        process='Percentage'
                    elif process=='Amount':
                        process='Amount'
                        
                    which_percent=date_form.cleaned_data['which_percent']
                    how_much=date_form.cleaned_data['how_much']
                    amount=date_form.cleaned_data['amount']
                    category=date_form.cleaned_data['category']
                    month=date.month
                    year=date.year
                    employee_list=employee_models.Employees.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    employee_list_all=[]
                    for item in employee_list:
                        joining_date=item.joining_date
                        date_def=date-joining_date
                        employee_list=[]
                        if category=='0_89':
                            if date_def.days>=0 and date_def.days<=89:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='0_89',month=month,mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='90_179':
                            if date_def.days>=90 and date_def.days<=179:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='90_179',month=month,mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='180_364':
                            if date_def.days>=180 and date_def.days<=364:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='180_364',month=month,mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='365':
                            if date_def.days>=365:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='365',month=month,mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                        
                                    )
                    employee_list_all=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,month=month,bonus_type='eid_bouns',eid_name=eid_name,day=category)
                    print(employee_list_all)
                    context = {
                        'employee_list_all':employee_list_all,
                        'form': form,
                        'date_form':date_form
                    }
                    return render(request,'buyer_app/payroll_app/eid_bonus/index.html',context)
            else:
                form = eid_bonus_forms.SuperUserEidBonusForm()
                date_form=eid_bonus_forms.EidBonusDateForm()
                context={
                    'form': form,
                    'date_form':date_form
                }
                return render(request,'buyer_app/payroll_app/eid_bonus/index.html',context)
        elif request.user.user_type=='Mother_Organization_admin':
            if request.method == 'POST':
                form = eid_bonus_forms.MotherUserEidBonusForm(request.POST)
                date_form=eid_bonus_forms.EidBonusDateForm(request.POST)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization_id
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    eid_name=date_form.cleaned_data['eid_name']
                    process=date_form.cleaned_data['process']
                    if process=='is_percent':
                        process='Percentage'
                    elif process=='Amount':
                        process='Amount'
                        
                    which_percent=date_form.cleaned_data['which_percent']
                    how_much=date_form.cleaned_data['how_much']
                    amount=date_form.cleaned_data['amount']
                    category=date_form.cleaned_data['category']
                    month=date.month
                    year=date.year
                    employee_list=employee_models.Employees.objects.filter(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    employee_list_all=[]
                    for item in employee_list:
                        joining_date=item.joining_date
                        date_def=date-joining_date
                        employee_list=[]
                        if category=='0_89':
                            if date_def.days>=0 and date_def.days<=89:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='0_89',month=month,mother_organization_id=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='90_179':
                            if date_def.days>=90 and date_def.days<=179:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                        print(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='90_179',month=month,mother_organization_id=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='180_364':
                            if date_def.days>=180 and date_def.days<=364:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='180_364',month=month,mother_organization_id=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='365':
                            if date_def.days>=365:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='365',month=month,mother_organization_id=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                        
                                    )
                    employee_list_all=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,month=month,bonus_type='eid_bouns',eid_name=eid_name,day=category)
                    print(employee_list_all)
                    context = {
                        'employee_list_all':employee_list_all,
                        'form': form,
                        'date_form':date_form
                    }
                    return render(request,'buyer_app/payroll_app/eid_bonus/index.html',context)
            else:
                form = eid_bonus_forms.MotherUserEidBonusForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                date_form=eid_bonus_forms.EidBonusDateForm()
                context={
                    'form': form,
                    'date_form':date_form
                }
            return render(request,'buyer_app/payroll_app/eid_bonus/index.html',context)
        elif request.user.user_type=='Sister_Organization_admin':
            if request.method == 'POST':
                form = eid_bonus_forms.SisterUserEidBonusForm(request.POST)
                date_form=eid_bonus_forms.EidBonusDateForm(request.POST)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization_id
                    sister_organization_id = request.user.sister_organization_id
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    eid_name=date_form.cleaned_data['eid_name']
                    process=date_form.cleaned_data['process']
                    if process=='is_percent':
                        process='Percentage'
                    elif process=='Amount':
                        process='Amount'
                        
                    which_percent=date_form.cleaned_data['which_percent']
                    how_much=date_form.cleaned_data['how_much']
                    amount=date_form.cleaned_data['amount']
                    category=date_form.cleaned_data['category']
                    month=date.month
                    year=date.year
                    employee_list=employee_models.Employees.objects.filter(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id.id)
                    employee_list_all=[]
                    for item in employee_list:
                        joining_date=item.joining_date
                        date_def=date-joining_date
                        employee_list=[]
                        if category=='0_89':
                            if date_def.days>=0 and date_def.days<=89:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='0_89',month=month,mother_organization_id=mother_organization_id,sister_organization_id=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='90_179':
                            if date_def.days>=90 and date_def.days<=179:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                        print(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='90_179',month=month,mother_organization_id=mother_organization_id,sister_organization_id=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='180_364':
                            if date_def.days>=180 and date_def.days<=364:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='180_364',month=month,mother_organization_id=mother_organization_id,sister_organization_id=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='365':
                            if date_def.days>=365:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='365',month=month,mother_organization_id=mother_organization_id,sister_organization_id=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                        
                                    )
                    employee_list_all=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,year=year,month=month,bonus_type='eid_bouns',eid_name=eid_name,day=category)
                    print(employee_list_all)
                    context = {
                        'employee_list_all':employee_list_all,
                        'form': form,
                        'date_form':date_form
                    }
                    return render(request,'buyer_app/payroll_app/eid_bonus/index.html',context)
            else:
                form = eid_bonus_forms.SisterUserEidBonusForm()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')
                date_form=eid_bonus_forms.EidBonusDateForm()
                context={
                    'form': form,
                    'date_form':date_form
                }
            return render(request,'buyer_app/payroll_app/eid_bonus/index.html',context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            if request.method == 'POST':
                date_form=eid_bonus_forms.EidBonusDateForm(request.POST)
                if date_form.is_valid():
                    mother_organization_id = request.user.mother_organization_id
                    sister_organization_id = request.user.sister_organization_id
                    branch_id = request.user.branch_id
                    date=date_form.cleaned_data['date']
                    eid_name=date_form.cleaned_data['eid_name']
                    process=date_form.cleaned_data['process']
                    if process=='is_percent':
                        process='Percentage'
                    elif process=='Amount':
                        process='Amount'
                        
                    which_percent=date_form.cleaned_data['which_percent']
                    how_much=date_form.cleaned_data['how_much']
                    amount=date_form.cleaned_data['amount']
                    category=date_form.cleaned_data['category']
                    month=date.month
                    year=date.year
                    employee_list=employee_models.Employees.objects.filter(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id)
                    employee_list_all=[]
                    for item in employee_list:
                        joining_date=item.joining_date
                        date_def=date-joining_date
                        employee_list=[]
                        if category=='0_89':
                            if date_def.days>=0 and date_def.days<=89:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='0_89',month=month,mother_organization_id=mother_organization_id,sister_organization_id=sister_organization_id,branch_id=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='90_179':
                            if date_def.days>=90 and date_def.days<=179:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                        print(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='90_179',month=month,mother_organization_id=mother_organization_id,sister_organization_id=sister_organization_id,branch=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='180_364':
                            if date_def.days>=180 and date_def.days<=364:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='180_364',month=month,mother_organization_id=mother_organization_id,sister_organization_id=sister_organization_id,branch_id=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                                    )
                        elif category=='365':
                            if date_def.days>=365:
                                print(item.name_en)
                                basic=global_function.basic_calculation(item)
                                if basic == -1:
                                    basic=0
                                print(basic)
                                if process == 'Percentage':
                                    if which_percent=='gross':
                                        eid_bonus=(item.gross_salary*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent=='basic':
                                        eid_bonus=(basic*how_much)/100
                                        eid_bonus=round(eid_bonus)
                                    elif which_percent =='gorss_without_benefit':
                                        food=global_function.food_allowance(item)
                                        medical=global_function.medical_allowance(item)
                                        conveyance=global_function.conveyance_allowance(item)
                                        gross_without_benefit=item.gross_salary-food-medical-conveyance   
                                        eid_bonus=(gross_without_benefit*how_much)/100
                                        eid_bonus=round(eid_bonus)    
                                elif process == 'Amount':
                                    eid_bonus=amount
                                try:
                                    bonus_conut=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,employee__id = item.id,year=year,month=month,bonus_type='eid_bouns')
                                except:
                                    bonus_conut=False
                                if bonus_conut:
                                    # messages.success(request, 'Success: Sorry This Month Bonus Alrady Exist!!')
                                    print('djbhf')
                                else:
                                    create_bonus=bonus_models.Bonus.objects.create(
                                        employee=item,employee_name=item.name_en,amount=eid_bonus,bonus_type='eid_bouns',day='365',month=month,mother_organization_id=mother_organization_id,sister_organization_id=sister_organization_id,branch_id=branch_id,year=year,created_date=date,eid_name=eid_name,process=process,which_percent=which_percent,how_much=how_much
                        
                                    )
                    employee_list_all=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,year=year,month=month,bonus_type='eid_bouns',eid_name=eid_name,day=category)
                    print(employee_list_all)
                    context = {
                        'employee_list_all':employee_list_all,
                        'date_form':date_form,
                        'notification':notification,
                    }
                    return render(request,'buyer_app/payroll_app/eid_bonus/index.html',context)
            else:
                date_form=eid_bonus_forms.EidBonusDateForm()
                context={
                    'date_form':date_form,
                    'notification':notification,
                }
            return render(request,'buyer_app/payroll_app/eid_bonus/index.html',context)
    else:
         return render(request, 'permission_app/permission_denied/factory_index.html')


def search_eid_bonus_view(request):
    if request.user.is_superuser == True:
        eid_bonus= request.GET.get('eid_bonus')
        eid_bonus_list=bonus_models.Bonus.objects.filter(employee_name__icontains=eid_bonus,bonus_type='eid_bouns')|bonus_models.Bonus.objects.filter(employee__designation__name_en__icontains=eid_bonus,bonus_type='eid_bouns')|bonus_models.Bonus.objects.filter(amount__icontains=eid_bonus,bonus_type='eid_bouns')
    elif request.user.user_type == 'Mother_Organization_admin': 
        eid_bonus= request.GET.get('eid_bonus')
        eid_bonus_list=bonus_models.Bonus.objects.filter(employee_name__icontains=eid_bonus,bonus_type='eid_bouns',mother_organization=request.user.mother_organization)|bonus_models.Bonus.objects.filter(employee__designation__name_en__icontains=eid_bonus,bonus_type='eid_bouns',mother_organization=request.user.mother_organization)|bonus_models.Bonus.objects.filter(amount__icontains=eid_bonus,bonus_type='eid_bouns',mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin': 
        eid_bonus= request.GET.get('eid_bonus')
        eid_bonus_list=bonus_models.Bonus.objects.filter(employee_name__icontains=eid_bonus,bonus_type='eid_bouns',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|bonus_models.Bonus.objects.filter(employee__designation__name_en__icontains=eid_bonus,bonus_type='eid_bouns',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|bonus_models.Bonus.objects.filter(amount__icontains=eid_bonus,bonus_type='eid_bouns',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular': 
        eid_bonus= request.GET.get('eid_bonus')
        eid_bonus_list=bonus_models.Bonus.objects.filter(employee_name__icontains=eid_bonus,bonus_type='eid_bouns',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|bonus_models.Bonus.objects.filter(employee__designation__name_en__icontains=eid_bonus,bonus_type='eid_bouns',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|bonus_models.Bonus.objects.filter(amount__icontains=eid_bonus,bonus_type='eid_bouns',mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)   
    return render(request, 'payroll/eid_bonus/search.html', {'eid_bonus_list':eid_bonus_list })






@login_required
def eid_bonus_delete_view(request):
    user_permission_list = has_permissions(request)
    if 'Eid_bonus' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        try:
            eid_bonus_sheets = request.POST.getlist('eid_bonus_list')
            print('request.post', request.POST)
            for eid_bonus in eid_bonus_sheets :
                eid_bonus_sheet = get_object_or_404(bonus_models.Bonus, id = int(eid_bonus))   
                eid_bonus_sheet.delete()
            messages.success(request, 'Eid Bonus is Deleted')
            return redirect('eid-bonus-index')
        except:
            messages.error(request, 'Eid Bonus is not possible')
            return HttpResponseRedirect(reverse('eid-bonus-index'))
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html')