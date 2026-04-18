from ..forms import procurement_forms
from django.shortcuts import render,redirect, get_object_or_404
from merchant_app.models import procurement_models,fabric_models,merchant_team_models,accessory_models,wash_models, supplier_models,merchant_team_user_models,print_models,embroidery_models,budget_models
from django.contrib.auth.decorators import login_required
from django.db.models import Sum,F
from django.shortcuts import redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from . import global_function
from django.http import HttpResponse
from datetime import date
from django.http import JsonResponse
from django.db.models import Q
from django.db import transaction
from django.forms import modelformset_factory
from ..models import purchase_order_models

@login_required
def ajax_supplier_load(request):
  material_type = request.GET.get('material_type')
  if material_type=="Fabric":
    suppliers = supplier_models.Suppliers.objects.filter(Q(supplier_type='all')|Q(supplier_type='fabrics'))
  elif material_type=="Accessories":
    suppliers = supplier_models.Suppliers.objects.filter(Q(supplier_type='all')|Q(supplier_type='accessories'))
  
  elif material_type=="Wash":
    suppliers = supplier_models.Suppliers.objects.filter(Q(supplier_type='all')|Q(supplier_type='wash'))
  
  context={
    'suppliers': suppliers
  }
  return render(request,'merchant_app/procurement/ajax_supplier_load.html',context)


@login_required
def procurement_fabric_load(request):
    budget = request.GET.get('budget')
    fabrics = fabric_models.ConsolidatedFabricBudgets.objects.filter(base_fabric__base_fabric__budget_name=budget)
    context = {
       'fabrics': fabrics
    }
    return render(request, 'merchant_app/procurement/fabric/create/fabric_load.html', context)

@login_required
def procurement_accessory_load(request):
  budget = request.GET.get('budget')
  accessorys = accessory_models.ConsolidatedAccessoryBudgets.objects.filter(base_accessory__base_accessory__budget_name=budget)
  context = {
      'accessorys': accessorys
  }
  return render(request, 'merchant_app/procurement/create/accessory_load.html', context)
@login_required
def procurement_wash_load(request):
  budget = request.GET.get('budget')
  wash = wash_models.ConsolidatedWashBudgets.objects.filter(consolidated_base_wash__budget=budget)
  context = {
      'wash': wash
  }
  return render(request, 'merchant_app/procurement/create/wash_load.html', context)


@login_required
def procurement_print_load(request):
  budget = request.GET.get('budget')
  prints = print_models.ConsolidatedPrintBudget.objects.filter(consolidated_base_print__budget=budget)
  print('prints',prints)
  context = {
    'prints': prints
  }
  return render(request, 'merchant_app/procurement/create/print_load.html', context)

@login_required
def procurement_embroidery_load(request):
  budget = request.GET.get('budget')
  embroidery = embroidery_models.ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery__budget=budget)
  context = {
    'embroidery': embroidery
  }
  return render(request, 'merchant_app/procurement/create/embroidery_load.html', context)
@login_required
def booking_index_views(request):
  
  if request.user.is_superuser == True:
    booking_obj=procurement_models.Bookings.objects.all().order_by('-id')
  elif request.user.marchant_user_type == 'merchant_mother_admin':
    booking_obj=procurement_models.Bookings.objects.all().order_by('-id')
  elif request.user.marchant_user_type == 'merchant_sister_admin':
    booking_obj=procurement_models.Bookings.objects.all().order_by('-id')
  elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
    teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True) 
    booking_obj=procurement_models.Bookings.objects.filter(team__id__in=list(teams)).order_by('-id')

  paginator = Paginator(booking_obj, 20)  # Show 10 bookings per page
  page = request.GET.get('page')  # Get the page number from the URL

  try:
      bookings = paginator.page(page)
  except PageNotAnInteger:
      bookings = paginator.page(1)  # If page is not an integer, deliver the first page
  except EmptyPage:
      bookings = paginator.page(paginator.num_pages)  # If page is out of range, deliver the last page

  context={
    'booking_obj':bookings
  }
  return render(request, 'merchant_app/procurement/booking_index.html',context)







@login_required
def ajax_po_load_from_budget(request):
  budget_id = request.GET.get('budgetID')

  budget = budget_models.BudgetNames.objects.get(id=budget_id)
  budgeted_pos = budget_models.BudgetPOS.objects.filter(budget_name=budget).values_list('purchase_order',flat=True).order_by()
  purchase_orders = purchase_order_models.PurchaseOrders.objects.filter(id__in=list(budgeted_pos))
  if purchase_orders:
        PurchaseOrderFormset = modelformset_factory(purchase_order_models.PurchaseOrders, form=procurement_forms.BookingPOsForm, extra=0)
        purchase_order_formset = PurchaseOrderFormset(queryset=purchase_orders,prefix='budget_po_formset')

  context={
    'purchase_order_formset': purchase_order_formset
  }
  return render(request,'merchant_app/procurement/create/po_load_from_budget.html',context)



@login_required
def procurement_create_views(request):  #all booking is created by this view
 
  booking_form=procurement_forms.SuperUserFabricBookingsForm()
  if request.user.is_superuser == True:
      booking_form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved").order_by('-id')
      booking_form.fields['team'].queryset=merchant_team_models.MerchantTeams.objects.all()
  elif request.user.marchant_user_type == 'merchant_mother_admin':
      booking_form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(team__mother_organization__id = request.user.mother_organization.id,management_budget_submit_status="Approved").order_by('-id')
      booking_form.fields['team'].queryset=merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = request.user.mother_organization.id)

  elif request.user.marchant_user_type == 'merchant_sister_admin':
      booking_form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(team__sister_organization__id = request.user.sister_organization.id,management_budget_submit_status="Approved").order_by('-id')
      booking_form.fields['team'].queryset=merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = request.user.mother_organization.id,sister_organization__id = request.user.sister_organization.id)
  elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
      teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
      booking_form.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(team__id__in=list(teams),management_budget_submit_status="Approved").order_by('-id')
      booking_form.fields['team'].queryset=merchant_team_models.MerchantTeams.objects.filter(id__in=list(teams))
  PurchaseOrderFormset = modelformset_factory(purchase_order_models.PurchaseOrders, form=procurement_forms.BookingPOsForm, extra=0)
  purchase_order_formset = PurchaseOrderFormset(queryset=purchase_order_models.PurchaseOrders.objects.none(),prefix='budget_po_formset')
  if request.method == 'POST':
    booking_form=procurement_forms.SuperUserFabricBookingsForm(request.POST)
    purchase_order_formset = PurchaseOrderFormset(request.POST,prefix='budget_po_formset')

    
    if booking_form.is_valid():
        # print('booking_form',booking_form)
        fabric_list=booking_form.cleaned_data['fabric']   
        accessory_list=booking_form.cleaned_data['accessory']   
        wash_list=booking_form.cleaned_data['wash']   
        print_list=booking_form.cleaned_data['print']   
        embroidery_list=booking_form.cleaned_data['embroidery']   
        budget=booking_form.cleaned_data['budget']
        booking_number=booking_form.cleaned_data['booking_number']
        
            
        if len(fabric_list) == 0 and len(accessory_list) == 0 and len(wash_list) ==0 and len(print_list)==0 and len(embroidery_list)==0:
            messages.error(request, 'Please Select Any Item')
            booking_form=procurement_forms.SuperUserFabricBookingsForm(request.POST)
            purchase_order_formset = PurchaseOrderFormset(request.POST,prefix='budget_po_formset')
                          
            context={
              'booking_form':booking_form,
              'purchase_order_formset': purchase_order_formset

            }
            return render(request, 'merchant_app/procurement/create/create.html',context)
         
        else:
                try:
                      with transaction.atomic():
            
                        booking_object=procurement_models.Bookings.objects.create(pi_address=booking_form.cleaned_data['pi_address'],warehouse=booking_form.cleaned_data['warehouse'],team=booking_form.cleaned_data['team'], supplier_info = booking_form.cleaned_data['supplier_info'],remarks = booking_form.cleaned_data['remarks'],btb_supplier=booking_form.cleaned_data['btb_supplier'],original_supplier=booking_form.cleaned_data['original_supplier'],mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,budget=budget,supplier_origin=booking_form.cleaned_data['supplier_origin'],booking_number=booking_form.cleaned_data['booking_number'])
                
                        if booking_object :
                              booking_id = booking_object.id  
                              for fabric in fabric_list:
                                procurement_models.FabricBookings.objects.create(bookings=booking_object,fabric_item=fabric,cost_per_unit=fabric.cost_per_unit)
                              for accessory in accessory_list:
                                procurement_models.AccessoryBookings.objects.create(bookings=booking_object,accessory_item=accessory,cost_per_unit=accessory.cost_per_unit)
                              for wash in wash_list:
                                procurement_models.WashBookings.objects.create(bookings=booking_object,wash_item=wash,cost_per_unit=(wash.total_price/wash.consolidated_base_wash.wash_qty_pc))
                              for item in print_list:
                                procurement_models.PrintBookings.objects.create(bookings=booking_object,print_item=item,cost_per_unit=item.print_cost)
                              for item in embroidery_list:
                                procurement_models.EmbroideryBookings.objects.create(bookings=booking_object,embroidery_item=item,cost_per_unit=item.embroidery_cost)

                              if purchase_order_formset.is_valid():
                            
                                    flag=0
                                    for form in purchase_order_formset:
                                      if int(form.cleaned_data.get('booking_qty'))>0:
                                        flag=1
                                        break
                                    if flag==1:
                                      for form in purchase_order_formset:
                                          booking_qty = form.cleaned_data.get('booking_qty')
                                          
                                          
                                          purchase_order_object = form.save(commit=False)
                                          booking_po = procurement_models.BookingPOs()
                                          booking_po.booking= booking_object
                                          booking_po.booked_qty = booking_qty
                                          booking_po.po = purchase_order_object
                                          booking_po.save()
                                    else:
                                        transaction.set_rollback(True) 
                                        raise ValueError("Atleast One Po Should Have Gmt Qty more than 1")
                              else:
                                messages.error(request, "PO Quantity is not saved. Error {}".format(purchase_order_formset.errors ))
                except Exception as e:
                            booking_form=procurement_forms.SuperUserFabricBookingsForm(request.POST)
                            purchase_order_formset = PurchaseOrderFormset(request.POST,prefix='budget_po_formset')
                            messages.error(request,"Error {}".format(e))
                            context={
                              'booking_form':booking_form,
                              'purchase_order_formset': purchase_order_formset

                            }
                            return render(request, 'merchant_app/procurement/create/create.html',context)
                            
                  
                       
                        

        
        return redirect('booking-index',booking_id)
  context={
      'booking_form':booking_form,

    }
  return render(request, 'merchant_app/procurement/create/create.html',context)


@login_required
def booking_po_create(request,booking_id):
    booking_po_form = procurement_forms.BookingPOCreateForm()
    booking=procurement_models.Bookings.objects.get(id=booking_id)
    purchase_order_ids = budget_models.BudgetPOS.objects.filter(budget_name=booking.budget).values_list('purchase_order',flat=True)
    booking_po_form.fields['po'].queryset=purchase_order_models.PurchaseOrders.objects.filter(id__in= purchase_order_ids)
    if request.method=="POST":
       booking_po_form = procurement_forms.BookingPOCreateForm(request.POST)
       if booking_po_form.is_valid():
          if booking_po_form.cleaned_data['booked_qty']>0:
              booking_po=booking_po_form.save(commit=False)
              booking_po.booking = booking
              booking_po.save()
              messages.success(request,"PO saved successfully")
              return redirect('booking-index',booking_id)
          else:
              messages.error(request,'Booking Qty Can Not be 0 or Negative')
              booking_po_form = procurement_forms.BookingPOCreateForm(request.POST)
              context={
                    'form':booking_po_form
              }
              return render(request,'merchant_app/procurement/create/booking_pos_create.html',context)



             

    context={
       'form':booking_po_form
    }
          
    return render(request,'merchant_app/procurement/create/booking_pos_create.html',context)

@login_required
def booking_po_delete(request,id,booking_id):
   booking_po= procurement_models.BookingPOs.objects.get(id=id)
   booking_po.delete()
   messages.success(request,"PO is deleted!!")
   return redirect('booking-index',booking_id)


@login_required
def booking_delete_view(request,id):
    booking = procurement_models.Bookings.objects.get(id=id)
    try:
      booking.delete()
    except Exception as e:
      messages.error(request,"Item can not be deleted.Error {}".format(e))

    return redirect('procurement-index')
   
      
          




@login_required
def item_wise_procurement_create_views(request,pk):
  booking_obj=procurement_models.Bookings.objects.get(id=pk)
  fabric_booking_obj=procurement_models.FabricBookings.objects.filter(bookings=booking_obj)
  accessory_booking_obj=procurement_models.AccessoryBookings.objects.filter(bookings=booking_obj)
  wash_booking_obj=procurement_models.WashBookings.objects.filter(bookings=booking_obj)
  print_booking_obj=procurement_models.PrintBookings.objects.filter(bookings=booking_obj)
  embroidery_booking_obj=procurement_models.EmbroideryBookings.objects.filter(bookings=booking_obj)
  booking_pos = procurement_models.BookingPOs.objects.filter(booking=booking_obj)
  context={
    'booking_obj':booking_obj,
    'fabric_booking_obj':fabric_booking_obj,
    'accessory_booking_obj':accessory_booking_obj,
    'wash_booking_obj':wash_booking_obj,
    'print_booking_obj':print_booking_obj,
    'embroidery_booking_obj':embroidery_booking_obj,
    'booking_pos':booking_pos
  }
  return render(request, 'merchant_app/procurement/index.html',context)

@login_required
def fabric_procurement_specification_create_views(request,pk):
  fabric_obj=procurement_models.FabricBookingsSpecification.objects.filter(fabric_booking__id=pk)
  booking_fabric_obj=procurement_models.FabricBookings.objects.get(id=pk)
  booking_form=procurement_forms.SuperUserCreateFabricBookingSpecificationsForm()
  fabric_cost_per_unit_form=procurement_forms.SuperUserCreateFabricBookForm(instance=booking_fabric_obj)
  if request.method == 'POST':
    booking_form=procurement_forms.SuperUserCreateFabricBookingSpecificationsForm(request.POST)
    fabric_cost_per_unit_form=procurement_forms.SuperUserCreateFabricBookForm(request.POST,instance=booking_fabric_obj)
    if booking_form.is_valid() and fabric_cost_per_unit_form.is_valid():
      quantity=booking_form.cleaned_data['quantity']
      cost_per_unit=fabric_cost_per_unit_form.cleaned_data['cost_per_unit']
      if cost_per_unit is None:
        cost_per_unit=0
      if cost_per_unit <0:
        messages.error(request, 'error: Cost Per Unit Value always positive!!')
        return redirect('fabric-specification', pk) 
      booking_form = booking_form.save(commit=False)
      if quantity:
        if quantity <1:
          messages.error(request, 'error: Quantity Value always positive!!')
          return redirect('fabric-specification', pk) 
        booking_form.fabric_booking=booking_fabric_obj
        if ((quantity*cost_per_unit)+booking_fabric_obj.booking_qty['grand_total_cost'])<= booking_fabric_obj.fabric_item.total_cost:
          booking_form.cost_per_unit=cost_per_unit
          booking_form.save()
          # fabric_cost_per_unit_form.save()
          messages.success(request, 'Success: Specification is added')
          return redirect('fabric-specification', pk)   
        else:
          messages.error(request, 'Success: Budget Value Limit exit')
          return redirect('fabric-specification', pk)   
  context={
    'fabric_obj':fabric_obj,
    'booking_form':booking_form,
    'fabric_cost_per_unit_form':fabric_cost_per_unit_form,
    'booking_fabric_obj':booking_fabric_obj
  }
  return render(request,'merchant_app/procurement/create/fabric_index.html',context)


@login_required
def fabric_booking_specification_delete(request,pk,id):
  try:
    selected_booking = get_object_or_404(procurement_models.FabricBookingsSpecification, id = id)   
    selected_booking.delete()
    messages.success(request, 'Success: Specification is deleted')
    return redirect('fabric-specification', pk)
  except:
    messages.error(request, 'Delete is not possible')
    return redirect('fabric-specification', pk)


@login_required
def wash_procurement_specification_create_views(request,pk):

  booking_wash_obj=procurement_models.WashBookings.objects.get(id=pk)
  form=procurement_forms.SuperUserCreateWashBookForm(instance=booking_wash_obj)
  if request.method == 'POST':
    form=procurement_forms.SuperUserCreateWashBookForm(request.POST,instance=booking_wash_obj)
    if form.is_valid():
      quantity=form.cleaned_data['quantity']
      cost_per_unit=form.cleaned_data['cost_per_unit']
      form = form.save(commit=False)
      form.wash_item=booking_wash_obj.wash_item
      if quantity <1 or cost_per_unit <0 :
        messages.error(request, 'error: Quantity and Cost per unit Value always positive!!')
        return redirect('booking-index',booking_wash_obj.bookings.id) 
      if (quantity*cost_per_unit)+booking_wash_obj.booking_qty['grand_total_cost']<=booking_wash_obj.wash_item.total_price:
        form.save()
        messages.success(request, 'Success: Specification is added')
        return redirect('booking-index',booking_wash_obj.bookings.id) 
      else:
        messages.error(request, 'Error: Budget Value Limit exit')
        return redirect('booking-index',booking_wash_obj.bookings.id)
    else:
      
      form=procurement_forms.SuperUserCreateWashBookForm()
  context={
    'booking_wash_obj':booking_wash_obj,
    'form':form,
  }
  return render(request,'merchant_app/procurement/create/wash_index.html',context)

@login_required
def print_procurement_specification_create_views(request,pk):

  booking_print_obj=procurement_models.PrintBookings.objects.get(id=pk)
  form=procurement_forms.SuperUserCreatePrintBookForm(instance=booking_print_obj)
  if request.method == 'POST':
    form=procurement_forms.SuperUserCreatePrintBookForm(request.POST,instance=booking_print_obj)
    if form.is_valid():
      quantity=form.cleaned_data['quantity']
      cost_per_unit=form.cleaned_data['cost_per_unit']
      form = form.save(commit=False)
      form.print_item=booking_print_obj.print_item
      if quantity <1 or cost_per_unit <0 :
        messages.error(request, 'error: Quantity and Cost per unit Value always positive!!')
        return redirect('booking-index',booking_print_obj.bookings.id) 
      if (quantity*cost_per_unit)+booking_print_obj.booking_qty['total_cost']<=booking_print_obj.print_item.total_price:
        form.save()
        messages.success(request, 'Success: Specification is added')
        return redirect('booking-index',booking_print_obj.bookings.id) 
      else:
        messages.error(request, 'Error: Budget Value Limit exit')
        return redirect('booking-index',booking_print_obj.bookings.id) 
  context={
    'booking_print_obj':booking_print_obj,
    'form':form,
  }
  return render(request,'merchant_app/procurement/create/print_index.html',context)

@login_required
def embroidery_procurement_specification_create_views(request,pk):

  booking_embroidery_obj=procurement_models.EmbroideryBookings.objects.get(id=pk)
  form=procurement_forms.SuperUserCreateEmbroideryBookForm(instance=booking_embroidery_obj)
  if request.method == 'POST':
    form=procurement_forms.SuperUserCreateEmbroideryBookForm(request.POST,instance=booking_embroidery_obj)
    if form.is_valid():
      quantity=form.cleaned_data['quantity']
      cost_per_unit=form.cleaned_data['cost_per_unit']
      form = form.save(commit=False)
      form.embroidery_item=booking_embroidery_obj.embroidery_item
      if quantity <1 or cost_per_unit <0 :
        messages.error(request, 'error: Quantity and Cost per unit Value always positive!!')
        return redirect('booking-index',booking_embroidery_obj.bookings.id) 
      if (quantity*cost_per_unit)+booking_embroidery_obj.booking_qty['total_cost']<=booking_embroidery_obj.embroidery_item.total_price:
        form.save()
        messages.success(request, 'Success: Specification is added')
        return redirect('booking-index',booking_embroidery_obj.bookings.id) 
      else:
        messages.error(request, 'Error: Budget Value Limit exit')
        return redirect('booking-index',booking_embroidery_obj.bookings.id) 
      
  context={
    'booking_embroidery_obj':booking_embroidery_obj,
    'form':form,
  }
  return render(request,'merchant_app/procurement/create/embroidery_index.html',context)
@login_required
def accessory_booking_specification_delete(request,pk,id):
  try:
    selected_booking = get_object_or_404(procurement_models.AccessoryBookingsSpecification, id = id)   
    selected_booking.delete()
    messages.success(request, 'Success: Specification is deleted')
    return redirect('accessory-specification', pk)
  except:
    messages.error(request, 'Delete is not possible')
    return redirect('accessory-specification', pk)
  
@login_required
def accessory_procurement_specification_create_views(request,pk):
  accessory_obj=procurement_models.AccessoryBookingsSpecification.objects.filter(accessory_booking__id=pk)
  booking_accessory_obj=procurement_models.AccessoryBookings.objects.get(id=pk)
  booking_form=procurement_forms.SuperUserCreateAccessoryBookingSpecificationsForm()
  accessory_cost_per_unit_form=procurement_forms.SuperUserCreateAccessoryBookForm(instance=booking_accessory_obj)
  if request.method == 'POST':
    booking_form=procurement_forms.SuperUserCreateAccessoryBookingSpecificationsForm(request.POST)
    accessory_cost_per_unit_form=procurement_forms.SuperUserCreateAccessoryBookForm(request.POST,instance=booking_accessory_obj)
    if booking_form.is_valid() and accessory_cost_per_unit_form.is_valid():
      quantity=booking_form.cleaned_data['quantity']
      booking_form = booking_form.save(commit=False)
      cost_per_unit=accessory_cost_per_unit_form.cleaned_data['cost_per_unit']
      if cost_per_unit is None:
        cost_per_unit=0
      if cost_per_unit <0:
        messages.error(request, 'error: Cost Per Unit Value always positive!!')
        return redirect('accessory-specification', pk) 
      if quantity:
        if quantity <1:
          messages.error(request, 'error: Quantity Value always positive!!')
          return redirect('fabric-specification', pk) 
        booking_form.accessory_booking=booking_accessory_obj
        if ((quantity*cost_per_unit)+booking_accessory_obj.booking_qty['grand_total_cost'])<= booking_accessory_obj.accessory_item.total_cost:
          booking_form.cost_per_unit=cost_per_unit
          booking_form.save()
          # accessory_cost_per_unit_form.save()
          messages.success(request, 'Success: Specification is added')
          return redirect('accessory-specification', pk)   
        else:
          messages.error(request, 'Success: Budget Value Limit exit')
          return redirect('accessory-specification', pk) 
  context={
    'accessory_obj':accessory_obj,
    'booking_form':booking_form,
    'accessory_cost_per_unit_form':accessory_cost_per_unit_form,
    'booking_accessory_obj':booking_accessory_obj
  }
  return render(request,'merchant_app/procurement/create/accessory_index.html',context)

def generate_booking_sheet_views(request,pk):
    print("This view is calling")
    booking = procurement_models.Bookings.objects.get(id=pk)
    fabric_list = procurement_models.FabricBookingsSpecification.objects.filter(fabric_booking__bookings=booking)
    accessory_list = procurement_models.AccessoryBookingsSpecification.objects.filter(accessory_booking__bookings=booking)
    wash_list = procurement_models.WashBookings.objects.filter(bookings=booking)
    print_list = procurement_models.PrintBookings.objects.filter(bookings=booking)
    embroidery_list = procurement_models.EmbroideryBookings.objects.filter(bookings=booking)
    # unit_selection = booking_specifications[0].unit
    # booking_pos = procurement_models.BookingPos.objects.filter(bookings=booking)
    # bookings_po_list = list(procurement_models.BookingPos.objects.filter(bookings=booking).values_list('po_number', flat=True))
    # gmts_qty = total_gmts_qty(bookings_po_list)
    # total_qty=0
    # total_price =0
    
    # for booking_item in booking_specifications:
    #   total_qty += booking_item.quantity
      # total_price += booking_item.amount
    context={
      'fabric_list':fabric_list,
      'booking':booking,
      'accessory_list':accessory_list,
      'wash_list':wash_list,
      'print_list':print_list,
      'embroidery_list':embroidery_list
    }
    # context={'booking': booking, 'booking_specifications': booking_specifications, 'supplier': 'Test','total_qty':total_qty,}
    return render(request,'merchant_app/procurement/fabric/create/invoice.html',context)

# @login_required
# def procurement_index_view(request):
#     if request.user.is_superuser == True:
#       booking_objects=procurement_models.Bookings.objects.all().order_by('-id')
    
#     elif request.user.marchant_user_type == 'merchant_mother_admin':
#       booking_objects=procurement_models.Bookings.objects.filter(mother_organization__id = request.user.mother_organization.id).order_by('-id')
    
#     elif request.user.marchant_user_type == 'merchant_sister_admin':
#       booking_objects=procurement_models.Bookings.objects.filter(sister_organization__id = request.user.sister_organization.id).order_by('-id')
#     else:
#         teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
#         booking_objects=procurement_models.Bookings.objects.filter(team__id__in=list(teams)).order_by('-id')

    
#     booking_list=[]
#     for item in booking_objects:
#        quantity = procurement_models.BookingSpecifications.objects.filter(bookings=item).aggregate(Sum('quantity'))['quantity__sum']
#        booking_list.append({'item':item,'quantity':quantity})
    
#     context = {
#       'booking_list': booking_list
#     }
#     return render(request,'merchant_app/procurement/index.html', context)

# @login_required
# def booking_sheet_details_views(request,pk):
   
#     booking = procurement_models.Bookings.objects.get(id=pk)
#     booking_specifications = procurement_models.BookingSpecifications.objects.filter(bookings=booking)
#     payment_form = procurement_forms.ProcurementSubmissionForm()

#     #form hide conditions
#       # if the booking is_submitted_to_account is true
#     if booking.is_submitted_to_account == True:
#        form_hide = True
#        payment_request_method = 'Submitted For BTB Opening'
#     else:
#        form_hide = False
#        payment_request_method = False

#     if request.method=="POST":
#         payment_form = procurement_forms.ProcurementSubmissionForm(request.POST)
        
#         if payment_form.is_valid():
#             status = payment_form.cleaned_data['payment_request']
#             print('status',status)
#             if status=='btb':
#                booking.is_submitted_to_account=True
#                booking.save()
#                return redirect("booking_sheet_details",pk)
#         else:
#           print("erros", payment_form.errors)

          

    
#     total_qty=0
#     total_price =0
    
#     for booking_item in booking_specifications:
#       total_qty += booking_item.quantity
#       # total_price += booking_item.amount

#     context={'booking': booking, 'booking_specifications': booking_specifications, 'supplier': 'Test','total_qty':total_qty,'payment_form':payment_form, 'form_hide': form_hide, 'payment_request_method':payment_request_method}
#     return render(request,'merchant_app/procurement/details.html',context)

# @login_required
# def bokking_delete_views(request,pk):
#    booking = procurement_models.Bookings.objects.get(id=pk)
#    booking.delete()
#    return redirect('procurement_index')