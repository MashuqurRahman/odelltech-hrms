from mother_organization_app.models import mother_organization_models
from ..models import sister_organization_models,branch_models
from ..forms import sister_organization_forms
from django.shortcuts import render,get_object_or_404,redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpResponseRedirect, HttpResponse
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required


@login_required
def sister_organization_create_view(request):

    if request.user.is_superuser == True:
        form = sister_organization_forms.SisterOrganizationForm()
        if request.method == "POST":
            form = sister_organization_forms.SisterOrganizationForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Sister Organization created !!')
                return HttpResponseRedirect(reverse('sister_organization_index'))
            print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'sister_organization/create.html', context)

    elif request.user.user_type == 'Mother_Organization_admin':
        form = sister_organization_forms.SisterOrganizationForm()
        if request.method == "POST":
            form = sister_organization_forms.SisterOrganizationForm(request.POST)
            if form.is_valid():
                form = form.save(commit=False)
                form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                form.save()
                messages.success(request, 'Sister Organization created !!')
                return HttpResponseRedirect(reverse('sister_organization_index'))
            print("form invalid")
        context = {
            'form': form
            }
        return render(request, 'sister_organization/create.html', context)
    return render(request, 'permission_app/permission_denied/index.html')


@login_required
def sister_organization_index(request):

    if request.user.is_superuser == True:
        sister_organization_list=None
        if request.method == 'POST':
            form = sister_organization_forms.MotherOrganizationAdminSearchSisterOrganizationForms(request.POST)
            if form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization']
                sister_organization_list = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = int(mother_organization_id.id)).order_by('id')
                context={
                    'sister_organization_list': sister_organization_list,
                    'form': form
                }
                return render(request,'sister_organization/index.html',context)
        else:
            sister_organization_list=sister_organization_models.SisterOrganizations.objects.all()
            form = sister_organization_forms.MotherOrganizationAdminSearchSisterOrganizationForms()
            page = request.GET.get('page', 1)
            paginator = Paginator(sister_organization_list, 100)
            try:
                sister_organization_list= paginator.page(page)
            except PageNotAnInteger:
                sister_organization_list = paginator.page(1)
            except EmptyPage:
                sister_organization_list = paginator.page(paginator.num_pages)
        context={
            'form': form,
            'sister_organization_list': sister_organization_list,
        }
        return render(request,'sister_organization/index.html',context)
    

    if request.user.user_type == 'Mother_Organization_admin':
        sister_organization_list = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
        page = request.GET.get('page', 1)
        paginator = Paginator(sister_organization_list, 100)
        try:
            sister_organization_list= paginator.page(page)
        except PageNotAnInteger:
            sister_organization_list = paginator.page(1)
        except EmptyPage:
            sister_organization_list = paginator.page(paginator.num_pages)
        context={
            'sister_organization_list': sister_organization_list
        }
        
        return render(request,'sister_organization/mother_user_index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    

@login_required
def sister_organization_update_view(request,id):
    if request.user.is_superuser == True:
        sister_organization_obj = sister_organization_models.SisterOrganizations.objects.get(id=id)
        form = sister_organization_forms.SisterOrganizationForm(instance=sister_organization_obj)
        if request.method == "POST":
            form = sister_organization_forms.SisterOrganizationForm(request.POST,instance=sister_organization_obj)
            if form.is_valid():
                has_branch_concern = form.cleaned_data['has_branch_concern']
                sister_organization_name = form.cleaned_data['name_en']
                if has_branch_concern == False:
                    branchs = branch_models.Branches.objects.filter(sister_organization__name_en=sister_organization_name)
                    
                    if branchs != None:
                        messages.error(request, 'Please Delete All Branch !!')
                        context={
                            'form':form
                        }
                        return render(request,'sister_organization/update.html',context)
                form.save()
                messages.success(request, 'Sister Organization updated !!')
                return HttpResponseRedirect(reverse('sister_organization_index'))
            else:
                print("form invalid")
        context={
            'form':form
        }
        return render(request,'sister_organization/update.html',context)

    if request.user.user_type == 'Mother_Organization_admin':
        sister_organization_obj = sister_organization_models.SisterOrganizations.objects.get(id=id)
        form = sister_organization_forms.SisterOrganizationForm(instance=sister_organization_obj)
        if request.method == "POST":
            form = sister_organization_forms.SisterOrganizationForm(request.POST,instance=sister_organization_obj)
            if form.is_valid():
                form = form.save(commit=False)
                form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                form.save()
                messages.success(request, 'Sister Organization updated !!')
                return HttpResponseRedirect(reverse('sister_organization_index'))
            else:
                print("form invalid")
        context={
            'form':form
        }
        return render(request,'sister_organization/update.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required
def sister_organization_delete_view(request,pk):
    if request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            selected_sister_organization = get_object_or_404(sister_organization_models.SisterOrganizations, id = pk)   
            selected_sister_organization.delete()
            messages.success(request, 'Sister Organization deleted')
            return redirect('sister_organization_index')
        except:
            messages.error(request, 'Delete is not possible')
            return redirect('sister_organization_index')
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required
def load_districts(request):
    division_id = request.GET.get('division')
    districts = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
    return render(request, 'sister_organization/district_dropdown_list_options.html', {'districts': districts})


@login_required
def load_thana(request):
    district_id = request.GET.get('district')
    thanas = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
    return render(request, 'sister_organization/thana_dropdown_list_options.html', {'thanas': thanas})

def search_sister_organization_view(request):
    if request.user.is_superuser == True:
        sister_organization= request.GET.get('sister_organization')
        sister_organization_list=sister_organization_models.SisterOrganizations.objects.filter(name_en__icontains=sister_organization)|sister_organization_models.SisterOrganizations.objects.filter(mother_organization__name_en__icontains=sister_organization)
    elif request.user.user_type == 'Mother_Organization_admin':
        sister_organization= request.GET.get('sister_organization')
        sister_organization_list=sister_organization_models.SisterOrganizations.objects.filter(name_en__icontains=sister_organization,mother_organization=request.user.mother_organization)|sister_organization_models.SisterOrganizations.objects.filter(mother_organization__name_en__icontains=sister_organization,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        sister_organization= request.GET.get('sister_organization')
        sister_organization_list=sister_organization_models.SisterOrganizations.objects.filter(name_en__icontains=sister_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|sister_organization_models.SisterOrganizations.objects.filter(mother_organization__name_en__icontains=sister_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        sister_organization= request.GET.get('sister_organization')
        sister_organization_list=sister_organization_models.SisterOrganizations.objects.filter(name_en__icontains=sister_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|sister_organization_models.SisterOrganizations.objects.filter(mother_organization__name_en__icontains=sister_organization,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'sister_organization/search.html', {'sister_organization_list':sister_organization_list})