from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from sample_app.models import sample_models, sample_size_quantity_models, fabric_samples_models, accessory_samples_models, print_sample_models, wash_sample_models, embroidery_sample_models
from merchant_app.models import merchant_team_user_models, style_models, fabric_models, accessory_models, wash_models, print_models, embroidery_models,accessory_unit_models
from merchant_app.forms import sample_forms
from django.db import transaction
from django.http import JsonResponse
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.utils import timezone
from sample_app.views import global_function
from merchant_app.models import style_models
from django.db.models import Q
from django.forms import modelformset_factory

@login_required

def sample_index_view(request):
    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.all().order_by('-id')
        

    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.filter(style__mother_organization__id = request.user.mother_organization.id).order_by('-id')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
   
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.filter(style__sister_organization_id__id=request.user.sister_organization.id).order_by('-id')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
       
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        try:
            sample = sample_models.Samples.objects.filter(style__team__id__in=list(teams)).order_by('-id')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    sample_list=[]
    for item in sample:
        sample_status=global_function.sample__material_rcv_status(item) 
        sample_list.append({
            'sample':item,
            'material_rcv_status':sample_status
        })

    context = {
        'sample' : sample,
        'sample_list':sample_list,
        'today':timezone.now().date()
    }


   
    return render(request, 'merchant_app/sample/index.html', context)



@login_required

def search_sample_view(request):
    search_input= request.GET.get('search_input')        
    
    if search_input == None:
        messages.warning(request, "Please enter a value to search")
        return redirect("merchant_app_sample_index")

    # sample = sample_models.Samples.objects.filter(style__style_number__icontains=search_input)|sample_models.Samples.objects.filter(style__buyer__icontains=search_input)|sample_models.Samples.objects.filter(style__style_description__icontains=search_input)|sample_models.Samples.objects.filter(merchant_team__team__icontains=search_input)|sample_models.Samples.objects.filter(sample_category__category__icontains=search_input)
    sample = (
    sample_models.Samples.objects.filter(
        Q(style__style_number__icontains=search_input) |
        Q(style__buyer__icontains=search_input) |
        Q(style__style_description__icontains=search_input) |
        Q(merchant_team__team__icontains=search_input) |
        Q(sample_category__category__icontains=search_input)|Q(created_by__username__icontains=search_input)
    )
    .order_by('-id')
)
    sample_list=[]
    for item in sample:
        sample_status=global_function.sample__material_rcv_status(item) 
        sample_list.append({
            'sample':item,
            'material_rcv_status':sample_status
        })

   
    return render(request, 'merchant_app/sample/search.html', {'sample': sample,'sample_list':sample_list, 'today':timezone.now().date() })


@login_required
def sample_index_for_buyer_comment_view(request):

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.all().order_by('-id')
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.filter(style__mother_organization__id = request.user.mother_organization.id).order_by('-id')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
   
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.filter(style__sister_organization_id__id=request.user.sister_organization.id).order_by('-id')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)

        try:
            sample = sample_models.Samples.objects.filter(style__team__id__in=list(teams)).order_by('-id')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    context = {
        'sample' : sample,
        
    }

    return render(request, 'merchant_app/sample/buyer_comment_index.html', context)

@login_required
def sample_index_for_buyer_comment_details_view(request,id):
    try:
        sample_buyer_comment = sample_models.Samples.objects.get(id=id)

    except:
        sample_buyer_comment=None
    context = {
        'sample_buyer_comment' : sample_buyer_comment,
  
    }

    return render(request, 'merchant_app/sample/buyer_comment_details.html', context)

@login_required
def sample_index_for_buyer_comment_create_view(request,id):
    sample=sample_models.Samples.objects.get(id=id)
    if sample.sample_status_merchant_end=='not_submitted':
        messages.error(request, 'error: Please Confirm the sample submission!!!')
        return redirect('merchant_app_sample_index')  
    form=sample_forms.SampleBuyerFeedbackForm(instance=sample)
    if request.method == "POST":
        form=sample_forms.SampleBuyerFeedbackForm(request.POST,request.FILES, instance=sample)
        if form.is_valid():
            
            # try:
            extension_date=form.cleaned_data['extention_date']
            courier_date=form.cleaned_data['courier_date']
            update_techack=form.cleaned_data['update_techack']
            techpack_obj=form.cleaned_data['supportive_documents']
            buyer_approved_qty=form.cleaned_data['buyer_approved_qty']
            form = form.save(commit=False)
            form.sample=sample
            form.style=sample.style
            form.buyer_rejected_qty = sample.total_ordered_qty-buyer_approved_qty
            form.save()
            if update_techack == True:
                style_models.Styles.objects.filter(id=sample.style.id).update(techpack=techpack_obj)
            messages.success(request, 'Success: Buyer Comment is added Successfully!!!')
            return redirect('merchant_app_sample_index')
           
    context = {
        'form' : form,
        'sample':sample,
  
    }

    return render(request, 'merchant_app/sample/buyer_comment_create.html', context)

@login_required

def sample_create_view(request):
    sample_form = sample_forms.SampleCreateForm()
    
    if request.user.is_superuser == True:
        sample_form.fields['style'].queryset = style_models.Styles.objects.all()
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        sample_form.fields['style'].queryset = style_models.Styles.objects.filter(mother_organization__id = request.user.mother_organization.id)

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        sample_form.fields['style'].queryset = style_models.Styles.objects.filter(sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
       
       
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        
        sample_form.fields['style'].queryset = style_models.Styles.objects.filter(team__id__in = list(teams))
        
    size_scale_form = sample_forms.SampleSizeScaleFormset(prefix='size_scale_formset')
    style_form = sample_forms.StyleSpecSheetFoldingMethodForm()
    FabricFormset = modelformset_factory(fabric_models.FabricMaterials, form=sample_forms.FabricSampleForm, extra=0)
    fabric_formset = FabricFormset(queryset=fabric_models.FabricMaterials.objects.none(),prefix='fabric_formset')
    AccessoryFormset = modelformset_factory(accessory_models.AccesoriesMaterials, form=sample_forms.AccessorySampleForm, extra=0)
 
    if request.method == "POST":
        style_form = sample_forms.StyleSpecSheetFoldingMethodForm(request.POST, request.FILES)
        sample_form = sample_forms.SampleCreateForm(request.POST)
        size_scale_form = sample_forms.SampleSizeScaleFormset(request.POST,prefix='size_scale_formset')
       
        fabric_formset = FabricFormset(request.POST,prefix='fabric_formset')
        accessory_formset = AccessoryFormset(request.POST,prefix='accessory_formset')
        
        
        
        with transaction.atomic():
            if style_form.is_valid() and sample_form.is_valid() and size_scale_form.is_valid():
                    
                req_submission_date=sample_form.cleaned_data['req_submission_date']
                actual_submission_date=sample_form.cleaned_data['actual_submission_date']
                if actual_submission_date < req_submission_date:
                    messages.error(request, 'Buyer Submission Date Must Be Greater Than Expected Receiving Date')
                    return redirect('merchant_app_sample_create')
                quantity = 0

                for item in size_scale_form:
                    color = item.cleaned_data.get('color')
                    size = item.cleaned_data.get('size')
                    size_quantity = item.cleaned_data.get('quantity')
        
                    if color is None or size is None or size_quantity is None:
                        messages.error(request, 'Please insert Color size Quantity')
                        return redirect('merchant_app_sample_create')
                for item in size_scale_form:
                    quantity += item.cleaned_data['quantity']

                if quantity:
                    style = style_models.Styles.objects.get(id = sample_form.cleaned_data['style'].id)
                    
                    style.folding_method = style_form.cleaned_data['folding_method']
                    style.spec_sheet = style_form.cleaned_data['spec_sheet'] 
                    style.techpack = style_form.cleaned_data['techpack'] 
                    if style.is_cost_submit_status != 'Approved' and sample_form.cleaned_data['sample_category'].costing_need is True :
                        messages.warning(request, f"{sample_form.cleaned_data['sample_category']} type requisition can not be created because style cost submit status is not approved")
                        return redirect('merchant_app_sample_create')

                    style.save()
                    sample = sample_form.save(commit=False)
                    sample.created_by = request.user
                    sample.sample_status_sample_end='pending'
                    sample.sample_quantity=quantity
                    sample.save()
                    
                    for item in size_scale_form:
                        if item.cleaned_data['color'] is not None and item.cleaned_data['size'] is not None and item.cleaned_data['quantity']:
                            if item.cleaned_data['quantity']>0:
                                sample_size_quantity_models.SampleSizes.objects.create(sample = sample, color = item.cleaned_data['color'], size = item.cleaned_data['size'], quantity = item.cleaned_data['quantity'])
                            else:
                                messages.error(request, 'Please insert Quantity Positive value')
                                return redirect('merchant_app_sample_create')
                        else:
                            messages.error(request, 'Please insert Color size Quantity')
                            return redirect('merchant_app_sample_create')

                    #fabric data store
                    # style_fabrics =fabric_models.FabricMaterials.objects.filter(style = sample.style)
                    # for fabric in style_fabrics:
                        
                    #     fabric_samples_models.FabricSamples.objects.create(sample=sample,fabric=fabric,receiving_status='NO',deliverable_quantity_merchant=,unit_merchant,received_quantity_sample,unit_sample,quality_used,edd)
                        
                    messages.success(request, 'Sample order is inserted!!')
                

                else:
                    messages.warning(request, 'Requisition is not created for inserting wrong information!!')

                    return redirect('merchant_app_sample_create')
            if accessory_formset.is_valid():
                try:
                    for form in accessory_formset:
                    
                        edd =form.cleaned_data.get('edd')
                        deliverable_qty = form.cleaned_data.get('deliverable_qty')
                        material_quality = form.cleaned_data.get('material_quality')
                        material_description = form.cleaned_data.get('material_description')
                        if edd is not None and deliverable_qty is not None:
                            material_object = form.save(commit=False)
                            accessory_sample = accessory_samples_models.AccessorySamples()
                            accessory_sample.sample = sample
                            accessory_sample.accessory = material_object.accesory
                            accessory_sample.accessory_receiving_status = 'NO'
                            accessory_sample.accessory_deliverable_quantity_merchant = deliverable_qty
                            accessory_sample.accessory_unit_merchant = material_object.unit
                            accessory_sample.consumption = material_object.consumption
                            accessory_sample.wastage = material_object.wastage
                            accessory_sample.accessory_description=material_description
                            # fabric_sample.received_quantity_sample = 
                            # fabric_sample.unit_sample = 
                            accessory_sample.accessory_quality_used = material_quality
                            accessory_sample.edd = edd
                            accessory_sample.save()
                           
                except:
                    messages.error(request, 'Please insert Color size Quantity')
                    return redirect('merchant_app_sample_create')
             
            else:
                messages.error(request, 'Errrors {}'.format(accessory_formset.errors))

            
            if fabric_formset.is_valid():
                for form in fabric_formset:
                
                    edd =form.cleaned_data.get('edd')
                
                    deliverable_qty = form.cleaned_data.get('deliverable_qty')
                    material_quality = form.cleaned_data.get('material_quality')
                    fabric_composition = form.cleaned_data.get('fabric_composition')
                    fabric_category = form.cleaned_data.get('fabric_category')
                    if edd is not None and deliverable_qty is not None:
                        material_object = form.save(commit=False)
                        fabric_sample = fabric_samples_models.FabricSamples()
                        fabric_sample.sample = sample
                        fabric_sample.fabric_application = material_object.fabric_application_model
                        fabric_sample.fabric = material_object.fabric
                        fabric_sample.receiving_status = 'NO'
                        fabric_sample.deliverable_quantity_merchant = deliverable_qty
                        fabric_sample.unit_merchant = material_object.unit
                        fabric_sample.fabric_composition = fabric_composition
                        fabric_sample.fabric_category = fabric_category
                        # fabric_sample.received_quantity_sample = 
                        # fabric_sample.unit_sample = 
                        fabric_sample.quality_used = material_quality
                        fabric_sample.edd = edd
                        fabric_sample.consumption = material_object.consumption
                        fabric_sample.wastage = material_object.wastage
                        fabric_sample.save()
                        
                


            
            else:
                messages.error(request, 'Errrors {}'.format(fabric_formset.errors))
               

            
            try:
                wash_instance = wash_models.Washings.objects.get(style__id=sample.style.id)
            except:
                wash_instance = None

            try:
                embroidery_instance = embroidery_models.Embroideries.objects.get(style__id=sample.style.id)
            except:
                embroidery_instance = None
            try:
                print_instance = print_models.Prints.objects.get(style__id=sample.style.id)
            except:
                print_instance = None
        
            wash_form = sample_forms.WashSampleForm(request.POST,request.FILES,instance=wash_instance, prefix='wash')
            print_form = sample_forms.PrintSampleForm(request.POST,request.FILES, instance=print_instance, prefix='print_form')
            embroidery_form = sample_forms.EmbroiderySampleForm(request.POST,request.FILES,instance=embroidery_instance, prefix='embroidery')
            fabric_form = sample_forms.SampleFabricCombinedDelivery(request.POST,request.FILES,prefix='fabric_package')
            accessory_form=sample_forms.SampleAccessoryCombinedDelivery(request.POST,request.FILES,prefix='accessory_package')
            
            if wash_form.is_valid():
                name = wash_form.cleaned_data.get('name')
               
                process_details = wash_form.cleaned_data.get('process_details')
                adjustment_status = wash_form.cleaned_data.get('wash_material_adjustment')
                
                
                # plant_type = wash_form.cleaned_data.get('plant_type')
                # plant_origin = wash_form.cleaned_data.get('plant_origin')
                if name  and process_details:

                    wash = wash_form.save(commit=False)
                    wash.style=sample.style
                    wash.name=name
                    
                    if adjustment_status=="yes" and sample.style.is_cost_submit_status == 'Approved':
                        wash_obj_temp=wash_models.WashingCosts.objects.filter(style=sample.style)
                        wash.save()
                        if wash_obj_temp:
                            wash_obj_temp.delete()
                        wash_models.WashingCosts.objects.create(style=sample.style,washing=wash,process_cost=0,d_crinkle=0,whisker=0,destroy=0,sand_blasting=0,pp_spray=0,tagging=0,other=0,over_dye=0)
                    else:
                        messages.warning(request,"Wash : MATERIAL IS NOT UPDATED.BECAUSE STYLE IS ALREADY SUBMITTED or Not Requested For Adjustment")
                        
                    sample_wash = wash_sample_models.WashSamples()
                    sample_wash.sample = sample
                    sample_wash.name = name
                    sample_wash.process_details = wash.process_details
                    sample_wash.supportive_documents= wash.supportive_documents
                    sample_wash.create_by_user=request.user
                    sample_wash.save()
                    
                    # if wash.supportive_documents:
                    #     documents = wash.supportive_documents
                   
                    
            else:
           
                messages.error(request, 'Errrors {}'.format(wash_form.errors))

                

            if print_form.is_valid():
                
                name = print_form.cleaned_data.get('name')
                process_details = print_form.cleaned_data.get('process_details')
                adjustment_status = print_form.cleaned_data.get('material_adjustment')
                if name  and process_details :
                    print_obj = print_form.save(commit=False)
                    print_obj.style = sample.style
                    print_obj.create_by_user=request.user
                    if adjustment_status=="yes" and sample.style.is_cost_submit_status == 'Approved':
                        print_obj.save()
                    else:
                        messages.warning(request,"Print: MATERIAL IS NOT UPDATED.BECAUSE STYLE IS ALREADY SUBMITTED or Not Requested For Adjustment")

                    sample_print = print_sample_models.PrintSamples()
                    sample_print.sample = sample
                    sample_print.name = print_obj.name
                    sample_print.process_details=print_obj.process_details
                    sample_print.supportive_documents = print_obj.supportive_documents
                    sample_print.create_by_user=request.user
                    sample_print.save()



            else:
                
                messages.error(request, 'Errrors {}'.format(print_form.errors))

                
            
            if embroidery_form.is_valid():
                
                name = embroidery_form.cleaned_data.get('name')
                process_details = embroidery_form.cleaned_data.get('process_details')
                adjustment_status = embroidery_form.cleaned_data.get('material_adjustment')

                if name  and process_details :
                    embroidery_obj = embroidery_form.save(commit=False)
                    embroidery_obj.style = sample.style
                    embroidery_obj.create_by_user=request.user
                    if adjustment_status=="yes" and sample.style.is_cost_submit_status == 'Approved':
                        embroidery_obj.save()
                    else:
                       messages.warning(request,"Embroidery: MATERIAL IS NOT UPDATED.BECAUSE STYLE IS ALREADY SUBMITTED or Not Requested For Adjustment")

                    embroidery_sample = embroidery_sample_models.EmbroiderySamples()
                    embroidery_sample.sample = sample
                    embroidery_sample.name = embroidery_obj.name
                    embroidery_sample.process_details = embroidery_obj.process_details
                    embroidery_sample.supportive_documents = embroidery_obj.supportive_documents
                    embroidery_sample.create_by_user=request.user
                    embroidery_sample.save()
                    



            else:
                
                messages.error(request, 'Errors {}'.format(embroidery_form.errors))
                raise ValueError("Print Form is not valid")
            

            if fabric_form.is_valid():
                
                description = fabric_form.cleaned_data.get('description')
                edd = fabric_form.cleaned_data.get('edd')
                if description  and edd :
                    sample_models.SampleCombinedMaterialDetails.objects.create(sample=sample,material_type='fabric_package',description=description,edd=edd)

           
            
            if accessory_form.is_valid():
                
                description = accessory_form.cleaned_data.get('description')
                edd = accessory_form.cleaned_data.get('edd')
                if description  and edd :
                    sample_models.SampleCombinedMaterialDetails.objects.create(sample=sample,material_type='accessory_package',description=description,edd=edd)

         
            
            

                    







            
            return redirect('merchant_app_sample_index')
        

    context = {
        'sample_form' : sample_form,
        'size_scale_form' : size_scale_form,
        'style_form' : style_form,
        'FabricFormset':fabric_formset,
    }

    return render(request, 'merchant_app/sample/create.html', context)

@login_required

def ajax_style_form_load_view(request):
    style_id = request.GET.get('styleID')
    style = style_models.Styles.objects.get(id = style_id)
    style_form = sample_forms.StyleSpecSheetFoldingMethodForm(instance=style)

    context = {
        'style_form' : style_form
    }

    return render(request, 'merchant_app/sample/style_form_load.html', context)

@login_required

def sample_delete_view(request, id):

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id = id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)

        try:
            sample = sample_models.Samples.objects.get(id = id, style__team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    if sample.sample_status_merchant_end == 'not_submitted':
        size_scale = sample_size_quantity_models.SampleSizes.objects.filter(sample = sample).delete()
        fabric_item =fabric_samples_models.FabricSamples.objects.filter(sample=sample).delete()
        accessory_item = accessory_samples_models.AccessorySamples.objects.filter(sample=sample).delete()
        wash_item=wash_sample_models.WashSamples.objects.filter(sample=sample).delete()
        print_item=print_sample_models.PrintSamples.objects.filter(sample=sample).delete()
        embroidery_item=embroidery_sample_models.EmbroiderySamples.objects.filter(sample=sample).delete()
        sample.delete()
        messages.success(request, 'Sample requisition is deleted!!')
        return redirect('merchant_app_sample_index')
    else:
        messages.error(request, 'Delete sample materials delete then Try delete Sample!!')
        return redirect('merchant_app_sample_index')

@login_required
def sample_details_view(request, id):

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id = id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__mother_organization__id = request.user.mother_organization.id)
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
       
 
        try:
            sample = sample_models.Samples.objects.get(id = id, style__team__id__in=list(teams))
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    fabric_materials = fabric_models.FabricMaterials.objects.filter(style = sample.style)
    accessory_materials = accessory_models.AccesoriesMaterials.objects.filter(style = sample.style)
    wash_materials = wash_models.Washings.objects.filter(style = sample.style)
    print_materials = print_models.Prints.objects.filter(style = sample.style)
    embroidery_materials = embroidery_models.Embroideries.objects.filter(style = sample.style)
    size_scales = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample)
    fabric_sample_form = sample_forms.FabricSampleForm()
    sample_buyer_comment = sample_models.Samples.objects.filter(style__id=sample.style.id)
    sample_buyer_comment_obj_status = sample_models.Samples.objects.filter(style__id=sample.style.id,courier_date__isnull=True).exclude(id=sample.id)
    
    BuyerCommentFormset = modelformset_factory(sample_models.Samples, form=sample_forms.SampleBuyerFeedbackForm, extra=0)
    buyer_comment_formset =BuyerCommentFormset(queryset=sample_buyer_comment_obj_status,prefix='buyer_formset')
   
    created_fabric_sample = fabric_samples_models.FabricSamples.objects.filter(sample = sample).values_list('fabric__id', flat=True)
    created_accessory_sample = accessory_samples_models.AccessorySamples.objects.filter(sample = sample).values_list('accessory__id', flat=True)
    pending_fabric = fabric_models.FabricMaterials.objects.filter(style = sample.style).exclude(id__in=list(created_fabric_sample))
    pending_accessory = accessory_models.AccesoriesMaterials.objects.filter(style = sample.style).exclude(id__in=list(created_accessory_sample))
    
    size_scale_form = sample_forms. SizeScaleCreateForm()
    fabric_package_form = sample_forms.SampleFabricCombinedDelivery()
    sample_fabric_form = sample_forms.SampleFabricItemForm()
    accessory_package_form = sample_forms.SampleAccessoryCombinedDelivery()
    accessory_sample_form = sample_forms.SampleAccessoryItemForm()
    wash_sample_form = sample_forms.WashDetailSampleForm()
    print_sample_form = sample_forms.PrintDetailSampleForm()
    embroidery_sample_form = sample_forms.EmbroideryDetailSampleForm()
    
    # accessory_sample_form.fields['accessory_unit_merchant '].queryset=
    
    scrollID=request.session.get('scrollID', None)
    if request.method == 'POST':
       
        
        fabric_sample_form = sample_forms.FabricSampleForm(request.POST)
        
        size_scale_form = sample_forms. SizeScaleCreateForm(request.POST)
        fabric_package_form = sample_forms.SampleFabricCombinedDelivery(request.POST)
        sample_fabric_form = sample_forms.SampleFabricItemForm(request.POST)
        accessory_package_form = sample_forms.SampleAccessoryCombinedDelivery(request.POST)
        accessory_sample_form = sample_forms.SampleAccessoryItemForm(request.POST)
        wash_sample_form = sample_forms.WashDetailSampleForm(request.POST, request.FILES)
        print_sample_form = sample_forms.PrintDetailSampleForm(request.POST, request.FILES)
        embroidery_sample_form = sample_forms.EmbroideryDetailSampleForm(request.POST, request.FILES)
        buyer_comment_formset =BuyerCommentFormset(request.POST,request.FILES, prefix='buyer_formset')
        
       
        if buyer_comment_formset.is_valid():
            for form in buyer_comment_formset:
                courier_date = form.cleaned_data.get('courier_date')
                sample_id = form.cleaned_data.get('sample_id')
                update_techack = form.cleaned_data.get('update_techack')
               
                if courier_date is not None:
                    sample_object = form.save(commit=False)
                   
                    sample_models.Samples.objects.filter(id=sample_object.id).update(extention_date=form.cleaned_data.get('extention_date'),courier_date=courier_date,courier_details=form.cleaned_data.get('courier_details'),buyer_status=form.cleaned_data.get('buyer_status'),buyer_comment=form.cleaned_data.get('buyer_comment'),buyer_approved_qty=form.cleaned_data.get('buyer_approved_qty'),buyer_rejected_qty=sample_object.total_ordered_qty-form.cleaned_data.get('buyer_approved_qty'),remarks=form.cleaned_data.get('remarks'),supportive_documents=form.cleaned_data.get('supportive_documents'),reprogram_reason=form.cleaned_data.get('reprogram_reason'))
                    if update_techack == True:
                        
                        style_models.Styles.objects.filter(id=sample_object.style.id).update(techpack=form.cleaned_data.get('supportive_documents'))
        if embroidery_sample_form.is_valid() and 'embroidery_sample_create' in request.POST:
            try:
                embroidery_sample_object = embroidery_sample_form.save(commit=False)
                embroidery_sample_object.sample = sample
                embroidery_sample_object.create_by_user = request.user
                embroidery_sample_object.create_by_user = request.user
                embroidery_sample_object.save()
                if request.POST['material_adjustment']=="yes" and sample.style.is_cost_submit_status == 'Approved':
                    if embroidery_models.Embroideries.objects.filter(style=sample.style):
                        embroidery_models.Embroideries.objects.filter(style=sample.style).update(style=sample.style,name=embroidery_sample_object.name,process_details=embroidery_sample_object.process_details,supportive_documents=embroidery_sample_object.supportive_documents,create_by_user = request.user)
                    else:
                        material_embroidery=embroidery_models.Embroideries()
                        material_embroidery.style=sample.style
                        material_embroidery.name=embroidery_sample_object.name
                        material_embroidery.process_details=embroidery_sample_object.process_details
                        material_embroidery.supportive_documents=embroidery_sample_object.supportive_documents
                        material_embroidery.create_by_user = request.user
                        material_embroidery.save()
                    messages.success(request,"Embroidery Added Successfully for sample and Material Section")
                else:
                    messages.success(request,"Embroidery is saved")
                
                return JsonResponse({'success': True})
            except:
                messages.warning(request,"A duplicate entry was detected. Please ensure all fields are unique.")
                return JsonResponse({'success': True})
            
        
        elif not embroidery_sample_form.is_valid() and 'embroidery_sample_create' in request.POST:
            errors = embroidery_sample_form.errors.as_json()
            messages.warning(request,"Embroidery is not saved. Errors {}".format(wash_sample_form.errors))
            return JsonResponse({'success': False, 'errors': errors})
        
        
        if print_sample_form.is_valid() and 'print_sample_create' in request.POST:
            try:
                print_sample_object = print_sample_form.save(commit=False)
                print_sample_object.sample = sample
                print_sample_object.create_by_user = request.user
                print_sample_object.save()
                if request.POST['material_adjustment_print_item'] == "yes" and sample.style.is_cost_submit_status == 'Approved':
                    if print_models.Prints.objects.filter(style=sample.style):
                    
                        material_print=print_models.Prints.objects.filter(style=sample.style).update(name=print_sample_object.name,process_details=print_sample_object.process_details,supportive_documents=print_sample_object.supportive_documents,create_by_user = request.user)
                    else:
                        material_print=print_models.Prints( )
                        material_print.style=sample.style
                        material_print.name=print_sample_object.name
                        material_print.process_details=print_sample_object.process_details
                        material_print.supportive_documents=print_sample_object.supportive_documents
                        material_print.create_by_user = request.user
                        material_print.save()
                    messages.success(request,"Print Added Successfully for sample and Material Section")
                else:
                    messages.success(request,"Print is saved")
                
                return JsonResponse({'success': True})
            except:
                messages.warning(request,"Print is not saved. Errors {}".format(print_sample_form.errors))
                return JsonResponse({'success': True})
        
        elif not print_sample_form.is_valid() and 'print_sample_create' in request.POST:
            errors = print_sample_form.errors.as_json()
            messages.warning(request,"print is not saved. Errors {}".format(wash_sample_form.errors))
            return JsonResponse({'success': False, 'errors': errors})
        
        if wash_sample_form.is_valid() and 'wash_sample_create' in request.POST:
            try:
                wash_sample_object = wash_sample_form.save(commit=False)
                wash_sample_object.sample = sample
                wash_sample_object.name = wash_sample_form.cleaned_data['name']
                wash_sample_object.create_by_user = request.user
                wash_sample_object.save()
                if request.POST['material_adjustment_wash_item']=="yes" and sample.style.is_cost_submit_status == 'Approved':
                    if wash_models.Washings.objects.filter(style=sample.style):
                        material_wash=wash_models.Washings.objects.filter(style=sample.style).update(name=wash_sample_object.name,plant_type=wash_sample_object.plant_type,plant_origin=wash_sample_object.plant_origin,process_details=wash_sample_object.process_details,supportive_documents=wash_sample_object.supportive_documents,create_by_user = request.user)
                        wash_models.WashingCosts.objects.create(style=sample.style,washing=wash_sample_object,process_cost=0,d_crinkle=0,whisker=0,destroy=0,sand_blasting=0,pp_spray=0,tagging=0,other=0,over_dye=0)
                    else:
                        wash_obj=wash_models.Washings()
                        wash_obj.style=style=sample.style
                        wash_obj.name=wash_sample_object.name
                        wash_obj.plant_type=wash_sample_object.plant_type
                        wash_obj.plant_origin=wash_sample_object.plant_origin
                        wash_obj.process_details=wash_sample_object.process_details
                        wash_obj.supportive_documents=wash_sample_object.supportive_documents
                        wash_obj.create_by_user = request.user
                        wash_obj.save()
                    messages.success(request,"wash Added Successfully for sample and Material Section")
                else:
                    messages.success(request,"Wash is saved ")
                
                return JsonResponse({'success': True})
            except:
                messages.success(request,"wash Added Successfully for sample and Material Section {}".format(wash_sample_form.errors))
                return JsonResponse({'success': True})
        
        elif not wash_sample_form.is_valid() and 'wash_sample_create' in request.POST:
            errors = wash_sample_form.errors.as_json()
            messages.warning(request,"Wash is not saved. Errors {}".format(wash_sample_form.errors))

            return JsonResponse({'success': False, 'errors': errors})
            
        
        
        
        
        
        if sample_fabric_form.is_valid() and 'fabric_item' in request.POST:
            try:
                sample_fabric = sample_fabric_form.save(commit=False)
                sample_fabric.sample=sample
            
                # request.session['scrollID'] = '#sizeScaleScroll'
                sample_fabric.save()
            except:
                messages.warning(request,"Fabric Added Duplicate entry")
                return JsonResponse({'success': True})
            if request.POST['material_adjustment_fabric_item']=="yes" and sample.style.is_cost_submit_status == 'Not Submit':
                material_fabric = fabric_models.FabricMaterials()
                material_fabric.fabric_application_model = sample_fabric.fabric_application
                # material_fabric.fabric = sample_fabric.fabric
                material_fabric.style =  sample.style
                material_fabric.consumption =  sample_fabric.consumption
                material_fabric.wastage =  sample_fabric.wastage
                material_fabric.unit =  sample_fabric.unit_merchant
                material_fabric.save()
                messages.success(request,"Fabric Added Successfully for sample and Material Section")
                
            else:
                messages.success(request,"Fabric Added Successfully")
                
                
                
                
            return JsonResponse({'success': True})
      
        elif not sample_fabric_form.is_valid() and 'fabric_item' in request.POST:
            errors = sample_fabric_form.errors.as_json()
            messages.warning(request,"Fabric is not saved. Errors {}".format(sample_fabric_form.errors))

            return JsonResponse({'success': False, 'errors': errors})
        
        
        if accessory_sample_form.is_valid() and 'accessory_item' in request.POST:
            try:
                sample_accessory = accessory_sample_form.save(commit=False)
                sample_accessory.sample=sample
                
                # request.session['scrollID'] = '#sizeScaleScroll'
                sample_accessory.save()
            except:
                messages.warning(request,"Fabric Added Duplicate entry")
                return JsonResponse({'success': True})
            if request.POST['material_adjustment_accessory_item']=="yes" and sample.style.is_cost_submit_status == 'Not Submit':
                material_accessory = accessory_models.AccesoriesMaterials()
                
                material_accessory.accesory = sample_accessory.accessory
                material_accessory.material_description = sample_accessory.accessory_description
                material_accessory.style =  sample.style
                material_accessory.consumption =  sample_accessory.consumption
                material_accessory.wastage =  sample_accessory.wastage
                material_accessory.unit =  sample_accessory.accessory_unit_merchant
                material_accessory.save()
                messages.success(request,"Accessory Added Successfully for sample and Material Section")
                
            else:
                messages.success(request,"Accessory Added Successfully")
                
                   
                
            return JsonResponse({'success': True})
        elif not accessory_sample_form.is_valid() and 'accessory_item' in request.POST:
            errors = accessory_sample_form.errors.as_json()
            messages.warning(request,"Accessory is not saved. Errors {}".format(accessory_sample_form.errors))

            return JsonResponse({'success': False, 'errors': errors})
        
    
        
        if size_scale_form.is_valid() and 'size_scale_create' in request.POST:
            size_scale = size_scale_form.save(commit=False)
            size_scale.sample=sample
           
            # request.session['scrollID'] = '#sizeScaleScroll'
            size_scale.save()
            messages.success(request,"Size Scale Entered Successfully")
            return JsonResponse({'success': True})
        elif not size_scale_form.is_valid() and 'size_scale_create' in request.POST:
            errors = size_scale_form.errors.as_json()
            messages.warning(request,"Size Scale ")

            return JsonResponse({'success': False, 'errors': errors})
        
        if fabric_package_form.is_valid() and 'fabric_package' in request.POST:
            description = fabric_package_form.cleaned_data['description']
            edd = fabric_package_form.cleaned_data['edd']
            fabric_package = sample_models.SampleCombinedMaterialDetails()
            fabric_package.sample= sample
            fabric_package.material_type = 'fabric_package'
            fabric_package.description=description
            fabric_package.edd=edd
            fabric_package.save()
            messages.success(request,"Fabric Package Information Entered")
            return JsonResponse({'success': True})
        elif not fabric_package_form.is_valid() and 'fabric_package' in request.POST:
            errors = fabric_package_form.errors.as_json()
            
            messages.warning(request,"Fabric Package is not inserted. Error {}".format(fabric_package_form.errors))
            return JsonResponse({'success': False, 'errors': errors})
        
        
        
        if accessory_package_form.is_valid() and 'accessory_package' in request.POST:
            description = accessory_package_form.cleaned_data['description']
            edd = accessory_package_form.cleaned_data['edd']
            accessory_package = sample_models.SampleCombinedMaterialDetails()
            accessory_package.sample= sample
            accessory_package.material_type = 'accessory_package'
            accessory_package.description=description
            accessory_package.edd=edd
            try:
                accessory_package.save()
                messages.success(request,"Accessory Package Information Entered")
                return JsonResponse({'success': True})
            
            except Exception as e:
                messages.warning(request,"Error {}".format(e))
                
                return JsonResponse({'success': False, 'errors': 'duplicated'})
             
            
        elif not accessory_package_form.is_valid() and 'accessory_package' in request.POST:
            errors = accessory_package_form.errors.as_json() 
            messages.warning(request,"Accessory Package is not inserted. Error {}".format(accessory_package_form.errors))
            return JsonResponse({'success': False, 'errors': errors})

        if fabric_sample_form.is_valid():
            fabric_samples_models.FabricSamples.objects.create(sample = sample, fabric_id = int(request.POST.get('hiddenInputFieldFabric')), required_quantity_merchant = fabric_sample_form.cleaned_data['required_quantity_merchant'], unit_merchant = fabric_sample_form.cleaned_data['unit_merchant'])
            messages.success(request, 'Fabric sample information is saved!!')
            return redirect('merchant_app_sample_details', id)
        
        

        




    fabric_info_list = fabric_samples_models.FabricSamples.objects.filter(sample = sample)
    fabric_package = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='fabric_package')

    
    accessory_info_list = accessory_samples_models.AccessorySamples.objects.filter(sample = sample)
    accessory_package = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='accessory_package')

    
    
    # wash_info_list = wash_sample_models.WashSamples.objects.filter(sample = sample)
    try:
        wash_sample = wash_sample_models.WashSamples.objects.get(sample=sample)
    except:
       wash_sample = None

    try:
        print_sample = print_sample_models.PrintSamples.objects.get(sample=sample)
    except:
        print_sample=None
    
    try:
        embroidery_sample = embroidery_sample_models.EmbroiderySamples.objects.get(sample=sample)
    except:
        embroidery_sample=None

    
    context = {
        'sample' : sample,
        'fabric_info_list' : fabric_info_list,
        'sample_buyer_comment_obj_status':sample_buyer_comment_obj_status,
        'sample_buyer_comment_obj_status_len':len(sample_buyer_comment_obj_status),

        # 'print_info_list' : print_info_list,
        # 'embroidery_info_list' : embroidery_info_list,
        # 'wash_info_list' : wash_info_list,
        'accessory_info_list' : accessory_info_list,
        'size_scales' : size_scales,
        'fabric_sample_form' : fabric_sample_form,
        
        # 'submission_condition' : submission_condition,
        'fabric_package':fabric_package,
        'fabric_package_len':len(fabric_package),
        'accessory_package':accessory_package,
        'accessory_package_len':len(accessory_package),
        'wash_sample':wash_sample,
        'print_sample':print_sample,
        'embroidery_sample':embroidery_sample,
        'size_scale_form':size_scale_form,
        'scrollID':scrollID,
        'fabric_package_form':fabric_package_form,
        'sample_fabric_form':sample_fabric_form,
        'accessory_package_form':accessory_package_form,
        'accessory_sample_form': accessory_sample_form,
        'wash_sample_form':wash_sample_form,
        'print_sample_form':print_sample_form,
        'embroidery_sample_form':embroidery_sample_form,
        'sample_buyer_comment':sample_buyer_comment,
        'BuyerCommentFormset':buyer_comment_formset,

    }

    return render(request, 'merchant_app/sample/details.html', context)

@login_required

def fabric_sample_delete_view(request, id):
    fabric_sample = fabric_samples_models.FabricSamples.objects.get(id = id)
    sample_id = fabric_sample.sample.id

    try:
        fabric_sample.delete()
        messages.success(request, 'Fabric Sample is deleted!!')
        return redirect('merchant_app_sample_details', sample_id)
    
    except:
        messages.error(request, 'Fabric Sample can not be deleted!!')
        return redirect('merchant_app_sample_details', sample_id)
    
@login_required

def fabric_sample_edit_view(request, id):
    fabric_sample = fabric_samples_models.FabricSamples.objects.get(id = id)
    form = sample_forms.FabricSampleForm(instance=fabric_sample)

    if request.method == 'POST':
        form = sample_forms.FabricSampleForm(request.POST, instance=fabric_sample)

        if form.is_valid():
            form.save()
            messages.success(request, 'Fabric Sample is updated!!')
            return redirect('merchant_app_sample_details', fabric_sample.sample.id)
    
    context = {
        'form' : form
    }

    return render(request, 'merchant_app/sample/fabric_sample_update.html', context)

@login_required

def accessory_sample_delete_view(request, id):
    accessory_sample = accessory_samples_models.AccessorySamples.objects.get(id = id)
    sample_id = accessory_sample.sample.id

    try:
        accessory_sample.delete()
        messages.success(request, 'Accessory Sample is deleted!!')
        return redirect('merchant_app_sample_details', sample_id)
    
    except:
        messages.error(request, 'Accessory Sample can not be deleted!!')
        return redirect('merchant_app_sample_details', sample_id)
    
@login_required

def accessory_sample_edit_view(request, id):
    accessory_sample = accessory_samples_models.AccessorySamples.objects.get(id = id)
    form = sample_forms.AccessorySampleForm(instance=accessory_sample)

    if request.method == 'POST':
        form = sample_forms.AccessorySampleForm(request.POST, instance=accessory_sample)

        if form.is_valid():
            form.save()
            messages.success(request, 'Accessory Sample is updated!!')
            return redirect('merchant_app_sample_details', accessory_sample.sample.id)
    
    context = {
        'form' : form
    }

    return render(request, 'merchant_app/sample/accessory_sample_update.html', context)

@login_required

def sample_buyer_feedback_update(request, id,pk):
    sample_buyer_obj = sample_models.Samples.objects.get(id = id)
    form = sample_forms.SampleBuyerFeedbackForm(instance = sample_buyer_obj)
    if request.method == 'POST':
        form = sample_forms.SampleBuyerFeedbackForm(request.POST,request.FILES, instance = sample_buyer_obj)
        if form.is_valid():
            update_techack=form.cleaned_data['update_techack']
            techpack_obj=form.cleaned_data['supportive_documents']
            buyer_approved_qty=form.cleaned_data['buyer_approved_qty']
            form = form.save(commit=False)
            form.buyer_rejected_qty = sample_buyer_obj.total_ordered_qty-buyer_approved_qty
            form.save()
            if update_techack == True:
                style_models.Styles.objects.filter(id=sample_buyer_obj.style.id).update(techpack=techpack_obj)
            messages.success(request, 'Buyer feedback information is updated!!')
            return redirect('merchant_app_sample_details', id)
        
    context = {
        'form' : form,
        'sample_buyer_obj':sample_buyer_obj,
    }

    return render(request, 'merchant_app/sample/buyer_feedback_update.html', context)

@login_required

def sample_buyer_feedback_delete(request, id,pk):
    sample_buyer_feedback=sample_models.Samples.objects.filter(id=id).update(extention_date=None,courier_date=None,courier_details=None,buyer_status=None,buyer_comment=None,buyer_approved_qty=0,buyer_rejected_qty=0,remarks=None,supportive_documents=None,reprogram_reason=None)
    messages.success(request, 'Buyer feedback information is deleted!!')
    return redirect('merchant_app_sample_details',id)
   

@login_required

def sample_submit_view(request, id):

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id = id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)

        try:
            sample = sample_models.Samples.objects.get(id = id, style__team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    size_objects = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample) 
    if len(size_objects) !=0:
        sample.sample_status_merchant_end = 'submitted'
        sample.save()
        messages.success(request, 'Sample is submitted for the approval!!')
        return redirect('merchant_app_sample_details', id)
    else:
        messages.error(request, 'Please Entry Sample Size Scale minimum one Then Submit')
        return redirect('merchant_app_sample_details', id)
@login_required

def sample_cancel_create_view(request, id):

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id = id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)

        try:
            sample = sample_models.Samples.objects.get(id = id, style__team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
  
    sample.sample_status_merchant_end = 'cancel'
    sample.save()
    messages.success(request, 'Sample is cancel !!')
    return redirect('merchant_app_sample_details', id)


@login_required

def sample_back_to_not_submit_view(request, id):

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id = id)
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)

        try:
            sample = sample_models.Samples.objects.get(id = id, style__team__id__in = list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    sample.sample_status_merchant_end = 'not_submitted'
    sample.save()
    messages.success(request, 'Sample is Not submitted')
    return redirect('merchant_app_sample_details', id)




@login_required

def sample_update_view(request,id):

    if request.user.is_superuser == True:

        try:
            sample = sample_models.Samples.objects.get(id = id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__mother_organization__id = request.user.mother_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)

        try:
            sample = sample_models.Samples.objects.get(id = id, style__team__id__in=list(teams))

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
        
    sample_form = sample_forms.SampleCreateForm(instance=sample)

    if request.user.is_superuser == True:
        sample_form.fields['style'].queryset = style_models.Styles.objects.all()
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        sample_form.fields['style'].queryset = style_models.Styles.objects.filter(mother_organization__id = request.user.mother_organization.id)

    elif request.user.marchant_user_type == 'merchant_sister_admin':
        sample_form.fields['style'].queryset = style_models.Styles.objects.filter(sister_organization_id__id=request.user.sister_organization.id)
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        sample_form.fields['style'].queryset = style_models.Styles.objects.filter(team__id__in = list(teams))
        
    size_scale_form = sample_forms.SampleSizeScaleFormset()
    style_form = sample_forms.StyleSpecSheetFoldingMethodForm(instance=sample.style)
    size_scales = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample)

    if request.method == "POST":
        style_form = sample_forms.StyleSpecSheetFoldingMethodForm(request.POST, request.FILES, instance=sample.style)
        sample_form = sample_forms.SampleCreateForm(request.POST, instance=sample)
        size_scale_form = sample_forms.SampleSizeScaleFormset(request.POST)

        if style_form.is_valid() and sample_form.is_valid():

            if size_scale_form.is_valid() and request.POST.get('booleanField') == 'ok':
                quantity = 0

                for item in size_scale_form:
                    quantity += item.cleaned_data['quantity']

                if sample_form.cleaned_data['sample_quantity'] == quantity:
                    style = style_models.Styles.objects.get(id = sample_form.cleaned_data['style'].id)
                    style.folding_method = style_form.cleaned_data['folding_method'] if style_form.cleaned_data['folding_method'] else style.folding_method
                    style.spec_sheet = style_form.cleaned_data['spec_sheet'] if style_form.cleaned_data['spec_sheet'] else style.spec_sheet
                    style.techpack = style_form.cleaned_data['techpack'] if style_form.cleaned_data['techpack'] else style.techpack

                    if style.is_cost_submit_status != 'Approved' and sample_form.cleaned_data['sample_type'] != 'Proto type':
                        messages.warning(request, f"{sample_form.cleaned_data['sample_type']} type requisition can not be created because style cost submit status is not approved")
                        return redirect('merchant_app_sample_update', id)

                    style.save()
                    sample = sample_form.save()
                    existing_size_scales = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample, sample__style=style)

                    for item in existing_size_scales:
                        item.delete()

                    for item in size_scale_form:
                        sample_size_quantity_models.SampleSizes.objects.create(sample = sample, color = item.cleaned_data['color'], size = item.cleaned_data['size'], quantity = item.cleaned_data['quantity'])

                    messages.success(request, 'Sample order is updated!!')
                    return redirect('merchant_app_sample_index')

                else:
                    messages.warning(request, 'Sample order is not updated for inserting wrong entry!!')
                    return redirect('merchant_app_sample_update', id)
                
            else:
                style = style_models.Styles.objects.get(id = sample_form.cleaned_data['style'].id)
                style.folding_method = style_form.cleaned_data['folding_method'] if style_form.cleaned_data['folding_method'] else style.folding_method
                style.spec_sheet = style_form.cleaned_data['spec_sheet'] if style_form.cleaned_data['spec_sheet'] else style.spec_sheet
                style.techpack = style_form.cleaned_data['techpack'] if style_form.cleaned_data['techpack'] else style.techpack

                if style.is_cost_submit_status != 'Approved' and sample_form.cleaned_data['sample_category'] != 'Proto type':
                    messages.warning(request, f"{sample_form.cleaned_data['sample_category']} type requisition can not be created because style cost submit status is not approved")
                    return redirect('merchant_app_sample_create')

                style.save()
                sample = sample_form.save()
                messages.success(request, 'Sample order is updated!!')
                return redirect('merchant_app_sample_index')


    context = {
        'sample_form' : sample_form,
        'size_scale_form' : size_scale_form,
        'style_form' : style_form,
        'size_scales' : size_scales
    }

    return render(request, 'merchant_app/sample/sample_update.html', context)




@login_required
def sample_accessory_unit_type(request):
    type_id = request.GET.get('item-id')
    accessory_materials = accessory_models.AccesoriesMaterials.objects.get(id=type_id)
   
    unit_type= accessory_unit_models.AccessoryUnits.objects.filter(type = accessory_materials.accesory.unit_type)
    
    # type = item.accesory.unit_type
    # type = item.accesory.unit_type
    context={
      'unit_type': unit_type  
    }
    return render(request, 'merchant_app/sample/accessory_unit_type/load_accessory_unit_type.html', context)
    # return render(request, 'hr_app/department/load_data/load_department.html', {'departments': departments})


@login_required
def ajax_material_delivery_form_load(request):
    style_id = request.GET.get('style_id')
    fabric_materials = fabric_models.FabricMaterials.objects.filter(style__id=style_id)
    accessory_materials = accessory_models.AccesoriesMaterials.objects.filter(style__id=style_id)
    if fabric_materials:
        FabricFormset = modelformset_factory(fabric_models.FabricMaterials, form=sample_forms.FabricSampleForm, extra=0)
        initial_data = [{'fabric': instance.fabric.composition}   for instance in fabric_materials ]
       
        fabric_formset = FabricFormset(queryset=fabric_materials,initial=initial_data,prefix='fabric_formset')
    else:
        fabric_formset = None
    if accessory_materials:
        AccessoryFormset = modelformset_factory(accessory_models.AccesoriesMaterials, form=sample_forms.AccessorySampleForm, extra=0)
        accessory_formset = AccessoryFormset(queryset=accessory_materials,prefix='accessory_formset')
    else:
        accessory_formset=None
    try:
        wash_details = wash_models.Washings.objects.get(style__id=style_id)
    except:
        wash_details = None
    try:
        print_details = print_models.Prints.objects.get(style__id=style_id)
    except:
        print_details=None
    try:
        embroidery_details = embroidery_models.Embroideries.objects.get(style__id=style_id)
    except:
        embroidery_details=None
    try:
        wash_instance = wash_models.Washings.objects.get(style__id=style_id,)
    except:
        wash_instance = None
    wash_form = sample_forms.WashSampleForm(prefix='wash', instance=wash_instance)
    # if wash_instance is not None:
    #     wash_form = sample_forms.WashSampleForm(initial={'name': wash_instance.name,'process_details':wash_instance.process_details,'supportive_documents': wash_instance.supportive_documents})

    try:
        print_instance = print_models.Prints.objects.get(style__id=style_id)
    except:
        print_instance = None



    print_form = sample_forms.PrintSampleForm(prefix='print_form', instance=print_instance)

    try:
        embroidery_instance = embroidery_models.Embroideries.objects.get(style__id=style_id)
    except:
        embroidery_instance = None
    embroidery_form = sample_forms.EmbroiderySampleForm(prefix='embroidery', instance=embroidery_instance)

    fabric_form = sample_forms.SampleFabricCombinedDelivery(prefix='fabric_package')
    accessory_form=sample_forms.SampleAccessoryCombinedDelivery(prefix='accessory_package')
    # combined_fabrics = sample_models.SampleCombinedMaterialDetails.objects.get(sample__style__id=style_id)
    try:
        combined_accessories = sample_models.SampleCombinedMaterialDetails.objects.get(sample__style__id=style_id,material_type='accessory_package')
    except:
        combined_accessories=None
    try:
        combined_fabrics = sample_models.SampleCombinedMaterialDetails.objects.get(sample__style__id=style_id,material_type='fabric_package')
    except:
        combined_fabrics=None

  
    
    

    context = {
        'FabricFormset':fabric_formset,
        'AccessoryFormset':accessory_formset,
        'WashDetailddds': wash_details,
        'PrintDetailsdd': print_details,
        'EmbroideryDetailsdd': embroidery_details,
        'fabric_form': fabric_form,
        'accessory_form':accessory_form,
        'wash_form': wash_form,
        'print_form': print_form,
        'embroidery_form': embroidery_form,
        'combined_fabrics':combined_fabrics,
        'combined_accessories':combined_accessories


    }
    return render(request, 'merchant_app/sample/material_delivery/material_delivery_from.html', context)
   

@login_required
def ajax_sample_details_load(request):
    id = request.GET.get('sample_id')
    sample = sample_models.Samples.objects.get(id=id)
    material_dict = {}
    material_dict['fabrics'] = None
    fabrics = fabric_samples_models.FabricSamples.objects.filter(sample=sample)
    size_scales = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample)
    fabric_info_list = fabric_samples_models.FabricSamples.objects.filter(sample = sample)
    fabric_package = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='fabric_package')
    accessory_info_list = accessory_samples_models.AccessorySamples.objects.filter(sample = sample)
    accessory_package = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='accessory_package')

    # wash_info_list = wash_sample_models.WashSamples.objects.filter(sample = sample)
    try:
        wash_sample = wash_sample_models.WashSamples.objects.get(sample=sample)
    except:
       wash_sample = None
    try:
        print_sample = print_sample_models.PrintSamples.objects.get(sample=sample)
    except:
        print_sample=None
    
    try:
        embroidery_sample = embroidery_sample_models.EmbroiderySamples.objects.get(sample=sample)
    except:
        embroidery_sample=None

    size_qty = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample)
    # wash=sample_models.SampleCombinedMaterialDetails.objects.get(sample=sample, material_type="wash_details")

    material_dict['fabrics']=fabrics
    # material_dict['fabric_package']=fabric_package
    # material_dict['accessory_package']=accessory_package
    # material_dict['wash']=wash

    context = {
        'materials':material_dict,
        'sample':sample,
        'size_scales':size_scales,
        'fabric_info_list':fabric_info_list,
        'fabric_package':fabric_package,
        'accessory_info_list':accessory_info_list,
        'accessory_package':accessory_package,
        'wash_sample':wash_sample,
        'print_sample':print_sample,
        'embroidery_sample':embroidery_sample,

        'size_qty':size_qty
    }
    return render(request, 'merchant_app/sample/sample_details_load.html',context)


@login_required
def ajax_sample_rcv_status_load(request):
    id = request.GET.get('sample_id')
    sample = sample_models.Samples.objects.get(id=id)
    material_dict = {}
    material_dict['fabrics'] = None
    fabrics = fabric_samples_models.FabricSamples.objects.filter(sample=sample)
    size_scales = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample)
    fabric_info_list = fabric_samples_models.FabricSamples.objects.filter(sample = sample)
    fabric_package = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='fabric_package')
    accessory_info_list = accessory_samples_models.AccessorySamples.objects.filter(sample = sample)
    accessory_package = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='accessory_package')

    
    # wash_info_list = wash_sample_models.WashSamples.objects.filter(sample = sample)
    try:
        wash_sample = wash_sample_models.WashSamples.objects.get(sample=sample)
    except:
       wash_sample = None
    try:
        print_sample = print_sample_models.PrintSamples.objects.get(sample=sample)
    except:
        print_sample=None
    
    try:
        embroidery_sample = embroidery_sample_models.EmbroiderySamples.objects.get(sample=sample)
    except:
        embroidery_sample=None

    size_qty = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample)
    # wash=sample_models.SampleCombinedMaterialDetails.objects.get(sample=sample, material_type="wash_details")

    material_dict['fabrics']=fabrics
    # material_dict['fabric_package']=fabric_package
    # material_dict['accessory_package']=accessory_package
    # material_dict['wash']=wash

    context = {
        'materials':material_dict,
        'sample':sample,
        'size_scales':size_scales,
        'fabric_info_list':fabric_info_list,
        'fabric_package':fabric_package,
        'accessory_info_list':accessory_info_list,
        'accessory_package':accessory_package,
        'wash_sample':wash_sample,
        'print_sample':print_sample,
        'embroidery_sample':embroidery_sample,

        'size_qty':size_qty
    }
    return render(request, 'merchant_app/sample/sample_rcv_status_load.html',context)


@login_required
def ajax_sample_details_all_submission_load(request):
    id = request.GET.get('sample_id')
    sample = sample_models.Samples.objects.get(id=id)
    fabric_item_obj=fabric_samples_models.FabricSamples.objects.filter(sample__id=sample.id).exclude(material_receive_date_sample = None)
    accessory_item_obj=accessory_samples_models.AccessorySamples.objects.filter(sample__id=sample.id).exclude(material_receive_date_sample = None)
    sample_size_obj=sample_size_quantity_models.SampleSizes.objects.filter(sample__id=sample.id).exclude(submission_quantity=None)
    context = {
        'sample':sample,
        'fabric_item_obj':fabric_item_obj,
        'accessory_item_obj':accessory_item_obj,
        'sample_size_obj':sample_size_obj,
    }
    return render(request, 'merchant_app/sample/producation_modal_details_load.html',context)


@login_required
def size_scale_delete_view(request, id,sample_id):
    try:
        size_objects = sample_size_quantity_models.SampleSizes.objects.get(id=id)
        size_objects.delete()
        messages.success(request,"Success: Size Scale Quantity is deleted!!")
        return redirect('merchant_app_sample_details', sample_id)
    except Exception as e:
        messages.warning(request, "Item is not deleted")
        return redirect('merchant_app_sample_details', sample_id)

@login_required
def accessory_item_delete_view(request, id,sample_id):
    try:
        accesssory_item = accessory_samples_models.AccessorySamples.objects.get(id=id)
        accesssory_item.delete()
        messages.success(request,"Success:  Accessory is deleted !")
        return redirect('merchant_app_sample_details', sample_id)
    except Exception as e:
        messages.warning(request, "Item is not deleted")
        return redirect('merchant_app_sample_details', sample_id)
@login_required
def accessory_item_package_delete_view(request, id,sample_id):
    try:
        accesssory_item = sample_models.SampleCombinedMaterialDetails.objects.get(id=id)
        accesssory_item.delete()
        messages.success(request,"Success:  Accessory Package is deleted !")
        return redirect('merchant_app_sample_details', sample_id)
    except Exception as e:
        messages.warning(request, "Package is not deleted")
        return redirect('merchant_app_sample_details', sample_id)
    
@login_required
def fabric_item_delete_view(request, id,sample_id):
    # try:
        fabric_item = fabric_samples_models.FabricSamples.objects.get(id=id)
        fabric_item.delete()
        messages.success(request,"Success:  Fabric is deleted !")
        return redirect('merchant_app_sample_details', sample_id)
    # except Exception as e:
    #     messages.warning(request, "Fabric is not deleted")
    #     return redirect('merchant_app_sample_details', sample_id)
    

@login_required
def fabric_item_package_delete_view(request, id,sample_id):
    try:
        fabric_item = sample_models.SampleCombinedMaterialDetails.objects.get(id=id)
        fabric_item.delete()
        messages.success(request,"Success:  Fabric Package is deleted !")
        return redirect('merchant_app_sample_details', sample_id)
    except Exception as e:
        messages.warning(request, "Fabric package is not deleted")
        return redirect('merchant_app_sample_details', sample_id)






@login_required
def wash_item_delete_view(request, id,sample_id):
    try:
        wash_item = wash_sample_models.WashSamples.objects.get(id=id)
        wash_item.delete()
        messages.success(request,"Success:  Wash is deleted !")
        return redirect('merchant_app_sample_details', sample_id)
    except Exception as e:
        messages.warning(request, "Wash is not deleted. {}".format(e))
        return redirect('merchant_app_sample_details', sample_id)

@login_required
def print_item_delete_view(request, id,sample_id):
    try:
        print_item = print_sample_models.PrintSamples.objects.get(id=id)
        print_item.delete()
        messages.success(request,"Success:  Print is deleted !")
        return redirect('merchant_app_sample_details', sample_id)
    except Exception as e:
        messages.warning(request, "Print is not deleted. {}".format(e))
        return redirect('merchant_app_sample_details', sample_id)
    
@login_required
def embroidery_item_delete_view(request, id,sample_id):
    try:
        embroidery_item = embroidery_sample_models.EmbroiderySamples.objects.get(id=id)
        embroidery_item.delete()
        messages.success(request,"Success:  Embroidery is deleted !")
        return redirect('merchant_app_sample_details', sample_id)
    except Exception as e:
        messages.warning(request, "Embroidery is not deleted. {}".format(e))
        return redirect('merchant_app_sample_details', sample_id)




@login_required
def ajax_accessory_unit_load(request):

    accessory_id = request.GET.get('accessoryID')
    accessories = accessory_models.Accesories.objects.get(id=accessory_id)
    units = accessory_unit_models.AccessoryUnits.objects.filter(type = accessories.unit_type)

    context = {
        'units' : units
    }

    return render(request, 'merchant_app/settings/accessory_unit_conversion/ajax_unit.html', context)
