
from django.shortcuts import render

from django.urls import reverse_lazy,reverse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from bootstrap_modal_forms.generic import (
  BSModalCreateView,
  BSModalUpdateView,
) 
from django.http import HttpResponse
from django.contrib.auth.mixins import LoginRequiredMixin

from mother_organization_app.models import branch_models, sister_organization_models

from ..models import user_models
from ..forms import user_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from permission_app.views import permission_function
from permission_app.models import permission_models
class user_create_view(BSModalCreateView,LoginRequiredMixin):
    template_name = 'registration_app/users/regular_user/create.html'
    form_class = user_forms.UserCreateForm
    success_message = 'Success: User created.'
    success_url = reverse_lazy('user_index')
    
    # def form_invalid(self, form):
    #     print(form.errors)
    #     return HttpResponse("Sorry Lenght Of Users Already Exists")
    def form_valid(self, form):
        if self.request.user.user_type == 'Branch':
            mother_organization = self.request.user.mother_organization
            sister_organization = self.request.user.sister_organization
            branch_organization = self.request.user.branch

            max_user = mother_organization.number_of_user
            users_of_mother_organizatin_admin = user_models.Users.objects.filter(mother_organization__id=mother_organization.id)
            length_of_users = len(users_of_mother_organizatin_admin)
            print('L',length_of_users)
            if length_of_users < max_user:
                sister_organization_has_has_branch_concern = self.request.user.sister_organization
                if sister_organization_has_has_branch_concern == False:
                    messages.error(self.request, 'Branch Admin Create Not Possible')
                    return render(self.request,'registration_app/users/regular_user/index.html')
                form.instance.mother_organization = mother_organization
                form.instance.sister_organization = sister_organization
                form.instance.branch = branch_organization
                
                return super().form_valid(form)
            messages.error(self.request, 'Sorry Lenght Of Users Already Exists')
            return render(self.request,'registration_app/users/regular_user/index.html')
        
        elif self.request.user.user_type == 'Sister_Organization_admin':
            mother_organization = self.request.user.mother_organization
            sister_organization = self.request.user.sister_organization
            max_user = mother_organization.number_of_user
            users_of_mother_organizatin_admin = user_models.Users.objects.filter(mother_organization__id=mother_organization.id)
            length_of_users = len(users_of_mother_organizatin_admin)

            if length_of_users < max_user:
                sister_organization_has_has_branch_concern = self.request.user.sister_organization
                if sister_organization_has_has_branch_concern == False:
                    messages.error(self.request, 'Sister Admin Create Not Possible')
                    return render(self.request,'registration_app/users/regular_user/index.html')
                form.instance.mother_organization = mother_organization
                form.instance.sister_organization = sister_organization                
                return super().form_valid(form)
            messages.error(self.request, 'Sorry Lenght Of Users Already Exists')
            return render(self.request,'registration_app/users/regular_user/index.html')
        
        
        elif self.request.user.user_type == 'Mother_Organization_admin':
            mother_organization = self.request.user.mother_organization
            max_user = mother_organization.number_of_user
            users_of_mother_organizatin_admin = user_models.Users.objects.filter(mother_organization__id=mother_organization.id)
            length_of_users = len(users_of_mother_organizatin_admin)

            if length_of_users < max_user:
                sister_organization_has_has_branch_concern = self.request.user.sister_organization
                if sister_organization_has_has_branch_concern == False:
                    messages.error(self.request, 'Sister Admin Create Not Possible')
                    return render(self.request,'registration_app/users/regular_user/index.html')
                form.instance.mother_organization = mother_organization
                return super().form_valid(form)
            messages.error(self.request, 'Sorry Lenght Of Users Already Exists')
            return render(self.request,'registration_app/users/regular_user/index.html')
        
        
        elif self.request.user.is_superuser == True:
            # mother_organization = self.request.user.mother_organization
            # sister_organization = self.request.user.sister_organization
            # branch_organization = self.request.user.branch
            mother_organization = form.cleaned_data['mother_organization']
            max_user = mother_organization.number_of_user
            users_of_mother_organizatin_admin = user_models.Users.objects.filter(mother_organization__id=mother_organization.id)
            length_of_users = len(users_of_mother_organizatin_admin)

            if length_of_users < max_user:
                sister_organization_has_has_branch_concern = self.request.user.sister_organization
                if sister_organization_has_has_branch_concern == False:
                    return HttpResponse("Branch Admin Create Not Possible")
                # form.instance.mother_organization = mother_organization
                # form.instance.sister_organization = sister_organization
                # form.instance.branch = branch_organization
                
                return super().form_valid(form)
            return HttpResponse("Sorry Lenght Of Users Already Exists")
    
    

class super_admin_update_view(BSModalUpdateView,LoginRequiredMixin):
    model = get_user_model()
    template_name = 'registration_app/users/update.html'
    form_class = user_forms.SuperUserUpdateForm
    success_message = 'Success: User updated.'
    success_url = reverse_lazy('mother_admin_user_index')
    def form_valid(self, form):
        
        print('form',form.errors)
        if form.cleaned_data['user_type'] == 'Mother_Organization_admin':
            print(self.request.POST)
            if form.cleaned_data['mother_organization'] == None or form.cleaned_data['sister_organization'] != None or form.cleaned_data['branch'] != None:
                print('Organization Invalid')
                return HttpResponse("Form Mother_Organization_admin Invalid")
            else:
                return super().form_valid(form)

        elif form.cleaned_data['user_type'] == 'Sister_Organization_admin':
            if form.cleaned_data['mother_organization'] == None or form.cleaned_data['sister_organization'] == None or form.cleaned_data['branch'] != None:
                print('Organization Invalid')
                return HttpResponse("Form Sister_Organization_admin Invalid")
            else:
                return super().form_valid(form)

        elif form.cleaned_data['user_type'] == 'Branch':
            print(self.request.POST)
            if form.cleaned_data['mother_organization'] == None or form.cleaned_data['sister_organization'] == None or form.cleaned_data['branch'] == None:
                print('Organization Invalid')
                return HttpResponse("Form Sister_Organization_admin Invalid")
            else:
                return super().form_valid(form)

    

class mother_organization_admin_create_view(BSModalCreateView,LoginRequiredMixin):
    template_name = 'registration_app/users/mother_admin/create.html'
    form_class = user_forms.MotherOrganizationAdminCreateForm
    success_message = 'Success: User created.'
    success_url = reverse_lazy('mother_admin_user_index')


class mother_organization_admin_update_view(BSModalUpdateView,LoginRequiredMixin):
    model = get_user_model()
    template_name = 'registration_app/users/mother_admin/update.html'
    form_class = user_forms.MotherAdminUserUpdateForm
    success_message = 'Success: User updated.'
    success_url = reverse_lazy('mother_admin_user_index')

    def form_valid(self, form):
        if form.cleaned_data['user_type'] == 'Sister_Organization_admin':
            if form.cleaned_data['mother_organization'] == None or form.cleaned_data['sister_organization'] == None or form.cleaned_data['branch'] != None:
                print('Organization Invalid')
                return HttpResponse("Form Sister_Organization_admin Invalid")
            else:
                return super().form_valid(form)

        if form.cleaned_data['user_type'] == 'Branch':
            if form.cleaned_data['mother_organization'] == None or form.cleaned_data['sister_organization'] == None or form.cleaned_data['branch'] == None:
                print('Organization Invalid')
                return HttpResponse("Form Sister_Organization_admin Invalid")
            else:
                return super().form_valid(form)
            
@login_required
def mother_admin_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_user = get_object_or_404(user_models.Users, id = pk)   
            selected_user.delete()
            messages.success(request, 'User Is Deleted')
            return redirect('mother_admin_user_index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('mother_admin_user_index'))




class sister_organization_admin_create_view(BSModalCreateView,LoginRequiredMixin):
    template_name = 'registration_app/users/sister_admin/create.html'
    form_class = user_forms.SisterOrganizationAdminCreateForm
    success_message = 'Success: User created.'
    success_url = reverse_lazy('sister_admin_user_index')
    def form_valid(self, form):
        if self.request.user.is_superuser == True:
            mother_organization = form.cleaned_data['mother_organization']
            max_user = mother_organization.number_of_user
            users_of_mother_organizatin_admin = user_models.Users.objects.filter(mother_organization__id=mother_organization.id)
            length_of_users = len(users_of_mother_organizatin_admin)
            if length_of_users < max_user:
                mother_organization_has_has_sister_concern = form.cleaned_data['mother_organization'].has_sister_concern
                if mother_organization_has_has_sister_concern == False:
                    return HttpResponse("Sister Organization Admin Create Not Possible")
                return super().form_valid(form)
            return HttpResponse("Sorry Lenght Of Users Already Exists")
        elif self.request.user.user_type == 'Mother_Organization_admin':
        
            mother_organization = self.request.user.mother_organization
            max_user = mother_organization.number_of_user
            users_of_mother_organizatin_admin = user_models.Users.objects.filter(mother_organization__id=mother_organization.id)
            length_of_users = len(users_of_mother_organizatin_admin)
            
            if length_of_users < max_user:
                sister_organization_has_has_branch_concern = self.request.user.sister_organization
                if sister_organization_has_has_branch_concern == False:
                    messages.error(self.request, 'Sister Branch Admin Create Not Possible')
                    return render(self.request,'registration_app/users/branch_admin/index.html')
                form.instance.mother_organization = mother_organization
                return super().form_valid(form)
            messages.error(self.request, 'Sorry Lenght Of Users Already Exists')
            return render(self.request,'registration_app/users/sister_admin/create.html')
        
    
    



class sister_organization_admin_update_view(BSModalUpdateView,LoginRequiredMixin):
    model = get_user_model()
    template_name = 'registration_app/users/sister_admin/update.html'
    form_class = user_forms.SisterAdminUserUpdateForm
    success_message = 'Success: User updated.'
    success_url = reverse_lazy('sister_admin_user_index')

    def form_valid(self, form):
        if form.cleaned_data['user_type'] == 'Branch':
            if form.cleaned_data['mother_organization'] == None or form.cleaned_data['sister_organization'] == None or form.cleaned_data['branch'] == None:
                print('Organization Invalid')
                return HttpResponse("Form Sister_Organization_admin Invalid")
            else:
                return super().form_valid(form)
            

@login_required
def sister_admin_delete_view(request,pk):
    if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
        try:
            selected_user = get_object_or_404(user_models.Users, id = pk)   
            selected_user.delete()
            messages.success(request, 'User Is Deleted')
            return redirect('sister_admin_user_index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('sister_admin_user_index'))


class branch_organization_admin_create_view(BSModalCreateView,LoginRequiredMixin):
    template_name = 'registration_app/users/branch_admin/create.html'
    form_class = user_forms.BranchOrganizationAdminCreateForm
    success_message = 'Success: User created.'
    success_url = reverse_lazy('branch_admin_user_index')
    def form_invalid(self, form):
        print(form.errors.as_data())
    #     messages.error(self.request, 'Sorry Lenght Of Users Already Exists')
        # return render(self.request,'registration_app/users/branch_admin/create.html')
        
    
    def form_valid(self, form):
        if self.request.user.user_type == 'Mother_Organization_admin' or self.request.user.user_type == 'Sister_Organization_admin' or self.request.user.is_superuser == True:

            if self.request.user.user_type == 'Sister_Organization_admin':
                mother_organization = self.request.user.mother_organization
                sister_organization = self.request.user.sister_organization

                max_user = mother_organization.number_of_user
                users_of_mother_organizatin_admin = user_models.Users.objects.filter(mother_organization__id=mother_organization.id)
                length_of_users = len(users_of_mother_organizatin_admin)

                if length_of_users < max_user:
                    sister_organization_has_has_branch_concern = self.request.user.sister_organization
                    if sister_organization_has_has_branch_concern == False:
                        messages.error(self.request, 'Branch Admin Create Not Possible')
                        return render(self.request,'registration_app/users/branch_admin/index.html')
                    form.instance.mother_organization = mother_organization
                    form.instance.sister_organization = sister_organization
                    return super().form_valid(form)
                messages.error(self.request, 'Sorry Lenght Of Users Already Exists')
                return render(self.request,'registration_app/users/branch_admin/index.html')
            
        
            elif self.request.user.user_type == 'Mother_Organization_admin':
                mother_organization = self.request.user.mother_organization
                max_user = mother_organization.number_of_user
                users_of_mother_organizatin_admin = user_models.Users.objects.filter(mother_organization__id=mother_organization.id)
                length_of_users = len(users_of_mother_organizatin_admin)
                
                if length_of_users < max_user:
                    sister_organization_has_has_branch_concern = self.request.user.sister_organization
                    if sister_organization_has_has_branch_concern == False:
                        messages.error(self.request, 'Sister Branch Admin Create Not Possible')
                        return render(self.request,'registration_app/users/branch_admin/index.html')
                    form.instance.mother_organization = mother_organization
                    return super().form_valid(form)
                messages.error(self.request, 'Sorry Lenght Of Users Already Exists')
                return render(self.request,'registration_app/users/branch_admin/index.html')
        
            elif self.request.user.is_superuser == True:

                mother_organization = form.cleaned_data['mother_organization']
                max_user = mother_organization.number_of_user
                users_of_mother_organizatin_admin = user_models.Users.objects.filter(mother_organization__id=mother_organization.id)
                length_of_users = len(users_of_mother_organizatin_admin)

                if length_of_users < max_user:
                    sister_organization_has_has_branch_concern = form.cleaned_data['sister_organization'].has_branch_concern
                    if sister_organization_has_has_branch_concern == False:
                        return HttpResponse("Branch Admin Create Not Possible")
                    return super().form_valid(form)
                return HttpResponse("Sorry Lenght Of Users Already Exists")
            

class branch_organization_admin_update_view(BSModalUpdateView,LoginRequiredMixin):
    model = get_user_model()
    template_name = 'registration_app/users/branch_admin/create.html'
    form_class = user_forms.BranchOrganizationAdminCreateForm
    success_message = 'Success: User updated.'
    success_url = reverse_lazy('branch_admin_user_index')
    


@login_required
def branch_admin_delete_view(request,pk):
    if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin' or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Branch':
        try:
            print("Hello delete") 
            selected_user = get_object_or_404(user_models.Users, id = pk)  
            
            selected_user.delete()
            messages.success(request, 'User Is Deleted')
            
            return redirect('branch_admin_user_index')
        except:
            messages.error(request, 'Delete is not possible')
            return redirect('branch_admin_user_index')


class user_update_view(BSModalUpdateView,LoginRequiredMixin):
    model = get_user_model()
    template_name = 'registration_app/users/update.html'
    form_class = user_forms.UserChangeForm
    success_message = 'Success: User updated.'
    success_url = reverse_lazy('user_index')
    
    
    
    
@login_required
def regular_user_delete_view(request,pk):
    if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin' or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Branch':
        try:
            selected_user = get_object_or_404(user_models.Users, id = pk)   
            selected_user.delete()
            messages.success(request, 'User Is Deleted')
            return redirect('user_index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('user_index'))

    
@login_required
def mother_admin_index_view(request):
    if request.user.is_superuser == True:
        users_list = user_models.Users.objects.filter(user_type='Mother_Organization_admin')
        page = request.GET.get('page', 1)
        paginator = Paginator(users_list, 100)
        try:
            users = paginator.page(page)
        except PageNotAnInteger:
            users = paginator.page(1)
        except EmptyPage:
            users = paginator.page(paginator.num_pages)
            
        context = {
            'users_list':users,
        }
        
        return render(request,'registration_app/users/mother_admin/index.html',context)
    




@login_required
def sister_admin_index_view(request):
    if request.user.is_superuser == True:
        users_list = user_models.Users.objects.filter(user_type='Sister_Organization_admin')
        page = request.GET.get('page', 1)
        paginator = Paginator(users_list, 100)
        try:
            users = paginator.page(page)
        except PageNotAnInteger:
            users = paginator.page(1)
        except EmptyPage:
            users = paginator.page(paginator.num_pages)
        context = {
            'users_list':users,
        }
        return render(request,'registration_app/users/sister_admin/index.html',context)
    elif request.user.user_type == 'Mother_Organization_admin':
        users_list = user_models.Users.objects.filter(user_type='Sister_Organization_admin',mother_organization__id= request.user.mother_organization.id)
        page = request.GET.get('page', 1)
        paginator = Paginator(users_list, 100)
        try:
            users = paginator.page(page)
        except PageNotAnInteger:
            users = paginator.page(1)
        except EmptyPage:
            users = paginator.page(paginator.num_pages)
        context = {
            'users_list':users,
        }
        
        return render(request,'registration_app/users/sister_admin/index.html',context)
        
    else:
        return HttpResponse("Sorry You are not Super User")



@login_required
def branch_admin_index_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'user_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        notification=global_function.notifications(request)
        if request.user.is_superuser == True:
            users_list = user_models.Users.objects.filter(user_type='Branch')
            
        elif request.user.user_type == 'Mother_Organization_admin':
            users_list = user_models.Users.objects.filter(mother_organization__id= request.user.mother_organization.id, user_type='Branch')
            
        elif request.user.user_type == 'Sister_Organization_admin':
            users_list = user_models.Users.objects.filter(sister_organization__id= request.user.sister_organization.id, user_type='Branch')

        elif request.user.user_type == 'Branch':
            users_list = user_models.Users.objects.filter(branch__id=request.user.branch_id,sister_organization__id= request.user.sister_organization.id,mother_organization__id= request.user.mother_organization.id,user_type='Branch')
        page = request.GET.get('page', 1)
        paginator = Paginator(users_list, 100)
        try:
            users = paginator.page(page)
        except PageNotAnInteger:
            users = paginator.page(1)
        except EmptyPage:
            users = paginator.page(paginator.num_pages)
        context = {
            'users_list':users,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        
        return render(request,'registration_app/users/branch_admin/index.html',context)
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})    

    

def regular_user_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'user_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.is_superuser == True:
            users_list = user_models.Users.objects.filter(user_type='Regular')
            print('user list ', users_list)
        elif request.user.user_type == 'Mother_Organization_admin':
            users_list = user_models.Users.objects.filter(mother_organization__id= request.user.mother_organization.id, user_type='Regular')
            
        elif request.user.user_type == 'Sister_Organization_admin':
            users_list = user_models.Users.objects.filter(sister_organization__id= request.user.sister_organization.id, user_type='Regular')

        elif request.user.user_type == 'Branch':
            users_list = user_models.Users.objects.filter(branch__id=request.user.branch_id,sister_organization__id= request.user.sister_organization.id,mother_organization__id= request.user.mother_organization.id,user_type='Regular')
        
        page = request.GET.get('page', 1)
        paginator = Paginator(users_list, 100)
        try:
            users_list = paginator.page(page)
        except PageNotAnInteger:
            users_list = paginator.page(1)
        except EmptyPage:
            users_list = paginator.page(paginator.num_pages)
        context = {
            'users_list':users_list,
            'user_permission_list': user_permission_list,
        }
        
        return render(request,'registration_app/users/regular_user/index.html',context)
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 


@login_required
def user_delete_view(request,pk):
    selected_users = get_object_or_404(user_models.Users, id = pk)
    if selected_users == request.user:
        return redirect('user_index')
    selected_users.delete()
    if request.user.is_superuser == True:
        return redirect('mother_admin_user_index')
    else:
        return redirect('user_index')


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important!
            messages.success(request, 'Your password successfully updated!')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'registration_app/users/change_password.html', {'form': form})




@login_required
def create_sister_orgazitaion_load(request):
    mother_organization_id = request.GET.get('mother_organization')
    sister_organizations = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
    return render(request, 'registration_app/users/load_data/load_sister_organization.html', {'sister_organizations': sister_organizations})

@login_required
def create_branch_orgazitaion_load(request):
    sister_organization_id = request.GET.get('sister_organization')
    branch_organizations = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
    return render(request, 'registration_app/users/load_data/load_branch_organization.html', {'branch_organizations': branch_organizations})


@login_required
def sister_orgazitaion_load(request):
    mother_organization_id = request.GET.get('mother_organization')
    sister_organizations = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
    return render(request, 'registration_app/users/load_data/load_sister_organization.html', {'sister_organizations': sister_organizations})

@login_required
def branch_orgazitaion_load(request):
    sister_organization_id = request.GET.get('sister_organization')
    branch_organizations = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
    return render(request, 'registration_app/users/load_data/load_branch_organization.html', {'branch_organizations': branch_organizations})


# def search_benefites_view(request):
#     if request.user.is_superuser == True:
#         benefites= request.GET.get('benefites')
#         benefites_list=benefites_models.Benefits.objects.filter(benefit_type__name__icontains=benefites)|benefites_models.Benefits.objects.filter(designation__name_en__icontains=benefites)
#     elif request.user.user_type == 'Mother_Organization_admin': 
#         benefites= request.GET.get('benefites')
#         benefites_list=benefites_models.Benefits.objects.filter(benefit_type__name__icontains=benefites,mother_organization=request.user.mother_organization)|benefites_models.Benefits.objects.filter(designation__name_en__icontains=benefites,mother_organization=request.user.mother_organization) 
#     elif request.user.user_type == 'Sister_Organization_admin': 
#         benefites= request.GET.get('benefites')
#         benefites_list=benefites_models.Benefits.objects.filter(benefit_type__name__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|benefites_models.Benefits.objects.filter(designation__name_en__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)  
#     elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular': 
#         benefites= request.GET.get('benefites')
#         benefites_list=benefites_models.Benefits.objects.filter(benefit_type__name__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|benefites_models.Benefits.objects.filter(designation__name_en__icontains=benefites,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)    
#     return render(request, 'payroll/benefites/search.html', {'benefites_list':benefites_list })

@login_required
def user_mode_crate_views(request):
    if request.user.user_type == 'Branch':
        if request.method == 'POST':
            form=user_forms.BranchAdminUserModeForms(request.POST)
            if form.is_valid():
                user_id=form.cleaned_data['user']
                print('user',user_id)
                users_list = user_models.Users.objects.get(id=user_id.id)
                print('mode',users_list.user_mode)
                if users_list.user_mode == 'regular_mode':
                    user_models.Users.objects.filter(id=user_id.id).update(user_mode='buyer_mode')
                    form = form.save(commit=False)
                    form.save()
                    messages.success(request, 'Success: User Mode update!!')
                    return redirect('user-mode-index')
                else:
                    messages.success(request, 'Success: This User Alrady Mode update!!')
                    return redirect('user-mode-index')
        else:
            form=user_forms.BranchAdminUserModeForms()
            form.fields['user'].queryset = user_models.Users.objects.filter(sister_organization__id = request.user.sister_organization_id,branch__id=request.user.branch.id,user_type='Branch')
            context={
                'form':form,
            }
            return render(request,'registration_app/users/user_mode/create.html',context)



@login_required
def user_mode_index_views(request):
    if request.user.user_type == 'Branch':
        user_list=user_models.UserModes.objects.filter(user__branch__id=request.user.branch.id)
        context={
            'user_list':user_list
        }
        return render(request,'registration_app/users/user_mode/index.html',context)



@login_required
def user_mode_update_view(request,id):
    if request.user.user_type == 'Branch':
        get_user = user_models.UserModes.objects.get(id=id)
        form = user_forms.BranchAdminUserModeUpdateForms(instance=get_user)
        if request.method == 'POST':
            form = user_forms.BranchAdminUserModeUpdateForms(request.POST, instance=get_user)
            if form.is_valid():
                form = form.save(commit=False)
                form.save()
                messages.success(request, 'Success: user Mode update!!')
                return redirect('user-mode-index')
        context = {
            'form': form,
        }
        return render(request,'registration_app/users/user_mode/update.html',context)


@login_required
def user_mode_delete_view(request,pk):
    get_user = user_models.UserModes.objects.get(id=pk)
    try:

        user_models.Users.objects.filter(id=get_user.user.id).update(user_mode='regular_mode')
        selected_user = get_object_or_404(user_models.UserModes, id = pk)   
        selected_user.delete()
        messages.success(request, 'User mode Deleted is')
        return redirect('user-mode-index')
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('user-mode-index'))



@login_required
def management_user_create_views(request):
    if request.user.is_superuser == True:
        form=user_forms.SuperUserManagementCreateForms()
        if request.method == 'POST':
            form=user_forms.SuperUserManagementCreateForms(request.POST)
            if form.is_valid():
                user_id=form.cleaned_data['user']
                user_type=form.cleaned_data['user_type']
                user_list=user_models.Users.objects.filter(id=user_id.id).update(marchant_user_type=user_type)
                form.save()
                messages.success(request, 'Success: Management user Create!!')
                return redirect('management-user-index-merchnat')
        context={
            'form':form,
        }
        return render(request,'registration_app/users/managment_user_create.html',context)

@login_required
def management_user_index_views(request):
    if request.user.is_superuser == True:
        user_list=user_models.ManagementUsers.objects.all()
        context={
            'user_list':user_list
        }
        return render(request,'registration_app/users/managment_user_index.html',context)
@login_required
def management_user_delete_view(request,pk):
    
    try:
        management_user=user_models.ManagementUsers.objects.get(id=pk)
        selected_user = get_object_or_404(user_models.ManagementUsers, id = pk)   
        user_models.Users.objects.filter(id=management_user.user.id).update(marchant_user_type='merchant_not_user')
        selected_user.delete()
        messages.success(request, 'Management user Deleted is')
        return redirect('management-user-index-merchnat')
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('management-user-index-merchnat'))
@login_required
def management_user_update_views(request,pk):
    if request.user.is_superuser == True:
        get_user=user_models.ManagementUsers.objects.get(id=pk)
        form=user_forms.SuperUserManagementCreateForms(instance=get_user)
        if request.method == 'POST':
            form=user_forms.SuperUserManagementCreateForms(request.POST,instance=get_user)
            if form.is_valid():
                user_id=form.cleaned_data['user']
                user_type=form.cleaned_data['user_type']
                user_list=user_models.Users.objects.filter(id=user_id.id).update(marchant_user_type=user_type)
                form.save()
                messages.success(request, 'Success: Management user update!!')
                return redirect('management-user-index-merchnat')
        context={
            'form':form,
        }
        return render(request,'registration_app/users/managment_user_create.html',context)
    

@login_required
def special_user_create_view(request):

    if request.user.is_superuser == True:
        form = user_forms.SuperUserSpecialUserRolesForms()
        if request.method == 'POST':
            form = user_forms.SuperUserSpecialUserRolesForms(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: special User Create!!')
                return redirect('index-user-special')
        context = {
            'form': form,
        }
        return render(request, 'registration_app/special_user/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def special_user_index_views(request):
    if request.user.is_superuser == True:
        user_list=user_models.SpecialUserRoles.objects.all()
        context={
            'user_list':user_list
        }
        return render(request, 'registration_app/special_user/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    
@login_required
def special_user_delete_view(request,pk):
    
    try:
        selected_user = get_object_or_404(user_models.SpecialUserRoles, id = pk)   
        selected_user.delete()
        messages.success(request, 'special user Deleted is')
        return redirect('index-user-special')
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('index-user-special'))
    
@login_required
def special_user_update_views(request,pk):
    if request.user.is_superuser == True:
        get_user=user_models.SpecialUserRoles.objects.get(id=pk)
        form=user_forms.SuperUserSpecialUserRolesUpdateForms(instance=get_user)
        if request.method == 'POST':
            form=user_forms.SuperUserSpecialUserRolesUpdateForms(request.POST,instance=get_user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: special user update!!')
                return redirect('index-user-special')
        context={
            'form':form,
        }
        return render(request, 'registration_app/special_user/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def hr_special_user_create_view(request):
    if request.user.special_users == True:
        user_list=user_models.SpecialUserRoles.objects.filter(user=request.user,module='hr')
        context = {
            'user_list': user_list,
        }
        return render(request, 'registration_app/special_user_hr/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    


@login_required
def hr_special_user_role_change_view(request):
    if request.user.special_users == True:
        user_list = request.POST.getlist('user_role')
        print('user_list',user_list)
        for user in user_list :
            get_user=user_models.SpecialUserRoles.objects.get(id=user)
            if get_user.role=='mother_admin':
                temp_user=user_models.Users.objects.filter(id=get_user.user.id).update(user_type='Mother_Organization_admin',mother_organization=get_user.mother_organization)
            elif get_user.role=='sister_admin':
                temp_user=user_models.Users.objects.filter(id=get_user.user.id).update(user_type='Sister_Organization_admin',mother_organization=get_user.mother_organization,sister_organization=get_user.sister_organization)
            elif get_user.role=='branch_admin':
                temp_user=user_models.Users.objects.filter(id=get_user.user.id).update(user_type='Branch',mother_organization=get_user.mother_organization,sister_organization=get_user.sister_organization,branch=get_user.branch)
                permissions = permission_models.UserPermissions.objects.filter(user__id=get_user.user.id).delete()
                permission_list=['absent_Report', 'actual_salary_sheet_reports_index', 'Attendance_bonus', 'Attendance_Bonus_Report', 'attendance_bonus_reports_index', 'attendance_device_add', 'attendance_device_delete', 'attendance_device_index', 'attendance_device_log_add', 'attendance_device_update', 'attendance_device_view', 'attendance_general_reports_index', 'attendance_log_add', 'attendance_log_delete', 'attendance_log_index', 'attendance_log_update', 'attendance_log_view', 'attendance_summary_reports', 'bank_salary_reports', 'benefits_add', 'benefits_delete', 'benefits_index', 'benefits_update', 'benefits_view', 'benefit_type_add', 'benefit_type_delete', 'benefit_type_index', 'benefit_type_update', 'benefit_type_view', 'biometric_id_add', 'biometric_id_delete', 'biometric_id_index', 'biometric_id_update', 'biometric_id_view', 'bonus_add', 'bonus_delete', 'bonus_index', 'bonus_update', 'bonus_view', 'branch_add', 'branch_delete', 'branch_index', 'branch_update', 'branch_view', 'daily_attendance_reports_index', 'department_add', 'department_delete', 'department_index', 'department_update', 'department_view', 'designation_add', 'designation_delete', 'designation_index', 'designation_permission_add', 'designation_permission_delete', 'designation_permission_index', 'designation_permission_update', 'designation_permission_view', 'designation_update', 'designation_view', 'Eid_bonus', 'Eid_bonus_Delete', 'Eid_Bonus_Report', 'eid_bonus_reports_index', 'employee_add', 'employee_apointment_litter_add', 'employee_delete', 'employee_import_file_for_xl', 'employee_index', 'employee_reports_index', 'employee_resign_create', 'employee_resign_report', 'employee_update', 'employee_view', 'holiday_add', 'holiday_attendance_reports_index', 'holiday_delete', 'holiday_index', 'holiday_update', 'holiday_view', 'increment_entry', 'increment_entry_index', 'increment_Report', 'intime_outime_Report', 'late_summary_reports_index', 'leave_allocation_add', 'leave_allocation_delete', 'leave_allocation_index', 'leave_allocation_update', 'leave_allocation_view', 'leave_aplication_add', 'leave_aplication_delete', 'leave_aplication_index', 'leave_aplication_update', 'leave_aplication_view', 'leave_Application_Details', 'leave_Approvals', 'leave_Approved_Details', 'leave_audit_reports_index', 'leave_balance_reports_index', 'leave_balance_view', 'leave_reject_Details', 'leftee_sheet_add', 'leftee_sheet_delete', 'leftee_sheet_index', 'leftee_sheet_update', 'leftee_sheet_view', 'mercy_time_add', 'mercy_time_delete', 'mercy_time_index', 'mercy_time_update', 'mercy_time_view', 'mother_organization_add', 'mother_organization_delete', 'mother_organization_index', 'mother_organization_update', 'mother_organization_view', 'movement_add', 'Movement_Application_Details', 'Movement_Approvals', 'Movement_Approved_Details', 'movement_attendance_index', 'movement_delete', 'movement_index', 'Movement_reject_Details', 'movement_reports_index', 'movement_update', 'movement_view', 'Night_bonus', 'Night_Bonus_Report', 'night_bonus_reports_index', 'over_time_setup_add', 'over_time_setup_delete', 'over_time_setup_index', 'over_time_setup_update', 'over_time_setup_view', 'salary_costing_reports', 'salary_sheet_add', 'salary_sheet_delete', 'salary_sheet_index', 'salary_sheet_reports_index', 'salary_sheet_update', 'salary_sheet_view', 'show_causes_add', 'show_causes_delete', 'show_causes_index', 'show_causes_reports_index', 'show_causes_update', 'show_causes_view', 'single_employee_leave_audit_reports_index', 'single_employee_monthly_attendance_reports_index', 'sister_organization_add', 'sister_organization_delete', 'sister_organization_index', 'sister_organization_update', 'sister_organization_view', 'today_absent_reports', 'today_present_reports', 'user_add', 'user_delete', 'user_index', 'user_permission_add', 'user_permission_delete', 'user_permission_index', 'user_permission_update', 'user_permission_view', 'user_update', 'user_view', 'working_shift_setup_add', 'working_shift_setup_delete', 'working_shift_setup_index', 'working_shift_setup_update', 'working_shift_setup_view', 'work_place_add', 'work_place_delete', 'work_place_index', 'work_place_update','hr_employee_transfer']
                for temp in permission_list:
                    permission_models.UserPermissions.objects.create(user=get_user.user,permission=temp)
                
            elif get_user.role=='regular_user':
                temp_user=user_models.Users.objects.filter(id=get_user.user.id).update(user_type='Regular',mother_organization=get_user.mother_organization,sister_organization=get_user.sister_organization,branch=get_user.branch)
                permissions = permission_models.UserPermissions.objects.filter(user__id=get_user.user.id).delete()
                permission_list=['attendance_log_index', 'department_index', 'designation_index', 'holiday_index', 'leave_aplication_add', 'leave_aplication_delete', 'leave_aplication_index', 'leave_aplication_update', 'leave_aplication_view', 'leave_Application_Details', 'leave_Approvals', 'leave_Approved_Details', 'leave_balance_view', 'leave_reject_Details', 'movement_add', 'Movement_Application_Details', 'Movement_Approvals', 'Movement_Approved_Details', 'movement_delete', 'movement_index', 'Movement_reject_Details', 'movement_update', 'movement_view', 'show_causes_add', 'show_causes_index']
                for temp in permission_list:
                    permission_models.UserPermissions.objects.create(user=get_user.user,permission=temp)
        return redirect('role-index-user-special')

    else:
        return render(request, 'permission_app/permission_denied/index.html')