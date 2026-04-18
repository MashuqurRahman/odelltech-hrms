from ..models import line_list_models, user_management_models
from ..forms import line_list_forms
from django.http import HttpResponseRedirect
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
from hr_app.models import working_place_models
@login_required
def line_list_index(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
        # print('user_obj', user_obj.branch)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type=='Branch':
        line_lists = line_list_models.Line.objects.filter(branch = user_obj.branch)
        page = request.GET.get('page', 1)
        paginator = Paginator(line_lists, 100)
        try:
            line_lists = paginator.page('page')
        except PageNotAnInteger:
            line_lists = paginator.page(1)
        except EmptyPage:
            line_lists = paginator.page(paginator.num_pages)

        context={'line_lists': line_lists}
        
        return render(request, 'ie_app/line_lists/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    


@login_required
def line_list_create_view(request):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type=='Branch' or request.is_superuser==True:
        form = line_list_forms.BranchUserLineListForms()
        form.fields['working_place'].queryset=working_place_models.WorkingPlace.objects.filter(branch__id=user_obj.branch.branch.id)
        if request.method == 'POST':
            form = line_list_forms.BranchUserLineListForms(request.POST)
            form.fields['working_place'].queryset=working_place_models.WorkingPlace.objects.filter(branch__id=user_obj.branch.branch.id)
            if form.is_valid():
                form = form.save(commit=False)
                form.mother_organization=user_obj.mother_organization
                form.sister_organization = user_obj.sister_organization
                form.branch = user_obj.branch
                form.save()
    
                messages.success(request,"Line list is created !!!")
                return HttpResponseRedirect(reverse('line_list_index'))
            else:
                print("Invalid form !!!")
            
        context = {'form': form}
        return render(request, 'ie_app/line_lists/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def line_list_update_view(request,pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type=='Branch':
        group_object = line_list_models.Line.objects.get(id=pk)
        form = line_list_forms.LineListForms(instance=group_object)
        if request.method == 'POST':
            form = line_list_forms.LineListForms(request.POST, instance=group_object)
            if form.is_valid():
                line = form.save(commit=False)
                line.mother_organization=user_obj.mother_organization
                line.save()
                messages.success(request,"Line list updated successfully !!!")
                return HttpResponseRedirect(reverse('line_list_index'))
            else:
                print("Form invalid!!!")
        context = {'form':form}
        return render(request, 'ie_app/line_lists/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    

@login_required
def line_list_delete(request, pk):
    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        return render(request, 'permission_app/permission_denied/account_index.html')
    if user_obj.user_type=='Branch':
        try:
            selected_line = get_object_or_404(line_list_models.Line, id=pk)
            selected_line.delete()
            messages.success(request, "Line is deleted !!!")
            return redirect('line_list_index')
        except:
            messages.error("Delete is not possible!!")
            return redirect('line_list_index')
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def line_list_search(request):
    search_id = request.GET.get('line_list')
    if search_id == None:
        messages.warning(request, "Please enter related value to search")
        return redirect('line_list_index')
    else:
        line_list = line_list_models.Line.objects.filter(name__icontains=search_id)
        context = {'line_list': line_list}
    return render(request, 'ie_app/line_lists/search.html', context)
