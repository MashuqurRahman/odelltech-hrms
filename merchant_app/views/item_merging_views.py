from merchant_app.models import budget_models, accessory_models, style_models, accessory_unit_models, merchant_team_models, fabric_models, wash_models, embroidery_models, cm_models, print_models, material_test_models,commercial_and_other_models,merchant_team_user_models
import re
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect, render
from merchant_app.forms import budget_forms
from django.core.exceptions import ValidationError
from merchant_app.forms import accessory_forms
@login_required

def merging_budget_materials_index(request, budget_id):
    form=accessory_forms.MergeAccessoryFilter()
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
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    budget_accessories =accessory_models.AccessoryBudgets.objects.filter(consolidated_budget_accessories__isnull = True).order_by('item')
    accessories_id_list=budget_accessories.filter(budget_name = budget).distinct().values_list('item',flat=True)
    form.fields['type'].queryset=accessory_models.Accesories.objects.filter(id__in=list(accessories_id_list))
    base_merged_accessories = accessory_models.ConsolidatedBaseAccessories.objects.filter(base_accessory__budget_name__id = budget_id)
    accssory_unit_type_id = accessory_models.AccessoryBudgets.objects.filter(consolidated_budget_accessories__isnull = True, budget_name = budget).values_list('item__unit_type__id', flat=True)
    accssory_unit_type_id = list(set(accssory_unit_type_id))
    accssory_unit_type_id.sort()
    budget_accessories_information_list = []

    # for items in unique_style_list:
    #     temp_information_list1 = []
    #     style = style_models.Styles.objects.get(id = items)
    #     temp_information_list1.append(style)
    #     temp_information_list2 = []

    #     for item1 in accssory_unit_type_id:
    #         temp_information_list3 = []
    #         material_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = item1)
    #         budget_accessories_objects =accessory_models.AccessoryBudgets.objects.filter(consolidated_budget_accessories__isnull = True, accessory__style__id = items, item__unit_type__id = item1, budget_name = budget)
    #         temp_information_list3.append(material_type)
    #         temp_information_list3.append(budget_accessories_objects)
    #         temp_information_list2.append(temp_information_list3)

    #     temp_information_list1.append(temp_information_list2)
    #     budget_accessories_information_list.append(temp_information_list1)
    if request.method == 'POST':
        if "type_filter" in request.POST:
            form=accessory_forms.MergeAccessoryFilter(request.POST)
            form.fields['type'].queryset=accessory_models.Accesories.objects.filter(id__in=list(accessories_id_list))
            if form.is_valid():
                accessories=form.cleaned_data['type']
                unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
                unique_style_list = list(set(unique_style_list))
                accssory_unit_type_id = accessory_models.AccessoryBudgets.objects.filter(item=accessories, budget_name = budget).values_list('item__unit_type__id', flat=True)
                accssory_unit_type_id = list(set(accssory_unit_type_id))
                accssory_unit_type_id.sort()
                budget_accessories_information_list = []

                for items in unique_style_list:
                    temp_information_list1 = []
                    style = style_models.Styles.objects.get(id = items)
                    temp_information_list1.append(style)
                    temp_information_list2 = []

                    for item1 in accssory_unit_type_id:
                        temp_information_list3 = []
                        material_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = item1)
                        budget_accessories_objects =accessory_models.AccessoryBudgets.objects.filter(consolidated_budget_accessories__isnull = True, accessory__style__id = items, item__unit_type__id = item1, budget_name = budget)
                        temp_information_list3.append(material_type)
                        temp_information_list3.append(budget_accessories_objects)
                        temp_information_list2.append(temp_information_list3)

                    temp_information_list1.append(temp_information_list2)
                    budget_accessories_information_list.append(temp_information_list1)
                if accessories is None:
                    budget_accessories_information_list=[]
                context = {
                    'form':form,
                    'budget' : budget,
                    'budget_style' : budget_style,
                    'budget_accessories' : budget_accessories,
                    'base_merged_accessories' : base_merged_accessories,
                    'budget_accessories_information_list' : budget_accessories_information_list
                }

                return render(request, 'merchant_app/budget/merging_items/accessory/index.html', context)
        merged_accessory_id_list = request.POST.getlist('name1')
        temp_id_list=[]
        base_id = ''
        for item in merged_accessory_id_list:
            if 'merged' in item:
                ids = re.findall(r'\d+', item)
                result = list(map(int, ids))
                base_id = result[0]
            else:
                temp_id_list.append(int(re.findall(r'\d+', item)[0]) if item is not None else 0)
        if base_id:
            base_budget_id=accessory_models.ConsolidatedBaseAccessories.objects.get(id=base_id)
            temp_id_list.append(base_budget_id.base_accessory.id)
        accessory_list=accessory_models.AccessoryBudgets.objects.filter(id__in= list(temp_id_list)).distinct().values_list('item',flat=True)
        if len(list(accessory_list))>1:
            accessory_obj=accessory_models.Accesories.objects.filter(id__in=list(accessory_list))
            all_acc=[]
            for obj in accessory_obj:
                all_acc.append(obj)
            messages.error(request,"Can't Merge multiple Type of Accessory,{}".format(all_acc),)
            return redirect('merchant_budget_accessory_merging', budget_id)
        flag = 0

        for item in merged_accessory_id_list:

            if 'merged' in item:
                flag = 1
                break

        if flag == 1 and len(merged_accessory_id_list) > 1:
            new_filtered_id_list = []
            base_id = ''

            for item in merged_accessory_id_list:
                
                if 'merged' in item:
                    ids = re.findall(r'\d+', item)
                    result = list(map(int, ids))
                    base_id = result[0]

                else:
                    new_filtered_id_list.append(int(item))

            for item in new_filtered_id_list:
                accessory_models.ConsolidatedMergedAccessories.objects.create(consolidated_base_accessory_id = base_id, consolidated_accessories_id = item)

            messages.success(request, "Accessory is mergeddd!!!")
            return redirect('merchant_budget_accessory_merging', budget_id)
        
        elif flag == 0 and len(merged_accessory_id_list) > 1:
            merged_accessory_id_list = [eval(i) for i in merged_accessory_id_list]
            merged_accessory_id_list.sort()
            min_list_item = merged_accessory_id_list.pop(0)
            base_accessories = accessory_models.ConsolidatedBaseAccessories.objects.create(base_accessory_id = min_list_item)
            accessory_models.ConsolidatedMergedAccessories.objects.create(consolidated_base_accessory = base_accessories, consolidated_accessories_id = min_list_item)

            for item in merged_accessory_id_list:
                accessory_models.ConsolidatedMergedAccessories.objects.create(consolidated_base_accessory = base_accessories, consolidated_accessories_id = item)

            messages.success(request, "Accessory is merged!!!")
            return redirect('merchant_budget_accessory_merging', budget_id)
        
        else:
            messages.error(request, "Accessory is not merged!!!")
            return redirect('merchant_budget_accessory_merging', budget_id)        
    
    context = {
        'form':form,
        'budget' : budget,
        'budget_style' : budget_style,
        'budget_accessories' : budget_accessories,
        'base_merged_accessories' : base_merged_accessories,
        'budget_accessories_information_list' : budget_accessories_information_list
    }

    return render(request, 'merchant_app/budget/merging_items/accessory/index.html', context)

@login_required

def accessory_description_update_view(request,id):
    accessory_budget = accessory_models.AccessoryBudgets.objects.get(id = id)

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = accessory_budget.budget_name.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = accessory_budget.budget_name.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = accessory_budget.budget_name.id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = accessory_budget.budget_name.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = accessory_budget.budget_name.id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = accessory_budget.budget_name.id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = accessory_budget.budget_name.id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = accessory_budget.budget_name.id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    accessory_materials = accessory_models.AccesoriesMaterials.objects.get(id = accessory_budget.accessory.accessory.id)
    form = budget_forms.AccessoryMaterialDescriptionUpdateForm(instance=accessory_materials)

    if request.method == "POST":
        form = budget_forms.AccessoryMaterialDescriptionUpdateForm(request.POST, instance=accessory_materials)

        if form.is_valid():
            form.save()
            messages.success(request, "Accessory Material Description is Updated Successfully!!")
            return redirect('merchant_budget_accessory_merging', accessory_budget.budget_name.id)
        
    context = {
        'form' : form
    }

    return render(request, 'merchant_app/budget/merging_items/accessory/update.html', context)

@login_required

def unmerged_acessory_delete_view(request, id):
    accessory = accessory_models.AccessoryBudgets.objects.get(id = id)

    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = accessory.budget_name.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = accessory.budget_name.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = accessory.budget_name.id, team__mother_organization__id = request.user.mother_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = accessory.budget_name.id, mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = accessory.budget_name.id, team__sister_organization__id = request.user.sister_organization.id)
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = accessory.budget_name.id, sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = accessory.budget_name.id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = accessory.budget_name.id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    budget_id = accessory.budget_name.id
    accessory.delete()
    messages.success(request, "Accessory item is deleted!!")
    return redirect('merchant_budget_accessory_merging', budget_id)

@login_required

def merge_all_remaining_items_accessory(request, budget_id):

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

    unmerged_accessories = accessory_models.AccessoryBudgets.objects.filter(consolidated_budget_accessories__isnull = True, budget_name__id = budget_id)

    for item in unmerged_accessories:
        base = accessory_models.ConsolidatedBaseAccessories.objects.create(base_accessory = item)
        accessory_models.ConsolidatedMergedAccessories.objects.create(consolidated_base_accessory = base, consolidated_accessories = item)

    messages.success(request, "All unmerged accessories are merged!!!")
    return redirect('merchant_budget_accessory_merging', budget_id)

@login_required

def show_all_merged_accessories(request, budget_id):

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
        
    merged_accessories = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_accessories__budget_name__id = budget_id).order_by('-consolidated_base_accessory__base_accessory__item__id')

    context = {
        'merged_accessories' : merged_accessories
    }

    return render(request, 'merchant_app/budget/merging_items/accessory/show_merged_accessories.html', context)

@login_required

def base_acessory_delete_view(request, id):
    base = accessory_models.ConsolidatedBaseAccessories.objects.get(id = id)
    budget_id = base.base_accessory.budget_name.id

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
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    merged = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base)

    for item in merged:
        item.delete()

    base.delete()
    messages.success(request, "Base accessory is deleted!!")
    return redirect('merchant_budget_accessory_merging', budget_id)

@login_required

def merged_accessories_delete_view(request, id):
    accessory = accessory_models.ConsolidatedMergedAccessories.objects.get(id = id)
    budget_id = accessory.consolidated_accessories.budget_name.id
    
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
        base_accessory = accessory_models.ConsolidatedBaseAccessories.objects.get(base_accessory = accessory.consolidated_accessories)        

    except:
        base_accessory = None

    if base_accessory:

        try:
            min_merged_accessory = min(list(accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory = base_accessory).exclude(id__in = list(accessory_models.ConsolidatedMergedAccessories.objects.filter(id = id).values_list('id', flat=True))).values_list('consolidated_accessories', flat=True)))

        except:
            accessory.delete()
            messages.success(request, "Merged Accessory item is deleted!!")
            return redirect('merchant_budget_show_all_merged_accessories', budget_id)

        base_accessory.base_accessory = accessory_models.AccessoryBudgets.objects.get(id = min_merged_accessory)
        base_accessory.save()
        accessory.delete()

    else:
        accessory.delete()

    messages.success(request, "Merged Accessory item is deleted!!")
    return redirect('merchant_budget_show_all_merged_accessories', budget_id)

@login_required

def merging_budget_fabrics_materials_index(request, budget_id):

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
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    budget_fabrics =fabric_models.FabricBudgets.objects.filter(consolidated_budget_fabrics__isnull = True)
    base_merged_fabrics = fabric_models.ConsolidatedBaseFabrics.objects.filter(base_fabric__budget_name__id = budget_id)
    budget_fabrics_list = []

    for item in unique_style_list:
        temp_list = []
        style = style_models.Styles.objects.get(id = item)
        temp_list.append(style)
        budget_fabrics =fabric_models.FabricBudgets.objects.filter(consolidated_budget_fabrics__isnull = True, fabric__style__id = item,budget_name__id=budget_id)
        temp_list.append(budget_fabrics)
        budget_fabrics_list.append(temp_list)

    if request.method == 'POST':
        merged_fabric_id_list = request.POST.getlist('name1')
        flag = 0

        for item in merged_fabric_id_list:

            if 'merged' in item:
                flag = 1
                break

        if flag == 1 and len(merged_fabric_id_list) > 1:
            new_filtered_id_list = []
            base_id = ''

            for item in merged_fabric_id_list:
                
                if 'merged' in item:
                    ids = re.findall(r'\d+', item)
                    result = list(map(int, ids))
                    base_id = result[0]

                else:
                    new_filtered_id_list.append(int(item))

            for item in new_filtered_id_list:
                fabric_models.ConsolidatedMergedFabrics.objects.create(consolidated_base_fabric_id = base_id, consolidated_fabric_id = item)

            messages.success(request, "Fabric is merged!!!")
            return redirect('merchant_budget_fabric_merging', budget_id)
        
        elif flag == 0 and len(merged_fabric_id_list) > 1:
            merged_fabric_id_list = [eval(i) for i in merged_fabric_id_list]
            merged_fabric_id_list.sort()
            min_list_item = merged_fabric_id_list.pop(0)
            base_fabric = fabric_models.ConsolidatedBaseFabrics.objects.create(base_fabric_id = min_list_item)
            fabric_models.ConsolidatedMergedFabrics.objects.create(consolidated_base_fabric = base_fabric, consolidated_fabric_id = min_list_item)

            for item in merged_fabric_id_list:
                fabric_models.ConsolidatedMergedFabrics.objects.create(consolidated_base_fabric = base_fabric, consolidated_fabric_id = item)

            messages.success(request, "Fabric is merged!!!")
            return redirect('merchant_budget_fabric_merging', budget_id)
        
        else:
            messages.error(request, "Fabric is not merged!!!")
            return redirect('merchant_budget_fabric_merging', budget_id)  
    print("Budget Fabrics", budget_fabrics_list)      
    
    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'budget_fabrics' : budget_fabrics,
        'budget_fabrics_list' : budget_fabrics_list,
        'base_merged_fabrics' : base_merged_fabrics
    }

    return render(request, 'merchant_app/budget/merging_items/fabrics/index.html', context)

@login_required

def merge_all_remaining_items_fabrics(request, budget_id):
    budget = budget_models.BudgetNames.objects.get(id = budget_id)
    if budget.budget_submit_status!='not_submit':
        return render(request, 'permission_app/permission_denied/merchant_index.html')


    else:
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
            
        unmerged_fabrics = fabric_models.FabricBudgets.objects.filter(consolidated_budget_fabrics__isnull = True, budget_name__id = budget_id)

        for item in unmerged_fabrics:
            base = fabric_models.ConsolidatedBaseFabrics.objects.create(base_fabric = item)
            fabric_models.ConsolidatedMergedFabrics.objects.create(consolidated_base_fabric = base, consolidated_fabric = item)

        messages.success(request, "All unmerged fabrics are merged!!!")
        return redirect('merchant_budget_fabric_merging', budget_id)

@login_required

def base_fabric_delete_view(request, id):
    base = fabric_models.ConsolidatedBaseFabrics.objects.get(id = id)
    budget_id = base.base_fabric.budget_name.id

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
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))
            budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, budget_name__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    try:
        
        merged = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric=base)

        for item in merged:
            item.delete()

        base.delete()
        messages.success(request, "Base fabric is deleted!!")
    except Exception as e:
        messages.error(request, "This fabric is already budgeted.To delete at first delete from consolidated budget.")


    return redirect('merchant_budget_fabric_merging', budget_id)

@login_required

def show_all_merged_fabrics(request, budget_id):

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
        
    merged_fabrics = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_fabric__budget_name__id = budget_id).order_by('-consolidated_base_fabric__base_fabric__item__id')

    context = {
        'merged_fabrics' : merged_fabrics
    }

    return render(request, 'merchant_app/budget/merging_items/fabrics/all_merged_fabric.html', context)

@login_required

def merged_fabrics_delete_view(request, id):
    fabric = fabric_models.ConsolidatedMergedFabrics.objects.get(id = id)
    budget_id = fabric.consolidated_fabric.budget_name.id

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
        
    fabric.delete()
    messages.success(request, "Merged Fabric item is deleted!!")
    return redirect('merchant_budget_show_all_merged_fabrics', budget_id)

@login_required

def merging_budget_wash_materials_index(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    cost_wash =wash_models.WashingCosts.objects.filter(consolidated_cost_wash__isnull = True)
    base_merged_wash = wash_models.ConsolidatedBaseWashes.objects.filter(base_wash__style__id__in = unique_style_list, budget__id=budget_id)
    cost_wash_list = []

    for item in unique_style_list:
        temp_list = []
        style = style_models.Styles.objects.get(id = item)
        temp_list.append(style)
        wash_in_budget = wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash__budget__id=budget_id).values('consolidated_wash')
        washing_cost =wash_models.WashingCosts.objects.filter( style__id = item).exclude(id__in=wash_in_budget)
        temp_list.append(washing_cost)
        cost_wash_list.append(temp_list)
   
    if request.method == 'POST':
        merged_wash_id_list = request.POST.getlist('name1')
        flag = 0
        print("REQUEST POST",request.POST)

        for item in merged_wash_id_list:

            if 'merged' in item:
                flag = 1
                break

        if flag == 1 and len(merged_wash_id_list) > 1:
            new_filtered_id_list = []
            base_id = ''

            for item in merged_wash_id_list:
                
                if 'merged' in item:
                    ids = re.findall(r'\d+', item)
                    result = list(map(int, ids))
                    base_id = result[0]

                else:
                    new_filtered_id_list.append(int(item))

            for item in new_filtered_id_list:
                wash_models.ConsolidatedMergedWashes.objects.create(consolidated_base_wash_id = base_id, consolidated_wash_id = item)

            messages.success(request, "Wash is merged!!!")
            return redirect('merchant_budget_wash_merging', budget_id)
        
        elif flag == 0 and len(merged_wash_id_list) > 1:
            merged_wash_id_list = [eval(i) for i in merged_wash_id_list]
            merged_wash_id_list.sort()
            min_list_item = merged_wash_id_list.pop(0)
            base_wash = wash_models.ConsolidatedBaseWashes.objects.create(base_wash_id = min_list_item,budget_id= budget_id)
            wash_models.ConsolidatedMergedWashes.objects.create(consolidated_base_wash = base_wash, consolidated_wash_id = min_list_item)

            for item in merged_wash_id_list:
                wash_models.ConsolidatedMergedWashes.objects.create(consolidated_base_wash = base_wash, consolidated_wash_id = item)

            messages.success(request, "Fabric is merged!!!")
            return redirect('merchant_budget_wash_merging', budget_id)
        
        else:
            messages.error(request, "Fabric is not merged!!!")
            return redirect('merchant_budget_wash_merging', budget_id)        
    
    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'cost_wash' : cost_wash,
        'cost_wash_list' : cost_wash_list,
        'base_merged_wash' : base_merged_wash
    }

    return render(request, 'merchant_app/budget/merging_items/wash/index.html', context)

@login_required

def merge_all_remaining_items_wash(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    wash_in_budget = wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash__budget__id=budget_id).values('consolidated_wash')

    unmerged_wash = wash_models.WashingCosts.objects.filter(style__id__in = unique_style_list).exclude(id__in=wash_in_budget)

    for item in unmerged_wash:
        base = wash_models.ConsolidatedBaseWashes.objects.create(base_wash = item, budget_id = budget_id)
        wash_models.ConsolidatedMergedWashes.objects.create(consolidated_base_wash = base, consolidated_wash = item)

    messages.success(request, "All unmerged wash are merged!!!")
    return redirect('merchant_budget_wash_merging', budget_id)

@login_required

def base_wash_delete_view(request, id, budget_id):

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
        
    base = wash_models.ConsolidatedBaseWashes.objects.get(id = id)
    merged = wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash=base)

    for item in merged:
        item.delete()

    base.delete()
    messages.success(request, "Base wash is deleted!!")
    return redirect('merchant_budget_wash_merging', budget_id)

@login_required

def show_all_merged_washes(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    merged_washes = wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_wash__style__id__in = unique_style_list,consolidated_base_wash__budget__id=budget_id).order_by('-consolidated_base_wash__base_wash__washing__id')

    context = {
        'merged_washes' : merged_washes,
        'budget_id' : budget_id
    }

    return render(request, 'merchant_app/budget/merging_items/wash/all_merged_wash.html', context)

@login_required

def merged_washes_delete_view(request, id, budget_id):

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
        
    wash = wash_models.ConsolidatedMergedWashes.objects.get(id = id)
    if wash_models.ConsolidatedBaseWashes.objects.filter(base_wash=wash.consolidated_wash,budget__id=budget_id).exists(): #when deleting the base wash replace with minimum id
        print("Condition True")
        try:
            min_merged_wash=wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash__budget__id = budget_id).order_by('id')[1]
            base_wash = wash_models.ConsolidatedBaseWashes.objects.get(id=wash.consolidated_base_wash.id)
            
            base_wash.base_wash = min_merged_wash.consolidated_wash
        
            base_wash.save()
        except:
            pass
        

    wash.delete()
    if wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash__budget__id=budget_id).exists(): #deleteing the base object because there is no id in the base
        pass
    else:
        base_object = wash_models.ConsolidatedBaseWashes.objects.get(budget__id=budget_id)
        base_object.delete()

    messages.success(request, "Merged Wash item is deleted!!")
    return redirect('merchant_budget_show_all_merged_wash', budget_id)

@login_required

def merging_budget_embroidery_materials_index(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    cost_embroidery =embroidery_models.EmbroideryCosts.objects.filter(consolidated_cost_embroidery__isnull = True)
    base_merged_embroidery = embroidery_models.ConsolidatedBaseEmbroideries.objects.filter(base_embroidery__style__id__in = unique_style_list,budget__id=budget_id)
    cost_embroidery_list = []

    for item in unique_style_list:
        temp_list = []
        style = style_models.Styles.objects.get(id = item)
        temp_list.append(style)

        embroidery_in_budget = embroidery_models.ConsolidatedMergedEmbroideries.objects.filter(consolidated_base_embroidery__budget__id=budget_id).values('consolidated_embroidery')
        embroidery_cost =embroidery_models.EmbroideryCosts.objects.filter(style__id = item).exclude(id__in=embroidery_in_budget)
        temp_list.append(embroidery_cost)
        cost_embroidery_list.append(temp_list)

    if request.method == 'POST':
        merged_embroidery_id_list = request.POST.getlist('name1')
        flag = 0

        for item in merged_embroidery_id_list:

            if 'merged' in item:
                flag = 1
                break

        if flag == 1 and len(merged_embroidery_id_list) > 1:
            new_filtered_id_list = []
            base_id = ''

            for item in merged_embroidery_id_list:
                
                if 'merged' in item:
                    ids = re.findall(r'\d+', item)
                    result = list(map(int, ids))
                    base_id = result[0]

                else:
                    new_filtered_id_list.append(int(item))

            for item in new_filtered_id_list:
                embroidery_models.ConsolidatedMergedEmbroideries.objects.create(consolidated_base_embroidery_id = base_id, consolidated_embroidery_id = item)

            messages.success(request, "Embroidery is merged!!!")
            return redirect('merchant_budget_embroidery_merging', budget_id)
        
        elif flag == 0 and len(merged_embroidery_id_list) > 1:
            merged_embroidery_id_list = [eval(i) for i in merged_embroidery_id_list]
            merged_embroidery_id_list.sort()
            min_list_item = merged_embroidery_id_list.pop(0)
            base_embroidery = embroidery_models.ConsolidatedBaseEmbroideries.objects.create(base_embroidery_id = min_list_item,budget_id=budget_id)
            embroidery_models.ConsolidatedMergedEmbroideries.objects.create(consolidated_base_embroidery = base_embroidery, consolidated_embroidery_id = min_list_item)

            for item in merged_embroidery_id_list:
                embroidery_models.ConsolidatedMergedEmbroideries.objects.create(consolidated_base_embroidery = base_embroidery, consolidated_embroidery_id = item)

            messages.success(request, "Embroidery is merged!!!")
            return redirect('merchant_budget_embroidery_merging', budget_id)
        
        else:
            messages.error(request, "Embroidery is not merged!!!")
            return redirect('merchant_budget_embroidery_merging', budget_id)        
    
    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'cost_embroidery' : cost_embroidery,
        'cost_embroidery_list' : cost_embroidery_list,
        'base_merged_embroidery' : base_merged_embroidery
    }

    return render(request, 'merchant_app/budget/merging_items/embroidery/index.html', context)

@login_required

def merge_all_remaining_items_embroidery(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    embroidery_in_budget = embroidery_models.ConsolidatedMergedEmbroideries.objects.filter(consolidated_base_embroidery__budget__id=budget_id).values('consolidated_embroidery')
    unmerged_embroidery =embroidery_models.EmbroideryCosts.objects.filter(style__id__in = unique_style_list).exclude(id__in=embroidery_in_budget)


    for item in unmerged_embroidery:
        base = embroidery_models.ConsolidatedBaseEmbroideries.objects.create(base_embroidery = item,budget_id=budget_id)
        embroidery_models.ConsolidatedMergedEmbroideries.objects.create(consolidated_base_embroidery = base, consolidated_embroidery = item)

    messages.success(request, "All unmerged embroideries are merged!!!")
    return redirect('merchant_budget_embroidery_merging', budget_id)

@login_required

def base_embroidery_delete_view(request, id, budget_id):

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
        
    base = embroidery_models.ConsolidatedBaseEmbroideries.objects.get(id = id)
    merged = embroidery_models.ConsolidatedMergedEmbroideries.objects.filter(consolidated_base_embroidery=base)
    # budget_embroidery=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery =base).delete()
    try:
        for item in merged:
            item.delete()
    except ValidationError as e:
        # Display the validation error as a user-friendly message
        messages.error(request, e.message)
        return redirect('merchant_budget_embroidery_merging', budget_id)
    except Exception as e:
        # Handle other unexpected errors
        messages.error(request, "An unexpected error occurred. Please try again.")
        return redirect('merchant_budget_embroidery_merging', budget_id)
    base.delete()
    messages.success(request, "Base embroidery is deleted!!")
    return redirect('merchant_budget_embroidery_merging', budget_id)

@login_required

def show_all_merged_embroidery(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    merged_embroidery = embroidery_models.ConsolidatedMergedEmbroideries.objects.filter(consolidated_embroidery__style__id__in = unique_style_list,consolidated_base_embroidery__budget=budget_id).order_by('-consolidated_base_embroidery__base_embroidery__embroidery__id')

    context = {
        'merged_embroidery' : merged_embroidery,
        'budget_id' : budget_id
    }

    return render(request, 'merchant_app/budget/merging_items/embroidery/all_merged_embroidery.html', context)

@login_required

def merged_embroidery_delete_view(request, id, budget_id):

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
        
    embroidery = embroidery_models.ConsolidatedMergedEmbroideries.objects.get(id = id)
    embroidery.delete()
    messages.success(request, "Merged Embroidery item is deleted!!")
    return redirect('merchant_budget_show_all_merged_embroidery', budget_id)

@login_required

def merging_budget_cm_materials_index(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    cost_cm =cm_models.CMCosts.objects.filter(consolidated_cost_cm__isnull = True)
    base_merged_cm = cm_models.ConsolidatedBaseCMs.objects.filter(base_cm__style__id__in = unique_style_list,budget__id=budget_id)
    cost_cm_list = []

    for item in unique_style_list:
        temp_list = []
        style = style_models.Styles.objects.get(id = item)
        temp_list.append(style)
        cm_in_budget = cm_models.ConsolidatedMergedCMs.objects.filter(consolidated_base_cm__budget__id=budget_id).values('consolidated_cm')
        cm_cost =cm_models.CMCosts.objects.filter(style__id = item).exclude(id__in=cm_in_budget)
        temp_list.append(cm_cost)
        cost_cm_list.append(temp_list)

    if request.method == 'POST':
        merged_cm_id_list = request.POST.getlist('name1')
        flag = 0

        for item in merged_cm_id_list:

            if 'merged' in item:
                flag = 1
                break

        if flag == 1 and len(merged_cm_id_list) > 1:
            new_filtered_id_list = []
            base_id = ''

            for item in merged_cm_id_list:
                
                if 'merged' in item:
                    ids = re.findall(r'\d+', item)
                    result = list(map(int, ids))
                    base_id = result[0]

                else:
                    new_filtered_id_list.append(int(item))

            for item in new_filtered_id_list:
                cm_models.ConsolidatedMergedCMs.objects.create(consolidated_base_cm_id = base_id, consolidated_cm_id = item)

            messages.success(request, "CM is merged!!!")
            return redirect('merchant_budget_cm_merging', budget_id)
        
        elif flag == 0 and len(merged_cm_id_list) > 1:
            merged_cm_id_list = [eval(i) for i in merged_cm_id_list]
            merged_cm_id_list.sort()
            min_list_item = merged_cm_id_list.pop(0)
            base_cm = cm_models.ConsolidatedBaseCMs.objects.create(base_cm_id = min_list_item, budget_id=budget_id)
            cm_models.ConsolidatedMergedCMs.objects.create(consolidated_base_cm = base_cm, consolidated_cm_id = min_list_item)

            for item in merged_cm_id_list:
                cm_models.ConsolidatedMergedCMs.objects.create(consolidated_base_cm = base_cm, consolidated_cm_id = item)

            messages.success(request, "CM is merged!!!")
            return redirect('merchant_budget_cm_merging', budget_id)
        
        else:
            messages.error(request, "CM is not merged!!!")
            return redirect('merchant_budget_cm_merging', budget_id)        
    
    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'cost_cm' : cost_cm,
        'cost_cm_list' : cost_cm_list,
        'base_merged_cm' : base_merged_cm
    }

    return render(request, 'merchant_app/budget/merging_items/cm/index.html', context)

@login_required

def merge_all_remaining_items_cm(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    cm_in_budget = cm_models.ConsolidatedMergedCMs.objects.filter(consolidated_base_cm__budget__id=budget_id).values('consolidated_cm')
    unmerged_cm  =cm_models.CMCosts.objects.filter(style__id__in = unique_style_list).exclude(id__in=cm_in_budget)
    # cm_models.CMCosts.objects.filter(consolidated_cost_cm__isnull = True, )

    for item in unmerged_cm:
        base = cm_models.ConsolidatedBaseCMs.objects.create(base_cm = item, budget_id=budget_id)
        cm_models.ConsolidatedMergedCMs.objects.create(consolidated_base_cm = base, consolidated_cm = item)

    messages.success(request, "All unmerged CMs are merged!!!")
    return redirect('merchant_budget_cm_merging', budget_id)

@login_required

def base_cm_delete_view(request, id, budget_id):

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
        
    base = cm_models.ConsolidatedBaseCMs.objects.get(id = id)
    merged = cm_models.ConsolidatedMergedCMs.objects.filter(consolidated_base_cm=base)
    # budget_cm=cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm=base).delete()
    try:
        for item in merged:
            item.delete()
    except ValidationError as e:
        # Display the validation error as a user-friendly message
        messages.error(request, e.message)
        return redirect('merchant_budget_cm_merging', budget_id)
    except Exception as e:
        # Handle other unexpected errors
        messages.error(request, "An unexpected error occurred. Please try again.")
        return redirect('merchant_budget_cm_merging', budget_id)
    base.delete()
    messages.success(request, "Base CM is deleted!!")
    return redirect('merchant_budget_cm_merging', budget_id)

@login_required

def show_all_merged_cm(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    merged_cm = cm_models.ConsolidatedMergedCMs.objects.filter(consolidated_cm__style__id__in = unique_style_list,consolidated_base_cm__budget__id=budget_id).order_by('-consolidated_base_cm__base_cm__id')

    context = {
        'merged_cm' : merged_cm,
        'budget_id' : budget_id
    }

    return render(request, 'merchant_app/budget/merging_items/cm/merged_cm.html', context)

@login_required

def merged_cm_delete_view(request, id, budget_id):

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
        
    cm = cm_models.ConsolidatedMergedCMs.objects.get(id = id)
    cm.delete()
    messages.success(request, "Merged CM item is deleted!!")
    return redirect('merchant_budget_show_all_merged_cm', budget_id)

@login_required

def merging_budget_print_materials_index(request, budget_id):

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
    
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    cost_print =print_models.PrintCosts.objects.filter(consolidated_cost_print__isnull = True)
    base_merged_print = print_models.ConsolidatedBasePrints.objects.filter(base_print__style__id__in = unique_style_list,budget__id=budget_id)
    cost_print_list = []

    for item in unique_style_list:
        temp_list = []
        style = style_models.Styles.objects.get(id = item)
        temp_list.append(style)
        print_in_budget = print_models.ConsolidatedMergedPrints.objects.filter(consolidated_base_print__budget__id=budget_id).values('consolidated_print')
        print_cost =print_models.PrintCosts.objects.filter(style__id = item).exclude(id__in=print_in_budget)
        # print_cost =print_models.PrintCosts.objects.filter(consolidated_cost_print__isnull = True, style__id = item)
        temp_list.append(print_cost)
        cost_print_list.append(temp_list)

    if request.method == 'POST':
        merged_print_id_list = request.POST.getlist('name1')
        flag = 0

        for item in merged_print_id_list:

            if 'merged' in item:
                flag = 1
                break

        if flag == 1 and len(merged_print_id_list) > 1:
            new_filtered_id_list = []
            base_id = ''

            for item in merged_print_id_list:
                
                if 'merged' in item:
                    ids = re.findall(r'\d+', item)
                    result = list(map(int, ids))
                    base_id = result[0]

                else:
                    new_filtered_id_list.append(int(item))

            for item in new_filtered_id_list:
                print_models.ConsolidatedMergedPrints.objects.create(consolidated_base_print_id = base_id, consolidated_print_id = item)

            messages.success(request, "Print is merged!!!")
            return redirect('merchant_budget_print_merging', budget_id)
        
        elif flag == 0 and len(merged_print_id_list) > 1:
            merged_print_id_list = [eval(i) for i in merged_print_id_list]
            merged_print_id_list.sort()
            min_list_item = merged_print_id_list.pop(0)
            base_print = print_models.ConsolidatedBasePrints.objects.create(base_print_id = min_list_item,budget_id=budget_id)
            print_models.ConsolidatedMergedPrints.objects.create(consolidated_base_print = base_print, consolidated_print_id = min_list_item,)

            for item in merged_print_id_list:
                print_models.ConsolidatedMergedPrints.objects.create(consolidated_base_print = base_print, consolidated_print_id = item)

            messages.success(request, "Print is merged!!!")
            return redirect('merchant_budget_print_merging', budget_id)
        
        else:
            messages.error(request, "Print is not merged!!!")
            return redirect('merchant_budget_print_merging', budget_id)        
    
    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'cost_print' : cost_print,
        'cost_print_list' : cost_print_list,
        'base_merged_print' : base_merged_print
    }

    return render(request, 'merchant_app/budget/merging_items/print/index.html', context)





@login_required

def merge_all_remaining_items_print(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    print_in_budget = print_models.ConsolidatedMergedPrints.objects.filter(consolidated_base_print__budget__id=budget_id).values('consolidated_print')
    unmerged_print =print_models.PrintCosts.objects.filter(style__id__in = unique_style_list).exclude(id__in=print_in_budget)
  

    for item in unmerged_print:
        base = print_models.ConsolidatedBasePrints.objects.create(base_print = item,budget_id=budget_id)
        print_models.ConsolidatedMergedPrints.objects.create(consolidated_base_print = base, consolidated_print = item)

    messages.success(request, "All unmerged Prints are merged!!!")
    return redirect('merchant_budget_print_merging', budget_id)

@login_required

def base_print_delete_view(request, id, budget_id):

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
        
    base = print_models.ConsolidatedBasePrints.objects.get(id = id)
    merged = print_models.ConsolidatedMergedPrints.objects.filter(consolidated_base_print=base)

    for item in merged:
        item.delete()

    base.delete()
    messages.success(request, "Base print is deleted!!")
    return redirect('merchant_budget_print_merging', budget_id)

@login_required

def show_all_merged_print(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    merged_print = print_models.ConsolidatedMergedPrints.objects.filter(consolidated_print__style__id__in = unique_style_list,consolidated_base_print__budget__id=budget_id).order_by('-consolidated_base_print__base_print__id')

    context = {
        'merged_print' : merged_print,
        'budget_id' : budget_id
    }

    return render(request, 'merchant_app/budget/merging_items/print/merged_print.html', context)

@login_required

def merged_print_delete_view(request, id, budget_id):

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
        
    prints = print_models.ConsolidatedMergedPrints.objects.get(id = id)
    prints.delete()
    messages.success(request, "Merged Print item is deleted!!")
    return redirect('merchant_budget_show_all_merged_print', budget_id)

@login_required

def merging_budget_test_materials_index(request, budget_id):
    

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    cost_test =material_test_models.MaterialTestCosts.objects.filter(consolidated_cost_test__isnull = True)
    base_merged_test = material_test_models.ConsolidatedBaseTests.objects.filter(base_test__style__id__in = unique_style_list)
    cost_test_list = []

    for item in unique_style_list:
        temp_list = []
        style = style_models.Styles.objects.get(id = item)
        temp_list.append(style)
        test_cost =material_test_models.MaterialTestCosts.objects.filter(consolidated_cost_test__isnull = True, style__id = item)
        temp_list.append(test_cost)
        cost_test_list.append(temp_list)

    if request.method == 'POST':
        merged_test_id_list = request.POST.getlist('name1')
        flag = 0

        for item in merged_test_id_list:

            if 'merged' in item:
                flag = 1
                break

        if flag == 1 and len(merged_test_id_list) > 1:
            new_filtered_id_list = []
            base_id = ''

            for item in merged_test_id_list:
                
                if 'merged' in item:
                    ids = re.findall(r'\d+', item)
                    result = list(map(int, ids))
                    base_id = result[0]

                else:
                    new_filtered_id_list.append(int(item))

            for item in new_filtered_id_list:
                material_test_models.ConsolidatedMergedTests.objects.create(consolidated_base_test_id = base_id, consolidated_test_id = item)

            messages.success(request, "Material Test is merged!!!")
            return redirect('merchant_budget_material_test_merging', budget_id)
        
        elif flag == 0 and len(merged_test_id_list) > 1:
            merged_test_id_list = [eval(i) for i in merged_test_id_list]
            merged_test_id_list.sort()
            min_list_item = merged_test_id_list.pop(0)
            base_test = material_test_models.ConsolidatedBaseTests.objects.create(base_test_id = min_list_item,budget_id=budget_id)
            material_test_models.ConsolidatedMergedTests.objects.create(consolidated_base_test = base_test, consolidated_test_id = min_list_item)

            for item in merged_test_id_list:
                material_test_models.ConsolidatedMergedTests.objects.create(consolidated_base_test = base_test, consolidated_test_id = item)

            messages.success(request, "Test is merged!!!")
            return redirect('merchant_budget_material_test_merging', budget_id)
        
        else:
            messages.error(request, "Test is not merged!!!")
            return redirect('merchant_budget_material_test_merging', budget_id)        
    
    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'cost_test' : cost_test,
        'cost_test_list' : cost_test_list,
        'base_merged_test' : base_merged_test
    }

    return render(request, 'merchant_app/budget/merging_items/material_test/index.html', context)

@login_required

def merge_all_remaining_items_test(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    unmerged_test = material_test_models.MaterialTestCosts.objects.filter(consolidated_cost_test__isnull = True, style__id__in = unique_style_list)

    for item in unmerged_test:
        base = material_test_models.ConsolidatedBaseTests.objects.create(base_test = item,budget_id=budget_id)
        material_test_models.ConsolidatedMergedTests.objects.create(consolidated_base_test = base, consolidated_test = item)

    messages.success(request, "All unmerged tests are merged!!!")
    return redirect('merchant_budget_material_test_merging', budget_id)

@login_required

def base_test_delete_view(request, id, budget_id):
    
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
        
    base = material_test_models.ConsolidatedBaseTests.objects.get(id = id)
    merged = material_test_models.ConsolidatedMergedTests.objects.filter(consolidated_base_test=base)

    for item in merged:
        item.delete()

    base.delete()
    messages.success(request, "Base test is deleted!!")
    return redirect('merchant_budget_material_test_merging', budget_id)

@login_required

def show_all_merged_test(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    merged_test = material_test_models.ConsolidatedMergedTests.objects.filter(consolidated_test__style__id__in = unique_style_list).order_by('-consolidated_base_test__base_test__id')

    context = {
        'merged_test' : merged_test,
        'budget_id' : budget_id
    }

    return render(request, 'merchant_app/budget/merging_items/material_test/merged_test.html', context)

@login_required

def merged_test_delete_view(request, id, budget_id):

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
        
    tests = material_test_models.ConsolidatedMergedTests.objects.get(id = id)
    tests.delete()
    messages.success(request, "Merged Test item is deleted!!")
    return redirect('merchant_budget_show_all_merged_material_test', budget_id)






@login_required
def merging_budget_commercial_index(request, budget_id):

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
    
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    cost_commercial = commercial_and_other_models.CommercialAndOtherCostings.objects.filter(consolidated_cost_commercial_other__isnull = True)
    base_merged_commercial = commercial_and_other_models.ConsolidatedBaseCommercialOther.objects.filter(base_commercial_other__style__id__in = unique_style_list,budget__id=budget_id)
    cost_commercial_list = []

    for item in unique_style_list:
        temp_list = []
        style = style_models.Styles.objects.get(id = item)
        temp_list.append(style)
        commercial_in_budget = commercial_and_other_models.ConsolidatedMergedCommercialOther.objects.filter(consolidated_base_commercial_other__budget__id=budget_id).values('consolidated_commercial_other')
        commercial_cost=commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id = item).exclude(id__in=commercial_in_budget)
        
     
        temp_list.append(commercial_cost)
        cost_commercial_list.append(temp_list)

    if request.method == 'POST':
        print("Request", request.POST)
        merged_commercial_id_list = request.POST.getlist('name1')
        flag = 0

        for item in merged_commercial_id_list:

            if 'merged' in item:
                flag = 1
                break

        if flag == 1 and len(merged_commercial_id_list) > 1:
            new_filtered_id_list = []
            base_id = ''

            for item in merged_commercial_id_list:
                
                if 'merged' in item:
                    ids = re.findall(r'\d+', item)
                    result = list(map(int, ids))
                    base_id = result[0]

                else:
                    new_filtered_id_list.append(int(item))

            for item in new_filtered_id_list:
                commercial_and_other_models.ConsolidatedMergedCommercialOther.objects.create(consolidated_base_commercial_other_id = base_id, consolidated_commercial_other_id = item)

            messages.success(request, "Commercial is merged!!!")
            return redirect('merchant_budget_commercial_merging', budget_id)
        
        elif flag == 0 and len(merged_commercial_id_list) > 1:
            merged_commercial_id_list = [eval(i) for i in merged_commercial_id_list]
            merged_commercial_id_list.sort()
            min_list_item = merged_commercial_id_list.pop(0)
            base_commercial = commercial_and_other_models.ConsolidatedBaseCommercialOther.objects.create(base_commercial_other_id = min_list_item, budget_id=budget_id)
            commercial_and_other_models.ConsolidatedMergedCommercialOther.objects.create(consolidated_base_commercial_other = base_commercial, consolidated_commercial_other_id = min_list_item)

            for item in merged_commercial_id_list:
                commercial_and_other_models.ConsolidatedMergedCommercialOther.objects.create(consolidated_base_commercial_other = base_commercial, consolidated_commercial_other_id = item)

            messages.success(request, "Commercial is merged!!!")
            return redirect('merchant_budget_commercial_merging', budget_id)
        
        else:
            messages.error(request, "Commercial is not merged!!!")
            return redirect('merchant_budget_commercial_merging', budget_id)        
    
    context = {
        'budget' : budget,
        'budget_style' : budget_style,
        'cost_commercial' : cost_commercial,
        'cost_commercial_list' : cost_commercial_list,
        'base_merged_commercial' : base_merged_commercial
    }

    return render(request, 'merchant_app/budget/merging_items/commercial/index.html', context)




@login_required

def merge_all_remaining_items_commercial(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))

    commercial_in_budget = commercial_and_other_models.ConsolidatedMergedCommercialOther.objects.filter(consolidated_base_commercial_other__budget__id=budget_id).values('consolidated_commercial_other')
    unmerged_commercial =commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id__in = unique_style_list).exclude(id__in=commercial_in_budget)
    

    for item in unmerged_commercial:
        base = commercial_and_other_models.ConsolidatedBaseCommercialOther.objects.create(base_commercial_other = item,budget_id=budget_id)
        commercial_and_other_models.ConsolidatedMergedCommercialOther.objects.create(consolidated_base_commercial_other = base, consolidated_commercial_other = item)

    messages.success(request, "All unmerged commercials are merged!!!")
    return redirect('merchant_budget_commercial_merging', budget_id)

@login_required

def base_commercial_delete_view(request, id, budget_id):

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
        
    base = commercial_and_other_models.ConsolidatedBaseCommercialOther.objects.get(id = id)
    merged = commercial_and_other_models.ConsolidatedMergedCommercialOther.objects.filter(consolidated_base_commercial_other=base)

    for item in merged:
        item.delete()

    base.delete()
    messages.success(request, "Base Commercial is deleted!!")
    return redirect('merchant_budget_commercial_merging', budget_id)

@login_required

def show_all_merged_commercial(request, budget_id):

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
        
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = budget_id).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    merged_commercial = commercial_and_other_models.ConsolidatedMergedCommercialOther.objects.filter(consolidated_commercial_other__style__id__in = unique_style_list,consolidated_base_commercial_other__budget__id=budget_id).order_by('-consolidated_base_commercial_other__base_commercial_other')

    context = {
        'merged_commercial' : merged_commercial,
        'budget_id' : budget_id
    }

    return render(request, 'merchant_app/budget/merging_items/commercial/merged_commercial.html', context)

@login_required

def merged_comercial_delete_view(request, id, budget_id):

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
        
    commercials = commercial_and_other_models.ConsolidatedMergedCommercialOther.objects.get(id = id)
    commercials.delete()
    messages.success(request, "Merged commercial item is deleted!!")
    return redirect('merchant_budget_show_all_merged_commercial', budget_id)
