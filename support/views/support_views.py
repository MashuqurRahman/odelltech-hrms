from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models,mother_organization_models
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from django.urls import reverse_lazy
from django.core.exceptions import ObjectDoesNotExist
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from registration_app.models import user_models
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse
from django.core.serializers import serialize
from hr_app.models import employee_models
from odelltech_app.models import development_planning_models
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from ..forms import support_forms
from django.http import HttpResponse
# from ..views import global_function
from ..models import support_models
from django.contrib.auth.mixins import LoginRequiredMixin
from permission_app.views.permission_function import has_permissions
import datetime as DT
@login_required
def support_create_view(request):
    if request.method == "POST":
        form = support_forms.SupportForm(request.POST,request.FILES)
        if form.is_valid():
            documents = request.FILES.getlist('supportive_Documents')
            on_behalf_of = form.cleaned_data.get('on_behalf_of')
            if on_behalf_of is not None and on_behalf_of == request.user:
                messages.error(request, "Kindly choose another user to act on behalf of.")
            else:
                support_form = form.save(commit=False)
                support_form.created_by=request.user
                support_form.created_date = timezone.now() + timedelta(hours=6)
                support_form.save()

                for document in documents:
                    support_models.SupportDocuments.objects.create(
                        support=support_form,
                        document=document
                    )
                messages.success(request, 'Success: Application Submitted Successfully!!!')
                return redirect('support-index')
            
        else:
            print(form.errors)
            messages.error(request, "Invalid Form.")
    else:
        form = support_forms.SupportForm()
        form.fields['sub_module_name'].queryset = development_planning_models.SubModule.objects.none()    
    context = {
        'form': form
    }
    return render(request, 'support/create.html', context)


@login_required
def support_index_view(request):
    form = support_forms.SupportFilterForm()
    if request.user.is_superuser or 'support_permission' in request.user.odelltech_permissions:
        support_list=support_models.Support.objects.all().order_by('-id')
        if request.method == "POST":
            form = support_forms.SupportFilterForm(request.POST)
            if form.is_valid():
                module = request.POST.get('module')
                sub_module = request.POST.get('sub_module')
                support_type = request.POST.get('support_type')
                status = request.POST.get('status')

                filters = {}
                if module:
                    filters['module_name'] = module
                if sub_module:
                    filters['sub_module_name'] = sub_module
                if support_type:
                    filters['support_type'] = support_type
                if status:
                    filters['status'] = status

                support_list = support_models.Support.objects.filter(**filters).order_by('-id')
    else:
        support_list = (
            support_models.Support.objects.filter(created_by=request.user)|
            support_models.Support.objects.filter(on_behalf_of=request.user)
        ).order_by('-id')

    page = request.GET.get('page')
    paginator = Paginator(support_list, 30)
    try:
        support_list = paginator.page(page)
    except PageNotAnInteger:
        support_list = paginator.page(1)
    except EmptyPage:
        support_list = paginator.page(paginator.num_pages)

    context={
        'support_list': support_list,
        'form': form
    }
    return render(request, 'support/index.html', context)



@login_required
def support_delete_view(request,pk):
    try:
        selected_support = get_object_or_404(support_models.Support, id = pk)
        selected_support.delete()
        messages.success(request, 'Success: Application Deleted Successfully!!!')
        return HttpResponseRedirect(reverse('support-index'))
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('support-index'))

@login_required
def support_details_view(request, pk):
    get_obj = support_models.Support.objects.get(id=pk)
    support_documents = support_models.SupportDocuments.objects.filter(support__id=pk)
    form = support_forms.SupportManageForm()
    form.fields['action'].initial = get_obj.status
    form.fields['comment'].initial = get_obj.odelltech_comment
    form.fields['tentative_release_date'].initial = get_obj.expected_delivery_date
    form.fields['why_this_req'].initial = get_obj.why_this_req
    if request.method=='POST':
        form = support_forms.SupportManageForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    status = form.cleaned_data.get('action')
                    comment = form.cleaned_data.get('comment')
                    why_this_req = form.cleaned_data.get('why_this_req')
                    release_date = form.cleaned_data.get('tentative_release_date')
                    sent_requirement = form.cleaned_data.get('send_to_requirements')
                    today = DT.date.today()
                    # if status == 'acknowledged':
                    #     today = DT.date.today()
                    #     if get_obj.support_type=='new':
                    #         delivery_date = today + DT.timedelta(days=7)
                    #     elif get_obj.support_type=='change':
                    #         delivery_date = today + DT.timedelta(days=4)
                    #     elif get_obj.support_type=='bug':
                    #         delivery_date = today + DT.timedelta(days=0)
                    #     support_models.Support.objects.filter(id=pk).update(status=status, expected_delivery_date=delivery_date, odelltech_comment=comment, support_user=request.user, why_this_req=why_this_req, support_time = timezone.now())  
                    # else:
                    #     support_models.Support.objects.filter(id=pk).update(status=status, odelltech_comment=comment, why_this_req=why_this_req, support_user=request.user, support_time = timezone.now())
                    if release_date and release_date < today:
                        messages.warning(request, "Release date cannot be earlier than today.")
                    elif sent_requirement and development_planning_models.InitialRequirements.objects.filter(support = get_obj.id).exists():
                        messages.warning(request, "This support already exists in the requirements!!!")
                        return redirect("support-details", get_obj.id)
                    elif sent_requirement and status != 'pending' and why_this_req == '':
                        messages.warning(request, "Please fill up why this requirements field in the form.")
                    elif sent_requirement and status != 'pending':
                        support_models.Support.objects.filter(id=pk).update(status=status, expected_delivery_date=release_date, odelltech_comment=comment, support_user=request.user, why_this_req=why_this_req, support_time = timezone.now())    
                        development_planning_models.InitialRequirements.objects.create(
                            support=get_obj,
                            client_user=request.user,
                            module=get_obj.module_name,
                            sub_module=get_obj.sub_module_name,
                            task=get_obj.brief_discirption,
                            why_this_req=why_this_req,
                            task_type=get_obj.support_type,
                            assigned_delivery_engineer=request.user,
                            document=get_obj.supportive_Documents
                        )
                        messages.success(request, "This support request has been successfully sent to the requirements.")
                        return redirect('support-index')
                    elif sent_requirement and status == 'pending':
                        messages.warning(request, "Could not sent to the requirements. Status is pending")
                    else:
                        support_models.Support.objects.filter(id=pk).update(status=status, expected_delivery_date=release_date, odelltech_comment=comment, support_user=request.user, why_this_req=why_this_req, support_time = timezone.now())    
                        messages.success(request, "Support Status Updated Successfully!!!")
                        return redirect('support-index')
            except Exception as e:
                messages.error(request, f"Errors: {str(e)}")
        else:
            messages.error(request, "Invalid form")
    context = {
        'form': form,
        'support_documents': support_documents,
        'support_info': get_obj
    }
    return render(request, 'support/details.html', context)


@login_required
def support_status_update_view(request, pk):
    get_obj = support_models.Support.objects.get(id=pk)
    if request.method == "POST":
        form = support_forms.SupportForm(request.POST, request.FILES, instance=get_obj)
        try:
            form.fields['sub_module_name'].queryset = development_planning_models.SubModule.objects.filter(module=get_obj.module_name)
        except:
            pass
        if form.is_valid():
            documents = request.FILES.getlist('supportive_Documents')
            support = form.save()
            for document in documents:
                support_models.SupportDocuments.objects.create(
                    support=support,
                    document=document
                )
            messages.success(request, 'Success: Application Updated Successfully!!!')
            return redirect('support-index')
        else:
            print(form.errors)
            messages.error(request, "Invalid Form.")
    else:
        form = support_forms.SupportForm(instance=get_obj)
        try:
            form.fields['sub_module_name'].queryset = development_planning_models.SubModule.objects.filter(module=get_obj.module_name)
        except:
            pass
    existing_document = support_models.SupportDocuments.objects.filter(support=get_obj)
    context = {
        'form': form,
        'support': get_obj,
        'existing_docs': existing_document,
    }
    return render(request, 'support/update.html', context)
  

@login_required
def search_support_view(request):
    support= request.GET.get('support_name')
    print(request.GET.get('support_name'))
    support_list = support_models.Support.objects.filter(subject__icontains=support)|support_models.Support.objects.filter(support_type__icontains=support)|support_models.Support.objects.filter(module_name__icontains=support)|support_models.Support.objects.filter(status__icontains=support)|support_models.Support.objects.filter(request_id__icontains=support)
    print('test',support_list)
    return render(request, 'support/search.html', {'support_list': support_list })

@login_required
def support_document_delete(request, doc_id):
    document = get_object_or_404(support_models.SupportDocuments, id=doc_id)
    support_id = document.support.id
    document.delete()
    messages.success(request, "Document deleted successfully.")
    return redirect('support-update', pk=support_id)
