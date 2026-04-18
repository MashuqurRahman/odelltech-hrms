from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models
from payroll_app.models import benefites_models
from payroll_app.forms import benefit_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from hr_app.forms import global_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from payroll_app.views import global_function
from hr_app.models import designation_models,department_models
from permission_app.views import permission_function

@login_required    
def benefit_type_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'benefit_type_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = benefit_forms.SuperUserBenefitTypeForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Benefit Type created!!')
                    return HttpResponseRedirect(reverse('benefit-type-index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = benefit_forms.MotherUserBenefitTypeForm(request.POST)
                if form.is_valid():
                    form.instance.mother_organization=request.user.mother_organization
                    form.save()
                    messages.success(request, 'Success: Benefit Type created!!')
                    return HttpResponseRedirect(reverse('benefit-type-index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = benefit_forms.SisterUserBenefitTypeForm(request.POST)
                if form.is_valid():
                    form.instance.mother_organization=request.user.mother_organization
                    form.instance.sister_organization=request.user.sister_organization
                    form.save()
                    messages.success(request, 'Success: Benefit Type created!!')
                    return HttpResponseRedirect(reverse('benefit-type-index'))
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = benefit_forms.BenefitTypeForm(request.POST)

                if form.is_valid():
                    form.instance.mother_organization=request.user.mother_organization
                    form.instance.sister_organization=request.user.sister_organization
                    form.instance.branch=request.user.branch
                    form.save()
                    messages.success(request, 'Success: Benefit Type created!!')
                    return HttpResponseRedirect(reverse('benefit-type-index'))
                else:
                    print("form invalid")
        else:
            if request.user.is_superuser==True:
                form = benefit_forms.SuperUserBenefitTypeForm()
                context = {'form': form,
                           'user_permission_list': user_permission_list,
                           }
            elif request.user.user_type=='Mother_Organization_admin':
                form = benefit_forms.MotherUserBenefitTypeForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                    }
            elif request.user.user_type=='Sister_Organization_admin':
                form = benefit_forms.SisterUserBenefitTypeForm()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                    }
            else:
                form = benefit_forms.BenefitTypeForm()
                notification=global_function.notifications(request)
                context = {
                    'form': form,
                    'notification':notification,
                    'user_permission_list': user_permission_list
                    }
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
            return render(request, 'payroll/benefit_type_setup/create.html', context)
        else:  
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
                }
            return render(request, 'payroll/benefit_type_setup/create.html', context)
        
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required 
def benefites_type_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'benefit_type_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    benefit_type = benefites_models.BenefitTypes.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'benefit_type':benefit_type,
                        'form': form,
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'payroll/benefit_type_setup/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                benefit_type = benefites_models.BenefitTypes.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator( benefit_type, 100)
                try:
                    benefit_type = paginator.page(page)
                except PageNotAnInteger:
                    benefit_type = paginator.page(1)
                except EmptyPage:
                    benefit_type = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'benefit_type':benefit_type,
                    'user_permission_list': user_permission_list,
                }
            return render(request,'payroll/benefit_type_setup/index.html',context)
        
        elif request.user.user_type == 'Mother_Organization_admin':

            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    benefit_type = benefites_models.BenefitTypes.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'benefit_type':benefit_type,
                        'form': form,
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'payroll/benefit_type_setup/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                benefit_type = benefites_models.BenefitTypes.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator( benefit_type, 100)
                try:
                    benefit_type = paginator.page(page)
                except PageNotAnInteger:
                    benefit_type = paginator.page(1)
                except EmptyPage:
                    benefit_type = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'benefit_type':benefit_type,
                    'user_permission_list': user_permission_list,
                }
            return render(request,'payroll/benefit_type_setup/index.html',context)
        
        elif request.user.user_type == 'Sister_Organization_admin':

            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']

                    benefit_type = benefites_models.BenefitTypes.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id, branch__id = branch_id.id)
                    context = {
                        'benefit_type':benefit_type,
                        'form': form,
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'payroll/benefit_type_setup/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                
                benefit_type = benefites_models.BenefitTypes.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator( benefit_type, 100)
                try:
                    benefit_type = paginator.page(page)
                except PageNotAnInteger:
                    benefit_type = paginator.page(1)
                except EmptyPage:
                    benefit_type = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'benefit_type':benefit_type,
                    'user_permission_list': user_permission_list,
                }
            return render(request,'payroll/benefit_type_setup/index.html',context)

        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            benefit_type = benefites_models.BenefitTypes.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(benefit_type, 100)
            try:
                benefit_type_all = paginator.page(page)
            except PageNotAnInteger:
                benefit_type_all = paginator.page(1)
            except EmptyPage:
                benefit_type_all = paginator.page(paginator.num_pages)
            context = {
                'benefit_type':benefit_type_all,
                'notification':notification,
                'user_permission_list': user_permission_list,

            }
            return render(request,'payroll/benefit_type_setup/index.html',context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    
@login_required 
def benefites_type_update_view(request,pk):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'benefit_type_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        benefit_type_list = benefites_models.BenefitTypes.objects.get(id=pk)
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = benefit_forms.SuperUserBenefitTypeForm(request.POST,instance = benefit_type_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Benefit Type updated !!')
                    return HttpResponseRedirect(reverse('benefit-type-index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = benefit_forms.MotherUserBenefitTypeForm(request.POST,instance = benefit_type_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Benefit Type updated !!')
                    return HttpResponseRedirect(reverse('benefit-type-index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = benefit_forms.SisterUserBenefitTypeForm(request.POST,instance = benefit_type_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Benefit Type updated !!')
                    return HttpResponseRedirect(reverse('benefit-type-index'))
                else:
                    print("form invalid")
            else:
                form = benefit_forms.BenefitTypeForm(request.POST,instance = benefit_type_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Benefit Type updated !!')
                    return HttpResponseRedirect(reverse('benefit-type-index'))
                else:
                    print("form invalid")
            
        else:
            if request.user.is_superuser==True:
                form = benefit_forms.SuperUserBenefitTypeForm(instance = benefit_type_list)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=benefit_type_list.mother_organization.id)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=benefit_type_list.sister_organization.id)
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                    }
            elif request.user.user_type=='Mother_Organization_admin':
                form = benefit_forms.MotherUserBenefitTypeForm(instance = benefit_type_list)
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                    }
            elif request.user.user_type=='Sister_Organization_admin':
                form = benefit_forms.SisterUserBenefitTypeForm(instance = benefit_type_list)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id)
                context = {
                    'form': form,
                    'user_permission_list': user_permission_list,
                    }
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                form = benefit_forms.BenefitTypeForm(instance = benefit_type_list)
                context = {
                    'form': form,
                    'notification':notification,
                    'user_permission_list': user_permission_list
                    }
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':   
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
                }
            return render(request,'payroll/benefit_type_setup/update.html',context)
        else:
            context={
                'form':form,
                'user_permission_list': user_permission_list,
            }
            return render(request,'payroll/benefit_type_setup/update.html',context)
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})    

def benefites_type_delete_view(request,pk):
    user_permission_list = permission_function.has_permissions(request)
    if 'benefit_type_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        selected_benefites_type = get_object_or_404(benefites_models.BenefitTypes, id = pk)
        selected_benefites_type.delete()
        messages.success(request, 'Benefit type deleted !!')
        return HttpResponseRedirect(reverse('benefit-type-index'))
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 




@login_required    
def benefites_create_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'benefits_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.method == "POST":
            if request.user.is_superuser==True:
                user_form=benefit_forms.SuperUserBenefitesCreateForm(request.POST)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(request.POST, prefix='benefit_create')
                
                if user_form.is_valid() and benefit_create_formset.is_valid():
                    try:
                        mother_organization=user_form.cleaned_data['mother_organization']
                        sister_organization=user_form.cleaned_data['sister_organization']
                        branch=user_form.cleaned_data['branch']
                        designation=user_form.cleaned_data['designation']
                        department=user_form.cleaned_data['department']
                        if mother_organization is not None and  sister_organization is not None and branch is not None and department is None and designation is None:
                            designations=designation_models.Designations.objects.filter(branch__id=branch.id)
                            for designation in designations:
                                mother_organization=designation.mother_organization
                                sister_organization=designation.sister_organization
                                branch=designation.branch
                                designation=designation
                                for form in benefit_create_formset:
                                    benefit=form.cleaned_data['benefit_type']
                                    # print('benefit',benefit)
                                    benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                        elif mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is not None:
                            # benefit.mother_organization=mother_organization
                            # benefit.sister_organization=sister_organization
                            # benefit.branch=branch
                            # benefit.designation=designation
                            # print('benefit',benefit)
                            for form in benefit_create_formset:
                                benefit=form.cleaned_data['benefit_type']
                                benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                        elif mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is None:
                            designations=designation_models.Designations.objects.filter(department__id=department.id,branch__id=branch.id)
                            for designation in designations:
                                mother_organization=designation.mother_organization
                                sister_organization=designation.sister_organization
                                branch=designation.branch
                                designation=designation
                                for form in benefit_create_formset:
                                    benefit=form.cleaned_data['benefit_type']
                                    # print('benefit',benefit)
                                    benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                    except:
                        messages.error(request, 'Success: Benefites created is not possible!!')
                        return HttpResponseRedirect(reverse('benefites-index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                user_form=benefit_forms.MotherUserBenefitesCreateForm(request.POST)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(request.POST, prefix='benefit_create')
                if user_form.is_valid() and benefit_create_formset.is_valid():
                    try:
                        mother_organization=request.user.mother_organization
                        sister_organization=user_form.cleaned_data['sister_organization']
                        branch=user_form.cleaned_data['branch']
                        designation=user_form.cleaned_data['designation']
                        department=user_form.cleaned_data['department']
                        if mother_organization is not None and  sister_organization is not None and branch is not None and department is None and designation is None:
                            designations=designation_models.Designations.objects.filter(branch__id=branch.id)
                            for designation in designations:
                                mother_organization=designation.mother_organization
                                sister_organization=designation.sister_organization
                                branch=designation.branch
                                designation=designation
                                for form in benefit_create_formset:
                                    benefit=form.cleaned_data['benefit_type']
                                    benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                        elif mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is not None:
                            for form in benefit_create_formset:
                                benefit=form.cleaned_data['benefit_type']
                                benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                        elif mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is None:
                            designations=designation_models.Designations.objects.filter(department__id=department.id,branch__id=branch.id)
                            for designation in designations:
                                mother_organization=designation.mother_organization
                                sister_organization=designation.sister_organization
                                branch=designation.branch
                                designation=designation
                                for form in benefit_create_formset:
                                    benefit=form.cleaned_data['benefit_type']
                                    # print('benefit',benefit)
                                    benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                            
                    except:
                        messages.error(request, 'Success: Benefites created is not possible!!')
                        return HttpResponseRedirect(reverse('benefites-index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                user_form=benefit_forms.SisterUserBenefitesCreateForm(request.POST)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(request.POST, prefix='benefit_create')
                if user_form.is_valid() and benefit_create_formset.is_valid():
                    try:
                        mother_organization=request.user.mother_organization
                        sister_organization=request.user.sister_organization
                        branch=user_form.cleaned_data['branch']
                        designation=user_form.cleaned_data['designation']
                        department=user_form.cleaned_data['department']
                        if mother_organization is not None and  sister_organization is not None and branch is not None and department is None and designation is None:
                            designations=designation_models.Designations.objects.filter(branch__id=branch.id)
                            for designation in designations:
                                mother_organization=designation.mother_organization
                                sister_organization=designation.sister_organization
                                branch=designation.branch
                                designation=designation
                                for form in benefit_create_formset:
                                    benefit=form.cleaned_data['benefit_type']
                                    benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                        elif mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is not None:
                            for form in benefit_create_formset:
                                benefit = form.save(commit=False)
                                benefit.mother_organization=mother_organization
                                benefit.sister_organization=sister_organization
                                benefit.branch=branch
                                benefit.designation=designation
                                benefit.save()
                            benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                        elif mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is None:
                            designations=designation_models.Designations.objects.filter(department__id=department.id,branch__id=branch.id)
                            for designation in designations:
                                mother_organization=designation.mother_organization
                                sister_organization=designation.sister_organization
                                branch=designation.branch
                                designation=designation
                                for form in benefit_create_formset:
                                    benefit=form.cleaned_data['benefit_type']
                                    benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                    except:
                        messages.error(request, 'Success: Benefites created is not possible!!')
                        return HttpResponseRedirect(reverse('benefites-index'))
                    
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                user_form=benefit_forms.UserBenefitesCreateForm(request.POST)
                print('user',user_form.errors)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(request.POST, prefix='benefit_create')
                print('user',benefit_create_formset.errors)
                
                if user_form.is_valid() and benefit_create_formset.is_valid():
                    try:
                        mother_organization=request.user.mother_organization
                        sister_organization=request.user.sister_organization
                        branch=request.user.branch
                        designation=user_form.cleaned_data['designation']
                        department=user_form.cleaned_data['department']
                        if mother_organization is not None and  sister_organization is not None and branch is not None and department is None and designation is None:
                            designations=designation_models.Designations.objects.filter(branch__id=branch.id)
                            for designation in designations:
                                mother_organization=designation.mother_organization
                                sister_organization=designation.sister_organization
                                branch=designation.branch
                                designation=designation
                                for form in benefit_create_formset:
                                    benefit=form.cleaned_data['benefit_type']
                                    try:
                                        benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                                    except:
                                        continue
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                        elif mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is not None:
                            print('ash')
                            for form in benefit_create_formset:
                                benefit = form.save(commit=False)
                                benefit.mother_organization=mother_organization
                                benefit.sister_organization=sister_organization
                                benefit.branch=branch
                                benefit.designation=designation
                                benefit.save()
                            benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                        elif mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is None:
                            designations=designation_models.Designations.objects.filter(department__id=department.id,branch__id=branch.id)
                            for designation in designations:
                                mother_organization=designation.mother_organization
                                sister_organization=designation.sister_organization
                                branch=designation.branch
                                designation=designation
                                for form in benefit_create_formset:
                                    benefit=form.cleaned_data['benefit_type']
                                    benefit_create=benefites_models.Benefits.objects.create(mother_organization=mother_organization,sister_organization=sister_organization,branch=branch,designation=designation,benefit_type=benefit)
                            # benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                            messages.success(request, 'Success: Benefites created!!')
                            return HttpResponseRedirect(reverse('benefites-index'))
                    except:
                        messages.error(request, 'Success: Benefites created is not possible!!')
                        return HttpResponseRedirect(reverse('benefites-index'))
                    
                else:
                    print("form invalid")        
                
        else:
            if request.user.is_superuser==True:
                
                user_form=benefit_forms.SuperUserBenefitesCreateForm()
                benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                context = {'benefit_create_formset': benefit_create_formset,'user_form':user_form}
            elif request.user.user_type=='Mother_Organization_admin':
                user_form=benefit_forms.MotherUserBenefitesCreateForm()
                user_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
            elif request.user.user_type =='Sister_Organization_admin':
                user_form=benefit_forms.SisterUserBenefitesCreateForm()
                user_form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization_id = request.user.mother_organization_id,sister_organization_id=request.user.sister_organization).order_by('name_en')
                benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                user_form=benefit_forms.UserBenefitesCreateForm()
                notification=global_function.notifications(request)
                user_form.fields['department'].queryset=department_models.Departments.objects.filter(branch__id=request.user.branch_id)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                for form in benefit_create_formset:
                    form.fields['benefit_type'].queryset= benefites_models.BenefitTypes.objects.filter(branch=request.user.branch)
                context = {
                    'benefit_create_formset': benefit_create_formset,
                    'user_form':user_form,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    }
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':   
            context = {
                'benefit_create_formset': benefit_create_formset,
                'user_form':user_form,
                'notification':notification,
                'user_permission_list': user_permission_list
                }
            return render(request,'payroll/benefites/create.html',context)
        else:
            context = {
                'benefit_create_formset': benefit_create_formset,
                'user_form':user_form,
                'user_permission_list': user_permission_list
                }
            return render(request,'payroll/benefites/create.html',context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 


@login_required 
def benefites_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'benefits_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']


                    benefites = benefites_models.Benefits.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).order_by('designation')

                    context = {
                        'benefites':benefites,
                        'form': form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/benefites/index.html',context)
                    
            else:
                form = global_forms.SuperUserSearchForms()
                benefites = benefites_models.Benefits.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator( benefites, 50)
                try:
                    benefites = paginator.page(page)
                except PageNotAnInteger:
                    benefites = paginator.page(1)
                except EmptyPage:
                    benefites = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'benefites':benefites,
                    'user_permission_list': user_permission_list,
                }
            return render(request,'payroll/benefites/index.html',context)
        elif request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    benefites = benefites_models.Benefits.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'benefites':benefites,
                        'form': form,
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'payroll/benefites/mother_user_index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                benefites = benefites_models.Benefits.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator( benefites, 50)
                try:
                    benefites = paginator.page(page)
                except PageNotAnInteger:
                    benefites = paginator.page(1)
                except EmptyPage:
                    benefites = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'benefites':benefites,
                    'user_permission_list': user_permission_list,
                }
            return render(request,'payroll/benefites/mother_user_index.html',context)
        elif request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                if form.is_valid():
                    # sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    benefites = benefites_models.Benefits.objects.filter(mother_organization__id = request.user.mother_organization_id, branch__id = branch_id.id)
                    context = {
                        'benefites':benefites,
                        'form': form,
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'payroll/benefites/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization_id = request.user.mother_organization_id,sister_organization_id=request.user.sister_organization)
                benefites = benefites_models.Benefits.objects.filter(mother_organization_id = request.user.mother_organization_id,sister_organization_id=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator( benefites, 50)
                try:
                    benefites = paginator.page(page)
                except PageNotAnInteger:
                    benefites = paginator.page(1)
                except EmptyPage:
                    benefites = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'benefites':benefites,
                    'user_permission_list': user_permission_list,
                }
            return render(request,'payroll/benefites/index.html',context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            benefites = benefites_models.Benefits.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id,branch__id=request.user.branch_id)
            page = request.GET.get('page', 1)
            paginator = Paginator( benefites, 50)
            try:
                benefites = paginator.page(page)
            except PageNotAnInteger:
                benefites = paginator.page(1)
            except EmptyPage:
                benefites = paginator.page(paginator.num_pages)
            context={
                'benefites':benefites,
                'notification':notification,
                'user_permission_list': user_permission_list,

            }
            return render(request,'payroll/benefites/index.html',context)
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 

    
@login_required 
def benefites_update_view(request,pk):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'benefits_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        benefites_list = benefites_models.Benefits.objects.get(id=pk)
        print('dv',benefites_list)
        if request.method == "POST":
            
            if request.user.is_superuser==True:
                user_form= benefit_forms.SuperUserBenefitesupdateForm(request.POST,instance = benefites_list)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(request.POST,queryset=benefites_models.Benefits.objects.filter(benefit_type__id=pk),prefix='benefit_create')
                print('benefit_create_formset',benefit_create_formset)
                if user_form.is_valid() and benefit_create_formset.is_valid():
                    post = user_form.save(commit=False)
                    post.save()
                    messages.success(request, 'Benefits updated !!')
                    return HttpResponseRedirect(reverse('benefites-index'))
                else:
                    print("form invalid")
            if request.user.user_type == 'Mother_Organization_admin':
                user_form= benefit_forms.MotherUserBenefitesUpdateForm(request.POST,instance = benefites_list)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(request.POST,queryset=benefites_models.Benefits.objects.filter(benefit_type__id=pk),prefix='benefit_create')
                if user_form.is_valid() and benefit_create_formset.is_valid():
                    post = user_form.save(commit=False)
                    post.save()
                    messages.success(request, 'Benefits updated !!')
                    return HttpResponseRedirect(reverse('benefites-index'))
                else:
                    print("form invalid")
            if request.user.user_type == 'Sister_Organization_admin':
                user_form= benefit_forms.SisterUserBenefitesUpdateForm(request.POST,instance = benefites_list)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(request.POST,queryset=benefites_models.Benefits.objects.filter(benefit_type__id=pk),prefix='benefit_create')
                if user_form.is_valid() and benefit_create_formset.is_valid():
                    post = user_form.save(commit=False)
                    post.save()
                    messages.success(request, 'Benefits updated !!')
                    return HttpResponseRedirect(reverse('benefites-index'))
                else:
                    print("form invalid")
            if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                user_form= benefit_forms.UserBenefitesUpdateForm(request.POST,instance = benefites_list)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(request.POST,queryset=benefites_models.Benefits.objects.filter(benefit_type__id=pk),prefix='benefit_create')
                if user_form.is_valid() and benefit_create_formset.is_valid():
                    post = user_form.save(commit=False)
                    post.save()
                    messages.success(request, 'Benefits updated !!')
                    return HttpResponseRedirect(reverse('benefites-index'))
                else:
                    print("form invalid")
            
        else:
            if request.user.is_superuser==True:
                user_form = benefit_forms.SuperUserBenefitesupdateForm(instance = benefites_list)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                user_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=benefites_list.mother_organization.id)
                user_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=benefites_list.sister_organization.id)

                context = {
                    'user_form':user_form,
                    'user_permission_list': user_permission_list,
                    }
            #    return render(request,'payroll/benefites/update.html',context)
            elif request.user.user_type == 'Mother_Organization_admin':
                user_form = benefit_forms.MotherUserBenefitesUpdateForm(instance = benefites_list)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                user_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=benefites_list.sister_organization.id)
                user_form.fields['designation'].queryset=designation_models.Designations.objects.filter(branch__id=benefites_list.branch.id)
                context = {
                    'user_form':user_form,
                    'user_permission_list': user_permission_list
                    }
            if request.user.user_type == 'Sister_Organization_admin':
                user_form = benefit_forms.SisterUserBenefitesUpdateForm(instance = benefites_list)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                user_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=benefites_list.sister_organization.id)
                user_form.fields['designation'].queryset=designation_models.Designations.objects.filter(branch__id=benefites_list.branch.id)
                context = {
                    'user_form':user_form,
                    'user_permission_list': user_permission_list,
                    }
            if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                user_form = benefit_forms.UserBenefitesUpdateForm(instance = benefites_list)
                notification=global_function.notifications(request)
                benefit_create_formset = benefit_forms.BenefitCreateFormset(prefix='benefit_create')
                user_form.fields['department'].queryset=department_models.Departments.objects.filter(branch__id=benefites_list.branch.id)
                user_form.fields['designation'].queryset = designation_models.Designations.objects.filter(branch__id=benefites_list.branch.id)
                context = {
                    'user_form':user_form,
                    'notification':notification,
                    'user_permission_list': user_permission_list
                    }
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':   
            context = {
                'user_form':user_form,
                'notification':notification, 
                'user_permission_list': user_permission_list,
                }
            return render(request,'payroll/benefites/update.html',context)
        else:
            context={
                'user_form':user_form,
                'user_permission_list': user_permission_list,
            }
            return render(request,'payroll/benefites/update.html',context)       

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 

def benefites_delete_view(request,pk):
    user_permission_list = permission_function.has_permissions(request)
    if 'benefits_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        selected_benefites = get_object_or_404(benefites_models.Benefits, id = pk)
        selected_benefites.delete()
        messages.success(request, 'Benefites deleted !!')
        return HttpResponseRedirect(reverse('benefites-index'))
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 

@login_required
def benefit_type_load(request):
    branch_id = request.GET.get('branch')
    print(branch_id)
    benefit = benefites_models.BenefitTypes.objects.filter(branch__id=branch_id)
    print(benefit)
    return render(request, 'payroll/benefites/load_benefit_type.html',{'benefit': benefit})


def search_benefit_type_view(request):
    if request.user.is_superuser == True:
        benefit_type= request.GET.get('benefit_type')
        benefit_type_list = benefites_models.BenefitTypes.objects.filter(name__icontains=benefit_type)| benefites_models.BenefitTypes.objects.filter(benefit_types__icontains=benefit_type)|benefites_models.BenefitTypes.objects.filter(amount__icontains=benefit_type)|benefites_models.BenefitTypes.objects.filter(how_much__icontains=benefit_type)
    elif request.user.user_type == 'Mother_Organization_admin':
        benefit_type= request.GET.get('benefit_type')
        benefit_type_list = benefites_models.BenefitTypes.objects.filter(name__icontains=benefit_type,mother_organization=request.user.mother_organization)| benefites_models.BenefitTypes.objects.filter(benefit_types__icontains=benefit_type,mother_organization=request.user.mother_organization)|benefites_models.BenefitTypes.objects.filter(amount__icontains=benefit_type,mother_organization=request.user.mother_organization)|benefites_models.BenefitTypes.objects.filter(how_much__icontains=benefit_type,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        benefit_type= request.GET.get('benefit_type')
        benefit_type_list = benefites_models.BenefitTypes.objects.filter(name__icontains=benefit_type,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)| benefites_models.BenefitTypes.objects.filter(benefit_types__icontains=benefit_type,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|benefites_models.BenefitTypes.objects.filter(amount__icontains=benefit_type,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|benefites_models.BenefitTypes.objects.filter(how_much__icontains=benefit_type,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        benefit_type= request.GET.get('benefit_type')
        benefit_type_list = benefites_models.BenefitTypes.objects.filter(name__icontains=benefit_type,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)| benefites_models.BenefitTypes.objects.filter(benefit_types__icontains=benefit_type,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|benefites_models.BenefitTypes.objects.filter(amount__icontains=benefit_type,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|benefites_models.BenefitTypes.objects.filter(how_much__icontains=benefit_type,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'payroll/benefit_type_setup/search.html', {'benefit_type_list':benefit_type_list })


def search_benefites_view(request):
    if request.user.is_superuser == True:
        benefites= request.GET.get('benefites')
        benefites_list=benefites_models.Benefits.objects.filter(benefit_type__name__icontains=benefites)|benefites_models.Benefits.objects.filter(designation__name_en__icontains=benefites)|benefites_models.Benefits.objects.filter(branch__name_en__icontains=benefites)|benefites_models.Benefits.objects.filter(benefit_type__amount__icontains=benefites)
    elif request.user.user_type == 'Mother_Organization_admin': 
        benefites= request.GET.get('benefites')
        benefites_list=benefites_models.Benefits.objects.filter(benefit_type__name__icontains=benefites,mother_organization=request.user.mother_organization)|benefites_models.Benefits.objects.filter(designation__name_en__icontains=benefites,mother_organization=request.user.mother_organization)|benefites_models.Benefits.objects.filter(branch__name_en__icontains=benefites,mother_organization=request.user.mother_organization)|benefites_models.Benefits.objects.filter(benefit_type__amount__icontains=benefites,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin': 
        benefites= request.GET.get('benefites')
        benefites_list=benefites_models.Benefits.objects.filter(benefit_type__name__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|benefites_models.Benefits.objects.filter(designation__name_en__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|benefites_models.Benefits.objects.filter(branch__name_en__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|benefites_models.Benefits.objects.filter(benefit_type__amount__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)

    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular': 
        benefites= request.GET.get('benefites')
        benefites_list=benefites_models.Benefits.objects.filter(benefit_type__name__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|benefites_models.Benefits.objects.filter(designation__name_en__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|benefites_models.Benefits.objects.filter(branch__name_en__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|benefites_models.Benefits.objects.filter(benefit_type__amount=benefites, mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)    
    return render(request, 'payroll/benefites/search.html', {'benefites_list':benefites_list })

@login_required
def load_benefit_type(request):
    branch_id = request.GET.get('branch_id')
    benefit_type =benefites_models.BenefitTypes.objects.filter(branch__id=branch_id)
    return render(request, 'payroll/benefites/benefit_type_dropdown_list_options.html', {'benefit_type': benefit_type})