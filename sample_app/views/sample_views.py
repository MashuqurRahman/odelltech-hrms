from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from sample_app.models import sample_models, sample_size_quantity_models, sample_department_models, fabric_samples_models, accessory_samples_models, wash_sample_models, embroidery_sample_models, print_sample_models,sample_user_management_models
from merchant_app.models import wash_models, embroidery_models, print_models,accessory_unit_models,fabric_models,accessory_models
from sample_app.forms import sample_forms
from django.forms import formset_factory
from datetime import datetime, timedelta
from django.utils import timezone
from django.http import JsonResponse
from ..views import global_function
from django.forms import modelformset_factory
@login_required

def sample_index_view(request):
    sixty_days_ago = timezone.now() - timedelta(days=60)
    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.filter(sample_status_merchant_end='submitted',requisition_raise_date__gte=sixty_days_ago).order_by('-updated_at', '-id')| sample_models.Samples.objects.filter(sample_status_merchant_end='cancel',requisition_raise_date__gte=sixty_days_ago).order_by('-updated_at', '-id')
    
    elif request.user.sample_user_type == 'coordinator':
       
        try:
            sample = sample_models.Samples.objects.filter(sample_status_merchant_end='submitted',requisition_raise_date__gte=sixty_days_ago).order_by('-updated_at', '-id')|sample_models.Samples.objects.filter(sample_status_merchant_end='cancel',requisition_raise_date__gte=sixty_days_ago).order_by('-updated_at', '-id')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.sample_user_type =='section_head':

        try:
            sample = sample_models.Samples.objects.filter(sample_status_merchant_end='submitted',requisition_raise_date__gte=sixty_days_ago)|sample_models.Samples.objects.filter(sample_status_merchant_end='cancel',requisition_raise_date__gte=sixty_days_ago).order_by('-updated_at', '-id')

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.sample_user_type == 'sample_department_admin' or request.user.sample_user_type == 'sample_department_regular_user':
        department= sample_user_management_models.SampleUsers.objects.get(user = request.user)

        try:
            sample = sample_models.Samples.objects.filter(sample_assigned_to=department.department, sample_status_sample_end='Department Assigned').order_by('-updated_at', '-id')|sample_models.Samples.objects.filter(sample_status_merchant_end='cancel',requisition_raise_date__gte=sixty_days_ago,sample_status_sample_end='Department Assigned').order_by('-updated_at', '-id')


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

    return render(request, 'sample_app/sample/index.html', context)



@login_required

def search_sample_view(request):
    sixty_days_ago = timezone.now() - timedelta(days=60)
    search_input= request.GET.get('search_input')     
    if request.user.is_superuser == True:   
        if search_input == None:
            messages.warning(request, "Please enter a value to search")
            return redirect("sample_app_sample_index")

        sample = (sample_models.Samples.objects.filter(style__style_number__icontains=search_input,sample_status_merchant_end='submitted',requisition_raise_date__gte=sixty_days_ago)|sample_models.Samples.objects.filter(style__buyer__icontains=search_input,sample_status_merchant_end='submitted',requisition_raise_date__gte=sixty_days_ago)|sample_models.Samples.objects.filter(style__style_description__icontains=search_input,sample_status_merchant_end='submitted',requisition_raise_date__gte=sixty_days_ago)).order_by('-id')
        sample_list=[]
        for item in sample:
            sample_status=global_function.sample__material_rcv_status(item) 
            sample_list.append({
                'sample':item,
                'material_rcv_status':sample_status
            })

    
        return render(request, 'sample_app/sample/search.html', {'sample': sample,'sample_list':sample_list, 'today':timezone.now().date() })
    elif request.user.sample_user_type == 'coordinator':
        if search_input == None:
            messages.warning(request, "Please enter a value to search")
            return redirect("sample_app_sample_index")

        sample = (sample_models.Samples.objects.filter(style__style_number__icontains=search_input,sample_status_merchant_end='submitted',requisition_raise_date__gte=sixty_days_ago)|sample_models.Samples.objects.filter(style__buyer__icontains=search_input,sample_status_merchant_end='submitted',requisition_raise_date__gte=sixty_days_ago)|sample_models.Samples.objects.filter(style__style_description__icontains=search_input,sample_status_merchant_end='submitted',requisition_raise_date__gte=sixty_days_ago)).order_by('-id')
        sample_list=[]
        for item in sample:
            sample_status=global_function.sample__material_rcv_status(item) 
            sample_list.append({
                'sample':item,
                'material_rcv_status':sample_status
            })

    
        return render(request, 'sample_app/sample/search.html', {'sample': sample,'sample_list':sample_list, 'today':timezone.now().date() })







@login_required

def sample_details_view(request, id):
    

    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id = id)
    
    elif request.user.sample_user_type == 'coordinator':

        sixty_days_ago = timezone.now() - timedelta(days=60)
        try:
            sample = sample_models.Samples.objects.get(id=id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        try:
            sample = sample_models.Samples.objects.get(id = id, style__sister_organization_id__id=request.user.sister_organization.id)
        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    fabric_materials = fabric_models.FabricMaterials.objects.filter(style = sample.style)
    accessory_materials = accessory_models.AccesoriesMaterials.objects.filter(style = sample.style)
    wash_materials = wash_models.Washings.objects.filter(style = sample.style)
    print_materials = print_models.Prints.objects.filter(style = sample.style)
    embroidery_materials = embroidery_models.Embroideries.objects.filter(style = sample.style)
    size_scales = sample_size_quantity_models.SampleSizes.objects.filter(sample=sample)
    # form = sample_forms.SampleBuyerFeedbackForm()
    # buyer_feedback_form_condition = not sample.extention_date and not sample.courier_date and not sample.courier_details and not sample.buyer_status and not sample.remarks
    fabric_sample_form = sample_forms.FabricSampleForm()
    
    # accessory_sample_form_for = sample_forms.AccessorySampleForm()
    # query_sets = []
    # if accessory_materials:

    #     for accessory_sample_form, item in zip(accessory_sample_form, accessory_materials):  
    #         try:       
    #             accessory_sample_form.fields['accessory_unit_merchant'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type = item.accesory.unit_type)
    #         except:
    #             pass
    created_fabric_sample = fabric_samples_models.FabricSamples.objects.filter(sample = sample).values_list('fabric__id', flat=True)
    created_accessory_sample = accessory_samples_models.AccessorySamples.objects.filter(sample = sample).values_list('accessory__id', flat=True)
    pending_fabric = fabric_models.FabricMaterials.objects.filter(style = sample.style).exclude(id__in=list(created_fabric_sample))
    pending_accessory = accessory_models.AccesoriesMaterials.objects.filter(style = sample.style).exclude(id__in=list(created_accessory_sample))
    sample_buyer_comment = sample_models.Samples.objects.filter(style__id=sample.style.id)
    
    scrollID=request.session.get('scrollID', None)
    if request.method == 'POST':
        print("FILES", request.FILES)
        
        fabric_sample_form = sample_forms.FabricSampleForm(request.POST)
        
  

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
        'sample_buyer_comment' : sample_buyer_comment,
        'accessory_info_list' : accessory_info_list,
        'size_scales' : size_scales,
        'fabric_sample_form' : fabric_sample_form,
        'fabric_package':fabric_package,
        'accessory_package':accessory_package,
        'wash_sample':wash_sample,
        'print_sample':print_sample,
        'embroidery_sample':embroidery_sample,
        'scrollID':scrollID,
    }
    return render(request, 'sample_app/sample/details.html', context)

@login_required
def sample_submission_create_views(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        sample_size_obj=sample_size_quantity_models.SampleSizes.objects.filter(sample__id=sample.id)
        form=sample_forms.SampleSubmissonCreateForm(instance=sample)
        SampleFormset = modelformset_factory(sample_size_quantity_models.SampleSizes, form=sample_forms.SampleSizeCreateForm, extra=0)
        sample_formset = SampleFormset(queryset=sample_size_obj,prefix='sample_formset')
        special_form=sample_forms.SampleSubmissonSpecialCommentCreateForm(instance=sample)
        if request.method == 'POST':
            form=sample_forms.SampleSubmissonCreateForm(request.POST,instance=sample)
            special_form=sample_forms.SampleSubmissonSpecialCommentCreateForm(request.POST,instance=sample)
            # print('special_form',special_form)
            sample_formset = SampleFormset(request.POST,prefix='sample_formset')
            if form.is_valid():
                sample = sample_models.Samples.objects.filter(id=id).update(sample_deliver_employee=form.cleaned_data['sample_deliver_employee'],sample_submission_date=form.cleaned_data['sample_submission_date'],sample_status_sample_end='submitted')
            if sample_formset.is_valid():
                for form in sample_formset:
                    submission_quantity = form.cleaned_data.get('submission_quantity')
                    if submission_quantity is not None:
                        form.save()
            if special_form.is_valid():
                sample = sample_models.Samples.objects.filter(id=id).update(smooth_production_remarks=special_form.cleaned_data['smooth_production_remarks'],better_workmanship_remarks=special_form.cleaned_data['better_workmanship_remarks'],increasing_output_remarks=special_form.cleaned_data['increasing_output_remarks'],iron_section_remarks=special_form.cleaned_data['iron_section_remarks'],finishing_section_remarks=special_form.cleaned_data['finishing_section_remarks'])

                # special_form.save()
            messages.success(request, 'Success: Sample Submission is Created !!')
            return redirect('sample_app_sample_submission', id)  
        context={
            'form':form,
            'sample':sample,
            'SampleFormset':sample_formset,
            'sample_size_obj':sample_size_obj,
            'special_form':special_form,

        }
        return render(request, 'sample_app/sample/submission.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')



@login_required
def sample_submission_delete_views(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.filter(id=id).update(sample_deliver_employee=None,sample_submission_date=None,delivery_to=None)
        messages.success(request, 'Sample Submission Delete!!')
        return redirect('sample_app_sample_submission', id)  
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def sample_submission_qty_delete_views(request, pk, id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample_qty = sample_size_quantity_models.SampleSizes.objects.filter(id=id).update(submission_quantity=None)
        messages.success(request, 'Success: Sample Submission Size Wise Quantity is deleted !!')
        return redirect('sample_app_sample_submission', pk)  
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')



@login_required
def sample_planning_create_views(request,id):
    if request.user.is_superuser == True:
        sample = sample_models.Samples.objects.get(id=id)
        form=sample_forms.SamplePlanningCreateForm(instance=sample)
        if request.method == 'POST':
            form=sample_forms.SamplePlanningCreateForm(request.POST,instance=sample)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Create Planing !!')
        context={
            'form':form,
            'sample':sample
        }
        return render(request, 'sample_app/sample/planning.html', context)
    elif request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        form=sample_forms.SamplePlanningCreateForm(instance=sample)
        if request.method == 'POST':
            form=sample_forms.SamplePlanningCreateForm(request.POST,instance=sample)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Create Planing !!')
        context={
            'form':form,
            'sample':sample
        }
        return render(request, 'sample_app/sample/planning.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')


@login_required
def sample_planning_update_views(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        form=sample_forms.SamplePlanningCreateForm(instance=sample)
        if request.method == 'POST':
            form=sample_forms.SamplePlanningCreateForm(request.POST,instance=sample)
            if form.is_valid():
                form.save()
                messages.success(request, 'Success: Planning is updated')
                return redirect('sample_app_sample_planning', id)  
        context={
            'form':form,
            'sample':sample
        }
        return render(request, 'sample_app/sample/planning_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required
def sample_planning_delete_views(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.filter(id=id).update(sample_section=None,planned_pattern_date=None,planned_sewing_date=None,planned_wash_date=None,planned_print_date=None,planned_embroidery_date=None,planned_submission_date=None)
        messages.success(request, 'Success: Material Planning is deleted')
        return redirect('sample_app_sample_planning', id)  
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def sample_production_create_views(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        original_status_sample_end = sample.sample_status_sample_end
        print('original_status_sample_end',original_status_sample_end)
        form=sample_forms.SampleProductionCreateForm(instance=sample)
        if request.method == 'POST':
            form=sample_forms.SampleProductionCreateForm(request.POST,instance=sample)

            if form.is_valid():
                sample_status_sample_end=form.cleaned_data['sample_status_sample_end']
                actual_submission_date=form.cleaned_data['sample_end_actual_submission_date']
                actual_pattern_date=form.cleaned_data['actual_pattern_date']
                pattern_difficultie=form.cleaned_data['pattern_difficultie']
                actual_sewing_date=form.cleaned_data['actual_sewing_date']
                actual_wash_date=form.cleaned_data['actual_wash_date']
                actual_print_date=form.cleaned_data['actual_print_date']
                actual_embroidery_date=form.cleaned_data['actual_embroidery_date']
                actual_cutting_date=form.cleaned_data['actual_cutting_date']
                cutting_difficultie=form.cleaned_data['cutting_difficultie']
                sewing_difficultie=form.cleaned_data['sewing_difficultie']
                print_difficultie=form.cleaned_data['print_difficultie']
                embroidery_difficultie=form.cleaned_data['embroidery_difficultie']
                actual_finishing_date=form.cleaned_data['actual_finishing_date']
                finishing_difficultie=form.cleaned_data['finishing_difficultie']
                wash_difficultie=form.cleaned_data['wash_difficultie']
                actual_packing_date=form.cleaned_data['actual_packing_date']
                packing_difficultie=form.cleaned_data['packing_difficultie']
                other_difficultie=form.cleaned_data['other_difficultie']
                test_sample=form.cleaned_data['test_sample']
                test_difficultie=form.cleaned_data['test_difficultie']
                if sample_status_sample_end == "cancel":
                    if sample.sample_status_merchant_end == "cancel":
                        sample_status_sample_end = "cancel"
                    else:
                        sample_status_sample_end = original_status_sample_end
                    


                sample_models.Samples.objects.filter(id=id).update(actual_pattern_date=actual_pattern_date,actual_sewing_date=actual_sewing_date,actual_wash_date=actual_wash_date,actual_print_date=actual_print_date,actual_embroidery_date=actual_embroidery_date,sample_status_sample_end=sample_status_sample_end,sample_end_actual_submission_date=actual_submission_date,pattern_difficultie=pattern_difficultie,test_sample=test_sample,actual_cutting_date=actual_cutting_date,cutting_difficultie=cutting_difficultie,sewing_difficultie=sewing_difficultie,print_difficultie=print_difficultie,embroidery_difficultie=embroidery_difficultie,wash_difficultie=wash_difficultie,actual_finishing_date=actual_finishing_date,finishing_difficultie=finishing_difficultie,actual_packing_date=actual_packing_date,packing_difficultie=packing_difficultie,other_difficultie=other_difficultie,test_difficultie=test_difficultie)
                print('other_difficultie',other_difficultie=='' )
                if actual_pattern_date is None and pattern_difficultie is not None :
                    print('actual_pattern_date',actual_pattern_date)
                    sample_models.Samples.objects.filter(id=id).update(pattern_difficultie=None)
                if test_sample is None and test_difficultie is not None:
                    sample_models.Samples.objects.filter(id=id).update(test_difficultie=None)
                if actual_cutting_date is None and cutting_difficultie is not None:
                    sample_models.Samples.objects.filter(id=id).update(cutting_difficultie=None)
                if actual_sewing_date is None and sewing_difficultie is not None:
                    sample_models.Samples.objects.filter(id=id).update(sewing_difficultie=None)
                if actual_print_date is None and print_difficultie is not None:
                    sample_models.Samples.objects.filter(id=id).update(print_difficultie=None)
                if actual_embroidery_date is None and embroidery_difficultie is not None:
                    sample_models.Samples.objects.filter(id=id).update(embroidery_difficultie=None)
                if actual_wash_date is None and wash_difficultie is not None:
                    sample_models.Samples.objects.filter(id=id).update(wash_difficultie=None)
                if actual_finishing_date is None and finishing_difficultie is not None:
                    sample_models.Samples.objects.filter(id=id).update(finishing_difficultie=None)
                if actual_packing_date is None and packing_difficultie is not None:
                    sample_models.Samples.objects.filter(id=id).update(packing_difficultie=None)
                if other_difficultie == '':
                    sample_models.Samples.objects.filter(id=id).update(other_difficultie=None)
                messages.success(request, 'Production Status Is Saved!!')
                return redirect('sample_app_production_create', id) 
                # print('datetime.date.today',timezone.now())
                # print(form.cleaned_data['actual_submission_date'])
                # form.save()
        context={
            'form':form,
            'sample':sample
        }
        return render(request, 'sample_app/sample/production.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required
def sample_production_details_views(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
    
        context={
            'sample':sample
        }
        return render(request, 'sample_app/sample/production_details.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
    
@login_required
def material_receiving_create_views(request,id):

    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        trim_form=sample_forms.TrimCardreceivingForm()
        fabric_item_obj=fabric_samples_models.FabricSamples.objects.filter(sample__id=sample.id,material_receive_date_sample=None)
        item_fabric_obj=fabric_samples_models.FabricSamples.objects.filter(sample__id=sample.id).exclude(material_receive_date_sample=None)
        print('item_fabric_obj',item_fabric_obj)
        accessory_item_obj=accessory_samples_models.AccessorySamples.objects.filter(sample__id=sample.id,material_receive_date_sample=None)
        item_accessory_obj=accessory_samples_models.AccessorySamples.objects.filter(sample__id=sample.id).exclude(material_receive_date_sample=None)
        FabricFormset = modelformset_factory(fabric_samples_models.FabricSamples, form=sample_forms.SuperUserMaterialReceivingFabricForm, extra=0)
        AccessoryFormset = modelformset_factory(accessory_samples_models.AccessorySamples, form=sample_forms.SuperUserMaterialReceivingAccessoryForm, extra=0)
        accessory_formset = AccessoryFormset(queryset=accessory_item_obj,prefix='accessory_formset')
        fabric_formset = FabricFormset(queryset=fabric_item_obj,prefix='fabric_formset')
        try:
            fabric_package_obj=sample_models.SampleCombinedMaterialDetails.objects.get(sample=sample,material_type='fabric_package')
        except:
            fabric_package_obj=None
        try:
            accessory_package_obj=sample_models.SampleCombinedMaterialDetails.objects.get(sample=sample,material_type='accessory_package')
        except:
            accessory_package_obj=None
        fabric_package_form=sample_forms.SuperUserFabricReceivingFabricForm(instance=fabric_package_obj)
        accessory_package_form=sample_forms.SuperUserReceivingAccessoryForm(instance=accessory_package_obj)
        if fabric_package_obj:
            fabric_package_obj_from=1
        else:
            fabric_package_obj_from=0
        if accessory_package_obj:
            accessory_package_obj_from=1
        else:
            accessory_package_obj_from=0 
        if request.method == 'POST':
            trim_form=sample_forms.TrimCardreceivingForm(request.POST)
            fabric_formset = FabricFormset(request.POST,prefix='fabric_formset')
            print('fabric_formset',fabric_formset.errors)
            accessory_formset = AccessoryFormset(request.POST,prefix='accessory_formset')
            fabric_package_form=sample_forms.SuperUserFabricReceivingFabricForm(request.POST,instance=fabric_package_obj)
            print('accessory_formset',fabric_package_form.errors)
            accessory_package_form=sample_forms.SuperUserReceivingAccessoryForm(request.POST,instance=accessory_package_obj)

            if trim_form.is_valid():
                trim=trim_form.cleaned_data['trim_card_receiving']
                if trim == 'no' or trim == 'yes':
                    sample_obj=sample_models.Samples.objects.filter(id=id).update(trim_card_rcv=trim)
                    messages.success(request, 'Success: Trim Card Info Added Successfully')
            if fabric_package_obj_from == 1 :
                # print('njcjjjj')
                if fabric_package_form.is_valid():
                    form=fabric_package_form.save(commit=False)
                    form.material_receive_date_sample=fabric_package_form.cleaned_data['material_receive_date_sample_fabric']
                    if fabric_package_form.cleaned_data['material_receive_date_sample_fabric'] is not None:
                        form.save()
                    form.save()
                    receive_date = fabric_package_form.cleaned_data['material_receive_date_sample_fabric']
                    print('njcjjjj',receive_date)
                    if receive_date:
                        messages.success(request, 'Success: Fabric Package Receiving Added Successfully')
            if accessory_package_obj_from == 1:
                if accessory_package_form.is_valid():
                    form=accessory_package_form.save(commit=False)
                    form.material_receive_date_sample=accessory_package_form.cleaned_data['material_receive_date_sample']
                    form.remarks=accessory_package_form.cleaned_data['accessory_remarks']
                    if accessory_package_form.cleaned_data['material_receive_date_sample'] is not None:
                        form.save()
                    receive_date = accessory_package_form.cleaned_data.get('material_receive_date_sample')
                    if receive_date:
                        messages.success(request, 'Success: Accessory Package Receiving Added Successfully')
            if len(fabric_item_obj) != 0:
                if fabric_formset.is_valid():
                    for form in fabric_formset:
                        receive_date = form.cleaned_data.get('material_receive_date_sample')
                        received_quantity_sample = form.cleaned_data.get('deliverable_quantity_merchant')
                        # if received_quantity_sample is None:
                        #     messages.error(request, 'Deliverable quantity must be at least 1.')
                        #     return redirect('sample_app_material_receiving_create', id) 
                        if receive_date is not None and received_quantity_sample :
                            form = form.save(commit=False)
                            fabric_form_obj=fabric_samples_models.FabricSamples.objects.get(id=form.id)
                            form.received_quantity_sample = received_quantity_sample
                            form.deliverable_quantity_merchant = fabric_form_obj.deliverable_quantity_merchant
                            form.save()
                    messages.success(request, 'Success: Material Receiving  Fabric Added Successfully')
            if len(accessory_item_obj) != 0:
                if accessory_formset.is_valid() :
                    for form in accessory_formset:
                        receive_date = form.cleaned_data.get('material_receive_date_sample')
                        accessory_required_quantity_sample = form.cleaned_data.get('accessory_deliverable_quantity_merchant')
                        # if accessory_required_quantity_sample is None:
                        #     messages.error(request, 'Deliverable quantity must be at least 1.')
                        #     return redirect('sample_app_material_receiving_create', id) 
                        if receive_date is not None and accessory_required_quantity_sample:
                            form = form.save(commit=False)
                            accessory_form_obj=accessory_samples_models.AccessorySamples.objects.get(id=form.id)
                            form.accessory_required_quantity_sample = accessory_required_quantity_sample
                            form.accessory_deliverable_quantity_merchant = accessory_form_obj.accessory_deliverable_quantity_merchant
                            form.save()
                    messages.success(request, 'Success: Material Receiving  Accessory Added Successfully')
            return redirect('sample_app_material_receiving_create', id) 
        
            # messages.error(request, 'Error: At least one form is invalid!')
            # return redirect('sample_app_material_receiving_create', id)  
            # 
        # print('cc',fabric_formset)
    
        # if fabric_package_form and 
        # if sample.trim_card_rcv is not None  and  accessory_package_obj and fabric_package_obj :
        #     button_status=True
        # print('fabric_package_obj',fabric_package_obj)
        if item_fabric_obj:
            fabric_package_obj_from=0
        if accessory_item_obj:
            accessory_package_form=0
        print('fabric_package_obj_from',fabric_package_obj_from,'item_fabric_obj',item_fabric_obj)
        # if sample.trim_card_rcv is not None  and  fabric_item_obj and accessory_item_obj :
        #     button_status=True
        context={
            'sample':sample,
            'trim_form':trim_form,
            'item_fabric_obj':item_fabric_obj,
            'FabricFormset':fabric_formset,
            'FabricFormsetlen':len(fabric_formset),
            'fabric_item_obj':fabric_item_obj,
            'item_accessory_obj':item_accessory_obj,
            'fabric_item_package_obj':fabric_package_obj_from,
            'AccessoryFormset':accessory_formset,
            'AccessoryFormsetlen':len(accessory_formset),
            'accessory_item_obj':accessory_item_obj,
            'accessory_item_package_obj':accessory_package_obj_from,
            'fabric_package_form':fabric_package_form,
            'fabric_package_obj':fabric_package_obj,
            'accessory_package_form':accessory_package_form,
            'accessory_package_obj':accessory_package_obj,
            # 'button_status':button_status,
        }
        return render(request, 'sample_app/sample/material_receiving/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def material_receiving_fabric_delete_views(request, pk, id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        fabric_item_obj=fabric_samples_models.FabricSamples.objects.filter(sample__id=pk,id=id).update(material_receive_date_sample=None,received_quantity_sample=None,remarks='N/A')
        messages.success(request, 'Success: Material Receiving Fabrics is deleted')
        return redirect('sample_app_material_receiving_create', pk)  
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def material_receiving_package_delete_views(request, pk, id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        fabric_item_obj=sample_models.SampleCombinedMaterialDetails.objects.filter(sample__id=pk,id=id).update(material_receive_date_sample=None,remarks='N/A')
        messages.success(request, 'Success: Material Receiving Fabric Package is deleted')
        return redirect('sample_app_material_receiving_create', pk)  
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required
def material_receiving_trim_card_delete_views(request, pk):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        # fabric_item_obj=fabric_samples_models.FabricSamples.objects.filter(sample__id=pk,id=id).update(material_receive_date_sample=None,received_quantity_sample=None,remarks=None)
        sample_obj=sample_models.Samples.objects.filter(id=pk).update(trim_card_rcv=None)
        messages.success(request, 'Success: Material Receiving Trim Card Receive is deleted')
        return redirect('sample_app_material_receiving_create', pk)  
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required
def material_receiving_accessory_delete_views(request, pk, id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        accessory_item_obj=accessory_samples_models.AccessorySamples.objects.filter(sample__id=pk,id=id).update(material_receive_date_sample=None,accessory_required_quantity_sample=None,remarks='N/A')
        messages.success(request, 'Success: Material Receiving Accessories is deleted')
        return redirect('sample_app_material_receiving_create', pk)  
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required
def sample_accessory_receive_sataus_create_views(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        accessory_sample = accessory_samples_models.AccessorySamples.objects.filter(sample=sample)
        completed_accessory_id_list = []
        incompleted_accessory_id_list = []

        for item in accessory_sample:

            if item.accessory_receiving_status:
                completed_accessory_id_list.append(item.id)

            else:
                incompleted_accessory_id_list.append(item.id)

        completed_accessory_sample = accessory_samples_models.AccessorySamples.objects.filter(sample=sample).exclude(id__in=incompleted_accessory_id_list)
        incompleted_accessory_sample = accessory_samples_models.AccessorySamples.objects.filter(sample=sample).exclude(id__in=completed_accessory_id_list).order_by('id')
        accessory_material_sample_form_set = formset_factory(sample_forms.AccessorySampleReceivingStatusForm, extra=len(incompleted_accessory_id_list))
        accessory_material_formsets = accessory_material_sample_form_set(prefix='accessory') if len(incompleted_accessory_id_list) != 0 else ''

        if request.method == 'POST':
            accessory_material_formsets = accessory_material_sample_form_set(request.POST, prefix='accessory')   
            if accessory_material_formsets.is_valid():
                for item1, item2 in zip(incompleted_accessory_sample, accessory_material_formsets):
        
                    if item2.cleaned_data.get('accessory_receiving_status')!= None:
                        item1.accessory_receiving_status = item2.cleaned_data.get('accessory_receiving_status')
                        item1.save()
                
                messages.success(request, 'Accessory sample status is saved!!')
                return redirect('sample_app_sample_details', id)  
        context={
            'completed_accessory_sample' : completed_accessory_sample,
            'incompleted_accessory_sample' : incompleted_accessory_sample,
            'zipped_accessory' : zip(incompleted_accessory_sample, accessory_material_formsets),
            'accessory_material_formsets' : accessory_material_formsets,
        }
        return render(request, 'sample_app/sample/accessory_status.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required
def sample_fabric_receive_sataus_create_views(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        fabric_sample = fabric_samples_models.FabricSamples.objects.filter(sample=sample)
        completed_fabric_id_list = []
        incompleted_fabric_id_list = []

        for item in fabric_sample:

            if item.receiving_status:
                completed_fabric_id_list.append(item.id)

            else:
                incompleted_fabric_id_list.append(item.id)

        completed_fabric_sample = fabric_samples_models.FabricSamples.objects.filter(sample=sample).exclude(id__in=incompleted_fabric_id_list)
        incompleted_fabric_sample = fabric_samples_models.FabricSamples.objects.filter(sample=sample).exclude(id__in=completed_fabric_id_list).order_by('id')
        fabric_material_sample_form_set = formset_factory(sample_forms.FabricSampleReceivingStatusForm, extra=len(incompleted_fabric_id_list))
        fabric_material_formsets = fabric_material_sample_form_set(prefix='fabric') if len(incompleted_fabric_id_list) != 0 else ''
        if request.method == 'POST':
            fabric_material_formsets = fabric_material_sample_form_set(request.POST, prefix='fabric')
            if fabric_material_formsets.is_valid():
                for item1, item2 in zip(incompleted_fabric_sample, fabric_material_formsets):
        
                    if item2.cleaned_data.get('receiving_status')!= None:
                        item1.receiving_status = item2.cleaned_data.get('receiving_status')
                        item1.save()
                
                messages.success(request, 'Fabric sample  status information is saved!!')
                return redirect('sample_app_sample_details', id)

        context={
            'completed_fabric_sample' : completed_fabric_sample,
            'incompleted_fabric_sample' : incompleted_fabric_sample,
            'zipped_fabric' : zip(incompleted_fabric_sample, fabric_material_formsets),
            'fabric_material_formsets' : fabric_material_formsets,
        }
        return render(request, 'sample_app/sample/fabric_status.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')

@login_required

def sample_department_assignment_delete_view(request, id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)

        if sample.sample_activity_end_date and sample.sample_activity_start_date:
            messages.warning(request, 'Sorry! You can not delete the sample department assignment right now!!')
            return redirect('sample_app_sample_details', id)
        
        else:
            sample.sample_assigned_to = None
            sample.sample_status_sample_end = 'Pending'
            sample.save()
            messages.success(request, 'Sample department assignment information is deleted!!')
            return redirect('sample_app_sample_details', id)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def sample_department_assignment_update_view(request, id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        department_assignment_form = sample_forms.SampleDepartmentAssignmentForm(instance=sample)
        
        if request.user.is_superuser == True:

            try:
                department_assignment_form.fields['sample_assigned_to'].queryset = sample_department_models.SampleRegisteredDepartments.objects.all()

            except:
                pass
        
        elif request.user.sample_user_type == 'sample_mother_admin':
            
            try:
                department_assignment_form.fields['sample_assigned_to'].queryset = sample_department_models.SampleRegisteredDepartments.objects.filter(mother_organization__id = request.user.mother_organization.id)

            except:
                pass
        
        elif request.user.sample_user_type =='sample_sister_admin':
            
            try:
                department_assignment_form.fields['sample_assigned_to'].queryset = sample_department_models.SampleRegisteredDepartments.objects.filter(sister_organization__id=request.user.sister_organization.id)

            except:
                pass

        if request.method == 'POST':
            department_assignment_form = sample_forms.SampleDepartmentAssignmentForm(request.POST, instance=sample)

            if department_assignment_form.is_valid():
                department_assignment_form.save()
                messages.success(request, 'Sample department is updated!!')
                return redirect('sample_app_sample_details', id)
            
        context = {
            'department_assignment_form' : department_assignment_form
        }

        return render(request, 'sample_app/sample/department_assignment_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def sample_activity_timeline_update_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        sample_activity_form = sample_forms.SampleActivityForm(instance=sample)

        if request.method == 'POST':
            sample_activity_form = sample_forms.SampleActivityForm(request.POST, instance=sample)

            if sample_activity_form.is_valid():
                sample_activity_form.save()
                messages.success(request, 'Sample activity timeline is updated!!')
                return redirect('sample_app_sample_details', id)
            
        context = {
            'sample_activity_form' : sample_activity_form
        }

        return render(request, 'sample_app/sample/sample_activity_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def sample_activity_timeline_delete_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        sample = sample_models.Samples.objects.get(id=id)
        sample.sample_activity_end_date = None
        sample.sample_activity_start_date = None
        sample.sample_status_sample_end = 'Department Assigned'
        sample.save()
        return redirect('sample_app_sample_details', id)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def fabric_sample_update_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        fabric_sample = fabric_samples_models.FabricSamples.objects.get(id=id)
        form = sample_forms.FabricSampleForm(instance=fabric_sample)

        if request.method == 'POST':
            form = sample_forms.FabricSampleForm(request.POST, instance=fabric_sample)

            if form.is_valid():
                form.save()
                messages.success(request, 'Fabric sample is updated')
                return redirect('sample_app_sample_details', fabric_sample.sample.id)
            
        context = {
            'fabric_sample' : fabric_sample,
            'form' : form
        }

        return render(request, 'sample_app/sample/fabric_sample_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def fabric_sample_delete_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        fabric_sample = fabric_samples_models.FabricSamples.objects.get(id=id)
        fabric_sample.receiving_status = None
        fabric_sample.required_quantity_sample = None
        fabric_sample.unit_sample = None
        fabric_sample.quality_used = None
        fabric_sample.save()
        messages.success(request, 'Fabric sample information is deleted')
        return redirect('sample_app_sample_details', fabric_sample.sample.id)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def accessory_sample_update_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        accessory_sample = accessory_samples_models.AccessorySamples.objects.get(id=id)
        form = sample_forms.AccessorySampleForm(instance=accessory_sample)

        if request.method == 'POST':
            form = sample_forms.AccessorySampleForm(request.POST, instance=accessory_sample)

            if form.is_valid():
                form.save()
                messages.success(request, 'Accessory sample is updated')
                return redirect('sample_app_sample_details', accessory_sample.sample.id)
            
        context = {
            'accessory_sample' : accessory_sample,
            'form' : form
        }

        return render(request, 'sample_app/sample/accessory_sample_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def accessory_sample_delete_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        accessory_sample = accessory_samples_models.AccessorySamples.objects.get(id=id)
        accessory_sample.accessory_receiving_status = None
        accessory_sample.accessory_required_quantity_sample = None
        accessory_sample.accessory_unit_sample = None
        accessory_sample.accessory_quality_used = None
        accessory_sample.save()
        messages.success(request, 'Accessory sample information is deleted')
        return redirect('sample_app_sample_details', accessory_sample.sample.id)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def wash_sample_update_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        wash_sample = wash_sample_models.WashSamples.objects.get(id=id)
        form = sample_forms.WashSampleForm(instance=wash_sample)

        if request.method == 'POST':
            form = sample_forms.WashSampleForm(request.POST, instance=wash_sample)

            if form.is_valid():
                form.save()
                messages.success(request, 'Wash sample is updated')
                return redirect('sample_app_sample_details', wash_sample.sample.id)
            
        context = {
            'wash_sample' : wash_sample,
            'form' : form
        }

        return render(request, 'sample_app/sample/wash_sample_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def wash_sample_delete_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        wash_sample = wash_sample_models.WashSamples.objects.get(id=id)
        wash_sample.delete()
        messages.success(request, 'Wash sample information is deleted')
        return redirect('sample_app_sample_details', wash_sample.sample.id)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def print_sample_update_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        print_sample = print_sample_models.PrintSamples.objects.get(id=id)
        form = sample_forms.PrintSampleForm(instance=print_sample)

        if request.method == 'POST':
            form = sample_forms.PrintSampleForm(request.POST, instance=print_sample)

            if form.is_valid():
                form.save()
                messages.success(request, 'Print sample is updated')
                return redirect('sample_app_sample_details', print_sample.sample.id)
            
        context = {
            'print_sample' : print_sample,
            'form' : form
        }

        return render(request, 'sample_app/sample/print_sample_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def print_sample_delete_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        print_sample = print_sample_models.PrintSamples.objects.get(id=id)
        print_sample.delete()
        messages.success(request, 'Print sample information is deleted')
        return redirect('sample_app_sample_details', print_sample.sample.id)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def embroidery_sample_update_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        embroidery_sample = embroidery_sample_models.EmbroiderySamples.objects.get(id=id)
        form = sample_forms.EmbroiderySampleForm(instance=embroidery_sample)

        if request.method == 'POST':
            form = sample_forms.EmbroiderySampleForm(request.POST, instance=embroidery_sample)

            if form.is_valid():
                form.save()
                messages.success(request, 'Embroidery sample is updated')
                return redirect('sample_app_sample_details', embroidery_sample.sample.id)
            
        context = {
            'embroidery_sample' : embroidery_sample,
            'form' : form
        }

        return render(request, 'sample_app/sample/embroidery_sample_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def embroidery_sample_delete_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        embroidery_sample = embroidery_sample_models.EmbroiderySamples.objects.get(id=id)
        embroidery_sample.delete()
        messages.success(request, 'Embroidery sample information is deleted')
        return redirect('sample_app_sample_details', embroidery_sample.sample.id)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def comment_sample_update_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        comment_sample = sample_models.Samples.objects.get(id=id)
        form = sample_forms.SpecialCommentCreateForm(instance=comment_sample)

        if request.method == 'POST':
            form = sample_forms.SpecialCommentCreateForm(request.POST, instance=comment_sample)

            if form.is_valid():
                form.save()
                messages.success(request, 'Special Comment sample is updated')
                return redirect('sample_app_sample_details', id)
            
        context = {
            'form' : form
        }

        return render(request, 'sample_app/sample/comment_sample_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')
@login_required

def comment_sample_delete_view(request,id):
    if request.user.is_superuser == True or request.user.sample_user_type == 'coordinator':
        comment_sample = sample_models.Samples.objects.get(id=id)
        comment_sample.smooth_production_remarks = None
        comment_sample.better_workmanship_remarks = None
        comment_sample.increasing_output_remarks = None
        comment_sample.iron_section_remarks = None
        comment_sample.finishing_section_remarks = None
        comment_sample.save()
        messages.success(request, 'Special Comment sample information is deleted')
        return redirect('sample_app_sample_details', id)
    else:
        return render(request, 'permission_app/permission_denied/merchant_index.html')