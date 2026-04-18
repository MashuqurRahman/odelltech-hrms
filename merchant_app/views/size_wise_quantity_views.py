
from django.shortcuts import render,redirect, get_object_or_404
from merchant_app.models import procurement_models,budget_models, fabric_models,merchant_team_models,accessory_models,wash_models,size_scale_models,lot_number_models,style_models,merchant_team_user_models
from django.contrib.auth.decorators import login_required
from django.db.models import Sum,F
from django.shortcuts import redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from . import global_function
from django.http import HttpResponse
import pandas as pd
from datetime import datetime
import pandas
from collections import namedtuple
from django.db.models import Sum
from ..forms import size_wise_quantity_forms
import pandas as pd


def add_group_key(queryset):
    for item in queryset:
        style = item.style_number.style_number if item.style_number else 'NA'
        po = item.purchase_order_number.purchase_order_number if item.purchase_order_number else 'NA'
        lot = item.lot_number.lot_number if item.lot_number else 'NA'
        item.group_key = f"{style}_{po}_{lot}"
    latest_group_key = queryset[0].group_key if queryset else None
    return queryset, latest_group_key

@login_required
def sizewise_quantity_index_views(request):
    if request.user.is_superuser or request.user.marchant_special_users:
        queryset = lot_number_models.LotNumbers.objects.all().order_by('-id')

    elif request.user.marchant_user_type == 'mother_admin':
        queryset = lot_number_models.LotNumbers.objects.filter(mother_organization__id=request.user.mother_organization.id).order_by('-id')

    elif request.user.marchant_user_type == 'sister_admin':
        queryset = lot_number_models.LotNumbers.objects.filter(sister_organization__id=request.user.sister_organization.id).order_by('-id')

    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(
            user=request.user
        ).values_list('team', flat=True)

        queryset = lot_number_models.LotNumbers.objects.filter(
            sister_organization__id=request.user.sister_organization.id,
            purchase_number__style__team__id__in=list(teams)
        ).order_by('-id')

    form = size_wise_quantity_forms.SizewiseQuantityFilterForm()
    if request.method == "POST":
        form = size_wise_quantity_forms.SizewiseQuantityFilterForm(request.POST)
        if form.is_valid():
            budget = form.cleaned_data.get('budget')
            style_obj = budget_models.Budgets.objects.filter(budget_name=budget).values_list('style', flat=True)
            queryset = lot_number_models.LotNumbers.objects.filter(purchase_number__style__id__in=list(style_obj))

    page = request.GET.get('page')
    paginator = Paginator(queryset, 30)
    try:
        obj_list = paginator.page(page)
    except PageNotAnInteger:
        obj_list = paginator.page(1)
    except EmptyPage:
        obj_list = paginator.page(paginator.num_pages)
    
    context = {
        'obj_list': obj_list,
        'form': form
    }
    return render(request, 'merchant_app/sizewise_quantity/index/index.html', context)



#create
@login_required
def sizewise_quantity_create_view(request):
    if request.method == 'POST':
        style_sizewise_quantity_form = size_wise_quantity_forms.SuperUserCreateStylesizewise_quantityForm(request.POST)
        style_sizewise_quantity_form_set = size_wise_quantity_forms.style_sizewise_quantity_form_set(request.POST)
        
        if style_sizewise_quantity_form.is_valid() and style_sizewise_quantity_form_set.is_valid():
            lot_number = style_sizewise_quantity_form.cleaned_data.get('lot_number')
            lot_obj = lot_number_models.LotNumbers.objects.get(id = lot_number.id)
            if lot_number is not None:
                lot_number_quantity_temp = size_scale_models.SizeScales.objects.filter(lot_number__id = lot_number.id).aggregate(Sum('quantity'))
            else:
                lot_number_quantity_temp = {'quantity__sum': 0}    

            style_sizewise_quantity_form = style_sizewise_quantity_form.save(commit = False)
            added_lot_quantity = lot_number_quantity_temp['quantity__sum']
            added_lot_quantity = 0 if added_lot_quantity == None else added_lot_quantity

            # if added_lot_quantity == 0:            
                
            for form in style_sizewise_quantity_form_set:
                # if form.cleaned_data.get('quantity') is not None:
                #     added_lot_quantity += form.cleaned_data.get('quantity')

            # if added_lot_quantity == lot_obj.quantity:
        
                for form in style_sizewise_quantity_form_set:
                    new_form = form.save(commit = False)
                    new_form.style_number = style_sizewise_quantity_form.style_number
                    new_form.lot_number = style_sizewise_quantity_form.lot_number
                    new_form.create_by_user = request.user
                    new_form.purchase_order_number = style_sizewise_quantity_form.lot_number.purchase_number
                    new_form.mother_organization = style_sizewise_quantity_form.style_number.mother_organization
                    new_form.sister_organization = style_sizewise_quantity_form.style_number.sister_organization
                    new_form.branch = style_sizewise_quantity_form.style_number.branch
                    quantity = form.cleaned_data.get('quantity')
                    color = form.cleaned_data.get('color')
                    size = form.cleaned_data.get('size')
                    unit_price = form.cleaned_data.get('unit_price')
                    if quantity and color and size and unit_price:
                        form.save() 
                    else:
                        messages.error(request, "Please enter the value of Color, Size, Quantity and Unit Price")
                        return redirect('size_wise_quantity_create')
                if quantity and color and size and unit_price:
                    messages.success(request, "Success: Style sizewise_quantity is Created!!")

            # else:
            #     messages.error(request, "Error: Style sizewise_quantity is exceeded or less!!")                
            
            # else:
            #     messages.error(request, "Error: Style sizewise_quantity is already created!!")

            return redirect('size_wise_quantity_index')
        
        else:
            messages.error(request, 'Error: Please Fill Up The form!!')
            return redirect('size_wise_quantity_create')
    
    style_sizewise_quantity_form = size_wise_quantity_forms.SuperUserCreateStylesizewise_quantityForm()
    
    if request.user.is_superuser == True or request.user.marchant_special_users == True:
        style_sizewise_quantity_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved')
    
    elif request.user.marchant_user_type == 'mother_admin':
        style_sizewise_quantity_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved', mother_organization__id = request.user.mother_organization.id)
    
    elif request.user.marchant_user_type == 'sister_admin':
        style_sizewise_quantity_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved', sister_organization__id = request.user.sister_organization.id)
    
    else:
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        style_sizewise_quantity_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved', team__id__in=list(teams))
    
    style_sizewise_quantity_form_set = size_wise_quantity_forms.style_sizewise_quantity_form_set()
    context = {
        'style_sizewise_quantity_form' : style_sizewise_quantity_form,
        'style_sizewise_quantity_form_set' : style_sizewise_quantity_form_set
    }
    return render(request, 'merchant_app/sizewise_quantity/create/create.html', context)   


@login_required
def lot_number_load(request):
    style_number_id = request.GET.get('styleNumber')
    lot_numbers = lot_number_models.LotNumbers.objects.filter(purchase_number__style__id = style_number_id)
    return render(request, 'merchant_app/sizewise_quantity/ajax/load_lot_number.html', {'lot_numbers' : lot_numbers})




#edit
@login_required
def sizewise_quantity_edit_view(request, id):
    get_size_scale = size_scale_models.SizeScales.objects.get(id = id)
    # print('get_size_scale',get_size_scale.quantity)
    # all_size_scale=size_scale_models.SizeScales.objects.filter(style_number__id=get_size_scale.style_number.id,lot_number__id=get_size_scale.lot_number.id).aggregate(Sum('quantity'))
    # print('quantity',all_size_scale['quantity__sum'])
    # size_scale = size_wise_quantity_forms.SuperUserUpdateStylesizewise_quantityForm(instance = get_size_scale)
    size_scale_set = size_wise_quantity_forms.Stylesizewise_quantityUpdateForms(instance = get_size_scale)
    if request.method == 'POST':
        # size_scale = size_wise_quantity_forms.SuperUserUpdateStylesizewise_quantityForm(request.POST, instance = get_size_scale)
        size_scale_set = size_wise_quantity_forms.Stylesizewise_quantityUpdateForms(request.POST, instance = get_size_scale)
        # get_style = int(request.POST['style_number'])
        # style = style_models.Styles.objects.get(id = get_style) size_scale.is_valid() and
        if  size_scale_set.is_valid():
            size_scale_set = size_scale_set.save(commit = False)
            size_scale_set.updated_date = datetime.now()
            size_scale_set.updated_bye_employee = str(request.user)
            size_scale_set.save()
            messages.success(request, "Sizescale is updated")
            return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
        else:
            messages.error(request, "Invalid form! Please Correct The Form!!")
            return redirect('size_wise_quantity_update', id)
    # if request.user.is_superuser == True:
    #     size_scale.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved')
    # elif request.user.marchant_user_type == 'mother_admin':
    #     size_scale.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved', mother_organization__id = request.user.mother_organization.id)
    # elif request.user.marchant_user_type == 'sister_admin':
    #     size_scale.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved', sister_organization__id = request.user.sister_organization.id)
    # else:
    #     teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
    #     size_scale.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved', team__id__in=list(teams))
    context = {
        'size_scale_set' : size_scale_set
    }
    return render(request, 'merchant_app/sizewise_quantity/edit/edit.html', context)



#delete
@login_required
def sizewise_quantity_delete_view(request, id):
    get_size_scale = get_object_or_404(size_scale_models.SizeScales, id = id)
    if request.user.is_superuser == True:
        try:
            if size_scale_models.SizeScales.objects.filter(id = id).exists():
                sizescale = size_scale_models.SizeScales.objects.get(id = id)
                sizescale.delete()
                messages.success(request, 'Sizescale is deleted')
                return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
            else:
                messages.error(request, 'Sizescale is not deleted')
                return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
        except:
            messages.error(request, 'Sizescale is not deleted')
            return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
    elif request.user.marchant_user_type == 'mother_admin':
        try:
            if size_scale_models.SizeScales.objects.filter(id = id, mother_organization__id = request.user.mother_organization.id).exists():
                sizescale = size_scale_models.SizeScales.objects.get(id = id)
                sizescale.delete()
                messages.success(request, 'Sizescale is deleted')
                return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
            else:
                messages.error(request, 'Sizescale is not deleted')
                return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
        except:
            messages.error(request, 'Sizescale is not deleted')
            return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)

    elif request.user.marchant_user_type == 'sister_admin':
        try:
            if size_scale_models.SizeScales.objects.filter(id = id, siste_organization__id = request.user.sister_organization.id).exists():
                sizescale = size_scale_models.SizeScales.objects.get(id = id)
                sizescale.delete()
                messages.success(request, 'Sizescale is deleted')
                return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
            else:
                messages.error(request, 'Sizescale is not deleted')
                return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
        except:
            messages.error(request, 'Sizescale is not deleted')
            return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)

    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        try:
            if size_scale_models.SizeScales.objects.filter(id = id, style_number__team__id__in = list(teams)).exists():
                sizescale = size_scale_models.SizeScales.objects.get(id = id)
                sizescale.delete()
                messages.success(request, 'Sizescale is deleted')
                return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
            else:
                messages.error(request, 'Sizescale is not deleted')
                return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)
        except:
            messages.error(request, 'Sizescale is not deleted')
            return redirect('sizewise_lot_single_details', get_size_scale.lot_number.id)


#search
@login_required
def sizewise_quantity_search_view(request):
    search_input = request.GET.get('search_input')
    if search_input:
        if request.user.is_superuser == True or request.user.marchant_special_users == True:
            obj_list = lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input) | lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input).order_by('-id')
            context = {
                'obj_list': obj_list 
            }
            return render(request, 'merchant_app/sizewise_quantity/index/search.html', context)
        elif request.user.marchant_user_type == 'mother_admin':
            obj_list = lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input, mother_organization__id = request.user.mother_organization.id) | lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input, mother_organization__id = request.user.mother_organization.id) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input, mother_organization__id = request.user.mother_organization.id).order_by('-id')
            context = {
                'obj_list': obj_list 
            }
            return render(request, 'merchant_app/sizewise_quantity/index/search.html', context)
        elif request.user.marchant_user_type == 'sister_admin':
            obj_list = lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input, siste_organization__id = request.user.sister_organization.id) | lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input, siste_organization__id = request.user.sister_organization.id) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input, siste_organization__id = request.user.sister_organization.id).order_by('-id')
            context = {
                'obj_list': obj_list 
            }
            return render(request, 'merchant_app/sizewise_quantity/index/search.html', context)
        else:
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
            obj_list = lot_number_models.LotNumbers.objects.filter(purchase_number__style__style_number__icontains = search_input, purchase_number__style__team__id__in = list(teams)) | lot_number_models.LotNumbers.objects.filter(purchase_number__purchase_order_number__icontains = search_input, purchase_number__style__team__id__in = list(teams)) | lot_number_models.LotNumbers.objects.filter(lot_number__icontains = search_input, purchase_number__style__team__id__in = list(teams)).order_by('-id')
            context = {
                'obj_list': obj_list 
            }
            return render(request, 'merchant_app/sizewise_quantity/index/search.html', context)
    return redirect('size_wise_quantity_index')



@login_required
def sizewise_quantity_create_with_exel_file(request):
    style_specification_form = size_wise_quantity_forms.SuperUserCreateStylesizewise_quantityForm()
    excel_form = size_wise_quantity_forms.ExcelImportForm()

    if request.method == 'POST':
        style_specification_form = size_wise_quantity_forms.SuperUserCreateStylesizewise_quantityForm(request.POST)
        excel_form = size_wise_quantity_forms.ExcelImportForm(request.POST, request.FILES)
        
        if style_specification_form.is_valid() and excel_form.is_valid():
            lot_number = style_specification_form.cleaned_data.get('lot_number')
            lot_object = lot_number_models.LotNumbers.objects.get(id = lot_number.id)
            style_specification_form = style_specification_form.save(commit = False)
            excel_file = request.FILES['excel_file']
            df = pandas.read_excel(excel_file)
            # converted_df = pandas.melt(df, id_vars=['Color'], var_name = 'Size', value_name = 'Qty')
            df.columns = df.columns.str.strip()
            expected_columns = {'Color', 'Size', 'Quantity', 'Unit Price'}
            actual_columns = set(df.columns)

            if not expected_columns.issubset(actual_columns):
                messages.error(request, "Uploaded Excel file coloums is not matched.")
                return redirect('size_wise_quantity_create_exel')   


            converted_df =  df
            qty = 0

            # for item in range(len(converted_df)):
            #     cell = converted_df.iloc[item]
            #     quantity = cell['Quantity']
            #     qty += quantity

            # if qty == lot_object.quantity:

            for item in range(len(converted_df)):
                cell = converted_df.iloc[item]
                color = cell['Color']
                size = cell['Size']
                quantity = cell['Quantity']
                unit_price = cell['Unit Price']
                if pandas.isna(color) or pandas.isna(size) or pandas.isna(quantity) or pandas.isna(unit_price):
                    messages.error(request, "Error: Some value are missing. Please correct the Excel file and re-upload.")
                    return redirect('size_wise_quantity_create_exel')

                try:
                    quantity = float(quantity)
                    unit_price = float(unit_price)
                except (ValueError, TypeError):
                    messages.error(request, "Error: Quantity and Unit Price must be numeric. Please correct the Excel file!")
                    return redirect('size_wise_quantity_create_exel')
                
                size_scale_models.SizeScales.objects.create(
                    style_number = style_specification_form.style_number,
                    lot_number = style_specification_form.lot_number,
                    create_by_user = request.user,
                    purchase_order_number = style_specification_form.lot_number.purchase_number,
                    mother_organization = style_specification_form.style_number.mother_organization,
                    sister_organization = style_specification_form.style_number.sister_organization,
                    branch = style_specification_form.style_number.branch,
                    color = color,
                    size = size,
                    quantity = quantity,
                    unit_price=unit_price
                )

            messages.success(request, "Success: Style Specification is Inserted by excel!!")
            return redirect('size_wise_quantity_index')
            
            # else:
            #     messages.error(request, "Error: Style Specification is not Inserted because of lot quantity is not satisfied!!")
            #     return redirect('size_wise_quantity_index')
        
        else:
            messages.error(request, 'Error: Please fill Up the form!!')
            return redirect('size_wise_quantity_create_exel')            

    if request.user.is_superuser == True:
        style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved')

    elif request.user.marchant_user_type == 'mother_admin':
        style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved', mother_organization__id = request.user.mother_organization.id)

    elif request.user.marchant_user_type == 'sister_admin':
        style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved', sister_organization__id = request.user.sister_organization.id)

    else:
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status = 'Approved', team__id__in=list(teams))
    
    context = {
        'style_specification_form' : style_specification_form,
        'excel_form' : excel_form
    }
    return render(request, 'merchant_app/sizewise_quantity/create/create_with_exel.html', context)
        


@login_required
def sizewise_quantity_dxl_create_with_exel_file(request):
    style_specification_form = size_wise_quantity_forms.SuperUserCreateStylesizewise_quantityForm()
    excel_form = size_wise_quantity_forms.ExcelImportForm()
 
    if request.method == 'POST':
        style_specification_form = size_wise_quantity_forms.SuperUserCreateStylesizewise_quantityForm(request.POST)
        excel_form = size_wise_quantity_forms.ExcelImportForm(request.POST, request.FILES)
       
        if style_specification_form.is_valid() and excel_form.is_valid():
            lot_number = style_specification_form.cleaned_data.get('lot_number')
            lot_object = lot_number_models.LotNumbers.objects.get(id=lot_number.id)
            style_specification_form = style_specification_form.save(commit=False)
 
            excel_file = request.FILES['excel_file']
            try:
                final_df = parse_sizewise_excel(excel_file)
            except ValueError as e:
                messages.error(request, f'{str(e)}')
                return redirect('size_wise_dxl_quantity_create_exel')
       
 
            size_scales_objs = []
            for row in final_df.to_dict("records"):
                size_scales_objs.append(size_scale_models.SizeScales(
                    style_number=style_specification_form.style_number,
                    lot_number=style_specification_form.lot_number,
                    create_by_user=request.user,
                    purchase_order_number=style_specification_form.lot_number.purchase_number,
                    mother_organization=style_specification_form.style_number.mother_organization,
                    sister_organization=style_specification_form.style_number.sister_organization,
                    branch=style_specification_form.style_number.branch,
                    color=row['Color'],
                    inseam=row['Inseam'] if pd.notna(row['Inseam']) else None,
                    size=row['Size'],
                    quantity=row['Quantity'],
                    unit_price=row['Unit Price'],
                    #sku_no=row['SKU NO.', ""]
                ))
            size_scale_models.SizeScales.objects.bulk_create(size_scales_objs)
 
 
            messages.success(request, "✅ Success: Style Specification Inserted by Excel!!")
            return redirect('size_wise_quantity_index')
       
        else:
            messages.error(request, '❌ Error: Invalid data entry!!')
            return redirect('size_wise_dxl_quantity_create_exel')            
 
    if request.user.is_superuser:
        style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status='Approved')
    elif request.user.marchant_user_type == 'mother_admin':
        style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(
            is_cost_submit_status='Approved', mother_organization__id=request.user.mother_organization.id
        )
    elif request.user.marchant_user_type == 'sister_admin':
        style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(
            is_cost_submit_status='Approved', sister_organization__id=request.user.sister_organization.id
        )
    else:
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user).values_list('team', flat=True)
        style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(
            is_cost_submit_status='Approved', team__id__in=list(teams)
        )
 
    context = {
        'style_specification_form': style_specification_form,
        'excel_form': excel_form
    }
    return render(request, 'merchant_app/sizewise_quantity/create/dxl_create_with_exel.html', context)
 
def parse_sizewise_excel(excel_file):
    try:
        df = pd.read_excel(excel_file, engine="openpyxl")
    except Exception as e:
        raise ValueError(f"❌ Excel file is invalid. Error: {str(e)}")

    required_columns = ["Color", "Unit Price"]
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"❌ Missing required column: {col}")

    if "Inseam" not in df.columns:
        df["Inseam"] = None
 
 
    df["Color"] = df["Color"].ffill()
 
 
    df["Unit Price"] = pd.to_numeric(df["Unit Price"], errors="coerce")
    df = df.dropna(subset=["Unit Price"])
 
    melted = df.melt(
        id_vars=["Color", "Inseam", "Unit Price"],
        var_name="Size",
        value_name="Quantity"
    )

    melted = melted.dropna(subset=["Quantity"]).reset_index(drop=True)
 
    melted["Inseam"] = melted["Inseam"].where(melted["Inseam"].notna(), None)
    melted["Quantity"] = melted["Quantity"].astype(int)
    melted = melted[melted["Quantity"] != 0]
    melted = melted[["Color", "Inseam", "Size", "Quantity", "Unit Price"]]
 
    return melted


# @login_required
# def sizewise_quantity_dxl_create_with_exel_file(request):
#     style_specification_form = size_wise_quantity_forms.SuperUserCreateStylesizewise_quantityForm()
#     excel_form = size_wise_quantity_forms.ExcelImportForm()

#     if request.method == 'POST':
#         style_specification_form = size_wise_quantity_forms.SuperUserCreateStylesizewise_quantityForm(request.POST)
#         excel_form = size_wise_quantity_forms.ExcelImportForm(request.POST, request.FILES)
        
#         if style_specification_form.is_valid() and excel_form.is_valid():
#             lot_number = style_specification_form.cleaned_data.get('lot_number')
#             lot_object = lot_number_models.LotNumbers.objects.get(id=lot_number.id)
#             style_specification_form = style_specification_form.save(commit=False)

#             excel_file = request.FILES['excel_file']
#             try:
#                 final_df = parse_sizewise_excel(excel_file)
#             except ValueError as e:
#                 messages.error(request, f'{str(e)}')
#                 return redirect('size_wise_dxl_quantity_create_exel')
        

#             size_scales_objs = []
#             for row in final_df.to_dict("records"):
    
#                 size_scales_objs.append(size_scale_models.SizeScales(
#                     style_number=style_specification_form.style_number,
#                     lot_number=style_specification_form.lot_number,
#                     create_by_user=request.user,
#                     purchase_order_number=style_specification_form.lot_number.purchase_number,
#                     mother_organization=style_specification_form.style_number.mother_organization,
#                     sister_organization=style_specification_form.style_number.sister_organization,
#                     branch=style_specification_form.style_number.branch,
#                     color=row['Color'],
#                     inseam=row['Inseam'] if pd.notna(row['Inseam']) else None,
#                     size=row['Size'],
#                     quantity=row['Quantity'],
#                     unit_price=row['Unit Price'],
#                     #sku_no=row['SKU NO.', ""]
#                 ))
            
#             size_scale_models.SizeScales.objects.bulk_create(size_scales_objs)


#             messages.success(request, "✅ Success: Style Specification Inserted by Excel!!")
#             return redirect('size_wise_quantity_index')
        
#         else:
#             messages.error(request, '❌ Error: Invalid data entry!!')
#             return redirect('size_wise_dxl_quantity_create_exel')            

#     if request.user.is_superuser:
#         style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(is_cost_submit_status='Approved')
#     elif request.user.marchant_user_type == 'mother_admin':
#         style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(
#             is_cost_submit_status='Approved', mother_organization__id=request.user.mother_organization.id
#         )
#     elif request.user.marchant_user_type == 'sister_admin':
#         style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(
#             is_cost_submit_status='Approved', sister_organization__id=request.user.sister_organization.id
#         )
#     else:
#         teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user).values_list('team', flat=True)
#         style_specification_form.fields['style_number'].queryset = style_models.Styles.objects.filter(
#             is_cost_submit_status='Approved', team__id__in=list(teams)
#         )

#     context = {
#         'style_specification_form': style_specification_form,
#         'excel_form': excel_form
#     }
#     return render(request, 'merchant_app/sizewise_quantity/create/dxl_create_with_exel.html', context)

# def parse_sizewise_excel(excel_file):
#     try:
#         df = pd.read_excel(excel_file, sheet_name="input", engine="openpyxl")
#     except Exception as e:
#         raise ValueError(f"❌ Excel file is invalid or missing required 'input' sheet. Error: {str(e)}")


#     required_columns = ["Color", "Unit Price"]
#     for col in required_columns:
#         if col not in df.columns:
#             raise ValueError(f"❌ Missing required column: {col}")
    
#     if "Inseam" not in df.columns:
#         df["Inseam"] = None


#     df["Color"] = df["Color"].ffill()


#     df["Unit Price"] = pd.to_numeric(df["Unit Price"], errors="coerce")
#     df = df.dropna(subset=["Unit Price"])

#     melted = df.melt(
#         id_vars=["Color", "Inseam", "Unit Price"],
#         var_name="Size",
#         value_name="Quantity"
#     )

#     melted = melted[melted["Size"].astype(str).str.contains("XL", case=False, na=False)]

#     melted = melted.dropna(subset=["Quantity"]).reset_index(drop=True)

#     melted["Inseam"] = melted["Inseam"].where(melted["Inseam"].notna(), None)
#     melted["Quantity"] = melted["Quantity"].astype(int)

#     melted = melted[["Color", "Inseam", "Size", "Quantity", "Unit Price"]]

#     return melted

@login_required
def sizewise_lot_single_details_view(request, pk):
    lot_id = lot_number_models.LotNumbers.objects.get(id=pk)
    obj_list = size_scale_models.SizeScales.objects.filter(lot_number=pk).order_by('color', 'inseam', 'size')
    context = {
        'obj_list': obj_list,
        'lot_id': lot_id
    }
    return render(request, 'merchant_app/sizewise_quantity/sizescale.html', context)

@login_required
def sizewise_lot_single_details_search_view(request, lot_id):
    search_input = request.GET.get('search_input')
    if search_input:
        if request.user.is_superuser == True or request.user.marchant_special_users == True:
            obj_list = (
                size_scale_models.SizeScales.objects.filter(inseam__icontains = search_input, lot_number=lot_id) | 
                size_scale_models.SizeScales.objects.filter(color__icontains = search_input, lot_number=lot_id) | 
                size_scale_models.SizeScales.objects.filter(size__icontains = search_input, lot_number=lot_id) | 
                size_scale_models.SizeScales.objects.filter(unit_price__icontains = search_input, lot_number=lot_id)|
                size_scale_models.SizeScales.objects.filter(quantity__icontains = search_input, lot_number=lot_id)
            ).order_by('color', 'inseam', 'size')
            context = {
                'obj_list': obj_list 
            }
            return render(request, 'merchant_app/sizewise_quantity/search_sizescale.html', context)
        elif request.user.marchant_user_type == 'mother_admin':
            obj_list = (
                size_scale_models.SizeScales.objects.filter(inseam__icontains = search_input, lot_number=lot_id) | 
                size_scale_models.SizeScales.objects.filter(color__icontains = search_input, lot_number=lot_id) | 
                size_scale_models.SizeScales.objects.filter(size__icontains = search_input, lot_number=lot_id) | 
                size_scale_models.SizeScales.objects.filter(unit_price__icontains = search_input, lot_number=lot_id)|
                size_scale_models.SizeScales.objects.filter(quantity__icontains = search_input, lot_number=lot_id)
            ).order_by('color', 'inseam', 'size')
            context = {
                'obj_list': obj_list 
            }
            return render(request, 'merchant_app/sizewise_quantity/search_sizescales.html', context)
        elif request.user.marchant_user_type == 'sister_admin':
            obj_list = (
                size_scale_models.SizeScales.objects.filter(inseam__icontains = search_input, lot_number=lot_id) | 
                size_scale_models.SizeScales.objects.filter(color__icontains = search_input, lot_number=lot_id) | 
                size_scale_models.SizeScales.objects.filter(size__icontains = search_input, lot_number=lot_id) | 
                size_scale_models.SizeScales.objects.filter(unit_price__icontains = search_input, lot_number=lot_id)|
                size_scale_models.SizeScales.objects.filter(quantity__icontains = search_input, lot_number=lot_id)
            ).order_by('color', 'inseam', 'size')
            context = {
                'obj_list': obj_list 
            }
            return render(request, 'merchant_app/sizewise_quantity/search_sizescales.html', context)
        else:
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
            obj_list = (
                size_scale_models.SizeScales.objects.filter(inseam__icontains = search_input, lot_number=lot_id, style_number__team__id__in = list(teams)) | 
                size_scale_models.SizeScales.objects.filter(color__icontains = search_input, lot_number=lot_id, style_number__team__id__in = list(teams)) | 
                size_scale_models.SizeScales.objects.filter(size__icontains = search_input, lot_number=lot_id, style_number__team__id__in = list(teams)) | 
                size_scale_models.SizeScales.objects.filter(unit_price__icontains = search_input, lot_number=lot_id, style_number__team__id__in = list(teams))|
                size_scale_models.SizeScales.objects.filter(quantity__icontains = search_input, lot_number=lot_id, style_number__team__id__in = list(teams))
            ).order_by('color', 'inseam', 'size')
            context = {
                'obj_list': obj_list 
            }
            return render(request, 'merchant_app/sizewise_quantity/search_sizescales.html', context)
    return redirect('size_wise_quantity_index')