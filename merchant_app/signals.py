from time import time


from django.db.models.signals import post_save,post_delete,pre_save
from django.dispatch import receiver
import re
#from datetime import datetime, timedelta
import datetime
from .models import style_models,quotations_models,fabric_models,purchase_order_models,accessory_models,cm_models,commercial_and_other_models,embroidery_models, print_models,wash_models,material_test_models,terms_condition_models,budget_models,wash_models,print_models,embroidery_models,export_request_models
from .views import global_function
from django.core.exceptions import ValidationError
from django.db import transaction
from sample_app.middleware import sample_middleware
from commercial_app.models import export_models
from f_nd_b_app.models import f_nd_b_export_request_models
@receiver(post_save, sender = 'merchant_app.QuotationStyles')
def costing_adjustment(sender, instance, created, **kwargs):
    if not created:
        # print("Test Signal At merchant app")
        if instance.quotation_adjustment_submit_status=='Approved':
            print("INSTANCE IS WORKING : ", instance)
            request = request = kwargs.get('request', None)

            # if purchase_order_models.PurchaseOrders.objects.filter(style=instance.style).exists() is not True:
            # fabric_models.FabricsCostings.objects.filter(style__id=instance.style.id).delete()
            # accessory_models.AccessoryCostings.objects.filter(style__id=instance.style.id).delete()
            # wash_models.WashingCosts.objects.filter(style__id=instance.style.id).delete()

            # cm_models.CMCosts.objects.filter(style__id=instance.style.id).delete()
            # commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style__id=instance.style.id).delete()
            # embroidery_models.EmbroideryCosts.objects.filter(style__id =instance.style.id).delete()
            # print_models.PrintCosts .objects.filter(style__id=instance.style.id).delete()
            # fabric_models.FabricMaterials.objects.filter(style__id=instance.style.id).delete()
            # accessory_models.AccesoriesMaterials.objects.filter(style__id=instance.style.id).delete()   
            # wash_models.Washings.objects.filter(style__id=instance.style.id).delete()

            
            # embroidery_models.Embroideries.objects.filter(style__id =instance.style.id).delete()
            # print_models.Prints .objects.filter(style__id=instance.style.id).delete()
            # material_test_models.MaterialTestCosts.objects.filter(style__id=instance.style.id).delete()
            # style = style_models.Styles.objects.filter(id=instance.style_id).delete()
            # print("Style Number Deleted ", style, "Style ID ",instance.style_id)

            #create Style:
            try:
                with transaction.atomic():
                    get_style= quotations_models.QuotationStyles.objects.get(id=instance.id)
                

                    
                    adjusted_style = style_models.Styles.objects.get(id=instance.style.id)
                    if adjusted_style.mode_of_price != "CM" or adjusted_style.mode_of_price != "CMPTW":
                            adjusted_style=style_models.Styles.objects.filter(id=instance.style.id).update(entry_provider_user=get_style.entry_provider_user,style_number=get_style.style_number,mode_of_price=get_style.mode_of_price,style_description=get_style.style_description,season=get_style.season,brand=get_style.brand,buyer=get_style.buyer,ex_factory=get_style.ex_factory,inquiry_recevie_date=get_style.inquiry_recevie_date,buyer_target_price=get_style.buyer_target_price,revised_date=get_style.revised_date,factory=get_style.factory,remarks=get_style.remarks,agent=get_style.agent,consumption=get_style.consumption,minimarker=get_style.minimarker,techpack=get_style.techpack,is_user_lock=get_style.is_user_lock,original_sample_recevied_status=get_style.original_sample_recevied_status,sample_approval_status=get_style.sample_approval_status,sample_submit_status=get_style.sample_submit_status,costing_submit_status=get_style.costing_submit_status,costing_approval_status=get_style.costing_approval_status,budget_approval_status=get_style.budget_approval_status,costing_rejection_comment=get_style.costing_rejection_comment,is_lock=get_style.is_lock,is_material_submit=get_style.is_material_submit,is_cost_submit_status='Approved',team=get_style.team,mother_organization=get_style.mother_organization,sister_organization=get_style.sister_organization,branch=get_style.branch,department=get_style.department,year=get_style.year,production_factory=get_style.production_factory ,approx_quantity=get_style.approx_quantity,moq=get_style.moq,spec_sheet=get_style.spec_sheet,folding_method=get_style.folding_method)
                        
                            adjusted_style = style_models.Styles.objects.get(id=instance.style.id)
                            
                            fabric_list=quotations_models.QuotationFabrics.objects.filter(style=get_style)
                            fabric_models.FabricsCostings.objects.filter(style=adjusted_style).delete()
                            fabric_models.FabricMaterials.objects.filter(style=adjusted_style).delete()
                            for fabric in fabric_list:
                    
                                fabric_material=fabric_models.FabricMaterials.objects.create(fabric_application=fabric.fabric_application,style=adjusted_style,fabric=fabric.fabric,mill_name=fabric.mill_name,mill_type=fabric.mill_type,mill_origin=fabric.mill_origin,cuttable_width=fabric.cuttable_width,unit=fabric.unit,consumption=fabric.consumption,wastage=fabric.wastage,created_by_employee=fabric.created_by_employee,updated_by_user=fabric.updated_by_user,mother_organization=fabric.mother_organization,sister_organization=fabric.sister_organization,branch=fabric.branch,department=fabric.department)

                                fabric_cost = fabric_models.FabricsCostings.objects.create(style=adjusted_style,fabric=fabric_material,cost_per_unit=fabric.cost_per_unit,created_by_employee=fabric.created_by_employee,updated_by_user=fabric.updated_by_user,mother_organization=fabric.mother_organization,sister_organization=fabric.sister_organization,branch=fabric.branch,department=fabric.department)
                        


                            accesories_list=quotations_models.QuotationAccesories.objects.filter(style=get_style)

                            accessory_models.AccessoryCostings.objects.filter(style=adjusted_style).delete()
                            accessory_models.AccesoriesMaterials.objects.filter(style=adjusted_style).delete() 
                            for accessories in accesories_list:
                            
                                    accesory_materials=accessory_models.AccesoriesMaterials.objects.create(
                                            style=adjusted_style,accesory=accessories.accesory,supplier=accessories.supplier,supplier_type=accessories.supplier_type,supplier_origin=accessories.supplier_origin,material_description=accessories.material_description,unit=accessories.unit,consumption=accessories.consumption,wastage=accessories.wastage,created_by_employee=accessories.created_by_employee,create_by_user=accessories.create_by_user,updated_by_user=accessories.updated_by_user,department=accessories.department,mother_organization=accessories.mother_organization,sister_organization=accessories.sister_organization,branch=accessories.branch
                                        )
                                    accessory_cost = accessory_models.AccessoryCostings.objects.create(style = adjusted_style,accessory = accesory_materials,cost_per_unit=accessories.cost_per_unit,created_by_employee=accessories.created_by_employee,create_by_user=accessories.create_by_user,updated_by_user=accessories.updated_by_user,department=accessories.department,mother_organization=accessories.mother_organization,sister_organization=accessories.sister_organization,branch=accessories.branch)
                                
                            wash_models.WashingCosts.objects.filter(style = adjusted_style).delete()
                            wash_models.Washings.objects.filter(style = adjusted_style).delete()
                            if quotations_models.QuotationWashings.objects.filter(style=get_style).exists():

                                quotation_wash=quotations_models.QuotationWashings.objects.get(style=get_style)
                    
                                wash_material=wash_models.Washings.objects.create(
                                        style=adjusted_style,name=quotation_wash.name,plant_type=quotation_wash.plant_type,plant_origin=quotation_wash.plant_origin,process_details=quotation_wash.process_details,created_by_employee=quotation_wash.created_by_employee,create_by_user=quotation_wash.create_by_user,updated_bye_employee=quotation_wash.updated_by_employee,updated_by_user=quotation_wash.updated_by_user,department=quotation_wash.department,mother_organization=quotation_wash.mother_organization,sister_organization=quotation_wash.sister_organization,branch=quotation_wash.branch
                                    )
                                wash_cost = wash_models.WashingCosts.objects.create( style=adjusted_style,washing=wash_material,process_cost=quotation_wash.process_cost,d_crinkle=quotation_wash.d_crinkle,whisker=quotation_wash.whisker,destroy=quotation_wash.destroy,sand_blasting=quotation_wash.sand_blasting,pp_spray=quotation_wash.pp_spray,tagging=quotation_wash.tagging,other=quotation_wash.other,over_dye=quotation_wash.over_dye,created_by_employee=wash_material.created_by_employee,create_by_user=wash_material.create_by_user,updated_bye_employee=wash_material.updated_bye_employee,updated_by_user=wash_material.updated_by_user,department=wash_material.department,mother_organization=wash_material.mother_organization,sister_organization=wash_material.sister_organization,branch=wash_material.branch)

                    
                                            
                                    
                            print_models.PrintCosts.objects.filter(style=adjusted_style).delete()
                            print_models.Prints.objects.filter(style=adjusted_style).delete()
                            print_list=quotations_models.QuotationPrints.objects.filter(style__id=get_style.id)
                            if quotations_models.QuotationPrints.objects.filter(style__id=get_style.id).exists():
                                for item in print_list:
                                    
                                    print_material=print_models.Prints.objects.create(
                                        style=adjusted_style,name=item.name,process_details=item.process_details,created_by_employee=item.created_by_employee,create_by_user=item.create_by_user,updated_by_user=item.updated_by_user,department=item.department,mother_organization=item.mother_organization,sister_organization=item.sister_organization,branch=item.branch
                                    )

                                    print_cost = print_models.PrintCosts.objects.create(style =adjusted_style, print_object =
                                            print_material, created_by_employee=print_material.created_by_employee,create_by_user=print_material.create_by_user,updated_bye_employee=print_material.updated_bye_employee,updated_by_user=print_material.updated_by_user,department=print_material.department,mother_organization=print_material.mother_organization,sister_organization=print_material.sister_organization,branch=print_material.branch,print_cost=item.print_cost)

                        
                            cm_models.CMCosts.objects.filter(style=adjusted_style).delete()
                            if quotations_models.QuotationCM.objects.filter(style__id=get_style.id).exists():
                                cm_list=quotations_models.QuotationCM.objects.filter(style__id=get_style.id)
                                for cm in cm_list:
                                
                                            quotation_cm=cm_models.CMCosts.objects.create(
                                                style=adjusted_style,smv=cm.smv,efficiency=cm.efficiency,number_of_machine=cm.number_of_machine,man_power=cm.man_power,
                                                target_production_per_minute=cm.target_production_per_minute,
                                                machine_cost_per_minute=cm.machine_cost_per_minute,
                                                others=cm.others,total_cost_per_gmts=cm.total_cost_per_gmts,
                                                created_by_employee=cm.created_by_employee,create_by_user=cm.create_by_user,
                                                updated_by_user=cm.updated_by_user,
                                                department=cm.department,mother_organization=cm.mother_organization,sister_organization=cm.sister_organization,branch=cm.branch
                                            )
                            
                                
                            commercial_and_other_models.CommercialAndOtherCostings.objects.filter(style=adjusted_style).delete()
                            if quotations_models.QuotationCommercialAndOther.objects.filter(style__id=get_style.id).exists():
                                    
                                CommercialAndOther_list=quotations_models.QuotationCommercialAndOther.objects.filter(style__id=get_style.id)
                                for commercial in CommercialAndOther_list:
                                        
                                            quotation_commercial=commercial_and_other_models.CommercialAndOtherCostings.objects.create(
                                                style=adjusted_style,agent_commision1=commercial.agent_commision1,agent_commision1_is_percent=commercial.agent_commision1_is_percent,agent_commision2=commercial.agent_commision2,agent_commision2_is_percent=commercial.agent_commision2_is_percent,commercial_cost=commercial.commercial_cost,commercial_cost_is_percent=commercial.commercial_cost_is_percent,profit_margin=commercial.profit_margin,profit_margin_is_percent=commercial.profit_margin_is_percent,freight=commercial.freight,insurance=commercial.insurance,duty=commercial.duty,duty_is_percent=commercial.duty_is_percent,remarks=commercial.remarks,others=commercial.others,courier_cost=commercial.courier_cost,created_by_employee=commercial.created_by_employee,create_by_user=commercial.create_by_user,updated_by_user=commercial.updated_by_user,department=commercial.department,mother_organization=commercial.mother_organization,sister_organization=commercial.sister_organization,branch=commercial.branch
                                            )
                        
                                
                            embroidery_models.EmbroideryCosts.objects.filter(style=adjusted_style).delete()    
                                
                            embroidery_models.Embroideries.objects.filter(style=adjusted_style).delete()    
                            if quotations_models.QuotationEmbroideries.objects.filter(style__id=get_style.id).exists():         
                                embroideries_list=quotations_models.QuotationEmbroideries.objects.filter(style__id=get_style.id)
                                for embroideries in embroideries_list:
                                        
                                        embroidery_materials= embroidery_models .Embroideries.objects.create(
                                            style=adjusted_style,name=embroideries.name,process_details=embroideries.process_details,created_by_employee=embroideries.created_by_employee,create_by_user=embroideries.create_by_user,updated_bye_employee=embroideries.updated_bye_employee,updated_by_user=embroideries.updated_by_user,
                                            department=embroideries.department,mother_organization=embroideries.mother_organization,sister_organization=embroideries.sister_organization,branch=embroideries.branch,
                                        )
                                        embroidary_cost = embroidery_models.EmbroideryCosts.objects.create(style = adjusted_style, embroidery=embroidery_materials, embroidery_cost = embroideries.embroidery_cost,created_by_employee=embroideries.created_by_employee,create_by_user=embroideries.create_by_user,updated_bye_employee=embroideries.updated_bye_employee,updated_by_user=embroideries.updated_by_user, department=embroideries.department,mother_organization=embroideries.mother_organization,sister_organization=embroideries.sister_organization,branch=embroideries.branch)
                        
                            
                            material_test_models.MaterialTestCosts.objects.filter(style=adjusted_style).delete()  
                            if quotations_models.QuotationMaterialTests.objects.filter(style__id=get_style.id).exists():
                                material_test_list=quotations_models.QuotationMaterialTests.objects.filter(style__id=get_style.id)             
                                for test in material_test_list:
                                        
                                            quotation_material_test=material_test_models.MaterialTestCosts.objects.create(
                                                style=adjusted_style,fabric_test_description=test.fabric_test_description,
                                                fabric_test_cost = test.fabric_test_cost, trim_test_description=test. trim_test_description,
                                                trim_test_cost=test.trim_test_cost,thread_test_description=test.thread_test_description,
                                                wash_test_description=test.wash_test_description,wash_test_cost=test.wash_test_cost,embroidery_test_description=test.embroidery_test_description,embroidery_test_cost=test.embroidery_test_cost,print_test_description=test.print_test_description,print_test_cost=test.print_test_cost,created_by_employee=test.created_by_employee,create_by_user=test.create_by_user,mother_organization=test.mother_organization,sister_organization=test.sister_organization

                                            )
                        
                                
                                    


                            # style= style_models.Styles.objects.filter(id = instance.style.id)
                            # style_models.Styles.objects.update(entry_provider_user=instance.entry_provider_user,style_number=instance.style_number,mode_of_price=instance.mode_of_price,style_description=instance.style_description,season=instance.season,brand=instance.brand, buyer=instance.buyer,ex_factory =instance.ex_factory,inquiry_recevie_date=instance.inquiry_recevie_date,buyer_target_price=instance.buyer_target_price,factory =instance.factory,remarks=instance.remarks,agent=instance.agent, consumption=instance.consumption, minimarker=instance.minimarker,techpack=instance.techpack,original_sample_recevied_status=instance.original_sample_recevied_status,year=instance.year,production_factory=instance.production_factory,approx_quantity=instance.approx_quantity,moq=instance.moq,spec_sheet=instance.spec_sheet, folding_method=instance.folding_method)

                            # fabric_models.FabricsCostings.objects.filter(style=style).delete()
                            # fabric_models.FabricMaterials.objects.filter(style=style).delete()

                            # quotation_fabrics = quotations_models.QuotationFabrics.objects.filter()


                            # fabric_quotation=quotations_models.QuotationFabrics.objects.create(fabric_application=fabric.fabric_application,style=quotations_style,fabric=fabric.fabric,mill_name=fabric.mill_name,mill_type=fabric.mill_type,mill_origin=fabric.mill_origin,cuttable_width=fabric.cuttable_width,unit=fabric.unit,consumption=fabric.consumption,wastage=fabric.wastage,created_by_employee=fabric.created_by_employee,create_by_user=request.user,updated_by_user=fabric.updated_by_user,mother_organization=fabric.mother_organization,sister_organization=fabric.sister_organization,branch=fabric.branch,department=fabric.department,cost_per_unit=fabric_cost.cost_per_unit)
                            # # fabric_cost=fabric_models.FabricsCostings.objects.get(fabric__id=fabric.id,style__id=get_style.id)


                            # # quotation_fabrics = quotations_models.QuotationFabrics.objects.filte

                    else :
                        raise ValidationError("CM and CMPTW Quotation can not be adjusted")
            except Exception as e:
                 raise ValidationError("Costing is not adjuted.Error is {}".format(e))
            



# @receiver(post_save, sender = 'merchant_app.ConsolidatedFabricBudgets')
# def cmptw_initial_costing_adjustment_fabric(sender, instance, created, **kwargs):
#     if  created:
#         if instance.base_fabric.base_fabric.budget_name.mode_of_price =='cm' or  instance.base_fabric.base_fabric.budget_name.mode_of_price =='cmptw':

#             merged_fabrics = fabric_models.ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric=instance.base_fabric)
#             for item in merged_fabrics:
#                 consumption_unit = item.consolidated_fabric.fabric.fabric.unit
#                 budgtted_unit = instance.converted_unit
#                 print("Budget Cost",instance.cost_per_unit)
#                 print("Budget budgtted_unit",budgtted_unit)
#                 print("Budget consumption_unit",consumption_unit)
#                 converted_cost_per_unit = float(instance.cost_per_unit)/global_function.fabric_unit_conversion(1,budgtted_unit,consumption_unit)
#                 budget_object = item.consolidated_fabric
#                 budget_object.neotiated_price = converted_cost_per_unit
#                 budget_object.is_negotiated_price_updated = True
#                 budget_object.save()
#                 costing_object= item.consolidated_fabric.fabric
#                 costing_object.cost_per_unit = converted_cost_per_unit
#                 costing_object.save()

# @receiver(post_save, sender = 'merchant_app.ConsolidatedAccessoryBudgets')
# def cmptw_initial_costing_adjustment_accessory(sender, instance, created, **kwargs):
#     if  created:
#         if instance.base_accessory.base_accessory.budget_name.mode_of_price =='cm' or  instance.base_accessory.base_accessory.budget_name.mode_of_price =='cmptw':
#             merged_accessory = accessory_models.ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=instance.base_accessory)
#             for item in merged_accessory:
#                 consumption_unit = item.consolidated_accessories.accessory.accessory.unit
#                 acc_type = item.consolidated_accessories.accessory.accessory.unit.type
#                 budgtted_unit = instance.converted_unit
            
                
#                 converted_cost_per_unit = float(instance.cost_per_unit)/global_function.accessory_unit_converion(1,budgtted_unit,consumption_unit,acc_type)
#                 budget_object = item.consolidated_accessories
#                 budget_object.negotiated_price = converted_cost_per_unit
#                 budget_object.is_negotiated_price_updated = True
#                 budget_object.save()
#                 costing_object= item.consolidated_accessories.accessory
#                 costing_object.cost_per_unit = converted_cost_per_unit
#                 costing_object.save()     

# @receiver(post_save, sender = 'merchant_app.ConsolidatedWashBudgets')
# def cmptw_initial_costing_adjustment_wash(sender, instance, created, **kwargs):
#     if  created:
#         if instance.consolidated_base_wash.budget.mode_of_price =='cm' or instance.consolidated_base_wash.budget.mode_of_price =='cmptw':
        
#             merged_wash = wash_models.ConsolidatedMergedWashes.objects.filter(consolidated_base_wash=instance.consolidated_base_wash)
#             for item in merged_wash:
#                 wash_cost_obj = item.consolidated_wash
#                 wash_cost_obj.process_cost = instance.process_cost
#                 wash_cost_obj.d_crinkle= instance.d_crinkle
#                 wash_cost_obj.whisker= instance.whisker
#                 wash_cost_obj.destroy= instance.destroy 
#                 wash_cost_obj.sand_blasting= instance.sand_blasting
#                 wash_cost_obj.pp_spray= instance.pp_spray
#                 wash_cost_obj.tagging= instance.tagging
#                 wash_cost_obj.other= instance.other
#                 wash_cost_obj.over_dye = instance.over_dye
#                 wash_cost_obj.save()

# @receiver(post_save, sender = 'merchant_app.ConsolidatedEmbroideryBudgets')
# def cmptw_initial_costing_adjustment_embroidery(sender, instance, created, **kwargs):
#     if  created:
#         if instance.consolidated_base_embroidery.budget.mode_of_price =='cm' or instance.consolidated_base_embroidery.budget.mode_of_price =='cmptw':
            
#             merged_embroidery = embroidery_models.ConsolidatedMergedEmbroideries.objects.filter(consolidated_base_embroidery=instance.consolidated_base_embroidery)
#             for item in merged_embroidery:
#                 cost_obj = item.consolidated_embroidery
#                 cost_obj.embroidery_cost = instance.embroidery_cost
#                 cost_obj.save()


# @receiver(post_save, sender = 'merchant_app.ConsolidatedPrintBudget')
# def cmptw_initial_costing_adjustment_print(sender, instance, created, **kwargs):
#     if  created:
#         if instance.consolidated_base_print.budget.mode_of_price =='cm' or instance.consolidated_base_print.budget.mode_of_price =='cmptw':
        
#             merged_print = print_models.ConsolidatedMergedPrints.objects.filter(consolidated_base_print=instance.consolidated_base_print)
#             for item in merged_print:
#                 cost_obj = item.consolidated_print
#                 cost_obj.print_cost = instance.print_cost
#                 cost_obj.save()


# @receiver(post_save, sender = 'merchant_app.ConsolidatedTestBudget')

# def cmptw_initial_costing_adjustment_test(sender, instance, created, **kwargs):
#     if  created:
#         if instance.base_test.budget.mode_of_price =='cm' or instance.base_test.budget.mode_of_price =='cmptw':
        
#             merged_test = material_test_models.ConsolidatedMergedTests.objects.filter(consolidated_base_test=instance.base_test)
#             for item in merged_test:
#                 cost_obj = item.consolidated_test
#                 cost_obj.fabric_test_description = instance.fabric_test_description
#                 cost_obj.fabric_test_cost = instance.fabric_test_cost
#                 cost_obj.trim_test_description = instance.trim_test_description
#                 cost_obj.trim_test_cost = instance.trim_test_cost
#                 cost_obj.thread_test_description = instance.thread_test_description
#                 cost_obj.thread_test_cost = instance.thread_test_cost
#                 cost_obj.wash_test_description = instance.wash_test_description
#                 cost_obj.wash_test_cost = instance.wash_test_cost
#                 cost_obj.embroidery_test_description = instance.embroidery_test_description
#                 cost_obj.embroidery_test_cost = instance.embroidery_test_cost
#                 cost_obj.print_test_description = instance.print_test_description
#                 cost_obj.print_test_cost = instance.print_test_cost
#                 cost_obj.save()


# @receiver(post_save, sender = 'merchant_app.ConsolidatedCommercialBudgets')
# def cmptw_initial_costing_adjustment_commercial(sender, instance, created, **kwargs):
    
#         if instance.budget_style.budget_name.mode_of_price =='cm' or instance.budget_style.budget_name.mode_of_price =='cmptw':
#             if  created:
#                 commercial_and_others = commercial_and_other_models.CommercialAndOtherCostings.objects.get(style=instance.budget_style.style)
#                 commercial_and_others.agent_commision1 = instance.agent_commision1
#                 commercial_and_others.agent_commision1_is_percent = instance.agent_commision1_is_percent
                
#                 commercial_and_others.agent_commision2_is_percent = instance.agent_commision2_is_percent
#                 commercial_and_others.commercial_cost_is_percent = instance.commercial_cost_is_percent
#                 commercial_and_others.profit_margin_is_percent = instance.profit_margin_is_percent
#                 commercial_and_others.remarks = instance.remarks
#                 commercial_and_others.courier_cost = instance. courier_cost

#                 commercial_and_others.agent_commision2 = instance.agent_commision2
#                 commercial_and_others.commercial_cost = instance.commercial_cost
#                 commercial_and_others.profit_margin = instance.profit_margin
#                 commercial_and_others.freight =  instance.freight
#                 commercial_and_others.insurance =  instance.insurance
#                 commercial_and_others.duty = instance.duty 
#                 commercial_and_others.others = instance.others 
#                 commercial_and_others.save()
#             else:
#                 commercial_and_others = commercial_and_other_models.CommercialAndOtherCostings.objects.get(style=instance.budget_style.style)
#                 commercial_and_others.agent_commision1 = instance.agent_commision1
#                 commercial_and_others.agent_commision1_is_percent = instance.agent_commision1_is_percent
                
#                 commercial_and_others.agent_commision2_is_percent = instance.agent_commision2_is_percent
#                 commercial_and_others.commercial_cost_is_percent = instance.commercial_cost_is_percent
#                 commercial_and_others.profit_margin_is_percent = instance.profit_margin_is_percent
#                 commercial_and_others.remarks = instance.remarks
#                 commercial_and_others.courier_cost = instance. courier_cost

#                 commercial_and_others.agent_commision2 = instance.agent_commision2
#                 commercial_and_others.commercial_cost = instance.commercial_cost
#                 commercial_and_others.profit_margin = instance.profit_margin
#                 commercial_and_others.freight =  instance.freight
#                 commercial_and_others.insurance =  instance.insurance
#                 commercial_and_others.duty = instance.duty 
#                 commercial_and_others.others = instance.others
#                 commercial_and_others.save()


    
# @receiver(post_delete,  sender = 'merchant_app.ConsolidatedCommercialBudgets')
# def cmptw_initial_costing_adjustment_commercial_post_delete(sender, instance, **kwargs):
#                 commercial_and_others = commercial_and_other_models.CommercialAndOtherCostings.objects.get(style=instance.budget_style.style)
#                 commercial_and_others.agent_commision1 = 0
#                 commercial_and_others.agent_commision1_is_percent = 0
#                 commercial_and_others.agent_commision2_is_percent =0
#                 commercial_and_others.commercial_cost_is_percent = 0
#                 commercial_and_others.profit_margin_is_percent = 0
#                 commercial_and_others.remarks = "N/A. DELETED FROM BUDGET"
#                 commercial_and_others.courier_cost = 0

#                 commercial_and_others.agent_commision2 = 0
#                 commercial_and_others.commercial_cost = 0
#                 commercial_and_others.profit_margin = 0
#                 commercial_and_others.freight =  0
#                 commercial_and_others.insurance =  0
#                 commercial_and_others.duty = 0
#                 commercial_and_others.others = 0
#                 commercial_and_others.save()
     

   

@receiver(post_save, sender = 'merchant_app.Quotations')
def predefined_terms_conditions_quotations(sender, instance, created, **kwargs):
    if  created:
         terms_condition_models.QuotationTermsConditions.objects.create(term = "Payment Terms", condition = '100% cash in advance.',quotation = instance)
         terms_condition_models.QuotationTermsConditions.objects.create(term = "Validity", condition = 'This quotation is valid for 7 days from the date of submission.',quotation = instance)
         terms_condition_models.QuotationTermsConditions.objects.create(term = "Production Term", condition = '	One go production',quotation = instance)
        
       
  
   

@receiver(post_save, sender=fabric_models.ConsolidatedFabricBudgets)
def track_new_fabric_object(sender, instance, created, **kwargs):
    control = instance.base_fabric.base_fabric.budget_name
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if created:  # New object created
        changes = {}
    
        changes['base_fabric'] = ('N/A', instance.base_fabric.base_fabric.item,instance.converted_unit,instance.booking_quantity,instance.cost_per_unit,instance.supplier)
        
        budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value=changes,changed_at=datetime.datetime.now(),changed_by=request.user,action='created',budget_id=control.id)

@receiver(post_save, sender=accessory_models.ConsolidatedAccessoryBudgets)
def track_new_accessory_object(sender, instance, created, **kwargs):
    control = instance.base_accessory.base_accessory.budget_name
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if created:  # New object created
        changes = {}
        changes['base_accessory'] = (instance.base_accessory.base_accessory.item,instance.converted_unit,instance.booking_quantity,instance.cost_per_unit,instance.supplier)
        budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value=changes,changed_at=datetime.datetime.now(),changed_by=request.user,action='created',budget_id=control.id)

@receiver(post_save, sender=wash_models.ConsolidatedWashBudgets)
def track_new_wash_object(sender, instance, created, **kwargs):
    control = instance.consolidated_base_wash.budget
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if created:  # New object created
        changes = {}

        changes['consolidated_base_wash'] = (instance.consolidated_base_wash.base_wash.washing,instance.process_details,instance.process_cost)
        
        budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value=changes,changed_at=datetime.datetime.now(),changed_by=request.user,action='created',budget_id=control.id)
@receiver(post_save, sender=print_models.ConsolidatedPrintBudget)
def track_new_print_object(sender, instance, created, **kwargs):
    control = instance.consolidated_base_print.budget
    # print('instance',instance.__class__.__name__)
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if created:  # New object created
        changes = {}
        
        changes['consolidated_base_print'] = (instance.consolidated_base_print.base_print.print_object,instance.print_cost)
        budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value=changes,changed_at=datetime.datetime.now(),changed_by=request.user,action='created',budget_id=control.id)

@receiver(post_save, sender=embroidery_models.ConsolidatedEmbroideryBudgets)
def track_new_embroidery_object(sender, instance, created, **kwargs):
    control = instance.consolidated_base_embroidery.budget
    # print('instance',instance.__class__.__name__)
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    # print('sender',sender.__name__)
    # if sender.__name__ == FabricSamples:
    #     obj=FabricSamples.objects.get(id=instance.id)
    request=sample_middleware.get_current_request()
    if created:  # New object created
        changes = {}
        changes['consolidated_base_embroidery'] = (instance.consolidated_base_embroidery.base_embroidery.embroidery,instance.embroidery_cost)
        budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value=changes,changed_at=datetime.datetime.now(),changed_by=request.user,action='created',budget_id=control.id)

@receiver(post_save, sender=cm_models.ConsolidatedCMBudgets)
def track_new_cm_object(sender, instance, created, **kwargs):
    control = instance.consolidated_base_cm.budget
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if created:  # New object created
        changes = {}
        changes['consolidated_base_cm'] = (instance.consolidated_base_cm,instance.cost_per_unit)
        budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value=changes,changed_at=datetime.datetime.now(),changed_by=request.user,action='created',budget_id=control.id)
@receiver(post_save, sender=commercial_and_other_models.ConsolidatedCommercialBudgets)
def track_new_com_object(sender, instance, created, **kwargs):
    control = instance.budget_style.budget_name
    print('instance',instance.__class__.__name__)
    if control.management_budget_submit_status != 'change_with_tracking':
        return

    request=sample_middleware.get_current_request()
    if created:  # New object created
        changes = {}
        changes['commercial'] = (instance.consolidated_base_commercial,instance.agent_commision1,instance.agent_commision1_is_percent,instance.agent_commision2,instance.agent_commision2_is_percent,instance.commercial_cost,instance.commercial_cost_is_percent,instance.profit_margin,instance.profit_margin_is_percent,instance.freight,instance.insurance,instance.duty,instance.duty_is_percent,instance.remarks,instance.others,instance.courier_cost)
        budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value=changes,changed_at=datetime.datetime.now(),changed_by=request.user,action='created',budget_id=control.id)


@receiver(pre_save, sender=fabric_models.ConsolidatedFabricBudgets)
def track_update_fabric_object(sender, instance, **kwargs):
  
    # print('sender2333',sender)
    # print('instance23333',instance.__class__.__name__)
    # if instance.__class__.__name__ == 'ConsolidatedFabricBudgets':
    control = instance.base_fabric.base_fabric.budget_name
    # print('instance',instance.__class__.__name__)
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if instance.pk:
        previous_instance = sender.objects.get(pk=instance.pk)
        print('previous_instance',previous_instance.cost_per_unit,'instance',instance.cost_per_unit)
        changes = {}
        if previous_instance.base_fabric != instance.base_fabric:
            changes['base_fabric'] = (previous_instance.base_fabric, instance.base_fabric)
        
        if previous_instance.converted_unit != instance.converted_unit:
            changes['converted_unit'] = (previous_instance.converted_unit, instance.converted_unit)
        if previous_instance.booking_quantity != instance.booking_quantity:
            changes['booking_quantity'] = (previous_instance.booking_quantity, instance.booking_quantity)
        if previous_instance.cost_per_unit != instance.cost_per_unit:
            changes['cost_per_unit'] = (previous_instance.cost_per_unit, instance.cost_per_unit)
        if previous_instance.supplier != instance.supplier:
            changes['supplier'] = (previous_instance.supplier, instance.supplier)
        print('changes',changes)
        # Save the changes to BookLog
        for field, (old_value, new_value) in changes.items():
            budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name=field,old_value=old_value,new_value=new_value,changed_at=datetime.datetime.now(),changed_by=request.user,action='updated',budget_id=control.id)


    

@receiver(pre_save, sender=accessory_models.ConsolidatedAccessoryBudgets)
def track_update_accessory_object(sender, instance, **kwargs):

    control = instance.base_accessory.base_accessory.budget_name
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if instance.pk:
        previous_instance = sender.objects.get(pk=instance.pk)
        changes = {}
        if previous_instance.base_accessory != instance.base_accessory:
            changes['base_accessory'] = (previous_instance.base_accessory, instance.base_accessory)
        
        if previous_instance.converted_unit != instance.converted_unit:
            changes['converted_unit'] = (previous_instance.converted_unit, instance.converted_unit)
        if previous_instance.booking_quantity != instance.booking_quantity:
            changes['booking_quantity'] = (previous_instance.booking_quantity, instance.booking_quantity)
        if previous_instance.cost_per_unit != instance.cost_per_unit:
            changes['cost_per_unit'] = (previous_instance.cost_per_unit, instance.cost_per_unit)
        if previous_instance.supplier != instance.supplier:
            changes['supplier'] = (previous_instance.supplier, instance.supplier)

        for field, (old_value, new_value) in changes.items():
            budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name=field,old_value=old_value,new_value=new_value,changed_at=datetime.datetime.now(),changed_by=request.user,action='updated',budget_id=control.id)


@receiver(pre_save, sender=wash_models.ConsolidatedWashBudgets)
def track_update_wash_object(sender, instance, **kwargs):

    control = instance.consolidated_base_wash.budget
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if instance.pk:
        previous_instance = sender.objects.get(pk=instance.pk)
        changes = {}
        if previous_instance.consolidated_base_wash != instance.consolidated_base_wash:
            changes['consolidated_base_wash'] = (previous_instance.consolidated_base_wash, instance.consolidated_base_wash)
        
        if previous_instance.process_details != instance.process_details:
            changes['process_details'] = (previous_instance.process_details, instance.process_details)
       
        if previous_instance.process_cost != instance.process_cost:
            changes['process_cost'] = (previous_instance.process_cost, instance.process_cost)
       
        for field, (old_value, new_value) in changes.items():
            budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name=field,old_value=old_value,new_value=new_value,changed_at=datetime.datetime.now(),changed_by=request.user,action='updated',budget_id=control.id)


@receiver(pre_save, sender=print_models.ConsolidatedPrintBudget)
def track_update_print_object(sender, instance, **kwargs):

    control = instance.consolidated_base_print.budget
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if instance.pk:
        previous_instance = sender.objects.get(pk=instance.pk)
        changes = {}
        if previous_instance.consolidated_base_print != instance.consolidated_base_print:
            changes['consolidated_base_print'] = (previous_instance.consolidated_base_print, instance.consolidated_base_print)
        
        if previous_instance.print_cost != instance.print_cost:
            changes['print_cost'] = (previous_instance.print_cost, instance.print_cost)
       
        for field, (old_value, new_value) in changes.items():
            budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name=field,old_value=old_value,new_value=new_value,changed_at=datetime.datetime.now(),changed_by=request.user,action='updated',budget_id=control.id)


@receiver(pre_save, sender=embroidery_models.ConsolidatedEmbroideryBudgets)
def track_update_embroidery_object(sender, instance, **kwargs):

    control = instance.consolidated_base_embroidery.budget
    if control.management_budget_submit_status != 'change_with_tracking':
        return
    request=sample_middleware.get_current_request()
    if instance.pk:
        previous_instance = sender.objects.get(pk=instance.pk)
        changes = {}
        if previous_instance.consolidated_base_embroidery != instance.consolidated_base_embroidery:
            changes['consolidated_base_embroidery'] = (previous_instance.consolidated_base_embroidery, instance.consolidated_base_embroidery)
        
        if previous_instance.embroidery_cost != instance.embroidery_cost:
            changes['embroidery_cost'] = (previous_instance.embroidery_cost, instance.embroidery_cost)
       
        for field, (old_value, new_value) in changes.items():
            budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name=field,old_value=old_value,new_value=new_value,changed_at=datetime.datetime.now(),changed_by=request.user,action='updated',budget_id=control.id)


@receiver(pre_save, sender=commercial_and_other_models.ConsolidatedCommercialBudgets)
def track_update_com_object(sender, instance, **kwargs):
    control = instance.budget_style.budget_name
    if control.management_budget_submit_status != 'change_with_tracking':
        return

    request=sample_middleware.get_current_request()
    if instance.pk:  # New object created
        previous_instance = sender.objects.get(pk=instance.pk)
        changes = {}
        if previous_instance.consolidated_base_commercial !=instance.consolidated_base_commercial:
            changes['consolidated_base_commercial']=(previous_instance.consolidated_base_commercial,instance.consolidated_base_commercial)
        if previous_instance.agent_commision1 != instance.agent_commision1:
            changes['agent_commision1']=(previous_instance.agent_commision1,instance.agent_commision1)
        if previous_instance.agent_commision1_is_percent != instance.agent_commision1_is_percent:
            changes['agent_commision1_is_percent']=(previous_instance.agent_commision1_is_percent,instance.agent_commision1_is_percent)
        if previous_instance.agent_commision2 != instance.agent_commision2:
            changes['agent_commision2']=(previous_instance.agent_commision2,instance.agent_commision2)
        if previous_instance.agent_commision2_is_percent != instance.agent_commision2_is_percent:
            changes['agent_commision2_is_percent']=(previous_instance.agent_commision2_is_percent,instance.agent_commision2_is_percent,)
        if previous_instance.commercial_cost != instance.commercial_cost:
            changes['commercial_cost']=(previous_instance.commercial_cost,instance.commercial_cost,)
        if previous_instance.commercial_cost_is_percent != instance.commercial_cost_is_percent:
            changes['commercial_cost_is_percent']=(previous_instance.commercial_cost_is_percent,instance.commercial_cost_is_percent,)
        if previous_instance.profit_margin != instance.profit_margin:
            changes['profit_margin']=(previous_instance.profit_margin,instance.profit_margin,)
        if previous_instance.freight != instance.freight:
            changes['freight']=(previous_instance.freight,instance.freight,)
        if previous_instance.insurance != instance.insurance:
            changes['insurance']=(previous_instance.insurance,instance.insurance,)
        if previous_instance.duty != instance.duty:
            changes['duty']=(previous_instance.duty,instance.duty,)
        if previous_instance.duty_is_percent != instance.duty_is_percent:
            changes['duty_is_percent']=(previous_instance.duty_is_percent,instance.duty_is_percent,)
        if previous_instance.courier_cost != instance.courier_cost:
            changes['courier_cost']=(previous_instance.courier_cost,instance.courier_cost,)
        for field, (old_value, new_value) in changes.items():
            budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name=field,old_value=old_value,new_value=new_value,changed_at=datetime.datetime.now(),changed_by=request.user,action='updated',budget_id=control.id)
        # changes['commercial'] = (instance.consolidated_base_commercial,instance.agent_commision1,instance.agent_commision1_is_percent,instance.agent_commision2,instance.agent_commision2_is_percent,instance.commercial_cost,instance.commercial_cost_is_percent,instance.profit_margin,instance.profit_margin_is_percent,instance.freight,instance.insurance,instance.duty,instance.duty_is_percent,instance.remarks,instance.others,instance.courier_cost)
        # budget_models.BudgetChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value=changes,changed_at=datetime.datetime.now(),changed_by=request.user,action='created',budget_id=control.id)




# @receiver(post_save, sender=export_request_models.ExportRequests)
# def sync_commercial_export(sender, instance, created, **kwargs):
#     shared_fields = [
#         'dise_freight',
#         'mode_of_shipment',
#         'destination_country',
#         'destination_port',
#         'shipment_date',
#         'cut_of_date',
#         'ex_factory',
#         'inspection_date',
#         'ex_factory_date',
#         'carton_qty',
#         'weight',
#         'cbm',
#     ]
#     if created:
#         if instance.com_submission == 'submitted':
#             try:
#                 com_obj=export_models.CommercialExportRequests.objects.create(
#                     export_request=instance,
#                     **{field: getattr(instance, field) for field in shared_fields}
#                 )
#                 f_nd_b_export_request_models.FnbBExportRequests.objects.create(
#                     export_request=instance,
#                     com_request=com_obj
#                 )
#                 export_models.CommercialDocumentChecklist.objects.create(
#                     export_request=instance
#                 )
#             except:
#                 pass
#         return
#     if instance.com_submission == 'submitted':
#         try:
#             com_obj = export_models.CommercialExportRequests.objects.get(export_request=instance)
#             updated =False
#             for field in shared_fields:
#                 current_value = getattr(com_obj, field)
#                 new_value = getattr(instance, field)
#                 if current_value in (None, '', 0) and new_value not in (None, '', 0):
#                     setattr(com_obj, field, new_value)
#                     print(setattr(com_obj, field, new_value))
#                     updated = True
#             if updated:
#                 com_obj.save()
#         except export_models.CommercialExportRequests.DoesNotExist:
#             com_obj=export_models.CommercialExportRequests.objects.create(
#                 export_request=instance,
#                 **{field: getattr(instance, field) for field in shared_fields}
#             )
#             f_nd_b_export_request_models.FnbBExportRequests.objects.create(
#             export_request=instance,
#             com_request=com_obj
#             )
#             export_models.CommercialDocumentChecklist.objects.create(
#                 export_request=instance
#             )