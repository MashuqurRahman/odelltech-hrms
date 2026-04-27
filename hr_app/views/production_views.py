
from django.shortcuts import render,redirect, get_object_or_404
from hr_app.models import department_models
from ..models import designation_models, designation_models,production_models
from ..forms import designation_forms, global_forms, production_forms
from mother_organization_app.models import branch_models,sister_organization_models, mother_organization_models
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from permission_app.views import permission_function
from datetime import datetime

@login_required
def monthly_prodction_information_create(request):
        if request.user.user_type == 'Branch':
            form = production_forms.BranchMonthlySewingProductionForm()
            if request.method=="POST":
                    form = production_forms.BranchMonthlySewingProductionForm(request.POST)
                    if form.is_valid():
                        instance = form.save(commit=False)
                        instance.create_by_user=request.user
                        instance.branch = request.user.branch


                        instance.save()
                        return redirect('sewing-production-index')


                    else:
                        print("ERRROR", form.errors)



            context = {
                  'form':form,
            }
            return render(request, 'hr_app/production/monthly_production_info_create.html',context)
        else:
            return render(request, 'permission_app/permission_denied/index.html')
        
@login_required
def monthly_prodction_information_index(request):

        if request.user.is_superuser == True:
            sewing_list = production_models.MonthlySewingProductions.objects.all().order_by('-id')
        elif request.user.user_type == 'Mother_Organization_admin':
            sewing_list = production_models.MonthlySewingProductions.objects.filter(branch__mother_organization=request.user.mother_organization).order_by('-id')
        elif request.user.user_type == 'Sister_Organization_admin':
            sewing_list = production_models.MonthlySewingProductions.objects.filter(branch__sister_organization=request.user.sister_organization).order_by('-id')
        elif request.user.user_type == 'Branch':
            sewing_list = production_models.MonthlySewingProductions.objects.filter(branch=request.user.branch).order_by('-id')
        else:
            sewing_list = production_models.MonthlySewingProductions.objects.none()

        page = request.GET.get('page', 1)
        paginator = Paginator(sewing_list, 100)
        try:
            sewing_list = paginator.page(page)
        except PageNotAnInteger:
            sewing_list = paginator.page(1)
        except EmptyPage:
            sewing_list = paginator.page(paginator.num_pages)
        context = {
            'sewing_list':sewing_list,

        }
        return render(request,'hr_app/production/sewing_production_index.html',context)


@login_required
def monthly_prodction_information_delete(request,id):

        if request.user.user_type == 'Branch':

            sewing = production_models.MonthlySewingProductions.objects.get(id=id)
            sewing.delete()
            return redirect('sewing-production-index')
        else:
            return render(request, 'permission_app/permission_denied/index.html')
            
            
@login_required
def monthly_prodction_information_update(request,id):
        instance = production_models.MonthlySewingProductions.objects.get(id=id)

        if request.user.user_type == 'Branch':
            form = production_forms.BranchMonthlySewingProductionForm(instance=instance)
            if request.method=="POST":
                    form = production_forms.BranchMonthlySewingProductionForm(request.POST,instance=instance)
                    if form.is_valid():
                        instance = form.save(commit=False)
                        instance.create_by_user=request.user
                        instance.branch = request.user.branch


                        instance.save()
                        return redirect('sewing-production-index')


                    else:
                        print("ERRROR", form.errors)



            context = {
                  'form':form,
            }
            return render(request, 'hr_app/production/monthly_production_info_create.html',context)
        else:
            return render(request, 'permission_app/permission_denied/index.html')



           
            




           

