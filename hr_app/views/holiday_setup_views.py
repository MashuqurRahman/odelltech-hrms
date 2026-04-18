from django.shortcuts import render,redirect, get_object_or_404
from django.http import HttpResponse
import pandas as pd
import datetime
import calendar
from django import forms
from django.contrib.auth.decorators import login_required
from ..models import holiday_setup_models
from django.http import JsonResponse
from ..forms import holiday_forms,global_forms
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..views import global_function
from permission_app.views.permission_function import has_permissions
@login_required
def holiday_setup_index(request):
  notification=global_function.notifications(request)
  user_permission_list = has_permissions(request)
  if 'holiday_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    year=datetime.datetime.now().year
    forloop_iterator=[]
    for i in range(year-10,year+1):
      forloop_iterator.append(i)
    
    if request.user.is_superuser==True:
      if request.method=='POST':
        form = holiday_forms.SuperUserHolidayForms(request.POST)
        if form.is_valid():
          mother_organization_id=form.cleaned_data['mother_organization']
          sister_organization_id=form.cleaned_data['sister_organization']
          branch_id=form.cleaned_data['branch']
        date_list=request.POST.getlist('date')

        full_data = request.POST
        
        for item in date_list:
          if request.POST[item] !='':
            continue
          else:
            messages.error(request, f'Please Input Description !!')
            return HttpResponseRedirect(reverse('holiday_update_index'))
        
        for item in date_list:
          if request.POST[item] !='':
            date_str=item.split('-')
            date = datetime.datetime(int(date_str[2]),int(date_str[1]),int(date_str[0])).date()
            if holiday_setup_models.Holidays.objects.filter(date=date,mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id).exists() is not True:
              holiday_setup_models.Holidays.objects.create(date=date,description=request.POST[item],mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id)

        # return redirect('holiday_update_index')
        messages.success(request, 'Holiday created !!')
        return HttpResponseRedirect(reverse('holiday_update_index'))
      else:
        if request.user.is_superuser==True:
          form = holiday_forms.SuperUserHolidayForms()
          
    if request.user.user_type=='Mother_Organization_admin':  
      if request.method=='POST':
        form = holiday_forms.MotherUserHolidayForms(request.POST)

        if form.is_valid():
          mother_organization_id=request.user.mother_organization
          sister_organization_id=form.cleaned_data['sister_organization']
          branch_id=form.cleaned_data['branch']
        date_list=request.POST.getlist('date')

        full_data = request.POST
        for item in date_list:
          if request.POST[item] !='':
            date_str=item.split('-')
            date = datetime.datetime(int(date_str[2]),int(date_str[1]),int(date_str[0])).date()
            if holiday_setup_models.Holidays.objects.filter(date=date,mother_organization__id=mother_organization_id.id).exists() is not True:
              holiday_setup_models.Holidays.objects.create(date=date,description=request.POST[item],mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id)
            else:
              continue
            
          else:
            continue

        # return redirect('holiday_update_index')
        messages.success(request, 'Holiday created !!')
        return HttpResponseRedirect(reverse('holiday_update_index'))
      else:
        if request.user.user_type=='Mother_Organization_admin':
          form = holiday_forms.MotherUserHolidayForms()
          form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
          
    if request.user.user_type=='Sister_Organization_admin': 
      if request.method=='POST':
        form = holiday_forms.SisterUserHolidayForms(request.POST)

        if form.is_valid():
          mother_organization_id=request.user.mother_organization
          print('mother_organization_id',mother_organization_id.id)
          sister_organization_id=request.user.sister_organization
          branch_id=form.cleaned_data['branch']
        date_list=request.POST.getlist('date')

        full_data = request.POST
        for item in date_list:
          if request.POST[item] !='':
            date_str=item.split('-')
            date = datetime.datetime(int(date_str[2]),int(date_str[1]),int(date_str[0])).date()
            if holiday_setup_models.Holidays.objects.filter(date=date,mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id).exists() is not True:
              holiday_setup_models.Holidays.objects.create(date=date,description=request.POST[item],mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id)
            else:
              continue
            
          else:
            continue

        # return redirect('holiday_update_index')
        messages.success(request, 'Holiday created !!')
        return HttpResponseRedirect(reverse('holiday_update_index'))
      else:
        if request.user.user_type=='Sister_Organization_admin':
          form = holiday_forms.SisterUserHolidayForms()
          form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')
      # return render(request,'hr_app/holiday_setup/index.html',{'form':form})
    if request.user.user_type=='Regular'or request.user.user_type =='Branch':
      if request.method=='POST':
        mother_organization_id=request.user.mother_organization
        sister_organization_id=request.user.sister_organization
        branch_id=request.user.branch
        date_list=request.POST.getlist('date')

        full_data = request.POST
        for item in date_list:
          if request.POST[item] !='':
            date_str=item.split('-')
            date = datetime.datetime(int(date_str[2]),int(date_str[1]),int(date_str[0])).date()
            if holiday_setup_models.Holidays.objects.filter(date=date,mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id).exists() is not True:
              holiday_setup_models.Holidays.objects.create(date=date,description=request.POST[item],mother_organization=mother_organization_id,sister_organization=sister_organization_id,branch=branch_id)
            else:
              continue
            
          else:
            continue

        # return redirect('holiday_update_index')
        messages.success(request, 'Holiday created !!')
        return HttpResponseRedirect(reverse('holiday_update_index'))
    year=datetime.datetime.now().year
    month_list=[]
    
    for month in range(1,13):
          days_in_month=pd.Timestamp(year,month, 1).days_in_month
          day_list=[]
          for i in range(1,days_in_month+1):
            day_name_list=[]
            date =str('{}-{}-{}'.format(year,month,i))
            day_name=pd.Timestamp(date).day_name()
            date =str('{}-{}-{}'.format(i,month,year))
            day_name_list.append(date)
            day_name_list.append(day_name)
            day_list.append(day_name_list)
          month_list.append(day_list) 
    year_dict={
      'January':month_list[0],
      'February':month_list[1],
      'March':month_list[2],
      'April':month_list[3],
      'May':month_list[4],
      'June':month_list[5],
      'July':month_list[6],
      'August':month_list[7],
      'September':month_list[8],
      'October':month_list[9],
      'November':month_list[10],
      'December':month_list[11],  
        
      }
    if request.user.is_superuser==True or request.user.user_type=='Mother_Organization_admin'or request.user.user_type=='Sister_Organization_admin':
      return render(request,'hr_app/holiday_setup/index.html',{'year_dict':year_dict,'forloop_iterator':forloop_iterator,'form':form,'user_permission_list': user_permission_list })
    if request.user.user_type=='Regular'or request.user.user_type =='Branch' :
      return render(request,'hr_app/holiday_setup/index.html',{'year_dict':year_dict,'forloop_iterator':forloop_iterator,'notification':notification,'user_permission_list': user_permission_list })
  else:
    return render(request, 'permission_app/permission_denied/index.html')
#ajax call 

def ajax_calender_call(request):
    if request.GET.get('year') is None:
      year=2020
    else:
      year=int(request.GET.get('year'))
    month_list=[]
    for month in range(1,13):
          days_in_month=pd.Timestamp(year,month, 1).days_in_month
          day_list=[]
          for i in range(1,days_in_month+1):
            day_name_list=[]
            date=str('{}-{}-{}'.format(year,month,i))
            day_name=pd.Timestamp(date).day_name()
            date=str('{}-{}-{}'.format(i,month,year))
            day_name_list.append(date)
            day_name_list.append(day_name)
            day_list.append(day_name_list)
          month_list.append(day_list) 
    year_dict={
      'January':month_list[0],
      'February':month_list[1],
      'March':month_list[2],
      'April':month_list[3],
      'May':month_list[4],
      'June':month_list[5],
      'July':month_list[6],
      'August':month_list[7],
      'September':month_list[8],
      'October':month_list[9],
      'November':month_list[10],
      'December':month_list[11],
    } 
    return render(request,'hr_app/holiday_setup/calender_search.html',{'year_dict': year_dict})


@login_required
def holiday_setup_update(request,year,pk):
  notification=global_function.notifications(request)
  user_permission_list = has_permissions(request)
  if 'holiday_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    if year is None:
        year=2021
    else:
      year=year
    id=pk
    branch=branch_models.Branches.objects.get(id=id)
    try:
      holiday_list=holiday_setup_models.Holidays.objects.filter(branch=branch,date__year=year)
    except:
      holiday_list=[]
    
    if request.method=='POST':
        date_list=request.POST.getlist('date')
        full_data = request.POST
        
        datetime_objects_list=[]
        for holiday in holiday_list:
          if holiday.date not in date_list:
            holiday_delete=holiday_setup_models.Holidays.objects.filter(branch=branch,date=holiday.date)
            holiday_delete.delete()
            # print('date',date,'deleted')
        for item in date_list:
          if request.POST[item] !='':
            temp_date=item
            date_str=item.split('-')
            date = datetime.datetime(int(date_str[2]),int(date_str[1]),int(date_str[0])).date()
            datetime_objects_list.append(date)
          
            if temp_date in date_list and holiday_setup_models.Holidays.objects.filter(date=date,branch=branch).exists():
                holiday_setup_models.Holidays.objects.filter(date=date).update(mother_organization=branch.mother_organization,sister_organization=branch.sister_organization,branch=branch,date=date,description=request.POST[item])
            else:
              holiday_setup_models.Holidays.objects.create(mother_organization=branch.mother_organization,sister_organization=branch.sister_organization,branch=branch,date=date,description=request.POST[item])
          else:
            continue
          # return redirect('holiday_update_index')
        messages.success(request, 'Holiday was updated')
        return HttpResponseRedirect(reverse('holiday_update_index'))
            
        date_db=holiday_setup_models.Holidays.objects.filter(date__year=year,branch=pk).values('date')
        date_db_list=[]
        for item in date_db:
          date_db_list.append(item['date'])
    
        if len(datetime_objects_list)<len(date_db_list):
          diff_list=set(date_db_list)- set(datetime_objects_list)
        
    month_list=[]   
    for month in range(1,13):
            days_in_month=pd.Timestamp(year,month, 1).days_in_month
            day_list=[]
            for i in range(1,days_in_month+1):
              day_name_list=[]
              date =str('{}-{}-{}'.format(year,month,i))
              day_name=pd.Timestamp(date).day_name()
              date =str('{}-{}-{}'.format(i,month,year))
              day_name_list.append(date)
              day_name_list.append(day_name)
              day_list.append(day_name_list)
            month_list.append(day_list) 
    year_dict={
        'January':month_list[0],
        'February':month_list[1],
        'March':month_list[2],
        'April':month_list[3],
        'May':month_list[4],
        'June':month_list[5],
        'July':month_list[6],
        'August':month_list[7],
        'September':month_list[8],
        'October':month_list[9],
        'November':month_list[10],
        'December':month_list[11],
      }
    holiday=holiday_setup_models.Holidays.objects.filter(date__year=year,branch=pk)
    holiday_list=[]
    holiday_description_list=[]
    holiday_dict={}
    for i in holiday:
      temp=[]
      date=i.date

      date_str='{}-{}-{}'.format(date.day,date.month,date.year)
      holiday_dict[ '{}'.format(date_str)]= date_str
      holiday_dict['{}-des'.format(date_str)]= i.description

    return render(request,'hr_app/holiday_setup/update.html',{'year_dict':year_dict,'holiday_list': holiday_list, 'holiday_dict':holiday_dict,'notification':notification,'user_permission_list': user_permission_list})
  else:
    return render(request, 'permission_app/permission_denied/index.html')
  
 
def holiday_setup_update_index(request):
  user_permission_list = has_permissions(request)
  if 'holiday_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    if request.user.is_superuser == True:

      if request.method == 'POST':
        form = holiday_forms.SuperUserSearchForms(request.POST)
        if form.is_valid():
          mother_organization_id = form.cleaned_data['mother_organization']
          sister_organization_id = form.cleaned_data['sister_organization']
          branch_id = form.cleaned_data['branch']
          year=[]
          holiday_year=holiday_setup_models.Holidays.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
          for date in holiday_year:
            temp=[]
            temp.append(date.mother_organization)
            temp.append(date.sister_organization)
            temp.append(date.branch)
            temp.append((date.date).year)
            
            year.append(temp)
          year_set=set(map(tuple,year))
          year=map(list,year_set)
          year=list(year)
          context = {
              'year':year,
              'form': form
          }
          return render(request,'hr_app/holiday_setup/holiday_setup_index.html',context)
      else:
        form = holiday_forms.SuperUserSearchForms()
        context={
          'form': form
          }
      return render(request,'hr_app/holiday_setup/holiday_setup_index.html',context)
    
    elif request.user.user_type=='Mother_Organization_admin':
      if request.method == 'POST':
        form = holiday_forms.MotherUserSearchForms(request.POST)
        notification=global_function.notifications(request)
        if form.is_valid():
          sister_organization_id = form.cleaned_data['sister_organization']
          branch_id = form.cleaned_data['branch']
          year=[]
          holiday_year=holiday_setup_models.Holidays.objects.filter(mother_organization=request.user.mother_organization,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
          for date in holiday_year:
            temp=[]
            temp.append(date.mother_organization)
            temp.append(date.sister_organization)
            temp.append(date.branch)
            temp.append((date.date).year)
            
            year.append(temp)
          year_set=set(map(tuple,year))
          year=map(list,year_set)
          year=list(year)
          context = {
              'year':year,
              'form': form,
          }
          return render(request,'hr_app/holiday_setup/holiday_setup_index.html',context)
      else:
        form = holiday_forms.MotherUserSearchForms()
        notification=global_function.notifications(request)
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
        context={
          'form': form,
          }
      return render(request,'hr_app/holiday_setup/holiday_setup_index.html',context)
    elif request.user.user_type == 'Sister_Organization_admin':

      if request.method == 'POST':
        form = holiday_forms.SisterUserSearchForms(request.POST)
        notification=global_function.notifications(request)
        if form.is_valid():
          branch_id = form.cleaned_data['branch']
          year=[]
          holiday_year=holiday_setup_models.Holidays.objects.filter(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=branch_id)
          for date in holiday_year:
            temp=[]
            temp.append(date.mother_organization)
            temp.append(date.sister_organization)
            temp.append(date.branch)
            temp.append((date.date).year)
            
            year.append(temp)
          year_set=set(map(tuple,year))
          year=map(list,year_set)
          year=list(year)
          context = {
              'year':year,
              'form': form
          }
          return render(request,'hr_app/holiday_setup/holiday_setup_index.html',context)
      else:
        form = holiday_forms.SisterUserSearchForms()
        notification=global_function.notifications(request)
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')
        context={
          'form': form,
          }
      return render(request,'hr_app/holiday_setup/holiday_setup_index.html',context)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
      notification=global_function.notifications(request)
      year=[]
      holiday_year=holiday_setup_models.Holidays.objects.filter(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
      for date in holiday_year:
        temp=[]
        temp.append(date.mother_organization)
        temp.append(date.sister_organization)
        temp.append(date.branch)
        temp.append((date.date).year)
        year.append(temp)
      year_set=set(map(tuple,year))
      year=map(list,year_set)
      year=list(year)
      return render (request,'hr_app/holiday_setup/holiday_setup_index.html',{'year':year,'notification':notification,'user_permission_list': user_permission_list})
  else:
    return render(request, 'permission_app/permission_denied/index.html')
    




def holiday_index(request):
  user_permission_list = has_permissions(request)
  if 'holiday_view' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    year=datetime.datetime.now().year
    if request.user.is_superuser == True:

      if request.method == 'POST':
        form = holiday_forms.SuperUserSearchForms(request.POST)
        if form.is_valid():
          mother_organization_id = form.cleaned_data['mother_organization']
          sister_organization_id = form.cleaned_data['sister_organization']
          branch_id = form.cleaned_data['branch']
          holiday=holiday_setup_models.Holidays.objects.filter(date__year=year,mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).order_by('id')
          context = {
              'holiday':holiday,
              'form': form
          }
          return render(request,'hr_app/holiday_setup/index/index.html',context)
      else:
        form = holiday_forms.SuperUserSearchForms()
        context={
          'form': form
          }
      return render(request,'hr_app/holiday_setup/index/index.html',context)
    if request.user.user_type =='Mother_Organization_admin':
      if request.method == 'POST':
        form = holiday_forms.MotherUserSearchForms(request.POST)
        if form.is_valid():
          sister_organization_id = form.cleaned_data['sister_organization']
          branch_id = form.cleaned_data['branch']
          holiday=holiday_setup_models.Holidays.objects.filter(date__year=year,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).order_by('id')
          context = {
              'holiday':holiday,
              'form': form
          }
          return render(request,'hr_app/holiday_setup/index/index.html',context)
      else:
        form = holiday_forms.MotherUserSearchForms()
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
        context={
          'form': form
          }
      return render(request,'hr_app/holiday_setup/index/index.html',context)
    if request.user.user_type=='Sister_Organization_admin':

      if request.method == 'POST':
        form = holiday_forms.SisterUserSearchForms(request.POST)
        if form.is_valid():
          branch_id = form.cleaned_data['branch']
          holiday=holiday_setup_models.Holidays.objects.filter(date__year=year, branch__id = branch_id.id).order_by('id')
          context = {
              'holiday':holiday,
              'form': form
          }
          return render(request,'hr_app/holiday_setup/index/index.html',context)
      else:
        form = holiday_forms.SisterUserSearchForms()
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id).order_by('name_en')
        context={
          'form': form
          }
      return render(request,'hr_app/holiday_setup/index/index.html',context)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
      notification=global_function.notifications(request)
      holiday=holiday_setup_models.Holidays.objects.filter(date__year=year, branch=request.user.branch).order_by('id')
      context = {
          'holiday':holiday,
          'notification':notification,
          'user_permission_list': user_permission_list
          }
      return render(request,'hr_app/holiday_setup/index/index.html',context)
  else:
    return render(request, 'permission_app/permission_denied/index.html')
  
    
  
def holiday_delete_view(request,year):
  user_permission_list = has_permissions(request)
  if 'holiday_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
  
    selected_holiday = holiday_setup_models.Holidays.objects.filter(date__year=year).delete()
    messages.success(request, 'holiday deleted !!')
    return HttpResponseRedirect(reverse('holiday_update_index'))
  else:
    return render(request, 'permission_app/permission_denied/index.html')

