from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from ..models import mother_organization_models,sister_organization_models, branch_models
from ..forms import mother_organization_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpResponseRedirect, HttpResponse
from django.urls import reverse
from django.contrib import messages
from bootstrap_modal_forms.generic import (
  BSModalCreateView,
  BSModalUpdateView,
) 
from django.contrib.auth.mixins import LoginRequiredMixin

class mother_organization_create(BSModalCreateView,LoginRequiredMixin):
    template_name = 'mother_organization/create.html'
    form_class = mother_organization_forms.MotherOrganizationForm
    success_message = 'Success: Mother Origanization created.'
    # messages.success('',success_message)
    success_url = reverse_lazy('mother_organization_index')
    
    def dispatch(self, request, *args, **kwargs):
        
        if self.request.user.is_superuser == True:
            return super(mother_organization_create, self).dispatch(request, *args, **kwargs)
        else:
            return render(request, 'permission_app/permission_denied/index.html')


def is_ajax(request):
    return request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest'


class mother_organization_update_view(BSModalUpdateView,LoginRequiredMixin):
    model = mother_organization_models.MotherOrganizations
    template_name = 'mother_organization/update.html'
    form_class = mother_organization_forms.MotherOrganizationForm
    success_message = 'Success: Mother Origanization updated.'
    success_url = reverse_lazy('mother_organization_index')
    
    def dispatch(self, request, *args, **kwargs):
        
        if self.request.user.is_superuser == True:
            return super(mother_organization_update_view, self).dispatch(request, *args, **kwargs)
        else:
            return render(request, 'permission_app/permission_denied/index.html')

    def form_valid(self, form):
       
        if is_ajax(self.request):
            has_sister_concern = form.cleaned_data['has_sister_concern']
            if has_sister_concern == 'False':
                mother_organization = form.cleaned_data['name_en']
                sister_organizations = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__name_en = mother_organization)
                
                if not sister_organizations:
                    mother_organizations = mother_organization_models.MotherOrganizations.objects.get(name_en = mother_organization)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.create(mother_organization = mother_organizations, name_en = mother_organizations.name_en, name_bn = mother_organizations.name_bn)
                    
                    return super().form_valid(form)
                
                if sister_organizations:
                    messages.error(self.request, 'Please first delete All sister organizations')
                    return redirect("mother_organization_index")
    
        return super().form_valid(form)

@login_required
def mother_organization_index_view(request):

    if request.user.is_superuser == True:
        mother_organizations = mother_organization_models.MotherOrganizations.objects.all().order_by('id')
        page = request.GET.get('page', 1)
        paginator = Paginator(mother_organizations, 20)
        print(paginator)
        try:
            mother_organizations = paginator.page(page)
        except PageNotAnInteger:
            mother_organizations = paginator.page(1)
        except EmptyPage:
            mother_organizations = paginator.page(paginator.num_pages)

        return render(request,'mother_organization/index.html',{'mother_organizations':mother_organizations})
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def mother_organization_delete_view(request,pk):
    if request.user.is_superuser == True:
        try:
            selected_department = get_object_or_404(mother_organization_models.MotherOrganizations, id = pk)   
            selected_department.delete()
            return redirect('mother_organization_index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('mother_organization_index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html')


def search_mother_organization_view(request):
    if request.user.is_superuser == True:
        mother_organization= request.GET.get('mother_organization')
        mother_organization_list=mother_organization_models.MotherOrganizations.objects.filter(name_en__icontains=mother_organization)|mother_organization_models.MotherOrganizations.objects.filter(name_bn__icontains=mother_organization)|mother_organization_models.MotherOrganizations.objects.filter(number_of_user__icontains=mother_organization)
    elif request.user.user_type == 'Mother_Organization_admin':
        mother_organization= request.GET.get('mother_organization')
        mother_organization_list=mother_organization_models.MotherOrganizations.objects.filter(name_en__icontains=mother_organization,mother_organization=request.user.mother_organization)|mother_organization_models.MotherOrganizations.objects.filter(name_bn__icontains=mother_organization,mother_organization=request.user.mother_organization)|mother_organization_models.MotherOrganizations.objects.filter(number_of_user__icontains=mother_organization,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        mother_organization= request.GET.get('mother_organization')
        mother_organization_list=mother_organization_models.MotherOrganizations.objects.filter(name_en__icontains=mother_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|mother_organization_models.MotherOrganizations.objects.filter(name_bn__icontains=mother_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|mother_organization_models.MotherOrganizations.objects.filter(number_of_user__icontains=mother_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        mother_organization= request.GET.get('mother_organization')
        mother_organization_list=mother_organization_models.MotherOrganizations.objects.filter(name_en__icontains=mother_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|mother_organization_models.MotherOrganizations.objects.filter(name_bn__icontains=mother_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|mother_organization_models.MotherOrganizations.objects.filter(number_of_user__icontains=mother_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'mother_organization/search.html', {'mother_organization_list':mother_organization_list})