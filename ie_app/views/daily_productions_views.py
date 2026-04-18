from django.forms import inlineformset_factory
from ..models import user_management_models, daily_productions_models, line_plans_models
from ..forms import daily_productions_forms
from django.http import HttpResponseRedirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.urls import reverse
import datetime
from django.db.models import Sum
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone

def dialy_productions_index_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == 'Branch':
        date_wise_productions = daily_productions_models.DailyProductions.objects.all()

        current_date = timezone.now().date()
        productions_lists = []

        selected_date = current_date
        selected_month = current_date.month
        selected_year = current_date.year

        form = daily_productions_forms.YearMonthDateWiseForm()
        if request.method == "POST":
            form = daily_productions_forms.YearMonthDateWiseForm(request.POST)
            if form.is_valid():
                selected_date = form.cleaned_data['date']
                selected_month = form.cleaned_data['month']
                selected_year = form.cleaned_data['year']

                if selected_date:
                    date_wise_productions = date_wise_productions.filter(date=selected_date)
                if selected_month:
                    date_wise_productions = date_wise_productions.filter(date__month=selected_month)
                if selected_year:
                    date_wise_productions = date_wise_productions.filter(date__year=selected_year)
        
        productions_lists = []

        unique_dates = date_wise_productions.values_list('date', flat=True).distinct()
        for production_date in unique_dates:
            daily_data = date_wise_productions.filter(date=production_date)
            lines_qcs = daily_data.values('line', 'qc').distinct()

            for entry in lines_qcs:
                line = entry['line']
                qc = entry['qc']

                date_line_qc_data = daily_data.filter(line=line, qc=qc)

                totals = date_line_qc_data.aggregate(
                    total_finished_goods=Sum('finished_goods'),
                    total_rejected=Sum('rejected'),
                    total_defected=Sum('defected')
                )

                productions_lists.append({
                    'date': production_date,
                    'line': line,
                    'qc': qc,
                    'productions': date_line_qc_data,
                    'totals': totals
                })


        context = {
            'form': form,
            'date_wise_productions': date_wise_productions,
            'productions_lists': productions_lists,
        }

        return render(request, 'ie_app/daily_productions/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

def daily_productions_create_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "Branch":
        form = daily_productions_forms.DailyProductionsForms()
        form.fields['line'].queryset=line_plans_models.PlannedLines.objects.filter(plan__plan_start_date__lte=datetime.date.today(),plan__plan_end_date__gte=datetime.date.today())

        if request.method == 'POST':
            form = daily_productions_forms.DailyProductionsForms(request.POST)
            if form.is_valid():
                form.save()

                messages.success(request, "Daily Productions is Created !!!")
                return HttpResponseRedirect(reverse('daily_productions_create'))
            else:
                print('Form Invalid')
            
        context={
            'form':form,
        }
        return render(request, 'ie_app/daily_productions/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


def daily_productions_update_view(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
    if user_obj.user_type == "Branch":
        group_obj = daily_productions_models.DailyProductions.objects.get(id=pk)
        form = daily_productions_forms.DailyProductionsForms(instance=group_obj)
        if request.method == "POST":
            form = daily_productions_forms.DailyProductionsForms(request.POST, instance=group_obj)
            if form.is_valid():
                form.save()

                messages.success(request, "Daily productions updated successfully!!")
                return HttpResponseRedirect(reverse('daily_productions_index'))
            else:
                print('Invalid form')
        context={'form':form}
        return render(request, 'ie_app/daily_productions/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

def get_available_lines(request):
    date_id = request.GET.get('date_id')
    lines = line_plans_models.PlannedLines.objects.filter()

    context = {'lines':lines}
    return render(request, 'ie_app/daily_productions/get_line_ajax.html', context)