from django.shortcuts import render,redirect
from merchant_app.models import supplier_models
from merchant_app.forms import supplier_forms
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from registration_app.models import user_models
from django.apps import apps
from django.db.models import ForeignKey

@login_required

def supplier_index_view(request):

    # supplier_correction_map = {
    #         1: [435],
    #         6: [23, 45],
    #         10: [123, 54],
    #         12: [94, 18, 62, 340, 354, 47, 125],
    #         13:[19],
    #         20:[21, 337],
    #         24:[330],
    #         25:[118],
    #         33:[86],
    #         35:[29],
    #         38:[106],
    #         39:[9],
    #         42:[117],
    #         43:[344],
    #         49:[50],
    #         51:[350],
    #         57:[122],
    #         69:[136],
    #         73:[61],
    #         76:[77],
    #         80:[191,190,68,8],
    #         81:[227],
    #         82:[34],
    #         91:[353],
    #         92:[343],
    #         96:[53],
    #         100:[386],
    #         111:[385],
    #         112:[313],
    #         115:[314],
    #         116:[152,156,275],
    #         119:[104],
    #         120:[324],
    #         124:[60],
    #         131:[159],
    #         132:[161],
    #         134:[55],
    #         139:[405],
    #         143:[416],
    #         184:[109],
    #         186:[357,187,201],
    #         199:[329],
    #         200:[31,349],
    #         206:[332],
    #         208:[260,255,256],
    #         212:[372],
    #         220:[333,219],
    #         221:[331],
    #         245:[99,382],
    #         251:[254],
    #         261:[338],
    #         279:[146],
    #         284:[283],
    #         286:[346,351,339],
    #         298:[269],
    #         319:[334],
    #         325:[302],
    #         341:[345],
    #         355:[16,356],
    #         358:[22],
    #         359:[365],
    #         373:[364],
    #         381:[101],
    #         399:[72,222],
    #         414:[66,90,63],
    #         415:[406],
    #         426:[442],
    #         448:[93]



    # }

    # #bulk code for searching suppliers
    # supplier_model = supplier_models.Suppliers
    # supplier_related_models = []

    # for model in apps.get_models():
    #     for field in model._meta.get_fields():
    #         if isinstance(field, ForeignKey) and field.related_model == supplier_model:
    #             supplier_related_models.append({
    #                 'model': model,
    #                 'model_name': model.__name__,
    #                 'app_label': model._meta.app_label,
    #                 'field_name': field.name
    #             })

    

    # for correct_id, incorrect_ids in supplier_correction_map.items():
    #     try:
    #         correct_supplier = supplier_models.Suppliers.all_objects.get(id=correct_id)
        
    #         for entry in supplier_related_models:
    #             model = entry['model']
    #             field_name = entry['field_name']
    #             filter_kwargs = {f"{field_name}__in": incorrect_ids}
    #             update_kwargs = {field_name: correct_supplier}

    #             affected_rows = model.objects.filter(**filter_kwargs).update(**update_kwargs)
    #             if affected_rows:
    #                 print(f" - Updated {affected_rows} rows in {entry['app_label']}.{entry['model_name']} (field: {field_name})")
    #     except:
    #         pass

    # # Delete all incorrect suppliers after updating references
    # all_incorrect_ids = [sid for ids in supplier_correction_map.values() for sid in ids]
    # print("ALL INCORRECT IDS", all_incorrect_ids)
    # deleted_count, _ = supplier_models.Suppliers.all_objects.filter(id__in=all_incorrect_ids).delete()
    # print(f"\nDeleted {deleted_count} incorrect supplier entries: {all_incorrect_ids}")



    supplier_list = supplier_models.Suppliers.all_objects.all().order_by('-id')
    context = {
        'supplier_list' : supplier_list
    }
    
    # return render(request, 'merchant_app/supplier/index.html', context)
    return render(request, 'f_nd_b_app/supplier/index.html', context)

@login_required

def supplier_create_view(request):
    form = supplier_forms.SupplierCreateForms()

    if request.method == 'POST':
        form = supplier_forms.SupplierCreateForms(request.POST)

        if form.is_valid():
            form = form.save(commit = False)
            form.created_by_user = request.user
            form.is_active = False
            form.save()
            messages.success(request, 'Success: Supplier is added Successfully!!!')
            return redirect('f_nd_b_supplier_index')

        else:
            messages.error(request, 'Error: Supplier is not added due to wrong type of information entry!!!')
            return redirect('f_nd_b_supplier_index')
    
    context = {
        'form': form
    }  

    return render(request, 'f_nd_b_app/supplier/create.html', context)

@login_required

def supplier_update_view(request, id):
    supplier = supplier_models.Suppliers.all_objects.get(id = id)
    form = supplier_forms.SupplierCreateForms(instance = supplier)
    # is_special_user = request.user.special_users and user_models.SpecialUserRoles.objects.filter(user=request.user,module='merchant')
    is_special_user = False
    # print('request.user.f_nd_b_permissions',request.user.f_nd_b_permissions)
    if 'f_nd_b_supplier_manage' in request.user.f_nd_b_permissions:
        is_special_user =True
    if request.method == 'POST':
        form = supplier_forms.SupplierCreateForms(request.POST, instance = supplier)

        if form.is_valid():
            
            form.save()
            messages.success(request, 'Success: Supplier is updated Successfully!!!')
            return redirect('f_nd_b_supplier_index')

        else:
            messages.error(request, 'Error: Supplier is not updated due to wrong type of information entry!!!')
            return redirect('f_nd_b_supplier_index')
    
    context = {
        'form': form,
        'is_special_user':is_special_user
    }   

    return render(request, 'f_nd_b_app/supplier/update.html', context)

@login_required

def supplier_delete_view(request, id):
    supplier = supplier_models.Suppliers.all_objects.get(id = id)
    supplier.delete()
    messages.success(request, 'Supplier is deleted!!!')
    return redirect('f_nd_b_supplier_index')


# if request.user.special_users and user_models.SpecialUserRoles.objects.filter(user=request.user,module='merchant'):