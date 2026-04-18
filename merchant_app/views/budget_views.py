from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import budget_models, merchant_team_models, style_models, purchase_order_models, accessory_models, fabric_models, lot_number_models, fabric_unit_models, accessory_unit_models,wash_models,embroidery_models,cm_models,print_models,commercial_and_other_models,merchant_team_user_models, supplier_models,material_test_models, export_request_models,size_scale_models
from merchant_app.forms import budget_forms,accessory_forms,fabric_forms, purchase_order_forms
from merchant_app.forms import budget_forms,wash_forms
from f_nd_b_app.forms import budgets_forms

from merchant_app.views import consolidated_item_views
from datetime import date
from collections import defaultdict
import random
from django.contrib import messages
from django.forms import modelformset_factory
from django.db.models import Sum
from merchant_app.views import global_function
from django.db import IntegrityError
from django.db.models import Q
from registration_app.models import user_models
from django.forms import inlineformset_factory
from django.db import transaction
from . import user_wise_permission
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from datetime import datetime

@login_required

def budget_index_views(request):
    
    form = budgets_forms.BudgetFilterForm()

    if request.user.is_superuser == True:
        budgets = budget_models.BudgetNames.all_objects.all().order_by('-id')

    elif request.user.marchant_user_type == 'merchant_mother_admin':        
        budgets = budget_models.BudgetNames.objects.all().order_by('-id')

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        budgets = budget_models.BudgetNames.objects.filter(team__sister_organization__id = request.user.sister_organization.id).order_by('-id')

    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        budgets = budget_models.BudgetNames.objects.filter(team__id__in=list(teams)).order_by('-id')
    
    if request.method == "POST":
        form = budgets_forms.BudgetFilterForm(request.POST)
        if form.is_valid():
            status = form.cleaned_data['status']
            if status == "opened":
                budgets = budget_models.BudgetNames.objects.filter(file_budget_merchant_app__isnull=False).order_by('-id')
            elif status == "not_opened":
                budgets = budget_models.BudgetNames.objects.filter(file_budget_merchant_app__isnull=True).order_by('-id')
            elif status == "all":
                budgets = budgets.order_by('-id')
                
            context = {
                    'form': form,
                    'budgets': budgets
                }
            return render(request, 'merchant_app/budget/index.html', context)


    page = request.GET.get('page', 1)
    paginator = Paginator(budgets, 2000)
    try:
        budgets = paginator.page(page)
    except PageNotAnInteger:
        budgets = paginator.page(1)
    except EmptyPage:
        budgets = paginator.page(paginator.num_pages)

    context = {
        'form': form,
        'budgets': budgets
    }
    return render(request, 'merchant_app/budget/index.html', context)


@login_required

def budget_index_report_views(request):
    if request.user.is_superuser == True:        
        budgets = budget_models.BudgetNames.objects.all().order_by('-id')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        
        budgets = budget_models.BudgetNames.objects.filter(team__mother_organization__id = request.user.mother_organization.id).order_by('-id')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        budgets = budget_models.BudgetNames.objects.filter(team__sister_organization__id = request.user.sister_organization.id).order_by('-id')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_models.MerchantTeams.objects.filter(user = request.user).values_list('team', flat= True)
        budgets = budget_models.BudgetNames.objects.filter(team__id__in=list(teams)).order_by('-id')
    
    budget_list = []   
    
    for budget in budgets:
        temp = []
        file_object = None
        po_list = budget_models.BudgetPOS.objects.filter(budget_name__id = budget.id)
        po_string = ""
        style_string = ''
        style_list = budget_models.Budgets.objects.filter(budget_name=budget)
        
        for style in style_list:
            style_string += style.style.style_number + ", "
        
        for po in po_list:
            po_string += po.purchase_order.purchase_order_number + ", "        

        po_string = po_string[:len(po_string) - 2]
        style_string = style_string[:len(style_string) - 2]
        temp.append(budget.name)
        temp.append(po_string)
        temp.append(style_string)
        temp.append(budget.finance_company)
        temp.append(budget)
        temp.append(file_object)
        budget_list.append(temp)
        
    context = {
        'budgets_list': budget_list,
    }

    return render(request, 'merchant_app/budget/budget_report.html', context)

@login_required

def budget_search_views(request):
    form = budgets_forms.BudgetFilterForm()
    search_input= request.GET.get('search_input')
    if search_input is None:
        return redirect('merchant_budget_index')
    else:


        if request.user.is_superuser == True:        
            budgets = budget_models.BudgetNames.objects.filter(Q(name__icontains = search_input)|Q(mode_of_price__icontains=search_input)|Q(buyer_name__name__icontains = search_input)|Q(finance_company__name__icontains = search_input)|Q(buyer_name_old__icontains = search_input)|Q(agent__name__icontains = search_input)).order_by('-id')
        
        elif request.user.marchant_user_type == 'merchant_mother_admin':        
            budgets = budget_models.BudgetNames.objects.filter(Q(name__icontains = search_input, team__mother_organization__id = request.user.mother_organization.id)|Q(buyer_name__name__icontains = search_input)|Q(finance_company__name__icontains = search_input)|Q(buyer_name_old__icontains = search_input)|Q(agent__name__icontains = search_input)).order_by('-id')
        
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            budgets = budget_models.BudgetNames.objects.filter(Q(name__icontains = search_input, team__sister_organization__id = request.user.sister_organization.id)|Q(buyer_name__name__icontains = search_input)|Q(finance_company__name__icontains = search_input)|Q(buyer_name_old__icontains = search_input)|Q(agent__name__icontains = search_input)).order_by('-id')
        
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
            budgets = budget_models.BudgetNames.objects.filter(Q(name__icontains = search_input)|Q(buyer_name__name__icontains = search_input)|Q(finance_company__name__icontains = search_input)|Q(buyer_name_old__icontains = search_input)|Q(agent__name__icontains = search_input)).exclude(~Q(team__id__in=list(teams))).order_by('-id')
           
        
        
        context = {
            'budgets': budgets,
        }
        return render(request, 'merchant_app/budget/search.html', context)

@login_required
def budgetNames_delete_view(request,pk):
   
    selected_budgets_name = budget_models.BudgetNames.objects.get(id=pk)
    if selected_budgets_name.budget_submit_status=='not_submit':
    # selected_budgets_name  = get_object_or_404(budget_models.BudgetNames, id = pk)  
    # selected_budget= budget_models.Budgets.objects.get(budget_name__id=pk)
    # selected_budget  = get_object_or_404(budget_models.Budgets, budget_name__id = pk) 
    # selected_budget_pos= budget_models.BudgetPOS.objects.get(budget_name__id=pk)
    # selected_budget_pos  = get_object_or_404(budget_models.BudgetPOS, budget_name__id = pk) 
        try:
            # selected_budget_pos.delete()
            # selected_budget.delete()
            selected_budgets_name.delete()
            messages.success(request, 'Success: Budget material is deleted')
            return redirect('merchant_budget_index')
        
        except:
            messages.error(request, 'Error: Please Delete Consolidated Budget Data And Unmerging all item')
            return redirect('merchant_budget_index')
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')



@login_required

def budget_create_views(request):
   
    
    if request.method == 'POST':
        form = budget_forms.EBudgetCreateForm(request.POST, user = request.user)
        team_form = budget_forms.TeamInputForm(request.POST, user = request.user)

        if form.is_valid() and team_form.is_valid():
            style_list = list(request.POST.getlist('style'))
            purchase_order = list(request.POST.getlist('purchase_order'))
            finance_company = form.cleaned_data['finance_company']
            team = team_form.cleaned_data['team']
            price_mode = form.cleaned_data['mode_of_price']
            # budget_style_name = f'{date.today().year}-'
            budget_style_name = form.cleaned_data['name']
            mode_of_order = form.cleaned_data['mode_of_order']
            buyer_name = form.cleaned_data['buyer_name']
            agent = form.cleaned_data['agent']
            buyer_email = form.cleaned_data['buyer_email']
            buyer_contact_no = form.cleaned_data['buyer_contact_no']
            contact_information = form.cleaned_data['contact_information']
            if price_mode=="CMPTW" or price_mode=='CM':
                if budget_models.Budgets.objects.filter(style__in=style).exists():
                    messages.error(request, 'Chhose the correct style.Style is previously inserted in another budget')
                    return redirect('merchant_budget_index')

            # for item in style_for_budget_naming:
            #     budget_style_name += f'{item.style_number}-{random.randint(0, 1000)}-{item.buyer}-{item.season}'          

            try:               
                budget_name = budget_models.BudgetNames.objects.create(name = budget_style_name, finance_company = finance_company, created_by_employee=request.user,team=team,mode_of_price=price_mode,mode_of_order=mode_of_order,buyer_name=buyer_name,buyer_email=buyer_email,buyer_contact_no=buyer_contact_no,contact_information=contact_information,agent=agent)

            except:
                messages.error(request, 'Errorr: Please Check The Style and Selected POs')
                return redirect('merchant_budget_index')

            for item in style_list:
                style = style_models.Styles.objects.get(id = item)
                budget_models.Budgets.objects.create(style = style, mother_organization = style.mother_organization, sister_organization = style.sister_organization, budget_name = budget_name)

            for po in purchase_order:
                
                try:
                    budget_models.BudgetPOS.objects.create(budget_name = budget_name,purchase_order_id = po)
                
                except:
                    messages.error(request, f'Error: PO Already added {po}')
            messages.success(request, " Budget Create successfully!!")       
            return redirect('merchant_budget_index')
        
    form = budget_forms.EBudgetCreateForm(user = request.user)
    team_form = budget_forms.TeamInputForm(user = request.user)

    context = {
        'form': form,
        "team_form":team_form
    }

    return render(request, 'merchant_app/budget/create.html', context)

@login_required
def budget_update_views(request,pk):
    budget_obj=budget_models.BudgetNames.all_objects.get(id=pk)
    if budget_obj.budget_submit_status == "not_submit" and not request.user.is_superuser:
        if request.method == 'POST':
            form = budget_forms.BudgetUpdateForm(request.POST,instance=budget_obj, user = request.user)
         
            if form.is_valid():
                form.save()
                messages.success(request, "Budget Update successfully!!")       
                return redirect('merchant_budget_index')
            
        form = budget_forms.BudgetUpdateForm(user = request.user,instance=budget_obj)
        budget_pos_obj=budget_models.BudgetPOS.objects.filter(budget_name__id=budget_obj.id)
        context = {
            'form': form,
            'budget_pos_obj':budget_pos_obj,
            'budget_obj':budget_obj,
        }

        return render(request, 'merchant_app/budget/update.html', context)
    
    
    elif request.user.is_superuser or hasattr(request.user,"management_user"):
            if request.method == 'POST':
                form = budget_forms.SupperUserBudgetUpdateForm(request.POST,instance=budget_obj, user = request.user)
                
                if form.is_valid():
                    form.save()
                    messages.success(request, "Budget Update successfully!!")       
                    return redirect('merchant_budget_index')
                
            form = budget_forms.SupperUserBudgetUpdateForm(user = request.user,instance=budget_obj)
            budget_pos_obj=budget_models.BudgetPOS.objects.filter(budget_name__id=budget_obj.id)
            context = {
                'form': form,
                'budget_pos_obj':budget_pos_obj,
                'budget_obj':budget_obj
            }

            return render(request, 'merchant_app/budget/update.html', context)
    else:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
@login_required
def budget_po_create_views(request,pk):
    budget_obj=budget_models.BudgetNames.objects.get(id=pk)
    if request.method == 'POST':
        form = budget_forms.EBudgetPOCreateForm(request.POST,user = request.user)
        
        if form.is_valid():
            style_list = list(request.POST.getlist('style'))
            purchase_order = list(request.POST.getlist('purchase_order'))
            # form.save()
            for item in style_list:
                style = style_models.Styles.objects.get(id = item)
                try:
                    budget_models.Budgets.objects.create(style = style, mother_organization = style.mother_organization, sister_organization = style.sister_organization, budget_name = budget_obj)
                except:
                    messages.error(request, f'Error: Style Already added {style}')
            for po in purchase_order:
                
                try:
                    budget_models.BudgetPOS.objects.create(budget_name = budget_obj,purchase_order_id = po)
                
                except:
                    messages.error(request, f'Error: PO Already added {po}')
            messages.success(request, " Budget PO Create successfully!!")       
            return redirect('merchant_budget_update', pk)
        
    form = budget_forms.EBudgetPOCreateForm(user = request.user)
    context = {
        'form': form,
        'budget_obj':budget_obj,
    }

    return render(request, 'merchant_app/budget/po_create.html', context)
@login_required
def budget_po_delete_views(request,pk,id):
    budget_obj=budget_models.BudgetNames.objects.get(id=pk)
    if budget_obj.budget_submit_status=='not_submit':
    # selected_budgets_name  = get_object_or_404(budget_models.BudgetNames, id = pk)  
    # selected_budget= budget_models.Budgets.objects.get(budget_name__id=pk)
    # selected_budget  = get_object_or_404(budget_models.Budgets, budget_name__id = pk) 
    # selected_budget_pos= budget_models.BudgetPOS.objects.get(budget_name__id=pk)
    # selected_budget_pos  = get_object_or_404(budget_models.BudgetPOS, budget_name__id = pk) 
        try:
            # selected_budget_pos.delete()
            # selected_budget.delete()
            selected_budget_pos= budget_models.BudgetPOS.objects.get(budget_name__id=pk,id=id)
            budget_pos= budget_models.BudgetPOS.objects.filter(budget_name__id=pk,purchase_order__style__id=selected_budget_pos.purchase_order.style.id)
            if len(budget_pos) == 1 :
                selected_budget_pos= budget_models.BudgetPOS.objects.get(budget_name__id=pk,id=id)
                selected_budget_pos.delete()
                selected_budget_style=budget_models.Budgets.objects.get(budget_name__id=pk,style__id=selected_budget_pos.purchase_order.style.id)
            else:
                selected_budget_pos= budget_models.BudgetPOS.objects.get(budget_name__id=pk,id=id)
                selected_budget_pos.delete()

            messages.success(request, 'Success: Budget PO is deleted')
            return redirect('merchant_budget_update', pk)
        
        except:
            messages.error(request, 'Error: Please Delete Consolidated Budget data!!')
            return redirect('merchant_budget_update', pk)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')


@login_required

def mode_of_price_load_views(request):
    mode = request.GET.get('mode')
    
    if mode =='fob':
        if request.user.is_superuser == True:
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved').filter(Q(mode_of_price='FOB')|Q(mode_of_price='FOC')|Q(mode_of_price='CIF')|Q(mode_of_price='CNF'))

        elif request.user.marchant_user_type == 'merchant_mother_admin':
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', mother_organization__id = request.user.mother_organization.id).filter(Q(mode_of_price='FOB')|Q(mode_of_price='FOC')|Q(mode_of_price='CIF')|Q(mode_of_price='CNF'))

        elif request.user.marchant_user_type == 'merchant_sister_admin':
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', sister_organization__id = request.user.sister_organization.id).filter(Q(mode_of_price='FOB')|Q(mode_of_price='FOC')|Q(mode_of_price='CIF')|Q(mode_of_price='CNF'))

        else:
                teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', team__id__in=list(teams)).filter(Q(mode_of_price='FOB')|Q(mode_of_price='FOC')|Q(mode_of_price='CIF')|Q(mode_of_price='CNF'))
    elif mode=='cm':
        if request.user.is_superuser == True:
                
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved',mode_of_price='CM',e_budget_style__isnull=True)

        elif request.user.marchant_user_type == 'merchant_mother_admin':
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', mother_organization__id = request.user.mother_organization.id,mode_of_price='CM',e_budget_style__isnull=True)

        elif request.user.marchant_user_type == 'merchant_sister_admin':
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', sister_organization__id = request.user.sister_organization.id,mode_of_price='CM',e_budget_style__isnull=True)

        else:
                teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', team__id__in=list(teams),mode_of_price='CM',e_budget_style__isnull=True)
    elif mode == 'cmptw':
        if request.user.is_superuser == True:
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved',mode_of_price='CMPTW',e_budget_style__isnull=True)

        elif request.user.marchant_user_type == 'merchant_mother_admin':
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', mother_organization__id = request.user.mother_organization.id,mode_of_price='CMPTW',e_budget_style__isnull=True)

        elif request.user.marchant_user_type == 'merchant_sister_admin':
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', sister_organization__id = request.user.sister_organization.id,mode_of_price='CMPTW',e_budget_style__isnull=True)

        else:
                teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
                queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', team__id__in=list(teams),mode_of_price='CMPTW',e_budget_style__isnull=True)


    
    return render(request, 'merchant_app/budget/style_load.html', {'styles': queryset})

@login_required

def purchase_order_load_views(request):
    style_id = request.GET.getlist('style[]')
    purchase_orders = purchase_order_models.PurchaseOrders.objects.filter(style__id__in=list(style_id),e_budget_purchange_order__isnull=True)
    
    
    
    return render(request, 'merchant_app/budget/purchase_order_load.html', {'purchase_orders': purchase_orders})

@login_required

def budget_preview_view(request, id):
    
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')

    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'id': budget.id
    }

    return render(request, 'merchant_app/budget/preview.html', context)

@login_required

def budget_details_view(request, id):

    back_to_not_submit_button=False
    if request.user.is_superuser == True:  
        back_to_not_submit_button=True      

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id)
            

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, mother_organization__id = request.user.mother_organization.id)
            back_to_not_submit_button=True
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, sister_organization__id = request.user.sister_organization.id)
            back_to_not_submit_button=True
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        #check if the user is team admin of the respective budget
        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, budget_name__team__id__in = list(teams))
            if  request.user.marchant_user_type == 'merchant_team_admin':
                back_to_not_submit_button=True
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    if budget.management_budget_submit_status != 'not_submit':
        back_to_not_submit_form=False
    
    # budget_id=id
    budget_status_form=budget_forms.UserBudgetCostNotSubmissionForm()
    back_to_not_submit_form = budget_forms.BackToNotSubmitForm()
    if request.method == 'POST':
        back_to_not_submit_form = budget_forms.BackToNotSubmitForm(request.POST)
        budget_status_form=budget_forms.UserBudgetCostNotSubmissionForm(request.POST)
        
        if back_to_not_submit_form.is_valid():
           
            status = back_to_not_submit_form.cleaned_data['submission_status']
           
            if status== "submit_again":
                budget.budget_submit_status = 'not_submit'
                budget.management_budget_submit_status = 'not_submit'
                budget.save()
                messages.warning(request, 'Success: Budget is Open For Changing')
                return redirect('merchant_budget_details', id)
        if budget_status_form.is_valid():
            budget_status=global_function.budget_submition_value_check(budget)
            if budget_status == 'no_sales_contract':
                messages.warning(request, 'No Sales Contract found.')
                return redirect('merchant_budget_details', id)

            elif budget_status is True:
                budget_models.BudgetNames.objects.filter(id=id).update(
                    budget_submit_status='Pending',
                    budget_submit_time=datetime.now()
                )
                messages.success(request, '✅ Success: Budget has been submitted for Approval.')
                return redirect('merchant_budget_details', id)

            else:
                # budget_status contains mismatch details (already formatted string from function)
                messages.error(request, budget_status)
                return redirect('merchant_budget_details', id)
        
    
   



    # budget_costing_summary =  global_function.budget_costing_summary_calculation(id)
    submit_button=0
    submit_fabric=fabric_models.ConsolidatedBaseFabrics.objects.filter(consolidated_budget_base_fabric__isnull=True,base_fabric__budget_name__id = id) 
    submit_accessory=accessory_models.ConsolidatedBaseAccessories.objects.filter(consolidated_budget_base_accessories__isnull=True,base_accessory__budget_name__id=id,)
    submit_wash=wash_models.ConsolidatedBaseWashes.objects.filter(budget__id=id,budget_consolidated_base_wash__isnull=True)
  
    
    if len(submit_fabric) == 0 and len(submit_wash) == 0 and len(submit_accessory) == 0:
        submit_button=True
    else:
        submit_button=False

   

    budget_calculation = global_function.budget_calculation_function(id,budget,budget_style)
    

    # budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)
    budget = budget_models.BudgetNames.objects.get(id=id)
    #_________________________MATERIAL SECTION_________________________
    materials = global_function.consolidated_budgeted_materials(budget)
    consolidated_budgeted_general_accessories = materials['consolidated_budgeted_general_accessories']
    total_general_accessory_cost= materials['total_general_accessory_cost']
    consolidated_budgeted_thread_accessories = materials['consolidated_budgeted_thread_accessories']
    grand_total_accessory_cost=materials['grand_total_accessory_cost']
    total_thread_cost = materials['total_thread_cost']
                            
    total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
    consolidated_budgeted_fabrics=materials['consolidated_budgeted_fabrics']

    total_wash_cost=materials['total_wash_cost']
    consolidated_wash_budgets=materials['consolidated_wash_budgets']
    consolidated_embroidery_budgets=materials['consolidated_embroidery_budgets']
    consolidated_print_budgets=materials['consolidated_print_budgets']
    consolidated_test_budgets=materials['consolidated_test_budgets']
    total_test_cost=materials['total_test_cost'] 
    total_print_cost=materials['total_print_cost']  
    total_embroidery_cost=materials['total_embroidery_cost'] 
     




    #______________________Style Wise Budget and Quoted Quotation Section___________________
    final_budget_summary=global_function.style_wise_final_budget_and_quoted_costing_summary(budget.id)
    style_wise_summary = final_budget_summary['style_wise_summary_list']




     
    report_aggregate_data=global_function.final_budget_report_aggregate_data(budget.id,style_wise_summary)
    
    total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']
    percent_of_material_cost_booking = ((grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+total_test_cost)/total_execution_value)*100
    percent_of_material_cost_by_revision = (report_aggregate_data['grand_total_material_cost']/total_execution_value)*100
    cm_percent = (report_aggregate_data['grand_total_cm_cost']/total_execution_value)*100
    other_percent = (report_aggregate_data['grand_total_other_cost']/total_execution_value)*100
    commercial_percent = (report_aggregate_data['grand_total_commercial_cost']/total_execution_value)*100
    courier_percent = (report_aggregate_data['grand_total_courier_cost']/total_execution_value)*100
    profit_margin_percent = (report_aggregate_data['grand_total_profit_cost']/total_execution_value)*100
    agent_comm1_percent =  (report_aggregate_data['grand_total_agent_commision1_cost']/total_execution_value)*100
    agent_comm2_percent = (report_aggregate_data['grand_total_agent_commision2_cost']/total_execution_value)*100
    test_cost_percent = (report_aggregate_data['grand_total_test_cost']/total_execution_value)*100
    freight_percent = (report_aggregate_data['grand_total_freight_cost']/total_execution_value)*100
    insurence_percent = (report_aggregate_data['grand_total_insurance_cost']/total_execution_value )*100
    duty_percent = (report_aggregate_data['grand_total_duty_cost']/total_execution_value)*100
    booking_revision_percent = ((report_aggregate_data['grand_total_value']/total_execution_value)*100)

    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'total_budgeted_fabric_cost':total_budgeted_fabric_cost,
        'grand_total_accessory_cost':grand_total_accessory_cost,
        'total_wash_cost':total_wash_cost,
        'total_embroidery_cost':total_embroidery_cost,
        'total_print_cost':total_print_cost,
        'total_test_cost':total_test_cost,
        'grand_total_cm_cost':report_aggregate_data['grand_total_cm_cost'],
        'grand_total_commercial_cost':report_aggregate_data['grand_total_commercial_cost'],
        'grand_total_courier_cost':report_aggregate_data['grand_total_courier_cost'],
        'grand_total_profit_cost':report_aggregate_data['grand_total_profit_cost'],
        'grand_total_agent_commision1_cost':report_aggregate_data['grand_total_agent_commision1_cost'],
        'grand_total_agent_commision2_cost':report_aggregate_data['grand_total_agent_commision2_cost'],
        'total_gmt_qty':report_aggregate_data['total_gmt_qty'],
        'grand_total_other_cost':report_aggregate_data['grand_total_other_cost'],
        'total_fob_budget_cost':total_execution_value,
        'grand_total_freight_cost':report_aggregate_data['grand_total_freight_cost'],
        'total_cnf_budget_cost':total_execution_value+report_aggregate_data['grand_total_freight_cost'],
        'grand_total_insurance_cost':report_aggregate_data['grand_total_insurance_cost'],
        'total_cif_budget_cost':total_execution_value+report_aggregate_data['grand_total_freight_cost']+report_aggregate_data['grand_total_insurance_cost'],
        'grand_total_duty_cost':report_aggregate_data['grand_total_duty_cost'],
        'total_landed_cost_budget_cost':total_execution_value+report_aggregate_data['grand_total_freight_cost']+report_aggregate_data['grand_total_insurance_cost']+report_aggregate_data['grand_total_duty_cost'],
        'style_wise_summary':style_wise_summary,
        'percent_of_material_cost_booking':percent_of_material_cost_booking ,
        'percent_of_material_cost_by_revision':percent_of_material_cost_by_revision,
        'cm_percent':cm_percent,
        'other_percent':other_percent ,
        'commercial_percent':commercial_percent,
        'courier_percent':courier_percent,
        'profit_margin_percent':profit_margin_percent,
        'agent_comm1_percent':agent_comm1_percent,
        'agent_comm2_percent':agent_comm2_percent,
        'test_cost_percent':test_cost_percent,
        'freight_percent':freight_percent,
        'insurence_percent':insurence_percent,
        'duty_percent':duty_percent,
        'total_fab_accessory_wash_print_emb_test_cost':grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+total_test_cost,
        'grand_total_material_cost':report_aggregate_data['grand_total_material_cost'],
        'booking_revision_percent':booking_revision_percent,
        'grand_total_test_cost':report_aggregate_data['grand_total_test_cost'],
        'grand_total_value':report_aggregate_data['grand_total_value'],
        'fabric_description':budget_calculation['fabric_description'],
        'total_test_cost':budget_calculation['total_test_cost'],
        'fabric_budget_cost':budget_calculation['fabric_budget_cost'],
        'accessory_budget_cost':budget_calculation['accessory_budget_cost'],
        'thread_accessory_budget_cost':budget_calculation['thread_accessory_budget_cost'],
        'all_accessory_budget_cost':budget_calculation['all_accessory_budget_cost'],
        'wash_budget_cost':budget_calculation['wash_budget_cost'],
        'embroidery_budget_cost':budget_calculation['embroidery_budget_cost'],
        'cm_budget_cost':budget_calculation['cm_budget_cost'],
        'print_budget_cost':budget_calculation['print_budget_cost'],
        'budget_status_form':budget_status_form,
        'submit_button':submit_button,
        'style_wise_commercial_budget_cost_list':budget_calculation['style_wise_commercial_budget_cost_list'],
        'back_to_not_submit_button':back_to_not_submit_button,
        'back_to_not_submit_form':back_to_not_submit_form,
        'id' : budget.id,
        'budget_object': budget,
        # 'grand_total_qty':budget_calculation['grand_total_qty']
    }





    return render(request, 'merchant_app/budget/details.html', context)

@login_required
def budget_preview_view(request, id):
   

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')

    context = {
        'budget' : budget,
        'budget_style' : budget_style
    }
    return render(request, 'merchant_app/budget/preview.html', context)

@login_required
def budget_approvals_view(request):
    try:
        manament_user=user_models.ManagementUsers.objects.get(user=request.user)
    except:
        manament_user=None
    if manament_user:
        try: 

            budget_style = budget_models.BudgetNames.objects.filter(management_budget_submit_status = 'pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(budget_submit_status = 'Pending').order_by('-budget_submit_time')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    else:
        if request.user.is_superuser == True:        
            try: 
                budget_style = budget_models.BudgetNames.objects.filter(budget_submit_status = 'Pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(management_budget_submit_status = 'pending').order_by('-budget_submit_time')
            except:
                return render(request, 'permission_app/permission_denied/merchant_index.html')
        
        elif request.user.marchant_user_type == 'merchant_mother_admin':        

            try: 

                budget_style = budget_models.BudgetNames.objects.filter(budget_submit_status = 'Pending', mother_organization__id = request.user.mother_organization.id).order_by('-budget_submit_time')

            except:
                return render(request, 'permission_app/permission_denied/merchant_index.html')
        
        elif request.user.marchant_user_type == 'merchant_sister_admin':

            try: 
                budget_style = budget_models.BudgetNames.objects.filter(budget_submit_status = 'Pending', sister_organization__id = request.user.sister_organization.id).order_by('-budget_submit_time')

            except:
                return render(request, 'permission_app/permission_denied/merchant_index.html')
        
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

            try: 
                budget_style = budget_models.BudgetNames.objects.filter(budget_submit_status = 'Pending', team__id__in = list(teams)).order_by('-budget_submit_time')

            except:
                return render(request, 'permission_app/permission_denied/merchant_index.html')
    context = {
        'budget_style' : budget_style,
    }

    return render(request, 'merchant_app/budget/approvals.html', context)



@login_required
def budget_approvals_details_view(request, id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    # budget_id=id
    management_user=None
    try:
        management_user=user_models.ManagementUsers.objects.get(user=request.user)
    except:
        pass
    budget_status_form=budget_forms.UserBudgetCostApprovalStatusForm()
    budget_remark=budget_forms.BudgetCostingCommentForm()
    mangement_budget_status_form=budget_forms.ManagementUserBudgetCostApprovalStatusForm()
    mangement_budget_remark=budget_forms.ManagementBudgetCostingCommentForm()
    if request.method == 'POST':
        budget_status_form=budget_forms.UserBudgetCostApprovalStatusForm(request.POST)
        
        budget_remark=budget_forms.BudgetCostingCommentForm(request.POST)
        mangement_budget_status_form=budget_forms.ManagementUserBudgetCostApprovalStatusForm(request.POST)
        mangement_budget_remark=budget_forms.ManagementBudgetCostingCommentForm(request.POST)
        if mangement_budget_remark.is_valid() and mangement_budget_status_form.is_valid():
            mangement_status=mangement_budget_status_form.cleaned_data['management_submit_status']
            comment=mangement_budget_remark.cleaned_data['management_comment']
            if mangement_status == 'Rejected':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(management_budget_submit_status=mangement_status,management_comment=comment,budget_submit_status='Pending')
                    messages.warning(request, 'Success: Budget is Rejected !!')
                    return redirect('merchant_budget_approvals_details', id)
                else:
                    messages.warning(request, 'Warning: please insert a Comment')
                    return redirect('merchant_budget_approvals_details', id)
            elif mangement_status == 'Approved':
                budget = budget_models.BudgetNames.objects.filter(id = id).update(management_comment=comment,management_budget_submit_status=mangement_status,management_user=request.user)
                messages.success(request, 'Success:Budget is Approved !!')
                return redirect('merchant_budget_approvals_details', id)
            elif mangement_status == 'not_submit':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status='Pending',management_comment=comment,management_budget_submit_status=mangement_status)
                    messages.success(request, 'Success: Budget  is Returned !!')
                    return redirect('merchant_budget_approvals_details', id)
                else:
                    messages.warning(request, 'Warning: Please Tell Me in the comment box, why you are sending me back? ')
                    return redirect('merchant_budget_approvals_details', id)
            elif mangement_status == 'change_with_tracking':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status='not_submit',management_comment=comment,management_budget_submit_status=mangement_status)
                    messages.success(request, 'Success: Budget  is Returned !!')
                    return redirect('merchant_budget_approvals_details', id)
                else:
                    messages.warning(request, 'Warning: Please Tell Me in the comment box, why you are sending me back? ')
                    return redirect('merchant_budget_approvals_details', id)
        if budget_remark.is_valid() and budget_status_form.is_valid():
            status=budget_status_form.cleaned_data['approval_is_budget_submit_status']
            comment=budget_remark.cleaned_data['costing_rejection_comment']
            if status == 'Rejected':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status=status,comment=comment)
                    messages.warning(request, 'Success: Budget is Rejected !!')
                    return redirect('merchant_budget_approvals_details', id)
                else:
                    messages.warning(request, 'Warning: please insert a Comment')
                    return redirect('merchant_budget_approvals_details', id)
            elif status == 'Approved':
                budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status=status,comment=comment,management_budget_submit_status='Pending',approved_by_user=request.user,budget_submit_time=datetime.now())
                messages.success(request, 'Success:Budget is Approved !!')
                return redirect('merchant_budget_approvals_details', id)
            elif status == 'not_submit':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(budget_submit_status=status,comment=comment)
                    messages.success(request, 'Success: Budget  is Returned !!')
                    return redirect('merchant_budget_approvals_details', id)
                else:
                    messages.warning(request, 'Warning: Please Tell Me in the comment box, why you are sending me back? ')
                    return redirect('merchant_budget_approvals_details', id)
        



    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget.id)
    consolidated_budget_accessories_function_return = consolidated_item_views.consolidated_budget_accessories_function(request, budget.id)
    consolidated_accessories= consolidated_budget_accessories_function_return['consolidated_accessories']
    consolidated_budgeted_accessories=consolidated_budget_accessories_function_return['consolidated_budgeted_accessories']
    consolidated_budgeted_accessories_thread=consolidated_budget_accessories_function_return['consolidated_budgeted_accessories_thread']
    consolidated_budget_fabric_function_return = consolidated_item_views.consolidated_budget_fabric_function(request, budget.id)
    consolidated_fabrics= consolidated_budget_fabric_function_return['consolidated_fabrics']
    consolidated_budgeted_fabrics=consolidated_budget_fabric_function_return['consolidated_budgeted_fabrics']
   
    consolidated_wash_function_return = consolidated_item_views.consolidated_budget_wash_function(request, budget.id)
    consolidated_wash = consolidated_wash_function_return['consolidated_wash']
    consolidated_budgeted_wash =consolidated_wash_function_return['consolidated_budgeted_wash']
    consolidated_cm_return = consolidated_item_views.consolidated_budget_cm_function(request,budget.id)
    consolidated_cm= consolidated_cm_return['consolidated_cm']    
    consolidated_budgeted_cm = consolidated_cm_return['consolidated_budgeted_cm']  
        
    #Commercial
    consolidated_commercial_function_return = consolidated_item_views.consolidated_budget_commercial_function(request, budget.id)
    consolidated_commercial = consolidated_commercial_function_return['consolidated_commercial']
    consolidated_budgeted_commercial =consolidated_commercial_function_return['consolidated_budgeted_commercial']
    consolidated_embroidery_function_return = consolidated_item_views.consolidated_budget_embroidery_function(request, budget.id)
    consolidated_embroidery = consolidated_embroidery_function_return['consolidated_embroidery']
    consolidated_budgeted_embroidery =consolidated_embroidery_function_return['consolidated_budgeted_embroidery']
    
    consolidated_print_function_return = consolidated_item_views.consolidated_budget_print_function(request, budget.id)
    consolidated_print = consolidated_print_function_return['consolidated_print']
    consolidated_budgeted_print =consolidated_print_function_return['consolidated_budgeted_print']
    style_wise_budget=global_function.style_wise_final_budget_cost_list(budget.id)
    style_wise_final_budget=global_function.style_wise_budget_cost_list(budget.id)

    context={
        'budget_style' : budget_style,
        'management_user':management_user,
        'budget':budget,
        'budget_info':budget,
        'budget_remark':budget_remark,
        'budget_status_form':budget_status_form,
        'mangement_budget_status_form':mangement_budget_status_form,
        'mangement_budget_remark':mangement_budget_remark,
        "consolidated_accessories":consolidated_accessories,
        'consolidated_budgeted_accessories': consolidated_budgeted_accessories,
        'consolidated_budgeted_accessories_thread':consolidated_budgeted_accessories_thread,
        'consolidated_fabric':consolidated_fabrics,
        'consolidated_budgeted_fabrics':consolidated_budgeted_fabrics,
        "consolidated_wash":consolidated_wash,
        "consolidated_budgeted_wash":consolidated_budgeted_wash,
        "consolidated_cm":consolidated_cm,
        "consolidated_budgeted_cm":consolidated_budgeted_cm,
        "consolidated_budgeted_cm":consolidated_budgeted_cm,
        "consolidated_commercial":consolidated_commercial,
        "consolidated_budgeted_commercial":consolidated_budgeted_commercial,
        "consolidated_embroidery":consolidated_embroidery,
        "consolidated_budgeted_embroidery":consolidated_budgeted_embroidery,
        "consolidated_print":consolidated_print,
        "consolidated_budgeted_print":consolidated_budgeted_print,
        'style_wise_commercial_budget_cost_list':style_wise_budget['style_wise_commercial_budget_cost_list'],
        'fabric_description':style_wise_budget['fabric_description'],
        'fabric_description_final':style_wise_final_budget['fabric_description'],
        'style_wise_commercial_budget_cost_list_final':style_wise_final_budget['style_wise_commercial_budget_cost_list'],
    }


    # budget_calculation = global_function.budget_calculation_function(id,budget,budget_style)
   
    






    # context = {
    #     'budget' : budget,
    #     'budget_style' : budget_style,
    #     'fabric_description':budget_calculation['fabric_description'],
    #     'fabric_budget_cost':budget_calculation['fabric_budget_cost'],
    #     'accessory_budget_cost':budget_calculation['accessory_budget_cost'],
    #     'wash_budget_cost':budget_calculation['wash_budget_cost'],
    #     'embroidery_budget_cost':budget_calculation['embroidery_budget_cost'],
    #     'cm_budget_cost':budget_calculation['cm_budget_cost'],
    #     'print_budget_cost':budget_calculation['print_budget_cost'],
    #     'budget_status_form':budget_status_form,
        
    #     'style_wise_commercial_budget_cost_list':budget_calculation['style_wise_commercial_budget_cost_list'],
    #     'budget_status_form':budget_status_form,
    #     'budget_remark':budget_remark,
    # }
    # # context = {
    # #     'budget' : budget,
    # #     'budget_style' : budget_style,
    # #     'fabric_description':fabric_description,
    # #     'fabric_budget_cost':fabric_budget_cost,
    # #     'accessory_budget_cost':accessory_budget_cost,
    # #     'budget_status_form':budget_status_form,
    # #     'budget_remark':budget_remark,
    # # }

    return render(request, 'merchant_app/budget/approvals_details.html', context)

@login_required

def style_wise_budget_costing_view(request, budget_id, style_id):
    
    budget = budget_models.BudgetNames.objects.get(id = budget_id)
    if budget.budget_submit_status =='not_submit':
            if request.user.is_superuser == True:        
                try: 
                    
                    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

                except:
                    return render(request, 'permission_app/permission_denied/merchant_index.html')
            
            elif request.user.marchant_user_type == 'merchant_mother_admin':        

                try: 
                    budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
                    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

                except:
                    return render(request, 'permission_app/permission_denied/merchant_index.html')
            
            elif request.user.marchant_user_type == 'merchant_sister_admin':

                try: 
                    budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
                    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

                except:
                    return render(request, 'permission_app/permission_denied/merchant_index.html')
            
            elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
                teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

                try: 
                    budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
                    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

                except:
                    return render(request, 'permission_app/permission_denied/merchant_index.html')
            accessory_budget_obj=accessory_models.AccessoryBudgets.objects.filter(budget_name__id=budget_id,accessory__style__id=style_id)
            fabric_budget_obj = fabric_models.FabricBudgets.objects.filter(budget_name__id = budget_id,fabric__style__id=style_id)
            accessory_costing = accessory_models.AccessoryCostings.objects.filter(style__id = style_id).values_list('accessory__id', flat=True)    
            # accessory_costing_query = accessory_models.AccessoryCostings.objects.filter(style__id = style_id).order_by('accessory__id')
            accessory_style_material=list(accessory_models.AccesoriesMaterials.objects.filter(style__id=style_id).values_list('id',flat=True).order_by('-id'))
            accessory_budget_style_material=list(accessory_models.AccessoryBudgets.objects.filter(budget_name__id=budget_id,accessory__style__id=style_id).values_list('accessory__accessory__id',flat=True).order_by('-id'))

            accessory_material = accessory_models.AccesoriesMaterials.objects.filter(id__in = list(set(accessory_style_material)-set(accessory_budget_style_material))).order_by('id')
            fabric_costing = fabric_models.FabricsCostings.objects.filter(style__id = style_id).values_list('fabric__id', flat=True)    
            fabric_costing_query = fabric_models.FabricsCostings.objects.filter(style__id = style_id).order_by('fabric__id')
            fabric_style_material=list(fabric_models.FabricMaterials.objects.filter(style__id=style_id).values_list('id',flat=True).order_by('-id'))

            fabric_budget_style_material=list(fabric_models.FabricBudgets.objects.filter(budget_name__id=budget_id,fabric__style__id=style_id).values_list('fabric__fabric__id',flat=True).order_by('-id'))



            fabric_material = fabric_models.FabricMaterials.objects.filter(id__in = list(set(fabric_style_material)-set(fabric_budget_style_material))).order_by('-id')

            style_name = style_models.Styles.objects.get(id = style_id)
            po_quantity = list(budget_models.BudgetPOS.objects.filter(budget_name__id = budget_id, purchase_order__style__id = style_id).values_list('purchase_order', flat=True))
            lot_quantity = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = po_quantity).aggregate(Sum('quantity'))
            quantity = lot_quantity['quantity__sum']
            AccessoryMaterialModelFormset = modelformset_factory(accessory_models.AccesoriesMaterials, fields=('consumption', 'wastage', 'supplier'),extra=0)
            accessory_material_formsets = AccessoryMaterialModelFormset(queryset=accessory_material, prefix='access') if accessory_material.exists() else ''
            accessory_budget = accessory_models.AccessoryBudgets.objects.filter(budget_name = budget, accessory__style__id = style_id)
            FabricMaterialModelFormset = modelformset_factory(fabric_models.FabricMaterials, fields=('consumption', 'wastage'),extra=0)
            fabric_material_formsets = FabricMaterialModelFormset(queryset=fabric_material, prefix='fabrics') if fabric_material.exists() else ''
            for form in fabric_material_formsets :
                for field in form.visible_fields():
                    field.field.widget.attrs['class'] = 'form-control'

            for form in accessory_material_formsets :
                for field in form.visible_fields():
                    field.field.widget.attrs['class'] = 'form-control'
            fabric_budget = fabric_models.FabricBudgets.objects.filter(budget_name = budget, fabric__style__id = style_id)
            if request.method == 'POST':
                accessory_material_formsets = AccessoryMaterialModelFormset(request.POST, queryset=accessory_material, prefix='access')
                fabric_material_formsets = FabricMaterialModelFormset(request.POST, queryset=fabric_material, prefix='fabrics')
       
                if accessory_material_formsets.is_valid():
                    
                    for form in  accessory_material_formsets:
                        supplier = form.cleaned_data.get('supplier')
                        wastage = form.cleaned_data.get('wastage')
                        consumption = form.cleaned_data.get('consumption')
                        
                        if consumption <= 0:
                            continue
                        else:
                        
                            item = accessory_models.AccessoryCostings.objects.get(style__id = style_id,accessory=form.instance)
                            try:
                                accessory_models.AccessoryBudgets.objects.create(item=item.accessory.accesory, supplier=supplier, negotiated_consumption=consumption, negotiated_wastage=wastage, negotiated_price=0, budget_name=budget, is_negotiated_price_updated=False, accessory = item)
                            except IntegrityError as e:
                                msg = "Item {} Error {}".format(item,e)
                                messages.error(request,msg )
                if fabric_material_formsets.is_valid():
                    for form in fabric_material_formsets :
                        wastage = form.cleaned_data.get('wastage')

                        consumption = form.cleaned_data.get('consumption')
                    
                        if consumption  <= 0:
                            continue
                        else:
                            

                            try:
                                item = fabric_models.FabricsCostings.objects.get(style__id = style_id,fabric = form.instance)
                           
                            except Exception as e: 
                                messages.error(request,e)
                                continue
                            
                            try:
                                fabric_models.FabricBudgets.objects.create(fabric=item, item=item.fabric.fabric, negotiated_consumption=consumption, negotiated_wastage=wastage, budget_name=budget, is_negotiated_price_updated=False, neotiated_price=0) 
                            except IntegrityError as e:
                                msg = "Item {} Error {}".format(item,e)
                                messages.error(request,msg )
                

                return redirect('merchant_budget_style_wise_preview', budget_id, style_id)


            budget_exception_accessories = global_function.style_wise_revised_accessory_cost(budget_id,commercial=None,style= style_name)['exception_str']
            budget_exception_fabrics = global_function.style_wise_revised_fabric_cost(budget_id,commercial=None,style= style_name)['exception_str']
            context = {
                'budget' : budget,
                'budget_style' : budget_style,
                'accessory_costing' : accessory_costing,
                'quantity' : quantity,
                'style_name' : style_name,
                'accessory_material_formsets' : accessory_material_formsets,
                'zipped_accessory' : zip(accessory_material, accessory_material_formsets),
                'accessory_budget' : accessory_budget,
                'fabric_costing' : fabric_costing,
                'fabric_material_formsets' : fabric_material_formsets,
                'zipped_fabrics' : zip(fabric_material, fabric_material_formsets),
                'fabric_budget' : fabric_budget,
                'accessory_budget_obj':accessory_budget_obj,
                'fabric_budget_obj':fabric_budget_obj,
                'budget_exception_fabrics':budget_exception_fabrics,
                'budget_exception_accessories':budget_exception_accessories

            }
            return render(request, 'merchant_app/budget/style_wise_preview.html', context)

    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')


@login_required

def accessories_material_costiing_delete_view(request, budget_id, material_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    accessory_material = accessory_models.AccesoriesMaterials.objects.get(id = material_id)
    style_id = accessory_material.style.id

    try:
        accessory_costing = accessory_models.AccessoryCostings.objects.get(accessory = accessory_material)
    
        try:
            accessory_costing.delete()
            accessory_material.delete()
            messages.success(request, "Accessory Item is Deleted Successfully!!")
            return redirect('merchant_budget_style_wise_preview', budget_id=budget_id, style_id=style_id)
        except:
            
            messages.error(request, "This Accessory item already exist in another budget")
    except Exception as e:
            accessory_material.delete()
            messages.error(request, e)
    return redirect('merchant_budget_style_wise_preview', budget_id=budget_id, style_id=style_id)


@login_required

def budget_accessories_delete_view(request, id):
    accessory = accessory_models.AccessoryBudgets.objects.get(id = id)
    budget_id = accessory.budget_name.id

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    style_id = accessory.accessory.style.id
    merged = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_accessories=accessory)

    try: 
        accessory.delete()
        messages.success(request, "Accessory item is deleted!!")

    except Exception as e:
        msg = "Can't Delete Base Acceessory. Error: {}".format(e)
        messages.error(request,msg)
        
    return redirect('merchant_budget_style_wise_preview', budget_id, style_id)
    




    # if len(merged) != 0:
    #     messages.error(request, "Error: Accessory item can not be deleted!!")
    #     return redirect('merchant_budget_style_wise_preview', budget_id, style_id)
    
    # else:
    #     accessory.delete()
    #     messages.success(request, "Accessory item is deleted!!")
    
@login_required

def fabric_material_costiing_delete_view(request, budget_id, material_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    try:   
        fabric_material = fabric_models.FabricMaterials.objects.get(id = material_id)
        style_id = fabric_material.style.id
        fabric_costing = fabric_models.FabricsCostings.objects.get(fabric = fabric_material)
      
        try:
            fabric_costing.delete()
            fabric_material.delete()

            messages.success(request, "Fabric Item is Deleted Successfully!!")
            return redirect('merchant_budget_style_wise_preview', budget_id=budget_id, style_id=style_id)
        except:
            messages.error(request, "Fabric already exist other Budget ")
    except Exception as e:
            fabric_material.delete()
            messages.error(request, e)
    
    return redirect('merchant_budget_style_wise_preview', budget_id=budget_id, style_id=style_id)  

@login_required

def budget_fabrics_delete_view(request, id):
    fabric = fabric_models.FabricBudgets.objects.get(id = id)
    budget_id = fabric.budget_name.id

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    style_id = fabric.fabric.style.id 
    try:
        fabric.delete()
        messages.success(request, "Fabric item is deleted!!")

    except Exception as e:
        msg = "Can't Delete Base Item. Error {}".format(e)
        messages.error(request, msg)

    return redirect('merchant_budget_style_wise_preview', budget_id, style_id)

@login_required

def fabric_material_costing_create_view(request, id, budget_id):
    budget = budget_models.BudgetNames.objects.get(id = budget_id)
    if budget.budget_submit_status=='not_submit':

                if request.user.is_superuser == True:        

                    try: 
                        
                        budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

                    except:
                        return render(request, 'permission_app/permission_denied/merchant_index.html')
                
                elif request.user.marchant_user_type == 'merchant_mother_admin':        

                    try: 
                        budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
                        budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

                    except:
                        return render(request, 'permission_app/permission_denied/merchant_index.html')
                
                elif request.user.marchant_user_type == 'merchant_sister_admin':

                    try: 
                        budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
                        budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

                    except:
                        return render(request, 'permission_app/permission_denied/merchant_index.html')
                
                elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
                    teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

                    try: 
                        budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
                        budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

                    except:
                        return render(request, 'permission_app/permission_denied/merchant_index.html')
                    
                style = style_models.Styles.objects.get(id = id)
                material_form = budget_forms.SuperUserCreateFabricForm()
                global_fabric_form = fabric_forms.GlobalFabricCreate()
                material_form.fields['mill_name'].queryset = supplier_models.Suppliers.objects.filter(Q(supplier_type='fabrics')|Q(supplier_type='all'))
                cost_form = budget_forms.FabricMaterialCostForm()

                if request.method == "POST":
                    material_form = budget_forms.SuperUserCreateFabricForm(request.POST)
                    global_fabric_form = fabric_forms.GlobalFabricCreate(request.POST)
                    material_form.fields['mill_name'].queryset = supplier_models.Suppliers.objects.filter(Q(supplier_type='fabrics')|Q(supplier_type='all'))
                    cost_form = budget_forms.FabricMaterialCostForm(request.POST)
                    if material_form.is_valid() and cost_form.is_valid() and global_fabric_form.is_valid():
                        global_fabric_obj=global_fabric_form.save()
                        try:
                            
                            material = fabric_models.FabricMaterials.objects.create(style=style,mother_organization=style.mother_organization, sister_organization=style.sister_organization,branch=style.branch,create_by_user=request.user,fabric_application_model=material_form.cleaned_data['fabric_application_model'],fabric=global_fabric_obj,mill_name=material_form.cleaned_data['mill_name'],mill_type=material_form.cleaned_data['mill_type'],mill_origin=material_form.cleaned_data['mill_origin'],cuttable_width=material_form.cleaned_data['cuttable_width'],unit=material_form.cleaned_data['unit'],consumption=material_form.cleaned_data['consumption'],wastage=material_form.cleaned_data['wastage'])
                        except Exception as e:
                            msg = "Error : {}".format(e)
                            messages.error(request, msg)
                            return redirect('merchant_budget_fabric_material_create', budget_id=budget_id, id=style.id)

                        try:
                            unit_conversion = fabric_unit_models.FabricUnitConversion.objects.get(from_unit = cost_form.cleaned_data['costing_unit'], to_unit = material.unit)
                            converted_unit_price = cost_form.cleaned_data['cost_per_unit'] / unit_conversion.measurement
                        except fabric_unit_models.FabricUnitConversion.DoesNotExist:
                            msg = "Please Add {}  to {} conversion".format(cost_form.cleaned_data['costing_unit'],material.unit)
                            messages.error(request, msg)
                            material.delete()
                            return redirect('merchant_budget_fabric_material_create', budget_id=budget_id, id=style.id)
                        
                        try:


                            fabric_models.FabricsCostings.objects.create(style = style,fabric = material,cost_per_unit = converted_unit_price,create_by_user = request.user,   created_by_employee = request.user.username,mother_organization = style.mother_organization,sister_organization = style.sister_organization,branch = style.branch)
                            messages.success(request, "Fabric Material is Added Successfully!!!")
                        except IntegrityError as e :
                            material.delete()
                            msg = "Item {} Not Added!  Error : {}".format(material_form.cleaned_data['fabric'],e)
                            messages.error(request, msg)
                        except Exception as e :
                            messages.error(request,e)
                            return redirect('merchant_budget_fabric_material_create', budget_id=budget_id, id=style.id)
                        return redirect('merchant_budget_style_wise_preview', budget_id=budget_id, style_id=style.id)

                        

                            



                context = {
                    'budget_id' : budget_id,
                    'style' : style,
                    'form' : material_form,
                    'cost_form' : cost_form,
                    'global_fabric_form':global_fabric_form
                }

                return render(request, 'merchant_app/budget/fabric/create.html', context)
    else:
            return render(request, 'permission_app/permission_denied/merchant_index.html')

    

@login_required

def fabric_add_create_budget_view(request,id,budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    fabric_materials = fabric_models.Fabrics.objects.all()
    form = budget_forms.SuperUserFabricAddForm()
    
    if request.method == 'POST':
        form =budget_forms.SuperUserFabricAddForm(request.POST)
        
        if form.is_valid():
            form = form.save(commit=False)
            form.create_by_user=request.user
            form.created_date=date.today()
            form.save()
            messages.success(request, 'Success: Fabric Added Successfully!!')
            return redirect('merchant_budget_fabric_material_create', id=id, budget_id=budget_id)        
    
    context = {
        'form': form,
        'fabric_materials': fabric_materials
    }

    return render(request, 'merchant_app/budget/fabric/global_create.html', context)

@login_required

def accessory_material_costiing_create_view(request, id, budget_id):
    budget = budget_models.BudgetNames.objects.get(id = budget_id)
    if budget.budget_submit_status=='not_submit':

    
            if request.user.is_superuser == True:        

                try: 
                    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

                except:
                    return render(request, 'permission_app/permission_denied/merchant_index.html')
            
            elif request.user.marchant_user_type == 'merchant_mother_admin':        

                try: 
                    budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
                    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

                except:
                    return render(request, 'permission_app/permission_denied/merchant_index.html')
            
            elif request.user.marchant_user_type == 'merchant_sister_admin':

                try: 
                    budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
                    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

                except:
                    return render(request, 'permission_app/permission_denied/merchant_index.html')
            
            elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
                teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

                try: 
                    budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
                    budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

                except:
                    return render(request, 'permission_app/permission_denied/merchant_index.html')
                
            style = style_models.Styles.objects.get(id = id)
            material_form = budget_forms.SuperUserCreateAccessoryForm()
            cost_form = budget_forms.AccesoriesCostForm()


            if request.method == "POST":
                material_form = budget_forms.SuperUserCreateAccessoryForm(request.POST)
                cost_form = budget_forms.AccesoriesCostForm(request.POST)
                
                if material_form.is_valid() and cost_form.is_valid():
                    try:
                        material = accessory_models.AccesoriesMaterials.objects.create(style=style,mother_organization=style.mother_organization, sister_organization=style.sister_organization,branch=style.branch,create_by_user=request.user,accesory=material_form.cleaned_data['accesory'],supplier=material_form.cleaned_data['supplier'],supplier_type=material_form.cleaned_data['supplier_type'],supplier_origin=material_form.cleaned_data['supplier_origin'],material_description=material_form.cleaned_data['material_description'],unit=material_form.cleaned_data['unit'],consumption=material_form.cleaned_data['consumption'],wastage=material_form.cleaned_data['wastage'])
                    except Exception as e:
                        messages.error(request, e)
                        return redirect('merchant_budget_accessory_material_create', budget_id=budget_id, id=style.id)

                    try:
                        coefficient = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit=cost_form.cleaned_data['costing_unit'], to_unit=material.unit, type=material.accesory.unit_type)
                        converted_unit_price = cost_form.cleaned_data['cost_per_unit'] / coefficient.co_efficient_multiply_factor
                    except Exception as e:
                        material.delete()
                        messages.error(request, e)
                        return redirect('merchant_budget_accessory_material_create', budget_id=budget_id, id=style.id)
                    try:
                        accessory_models.AccessoryCostings.objects.create(style = style,accessory = material, cost_per_unit = converted_unit_price,create_by_user = request.user,created_by_employee = request.user.username,mother_organization = style.mother_organization,sister_organization = style.sister_organization,branch = style.branch)
                        messages.success(request, "Accessory Material is Added Successfully!!!")
                    except:
                        material.delete()
                        messages.error(request, e)
                        return redirect('merchant_budget_accessory_material_create', budget_id=budget_id, id=style.id)


                    return redirect('merchant_budget_style_wise_preview', budget_id=budget_id, style_id=style.id)

            context = {
                'budget_id' : budget_id,
                'style' : style,
                'material_form' : material_form,
                'cost_form' : cost_form
            }

            return render(request, 'merchant_app/budget/accessory/create.html', context)
    else:
            return render(request, 'permission_app/permission_denied/merchant_index.html')



@login_required

def accessory_add_create_budget_view(request,id,budget_id):

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    form = accessory_forms.GlobalAccessoryForm()
    unit_formset=accessory_forms.GlobalAccessoryUnitConversionsFormset(prefix='units')
    accessory = accessory_models.Accesories.objects.all().order_by('name')
    
    if request.method == 'POST':
        form = accessory_forms.GlobalAccessoryForm(request.POST)
        unit_formset=accessory_forms.GlobalAccessoryUnitConversionsFormset(request.POST,prefix='units')
        
        if form.is_valid() and unit_formset.is_valid():
            name=form.cleaned_data['name']
          
            reference=form.cleaned_data['reference']
            unit_category=form.cleaned_data['unit_category']
            form.create_by_user = request.user
            
            accessory_unit_type=accessory_unit_models.AccessoryUnitTypes.objects.create(type=name)
            global_unit_query=accessory_unit_models.GlobalUnits.objects.filter(unit_category=unit_category)
            for item in global_unit_query:
                accessory_unit_models.AccessoryUnits.objects.create(type=accessory_unit_type,name=item)
                
            globalconversions=accessory_unit_models.GlobalConversion.objects.filter(unit_category=unit_category)
            for item in globalconversions:
                from_unit=accessory_unit_models.AccessoryUnits.objects.get(name=item.from_unit,type=accessory_unit_type)
                to_unit=accessory_unit_models.AccessoryUnits.objects.get(name=item.to_unit,type=accessory_unit_type)
                accessory_unit_models.AccessoryUnitConversions.objects.create(from_unit=from_unit,to_unit=to_unit,co_efficient_multiply_factor=item.co_efficient_multiply_factor,type=accessory_unit_type)
            try:
                accesories=accessory_models.Accesories.objects.create(name=name,reference=reference,unit_type=accessory_unit_type)
            except:
                pass
            for form in unit_formset:
                try:
                    from_unit=form.cleaned_data['from_unit']
                    to_unit=form.cleaned_data['to_unit']
                    co_efficient_multiply_factor=form.cleaned_data['co_efficient_multiply_factor']
                    if co_efficient_multiply_factor is not None:
                        try:
                            from_unit_obj=accessory_unit_models.AccessoryUnits.objects.get(id=from_unit.id)
                            to_unit_obj=accessory_unit_models.AccessoryUnits.objects.get(id=to_unit.id)
                            accessory_unit_models.AccessoryUnitConversions.objects.create(from_unit=from_unit_obj,to_unit=to_unit_obj,co_efficient_multiply_factor=item.co_efficient_multiply_factor,type=accessory_unit_type)
                        except:
                            pass
                    else:
                        continue
                except:
                    pass
            messages.success(request, 'Success: Accessory Added')
            return redirect('merchant_budget_accessory_material_create', id=id, budget_id=budget_id)
    
    context = {
            'form': form,
            'accessory': accessory,
            'id' : id,
            'unit_formset':unit_formset,
    }

    return render(request, 'merchant_app/budget/accessory/global_create.html', context)
@login_required
def management_budget_approvals_view(request,job):
   
    
    if request.user.marchant_user_type != 'merchant_not_user':
        try:
            manament_user=user_models.ManagementUsers.objects.get(user=request.user)
        except:
            pass
        if request.user.is_superuser == True:        
            try: 
                form = budget_forms.BudgetFilterForm()
                budget_style = budget_models.BudgetNames.objects.filter(management_budget_submit_status='Approved').order_by('-budget_submit_time')
                
                if request.method == "POST":
                    form = budget_forms.BudgetFilterForm(request.POST)
                    if form.is_valid():
                        status = form.cleaned_data['status']
                        budget_style = budget_models.BudgetNames.objects.filter(management_budget_submit_status=status).order_by('-budget_submit_time')
                context={
                    'form':form,
                    'budget_style':budget_style
                }
            except:
                return render(request, 'permission_app/permission_denied/merchant_index.html')
        
        elif request.user.marchant_user_type == 'merchant_mother_admin':        

            try: 
                form = budget_forms.BudgetFilterForm()
                budget_style = budget_models.BudgetNames.objects.filter(management_budget_submit_status='Approved').order_by('-budget_submit_time')
                if request.method == "POST":
                    form = budget_forms.BudgetFilterForm(request.POST)
                    if form.is_valid():
                        status = form.cleaned_data['status']
                        budget_style = budget_models.BudgetNames.objects.filter(management_budget_submit_status=status).order_by('-budget_submit_time')
                context={
                    'form':form,
                    'budget_style':budget_style
                }
            except:
                return render(request, 'permission_app/permission_denied/merchant_index.html')
        
        elif request.user.marchant_user_type == 'merchant_sister_admin':

            try: 
                form = budget_forms.BudgetFilterForm()
                budget_style = budget_models.BudgetNames.objects.filter(management_budget_submit_status='Approved').order_by('-budget_submit_time')
                if request.method == "POST":
                    form = budget_forms.BudgetFilterForm(request.POST)
                    if form.is_valid():
                        status = form.cleaned_data['status']
                        budget_style = budget_models.BudgetNames.objects.filter(management_budget_submit_status=status).order_by('-budget_submit_time')
                context={
                    'form':form,
                    'budget_style':budget_style
                }
            except:
                return render(request, 'permission_app/permission_denied/merchant_index.html')

        elif request.user == manament_user.user:

            try: 
                form = budget_forms.BudgetFilterForm()
                budget_style = budget_models.BudgetNames.objects.filter(management_budget_submit_status='Approved').order_by('-budget_submit_time')
                if request.method == "POST":
                    form = budget_forms.BudgetFilterForm(request.POST)
                    if form.is_valid():
                        status = form.cleaned_data['status']
                        budget_style = budget_models.BudgetNames.objects.filter(management_budget_submit_status=status).order_by('-budget_submit_time')
                context={
                    'form':form,
                    'budget_style':budget_style
                }

            except:
                return render(request, 'permission_app/permission_denied/merchant_index.html')
        
        # context = {
        #     'budget_style' : budget_style,
        # }

        return render(request, 'merchant_app/budget/management_budget_approvals.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def budget_approvals_search_views(request):
    
    search_input= request.GET.get('search_input') 
    try:
        manament_user=user_models.ManagementUsers.objects.get(user=request.user)
    except:
        pass
    if request.user.is_superuser == True:  
        budgets = budget_models.BudgetNames.objects.filter(name__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__name__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name_old__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(agent__name__icontains=search_input).order_by('-budget_submit_time')
    elif request.user.marchant_user_type == 'merchant_mother_admin':   
        budgets = budget_models.BudgetNames.objects.filter(name__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__name__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name_old__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(agent__name__icontains=search_input).order_by('-budget_submit_time')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        budgets = budget_models.BudgetNames.objects.filter(name__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__name__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name_old__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(agent__name__icontains=search_input).order_by('-budget_submit_time')
    elif request.user == manament_user.user:
        budgets = budget_models.BudgetNames.objects.filter(name__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__name__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name_old__icontains=search_input).order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(agent__name__icontains=search_input).order_by('-budget_submit_time')
    context = {
        'budget_style': budgets,
    }
    return render(request, 'merchant_app/budget/management_budget_approvals_search.html', context)
@login_required
def budget_approvals_index_search_views(request):
    search_input= request.GET.get('search_input')
    try:
        manament_user=user_models.ManagementUsers.objects.get(user=request.user)
    except:
        pass
    if request.user.is_superuser == True:  
        budgets = budget_models.BudgetNames.objects.filter(name__icontains=search_input,management_budget_submit_status = 'pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(name__icontains=search_input,budget_submit_status = 'Pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__icontains=search_input,management_budget_submit_status = 'pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__name__icontains=search_input,budget_submit_status = 'Pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(agent__name__icontains=search_input,budget_submit_status = 'Pending').order_by('-budget_submit_time')
    elif request.user.marchant_user_type == 'merchant_mother_admin':   
        budgets = budget_models.BudgetNames.objects.filter(name__icontains=search_input,management_budget_submit_status = 'pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__icontains=search_input,management_budget_submit_status = 'pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(name__icontains=search_input,budget_submit_status = 'Pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__icontains=search_input,budget_submit_status = 'Pending').order_by('-budget_submit_time')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        budgets = budget_models.BudgetNames.objects.filter(name__icontains=search_input,management_budget_submit_status = 'pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__icontains=search_input,management_budget_submit_status = 'pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(name__icontains=search_input,budget_submit_status = 'Pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__icontains=search_input,budget_submit_status = 'Pending').order_by('-budget_submit_time')
    elif request.user == manament_user.user:
        budgets = budget_models.BudgetNames.objects.filter(name__icontains=search_input,budget_submit_status = 'Pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__icontains=search_input,budget_submit_status = 'Pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(name__icontains=search_input,management_budget_submit_status = 'pending').order_by('-budget_submit_time')|budget_models.BudgetNames.objects.filter(buyer_name__icontains=search_input,management_budget_submit_status = 'pending').order_by('-budget_submit_time')
    context = {
        'budget_style': budgets,
    }
    return render(request, 'merchant_app/budget/approvals_search.html', context)


@login_required
def budget_management_approvals_details_view(request, id):
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    # budget_id=id
    budget_status_form=budget_forms.UserBudgetCostApprovalStatusForm()
    budget_remark=budget_forms.BudgetCostingCommentForm()
    if request.method == 'POST':
        budget_status_form=budget_forms.UserBudgetCostApprovalStatusForm(request.POST)
        budget_remark=budget_forms.BudgetCostingCommentForm(request.POST)
        if budget_remark.is_valid() and budget_status_form.is_valid():
            status=budget_status_form.cleaned_data['approval_is_budget_submit_status']
            comment=budget_remark.cleaned_data['costing_rejection_comment']
            if status == 'Rejected':
                if comment:
                    budget = budget_models.BudgetNames.objects.filter(id = id).update(management_budget_submit_status=status,management_comment=comment,management_user=request.user)
                    messages.warning(request, 'Success: Budget  Rejected by Management!!')
                    return redirect('merchant_budget_management_approvals_details', id)
                else:
                    messages.warning(request, 'warning: please insert a Comment')
                    return redirect('merchant_budget_management_approvals_details', id)
            elif status == 'Approved':
                budget = budget_models.BudgetNames.objects.filter(id = id).update(management_budget_submit_status=status,management_comment=comment,management_user=request.user)
                messages.success(request, 'Success:Budget approved by Management!!')
                return redirect('merchant_budget_management_approvals_details', id)
            elif status == 'not_submit':
                budget_models.BudgetNames.objects.filter(id = id).update(management_budget_submit_status =status,management_comment=comment,management_user=request.user)
                messages.success(request, 'Success: Budget  is Submit Again !!')
                return redirect('merchant_budget_management_approvals_details', id)

    budget_calculation = global_function.budget_calculation_function(id,budget,budget_style)
    






    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'fabric_description':budget_calculation['fabric_description'],
        'fabric_budget_cost':budget_calculation['fabric_budget_cost'],
        'accessory_budget_cost':budget_calculation['accessory_budget_cost'],
        'wash_budget_cost':budget_calculation['wash_budget_cost'],
        'embroidery_budget_cost':budget_calculation['embroidery_budget_cost'],
        'cm_budget_cost':budget_calculation['cm_budget_cost'],
        'print_budget_cost':budget_calculation['print_budget_cost'],
        'budget_status_form':budget_status_form,
       
        'style_wise_commercial_budget_cost_list':budget_calculation['style_wise_commercial_budget_cost_list'],
        'budget_status_form':budget_status_form,
        'budget_remark':budget_remark,
        
    }



  

    return render(request, 'merchant_app/budget/management_approvals_details.html', context)


@login_required

def budget_details_costing_report_index_views(request):
    if request.user.is_superuser == True:        
        budgets = budget_models.BudgetNames.objects.all().order_by('-id')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        
        budgets = budget_models.BudgetNames.objects.filter(team__mother_organization__id = request.user.mother_organization.id).order_by('-id')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        budgets = budget_models.BudgetNames.objects.filter(team__sister_organization__id = request.user.sister_organization.id).order_by('-id')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_models.MerchantTeams.objects.filter(user = request.user).values_list('team', flat= True)
        budgets = budget_models.BudgetNames.objects.filter(team__id__in=list(teams)).order_by('-id')
    
    budget_list = []   
    
    for budget in budgets:
        temp = []
        file_object = None
        po_list = budget_models.BudgetPOS.objects.filter(budget_name__id = budget.id)
        po_string = ""
        style_string = ''
        style_list = budget_models.Budgets.objects.filter(budget_name=budget)
        
        for style in style_list:
            style_string += style.style.style_number + ", "
        
        for po in po_list:
            po_string += po.purchase_order.purchase_order_number + ", "        

        po_string = po_string[:len(po_string) - 2]
        style_string = style_string[:len(style_string) - 2]
        temp.append(budget.name)
        temp.append(po_string)
        temp.append(style_string)
        temp.append(budget.finance_company)
        temp.append(budget)
        temp.append(file_object)
        budget_list.append(temp)
        
    context = {
        'budgets_list': budget_list,
    }

    return render(request, 'merchant_app/budget/budget_details_report.html', context)


@login_required
def cmptw_budgeting_home_view(request, id):
    return render(request,'merchant_app/budget/cmptw/home.html',{'id':id})




@login_required
def cmptw_consolidated_budget(request,id):

   

    budget = user_wise_permission.buedget_permission(request,id)

    style_without_prices = [ x for x in (list(budget_models.Budgets.objects.filter(budget_name__id = id).values_list('style', flat=True))) if x not in list(budget_models.CMPTWStylewisePrices.objects.filter(budget__id=id).values_list('style', flat=True)) ]

   
    style_prices = style_models.Styles.objects.filter(id__in=style_without_prices)
    CMPTW_StylewisePricesFormSet = modelformset_factory( budget_models.CMPTWStylewisePrices , form=budget_forms.CMPTW_StylewisePricesForm, extra=len(style_without_prices))

    init_data_list = []
    for obj in style_prices:
        style_gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = list(budget_models.BudgetPOS.objects.filter(budget_name__id=id,purchase_order__style=obj).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))['quantity__sum']
        init_data_list.append({'style':obj, 'gmt_qty':style_gmt_qty})

    
    price_formset = CMPTW_StylewisePricesFormSet(queryset=budget_models.CMPTWStylewisePrices.objects.none(), initial=init_data_list)

    styles_with_forms = zip(style_prices, price_formset)

    budgetted_prices = budget_models.CMPTWStylewisePrices.objects.filter(budget=budget)

    total_budgeted_prices={}
    quoted_price =0
    commercial =0
    agent = 0
    profit =0
    other = 0
    total_price = 0
    for item in budgetted_prices:
        quoted_price+=item.total_quoted_price
        commercial+=item.commercial or 0
        agent += item.agent_commission or 0
        profit += item.profit_margin or 0
        other += item.other or 0
        total_price += item.total_price or 0

    total_budgeted_prices['quoted_price']=quoted_price
    total_budgeted_prices['commercial']=commercial
    total_budgeted_prices['agent']=agent
    total_budgeted_prices['profit']=profit
    total_budgeted_prices['other']=other
    total_budgeted_prices['total_price']=total_price





    #formset for taking cm price
    # budget = budget_models.BudgetNames.objects.get(id=id)
    
    style_without_cm = [ x for x in (list(budget_models.Budgets.objects.filter(budget_name__id = id).values_list('style', flat=True))) if x not in list(budget_models.CMPTW_CMS.objects.filter(budget__id=id).values_list('style', flat=True)) ]

   
    styles = style_models.Styles.objects.filter(id__in=style_without_cm)
    


    total_gmt_qty =  lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = list(budget_models.BudgetPOS.objects.filter(budget_name__id=id).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))
    
    formset_data = []

    for obj in styles:
        style_gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = list(budget_models.BudgetPOS.objects.filter(budget_name__id=id,purchase_order__style=obj).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))['quantity__sum']


        formset_data.append({
            'style': obj, 
            'form': budget_forms.CMPTW_CM_Form(initial={'object_id': obj.pk}),
            'st_qty': style_gmt_qty

        })
    # formset_data = [{'style': obj, 'form': budget_forms.CMPTW_CM_Form(initial={'object_id': obj.pk})} for obj in styles]
    cm_queryset = budget_models.CMPTW_CMS.objects.filter(budget__id=id).order_by('-id')
    cm_list =[]
    total_cm = 0
    total_unit_cm = 0
    for item in cm_queryset:
        gmt = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = list(budget_models.BudgetPOS.objects.filter(budget_name__id=id,purchase_order__style=item.style).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))['quantity__sum'] or 0
        total_cm += item.price * gmt
        total_unit_cm+=item.price

        cm_list.append([item,gmt])

    #CMPTW Material Handling
    material_form = budget_forms.CMPTW_Materials_Form()
    materials_budget = budget_models.CMPTW_Materials.objects.filter(budget__id=id).order_by('type').order_by('id')
    

    if request.method == 'POST':
       
        material_form = budget_forms.CMPTW_Materials_Form(request.POST)

        price_list = request.POST.getlist('price')
        style_id_list= request.POST.getlist('object_id')
      

   
        #CMPTW Material Handling
        if request.POST.get('cmptw_material'):

            if material_form.is_valid():
                
                material = material_form.save(commit=False)
                material.budget_id=id
        
                material.save()
                messages.success(request, 'Material Save Successfully')
                
            else:
                messages.error(request, '{}'.format(material_form.errors))

            return redirect('budget_cmptw_consolidated', id)
            
     
        elif request.POST.get('cm_submit'):
            
            count=0 
            flag = False      
            for price in price_list:
                if price == '':
                    continue
                else:
                    if float(price)<0:
                        messages.error(request, 'CM price can not be a negative number')
                        return redirect('budget_cmptw_consolidated',id)
                    
                    try:
                        cm_models.CMalias.objects.get(style_id=style_id_list[count]).delete()
                        cm_cost=cm_models.CMalias.objects.create(style_id=style_id_list[count],others =price, create_by_user=request.user)

                    except:
                        cm_cost=cm_models.CMalias.objects.create(style_id=style_id_list[count],others =price, create_by_user=request.user)

                    try:
                        budget_models.CMPTW_CMS.objects.get(budget_id = id, style_id=style_id_list[count]).delete()

                        cmptw_cm = budget_models.CMPTW_CMS.objects.create(budget_id = id, style_id=style_id_list[count], price=price)
                    except:
                        cmptw_cm = budget_models.CMPTW_CMS.objects.create(budget_id = id, style_id=style_id_list[count], price=price)

                    try:
                        cm_models.ConsolidatedBaseCMs.objects.create(base_cm=cm_cost).delete()
                        base_cm = cm_models.ConsolidatedBaseCMs.objects.create(base_cm=cm_cost,budget = budget, cmptw_cm = cmptw_cm)
                    except:
                        base_cm = cm_models.ConsolidatedBaseCMs.objects.create(base_cm=cm_cost,budget = budget, cmptw_cm = cmptw_cm)

                    try:
                        cm_models.ConsolidatedMergedCMs.objects.filter(consolidated_base_cm=base_cm).delete()
                        merged_cm = cm_models.ConsolidatedMergedCMs.objects.create(consolidated_base_cm=base_cm,consolidated_cm = cm_cost)
                    except:
                         merged_cm = cm_models.ConsolidatedMergedCMs.objects.create(consolidated_base_cm=base_cm,consolidated_cm = cm_cost)
                    try:
                        cm_models.ConsolidatedCMBudgets.objects.get(consolidated_base_cm=base_cm).delete()
                        budgeted_cm = cm_models.ConsolidatedCMBudgets.objects.create(consolidated_base_cm=base_cm,others = price)

                    except:
                        budgeted_cm = cm_models.ConsolidatedCMBudgets.objects.create(consolidated_base_cm=base_cm,others = price)
                



                    flag=True
                count+=1
            if flag:  #check if the object is created or not
                messages.success(request, 'CM Save Successfully')
               
            return redirect('budget_cmptw_consolidated', id)
        elif request.POST['style_price'] == 'style_price':
           

            price_formset = CMPTW_StylewisePricesFormSet(request.POST)
            if price_formset.is_valid():
                for form in price_formset:
                    if form.cleaned_data['total_quoted_price'] is not None and form.cleaned_data['style'] is not None:
                        price_obj = form.save(commit=False)
                        price_obj.create_by_user = request.user
                        price_obj.budget = budget
                        price_obj.save()
                messages.success(request, 'Prices Saved Successfully')
               
                return redirect('budget_cmptw_consolidated', id)

     
            

        

            
        

        
       

            



    context ={
        'id':id,
        'budget':budget,
        'formset': formset_data ,
        'cm_list': cm_list,
        "total_gmt_qty":total_gmt_qty,
        'total_cm':total_cm,
        'materials_budget':materials_budget,
        'material_form':material_form,
        "total_unit_cm":total_unit_cm,
        'price_formset':price_formset,
        'styles_with_forms': styles_with_forms,
        'budgetted_prices':budgetted_prices,
        'total_budgeted_prices':total_budgeted_prices
        

    }

    return render(request,'merchant_app/budget/cmptw/consolidated.html',context)


@login_required
def cmptw_price_delete(request,pk, budget_id):
    price_obj = budget_models.CMPTWStylewisePrices.objects.get(id = pk)
    price_obj.delete()
    messages.success(request, 'Item Deleted Successfully')
               
    return redirect('budget_cmptw_consolidated', budget_id)


@login_required
def cmptw_cm_delete(request,budget_id, id):
    try:
        cms = budget_models.CMPTW_CMS.objects.get(id=id)
        budgeted_cm = cm_models.ConsolidatedCMBudgets.objects.get(consolidated_base_cm__cmptw_cm=cms)
        cost_object = budgeted_cm.consolidated_base_cm.base_cm
        base_object = budgeted_cm.consolidated_base_cm
        budgeted_cm.delete()
        merged_object = cm_models.ConsolidatedMergedCMs.objects.filter(consolidated_base_cm=base_object).delete()
        base_object.delete()
        cost_object.delete()

        cms.delete()
        messages.success(request, 'Successfully Deleted')
    except:
        messages.error(request, 'CM is not deleted Deleted')

    return redirect('budget_cmptw_consolidated', budget_id)


@login_required
def cmptw_material_delete(request,budget_id, id):
    try:
        material = budget_models.CMPTW_Materials.objects.get(id=id)
        material.delete()
        messages.success(request, 'Successfully Deleted')
    except:
        messages.error(request, 'Item is not Deleted')

    return redirect('budget_cmptw_consolidated', budget_id)


#detail Budget

def cmptw_detail_material_preview(request,id):

    back_to_not_submit_button=False
    if request.user.is_superuser == True:  
        back_to_not_submit_button=True      

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id)
            

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, mother_organization__id = request.user.mother_organization.id)
            back_to_not_submit_button=True
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, sister_organization__id = request.user.sister_organization.id)
            back_to_not_submit_button=True
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        #check if the user is team admin of the respective budget
        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = id, budget_name__team__id__in = list(teams))
            if  request.user.marchant_user_type == 'merchant_team_admin':
                back_to_not_submit_button=True
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    #fabric material
    fabric_info = []
    consolidated_base_fabrics = fabric_models.ConsolidatedBaseFabrics.objects.filter(base_fabric__budget_name = budget).order_by('-id')
    for base_fabric in consolidated_base_fabrics:
        merged_fabrics = list(fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric=base_fabric))
        fabric_info.append({
            'base_fabric': base_fabric,
            'merged_fabric': merged_fabrics
        })

   

    #accessories_material
    accessory_info = []
    consolidated_base_accessory = accessory_models.ConsolidatedBaseAccessories.objects.filter(base_accessory__budget_name = budget).order_by('-id')
    for base_accessory in consolidated_base_accessory:
        merged_accessory = list(accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base_accessory))
        accessory_info.append({
            'base_accessory': base_accessory,
            'merged_accessory': merged_accessory
        })
    
   

    #wash_material
    wash_info =[]
    
    base_washes = wash_models.ConsolidatedBaseWashes.objects.filter(budget=budget)
   
    for base_wash in base_washes:
        merged_washes = list(wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash=base_wash))

        wash_info.append({
            'base_wash': base_wash,
            'merged_wash': merged_washes
        })
   

    

    embroidery_info =[]
    
    base_embroideries = embroidery_models.ConsolidatedBaseEmbroideries.objects.filter(budget=budget)
    for base_embroidery in base_embroideries:
        merged_embroidery = list(embroidery_models.ConsolidatedMergedEmbroideries.objects.filter(consolidated_base_embroidery=base_embroidery))

        embroidery_info.append({
            'base_embroidery': base_embroidery,
            'merged_embroidery': merged_embroidery
        })

    print_info =[]
    
    base_prints = print_models.ConsolidatedBasePrints.objects.filter(budget=budget)
    for base_print in base_prints:
        merged_print = list(print_models.ConsolidatedMergedPrints.objects.filter(consolidated_base_print = base_print))

        print_info.append({
            'base_print': base_print,
            'merged_print': merged_print
        })   

    test_info = [] 
    base_tests = material_test_models.ConsolidatedBaseTests.objects.filter(budget=budget)
    for base_test in base_tests:
        merged_test = list(material_test_models.ConsolidatedMergedTests.objects.filter(consolidated_base_test = base_test))

        test_info.append({
            'base_test': base_test,
            'merged_test': merged_test
        })   
   

    





    context={'id':id,
             'fabric_list':fabric_info, 
             'accessory_list': accessory_info,
             'wash_list':wash_info,
             'embroidery_list':embroidery_info,
             'print_list':print_info,
             'test_list':test_info,
             'budget_object':budget,
             }


    return render(request, 'merchant_app/budget/cmptw/detail_budget/material/material_preview.html',context)




def cmptw_fabric_create_view(request,id):
    budget = user_wise_permission.buedget_permission(request,id)
    fabric_budget_form= budget_forms.CMPTWFabricBudget()
    fabric_budget_form.fields['item'].queryset = budget_models.CMPTW_Materials.objects.filter(budget__id = id,type='fabrics')
    budgeted_style = list(budget_models.Budgets.objects.filter(budget_name__id=id).values_list('style', flat=True))
    style_queryset = style_models.Styles.objects.filter(id__in=budgeted_style)
    # stylewise_budget_formset = budget_forms.StyleWiseBudgetFormset()

    
    if request.method =="POST":
        fabric_budget_form = budget_forms.CMPTWFabricBudget(request.POST)
        stylewise_budget_formset = budget_forms.StyleWiseBudgetFormset(request.POST)
        fabric_budget_list = []


        if fabric_budget_form.is_valid() and stylewise_budget_formset.is_valid():
            # validation check ---> If the Item is already added as material
            if not fabric_models.ConsolidatedBaseFabrics.objects.filter(base_fabric__budget_name__id=id, base_fabric__item=fabric_budget_form.cleaned_data['fabric'],base_fabric__fabric__fabric__fabric_application=fabric_budget_form.cleaned_data['fabric_application']).exists():
            

            #check if the budget is excceding 
            # fabric_budget = fabric_models.ConsolidatedFabricBudgets.objects.filter(cmptw_item=fabric_budget_form.cleaned_data['item'])
            # total_cost = sum(obj.total_cost for obj in fabric_budget)
            
            # if (fabric_budget_form.cleaned_data['booking_qty']*fabric_budget_form.cleaned_data['cost_per_unit']+total_cost)<= budget_models.CMPTW_Materials.objects.get(id=fabric_budget_form.cleaned_data['item'].id).price:
                for form in stylewise_budget_formset:
                    if not fabric_models.FabricMaterials.objects.filter(style=form.cleaned_data['style'],fabric=fabric_budget_form.cleaned_data['fabric'],fabric_application=fabric_budget_form.cleaned_data['fabric_application']).exists():
                    
                        fabric_material = fabric_models.FabricMaterials.objects.create(fabric_application=fabric_budget_form.cleaned_data['fabric_application'],style=form.cleaned_data['style'],fabric=fabric_budget_form.cleaned_data['fabric'],cuttable_width=fabric_budget_form.cleaned_data['cuttable_width'], unit=form.cleaned_data['unit'],wastage=form.cleaned_data['wastage'], consumption= form.cleaned_data['consumption'], create_by_user=request.user)
                                        
                        fabric_costing = fabric_models.FabricsCostings.objects.create(style=form.cleaned_data['style'],fabric = fabric_material,create_by_user=request.user,cost_per_unit=0)

                    
                        fabric_budget = fabric_models.FabricBudgets.objects.create(fabric_id = fabric_costing.id, item = fabric_budget_form.cleaned_data['fabric'], neotiated_price = 0, negotiated_wastage= form.cleaned_data['wastage'], negotiated_consumption=form.cleaned_data['consumption'], budget_name_id = id,entry_provider_user = request.user, budget_id = budget_models.Budgets.objects.get(budget_name__id=id,style = form.cleaned_data['style']).id)


                        fabric_budget_list.append(fabric_budget)

                    else:
                        messages.warning(request,'Item {} with application {} is  listed in {} style repeatedly'.format(fabric_budget_form.cleaned_data['fabric'],fabric_budget_form.cleaned_data['fabric_application'],form.cleaned_data['style']))
                        continue
         

                    # if fabric_models.FabricMaterials.objects.filter(style=form.cleaned_data['style'],fabric=fabric_budget_form.cleaned_data['fabric']).exists():
                    #     fabric_material = fabric_models.FabricMaterials.objects.get(style=form.cleaned_data['style'],fabric=fabric_budget_form.cleaned_data['fabric'])
                        
                    # else:
                    #     fabric_material = fabric_models.FabricMaterials.objects.create(fabric_application=fabric_budget_form.cleaned_data['fabric_application'],style=form.cleaned_data['style'],fabric=fabric_budget_form.cleaned_data['fabric'],cuttable_width=fabric_budget_form.cleaned_data['cuttable_width'], unit=form.cleaned_data['unit'],wastage=form.cleaned_data['wastage'], consumption= form.cleaned_data['consumption'], create_by_user=request.user)
                            
                
                           
                        
                    # if fabric_models.FabricsCostings.objects.filter(style=form.cleaned_data['style'],fabric = fabric_material).exists():
                    #     fabric_costing = fabric_models.FabricsCostings.objects.get(style=form.cleaned_data['style'],fabric = fabric_material)
                    
                    
                            
                    # else:
                    #     fabric_costing = fabric_models.FabricsCostings.objects.create(style=form.cleaned_data['style'],fabric = fabric_material,create_by_user=request.user,cost_per_unit=0)


                    # if fabric_models.FabricBudgets.objects.filter(fabric = fabric_costing,budget_name__id = id).exists():
                    #     fabric_budget = fabric_models.FabricBudgets.objects.get(fabric = fabric_costing,budget_name__id = id)
                    # else:
                    #     fabric_budget = fabric_models.FabricBudgets.objects.create(fabric_id = fabric_costing.id, item = fabric_budget_form.cleaned_data['fabric'], neotiated_price = 0, negotiated_wastage= form.cleaned_data['wastage'], negotiated_consumption=form.cleaned_data['consumption'], budget_name_id = id,entry_provider_user = request.user, budget_id = budget_models.Budgets.objects.get(budget_name__id=id,style = form.cleaned_data['style']).id)

                   
                                    
               
                if fabric_models.ConsolidatedBaseFabrics.objects.filter(base_fabric_id = fabric_budget_list[0].id).exists():
                    consolidated_base_fabric = fabric_models.ConsolidatedBaseFabrics.objects.get_or_create(base_fabric_id = fabric_budget_list[0].id)
                else:
                    consolidated_base_fabric =  fabric_models.ConsolidatedBaseFabrics.objects.get_or_create(base_fabric_id = fabric_budget_list[0].id, cmptw_material = fabric_budget_form.cleaned_data['item'] )[0]
                for item in fabric_budget_list:
                    fabric_models.ConsolidatedMergedFabrics.objects.update_or_create(consolidated_base_fabric=consolidated_base_fabric, consolidated_fabric=item)

                # try:
                #     fabric_models.ConsolidatedFabricBudgets.objects.get_or_create(cmptw_item=fabric_budget_form.cleaned_data['item'], base_fabric= consolidated_base_fabric,converted_unit=fabric_budget_form.cleaned_data['costing_unit'],booking_quantity=fabric_budget_form.cleaned_data['booking_qty'],cost_per_unit=fabric_budget_form.cleaned_data['cost_per_unit'], supplier=budget_models.CMPTW_Materials.objects.get(id=fabric_budget_form.cleaned_data['item'].id).supplier)
                # except:
                #     pass

                return redirect('cmptw-detail-budget-preview', id)
            else: 
                messages.error(request, "ERROR : Already {} added in this budget".format(fabric_budget_form.cleaned_data['fabric']))
                return redirect('cmptw-detail-budget-preview', id)

    else:
        stylewise_budget_formset = budget_forms.StyleWiseBudgetFormset()
        for form in stylewise_budget_formset:
                form.fields['style'].queryset = style_queryset
                form.fields['style'].empty_label = '--SELECT--'




    context= {
        'id':id,
        'budget_form':fabric_budget_form,
        'stylewise_budget_formset':stylewise_budget_formset
        


    }
    return render(request, 'merchant_app/budget/cmptw/detail_budget/material/fabric.html',context)

@login_required
def cmptw_accessories_create_view(request,id):
    budget = user_wise_permission.buedget_permission(request,id)
    accessories_budget_form= budget_forms.CMPTWAccessoriesBudget()
    accessories_budget_form.fields['item'].queryset = budget_models.CMPTW_Materials.objects.filter(budget__id = id,type='accessories')
    budgeted_style = list(budget_models.Budgets.objects.filter(budget_name__id=id).values_list('style', flat=True))
    style_queryset = style_models.Styles.objects.filter(id__in=budgeted_style)
    # stylewise_budget_formset = budget_forms.StyleWiseBudgetFormset()

   
    if request.method =="POST":
        accessories_budget_form = budget_forms.CMPTWAccessoriesBudget(request.POST)
        stylewise_budget_formset = budget_forms.StyleWiseAccessoriesBudgetFormset(request.POST)
        if accessories_budget_form.is_valid() and stylewise_budget_formset.is_valid():

            # accessory_budget = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(cmptw_item=accessories_budget_form.cleaned_data['item'])
            # total_cost = sum(obj.total_cost for obj in accessory_budget)
            accessory_budget_list = []

            # if (accessories_budget_form.cleaned_data['booking_qty']*accessories_budget_form.cleaned_data['cost_per_unit']+total_cost)<= budget_models.CMPTW_Materials.objects.get(id=accessories_budget_form.cleaned_data['item'].id).price:
            # if not accessory_models.ConsolidatedBaseAccessories.objects.filter(base_accessory__budget_name__id=id, base_accessory__item=accessories_budget_form.cleaned_data['accessory']).exists():
            for form in stylewise_budget_formset:
                if not accessory_models.AccesoriesMaterials.objects.filter(style=form.cleaned_data['style'],accesory=accessories_budget_form.cleaned_data['accessory'],material_description=accessories_budget_form.cleaned_data['description']).exists():
                    accessory_material = accessory_models.AccesoriesMaterials.objects.create(style=form.cleaned_data['style'],accesory=accessories_budget_form.cleaned_data['accessory'],material_description=accessories_budget_form.cleaned_data['description'], unit=form.cleaned_data['unit'],wastage=form.cleaned_data['wastage'], consumption= form.cleaned_data['consumption'], create_by_user=request.user)
                    accessory_costing = accessory_models.AccessoryCostings.objects.create(style=form.cleaned_data['style'],accessory = accessory_material,create_by_user=request.user,cost_per_unit=0)
                    accessory_budget = accessory_models.AccessoryBudgets.objects.create(accessory = accessory_costing, item = accessories_budget_form.cleaned_data['accessory'], negotiated_price = 0, negotiated_wastage= form.cleaned_data['wastage'], negotiated_consumption=form.cleaned_data['consumption'], budget_name_id = id,entry_provider_user = request.user, budget_id = budget_models.Budgets.objects.get(budget_name__id=id,style = form.cleaned_data['style']).id)
                    

                    accessory_budget_list.append(accessory_budget)
                else:
                    messages.warning(request,'Item {} is mentioned in {} style repeatedly'.format(accessories_budget_form.cleaned_data['accessory'],form.cleaned_data['style']))
                    continue
            if len(accessory_budget_list)>0:
                consolidated_base_accessory =  accessory_models.ConsolidatedBaseAccessories.objects.get_or_create(base_accessory_id = accessory_budget_list[0].id, cmptw_material= accessories_budget_form.cleaned_data['item'])[0]
                for item in accessory_budget_list:
                    accessory_models.ConsolidatedMergedAccessories.objects.update_or_create(consolidated_base_accessory_id=consolidated_base_accessory.id,  consolidated_accessories=item)[0]
                
            else:
                messages.warning(request,'Item is already listed')
                

               

                




            #     if accessory_models.AccesoriesMaterials.objects.filter(style=form.cleaned_data['style'],accesory=accessories_budget_form.cleaned_data['accessory']).exists():
            #         accessory_models.AccesoriesMaterials.objects.filter(style=form.cleaned_data['style'],accesory=accessories_budget_form.cleaned_data['accessory']).delete()
                
            
            #     accessory_material = accessory_models.AccesoriesMaterials.objects.create(style=form.cleaned_data['style'],accesory=accessories_budget_form.cleaned_data['accessory'],material_description=accessories_budget_form.cleaned_data['description'], unit=form.cleaned_data['unit'],wastage=form.cleaned_data['wastage'], consumption= form.cleaned_data['consumption'], create_by_user=request.user)

            #     if accessory_models.AccessoryCostings.objects.filter(style=form.cleaned_data['style'],accessory = accessory_material).exists():
            #         accessory_models.AccessoryCostings.objects.filter(style=form.cleaned_data['style'],accessory = accessory_material).delete()

           
            #     accessory_costing = accessory_models.AccessoryCostings.objects.create(style=form.cleaned_data['style'],accessory = accessory_material,create_by_user=request.user,cost_per_unit=0)

            #     if  accessory_models.AccessoryBudgets.objects.filter(accessory__id = accessory_costing.id,budget_name__id = id).exists():
            #         accessory_models.AccessoryBudgets.objects.filter(accessory__id = accessory_costing.id,budget_name__id = id).delete()
                


              
            #     accessory_budget = accessory_models.AccessoryBudgets.objects.create(accessory = accessory_costing, item = accessories_budget_form.cleaned_data['accessory'], negotiated_price = 0, negotiated_wastage= form.cleaned_data['wastage'], negotiated_consumption=form.cleaned_data['consumption'], budget_name_id = id,entry_provider_user = request.user, budget_id = budget_models.Budgets.objects.get(budget_name__id=id,style = form.cleaned_data['style']).id)
                

            #     accessory_budget_list.append(accessory_budget)

            # if accessory_models.ConsolidatedBaseAccessories.objects.filter(base_accessory_id = accessory_budget_list[0].id).exists():
            #     accessory_models.ConsolidatedBaseAccessories.objects.filter(base_accessory_id = accessory_budget_list[0].id).delete()
     
            # consolidated_base_accessory =  accessory_models.ConsolidatedBaseAccessories.objects.get_or_create(base_accessory_id = accessory_budget_list[0].id, cmptw_material= accessories_budget_form.cleaned_data['item'])[0]

            # for item in accessory_budget_list:
            #     accessory_models.ConsolidatedMergedAccessories.objects.update_or_create(consolidated_base_accessory_id=consolidated_base_accessory.id,  consolidated_accessories=item)[0]


            return redirect('cmptw-detail-budget-preview', id)
            # else: 
            #     messages.error(request, "ERROR : Already {} added in this budget".format(accessories_budget_form.cleaned_data['accessory']))
            #     return redirect('cmptw-detail-budget-preview', id)
      

                    
    else:
        stylewise_budget_formset = budget_forms.StyleWiseAccessoriesBudgetFormset()
        for form in stylewise_budget_formset:
                form.fields['style'].queryset = style_queryset
                form.fields['style'].empty_label = '--SELECT--'

    context= {
        'id':id,
        'budget_form':accessories_budget_form ,
        'stylewise_budget_formset':stylewise_budget_formset
        


    }
    return render(request, 'merchant_app/budget/cmptw/detail_budget/material/accessories.html',context)


@login_required
def cmptw_embroidery_create_view(request,id):
    budget = user_wise_permission.buedget_permission(request,id)
   
    embroidery_form = budget_forms.CMPTWEmbroideryForm(budget=budget)
    budgeted_style = list(budget_models.Budgets.objects.filter(budget_name__id=id).values_list('style', flat=True))
    style_queryset = style_models.Styles.objects.filter(id__in=budgeted_style)
    embroidery_form.fields['style'].queryset = style_queryset

    if request.method=="POST":
        embroidery_form = budget_forms.CMPTWEmbroideryForm(request.POST, budget=budget)
        if embroidery_form.is_valid():
            style_list = list(embroidery_form.cleaned_data['style'])
            embroidery_cost_for_base_list =[]
            for style in style_list:
                embroidery_models.ConsolidatedBaseEmbroideries.objects.filter(base_embroidery__style=style).delete()
                embroidery_models.Embroideryalias.objects.filter(style=style).delete()
                embroidery_models.Embroideries.objects.filter(style=style).delete()
            
                # if embroidery_models.Embroideries.objects.filter(style=style).exists():
                #     embroidery= embroidery_models.Embroideries.objects.get(style=style)
                # else:
                embroidery=embroidery_models.Embroideries.objects.create(style=style,name=embroidery_form.cleaned_data['name'],process_details=embroidery_form.cleaned_data['process_details'], create_by_user=request.user )
              
                # if embroidery_models.Embroideryalias.objects.filter(style=style,embroidery=embroidery).exists():
                    
                #         embroidery_cost =embroidery_models.Embroideryalias.objects.get(style=style,embroidery=embroidery)
                    
                # else:
                embroidery_cost =embroidery_models.Embroideryalias.objects.create(style=style, embroidery_id=embroidery.id,embroidery_cost=0, create_by_user=request.user)
               
                    
                    
                embroidery_cost_for_base_list.append(embroidery_cost)

            if embroidery_models.ConsolidatedBaseEmbroideries.objects.filter(base_embroidery_id=embroidery_cost_for_base_list[0].id,budget_id=id).exists():

                base_embroidery = embroidery_models.ConsolidatedBaseEmbroideries.objects.get(base_embroidery_id=embroidery_cost_for_base_list[0].id,budget_id=id)
                embroidery_obj = base_embroidery.base_embroidery.embroidery
                embroidery_obj.name = embroidery_form.cleaned_data['name']
                embroidery_obj.process_details = embroidery_form.cleaned_data['process_details']
                embroidery_obj.save()


            else:
                base_embroidery = embroidery_models.ConsolidatedBaseEmbroideries.objects.create(base_embroidery_id=embroidery_cost_for_base_list[0].id,budget_id=id,cmptw_material=embroidery_form.cleaned_data['embroidery_item'])
                embroidery_obj = base_embroidery.base_embroidery.embroidery
                embroidery_obj.name = embroidery_form.cleaned_data['name']
                embroidery_obj.process_details = embroidery_form.cleaned_data['process_details']
                embroidery_obj.save()

            for merged_cost in embroidery_cost_for_base_list:
                merged_embroidery = embroidery_models.ConsolidatedMergedEmbroideries.objects.update_or_create(consolidated_base_embroidery=base_embroidery,consolidated_embroidery = merged_cost)

            

            return redirect('cmptw-detail-budget-preview', id)
        
        








    context ={
        'id':id,
        'form': embroidery_form,

    }
    return render(request, 'merchant_app/budget/cmptw/detail_budget/material/embroidery.html',context)


@login_required
def cmptw_wash_create_view(request,id):
    budget = user_wise_permission.buedget_permission(request,id)
    wash_style_form = budget_forms.CMPTWStyleForm()
    wash_material_form = budget_forms.CMPTWWashMaterialForm(budget=budget)
    # wash_cost_form = budget_forms.CMPTWWashCostingForm()
    budgeted_style = list(budget_models.Budgets.objects.filter(budget_name__id=id).values_list('style', flat=True))
    style_queryset = style_models.Styles.objects.filter(id__in=budgeted_style)
    wash_style_form.fields['style'].queryset = style_queryset

    if request.method=="POST":
        wash_style_form = budget_forms.CMPTWStyleForm(request.POST)
        wash_material_form = budget_forms.CMPTWWashMaterialForm(request.POST,budget=budget)
        # wash_cost_form = budget_forms.CMPTWWashCostingForm(request.POST)
        if wash_style_form.is_valid() and wash_material_form.is_valid() :
            style_list = list(wash_style_form.cleaned_data['style'])
            wash_cost_for_base_list =[]
            for style in style_list:
                wash_models.ConsolidatedBaseWashes.objects.filter(base_wash__style=style).delete()
                wash_models.Washingalias.objects.filter(style=style).delete()
                wash_models.Washings.objects.filter(style=style).delete()

                washing = wash_material_form.save(commit=False)
                washing.style = style
                washing.create_by_user=request.user
                washing.pk = None
                washing.save()

                wash_cost=wash_models.Washingalias.objects.create(style=style,washing=washing)
                                    
                wash_cost_for_base_list.append(wash_cost)
            if wash_models.ConsolidatedBaseWashes.objects.filter(base_wash_id=wash_cost_for_base_list[0].id,budget_id=id).exists():
               wash_models.ConsolidatedBaseWashes.objects.filter(base_wash_id=wash_cost_for_base_list[0].id,budget_id=id).delete()
                           
               
            base_wash = wash_models.ConsolidatedBaseWashes.objects.create(base_wash_id=wash_cost_for_base_list[0].id,budget_id=id,cmptw_material=wash_material_form.cleaned_data['wash_item'])
            base_wash_obj= base_wash.base_wash.washing
            base_wash_obj.name = wash_material_form.cleaned_data['name']
            base_wash_obj.plant_type = wash_material_form.cleaned_data['plant_type']
            base_wash_obj.plant_origin = wash_material_form.cleaned_data['plant_origin']
            base_wash_obj.save()
               

            for merged_cost in wash_cost_for_base_list:
                merged_wash = wash_models.ConsolidatedMergedWashes.objects.update_or_create(consolidated_base_wash=base_wash,consolidated_wash= merged_cost)

            

            return redirect('cmptw-detail-budget-preview', id)
        
        



# process_details,process_cost,d_crinkle,whisker,destroy, sand_blasting,pp_spray,tagging,other, over_dye,plant



    context ={
        'id':id,
        'wash_style_form': wash_style_form,
        'wash_material_form':wash_material_form,


    }
    return render(request, 'merchant_app/budget/cmptw/detail_budget/material/wash.html',context)




@login_required
def cmptw_print_create_view(request,id):
    budget = user_wise_permission.buedget_permission(request,id)
    print_form = budget_forms.CMPTWPrintForm(budget=budget)
    budgeted_style = list(budget_models.Budgets.objects.filter(budget_name__id=id).values_list('style', flat=True))
    style_queryset = style_models.Styles.objects.filter(id__in=budgeted_style)
    print_form.fields['style'].queryset = style_queryset

    if request.method=="POST":
        print_form = budget_forms.CMPTWPrintForm(request.POST, budget=budget)
        if print_form.is_valid():
            style_list = list(print_form.cleaned_data['style'])
            print_cost_for_base_list =[]
            for style in style_list:
                print_models.ConsolidatedBasePrints.objects.filter(base_print__style=style).delete()
                print_models.Printalias.objects.filter(style=style).delete()
                print_models.Prints.objects.filter(style=style).delete()
            
                
                print_obj=print_models.Prints.objects.create(style=style,name=print_form.cleaned_data['name'],process_details=print_form.cleaned_data['process_details'], create_by_user=request.user )
              
               
                print_cost = print_models.Printalias.objects.create(style=style, print_object_id=print_obj.id,print_cost=0, create_by_user=request.user)
               
                    
                    
                print_cost_for_base_list.append(print_cost)
            # print_cost_for_base_list = print_cost_for_base_list.sort(print_cost_for_base_list)


            if print_models.ConsolidatedBasePrints.objects.filter(base_print_id=print_cost_for_base_list[0].id,budget_id=id).exists():
               base_print =  print_models.ConsolidatedBasePrints.objects.get(base_print_id=print_cost_for_base_list[0].id,budget_id=id)
               print_obj= base_print.base_print.print_object
               print_obj.process_details = print_form.cleaned_data['process_details']
               print_obj.name = print_form.cleaned_data['name']
               print_obj.save()
      
               
             

            else:
            
                base_print = print_models.ConsolidatedBasePrints.objects.create(base_print_id=print_cost_for_base_list[0].id,budget_id=id,cmptw_material=print_form.cleaned_data['print_item'])
                print_obj= base_print.base_print.print_object
                print_obj.process_details = print_form.cleaned_data['process_details']
                print_obj.name = print_form.cleaned_data['name']
                print_obj.save()
            for merged_cost in print_cost_for_base_list:
                merged_print = print_models.ConsolidatedMergedPrints.objects.update_or_create(consolidated_base_print=base_print,consolidated_print = merged_cost)

            

            return redirect('cmptw-detail-budget-preview', id)
        
       


    context ={
        'id':id,
        'form': print_form,

    }
    return render(request, 'merchant_app/budget/cmptw/detail_budget/material/print.html',context)


@login_required
def cmptw_test_create_view(request,id):
    budget = user_wise_permission.buedget_permission(request,id)
   
    test_form = budget_forms.CMPTWTestForm(budget=budget)
    style_form = budget_forms.CMPTWStyleForm()
    budgeted_style = list(budget_models.Budgets.objects.filter(budget_name__id=id).values_list('style', flat=True))
    style_queryset = style_models.Styles.objects.filter(id__in=budgeted_style)
    style_form.fields['style'].queryset = style_queryset

    if request.method=="POST":
        test_form = budget_forms.CMPTWTestForm(request.POST,budget=budget)
        style_form = budget_forms.CMPTWStyleForm(request.POST)
        if test_form.is_valid() and style_form.is_valid():
            style_list = list(style_form.cleaned_data['style'])
            test_cost_for_base_list =[]
            for style in style_list:
                material_test_models.ConsolidatedBaseTests.objects.filter(base_test__style=style).delete()
                material_test_models.MaterialTestalias.objects.filter(style=style).delete()
              
            
                
              
                # if material_test_models.MaterialTestalias.objects.filter(style=style).exists():
                    
                #     test_cost =material_test_models.MaterialTestalias.objects.get(style=style).delete()
                    
                
                test_cost =   material_test_models.MaterialTestalias.objects.create(style=style,create_by_user=request.user)
                    
                   
                    
                    
                test_cost_for_base_list.append(test_cost)
            # print_cost_for_base_list = print_cost_for_base_list.sort(print_cost_for_base_list)


            if material_test_models.ConsolidatedBaseTests.objects.filter(base_test = test_cost_for_base_list[0],budget_id=id).exists():
               base_test =  material_test_models.ConsolidatedBaseTests.objects.get(base_test_id=test_cost_for_base_list[0].id,budget_id=id)
               test_obj= base_test.base_test
               test_obj.cmptw_material = test_form.cleaned_data['test_item']
            #    test_obj.trim_test_description = test_form.cleaned_data['trim_test_description']
            #    test_obj.thread_test_description = test_form.cleaned_data['thread_test_description']
            #    test_obj.wash_test_description  = test_form.cleaned_data['wash_test_description']
            #    test_obj.embroidery_test_description = test_form.cleaned_data['embroidery_test_description']
            #    test_obj.print_test_description = test_form.cleaned_data['print_test_description']
               
               test_obj.save()
               
               
               

            else:
               
            
                base_test = material_test_models.ConsolidatedBaseTests.objects.create(base_test_id=test_cost_for_base_list[0].id,budget_id=id,cmptw_material=test_form.cleaned_data['test_item'])
                test_obj= base_test.base_test
                test_obj.cmptw_material = test_form.cleaned_data['test_item']
                # test_obj.fabric_test_description = test_form.cleaned_data['fabric_test_description']
                # test_obj.trim_test_description = test_form.cleaned_data['trim_test_description']
                # test_obj.thread_test_description = test_form.cleaned_data['thread_test_description']
                # test_obj.wash_test_description  = test_form.cleaned_data['wash_test_description']
                # test_obj.embroidery_test_description = test_form.cleaned_data['embroidery_test_description']
                # test_obj.print_test_description = test_form.cleaned_data['print_test_description']
               
                test_obj.save()
            for merged_cost in test_cost_for_base_list:
                merged_print = material_test_models.ConsolidatedMergedTests.objects.update_or_create(consolidated_base_test=base_test,consolidated_test = merged_cost)

            

            return redirect('cmptw-detail-budget-preview', id)
        
       


    context ={
        'id':id,
        'form': test_form,
        'style_form':style_form,

    }
    return render(request, 'merchant_app/budget/cmptw/detail_budget/material/test.html',context)




















@login_required
def CMPTW_material_fabric_delete(request,pk,id):
    
    try:
        # base_fabric = fabric_models.ConsolidatedBaseFabrics.objects.get(id=pk)
        # base = base_fabric
        # fabric_budget = base_fabric.base_fabric
        # costing = base_fabric.base_fabric.fabric
        # material=costing.fabric
        # base.delete()
        # fabric_budget.delete()
        # costing.delete()
        # material.delete()

        base_fabric = fabric_models.ConsolidatedBaseFabrics.objects.get(id=pk)
        merged_fabrics = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric=base_fabric)

        budgeted_ids = merged_fabrics.values_list('consolidated_fabric', flat=True)
        budgets = fabric_models.FabricBudgets.objects.filter(id__in = list(budgeted_ids))
        costing_ids = budgets.values_list('fabric', flat=True)
        costings = fabric_models.FabricsCostings.objects.filter(id__in = list(costing_ids))
        material_ids = costings.values_list('fabric', flat=True)

        material=fabric_models.FabricMaterials.objects.filter(id__in = list(material_ids))
        
        base_fabric.delete()
        budgets.delete()
        costings.delete()
        material.delete()


        messages.success(request, "Item is deleted")

    except Exception as e:
        messages.error(request, "Can not be deleted. Error {} ".format(e))
    return redirect('cmptw-detail-budget-preview', id)


@login_required
def CMPTW_material_accessory_delete(request,pk,id):
    try:
        base_accessory = accessory_models.ConsolidatedBaseAccessories.objects.get(id=pk)
        merged_accessories = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base_accessory)

        budgeted_ids = merged_accessories.values_list('consolidated_accessories', flat=True)
        budgets = accessory_models.AccessoryBudgets.objects.filter(id__in = list(budgeted_ids))
        costing_ids = budgets.values_list('accessory', flat=True)
        costings = accessory_models.AccessoryCostings.objects.filter(id__in = list(costing_ids))
        material_ids = costings.values_list('accessory', flat=True)

        material=accessory_models.AccesoriesMaterials.objects.filter(id__in = list(material_ids))
        
        # base = base_accessory
        # accessory_budget = base_accessory.base_accessory
        # costing = base_accessory.base_accessory.accessory
        # material=costing.accessory
        base_accessory.delete()
        budgets.delete()
        costings.delete()
        material.delete()

        messages.success(request, "Item is deleted")

    except Exception as e:
        messages.error(request, "Can be Deleted. Error {} ".format(e))
    return redirect('cmptw-detail-budget-preview', id)

@login_required
def CMPTW_material_wash_delete(request,pk,id):
    try:
        base_wash = wash_models.ConsolidatedBaseWashes.objects.get(id=pk)

        merged_wash = wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash=base_wash)

        costing_ids = merged_wash.values_list('consolidated_wash', flat=True)
        costings = wash_models.Washingalias.objects.filter(id__in = list(costing_ids))

        
        
        material_ids = costings.values_list('washing', flat=True)

        material=wash_models.Washings.objects.filter(id__in = list(material_ids))


        
        base_wash.delete()
        costings.delete()
        material.delete()
        messages.success(request, "Item is deleted")

    except Exception as e:
        messages.error(request, "Can be Deleted. Error {} ".format(e))
    return redirect('cmptw-detail-budget-preview', id)

@login_required
def CMPTW_material_print_delete(request,pk,id):
    try:

        base_print = print_models.ConsolidatedBasePrints.objects.get(id=pk)

        merged_print = print_models.ConsolidatedMergedPrints.objects.filter(consolidated_base_print=base_print)

        costing_ids = merged_print.values_list('consolidated_print', flat=True)
        costings = print_models.Printalias.objects.filter(id__in = list(costing_ids))

        
        
        material_ids = costings.values_list('print_object', flat=True)

        material=print_models.Prints.objects.filter(id__in = list(material_ids))


        
        base_print.delete()
        costings.delete()
        material.delete()
        messages.success(request, "Item is deleted")


    except Exception as e:
        messages.error(request, "Can be Deleted. Error {} ".format(e))
    return redirect('cmptw-detail-budget-preview', id)

@login_required
def CMPTW_material_embroidery_delete(request,pk,id):
    try:
        base_embroidery = embroidery_models.ConsolidatedBaseEmbroideries.objects.get(id=pk)
        costing = base_embroidery.base_embroidery
        material = costing.embroidery
        base_embroidery.delete()
        costing.delete()
        material.delete()
        messages.success(request, "Item is deleted")

    except Exception as e:
        messages.error(request, "Can be Deleted. Error {} ".format(e))
    return redirect('cmptw-detail-budget-preview', id)


@login_required
def CMPTW_consolidated_base_test_delete(request,pk,id):
  
    try:
       base_object =  material_test_models.ConsolidatedBaseTests.objects.get(id=pk)
       costing = base_object.base_test
       base_object.delete()
       costing.delete()
       messages.success(request, "Item is deleted")

    except Exception as e:
        messages.warning(request, "Can be Deleted. Error {} ".format(e))
    return redirect('cmptw-detail-budget-preview', id)
   


def fabric_budget_update_views(request,pk,id):
    fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.get(id=pk)
    fabric_id=fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric=fabric_obj.base_fabric).values_list('consolidated_fabric',flat=True)
    form=fabric_forms.FabricMaterialBudgetForm(instance=fabric_obj)
    if request.method=="POST":
        form=fabric_forms.FabricMaterialBudgetForm(request.POST,instance=fabric_obj)
        if form.is_valid():
            cost_per_unit=form.cleaned_data['cost_per_unit']
            fabric_models.FabricBudgets.objects.filter(id__in=list(fabric_id)).update(neotiated_price=cost_per_unit)
            form.save()
            messages.success(request, "Fabric  Updated Successfully")
            return redirect('merchant_budget_details', id)

    context={
        'form':form,
    }
    return render(request, 'merchant_app/budget/fabric/update.html',context)
def accessory_budget_update_views(request,pk,id):
    accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.get(id=pk)
    accessory_id=accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=accessory_obj.base_accessory).values_list('consolidated_accessories',flat=True)
    form=accessory_forms.AccessoryMaterialBudgetForm(instance=accessory_obj)
    form.fields['converted_unit'].queryset =accessory_unit_models.AccessoryUnits.objects.filter(type=accessory_obj.base_accessory.base_accessory.item.unit_type)
    if request.method=="POST":
        form=accessory_forms.AccessoryMaterialBudgetForm(request.POST,instance=accessory_obj)
        if form.is_valid():
            cost_per_unit=form.cleaned_data['cost_per_unit']
            accessory_models.AccessoryBudgets.objects.filter(id__in=list(accessory_id)).update(negotiated_price=cost_per_unit)
            form.save()
            messages.success(request, "Accessories  Updated Successfully")
            return redirect('merchant_budget_details', id)

    context={
        'form':form,
    }
    return render(request, 'merchant_app/budget/accessory/update.html',context)
def update_consolidated_wash_budget(request, pk,id):
    instance = get_object_or_404(wash_models.ConsolidatedWashBudgets, pk=pk)

    if request.method == 'POST':
        form = wash_forms.ConsolidatedWashBudgetsForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "wash  Updated Successfully")
            return redirect('merchant_budget_details', id)
    else:
        form = wash_forms.ConsolidatedWashBudgetsForm(instance=instance)

    context={
        'form':form,
    }
    return render(request, 'merchant_app/budget/consolidated/wash/update.html',context)

@login_required
def budget_change_log_views(request,pk):
    if request.user.is_superuser == True:  
   
        try: 
            budget_name_obj = budget_models.BudgetNames.objects.get(id = pk)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = pk)
            

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget_name_obj = budget_models.BudgetNames.objects.get(id = pk, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = pk, mother_organization__id = request.user.mother_organization.id)
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget_name_obj = budget_models.BudgetNames.objects.get(id = pk, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = pk, sister_organization__id = request.user.sister_organization.id)
            back_to_not_submit_button=True
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        #check if the user is team admin of the respective budget
        

        try: 
            budget_name_obj = budget_models.BudgetNames.objects.get(id = pk, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = pk, budget_name__team__id__in = list(teams))
            if  request.user.marchant_user_type == 'merchant_team_admin':
                back_to_not_submit_button=True
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    budget_obj=budget_models.BudgetChangeLog.objects.filter(budget_id=budget_name_obj.id)
    all_fabric_list=[]
    all_accessory_list=[]
    all_wash_list=[]
    all_print_list=[]
    all_embroidery_list=[]
    all_Commercial_list=[]
    all_Cm_list=[]
    for budget in budget_obj:
        
        if budget.model_name == 'ConsolidatedFabricBudgets':
            try:
                fabric_list=[]
                fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.get(id=budget.object_id)
                fabric_list.append(fabric_obj)
                fabric_list.append(budget)
                all_fabric_list.append(fabric_list)
            except:
                pass
        elif budget.model_name == 'ConsolidatedAccessoryBudgets':
            try:
                accessory_list=[]
                accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.get(id=budget.object_id)
                accessory_list.append(accessory_obj)
                accessory_list.append(budget)
                all_accessory_list.append(accessory_list)
            except:
                pass
        elif budget.model_name == 'ConsolidatedWashBudgets':
            try:
                wash_list=[]
                wash_obj=wash_models.ConsolidatedWashBudgets.objects.get(id=budget.object_id)
                wash_list.append(wash_obj)
                wash_list.append(budget)
                all_wash_list.append(wash_list)
            except:
                pass
        elif budget.model_name == 'ConsolidatedPrintBudget':
            try:
                print_list=[]
                print_obj=print_models.ConsolidatedPrintBudget.objects.get(id=budget.object_id)
                print_list.append(print_obj)
                print_list.append(budget)
                all_print_list.append(print_list)
            except:
                pass
        elif budget.model_name == 'ConsolidatedEmbroideryBudgets':
            try:
                embroidery_list=[]
                embroidery_obj=embroidery_models.ConsolidatedEmbroideryBudgets.objects.get(id=budget.object_id)
                embroidery_list.append(embroidery_obj)
                embroidery_list.append(budget)
                all_embroidery_list.append(embroidery_list)
            except:
                pass
        elif budget.model_name == 'ConsolidatedCommercialBudgets':
            try:
                Commercial_list=[]
                Commercial_obj=commercial_and_other_models.ConsolidatedCommercialBudgets.objects.get(id=budget.object_id)
                Commercial_list.append(Commercial_obj)
                Commercial_list.append(budget)
                all_Commercial_list.append(Commercial_list)
            except:
                pass
        elif budget.model_name == 'ConsolidatedCMBudgets':
            try:
                Cm_list=[]
                Cm_obj=cm_models.ConsolidatedCMBudgets.objects.get(id=budget.object_id)
                Cm_list.append(Cm_obj)
                Cm_list.append(budget)
                all_Cm_list.append(Cm_list)
            except:
                pass
        
    context={
        'budget':budget_name_obj, 
        'id':budget_name_obj.id,
        'all_fabric_list': all_fabric_list,
        'all_accessory_list':all_accessory_list,
        'all_wash_list':all_wash_list,
        'all_print_list':all_print_list,
        'all_embroidery_list':all_embroidery_list,
        'all_Commercial_list':all_Commercial_list,
        'all_Cm_list':all_Cm_list,
    }
    return render(request, 'merchant_app/budget/budget_chnage.html',context)

from ..models import sales_contract_models
def budget_wise_all_style_document_views(request,pk):
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = pk)
            style_id_list = budget_models.Budgets.objects.filter(budget_name__id = pk).values_list('style',flat=True)
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = pk, team__mother_organization__id = request.user.mother_organization.id)
            style_id_list = budget_models.Budgets.objects.filter(budget_name__id = pk, mother_organization__id = request.user.mother_organization.id).values_list('style',flat=True)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = pk, team__sister_organization__id = request.user.sister_organization.id)
            style_id_list = budget_models.Budgets.objects.filter(budget_name__id = pk, sister_organization__id = request.user.sister_organization.id).values_list('style',flat=True)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = pk, team__id__in = list(teams))
            style_id_list = budget_models.Budgets.objects.filter(budget_name__id = pk, budget_name__team__id__in = list(teams)).values_list('style',flat=True)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    style_objects=style_models.Styles.objects.filter(id__in=list(style_id_list))
    buyer_sales_contracts = sales_contract_models.SalesContractBudgets.objects.filter(budget__id=pk).values_list('sales_contract',flat=True)
    sales_contract_doucuments = sales_contract_models.SalesContractDocuments.objects.filter(sales_contract__id__in=list(buyer_sales_contracts))
    style_list = []
    for style in style_objects:
        temp = {}
        temp['style']=style
        temp['pos']=budget_models.BudgetPOS.objects.filter(budget_name__id=pk,purchase_order__style=style)
        style_list.append(temp)


    
    context={
        'budget_info':budget,
        'style_obj':style_list,
        'SalesContracts':sales_contract_doucuments
    }
    return render(request, 'merchant_app/budget/style_docment.html',context)


# BUDGET STYLE ALIAS

@login_required
def budget_style_alias_index_view(request, pk):
    budget = budget_models.BudgetNames.objects.get(id=pk)
    budget_style=budget_models.Budgets.objects.filter(budget_name=budget)
    obj_list = budget_models.BudgetStyleAlias.objects.filter(budget=budget).select_related('style').order_by('style__style_number','-id')
    page = request.GET.get('page')
    paginator = Paginator(obj_list, 20)
    try:
        obj_list = paginator.page(page)
    except PageNotAnInteger:
        obj_list = paginator.page(1)
    except EmptyPage:
        obj_list = paginator.page(paginator.num_pages)

    context = {
        'obj_list': obj_list,
        'budget': budget,
        'budget_style':budget_style
    }
    return render(request, 'merchant_app/budget/budget_style_alias/index.html', context)

@login_required
def budget_style_alias_create_view(request, pk):
    budget_obj = budget_models.BudgetNames.objects.get(id=pk)
    style_ids = budget_models.Budgets.objects.filter(budget_name=budget_obj).values_list('style', flat=True)
    budgetStyleFormset = modelformset_factory(budget_models.BudgetStyleAlias, form=budget_forms.BudgetStyleAliasForm, extra=1)
    budget_style_formset = budgetStyleFormset(queryset=budget_models.BudgetStyleAlias.objects.none(), prefix='alias')
    for form in budget_style_formset:
        form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(style_ids))
    if request.method == "POST":
        budget_style_formset = budgetStyleFormset(request.POST, prefix='alias')
        for form in budget_style_formset:
            form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(style_ids))
        if budget_style_formset.is_valid():
            is_saved = False
            for form in budget_style_formset:
                style = form.cleaned_data.get('style')
                name = form.cleaned_data.get('name')
                if style is None and name is None:
                    messages.warning(request, "Invalid Form. Please fill up the form.")
                    continue

                elif budget_models.BudgetStyleAlias.objects.filter(style=style, name=name).exists():
                    messages.warning(request, f"A name '{name}' already exists for {style}.")
                    continue

                form = form.save(commit=False)
                form.budget = budget_obj
                form.save()
                is_saved = True
            
            if is_saved:
                messages.success(request, "Budget Style Alise Successfully Done!!!")
                return redirect("budget_style_alias_index", budget_obj.id)
        else:
            print("errors: ", budget_style_formset.errors)
            messages.error(request, "Invalid form.")
    context = {
        'budget_style_formset': budget_style_formset,
        'budget': budget_obj
    }
    return render(request, 'merchant_app/budget/budget_style_alias/create.html', context)

@login_required
def budget_style_alias_update_view(request, pk, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    style_ids = budget_models.Budgets.objects.filter(budget_name=budget).values_list('style', flat=True)
    get_obj = budget_models.BudgetStyleAlias.objects.get(id=pk)
    form = budget_forms.BudgetStyleAliasForm(instance=get_obj)
    form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(style_ids))
    if request.method == "POST":
        form = budget_forms.BudgetStyleAliasForm(request.POST, instance=get_obj)
        form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(style_ids))
        if form.is_valid():
            style = form.cleaned_data.get('style')
            name = form.cleaned_data.get('name')
            if budget_models.BudgetStyleAlias.objects.filter(style=style, name=name).exists():
                messages.warning(request, "A style with this name already exists.")
            else:
                form = form.save(commit=False)
                form.budget = budget
                form.save()
                messages.success(request, "Information Updated Successfully!!!")
                return redirect("budget_style_alias_index", budget.id)
        else:
            messages.success(request, "Invalid Form")
    context = {
        'form': form,
        'budget': budget
    }
    return render(request, 'merchant_app/budget/budget_style_alias/update.html', context)

@login_required
def budget_style_alias_delete_view(request, pk, budget_id):
    try:
        budget = budget_models.BudgetNames.objects.get(id=budget_id)
        get_obj = get_object_or_404(budget_models.BudgetStyleAlias, id=pk)
        get_obj.delete()
        messages.success(request, "Item Deleted Successfully!!!")
        return redirect("budget_style_alias_index", budget.id)
    except:
        messages.error(request, "Delete is not possible")
        return redirect("budget_style_alias_index", budget.id)
    
@login_required
def budget_style_alias_search_view(request, pk):
    budget = budget_models.BudgetNames.objects.get(id=pk)
    search_word = request.GET.get('search_id')
    obj_list = (
        budget_models.BudgetStyleAlias.objects.filter(style__style_number__icontains=search_word, budget=budget)|
        budget_models.BudgetStyleAlias.objects.filter(name__icontains=search_word, budget=budget)
    ).select_related('style').order_by('style__style_number','-id')
    context = {
        'obj_list': obj_list,
        'budget': budget
    }
    return render(request, 'merchant_app/budget/budget_style_alias/search.html', context)

# PO
@login_required
def budget_pos_index_view(request, pk):
    budget = budget_models.BudgetNames.objects.get(id=pk)
    budget_style=budget_models.Budgets.objects.filter(budget_name=budget)
    style_ids = budget_models.Budgets.objects.filter(budget_name=budget).values_list("style", flat=True)
    po_obj = purchase_order_models.PurchaseOrders.objects.filter(style__id__in=list(style_ids)).values_list('id', flat=True)
    
    # style_ids = budget_models.Budgets.objects.filter(budget_name=budget).values_list("style", flat=True)
    # budget_id = budget_models.Budgets.objects.filter(budget_name=budget).values_list('id', flat=True)
    # pos_id = budget_models.BudgetPOS.objects.filter(budget__id__in=list(budget_id)).values_list('purchase_order', flat=True)
    # po_obj = purchase_order_models.PurchaseOrders.objects.filter(id__in=list(pos_id)).values_list('id', flat=True)


    if request.user.is_superuser == True or request.user.marchant_user_type in ['merchant_mother_admin', 'merchant_sister_admin']:
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(po_obj)).order_by('-id', 'purchase_number__style__style_number', 'purchase_number__purchase_order_number')
    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__style__team__id__in = list(teams), purchase_number__id__in=list(po_obj)).order_by('-id', 'purchase_number__style__style_number', 'purchase_number__purchase_order_number')

    grouped_data = []
    style_po_dict = defaultdict(lambda: defaultdict(list))

    for lot in lot_number_list:
        style_number = lot.purchase_number.style.style_number
        po_number = lot.purchase_number.purchase_order_number
        style_po_dict[style_number][po_number].append(lot)

    for style_number, po_dict in style_po_dict.items():
        po_list = []
        for po_number, lots in po_dict.items():
            po_list.append({
                'po_number': po_number,
                'lots': lots,
                'po_rowspan': len(lots),
                'unit_price': lots[0].purchase_number.confirm_unit_price if lots else 0
            })

        total_lots = sum(po['po_rowspan'] for po in po_list)
        grouped_data.append({
            'style_number': style_number,
            'lot_count': total_lots,
            'purchase_orders': po_list
        })


    paginator = Paginator(grouped_data, 20)
    page = request.GET.get('page')

    try:
        lot_number = paginator.page(page)
    except PageNotAnInteger:
        lot_number = paginator.page(1)
    except EmptyPage:
        lot_number = paginator.page(paginator.num_pages)  

    context = {
        'budget': budget,
        'lot_number_list': lot_number,
        'budget_style':budget_style
    }
    return render(request, 'merchant_app/budget/po/index.html', context)

@login_required
def budget_pos_create_view(request, pk):
    budget = budget_models.BudgetNames.objects.get(id=pk)
    budget_names_obj = budget_models.BudgetNames.objects.filter(id=budget.id).values_list('id', flat=True)
    obj_budget_list = budget_models.Budgets.objects.filter(budget_name__id__in=list(budget_names_obj)).values_list('style',flat=True)
    if request.method == "POST":
        form = budget_forms.BudgetPosForm(request.POST)
        form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(obj_budget_list))
        po_document_form = purchase_order_forms.PurchaseOrderFileForm(request.POST)
        if form.is_valid() and po_document_form.is_valid():
            style_id = request.POST.get('style')
            style = style_models.Styles.objects.get(id=style_id)
            files = request.FILES.getlist('po_documents')
            budget_obj = budget_models.Budgets.objects.filter(style=style, budget_name=budget).first()
            try:
                with transaction.atomic():
                    instance = form.save(commit=False)
                    instance.create_by_user = request.user
                    instance.mother_organization = style.mother_organization
                    instance.sister_organization = style.sister_organization
                    instance.branch = style.branch
                    instance.save()

                    for file in files:
                        purchase_order_models.PurchaseOrderFiles.objects.create(
                            po = instance,
                            file = file
                        )

                    if not budget_obj:
                        messages.error(request, "No budget found for the selected style.")
                        return redirect("budget_pos_create_url", budget.id)

                    budget_models.BudgetPOS.objects.create(
                        budget_name = budget,
                        purchase_order = instance,
                        budget = budget_obj
                    )
                    messages.success(request, "PO Added Successfully!!!")
                    return redirect("budget_pos_index_url", budget.id)
            except:
                messages.error(request, "Budget PO is not added")
        else:
            messages.error(request, "Invalid Form")
    else:
        form = budget_forms.BudgetPosForm()
        po_document_form = purchase_order_forms.PurchaseOrderFileForm()

        if request.user.is_superuser == True:
            form.fields['style'].queryset =style_models.Styles.objects.filter(id__in=list(obj_budget_list), is_cost_submit_status='Approved')
    
        elif request.user.marchant_user_type == 'merchant_mother_admin':
            form.fields['style'].queryset =style_models.Styles.objects.filter(id__in=list(obj_budget_list), is_cost_submit_status='Approved', mother_organization__id = request.user.mother_organization.id)
        
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['style'].queryset =style_models.Styles.objects.filter(id__in=list(obj_budget_list), is_cost_submit_status='Approved', sister_organization__id = request.user.sister_organization.id)
        
        else:
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
            form.fields['style'].queryset =style_models.Styles.objects.filter(id__in=list(obj_budget_list), is_cost_submit_status='Approved', team__id__in=list(teams))
    
    context = {
        'form': form,
        'po_document_form': po_document_form,
        'budget': budget
    }
    return render(request, 'merchant_app/budget/po/create.html', context)

@login_required()
def budget_pos_details_view(request, pk, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    style_ids = budget_models.Budgets.objects.filter(budget_name=budget).values_list("style", flat=True)
    if request.user.is_superuser == True or request.user.marchant_user_type in ['merchant_mother_admin', 'merchant_sister_admin']:
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__id=pk)
    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__id=pk, purchase_number__style__team__id__in = list(teams))
        
        
    file_list = purchase_order_models.PurchaseOrderFiles.objects.filter(po__id=pk)
    purchase_order = purchase_order_models.PurchaseOrders.objects.get(id = pk)

    if lot_number_list.exists():
        style = lot_number_list.first().purchase_number.style
    else:
        messages.warning(request, 'Warning: No lot numbers found for this purchase order.')
        return redirect("budget_pos_index_url", budget.id)
        
    context = {
        'lot_number_list': lot_number_list,
        'style': style,
        'file_list':file_list,
        'purchase_order':purchase_order,
        'budget': budget
    }
           
    return render(request, 'merchant_app/budget/po/details.html', context)

@login_required
def budget_pos_update_view(request, pk, lot_id, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    budget_list=budget_models.BudgetPOS.objects.filter(purchase_order__id=pk, budget_name__budget_submit_status='Approved')
    if budget_list.exists():
        messages.error(request, 'Error: This Purchase order Budget Allredy Approved ')
        return redirect("budget_pos_index_url", budget.id)
    else:
        get_purchase = purchase_order_models.PurchaseOrders.objects.get(id = pk)
        lot =lot_number_models.LotNumbers.objects.get(id = lot_id)
        purchase_form = purchase_order_forms.PurchaseOrderForm(instance=get_purchase)
        lotform = purchase_order_forms.LotNumberForm(instance=lot)
        po_files = purchase_order_models.PurchaseOrderFiles.objects.filter(po__id=pk)
        
        if request.user.is_superuser == True:
            purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved')
        
        elif request.user.marchant_user_type == 'merchant_mother_admin':
            purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', mother_organization__id = request.user.mother_organization.id)
        
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', sister_organization__id = request.user.sister_organization.id)
        
        else:
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
            purchase_form.fields['style'].queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', team__id__in=list(teams))
        
        if request.method == 'POST':
            purchase_form = purchase_order_forms.PurchaseOrderForm(request.POST, request.FILES, instance=get_purchase)
            lotform = purchase_order_forms.LotNumberForm(request.POST, instance=lot)
            style_id = request.POST.get('style')
            style = style_models.Styles.objects.get(id=style_id)
            
            if purchase_form.is_valid() and lotform.is_valid():
                try:
                    with transaction.atomic():
                        confirm_unit_price = purchase_form.cleaned_data.get('confirm_unit_price')
                        quantity = lotform.cleaned_data.get('quantity')

                        purchase_form = purchase_form.save(commit=False)
                        lotform = lotform.save(commit=False)

                        purchase_form.create_by_user = request.user
                        purchase_form.mother_organization = style.mother_organization
                        purchase_form.sister_organization = style.sister_organization
                        purchase_form.branch = style.branch
                        purchase_form.save()

                        lotform.value = confirm_unit_price * quantity
                        lotform.save()

                        messages.success(request, 'Purchase Order Updated')
                        return redirect("budget_pos_index_url", budget.id)
                    
                except Exception as e:
                    messages.error(request, f'Error during update: {str(e)}')
                    messages.error(request, "Information is not updated.")
            else:
                print("Errors", purchase_form.errors, lotform.errors)
                messages.error(request, "Invalid form")

        context = {
            'purchase_form': purchase_form,
            'lotform': lotform,
            'get_purchase':get_purchase,
            'po_files':po_files,
            'purchase_order':get_purchase,
            'lot':lot,
            'budget': budget
        }
        return render(request, 'merchant_app/budget/po/update.html', context)
    
@login_required
def budget_pos_delete_view(request, pk, lot_id, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    try:
        if not budget_models.BudgetPOS.objects.filter(purchase_order__id=pk).exists():
    
            lot_number = lot_number_models.LotNumbers.objects.get(id = lot_id)
            lot_number.delete()
            if not lot_number_models.LotNumbers.objects.filter(purchase_number__id = pk):
                purchase_order_models.PurchaseOrders.objects.get(id=id).delete()
        
            messages.success(request, 'Purchase order is deleted')
            return redirect("budget_pos_index_url", budget.id)
            
        else:
            messages.warning(request, 'This lot is added in budget.Can not be Deleted.')
            return redirect("budget_pos_index_url", budget.id)
        
    except Exception as e:
        messages.warning(request, 'Warning: Purchase order is not Deleted.')
        return redirect("budget_pos_index_url", budget.id)

@login_required
def budget_pos_add_file_view(request, lot_id, pk, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    po_obj = purchase_order_models.PurchaseOrders.objects.get(id=pk)
    if request.method == 'POST':
        po_document_form = purchase_order_forms.PurchaseOrderFileForm(request.POST, request.FILES)
        if po_document_form.is_valid():
            files = request.FILES.getlist('po_documents')
            for file in files:
                purchase_order_models.PurchaseOrderFiles.objects.create(po=po_obj, file=file)

        messages.success(request,"Success: File added to the purchase order.")
        return redirect('budget_pos_update_url',  pk, lot_id, budget_id)
    else:
        po_document_form = purchase_order_forms.PurchaseOrderFileForm()
    context={
        'form': po_document_form,
        'budget': budget 
    }
    return render(request, 'merchant_app/budget/po/add_file.html', context)

@login_required
def budget_pos_delete_file_view(request, file_id, lot_id, pk, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    try:
        get_obj = purchase_order_models.PurchaseOrderFiles.objects.get(id=file_id)
        get_obj.delete()
        messages.success(request,"Success: File is deleted from the purchase order.")
        return redirect('budget_pos_update_url',  pk, lot_id, budget_id)
    except:
        messages.error(request,"Delete is not possible")
        return redirect('budget_pos_update_url',  pk, lot_id, budget_id)
    
@login_required
def budget_pos_lot_create_view(request, pk, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)
    purchase_order_obj = purchase_order_models.PurchaseOrders.objects.get(id=pk)
    form = purchase_order_forms.LotNumberForm()

    if not budget_models.BudgetPOS.objects.filter(purchase_order__id = pk).exists():
        if request.method == 'POST':
            form = purchase_order_forms.LotNumberForm(request.POST)
            if form.is_valid():
                fri_date = form.cleaned_data['fri_date']
                shipment_date = form.cleaned_data['shipment_date']
                quantity = form.cleaned_data['quantity']
                po_receive_date = purchase_order_obj.po_receive_date

                if po_receive_date > fri_date:
                    messages.error(request, 'Error: Please Entry Po Receive Date Less Then Fri Date')
                    return redirect('merchant_purchase_order_create')
                elif fri_date>shipment_date:
                    messages.error(request, 'Error: Please Entry Fri Datee less Then Shipment Date')
                    return redirect('merchant_purchase_order_create')
                
                form = form.save(commit=False)
                form.purchase_number = purchase_order_obj
                form.create_by_user = request.user
                form.mother_organization = purchase_order_obj.style.mother_organization
                form.sister_organization = purchase_order_obj.style.sister_organization
                form.branch = purchase_order_obj.style.branch
                form.value = purchase_order_obj.confirm_unit_price * quantity
                form.save()

                messages.success(request, 'Lot id created successfully!!!')
                return redirect('budget_pos_index_url', budget_id)
    else:
        messages.error(request, 'This PO is already budgeted.No Lot can be added.')
        return redirect('budget_pos_index_url', budget_id)

    context={
        'form':form,
        'budget': budget
    }
    return render(request, 'merchant_app/budget/po/lot_create.html', context)

@login_required
def budget_pos_lot_division_view(request, pk):
    budget = budget_models.BudgetNames.objects.get(id=pk)
    form = budget_forms.budgetPosLotDivisionForm()
    LotDivisionSizeScaleFormSet = purchase_order_forms.LotDivisionSizeScaleFormSet
    formset = LotDivisionSizeScaleFormSet(queryset=size_scale_models.SizeScales.objects.none())
    form.fields['purchase_number'].queryset = purchase_order_models.PurchaseOrders.objects.none()
    form.fields['lot_no'].queryset = lot_number_models.LotNumbers.objects.none()
    form.fields['new_po'].queryset = purchase_order_models.PurchaseOrders.objects.none()

    budget_names_obj = budget_models.BudgetNames.objects.filter(id=budget.id).values_list('id', flat=True)
    obj_budget_list = budget_models.Budgets.objects.filter(budget_name__id__in=list(budget_names_obj)).values_list('style',flat=True)
    
    if request.user.is_superuser or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(obj_budget_list))
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        form.fields['style'].queryset =style_models.Styles.objects.filter(id__in=list(obj_budget_list), team__id__in=list(teams))
    
    if request.method == "POST":
        lot_no_id = request.POST.get("lot_no")
        style_id = request.POST.get("style")
        purchase_number = request.POST.get("purchase_number")
        size_scale_queryset = size_scale_models.SizeScales.objects.filter(lot_number=lot_no_id)
        form = budget_forms.budgetPosLotDivisionForm(request.POST)
        formset = LotDivisionSizeScaleFormSet(request.POST, queryset=size_scale_queryset)

        budget_id = budget_models.Budgets.objects.filter(style__id=style_id).values_list('budget_name', flat=True)
        pos_id = budget_models.BudgetPOS.objects.filter(budget_name__id__in=list(budget_id)).values_list('purchase_order', flat=True)
        lot_id = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(pos_id)).values_list('purchase_number', flat=True)
        
        if request.user.is_superuser or request.user.marchant_user_type == 'merchant_mother_admin' or request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['purchase_number'].queryset = purchase_order_models.PurchaseOrders.objects.filter(id__in=list(lot_id), style=style_id)
            form.fields['lot_no'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number__id=purchase_number)
            form.fields['new_po'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style=style_id).exclude(id__in=list(lot_id))
            form.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(obj_budget_list))
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
            form.fields['style'].queryset =style_models.Styles.objects.filter(id__in=list(obj_budget_list), team__id__in=list(teams))
            form.fields['purchase_number'].queryset = purchase_order_models.PurchaseOrders.objects.filter(id__in=list(lot_id), style=style_id)
            form.fields['lot_no'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number__id=purchase_number)
            form.fields['new_po'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style=style_id).exclude(id__in=list(lot_id))

        if form.is_valid() and formset.is_valid():
            lot_no = form.cleaned_data.get('lot_no')
            new_po = form.cleaned_data.get('new_po')
            purchase_number = form.cleaned_data.get('purchase_number')
            new_quantity = form.cleaned_data.get('quantity')
            new_lot_no = form.cleaned_data.get('lot_number')
            new_fri_date = form.cleaned_data.get('fri_date')
            new_shipment_date = form.cleaned_data.get('shipment_date')
            style_id = request.POST.get('style')
            style = style_models.Styles.objects.get(id=style_id)
            po_obj = purchase_number
            try:
                with transaction.atomic():
                    total_new_qty = sum(
                        f.cleaned_data.get('new_quantity') or 0
                        for f in formset if f.cleaned_data
                    )

                    validation_errors = False
                    has_valid_size_scale = False

                    if new_quantity >= lot_no.quantity:
                        messages.error(request, "New quantity must be less than existing lot quantity.")
                        validation_errors = True
                    
                    for temp in formset:
                        if not temp.cleaned_data:
                            continue

                        size_scale_obj = temp.instance
                        new_qty = temp.cleaned_data.get('new_quantity') or 0
                        has_valid_size_scale = True

                        if new_qty > size_scale_obj.balance:
                            messages.error(request, "In size-scale, new quantity must be less than or equal to the balance.")
                            validation_errors = True
                    
                    if has_valid_size_scale and total_new_qty != new_quantity:
                        messages.error(request, f"Total new size-scale quantity ({total_new_qty}) must be equal to the new inserted quantity ({new_quantity}).")
                        validation_errors = True

                    if not validation_errors:
                        lot_no.quantity -= new_quantity
                        
                        new_lot = form.save(commit=False)
                        if new_po is not None:
                            new_lot.purchase_number = new_po
                            new_lot.value = new_quantity * new_po.confirm_unit_price
                        else:
                            new_lot.purchase_number = po_obj
                            new_lot.value = new_quantity * po_obj.confirm_unit_price
                        new_lot.lot_number = new_lot_no
                        new_lot.fri_date = new_fri_date
                        new_lot.shipment_date = new_shipment_date
                        new_lot.quantity = new_quantity
                        lot_no.value -= new_lot.value
                        lot_no.save()
                        new_lot.save()

                        # budget_obj = budget_models.Budgets.objects.filter(style=style, budget_name=budget).first()
                        # if not budget_obj:
                        #     messages.error(request, "No budget found for the selected style.")
                        #     return redirect("budget_pos_lot_division_url", budget.id)
                        # budget_models.BudgetPOS.objects.create(
                        #     budget_name = budget,
                        #     purchase_order = po_obj,
                        #     budget = budget_obj
                        # )
                        # print("ok")

                        for temp in formset:
                            if not temp.cleaned_data:
                                continue
                            
                            new_qty = temp.cleaned_data.get('new_quantity')
                            if new_qty is None:
                                continue

                            size_scale_obj = temp.instance                  
                            original_qty = size_scale_obj.quantity
                            updated_quantity = original_qty - new_qty

                            if export_request_models.ExportSizewiseQuantity.objects.filter(size_scales=size_scale_obj).exists():
                                if new_qty <= size_scale_obj.balance:
                                    size_scale_obj.quantity = updated_quantity
                                    size_scale_obj.save()

                                    size_scale_models.SizeScales.objects.create(
                                        style_number=size_scale_obj.style_number,
                                        purchase_order_number=size_scale_obj.purchase_order_number,
                                        lot_number=new_lot,
                                        color=size_scale_obj.color,
                                        size=size_scale_obj.size,
                                        quantity=new_qty,
                                        unit_price=size_scale_obj.unit_price,
                                        inseam=size_scale_obj.inseam
                                    )
                            else:
                                if updated_quantity <= 0:
                                    size_scale_obj.delete()
                                else:
                                    size_scale_obj.quantity = updated_quantity
                                    size_scale_obj.save()

                                size_scale_models.SizeScales.objects.create(
                                    style_number=size_scale_obj.style_number,
                                    purchase_order_number=size_scale_obj.purchase_order_number,
                                    lot_number=new_lot,
                                    color=size_scale_obj.color,
                                    size=size_scale_obj.size,
                                    quantity=new_qty,
                                    unit_price=size_scale_obj.unit_price,
                                    inseam=size_scale_obj.inseam
                                )

                        messages.success(request, "Lot and Size Scales segregated successfully!")
                        return redirect("budget_pos_index_url", budget.id)
                    else:
                        messages.warning(request, "Please fix the above errors before saving.")

            except Exception as e:
                messages.error(request, f"error: {str(e)}")
                messages.error(request, "Lot Segregation Failed")

    context = {
        'budget': budget,
        'form': form
    }
    return render(request, 'merchant_app/budget/po/lot_division.html', context)


def budget_pos_search_views(request, pk):
    budget = budget_models.BudgetNames.objects.get(id=pk)
    style_ids = budget_models.Budgets.objects.filter(budget_name=budget).values_list("style", flat=True)
    po_obj = purchase_order_models.PurchaseOrders.objects.filter(style__id__in=list(style_ids)).values_list('id', flat=True)

    search_input = request.GET.get('search_input')
    if request.user.is_superuser == True:
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input, purchase_number__id__in=list(po_obj)) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input, purchase_number__id__in=list(po_obj)) | lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input, purchase_number__id__in=list(po_obj))
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input, purchase_number__id__in=list(po_obj)) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input, purchase_number__id__in=list(po_obj)) | lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input, purchase_number__id__in=list(po_obj))
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input, purchase_number__id__in=list(po_obj)) | lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input, purchase_number__id__in=list(po_obj))
    
    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        lot_number_list = lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input, purchase_number__style__team__id__in = list(teams), purchase_number__id__in=list(po_obj)) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input, purchase_number__style__team__id__in = list(teams), purchase_number__id__in=list(po_obj)) | lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input, purchase_number__style__team__id__in = list(teams), purchase_number__id__in=list(po_obj))

    context = {
        'lot_number_list' : lot_number_list,
        'budget': budget
    }

    return render(request, 'merchant_app/budget/po/search.html', context)


