from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
import datetime as DT
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from support.models import support_models
from support.forms import support_forms
from ..models import development_planning_models

@login_required
def support_views(request):
    pending_support_obj = support_models.Support.objects.filter(status='pending')
    acknowledged_support_obj = support_models.Support.objects.filter(status='acknowledged')
    need_authority_approval_support_obj = support_models.Support.objects.filter(status='need_authority_approval')
    processing_support_obj = support_models.Support.objects.filter(status='processing')
    testing_support_obj = support_models.Support.objects.filter(status='testing')
    completed_support_obj = support_models.Support.objects.filter(status='completed')
    closed_support_obj = support_models.Support.objects.filter(status='closed')
    context = {
        'pending_support_obj': pending_support_obj,
        'acknowledged_support_obj': acknowledged_support_obj,
        'need_authority_approval_support_obj': need_authority_approval_support_obj,
        'processing_support_obj': processing_support_obj,
        'testing_support_obj': testing_support_obj,
        'completed_support_obj': completed_support_obj,
        'closed_support_obj': closed_support_obj,
    }
    return render(request, "odelltech_app/support/support.html", context)

@login_required
def support_index_view(request):
    form = support_forms.SupportFilterForm()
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
    return render(request, 'odelltech_app/support/suport_index.html', context)

@login_required
def support_details_view(request, pk):
    get_obj = support_models.Support.objects.get(id=pk)
    support_documents = support_models.SupportDocuments.objects.filter(support=get_obj.id)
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
                        return redirect("support_details", get_obj.id)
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
                        next_page = request.GET.get('next', None)
                        if next_page == 'support_views':
                            return redirect('support_views')
                        return redirect('support_index')
                    elif sent_requirement and status == 'pending':
                        messages.warning(request, "Could not sent to the requirements. Status is pending")
                    else:
                        support_models.Support.objects.filter(id=pk).update(status=status, expected_delivery_date=release_date, odelltech_comment=comment, support_user=request.user, why_this_req=why_this_req, support_time = timezone.now())    
                        messages.success(request, "Support Status Updated Successfully!!!")
                        next_page = request.GET.get('next', None)
                        if next_page == 'support_views':
                            return redirect('support_views')
                        return redirect('support_index')
            except Exception as e:
                messages.error(request, f"Errors: {str(e)}")
        else:
            messages.error(request, "Invalid form")
    context = {
        'form': form,
        'support_info': get_obj,
        'support_documents': support_documents
    }
    return render(request, 'odelltech_app/support/support_details.html', context)

@login_required
def support_update_view(request, pk):
    get_obj = support_models.Support.objects.get(id=pk)
    if request.method == "POST":
        form = support_forms.SupportForm(request.POST, request.FILES, instance=get_obj)
        try:
            form.fields['sub_module_name'].queryset = development_planning_models.SubModule.objects.filter(module=get_obj.module_name)
        except:
            pass
        if form.is_valid():
            form.save()
            messages.success(request, 'Success: Application Updated Successfully!!!')
            next_page = request.GET.get('next', None)
            if next_page == 'support_views':
                return redirect('support_views')
            return redirect('support_index')
        else:
            print(form.errors)
            messages.error(request, "Invalid Form.")
    else:
        form = support_forms.SupportForm(instance=get_obj)
        try:
            form.fields['sub_module_name'].queryset = development_planning_models.SubModule.objects.filter(module=get_obj.module_name)
        except:
            pass
    context = {
        'form': form
    }
    return render(request, 'odelltech_app/support/support_update.html', context)

@login_required
def support_delete_view(request, pk):
    try:
        selected_support = get_object_or_404(support_models.Support, id = pk)
        selected_support.delete()
        messages.success(request, 'Success: Application Deleted Successfully!!!')
        next_page = request.GET.get('next', None)
        if next_page == 'support_views':
            return redirect('support_views')
        return redirect('support_index')
    except:
        messages.error(request, 'Delete is not possible')
        next_page = request.GET.get('next', None)
        if next_page == 'support_views':
            return redirect('support_views')
        return redirect('support_index')
    