from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import budget_models, merchant_team_models, style_models, purchase_order_models, accessory_models, fabric_models, lot_number_models, fabric_unit_models, accessory_unit_models,wash_models,embroidery_models,cm_models,print_models,commercial_and_other_models,merchant_team_user_models, supplier_models,material_test_models, export_request_models,size_scale_models
from merchant_app.forms import budget_forms,accessory_forms,fabric_forms, purchase_order_forms,embroidery_forms,print_forms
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
from django.db.models.deletion import ProtectedError
from f_nd_b_app.models import files_models
@login_required
def new_budget_details_view(request, id):
    user = request.user
    back_to_not_submit_button = False

    # ---------------- USER ACCESS CHECK ----------------
    try:
        if user.is_superuser:
            budget = budget_models.BudgetNames.objects.get(id=id)
            budget_style = budget_models.Budgets.objects.filter(budget_name_id=id)
            back_to_not_submit_button = True

        elif user.marchant_user_type == 'merchant_mother_admin':
            budget = budget_models.BudgetNames.objects.get(
                id=id, team__mother_organization=user.mother_organization
            )
            budget_style = budget_models.Budgets.objects.filter(
                budget_name_id=id, mother_organization=user.mother_organization
            )
            back_to_not_submit_button = True

        elif user.marchant_user_type == 'merchant_sister_admin':
            budget = budget_models.BudgetNames.objects.get(
                id=id, team__sister_organization=user.sister_organization
            )
            budget_style = budget_models.Budgets.objects.filter(
                budget_name_id=id, sister_organization=user.sister_organization
            )
            back_to_not_submit_button = True

        elif user.marchant_user_type in ['merchant_team_admin', 'merchant_team_regular_user']:
            team_ids = list(
                merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=user)
                .values_list('team', flat=True)
            )
            budget = budget_models.BudgetNames.objects.get(id=id, team_id__in=team_ids)
            budget_style = budget_models.Budgets.objects.filter(
                budget_name_id=id, budget_name__team_id__in=team_ids
            )
            if user.marchant_user_type == 'merchant_team_admin':
                back_to_not_submit_button = True
        else:
            return render(request, 'permission_app/permission_denied/merchant_index.html')

    except budget_models.BudgetNames.DoesNotExist:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    if budget.management_budget_submit_status != 'not_submit':
        back_to_not_submit_form=False
    # ---------------- FORMS ----------------
    budget_status_form = budget_forms.UserBudgetCostNotSubmissionForm()
    back_to_not_submit_form = budget_forms.BackToNotSubmitForm()

    # ---------------- POST HANDLER ----------------


    # ---------------- SUBMIT BUTTON LOGIC ----------------
    submit_fabric = fabric_models.ConsolidatedBaseFabrics.objects.filter(
        consolidated_budget_base_fabric__isnull=True,
        base_fabric__budget_name_id=id
    ).exists()

    submit_accessory = accessory_models.ConsolidatedBaseAccessories.objects.filter(
        consolidated_budget_base_accessories__isnull=True,
        base_accessory__budget_name_id=id
    ).exists()

    submit_wash = wash_models.ConsolidatedBaseWashes.objects.filter(
        budget_id=id,
        budget_consolidated_base_wash__isnull=True
    ).exists()

    submit_button = not (submit_fabric or submit_wash or submit_accessory)

    # ---------------- ACCESSORY FORM ----------------
    supplier_obj=supplier_models.Suppliers.objects.all()
    accessory_form = accessory_forms.AccessoryBudgetForm()
    base_accessory_obj= accessory_models.ConsolidatedBaseAccessories.objects.filter(
            consolidated_budget_base_accessories__isnull=True,
            base_accessory__budget_name_id=id,
        )
    accessory_form.fields['base_accessory'].queryset = base_accessory_obj
    accessory_form.fields['supplier'].queryset = supplier_obj.exclude(supplier_type__in=['fabrics', 'wash'])
    base_fabric_obj=fabric_models.ConsolidatedBaseFabrics.objects.filter(consolidated_budget_base_fabric__isnull=True,base_fabric__budget_name_id=id)
    fabric_form = fabric_forms.FabricBudgetForm()
    fabric_form.fields['base_fabric'].queryset=base_fabric_obj
    fabric_form.fields['supplier'].queryset = supplier_obj.exclude(supplier_type__in=['accessories', 'wash'])
    wash_form=wash_forms.ConsolidatedWashBudgetsNewForm()
    base_wash_obj= wash_models.ConsolidatedBaseWashes.objects.filter(
                budget__id=id,budget_consolidated_base_wash__isnull=True
            )
    wash_form.fields['consolidated_base_wash'].queryset =base_wash_obj
    wash_form.fields['plant'].queryset =supplier_obj.exclude(supplier_type__in=['accessories', 'fabrics'])
    form_embroidery=embroidery_forms.ConsolidatedEmbroideryBudgetsForm()
    base_embroidery_obj= embroidery_models.ConsolidatedBaseEmbroideries.objects.filter(
            budget__id=id,budget_consolidated_base_embroidery__isnull = True
        )
    form_embroidery.fields['consolidated_base_embroidery'].queryset =base_embroidery_obj
    
    print_form = print_forms.PrintBudgetForm()
    base_print_obj=print_models.ConsolidatedBasePrints.objects.filter(budget__id=id,budget_consolidated_base_print__isnull=True)
    print_form.fields['consolidated_base_print'].queryset =base_print_obj
    test_form=print_forms.ConsolidatedTestBudgetForm()
    base_test_obj=material_test_models.ConsolidatedBaseTests.objects.filter(budget__id=id,consolidated_base_budget_test__isnull=True)
    test_form.fields['base_test'].queryset=base_test_obj
    # ---------------- ACCESSORY COST CALCULATIONS ----------------
    all_accessory_budget_cost = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(
        base_accessory__base_accessory__budget_name_id=id,
        base_accessory__base_accessory__item__category='General Type'
    )

    thread_accessory_budget_cost = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(
        base_accessory__base_accessory__budget_name_id=id,
        base_accessory__base_accessory__item__category='Thread Type'
    )

    # total_accessory_cost = sum(a.total_cost for a in
    #                            accessory_models.ConsolidatedAccessoryBudgets.objects.filter(
    #                                base_accessory__base_accessory__budget_name_id=id
    #                            ))
    total_accessory_cost=0
    fabric_budget_cost=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id=id)
    # grand_fabric_budget_cost=sum(a.total_cost for a in fabric_budget_cost)
    grand_fabric_budget_cost=0
    total_wash_budget_cost=0
    wash_budget_cost=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=id)
    if budget.is_large_budget == False:
        for item in wash_budget_cost:
            total_wash_budget_cost+=item.total_price
    embroidery_budget_cost=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=id)
    total_embroidery_budget_cost=0
    if budget.is_large_budget == False:
        for embroidery in embroidery_budget_cost:
            total_embroidery_budget_cost+=embroidery.total_price
    total_print_cost_budget=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=id)
    total_print_cost=0
    if budget.is_large_budget == False:
        for cost in total_print_cost_budget:
            total_print_cost+=cost.total_price
    consolidated_budgeted_test=material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=id)
    grand_total_test_cost=0
    if budget.is_large_budget == False:
        for budgeted_test in consolidated_budgeted_test:
            grand_total_test_cost +=budgeted_test.total_test_cost
    grand_total_commercial=0
    grand_total_courier=0
    grand_total_profit_margin=0
    grand_total_agent_commision1=0
    grand_total_agent_commision2=0
    grand_total_gmt_qty=0
    grand_total_other_cost=0
    grand_total_fob_cost=0
    grand_total_freight_cost=0
    grand_total_cnf_cost=0
    grand_total_insurance_cost=0
    grand_total_cif_cost=0
    grand_total_duty_cost=0
    grand_total_landed_cost=0
    execution_value=0
    quoted_cm_budget_value=0
    grand_total_cm_saving=0
    final_sc_value=0
    if budget.is_large_budget == False:
        budget_cost_structure = global_function.percentwise_budget_aggregate_data(budget,0,0,0,0)
        execution_value = budget_cost_structure['execution_value']
        final_sc_value = budget_cost_structure['total_quoted_value']
        quoted_cm_budget_value = budget_cost_structure['quoted_cm_budget_value']
        grand_total_commercial = budget_cost_structure['commercial_structure']['total_commercial_cost']
        grand_total_courier=budget_cost_structure['courier_cost_structure']['total_courier_cost']
        grand_total_profit_margin=budget_cost_structure['profit_margin']['total_profit_margin']
        grand_total_agent_commision1=budget_cost_structure['ac1_structure']['total_ac1_cost']
        grand_total_agent_commision2=budget_cost_structure['ac2_structure']['total_ac2_cost']
        grand_total_gmt_qty=budget_cost_structure['grand_total_gmt_qty']
        grand_total_other_cost=budget_cost_structure['others_structure']['total_others_cost']
        grand_total_fob_cost=budget_cost_structure['grand_total_fob_cost']
        grand_total_freight_cost=budget_cost_structure['freight_structure']['total_freight_cost']
        grand_total_cnf_cost=budget_cost_structure['grand_total_cnf_cost']
        grand_total_insurance_cost=budget_cost_structure['insurance_structure']['total_insurance_cost']
        grand_total_cif_cost=budget_cost_structure['grand_total_cif_cost']
        grand_total_duty_cost=budget_cost_structure['duty_structure']['total_duty_cost']
        grand_total_landed_cost=budget_cost_structure['grand_total_landed_cost']
        grand_total_cm_saving=budget_cost_structure['grand_total_cm_saving']
        grand_fabric_budget_cost=  budget_cost_structure['grand_fabric_budget_cost']
        total_accessory_cost= budget_cost_structure['total_accessory_cost']
    



    if request.method == 'POST':
        back_to_not_submit_form = budget_forms.BackToNotSubmitForm(request.POST)
        budget_status_form = budget_forms.UserBudgetCostNotSubmissionForm(request.POST)

        # Handle reopening budget
        if back_to_not_submit_form.is_valid() and \
           back_to_not_submit_form.cleaned_data['submission_status'] == "submit_again":
            budget.budget_submit_status = 'not_submit'
            budget.management_budget_submit_status = 'not_submit'
            budget.cm_saving=0
            budget.save()
            messages.warning(request, '✅ Budget reopened for editing.')
            return redirect('new_budget_view', id)

        # Handle normal submission
        if budget_status_form.is_valid():
            budget_summary=new_budget_summary(id)
            grand_total_cm_saving=budget_summary['grand_total_cm_saving']
            budget_status = global_function.new_budget_submition_value_check(budget,grand_total_cm_saving)
            if budget_status == 'no_sales_contract':
                messages.warning(request, '⚠️ No Sales Contract found.')
            elif budget_status is True:
                # base_cm_obj=cm_models.ConsolidatedBaseCMs.objects.filter(budget__id=id)
                # for cm in base_cm_obj:
                #     if cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm=cm).exists():
                #         cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm=cm).update(smv=cm.base_cm.smv,efficiency=cm.base_cm.efficiency,number_of_machine=cm.base_cm.number_of_machine,man_power=cm.base_cm.man_power,target_production_per_minute=cm.base_cm.target_production_per_minute,machine_cost_per_minute=cm.base_cm.machine_cost_per_minute,others=cm.base_cm.others)
                #     else:
                #         cm_models.ConsolidatedCMBudgets.objects.create(consolidated_base_cm=cm,smv=cm.base_cm.smv,efficiency=cm.base_cm.efficiency,number_of_machine=cm.base_cm.number_of_machine,man_power=cm.base_cm.man_power,target_production_per_minute=cm.base_cm.target_production_per_minute,machine_cost_per_minute=cm.base_cm.machine_cost_per_minute,others=cm.base_cm.others)
                budget.cm_saving=grand_total_cm_saving
                budget.budget_submit_status = 'Pending'
                budget.budget_submit_time = datetime.now()
                budget.save()
                messages.success(request, '✅ Budget submitted for approval.')
            else:
                messages.error(request, budget_status)
            return redirect('new_budget_view', id)
    # ---------------- CONTEXT ----------------
    context = {
        'execution_value':execution_value,
        'final_sc_value':final_sc_value,
        'remaining_fabric':len(base_fabric_obj),
        'remaining_accessory':len(base_accessory_obj),
        'remaining_embroidery':len(base_embroidery_obj),
        'remaining_wash':len(base_wash_obj),
        'remaining_print':len(base_print_obj),
        'remaining_test':len(base_test_obj),
        'budget': budget,
        'budget_style': budget_style,
        'budget_status_form': budget_status_form,
        'back_to_not_submit_form': back_to_not_submit_form,
        'submit_button': submit_button,
        'back_to_not_submit_button': back_to_not_submit_button,
        'id': budget.id,
        'budget_object': budget,
        'accessory_form': accessory_form,
        'all_accessory_budget_cost': all_accessory_budget_cost,
        'thread_accessory_budget_cost': thread_accessory_budget_cost,
        'fabric_budget_cost':fabric_budget_cost,
        'total_accessory_cost': total_accessory_cost,
        'grand_total_cm_saving': grand_total_cm_saving,
        'grand_total_cm': quoted_cm_budget_value,
        'fabric_form':fabric_form,
        'grand_fabric_budget_cost':grand_fabric_budget_cost,
        'wash_budget_cost':wash_budget_cost,
        'total_wash_budget_cost':total_wash_budget_cost,
        'wash_form':wash_form,
        'form_embroidery':form_embroidery,
        'total_embroidery_budget_cost':total_embroidery_budget_cost,
        'embroidery_budget_cost':embroidery_budget_cost,
        'print_form':print_form,
        'total_print_cost':total_print_cost,
        'total_print_cost_budget':total_print_cost_budget,
        'consolidated_budgeted_test':consolidated_budgeted_test,
        'grand_total_test_cost':grand_total_test_cost,
        'test_form':test_form,
        'grand_total_commercial':grand_total_commercial,
        'grand_total_courier':grand_total_courier,
        'grand_total_profit_margin':grand_total_profit_margin,
        'grand_total_agent_commision1':grand_total_agent_commision1,
        'grand_total_agent_commision2':grand_total_agent_commision2,
        'grand_total_gmt_qty':grand_total_gmt_qty,
        'grand_total_other_cost':grand_total_other_cost,
        'grand_total_fob_cost':grand_total_fob_cost,
        'grand_total_freight_cost':grand_total_freight_cost,
        'grand_total_cnf_cost':grand_total_cnf_cost,
        'grand_total_insurance_cost':grand_total_insurance_cost,
        'grand_total_cif_cost':grand_total_cif_cost,
        'grand_total_duty_cost':grand_total_duty_cost,
        'grand_total_landed_cost':grand_total_landed_cost,


    }

    return render(request, 'merchant_app/budget/new_budget_details.html', context)


def new_budget_summary(id):
    budget=budget_models.BudgetNames.objects.get(id=id)
    grand_total_commercial=0
    grand_total_courier=0
    grand_total_profit_margin=0
    grand_total_agent_commision1=0
    grand_total_agent_commision2=0
    grand_total_gmt_qty=0
    grand_total_other_cost=0
    grand_total_fob_cost=0
    grand_total_freight_cost=0
    grand_total_cnf_cost=0
    grand_total_insurance_cost=0
    grand_total_cif_cost=0
    grand_total_duty_cost=0
    grand_total_landed_cost=0
    grand_fabric_budget_cost=0
    total_accessory_cost=0
    total_wash_budget_cost=0
    wash_budget_cost=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=id)
    for item in wash_budget_cost:
        total_wash_budget_cost+=item.total_price
    embroidery_budget_cost=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=id)
    total_embroidery_budget_cost=0
    for embroidery in embroidery_budget_cost:
        total_embroidery_budget_cost+=embroidery.total_price
    total_print_cost_budget=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=id)
    total_print_cost=0
    for cost in total_print_cost_budget:
        total_print_cost+=cost.total_price
    consolidated_budgeted_test=material_test_models.ConsolidatedTestBudget.objects.filter(base_test__budget__id=id)
    grand_total_test_cost=0
    for budgeted_test in consolidated_budgeted_test:
        grand_total_test_cost +=budgeted_test.total_test_cost
    commercial_budgeted_obj=commercial_and_other_models.ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name__id=id)
    for commercial in commercial_budgeted_obj:
        # print('com',commercial.gmt_qty)
        style_wise_summary= global_function.style_wise_final_budget_summary(id,commercial)
        # print('tt',style_wise_summary)
        grand_fabric_budget_cost+=style_wise_summary['fabric_cost']['total_fabric_cost']
        total_accessory_cost+=style_wise_summary['accessory_cost']['total_accessory_cost']
        # print('total_accessory_cost',total_accessory_cost)
        grand_total_commercial+=style_wise_summary['bulk_commercial_cost']
        grand_total_courier+=style_wise_summary['bulk_courier_cost']
        grand_total_profit_margin+=style_wise_summary['bulk_profit_margin_cost']
        grand_total_agent_commision1+=style_wise_summary['bulk_agent_commision1_cost']
        grand_total_agent_commision2+=style_wise_summary['bulk_agent_commision2_cost']
        grand_total_gmt_qty+=style_wise_summary['gmt_qty']
        grand_total_other_cost+=style_wise_summary['bulk_other_cost']
        grand_total_fob_cost+=style_wise_summary['bulk_fob']
        grand_total_freight_cost+=style_wise_summary['bulk_freight_cost']
        grand_total_cnf_cost+=style_wise_summary['bulk_cnf']
        grand_total_insurance_cost+=style_wise_summary['bulk_insurance_cost']
        grand_total_cif_cost+=style_wise_summary['bulk_cif']
        grand_total_duty_cost+=style_wise_summary['bulk_duty_cost']
        grand_total_landed_cost+=style_wise_summary['bulk_landed_cost']
        # print('com_cost',style_wise_summary)

    if budget.mode_of_price == "fob":
        execution_value=grand_total_fob_cost
    elif budget.mode_of_price == "cif":
        execution_value=grand_total_cif_cost
    elif budget.mode_of_price == "cnf":
        execution_value=grand_total_cnf_cost
    elif budget.mode_of_price == "landed_cost":
        execution_value=grand_total_landed_cost
    else:
        execution_value=0
    # ---------------- BUDGET VALUE CALCULATION ----------------
    budget_obj =budget
    budgeted_styles = budget_models.BudgetPOS.objects.filter(budget_name_id=id)

    quoted_budget_value = 0
    quoted_cm_budget_value = 0

    for style in budgeted_styles:
        gmt_qty = lot_number_models.LotNumbers.objects.filter(
            purchase_number__style=style.purchase_order.style,purchase_number=style.purchase_order
        ).aggregate(Sum('quantity'))['quantity__sum'] or 0

        summary = global_function.costing_summary_calculation(style.purchase_order.style.id)
        quoted_cm_budget_value += summary['cm'] * gmt_qty

        mode_price = budget_obj.mode_of_price
        if mode_price in ['fob', 'cif', 'cnf', 'landed_cost']:  
            quoted_budget_value += summary[mode_price] * gmt_qty
    grand_total_cm_saving = (quoted_budget_value) - execution_value
    final_sc_value=quoted_budget_value
    return{
        'execution_value':execution_value,
        'total_wash_budget_cost':total_wash_budget_cost,
        'total_embroidery_budget_cost':total_embroidery_budget_cost,
        'total_print_cost':total_print_cost,
        'grand_total_test_cost':grand_total_test_cost,
        'final_sc_value':final_sc_value,
        'budget': budget,
        'budget_object': budget,
        'total_accessory_cost': total_accessory_cost,
        'grand_total_cm_saving': grand_total_cm_saving,
        'grand_total_cm': quoted_cm_budget_value,
        'grand_fabric_budget_cost':grand_fabric_budget_cost,
        'grand_total_commercial':grand_total_commercial,
        'grand_total_courier':grand_total_courier,
        'grand_total_profit_margin':grand_total_profit_margin,
        'grand_total_agent_commision1':grand_total_agent_commision1,
        'grand_total_agent_commision2':grand_total_agent_commision2,
        'grand_total_gmt_qty':grand_total_gmt_qty,
        'grand_total_other_cost':grand_total_other_cost,
        'grand_total_fob_cost':grand_total_fob_cost,
        'grand_total_freight_cost':grand_total_freight_cost,
        'grand_total_cnf_cost':grand_total_cnf_cost,
        'grand_total_insurance_cost':grand_total_insurance_cost,
        'grand_total_cif_cost':grand_total_cif_cost,
        'grand_total_duty_cost':grand_total_duty_cost,
        'grand_total_landed_cost':grand_total_landed_cost,
    }

def ajax_new_budget_summery_table_load(request,id):
    budget_summary=new_budget_summary(id)
    context={
        'execution_value':budget_summary['execution_value'],
        'total_wash_budget_cost':budget_summary['total_wash_budget_cost'],
        'total_embroidery_budget_cost':budget_summary['total_embroidery_budget_cost'],
        'total_print_cost':budget_summary['total_print_cost'],
        'grand_total_test_cost':budget_summary['grand_total_test_cost'],
        'final_sc_value':budget_summary['final_sc_value'],
        'budget': budget_summary['budget'],
        'budget_object': budget_summary['budget'],
        'total_accessory_cost': budget_summary['total_accessory_cost'],
        'grand_total_cm_saving': budget_summary['grand_total_cm_saving'],
        'grand_total_cm': budget_summary['grand_total_cm'],
        'grand_fabric_budget_cost':budget_summary['grand_fabric_budget_cost'],
        'grand_total_commercial':budget_summary['grand_total_commercial'],
        'grand_total_courier':budget_summary['grand_total_courier'],
        'grand_total_profit_margin':budget_summary['grand_total_profit_margin'],
        'grand_total_agent_commision1':budget_summary['grand_total_agent_commision1'],
        'grand_total_agent_commision2':budget_summary['grand_total_agent_commision2'],
        'grand_total_gmt_qty':budget_summary['grand_total_gmt_qty'],
        'grand_total_other_cost':budget_summary['grand_total_other_cost'],
        'grand_total_fob_cost':budget_summary['grand_total_fob_cost'],
        'grand_total_freight_cost':budget_summary['grand_total_freight_cost'],
        'grand_total_cnf_cost':budget_summary['grand_total_cnf_cost'],
        'grand_total_insurance_cost':budget_summary['grand_total_insurance_cost'],
        'grand_total_cif_cost':budget_summary['grand_total_cif_cost'],
        'grand_total_duty_cost':budget_summary['grand_total_duty_cost'],
        'grand_total_landed_cost':budget_summary['grand_total_landed_cost'],
    }
    return render(request, 'merchant_app/new_budget/summery_table_load.html', context)


def merchant_budget_accessory_create(request, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)

    if request.method == "POST":
        accessory_form = accessory_forms.AccessoryBudgetForm(request.POST)
        if accessory_form.is_valid():
            base_accessory=accessory_form.cleaned_data["base_accessory"]
            cost_per_unit=accessory_form.cleaned_data["cost_per_unit"]
            converted_unit=accessory_form.cleaned_data["converted_unit"]
            merged_accessory = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=base_accessory)
            for item in merged_accessory:
                consumption_unit = item.consolidated_accessories.accessory.accessory.unit
                acc_type = item.consolidated_accessories.accessory.accessory.unit.type
                budgtted_unit = converted_unit
                converted_cost_per_unit = float(cost_per_unit)/global_function.accessory_unit_converion(1,budgtted_unit,consumption_unit,acc_type)
                budget_object = item.consolidated_accessories
                budget_object.negotiated_price = converted_cost_per_unit
                budget_object.is_negotiated_price_updated = True
                budget_object.save()
                costing_object= item.consolidated_accessories.accessory
                # costing_object.cost_per_unit = converted_cost_per_unit
                costing_object.save()  
            accessory = accessory_form.save(commit=False)
            # accessory.budget = budget
            accessory.save()
            return JsonResponse({"status": "success"})
        else:
            return JsonResponse({"status": "error", "errors": accessory_form.errors}, status=400)
    else:
        accessory_form= accessory_forms.AccessoryBudgetForm()
        accessory_form.fields['base_accessory'].queryset=accessory_models.ConsolidatedBaseAccessories.objects.filter(consolidated_budget_base_accessories__isnull=True,base_accessory__budget_name__id=budget_id,)
    return render(request, 'merchant_app/budget/new_budget_details.html', {'accessory_form': accessory_form, 'budget': budget})


from django.http import JsonResponse



@login_required
def accessory_budget_delete_view(request, pk, id):
    selected_accessories_budget=get_object_or_404(accessory_models.ConsolidatedAccessoryBudgets, id = pk)
    budget_id=selected_accessories_budget.base_accessory.base_accessory.budget_name.id
    try:
        selected_accessories_budget_item=files_models.BacklogBudgetCosting.objects.filter(item=int(pk),budget=budget_id).delete()
    except ProtectedError as e:
        messages.error(request, "Cannot delete this budget item because it's being used in a PI breakdown.")
        return redirect('new_budget_view', id)
    merged_budgeted_accessories = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=selected_accessories_budget.base_accessory)
    for item in merged_budgeted_accessories:
        item.consolidated_accessories.negotiated_price=0
        item.consolidated_accessories.save()
    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    selected_accessories_budget.delete()
    messages.success(request, "Accessories Budgets is deleted!!")
    return redirect('new_budget_view', id)


from django.template.loader import render_to_string
def get_accessory_combined(request):
    base_accessory_id = request.GET.get('base_accessory_id')
    converted_unit_id = request.GET.get('converted_unit_id')

    base_accessory = accessory_models.ConsolidatedBaseAccessories.objects.get(id=base_accessory_id)
    casting_units = accessory_unit_models.AccessoryUnits.objects.filter(type=base_accessory.base_accessory.item.unit_type)

  
    unit_options_html = render_to_string(
        'merchant_app/new_budget/accessory_unit_load.html',
        {'casting_unit': casting_units}
    )
    accessory_list = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory__id=base_accessory_id)
    # Booking details
    accessory_costing_info=[]
    for item in accessory_list:
        style = item.consolidated_accessories.accessory.style
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=item.consolidated_accessories.budget_name.id,purchase_order__style__id=item.consolidated_accessories.accessory.style.id)
        gmt_qty_con=0
        for lot in budget_lot:
            gmt_qty_con += lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum']
        accessory_costing_info.append([item,style,gmt_qty_con,])
    accessory_table_html = render_to_string(
        'merchant_app/new_budget/accessory_unit_price_style_wise.html',
        {'budgeted_accessories': accessory_costing_info}
    )
    # print('ashraful',converted_unit_id)
    if converted_unit_id:
        accessory_id = base_accessory.id
        unit_id = converted_unit_id
        consumption = base_accessory.accessory_info['consumption']
        wastage = base_accessory.accessory_info['wastage']
        required = base_accessory.accessory_info['required_qty']    
        accessory_object = accessory_models.ConsolidatedBaseAccessories.objects.get(id=accessory_id)
        base_unit = accessory_object.accessory_base_unit
        to_unit = accessory_unit_models.AccessoryUnits.objects.get(id=unit_id)
        converted_consumption = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit = base_unit, to_unit = to_unit).co_efficient_multiply_factor * consumption    
        converted_wastage = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit = base_unit, to_unit = to_unit).co_efficient_multiply_factor * wastage
        converted_required = accessory_unit_models.AccessoryUnitConversions.objects.get(from_unit = base_unit, to_unit = to_unit).co_efficient_multiply_factor * required
        booking_quantity = converted_required
        unit =to_unit.name.name
        # converted_unit_id=to_unit.id
        # converted_unit = accessory_unit_models.AccessoryUnits.objects.get(id=converted_unit_id)
        # print('converted_unit',converted_unit_id)
        # # Calculate values dynamically

        # consumption = 0
        # gmt_qty = 0
        # wastage = 0

        # for item in accessory_list:
        #     gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style).aggregate(Sum('quantity'))['quantity__sum']
        #     to_unit = converted_unit   
        #     # print('to_unit',to_unit)
        #     acc_type= item.consolidated_accessories.item.unit_type
        #     from_unit= item.consolidated_accessories.item.unit_type.base_unit
        #     # print('from_unit',from_unit)
        #     # wastage += global_function. accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(1+item.consolidated_accessories.negotiated_wastage/100))*gmt_qty,from_unit,to_unit,acc_type)
        #     # print(wastage)
        #     consumption += global_function. accessory_unit_converion(item.consolidated_accessories.negotiated_usage*gmt_qty,from_unit,to_unit,acc_type)
        #         # use converted view logic
        #     # print('consumption',consumption)
        # booking_quantity = consumption+wastage 
        # unit =converted_unit.name.name
        # print('asasasas',booking_quantity)  
    else:
        booking_quantity = base_accessory.accessory_info['required_qty']
        unit = base_accessory.accessory_base_unit.name.name
        converted_unit_id=int(base_accessory.accessory_base_unit.id)
    # print('hhhh',booking_quantity)
    return JsonResponse({
        'booking_quantity': booking_quantity,
        'unit': unit,
        'unit_id': converted_unit_id,
        'unit_options_html': unit_options_html,
        'accessory_table_html':accessory_table_html
    })


def merchant_budget_fabric_create(request, budget_id):
    budget = get_object_or_404(budget_models.BudgetNames, id=budget_id)

    if request.method == "POST":
        form = fabric_forms.FabricBudgetForm(request.POST)
        if form.is_valid():
            base_fabric=form.cleaned_data["base_fabric"]
            cost_per_unit=form.cleaned_data["cost_per_unit"]
            merged_fabrics = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric=base_fabric)
            for item in merged_fabrics:
                consumption_unit = item.consolidated_fabric.fabric.fabric.unit
                budgtted_unit = form.cleaned_data["converted_unit"]

                converted_cost_per_unit = float(cost_per_unit)/global_function.fabric_unit_conversion(1,budgtted_unit,consumption_unit)
                # print('converted_cost_per_unit',converted_cost_per_unit)
                budget_object = item.consolidated_fabric
                budget_object.neotiated_price = converted_cost_per_unit
                budget_object.is_negotiated_price_updated = True
                budget_object.save()
                costing_object= item.consolidated_fabric.fabric
                # costing_object.cost_per_unit = converted_cost_per_unit
                costing_object.save()
            obj = form.save(commit=False)
            obj.budget = budget
            obj.save()

            return JsonResponse({"status": "success"})
        else:
            return JsonResponse({"status": "error", "errors": form.errors})

    form = fabric_forms.FabricBudgetForm()
    return render(request, 'merchant_app/budget/new_budget_details.html', {'fabric_form': form,'budget': budget})

# # Dynamic units
from . import consolidated_item_views
def get_fabric_unit(request):
    base_fabric_id = request.GET.get('base_fabric_id')
    converted_unit_id = request.GET.get('converted_unit_id')

    base_fabric = fabric_models.ConsolidatedBaseFabrics.objects.get(id=base_fabric_id)
    fabric_list = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric = base_fabric)
    # base_unit = fabric_unit_models.FabricUnits.objects.get(is_base_unit=True)
    fabric_costing_info=[]

    for item in fabric_list:
        style = item.consolidated_fabric.fabric.style
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=item.consolidated_fabric.budget_name.id,purchase_order__style__id=item.consolidated_fabric.fabric.style.id)
        for lot in budget_lot:
            gmt_qty_con = lot_number_models.LotNumbers.objects.filter(purchase_number__id=lot.purchase_order.id,purchase_number__style=lot.purchase_order.style).aggregate(Sum('quantity'))['quantity__sum']
           
            fabric_costing_info.append([item,style,gmt_qty_con,])

   



    
    
    

    if converted_unit_id:
        
        unit_id = converted_unit_id
        fabric_base_info = consolidated_item_views.fabric_info(base_fabric)
      
        required = fabric_base_info['required_qty']   
        base_unit = fabric_base_info['base_unit']
        to_unit = fabric_unit_models.FabricUnits.objects.get(id=unit_id)
        converted_required = fabric_unit_models. FabricUnitConversion.objects.get(from_unit = base_unit, to_unit = to_unit).measurement * required  
        
        booking_quantity = converted_required
        booking_quantity_unit = to_unit.name
        unit_id=to_unit.id
       
    else:
        fabric_base_info = consolidated_item_views.fabric_info(base_fabric)
        booking_quantity = fabric_base_info['required_qty']
        booking_quantity_unit=fabric_base_info['base_unit'].name
        unit_id=fabric_base_info['base_unit'].id

    fabric_table_html = render_to_string(
        'merchant_app/new_budget/fabric_unit_price_style_wise.html',
        {'budgeted_fabric': fabric_costing_info}
    )

    return JsonResponse({
        'booking_quantity': booking_quantity,
        'unit_id': unit_id,
        'unit':booking_quantity_unit,
        'fabric_table_html': fabric_table_html,
    })

@login_required
def delete_fabric_budget_view(request, pk, budget_id):
    selected_fabric_budget=get_object_or_404(fabric_models.ConsolidatedFabricBudgets, id = pk)
    budget_id=selected_fabric_budget.base_fabric.base_fabric.budget_name.id
    try:
        selected_fabric_budget_item=files_models.BacklogBudgetCosting.objects.filter(item=int(pk),budget=budget_id).delete()
    except ProtectedError as e:
        messages.error(request, "Cannot delete this budget item because it's being used in a PI breakdown.")
        return redirect('new_budget_view', id=budget_id)
    merged_budgeted_fabrics = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric=selected_fabric_budget.base_fabric)
    for item in merged_budgeted_fabrics:
        item.consolidated_fabric.neotiated_price=0
        item.consolidated_fabric.save()



    if request.user.is_superuser == True:        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)

        try: 
            budget = budget_models.BudgetNames.objects.get(id = budget_id, team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    selected_fabric_budget.delete()
    messages.success(request, "Fabric Budgets is deleted!!")
    return redirect('new_budget_view', id=budget_id)


@login_required
def create_wash_budget(request, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)

    if request.method == "POST":
        wash_form = wash_forms.ConsolidatedWashBudgetsNewForm(request.POST)
        if wash_form.is_valid():
            wash = wash_form.save(commit=False)
            # Optionally link this wash entry with the budget (if you have a relation)
            # wash.budget = budget

            numeric_fields = [
                'process_cost', 'd_crinkle', 'whisker', 'destroy',
                'sand_blasting', 'pp_spray', 'tagging', 'other', 'over_dye'
            ]
            for field in numeric_fields:
                value = getattr(wash, field)
                setattr(wash, field, value if value is not None else 0)
            wash.save()
            return JsonResponse({"status": "success"})
        else:
            return JsonResponse({"status": "error", "errors": wash_form.errors}, status=400)

    else:
        wash_form = wash_forms.ConsolidatedWashBudgetsNewForm()

        # Example: Filter base wash queryset to only show relevant ones for this budget
        wash_form.fields['consolidated_base_wash'].queryset = (
            wash_models.ConsolidatedBaseWashes.objects.filter(
                base_wash__budget_name__id=budget_id
            )
        )

    return render(
        request,
        "merchant_app/new_budget/new_budget_details.html",
        {"wash_form": wash_form, "budget": budget},
    )


@login_required
def wash_budget_delete_view(request, pk, id):
    wash_obj = get_object_or_404(wash_models.ConsolidatedWashBudgets, id=pk)
    try:
        selected_fabric_budget_item=files_models.BacklogBudgetCosting.objects.filter(item=int(pk),budget__id=id).delete()
    except ProtectedError as e:
        messages.error(request, "Cannot delete this budget item because it's being used in a PI breakdown.")
        return redirect('new_budget_view', id=id)
    wash_obj.delete()
    messages.success(request, "Wash budget deleted successfully.")
    return redirect('new_budget_view', id)


@login_required
def create_embroidery_budget(request, budget_id):
    budget = budget_models.BudgetNames.objects.get(id=budget_id)

    if request.method == "POST":
        form = embroidery_forms.ConsolidatedEmbroideryBudgetsForm(request.POST)
        if form.is_valid():
            embroidery = form.save(commit=False)

            # Ensure numeric fields are not None
            # embroidery.embroidery_cost = embroidery.embroidery_cost or 0

            embroidery.save()
            return JsonResponse({"status": "success"})
        else:
            return JsonResponse({"status": "error", "errors": form.errors}, status=400)

    else:
        form = embroidery_forms.ConsolidatedEmbroideryBudgetsForm()
        form.fields['consolidated_base_embroidery'].queryset = embroidery_models.ConsolidatedBaseEmbroideries.objects.filter(
            base_embroidery__budget_name__id=budget_id
        )

    return render(
        request,
        "merchant_app/new_budget/new_budget_details.html",
        {"form_embroidery": form, "budget": budget},
    )


@login_required
def embroidery_budget_delete_view(request, pk, id):
    embroidery_obj = get_object_or_404(embroidery_models.ConsolidatedEmbroideryBudgets, id=pk)
    try:
        selected_fabric_budget_item=files_models.BacklogBudgetCosting.objects.filter(item=int(pk),budget__id=id).delete()
    except ProtectedError as e:
        messages.error(request, "Cannot delete this budget item because it's being used in a PI breakdown.")
        return redirect('new_budget_view', id=id)
    embroidery_obj.delete()
    messages.success(request, "Embroidery budget deleted successfully.")
    return redirect('new_budget_view', id)


def add_print_budget_view(request, id):
    budget = get_object_or_404(budget_models.BudgetNames, id=id)

    if request.method == "POST":
        form = print_forms.PrintBudgetForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.print_cost = obj.print_cost or 0  # default to 0 if None
            obj.save()
            return JsonResponse({"status": "success"})
        else:
            # Return field-level errors
            errors = form.errors.as_json()
            return JsonResponse({"status": "error", "errors": errors}, status=400)
    else:
        form = print_forms.PrintBudgetForm()
        form.fields['consolidated_base_print'].queryset = (
            print_models.ConsolidatedBasePrints.objects.filter(base_print__budget_name__id=id)
        )

    return render(request, 'merchant_app/new_budget/new_budget_details.html', {
        'form_print': form,
        'budget': budget,
    })

@login_required
def print_budget_delete_view(request, pk, budget_id):

    print_obj = get_object_or_404(print_models.ConsolidatedPrintBudget, id=pk)
    try:
        selected_fabric_budget_item=files_models.BacklogBudgetCosting.objects.filter(item=int(pk),budget__id=budget_id).delete()
    except ProtectedError as e:
        messages.error(request, "Cannot delete this budget item because it's being used in a PI breakdown.")
        return redirect('new_budget_view', id=id)
    print_obj.delete()
    messages.success(request, "Print budget deleted successfully.")
    return redirect('new_budget_view', budget_id)

@login_required
def create_test_budget(request, budget_id):
    if request.method == "POST":
        form = print_forms.ConsolidatedTestBudgetForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.create_by_user = request.user
            obj.save()
            return JsonResponse({"status": "success"})
        else:
            return JsonResponse({"status": "error", "errors": form.errors}, status=400)
    else:
        form = print_forms.ConsolidatedTestBudgetForm()
        form.fields['base_test'].queryset = material_test_models.ConsolidatedBaseTests.objects.filter(budget__id=budget_id,consolidated_base_budget_test__isnull=True)
    
    return render(request, 'merchant_app/new_budget/new_budget_details.html', {
        'form_test': form,
        'budget_id': budget_id,
    })


@login_required
def consolidated_test_budget_delete(request, id, budget_id):
    test_budget = get_object_or_404(material_test_models.ConsolidatedTestBudget, id=id)
    # Optional: you can restrict deletion only if budget not submitted
    budget_obj = budget_models.BudgetNames.objects.get(id=budget_id)
    if budget_obj.budget_submit_status != 'not_submit':
        messages.error(request, "Cannot delete test budget after submission.")
        return redirect('new_budget_view', id=budget_id)
    try:
        selected_fabric_budget_item=files_models.BacklogBudgetCosting.objects.filter(item=int(id),budget__id=budget_id).delete()
    except ProtectedError as e:
        messages.error(request, "Cannot delete this budget item because it's being used in a PI breakdown.")
        return redirect('new_budget_view', id=budget_id)
    test_budget.delete()
    messages.success(request, "Test budget deleted successfully.")
    return redirect('new_budget_view', id=budget_id)


def get_wash_combined(request):
    base_wash_id = request.GET.get('base_wash_id')

    if not base_wash_id:
        return JsonResponse({'error': 'Missing base wash id'}, status=400)

    try:
        base_wash = wash_models.ConsolidatedBaseWashes.objects.get(id=base_wash_id)
    except wash_models.ConsolidatedBaseWashes.DoesNotExist:
        return JsonResponse({'error': 'Invalid base wash id'}, status=404)

    merged_washes = wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash=base_wash)
    wash_info=[]
    for wash_obj in merged_washes:
        style=wash_obj.consolidated_wash.style
        budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=wash_obj.consolidated_base_wash.budget.id,purchase_order__style=wash_obj.consolidated_wash.style)
        for item in budget_lot:
            temp = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.purchase_order.style,purchase_number__id=item.purchase_order.id).aggregate(Sum('quantity'))['quantity__sum']
            if temp is None:
                temp = 0
                total_gmt+=temp
        wash_info.append([wash_obj,style,temp,])
    # Example: render <option> list or a partial HTML table
    options_html = render_to_string('merchant_app/new_budget/wash_option_load.html', {
        'merged_washes': wash_info,
    })

    return JsonResponse({
        'status': 'success',
        'options_html': options_html,
        'total_gmt':base_wash.wash_qty_pc,
    })




def get_embroidery_combined(request):
    base_embroidery_id = request.GET.get('base_embroidery_id')
    if not base_embroidery_id:
        return JsonResponse({'status': 'error', 'message': 'Missing base_embroidery_id'}, status=400)

    try:
        base_emb = embroidery_models.ConsolidatedBaseEmbroideries.objects.get(id=base_embroidery_id)
    except embroidery_models.ConsolidatedBaseEmbroideries.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Invalid base_embroidery_id'}, status=404)

    merged_qs = embroidery_models.ConsolidatedMergedEmbroideries.objects.filter(consolidated_base_embroidery=base_emb)

    merged_info = []
    for merged in merged_qs:
        style = getattr(merged.consolidated_embroidery, 'style', None)  # adjust attr names
        total_lot = 0

        # get related BudgetPOS entries (adjust to your actual model & fields)
        budget_lots = budget_models.BudgetPOS.objects.filter(
            budget_name__id=base_emb.budget.id,
            purchase_order__style=style
        )

        # accumulate LotNumbers quantities for each PO
        for item in budget_lots:
            qty_sum = lot_number_models.LotNumbers.objects.filter(
                purchase_number__style=item.purchase_order.style,
                purchase_number__id=item.purchase_order.id
            ).aggregate(q_sum=Sum('quantity'))['q_sum'] or 0
            total_lot += qty_sum

        merged_info.append({
            'id': merged.id,
            'name': getattr(merged, 'embroidery_name', str(merged)),
            'style': style,
            'total_lot': total_lot,
            'cost_per_unit': getattr(merged.consolidated_embroidery, 'embroidery_cost', None),
        })

    options_html = render_to_string('merchant_app/new_budget/embroidery_option_load.html', {
        'merged_info': merged_info,
    }, request=request)

    return JsonResponse({
        'status': 'success',
        'options_html': options_html,
        'total_gmt': base_emb.gmt_qty,
        # 'merged_info': merged_info,
    })



def get_print_combined(request):
    base_print_id = request.GET.get('base_print_id')

    if not base_print_id:
        return JsonResponse({'error': 'Missing base print id'}, status=400)

    try:
        base_print = print_models.ConsolidatedBasePrints.objects.get(id=base_print_id)
    except print_models.ConsolidatedBasePrints.DoesNotExist:
        return JsonResponse({'error': 'Invalid base print id'}, status=404)

    merged_prints = print_models.ConsolidatedMergedPrints.objects.filter(consolidated_base_print=base_print)

    print_info = []
    for print_obj in merged_prints:
        style = print_obj.consolidated_print.style
        budget_lot = budget_models.BudgetPOS.objects.filter(
            budget_name__id=print_obj.consolidated_base_print.budget.id,
            purchase_order__style=style
        )
        for item in budget_lot:
            total_qty = lot_number_models.LotNumbers.objects.filter(
                purchase_number__style=item.purchase_order.style,
                purchase_number__id=item.purchase_order.id
            ).aggregate(Sum('quantity'))['quantity__sum'] or 0
        print_info.append([print_obj, style, total_qty])

    # Render your partial HTML template
    options_html = render_to_string('merchant_app/new_budget/print_option_load.html', {
        'merged_prints': print_info,
    })

    return JsonResponse({
        'status': 'success',
        'options_html': options_html,
        'total_gmt': base_print.gmt_qty,
    })

def get_test_combined(request):
    base_test_id = request.GET.get('base_test_id')

    if not base_test_id:
        return JsonResponse({'error': 'Missing base test id'}, status=400)

    try:
        base_test = material_test_models.ConsolidatedBaseTests.objects.get(id=base_test_id)
    except material_test_models.ConsolidatedBaseTests.DoesNotExist:
        return JsonResponse({'error': 'Invalid base test id'}, status=404)

    merged_tests = material_test_models.ConsolidatedMergedTests.objects.filter(consolidated_base_test=base_test)

    test_info = []
    for test_obj in merged_tests:
        print(base_test)
        style = test_obj.consolidated_test.style
        budget_lot = budget_models.BudgetPOS.objects.filter(
            budget_name__id=test_obj.consolidated_base_test.budget.id,
            purchase_order__style=style
        )
        for item in budget_lot:
            total_qty = lot_number_models.LotNumbers.objects.filter(
                purchase_number__style=item.purchase_order.style,
                purchase_number__id=item.purchase_order.id
            ).aggregate(Sum('quantity'))['quantity__sum'] or 0
        test_info.append([test_obj, style, total_qty])

    options_html = render_to_string('merchant_app/new_budget/test_option_load.html', {
        'merged_tests': test_info,
    })

    return JsonResponse({
        'status': 'success',
        'options_html': options_html,
        'total_gmt': base_test.gmt_qty,
    })


def new_fabric_budget_update_views(request,pk,id):
    fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.get(id=pk)
    fabric_id=fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric=fabric_obj.base_fabric).values_list('consolidated_fabric',flat=True)
    form=fabric_forms.FabricMaterialBudgetForm(instance=fabric_obj)
    form.fields['supplier'].queryset = supplier_models.Suppliers.objects.all().exclude(supplier_type__in=['accessories', 'wash'])
    if request.method=="POST":
        form=fabric_forms.FabricMaterialBudgetForm(request.POST,instance=fabric_obj)
        if form.is_valid():
            cost_per_unit=form.cleaned_data['cost_per_unit']
            fabric_models.FabricBudgets.objects.filter(id__in=list(fabric_id)).update(neotiated_price=cost_per_unit)
            fabric_obj.cost_per_unit=form.cleaned_data['cost_per_unit']
            fabric_obj.save()
            form.save()
            messages.success(request, "Fabric  Updated Successfully")
            return redirect('new_budget_view', id)

    context={
        'form':form,
    }
    return render(request, 'merchant_app/new_budget/fabric/update.html',context)


def new_accessory_budget_update_views(request,pk,id):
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
            return redirect('new_budget_view', id)

    context={
        'form':form,
    }
    return render(request, 'merchant_app/new_budget/accessory/update.html',context)


def new_update_consolidated_wash_budget(request, pk,id):
    instance = get_object_or_404(wash_models.ConsolidatedWashBudgets, pk=pk)
    if request.method == 'POST':
        form = wash_forms.ConsolidatedWashBudgetsForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "wash  Updated Successfully")
            return redirect('new_budget_view', id)
    else:
        form = wash_forms.ConsolidatedWashBudgetsForm(instance=instance)
        form.fields['plant'].queryset =supplier_models.Suppliers.objects.all().exclude(supplier_type__in=['accessories', 'fabrics'])
    context={
        'form':form,
        
    }
    return render(request, 'merchant_app/new_budget/wash/update.html',context)


def new_embroidery_consolidated_budget_update_views(request,pk,id):
    instance= get_object_or_404(embroidery_models.ConsolidatedEmbroideryBudgets,pk=pk)
    if request.method == "POST":
        form=embroidery_forms.ConsolidatedEmbroideryBudgetsUpdateForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Embroidery  Updated Successfully")
            return redirect('new_budget_view', id)
    else:
        form = embroidery_forms.ConsolidatedEmbroideryBudgetsUpdateForm(instance=instance)

    context={
        'form':form,
    }
    return render(request, 'merchant_app/new_budget/embroidery/update.html',context)


def new_print_consolidated_budget_update_views(request,pk,id):
    instance = get_object_or_404(print_models.ConsolidatedPrintBudget,pk=pk)
    if request.method == "POST":
        form=print_forms.PrintBudgetUpdateForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Print  Updated Successfully")
            return redirect('new_budget_view', id)
    else:
        form=print_forms.PrintBudgetUpdateForm(instance=instance)

    context={
        'form':form,
    }
    return render(request, 'merchant_app/new_budget/print/update.html',context)
def new_test_consolidated_budget_update_views(request,pk,id):
    instance = get_object_or_404(material_test_models.ConsolidatedTestBudget,pk=pk)
    if request.method == "POST":
        form=print_forms.ConsolidatedTestBudgetUpdateForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Test  Updated Successfully")
            return redirect('new_budget_view', id)
    else:
        form=print_forms.ConsolidatedTestBudgetUpdateForm(instance=instance)

    context={
        'form':form,
    }
    return render(request, 'merchant_app/new_budget/test/update.html',context)


def consumption_budget_revised(request,pk):
    budget=budget_models.BudgetNames.objects.get(id=pk)
    fabric_obj=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id=pk)
    for fabric in fabric_obj:
        fabric_list = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric = fabric.base_fabric)
        consumption = 0
        gmt_qty = 0
        wastage = 0
        casting_unit = fabric_unit_models.FabricUnits.objects.all()
        base_unit = fabric_unit_models.FabricUnits.objects.get(is_base_unit=True)
        required_qty=0

        for item in fabric_list:
             
             consumption_unit = item.consolidated_fabric.fabric.fabric.unit
             budgtted_unit = fabric.converted_unit
             converted_cost_per_unit = float(fabric.cost_per_unit)/global_function.fabric_unit_conversion(1,budgtted_unit,consumption_unit)
            #  print('converted_cost_per_unit',fabric,converted_cost_per_unit)
             try:
                fabric_obj=fabric_models.FabricBudgets.objects.get(id=item.consolidated_fabric.id)
                fabric_obj.neotiated_price=converted_cost_per_unit
                fabric_obj.save()
             except:
                 pass
             purchase_orders = list(budget_models.BudgetPOS.objects.filter(budget_name = fabric.base_fabric.base_fabric.budget_name).values_list('purchase_order', flat=True))
            #  item.consolidated_fabric.neotiated_price=fabric.cost_per_unit
            #  item.save()
             temp_gmt=lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_fabric.fabric.style,purchase_number__id__in = purchase_orders).aggregate(Sum('quantity'))['quantity__sum'] or 0
             gmt_qty = temp_gmt
             from_unit = item.consolidated_fabric .fabric.fabric.unit
             wastage += global_function. fabric_unit_conversion((item.consolidated_fabric.negotiated_consumption*(item.consolidated_fabric.negotiated_wastage/100))*gmt_qty,from_unit,base_unit)
             consumption += global_function. fabric_unit_conversion(item.consolidated_fabric.negotiated_consumption*gmt_qty,from_unit,base_unit)
        required_qty=consumption+wastage
        try:
            converted_required_qty= global_function.fabric_unit_conversion(required_qty,base_unit,fabric.converted_unit)
        except:
            converted_required_qty=0
        fabric.booking_quantity=converted_required_qty
        fabric.save()
    mismatch_messages = []
    accessory_obj=accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name__id=pk)
    for accessory in accessory_obj:
        # print('accessory',accessory)
        # print('fabric',fabric,'required_qty',required_qty)
        accessory_list = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory = accessory.base_accessory)
        
        consumption = 0
        total_gmt_qty = 0
        wastage = 0
        casting_unit = accessory_unit_models.AccessoryUnits.objects.filter(type= accessory.base_accessory.base_accessory.item.unit_type)

        try:
            base_unit = accessory_unit_models.AccessoryUnitTypes.objects.get(id = accessory.base_accessory.base_accessory.item.unit_type.id)

        except:
            base_unit = 0           
            pass 
        total_value=0
        # print('aaaaaad',base_unit.type)
        count = 0
        for item in accessory_list:
            consumption_unit = item.consolidated_accessories.accessory.accessory.unit
            acc_type = item.consolidated_accessories.accessory.accessory.unit.type
            budgtted_unit = accessory.converted_unit
            converted_cost_per_unit = float(accessory.cost_per_unit)/global_function.accessory_unit_converion(1,budgtted_unit,consumption_unit,acc_type)
            # print('converted_cost_per_unit',accessory,converted_cost_per_unit)
            try:
                acc=accessory_models.AccessoryBudgets.objects.get(id=item.consolidated_accessories.id)
                acc.negotiated_price=converted_cost_per_unit
                acc.save() 
            except:
                pass
            count+=1
            purchase_orders = list(budget_models.BudgetPOS.objects.filter(budget_name = accessory.base_accessory.base_accessory.budget_name).values_list('purchase_order', flat=True))
            
            gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style,purchase_number__id__in = purchase_orders).aggregate(Sum('quantity'))['quantity__sum'] or 0
            total_gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style,purchase_number__id__in = purchase_orders).aggregate(Sum('quantity'))['quantity__sum'] or 0
            from_unit = item.consolidated_accessories.accessory.accessory.unit            
            to_unit = item.consolidated_accessories.item.unit_type.base_unit
            acc_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = item.consolidated_accessories.item.unit_type.id)
            # print("ITEM Late Check", item.consolidated_accessories,"from_unit",from_unit, 'To unit',to_unit)
            wastage += global_function. accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(item.consolidated_accessories.negotiated_wastage/100))*gmt_qty,from_unit,to_unit,acc_type)
            consumption += global_function. accessory_unit_converion(item.consolidated_accessories.negotiated_consumption*gmt_qty,from_unit,to_unit,acc_type) or 0
            total_value+=item.consolidated_accessories.total_cost*gmt_qty
        required_qty=consumption+wastage
        try:
            converted_required=global_function.accessory_unit_converion(required_qty, base_unit.base_unit,accessory.converted_unit,base_unit)
        except:
            converted_required=0
        accessory.booking_quantity=converted_required
        accessory.save()
        if round(total_value,2) != round(accessory.total_cost,2):
            mismatch_messages.append(
            f"{accessory} → Budgeted: {round(accessory.total_cost,2)} | Calculated: {round(total_value, 2)}"
        )
        # cm_costing_obj=
    unique_style_list = budget_models.Budgets.objects.filter(budget_name__id = pk).values_list('style__id', flat=True)
    unique_style_list = list(set(unique_style_list))
    cm_in_budget = cm_models.ConsolidatedMergedCMs.objects.filter(consolidated_base_cm__budget__id=pk).values('consolidated_cm')
    unmerged_cm  =cm_models.CMCosts.objects.filter(style__id__in = unique_style_list).exclude(id__in=cm_in_budget)
    # cm_models.CMCosts.objects.filter(consolidated_cost_cm__isnull = True, )

    for item in unmerged_cm:
        base = cm_models.ConsolidatedBaseCMs.objects.create(base_cm = item, budget_id=budget.id)
        cm_models.ConsolidatedMergedCMs.objects.create(consolidated_base_cm = base, consolidated_cm = item)

    base_cm_obj=cm_models.ConsolidatedBaseCMs.objects.filter(budget__id=pk)
    for cm in base_cm_obj:
        if cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm=cm).exists():
            cm_models.ConsolidatedCMBudgets.objects.filter(consolidated_base_cm=cm).update(smv=cm.base_cm.smv,efficiency=cm.base_cm.efficiency,number_of_machine=cm.base_cm.number_of_machine,man_power=cm.base_cm.man_power,target_production_per_minute=cm.base_cm.target_production_per_minute,machine_cost_per_minute=cm.base_cm.machine_cost_per_minute,others=cm.base_cm.others)
        else:
            cm_models.ConsolidatedCMBudgets.objects.create(consolidated_base_cm=cm,smv=cm.base_cm.smv,efficiency=cm.base_cm.efficiency,number_of_machine=cm.base_cm.number_of_machine,man_power=cm.base_cm.man_power,target_production_per_minute=cm.base_cm.target_production_per_minute,machine_cost_per_minute=cm.base_cm.machine_cost_per_minute,others=cm.base_cm.others)            
    budget_summary=new_budget_summary(pk)
    grand_total_cm_saving=budget_summary['grand_total_cm_saving']
    budget.cm_saving=grand_total_cm_saving
    budget.save()
        # print('ac',accessory,required_qty)

        # return {
        #     'consumption':consumption,
        #     'base_unit':base_unit,
        #     'gmt_qty':total_gmt_qty,
        #     'casting_unit':casting_unit,
        #     'wastage':wastage,
        #     'required_qty':consumption+wastage
        # }
    if mismatch_messages:
        msg_text = "<br>".join(mismatch_messages)  # line break in HTML
        messages.warning(request, msg_text)
    return redirect('new_budget_view', id=pk)


def fabric_budget_negotiated_consumption_update(request):
    if request.method == "POST":
        fabric_id = request.POST.get("fabric_id")
        consumption = request.POST.get("negotiated_consumption")
        wastage = request.POST.get("negotiated_wastage")

        obj = fabric_models.FabricBudgets.objects.get(id=fabric_id)
        obj.negotiated_consumption = float(consumption)
        obj.negotiated_wastage = float(wastage)
        obj.neotiated_price=obj.neotiated_price
        obj.save()

        messages.success(request, "Fabric budget updated successfully")
        return redirect(request.META.get("HTTP_REFERER"))
    
def accessory_budget_negotiated_consumption_update(request):


    if request.method == "POST":
        id=request.POST.get("acc_item_id")
        print('asharful',id)
        obj = get_object_or_404(accessory_models.AccessoryBudgets, id=id)
        obj.negotiated_consumption = float(request.POST.get("negotiated_consumption"))
        obj.negotiated_wastage = float(request.POST.get("negotiated_wastage"))
        obj.negotiated_price=obj.negotiated_price
        obj.save()

        return redirect('merchant_budget_style_wise_preview',budget_id=obj.budget_name.id,style_id=obj.accessory.style.id)

def load_grand_fabric_cost(request, budget_id):
    fabric_budget_cost=fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name__id=budget_id)
    grand_cost=sum(a.total_cost for a in fabric_budget_cost)

    return JsonResponse({
        "grand_cost": round(grand_cost, 3)
    })
def load_grand_accessory_cost(request, budget_id):
    accessory_budget_cost=accessory_models.ConsolidatedAccessoryBudgets.objects.filter( base_accessory__base_accessory__budget_name__id=budget_id)
    grand_cost=sum(a.total_cost for a in accessory_budget_cost)

    return JsonResponse({
        "grand_cost": round(grand_cost, 3)
    })
def load_grand_wash_cost(request, budget_id):
    wash_budget_cost=wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget__id=budget_id)

    grand_cost=sum(a.total_price for a in wash_budget_cost)

    return JsonResponse({
        "grand_cost": round(grand_cost, 3)
    })
def load_grand_embroidery_cost(request, budget_id):
    embroidery_budget_cost=embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget__id=budget_id)
    grand_cost=sum(a.total_price for a in embroidery_budget_cost)

    return JsonResponse({
        "grand_cost": round(grand_cost, 3)
    })
def load_grand_print_cost(request, budget_id):
    total_print_cost_budget=print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget__id=budget_id)
    grand_cost=sum(a.total_price for a in total_print_cost_budget)

    return JsonResponse({
        "grand_cost": round(grand_cost, 3)
    })