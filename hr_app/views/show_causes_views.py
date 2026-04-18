
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from ..forms import show_causes_forms, global_forms
from django.template.loader import get_template
from django.core.mail import EmailMultiAlternatives
from datetime import datetime
from ..models import show_causes_models,employee_models
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from permission_app.views import permission_function



@login_required
def show_causes_create_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'show_causes_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser==True:
            form = show_causes_forms.SuperUserShowCausesCreateForm()
            if request.method == 'POST':
                form = show_causes_forms.SuperUserShowCausesCreateForm(request.POST)
                if form.is_valid():
                    htmly = get_template('hr_app/show_causes/show_causes_send_mail.html')
                    message = form.cleaned_data['discirption']
                    mother_organization=form.cleaned_data['mother_organization']
                    print('mother_organ',mother_organization)
                    branch=form.cleaned_data['branch']
                    print('branch',branch)
                    subject = form.cleaned_data['subject']
                    employee = form.cleaned_data['employee']
                    employee_mail = employee.email
                    employee_name = employee.name_en
                    # if employee.email:
                    #     date_time = datetime.now()
                    #     html_content = htmly.render({"date_time": date_time.date, "employee_name": employee_name, "subject":subject, 'discirption': message})
                    #     print(employee_mail, subject, message)
                    #     msg = EmailMultiAlternatives(subject, html_content, 'odell.hrm@gmail.com', [employee_mail])
                    #     msg.attach_alternative(html_content, "text/html")
                    #     msg.send()
                    try:
                        show_causes_models.ShowCauses.objects.create(
                            employee = employee,
                            subject = subject,
                            discirption = message,
                            mother_organization = mother_organization_models.MotherOrganizations.objects.get(employee_mother_organization__id = employee.id),
                            sister_organization = sister_organization_models.SisterOrganizations.objects.get(employee_sister__id = employee.id),
                            branch = branch_models.Branches.objects.get(employee_branch__id = employee.id)
                        )
                        messages.success(request, 'Success: Create  ShowCauses!!')
                        return redirect('show-causes-index')
                    except:
                        messages.error(request, 'error: Please Update Approval!!')
                        context = {
                            'form': form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request, 'hr_app/show_causes/create.html', context)
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/show_causes/create.html', context)
        elif request.user.user_type=='Mother_Organization_admin':
            form = show_causes_forms.MotherUserShowCausesCreateForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            if request.method == 'POST':
                form = show_causes_forms.MotherUserShowCausesCreateForm(request.POST)
                if form.is_valid():
                    htmly = get_template('hr_app/show_causes/show_causes_send_mail.html')
                    message = form.cleaned_data['discirption']
                    subject = form.cleaned_data['subject']
                    employee = form.cleaned_data['employee']
                    employee_mail = employee.email
                    employee_name = employee.name_en
                    # if employee.email:
                    #     date_time = datetime.now()
                    #     html_content = htmly.render({"date_time": date_time.date, "employee_name": employee_name, "subject":subject, 'discirption': message})
                    #     print(employee_mail, subject, message)
                    #     msg = EmailMultiAlternatives(subject, html_content, 'odell.hrm@gmail.com', [employee_mail])
                    #     msg.attach_alternative(html_content, "text/html")
                    #     msg.send()
                    try:
                        show_causes_models.ShowCauses.objects.create(
                            employee = employee,
                            subject = subject,
                            discirption = message,
                            mother_organization = mother_organization_models.MotherOrganizations.objects.get(employee_mother_organization__id = employee.id),
                            sister_organization = sister_organization_models.SisterOrganizations.objects.get(employee_sister__id = employee.id),
                            branch = branch_models.Branches.objects.get(employee_branch__id = employee.id)
                        )
                        messages.success(request, 'Success: Create  ShowCauses!!')
                        return redirect('show-causes-index')
                    except:
                        messages.error(request, 'Success: Please Update Approval!!')
                        context = {
                            'form': form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request, 'hr_app/show_causes/create.html', context)
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/show_causes/create.html', context)
        elif request.user.user_type=='Sister_Organization_admin':
            form = show_causes_forms.SisterUserShowCausesCreateForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id).order_by('name_en')
            print('kdkvmd')
            if request.method == 'POST':
                form = show_causes_forms.SisterUserShowCausesCreateForm(request.POST)
                print(form)
                if form.is_valid():
                    htmly = get_template('hr_app/show_causes/show_causes_send_mail.html')
                    message = form.cleaned_data['discirption']
                    subject = form.cleaned_data['subject']
                    employee = form.cleaned_data['employee']
                    employee_mail = employee.email
                    employee_name = employee.name_en
                    # if employee.email:
                    #     date_time = datetime.now()
                    #     html_content = htmly.render({"date_time": date_time.date, "employee_name": employee_name, "subject":subject, 'discirption': message})
                    #     print(employee_mail, subject, message)
                    #     msg = EmailMultiAlternatives(subject, html_content, 'odell.hrm@gmail.com', [employee_mail])
                    #     msg.attach_alternative(html_content, "text/html")
                    #     msg.send()
                    try:
                        show_causes_models.ShowCauses.objects.create(
                            employee = employee,
                            subject = subject,
                            discirption = message,
                            mother_organization = mother_organization_models.MotherOrganizations.objects.get(employee_mother_organization__id = employee.id),
                            sister_organization = sister_organization_models.SisterOrganizations.objects.get(employee_sister__id = employee.id),
                            branch = branch_models.Branches.objects.get(employee_branch__id = employee.id)
                        )
                        messages.success(request, 'Success: Create  ShowCauses!!')
                        return redirect('show-causes-index')
                    except:
                        messages.error(request, 'Success: Please Update Approval!!')
                        context = {
                            'form': form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request, 'hr_app/show_causes/create.html', context)
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/show_causes/create.html', context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = show_causes_forms.ShowCausesCreateForm()
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id= request.user.sister_organization_id,branch__id=request.user.branch_id).order_by('name_en')
            if request.method == 'POST':
                form = show_causes_forms.ShowCausesCreateForm(request.POST,request.FILES)
                if form.is_valid():
                    htmly = get_template('hr_app/show_causes/show_causes_send_mail.html')
                    message = form.cleaned_data['discirption']
                    subject = form.cleaned_data['subject']
                    employee = form.cleaned_data['employee']
                    employee_mail = employee.email
                    employee_name = employee.name_en
                    # if employee.email:
                    #     date_time = datetime.now()
                    #     html_content = htmly.render({"date_time": date_time.date, "employee_name": employee_name, "subject":subject, 'discirption': message})
                    #     print(employee_mail, subject, message)
                    #     msg = EmailMultiAlternatives(subject, html_content, 'odell.hrm@gmail.com', [employee_mail])
                    #     msg.attach_alternative(html_content, "text/html")
                    #     msg.send()
                    try:
                        show_causes_models.ShowCauses.objects.create(
                            employee = employee,
                            subject = subject,
                            discirption = message,
                            mother_organization = mother_organization_models.MotherOrganizations.objects.get(employee_mother_organization__id = employee.id),
                            sister_organization = sister_organization_models.SisterOrganizations.objects.get(employee_sister__id = employee.id),
                            branch = branch_models.Branches.objects.get(employee_branch__id = employee.id)
                        )
                        messages.success(request, 'Success: Create  ShowCauses!!')
                        return redirect('show-causes-index')
                    except:
                        messages.error(request, 'Success: Please Update Approval!!')
                        context = {
                            'form': form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request, 'hr_app/show_causes/create.html', context)
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/show_causes/create.html', context)
        elif request.user.user_type == 'Regular':
            return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def show_causes_index_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'show_causes_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        form_status = show_causes_forms.StatusForm()
        if request.user.user_type == 'Branch':
            employee=employee_models.Employees.objects.get(user__id=request.user.id)
            show_causes_list = show_causes_models.ShowCauses.objects.filter(branch__id = request.user.branch.id)

            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                employee=employee_models.Employees.objects.get(user__id=request.user.id)
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status,branch__id = request.user.branch.id)
                    context = {
                        'form_status': form_status,
                        'show_causes_list':show_causes,
                        'user_permission_list': user_permission_list,
                        'employee':employee,
                    }
                    return render(request,'hr_app/show_causes/index.html',context)

            page = request.GET.get('page', 1)
            paginator = Paginator( show_causes_list, 100)

            try:
                show_causes = paginator.page(page)
            except PageNotAnInteger:
                show_causes = paginator.page(1)
            except EmptyPage:
                show_causes = paginator.page(paginator.num_pages)
            context = {
                'form_status': form_status,
                'show_causes_list':show_causes,
                'user_permission_list': user_permission_list,
                'employee':employee,
            }
            return render(request,'hr_app/show_causes/index.html',context)


        elif request.user.user_type == 'Regular':
            print('d',request.user)
            employee=employee_models.Employees.objects.get(user__id=request.user.id)
            show_causes_list = show_causes_models.ShowCauses.objects.filter(branch__id = request.user.branch.id,status='Not Ans',employee__id=employee.id)
            print('show_causes_list')
            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(branch__id = request.user.branch.id,status=status,employee__id=employee.id)
                    context = {
                        'form_status': form_status,
                        'show_causes_list':show_causes,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'hr_app/show_causes/index.html',context)

            page = request.GET.get('page', 1)
            paginator = Paginator( show_causes_list, 100)

            try:
                show_causes = paginator.page(page)
            except PageNotAnInteger:
                show_causes = paginator.page(1)
            except EmptyPage:
                show_causes = paginator.page(paginator.num_pages)
            context = {
                'form_status': form_status,
                'show_causes_list':show_causes,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/show_causes/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            form = global_forms.SisterAdminSearchForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
            show_causes_list = show_causes_models.ShowCauses.objects.filter(sister_organization__id = request.user.sister_organization.id)

            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                form = global_forms.SisterAdminSearchForms(request.POST)
                show_causes_list = ''
                status = ''
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status,sister_organization__id = request.user.sister_organization.id)

                if form.is_valid():
                    branch = form.cleaned_data['branch']
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    if status:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status,sister_organization__id = request.user.sister_organization.id)
                    else:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(branch__id = branch.id)
                context = {
                    'form': form,
                    'form_status': form_status,
                    'show_causes_list':show_causes,
                    'user_permission_list': user_permission_list,
                }
                return render(request,'hr_app/show_causes/index.html',context)

            page = request.GET.get('page', 1)
            paginator = Paginator( show_causes_list, 100)

            try:
                show_causes = paginator.page(page)
            except PageNotAnInteger:
                show_causes = paginator.page(1)
            except EmptyPage:
                show_causes = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'form_status': form_status,
                'show_causes_list':show_causes,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/show_causes/index.html',context)

        if request.user.user_type == 'Mother_Organization_admin':
            show_causes_list = show_causes_models.ShowCauses.objects.filter(mother_organization__id = request.user.mother_organization.id)
            form = global_forms.MotherAdminSearchForms()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                form = global_forms.MotherAdminSearchForms(request.POST)
                show_causes_list = ''
                status = ''
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status)

                if form.is_valid():
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    if status:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status,mother_organization__id = request.user.mother_organization.id)
                    else:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(sister_organization__id = sister_organization.id, branch__id = branch.id)
                context = {
                    'form': form,
                    'form_status': form_status,
                    'show_causes_list':show_causes,
                    'user_permission_list': user_permission_list,
                }
                return render(request,'hr_app/show_causes/index.html',context)

            page = request.GET.get('page', 1)
            paginator = Paginator( show_causes_list, 100)

            try:
                show_causes = paginator.page(page)
            except PageNotAnInteger:
                show_causes = paginator.page(1)
            except EmptyPage:
                show_causes = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'form_status': form_status,
                'show_causes_list':show_causes,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/show_causes/index.html',context)


        if request.user.is_superuser == True:
            form = global_forms.SuperUserSearchForms()
            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                form = global_forms.SuperUserSearchForms(request.POST)
                show_causes_list = ''
                status = ''
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status)

                if form.is_valid():
                    mother_organization = form.cleaned_data['mother_organization']
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                    if status:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status)
                    else:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(mother_organization__id = mother_organization.id, sister_organization__id = sister_organization.id, branch__id = branch.id)
                context = {
                    'form': form,
                    'form_status': form_status,
                    'show_causes_list':show_causes_list,
                    'user_permission_list': user_permission_list,
                }
                return render(request,'hr_app/show_causes/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                show_causes_list = show_causes_models.ShowCauses.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator( show_causes_list, 100)
                try:
                    show_causes_list = paginator.page(page)
                except PageNotAnInteger:
                    show_causes_list = paginator.page(1)
                except EmptyPage:
                    show_causes_list = paginator.page(paginator.num_pages)
            context = {
                'form_status': form_status,
                'form': show_causes_forms.SuperUserSearchForms(),
                'show_causes_list':show_causes_list,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/show_causes/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

def show_causes_details_index_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'show_causes_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        form_status = show_causes_forms.StatusForm()
        if request.user.user_type == 'Branch':
            employee=employee_models.Employees.objects.get(user__id=request.user.id)
            show_causes_list = show_causes_models.ShowCauses.objects.filter(branch__id = request.user.branch.id)

            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                employee=employee_models.Employees.objects.get(user__id=request.user.id)
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status,branch__id = request.user.branch.id)
                    context = {
                        'form_status': form_status,
                        'show_causes_list':show_causes,
                        'user_permission_list': user_permission_list,
                        'employee':employee,
                    }
                    return render(request,'hr_app/show_causes/details_index.html',context)

            page = request.GET.get('page', 1)
            paginator = Paginator( show_causes_list, 100)

            try:
                show_causes = paginator.page(page)
            except PageNotAnInteger:
                show_causes = paginator.page(1)
            except EmptyPage:
                show_causes = paginator.page(paginator.num_pages)
            context = {
                'form_status': form_status,
                'show_causes_list':show_causes,
                'user_permission_list': user_permission_list,
                'employee':employee,
            }
            return render(request,'hr_app/show_causes/details_index.html',context)


        elif request.user.user_type == 'Regular':
            print('d',request.user)
            employee=employee_models.Employees.objects.get(user__id=request.user.id)
            show_causes_list = show_causes_models.ShowCauses.objects.filter(branch__id = request.user.branch.id,status='Not Ans',employee__id=employee.id)
            print('show_causes_list')
            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(branch__id = request.user.branch.id,status=status,employee__id=employee.id)
                    context = {
                        'form_status': form_status,
                        'show_causes_list':show_causes,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'hr_app/show_causes/details_index.html',context)

            page = request.GET.get('page', 1)
            paginator = Paginator( show_causes_list, 100)

            try:
                show_causes = paginator.page(page)
            except PageNotAnInteger:
                show_causes = paginator.page(1)
            except EmptyPage:
                show_causes = paginator.page(paginator.num_pages)
            context = {
                'form_status': form_status,
                'show_causes_list':show_causes,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/show_causes/details_index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            form = global_forms.SisterAdminSearchForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
            show_causes_list = show_causes_models.ShowCauses.objects.filter(sister_organization__id = request.user.sister_organization.id)

            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                form = global_forms.SisterAdminSearchForms(request.POST)
                show_causes_list = ''
                status = ''
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status,sister_organization__id = request.user.sister_organization.id)

                if form.is_valid():
                    branch = form.cleaned_data['branch']
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    if status:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status,sister_organization__id = request.user.sister_organization.id)
                    else:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(branch__id = branch.id)
                context = {
                    'form': form,
                    'form_status': form_status,
                    'show_causes_list':show_causes,
                    'user_permission_list': user_permission_list,
                }
                return render(request,'hr_app/show_causes/details_index.html',context)

            page = request.GET.get('page', 1)
            paginator = Paginator( show_causes_list, 100)

            try:
                show_causes = paginator.page(page)
            except PageNotAnInteger:
                show_causes = paginator.page(1)
            except EmptyPage:
                show_causes = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'form_status': form_status,
                'show_causes_list':show_causes,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/show_causes/details_index.html',context)

        if request.user.user_type == 'Mother_Organization_admin':
            show_causes_list = show_causes_models.ShowCauses.objects.filter(mother_organization__id = request.user.mother_organization.id)
            form = global_forms.MotherAdminSearchForms()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                form = global_forms.MotherAdminSearchForms(request.POST)
                show_causes_list = ''
                status = ''
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status)

                if form.is_valid():
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    if status:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status,mother_organization__id = request.user.mother_organization.id)
                    else:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(sister_organization__id = sister_organization.id, branch__id = branch.id)
                context = {
                    'form': form,
                    'form_status': form_status,
                    'show_causes_list':show_causes,
                    'user_permission_list': user_permission_list,
                }
                return render(request,'hr_app/show_causes/details_index.html',context)

            page = request.GET.get('page', 1)
            paginator = Paginator( show_causes_list, 100)

            try:
                show_causes = paginator.page(page)
            except PageNotAnInteger:
                show_causes = paginator.page(1)
            except EmptyPage:
                show_causes = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'form_status': form_status,
                'show_causes_list':show_causes,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/show_causes/details_index.html',context)


        if request.user.is_superuser == True:
            form = global_forms.SuperUserSearchForms()
            if request.method == 'POST':
                form_status = show_causes_forms.StatusForm(request.POST)
                form = global_forms.SuperUserSearchForms(request.POST)
                show_causes_list = ''
                status = ''
                if form_status.is_valid():
                    status = form_status.cleaned_data['action']
                    show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status)

                if form.is_valid():
                    mother_organization = form.cleaned_data['mother_organization']
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                    if status:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(status = status)
                    else:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(mother_organization__id = mother_organization.id, sister_organization__id = sister_organization.id, branch__id = branch.id)
                context = {
                    'form': form,
                    'form_status': form_status,
                    'show_causes_list':show_causes_list,
                    'user_permission_list': user_permission_list,
                }
                return render(request,'hr_app/show_causes/details_index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                show_causes_list = show_causes_models.ShowCauses.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator( show_causes_list, 100)
                try:
                    show_causes_list = paginator.page(page)
                except PageNotAnInteger:
                    show_causes_list = paginator.page(1)
                except EmptyPage:
                    show_causes_list = paginator.page(paginator.num_pages)
            context = {
                'form_status': form_status,
                'form': show_causes_forms.SuperUserSearchForms(),
                'show_causes_list':show_causes_list,
                'user_permission_list': user_permission_list,
            }
            return render(request,'hr_app/show_causes/details_index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


def show_causes_update_view(request, id):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'show_causes_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        get_show_causes = show_causes_models.ShowCauses.objects.get(id=id)
        if request.user.is_superuser == True:
            form = show_causes_forms.SuperUserUpdateShowCausesCreateForm(instance=get_show_causes)
            if request.method == 'POST':
                form = show_causes_forms.SuperUserUpdateShowCausesCreateForm(request.POST, instance=get_show_causes)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Create  Update!!')
                    return redirect('show-causes-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/show_causes/update.html', context)
        elif request.user.user_type == 'Mother_Organization_admin':
            form = show_causes_forms.MotherUserUpdateShowCausesCreateForm(instance=get_show_causes)
            if request.method == 'POST':
                form = show_causes_forms.MotherUserUpdateShowCausesCreateForm(request.POST, instance=get_show_causes)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Create  Update!!')
                    return redirect('show-causes-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/show_causes/update.html', context)
        elif request.user.user_type == 'Sister_Organization_admin':
            form = show_causes_forms.SisterUserUpdateShowCausesCreateForm(instance=get_show_causes)
            if request.method == 'POST':
                form = show_causes_forms.SisterUserUpdateShowCausesCreateForm(request.POST, instance=get_show_causes)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Create  Update!!')
                    return redirect('show-causes-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/show_causes/update.html', context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = show_causes_forms.ShowCausesCreateForm(instance=get_show_causes)
            if request.method == 'POST':
                form = show_causes_forms.ShowCausesCreateForm(request.POST,request.FILES, instance=get_show_causes)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Create  Update!!')
                    return redirect('show-causes-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/show_causes/update.html', context)
        elif request.user.user_type == 'Regular':
            return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    

@login_required
def show_causes_delete_view(request,pk):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'show_causes_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            selected_show_causes = get_object_or_404(show_causes_models.ShowCauses, id = pk)   
            selected_show_causes.delete()
            messages.success(request, 'Success: ShowCauses Delete!!')
            return redirect('show-causes-index')
        except:
            messages.error(request, 'Delete is not possible')
            return redirect('show-causes-index')
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    


@login_required
def show_causes_ans_update_view(request, pk):
    
    show_cause = get_object_or_404(show_causes_models.ShowCauses, id = pk) 
    form = show_causes_forms.AnsForm(instance=show_cause)
    if request.method == 'POST':
        form = show_causes_forms.AnsForm(request.POST,request.FILES,instance=show_cause)
        print(form)
        if form.is_valid():
            show_cause.answer = form.cleaned_data['answer']
            show_cause.status = 'answered'
            show_cause.ans_date = datetime.now()
            show_cause.save()
            messages.success(request, 'Success: ShowCauses Answer Success!!')
            return redirect('showcauses-details-index')

    context = {
        'form': form,
        'show_cause': show_cause,
        'pk':id
    }
    return render(request, 'hr_app/show_causes/ans_create.html', context)