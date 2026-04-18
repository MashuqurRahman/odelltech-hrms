from django.shortcuts import render
from ..forms import global_forms,intime_outtime_missing_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
import datetime
def resign_employee_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_resign_report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context) 
                    elif department_id != None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context)   
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context)  
                    elif department_id != None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context)    
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context) 
                    elif department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context) 
                    elif department_id != None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context)    
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context)
                    elif department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context)    
                    elif department_id != None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,employee_type='resign')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/resign_employee_report/index.html', context)      
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'report_app/resign_employee_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')