from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from sample_app.models import sample_models, sample_size_quantity_models, sample_department_models, fabric_samples_models, accessory_samples_models, wash_sample_models, embroidery_sample_models, print_sample_models,sample_user_management_models,sample_section_models
import datetime
from django.utils import timezone
today = timezone.now().date()
import datetime
import calendar
import pandas
import pandas as pd

@login_required
def sample_dashboard_view(request):
    if request.user.is_superuser == True:
        requistion=sample_models.Samples.objects.filter(sample_status_sample_end='pending',sample_section=None).count()
        submissions=sample_models.Samples.objects.filter(sample_status_sample_end='submitted',sample_submission_date = today).count()
        pending=sample_models.Samples.objects.all().exclude(sample_status_sample_end='submitted').exclude(sample_section=None).count()
        sample_section_obj=sample_section_models.SampleSections.objects.all()
        current_day = datetime.datetime.now().day
        print('current_day',current_day)
        production_summary=[]
        for sample_section in sample_section_obj:
            summary=[]
            current_year=datetime.datetime.now().year
            current_month = datetime.datetime.now().month
            num_days = calendar.monthrange(current_year, current_month)[1]
            days=[]
            for i in range(1,num_days+1):
                new_date=today.replace(day=i)
                planned_submission_total=sample_models.Samples.objects.filter(planned_submission_date=new_date,sample_section=sample_section).count()
                actual_submission_total=sample_models.Samples.objects.filter(actual_submission_date=new_date,sample_section=sample_section).count()
                temp=[i,actual_submission_total,planned_submission_total]

                days.append(temp)
            count=0
            # print(days)
            day_list=[]
            temp=[]
            iteration =int(num_days/7)
            count=0
            extra=num_days%7
            for i in range(1,iteration+1):
                temp=[]
                temp_dict={}
                for j in range(1,8):
                    temp.append(days[count])
                    count+=1
                day_list.append(temp)
            temp=[]
            for i in range(count,count+extra):
                temp.append(days[i])
            day_list.append(temp)
            month_list=[]
            for i in range(1,8):
                day_name_list=[]
                date=str('{}-{}-{}'.format(current_year,current_month,i))
                day_name=pd.Timestamp(date).day_name()
                date=str('{}-{}-{}'.format(i,current_month,current_year))
                month_list.append(day_name) 
            summary.append(sample_section)
            summary.append(month_list)
            summary.append(day_list)
            production_summary.append(summary)
    elif request.user.sample_user_type == 'coordinator':
        section=sample_user_management_models.SampleUsers.objects.filter(user = request.user,user_type='coordinator').values_list('section',flat=True)
        requistion=sample_models.Samples.objects.filter(sample_status_sample_end='pending',sample_section=None).count()
        submissions=sample_models.Samples.objects.filter(sample_status_sample_end='submitted',sample_submission_date = today,sample_section__id__in=list(section)).count()
        pending=sample_models.Samples.objects.filter(sample_section__id__in=list(section)).exclude(sample_status_sample_end='submitted').exclude(sample_section=None).count()
        sample_section_obj=sample_section_models.SampleSections.objects.filter(id__in=list(section))
        current_day = datetime.datetime.now().day
        production_summary=[]
        for sample_section in sample_section_obj:
            summary=[]
            current_year=datetime.datetime.now().year
            current_month = datetime.datetime.now().month
            num_days = calendar.monthrange(current_year, current_month)[1]
            days=[]
            for i in range(1,num_days+1):
                new_date=today.replace(day=i)
                planned_submission_total=sample_models.Samples.objects.filter(planned_submission_date=new_date,sample_section=sample_section).count()
                actual_submission_total=sample_models.Samples.objects.filter(actual_submission_date=new_date,sample_section=sample_section).count()
                temp=[i,planned_submission_total,actual_submission_total]

                days.append(temp)
            count=0
            # print(days)
            day_list=[]
            temp=[]
            iteration =int(num_days/7)
            count=0
            extra=num_days%7
            for i in range(1,iteration+1):
                temp=[]
                temp_dict={}
                for j in range(1,8):
                    temp.append(days[count])
                    count+=1
                day_list.append(temp)
            temp=[]
            for i in range(count,count+extra):
                temp.append(days[i])
            day_list.append(temp)
            month_list=[]
            for i in range(1,8):
                day_name_list=[]
                date=str('{}-{}-{}'.format(current_year,current_month,i))
                day_name=pd.Timestamp(date).day_name()
                date=str('{}-{}-{}'.format(i,current_month,current_year))
                month_list.append(day_name) 
            summary.append(sample_section)
            summary.append(month_list)
            summary.append(day_list)
            production_summary.append(summary)
    elif request.user.sample_user_type == 'section_head':
        section=sample_user_management_models.SampleUsers.objects.filter(user = request.user,user_type='section_head').values_list('section',flat=True)
        requistion=sample_models.Samples.objects.filter(sample_status_sample_end='pending',sample_section=None).count()
        submissions=sample_models.Samples.objects.filter(sample_status_sample_end='submitted',sample_submission_date = today,sample_section__id__in=list(section)).count()
        pending=sample_models.Samples.objects.filter(sample_section__id__in=list(section)).exclude(sample_status_sample_end='submitted').exclude(sample_section=None).count()
        sample_section_obj=sample_section_models.SampleSections.objects.filter(id__in=list(section))
        current_day = datetime.datetime.now().day
        production_summary=[]
        for sample_section in sample_section_obj:
            summary=[]
            current_year=datetime.datetime.now().year
            current_month = datetime.datetime.now().month
            num_days = calendar.monthrange(current_year, current_month)[1]
            days=[]
            for i in range(1,num_days+1):
                new_date=today.replace(day=i)
                planned_submission_total=sample_models.Samples.objects.filter(planned_submission_date=new_date,sample_section=sample_section).count()
                actual_submission_total=sample_models.Samples.objects.filter(actual_submission_date=new_date,sample_section=sample_section).count()
                temp=[i,planned_submission_total,actual_submission_total]

                days.append(temp)
            count=0
            # print(days)
            day_list=[]
            temp=[]
            iteration =int(num_days/7)
            count=0
            extra=num_days%7
            for i in range(1,iteration+1):
                temp=[]
                temp_dict={}
                for j in range(1,8):
                    temp.append(days[count])
                    count+=1
                day_list.append(temp)
            temp=[]
            for i in range(count,count+extra):
                temp.append(days[i])
            day_list.append(temp)
            month_list=[]
            for i in range(1,8):
                day_name_list=[]
                date=str('{}-{}-{}'.format(current_year,current_month,i))
                day_name=pd.Timestamp(date).day_name()
                date=str('{}-{}-{}'.format(i,current_month,current_year))
                month_list.append(day_name) 
            summary.append(sample_section)
            summary.append(month_list)
            summary.append(day_list)
            production_summary.append(summary)
    context={
        'requistion':requistion,
        'submissions':submissions,
        'pending':pending,
        'production_summary':production_summary,
        'current_day':current_day
    }
    return render(request, 'sample_app/dashbord/dashbord.html',context)




@login_required
def sample_dashboard_requistion_view(request):
    if request.user.is_superuser == True:
        requistion=sample_models.Samples.objects.filter(sample_status_sample_end='pending',sample_section=None)
    elif request.user.sample_user_type == 'coordinator':
        section=sample_user_management_models.SampleUsers.objects.filter(user = request.user,user_type='coordinator').values_list('section',flat=True)
        requistion=sample_models.Samples.objects.filter(sample_status_sample_end='pending',sample_section=None)
    elif request.user.sample_user_type == 'section_head':
        section=sample_user_management_models.SampleUsers.objects.filter(user = request.user,user_type='section_head').values_list('section',flat=True)
        requistion=sample_models.Samples.objects.filter(sample_status_sample_end='pending',sample_section=None)
    context={
        'requistion':requistion,
    }
    return render(request, 'sample_app/dashbord/requistion.html',context)


@login_required
def sample_dashboard_today_submissions_view(request):
    if request.user.is_superuser == True:
        submissions=sample_models.Samples.objects.filter(sample_status_sample_end='submitted',sample_submission_date = today)
    elif request.user.sample_user_type == 'coordinator':
        section=sample_user_management_models.SampleUsers.objects.filter(user = request.user,user_type='coordinator').values_list('section',flat=True)
        submissions=sample_models.Samples.objects.filter(sample_status_sample_end='submitted',sample_submission_date = today,sample_section__id__in=list(section))
    elif request.user.sample_user_type == 'section_head': 
        section=sample_user_management_models.SampleUsers.objects.filter(user = request.user,user_type='section_head').values_list('section',flat=True)
        submissions=sample_models.Samples.objects.filter(sample_status_sample_end='submitted',sample_submission_date = today,sample_section__id__in=list(section))
    context={
        'submissions':submissions,
    }
    return render(request, 'sample_app/dashbord/submission.html',context)


@login_required
def sample_dashboard_pending_view(request):
    if request.user.is_superuser == True:
        pending=sample_models.Samples.objects.all().exclude(sample_status_sample_end='submitted').exclude(sample_section=None)
    elif request.user.sample_user_type == 'coordinator':
        section=sample_user_management_models.SampleUsers.objects.filter(user = request.user,user_type='coordinator').values_list('section',flat=True)
        pending=sample_models.Samples.objects.filter(sample_section__id__in=list(section)).exclude(sample_status_sample_end='submitted').exclude(sample_section=None)
    elif request.user.sample_user_type == 'section_head':  
        section=sample_user_management_models.SampleUsers.objects.filter(user = request.user,user_type='section_head').values_list('section',flat=True)
        pending=sample_models.Samples.objects.filter(sample_section__id__in=list(section)).exclude(sample_status_sample_end='submitted').exclude(sample_section=None)
    context={
        'pending':pending,
    }
    return render(request, 'sample_app/dashbord/pending.html',context)