from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Page, PageNotAnInteger, Paginator, EmptyPage
from django.contrib import messages
from merchant_app.models import buyer_info_models
from merchant_app.forms import buyer_info_forms

@login_required
def buyers_index_view(request):
        obj_list = buyer_info_models.Buyers.all_objects.all().order_by('-id')
        page = request.GET.get('page')
        paginator = Paginator(obj_list, 300)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)
        
        context = {
            "obj_list": obj_list
        }
        return render(request, 'merchant_app/buyer_info/buyer/index.html', context)
    

@login_required
def buyers_create_view(request):
    
        if request.method == "POST":
            form = buyer_info_forms.BuyersForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Buyer is added Successfully!!!")
                return redirect("buyer_index")
            else:
                messages.error(request, "Invalid form.")
                return redirect("buyer_index")
        else:
            form = buyer_info_forms.BuyersForm()
        context = {
            'form': form
        }
        return render(request, 'merchant_app/buyer_info/buyer/create.html', context)


@login_required
def buyers_update_view(request, pk):
   
        get_obj = buyer_info_models.Buyers.all_objects.get(id=pk)
        if request.method == "POST":
            form = buyer_info_forms.BuyersForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Buyer information updated successfully!!!")
                return redirect("buyer_index")
            else:
                messages.error(request, "Invalid form.")
                return redirect("buyer_index")
        else:
            form = buyer_info_forms.BuyersForm(instance=get_obj)
        context = {
            'form': form
        }
        return render(request, 'merchant_app/buyer_info/buyer/update.html', context)
   
    
@login_required
def buyers_delete_view(request, pk):
    if request.user.is_superuser or request.user.marchant_special_users:
        try:
            get_obj = get_object_or_404(buyer_info_models.Buyers, id=pk)
            get_obj.delete()
            messages.success(request, "Buyer information deleted successfully!!!")
            return redirect("buyer_index")
        except:
            messages.error(request, "Delete is not possible")
            return redirect("buyer_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def buyer_search_view(request):
   
        search_obj = request.GET.get('search_id')
        obj_list = (
            buyer_info_models.Buyers.all_objects.filter(name__icontains=search_obj)|
            buyer_info_models.Buyers.all_objects.filter(contact__icontains=search_obj)|
            buyer_info_models.Buyers.all_objects.filter(email__icontains=search_obj)|
            buyer_info_models.Buyers.all_objects.filter(address__icontains=search_obj)
        )
        context={
            'obj_list': obj_list
        }
        return render(request, 'merchant_app/buyer_info/buyer/search.html', context)   
    

# BUYER NOTIFIERS

@login_required
def buyer_notifiers_index_view(request):
    if request.user.marchant_special_users:
        obj_list = (
            buyer_info_models.BuyerNotifiers.objects
            .select_related("buyer").filter(buyer__is_active=True)
            .order_by("buyer__name", "-id")
        )
        context = {
            "obj_list": obj_list
        }
        return render(request, 'merchant_app/buyer_info/buyer_notifiers/index.html', context)
    elif request.user.is_superuser:
        obj_list = (
            buyer_info_models.BuyerNotifiers.all_objects
            .select_related("buyer").filter(buyer__is_active=True)
            .order_by("buyer__name", "-id")
        )
        context = {
            "obj_list": obj_list
        }
        return render(request, 'merchant_app/buyer_info/buyer_notifiers/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def buyer_notifiers_create_view(request):
    if request.user.is_superuser or request.user.marchant_special_users:
        if request.method == "POST":
            form = buyer_info_forms.BuyerNotifiersForm(request.POST)
            form.fields['buyer'].queryset =buyer_info_models.Buyers.objects.all()
            if form.is_valid():
                form.save()
                messages.success(request, "Buyer notifier is created Successfully!!!")
                return redirect("buyer_notifier_index")
            else:
                messages.error(request, "Invalid form.")
                return redirect("buyer_notifier_index")
        else:
            form = buyer_info_forms.BuyerNotifiersForm()
            form.fields['buyer'].queryset =buyer_info_models.Buyers.objects.all()
        context = {
            'form': form
        }
        return render(request, 'merchant_app/buyer_info/buyer_notifiers/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def buyer_notifiers_update_view(request, pk):
    if request.user.is_superuser or request.user.marchant_special_users:
        if request.user.marchant_special_users:
            get_obj = buyer_info_models.BuyerNotifiers.objects.get(id=pk)
        else:
            get_obj = buyer_info_models.BuyerNotifiers.all_objects.get(id=pk)
        if request.method == "POST":
            form = buyer_info_forms.BuyerNotifiersForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Buyer notifier updated successfully!!!")
                return redirect("buyer_notifier_index")
            else:
                messages.error(request, "Invalid form.")
                return redirect("buyer_notifier_index")
        else:
            form = buyer_info_forms.BuyerNotifiersForm(instance=get_obj)
        context = {
            'form': form
        }
        return render(request, 'merchant_app/buyer_info/buyer_notifiers/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def buyer_notifiers_delete_view(request, pk):
    if request.user.is_superuser or request.user.marchant_special_users:
        try:
            get_obj = get_object_or_404(buyer_info_models.BuyerNotifiers, id=pk)
            get_obj.delete()
            messages.success(request, "Buyer notifier deleted successfully!!!")
            return redirect("buyer_notifier_index")
        except:
            messages.error(request, "Delete is not possible")
            return redirect("buyer_notifier_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')
    
@login_required
def buyer_notifiers_search_view(request):
    
        search_obj = request.GET.get('search_id')
        obj_list = (
            buyer_info_models.BuyerNotifiers.objects.filter(buyer__name__icontains=search_obj)|
            buyer_info_models.BuyerNotifiers.objects.filter(name__icontains=search_obj)|
            buyer_info_models.BuyerNotifiers.objects.filter(contact__icontains=search_obj)|
            buyer_info_models.BuyerNotifiers.objects.filter(email__icontains=search_obj)|
            buyer_info_models.BuyerNotifiers.objects.filter(address__icontains=search_obj)
        )
        context={
            'obj_list': obj_list
        }
        return render(request, 'merchant_app/buyer_info/buyer_notifiers/search.html', context)   
    
    

# CREATE
def agent_create_view(request):
    if request.method == "POST":
        form = buyer_info_forms.AgentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('agent_index')
    else:
        form = buyer_info_forms.AgentForm()
    return render(request, 'merchant_app/buyer_info/agents/agent_form.html', {'form': form})

# READ (List)
def agent_index_view(request):
    agents = buyer_info_models.BuyerAgents.all_objects.all()
    return render(request, 'merchant_app/buyer_info/agents/agent_index.html', {'agents': agents})


# UPDATE 
def agent_update_view(request, pk):
    agent = get_object_or_404(buyer_info_models.BuyerAgents, pk=pk)
    if request.method == "POST":
        form = buyer_info_forms.AgentForm(request.POST, instance=agent)
        if form.is_valid():
            form.save()
            return redirect('agent_index')
    else:
        form = buyer_info_forms.AgentForm(instance=agent)
        return render(request, 'merchant_app/buyer_info/agents/agent_form.html', {'form': form})
    

# BUYER BANK START
@login_required
def buyer_bank_index_view(request):
    if request.user.is_superuser or request.user.marchant_special_users:
        obj_list = buyer_info_models.BuyerBanks.all_objects.all()
        page = request.GET.get('page')
        paginator = Paginator(obj_list, 30)
        try:
            obj_list = paginator.page(page)
        except PageNotAnInteger:
            obj_list = paginator.page(1)
        except EmptyPage:
            obj_list = paginator.page(paginator.num_pages)
        
        context = {
            "obj_list": obj_list
        }
        return render(request, 'merchant_app/buyer_info/buyer_bank/index.html', context)   
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def buyer_bank_create_view(request):
    if request.user.is_superuser or request.user.marchant_special_users:
        if request.method == "POST":
            form = buyer_info_forms.BuyerBanksForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Buyer bank created successfully!!!")
                return redirect("buyer_bank_index")
            else:
                messages.success(request, "Invalid form")
                return redirect("buyer_bank_index")
        else:
            form = buyer_info_forms.BuyerBanksForm()
        context = {
            'form': form
        }
        return render(request, 'merchant_app/buyer_info/buyer_bank/create.html', context)   
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')

@login_required
def buyer_bank_update_view(request, pk):
    if request.user.is_superuser or request.user.marchant_special_users:
        get_obj = buyer_info_models.BuyerBanks.all_objects.get(id=pk)
        if request.method == "POST":
            form = buyer_info_forms.BuyerBanksForm(request.POST, instance=get_obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Buyer bank update successfully!!!")
                return redirect("buyer_bank_index")
            else:
                messages.success(request, "Invalid form")
                return redirect("buyer_bank_index")
        else:
            form = buyer_info_forms.BuyerBanksForm(instance = get_obj)
            context = {
            'form': form
        }
        return render(request, 'merchant_app/buyer_info/buyer_bank/update.html', context)   
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def buyer_bank_delete_view(request, pk):
    if request.user.is_superuser or request.user.marchant_special_users:
        try:
            get_obj = get_object_or_404(buyer_info_models.BuyerBanks, id=pk)
            get_obj.delete()
            messages.success(request, "Buyer bank deleted successfully!!!")
            return redirect("buyer_bank_index")
        except:
            messages.error(request, "Unable to delete the Buyer Bank")
            return redirect("buyer_bank_index")
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


@login_required
def buyer_bank_search_view(request):
    if request.user.is_superuser or request.user.marchant_special_users:
        search_obj = request.GET.get('search_id')
        obj_list = (
            buyer_info_models.BuyerBanks.all_objects.filter(buyer__name__icontains=search_obj)|
            buyer_info_models.BuyerBanks.all_objects.filter(name__icontains=search_obj)|
            buyer_info_models.BuyerBanks.all_objects.filter(address__icontains=search_obj)
        )
        context={
            'obj_list': obj_list
        }
        return render(request, 'merchant_app/buyer_info/buyer_bank/search.html', context)   
    else:
        return render(request, 'permission_app/permission_denied/account_index.html')


# DELETE
def agent_delete_view(request, pk):
    agent = get_object_or_404(buyer_info_models.BuyerAgents, pk=pk)
    if request.method == "POST":
        try:
            agent.delete()
            messages.success(request, "Agent Deleted Successfully")
            return redirect('agent_index')
        except:
            messages.success(request, "Agent Can Not Be Deleted")
            return redirect('agent_index')


