
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import budget_models, merchant_team_models, style_models, purchase_order_models, accessory_models, fabric_models, lot_number_models, fabric_unit_models, accessory_unit_models,wash_models,embroidery_models,cm_models,print_models,commercial_and_other_models,merchant_team_user_models, supplier_models,material_test_models,pi_upload_models,btb_opening_request_models,sales_contract_models
from merchant_app.forms import budget_forms,accessory_forms,fabric_forms,btb_opening_request_forms,pi_upload_forms
from merchant_app.forms import budget_forms

from merchant_app.views import consolidated_item_views
from datetime import date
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
from django.http import JsonResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse,HttpResponseRedirect
from f_nd_b_app.models import files_models,btb_settlement_models
from accounts_app.models import f_nd_b_user_models


@login_required
def btb_opening_create_views(request):
    
    if request.method == 'POST':
        form = btb_opening_request_forms.BTBOpeningRequestForm(request.POST)
        form.fields['pi'].queryset =pi_upload_models.SupplierPIs.objects.filter(btb_pi_request__isnull=True).order_by('-id')
        
        if request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            form.fields['pi'].queryset =pi_upload_models.SupplierPIs.objects.filter(team__id__in=list(teams), btb_pi_request__isnull=True).order_by('-id')
            form.fields['sales_contract'].queryset =sales_contract_models.BuyerSalesContracts.objects.filter(team__id__in=list(teams)).order_by('-id')
       
        if form.is_valid():
            pi=form.cleaned_data['pi']

            btb_opening_request_models.BtbOpeningRequests.objects.create(pi=pi,supplier=pi.supplier,pi_value=pi.pi_value,btb_value=form.cleaned_data['btb_value'],supplier_type=pi.supplier_type,tenor=pi.tenor,sales_contract=form.cleaned_data['sales_contract'])

            messages.success(request, "BTB Opening Request Created successfully!!")
            return redirect('btb-opening-index')
        else:
            return render(request, 'merchant_app/btb_opening/create.html', {'form':form})

        
    form = btb_opening_request_forms.BTBOpeningRequestForm()
    form.fields['pi'].queryset =pi_upload_models.SupplierPIs.objects.filter(btb_pi_request__isnull=True).order_by('-id')

    if request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        form.fields['pi'].queryset =pi_upload_models.SupplierPIs.objects.filter(btb_pi_request__isnull=True,team__id__in=list(teams)).order_by('-id')
        form.fields['sales_contract'].queryset =sales_contract_models.BuyerSalesContracts.objects.filter(team__id__in=list(teams)).order_by('-id')
    context = {
        'form': form,
    }
    return render(request, 'merchant_app/btb_opening/create.html', context)

from f_nd_b_app.models import back_to_back_models
@login_required
def btb_opening_update_views(request, pk):
   
    try:
        btb_opening_request = btb_opening_request_models.BtbOpeningRequests.objects.get(id=pk)
        
    except btb_opening_request_models.BtbOpeningRequests.DoesNotExist:
        messages.error(request, "BTB Opening Request not found.")
        return redirect('btb-opening-index')

    
    if request.method == 'POST':
       
        form = btb_opening_request_forms.BTBOpeningRequestUpdateForm(request.POST, instance=btb_opening_request)

        if request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user).values_list('team', flat=True)
            # form.fields['pi'].queryset = pi_upload_models.SupplierPIs.objects.filter(team__id__in=list(teams)).order_by('-id')

        if form.is_valid():
            btb_opening_request = form.save()
            messages.success(request, "BTB Opening Request Updated Successfully!!!")
            return redirect('btb-opening-index')
        else:
            return render(request, 'merchant_app/btb_opening/update.html', {'form': form})

    form = btb_opening_request_forms.BTBOpeningRequestUpdateForm(instance=btb_opening_request)

    if request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=request.user).values_list('team', flat=True)
        print("teams", teams)
        # form.fields['pi'].queryset = pi_upload_models.SupplierPIs.objects.filter(team__id__in=list(teams)).order_by('-id')


    btb_payment_requests = btb_opening_request_models.BtbPaymentRequests.objects.filter(opening_request=btb_opening_request)
    payment_list=[]
    try:
        btb_lc = back_to_back_models.LCOpenedRequests.objects.get(request= btb_opening_request).btb_lc
    except:
        btb_lc=None
    for item in btb_payment_requests:
        if back_to_back_models.BTBPayments.objects.filter(payment_request=item).exists():
            payments  = back_to_back_models.BTBPayments.objects.filter(payment_request=item)
            
            for payment in payments:
                payment_list.append({'payment_request': item, 'payments': payment, 'btb_lc':btb_lc})

          
        else:
            payments=None
            payment_list.append({'payment_request': item, 'payments': None,'btb_lc':btb_lc})


    context = {
        'form': form,
        'btb_opening_request': btb_opening_request,
        'payment_list':payment_list,
        

    }
    return render(request, 'merchant_app/btb_opening/update.html', context)


def btb_opening_delete_views(request, pk):
    try:
        selected_request = btb_opening_request_models.BtbOpeningRequests.objects.get(id=pk)
        selected_request.delete()
        messages.success(request, "BTB Opening Request Deleted Successfully!!!")
        return redirect('btb-opening-index')
    except Exception as e:
        messages.error(request, "Delete is not possible.Error {}".format(e))
        return redirect ('btb-opening-index')


@login_required
def btb_opening_index_views(request):

    if request.user.is_superuser == True:
        btb_payments=btb_opening_request_models.BtbPaymentRequests.objects.filter(is_fnb_created=False).order_by('-id')
        btb_payments_obj=btb_opening_request_models.BtbPaymentRequests.objects.filter(manager_approval_status='submitted', is_fnb_created=False).order_by('-id')
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        btb_payments=btb_opening_request_models.BtbPaymentRequests.objects.filter(is_fnb_created=False).order_by('-id')
        if 'payment_request_manager_approval' in request.user.merchant_permissions:
            btb_payments_obj=btb_opening_request_models.BtbPaymentRequests.objects.filter(manager_approval_status='submitted', is_fnb_created=False).order_by('-id')
        else:
            btb_payments_obj=None
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        btb_payments=btb_opening_request_models.BtbPaymentRequests.objects.filter.filter(is_fnb_created=False).order_by('-id')
        if 'payment_request_manager_approval' in request.user.merchant_permissions:
            btb_payments_obj=btb_opening_request_models.BtbPaymentRequests.objects.filter(manager_approval_status='submitted', is_fnb_created=False).order_by('-id')
        else:
            btb_payments_obj=None
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        btb_payments=btb_opening_request_models.BtbPaymentRequests.objects.filter(team__id__in=list(teams), is_fnb_created=False)
        if 'payment_request_manager_approval' in request.user.merchant_permissions:
            btb_payments_obj=btb_opening_request_models.BtbPaymentRequests.objects.filter(manager_approval_status='submitted',team__id__in=list(teams), is_fnb_created=False).order_by('-id')
        else:
            btb_payments_obj=None
    
   
    paginator = Paginator(btb_payments, 20)  # Show 10 bookings per page
    page = request.GET.get('page')  # Get the page number from the URL

    try:
        btb_payments = paginator.page(page)
    except PageNotAnInteger:
        btb_payments = paginator.page(1)  # If page is not an integer, deliver the first page
    except EmptyPage:
       btb_payments= paginator.page(paginator.num_pages)  # If page is out of range, deliver the last page

    context = {
        'btb_payments': btb_payments,
        'btb_payments_obj':btb_payments_obj,
    }

    return render(request, 'merchant_app/btb_opening/index.html', context)


def get_pi_data(request):
    pi_id = request.GET.get('pi_id', None)
    if pi_id:
        try:
            pi = pi_upload_models.SupplierPIs.objects.get(id=pi_id)
            if pi.tenor.terms!='advance' and pi.tenor.terms != 'at_sight':
                temp="{} days of {}".format(pi.tenor.days_need, pi.tenor.get_my_choice_display_name)
            else:
                temp="{} Payment".format(pi.tenor.get_my_choice_display_name)
            data = {
                'supplier': pi.supplier.supplier_name,
                'pi_value': pi.pi_value,
                'tenor': temp,
            }
            print('data',data)
            return JsonResponse(data)
        except pi_upload_models.SupplierPIs.DoesNotExist:
            return JsonResponse({'error': 'Invalid pi id'}, status=400)
    return JsonResponse({'error': 'No pi id provided'}, status=400)


@login_required
def btb_opening_index_search(request):
    search_id = request.GET.get('btb_index_list')
   
    if search_id is not None:
        btb_index_lists = (
            btb_opening_request_models.BtbPaymentPIs.objects.select_related("payment_request").filter(pi__pi_no__icontains=search_id)|
            btb_opening_request_models.BtbPaymentPIs.objects.select_related("payment_request").filter(pi__supplier__supplier_name__icontains=search_id)
        )
        print("btb_index_lists", btb_index_lists)
        context = {'btb_payments': btb_index_lists}
        return render(request, 'merchant_app/btb_opening/search.html', context)
    else: 
        messages.warning(request, "Please enter related value to search")
        return redirect('btb-opening-index')

def get_btb_max_value(request):
    pi_id = request.GET.get('pi_id')
    print(' pi_id', pi_id)
    if pi_id:
        # Assuming you have a model, e.g., PIModel, that contains the max value information
        pi = pi_upload_models.SupplierPIs.objects.get(id=pi_id)
        max_btb_value = pi.max_btb_value  # or however you get this value

        return JsonResponse({'max_btb_value': max_btb_value})
    return JsonResponse({'error': 'No pi id provided'}, status=400)



@login_required
def btb_payment_create_views(request):
    form = btb_opening_request_forms.BTBPaymnetRequestForm()
    PaymentRequestBreakdownFormset = modelformset_factory(files_models.BacklogPIBreakdown, form=btb_opening_request_forms.PaymentRequestBreakdownForm,extra=0)
    doc_form=btb_opening_request_forms.BTBPaymentDocumentChecklistForm()
    teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
 
    if request.user.is_superuser == True:
        form.fields['pi'].queryset = files_models.BacklogPI.objects.none()
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.all()
        form.fields['btb_lc'].queryset=back_to_back_models.BTBLCs.objects.none()
    elif request.user.marchant_user_type == 'merchant_mother_admin':
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = request.user.mother_organization_id)
        form.fields['pi'].queryset = files_models.BacklogPI.objects.none()
        form.fields['btb_lc'].queryset=back_to_back_models.BTBLCs.objects.none()
    elif request.user.marchant_user_type == 'merchant_sister_admin':
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(sister_organization__id = request.user.sister_organization_id)
        form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(management_status='Approved',btb_lc_file_old_pi__isnull=False)
        form.fields['btb_lc'].queryset=back_to_back_models.BTBLCs.objects.none()
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(management_status='Approved',budget__team__id__in=list(teams),btb_lc_file_old_pi__isnull=False)
        form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(id__in=list(teams))
        form.fields['pi'].queryset = files_models.BacklogPI.objects.none()
        form.fields['btb_lc'].queryset=back_to_back_models.BTBLCs.objects.none()

    if request.method == 'POST':
        form = btb_opening_request_forms.BTBPaymnetRequestForm(request.POST)
        doc_form=btb_opening_request_forms.BTBPaymentDocumentChecklistForm(request.POST)
        file_id = request.POST.get('file')
        supplier = request.POST.get('supplier')
        btb_lc = request.POST.get('btb_lc')
        lc_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc).values_list('old_request', flat=True)
        if request.user.is_superuser == True:
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(parent_file__id=file_id, supplier=supplier)
            form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(id__in=list(lc_obj),management_status='Approved',btb_lc_file_old_pi__isnull=False)
            form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.all()
        elif request.user.marchant_user_type == 'merchant_mother_admin':
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(parent_file__id=file_id, supplier=supplier)
            form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = request.user.mother_organization_id)
            form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(id__in=list(lc_obj),management_status='Approved',btb_lc_file_old_pi__isnull=False)
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(parent_file__id=file_id, supplier=supplier)
            form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(sister_organization__id = request.user.sister_organization_id)
            form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(id__in=list(lc_obj),management_status='Approved',btb_lc_file_old_pi__isnull=False)
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            form.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(parent_file__id=file_id, supplier=supplier)
            teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            form.fields['pi'].queryset = files_models.BacklogPI.objects.filter(id__in=list(lc_obj), management_status='Approved',btb_lc_file_old_pi__isnull=False, budget__team__id__in=list(teams))
            form.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(id__in = list(teams))
            

        pi_material_formset = PaymentRequestBreakdownFormset(request.POST,prefix='pi_material_formset')
        if form.is_valid() and pi_material_formset.is_valid() and doc_form.is_valid:
            has_material_entry = False
            for f in pi_material_formset:
                if f.cleaned_data.get('rcv_qty') and f.cleaned_data.get('consignment_value'):
                    has_material_entry = True
                    break

            if not has_material_entry:
                messages.error(request, "Please enter at least one material in materials details.")

            else:
                try:
                    with transaction.atomic():
                        payment_instance = form.save(commit=False)
                        status = form.cleaned_data['manager_approval_status']
                        payment_instance.manager_approval_status = status or 'not_submitted'
                        payment_instance.save()

                        for pi in form.cleaned_data['pi']:
                            btb_opening_request_models.BtbPaymentPIs.objects.create(
                                payment_request=payment_instance,
                                pi=pi
                            )

                        doc_instance = doc_form.save(commit=False)
                        doc_instance.payment_request = payment_instance
                        doc_instance.save()

                        for f in pi_material_formset:
                            if f.cleaned_data.get('rcv_qty') and f.cleaned_data.get('consignment_value'):
                                if hasattr(f, 'balance_alert'):
                                    btb_opening_request_models.BTBPaymentBreakdown.objects.create(
                                        payment_request=payment_instance,
                                        pi_breakdown=f.cleaned_data['id'],
                                        received_qty=f.cleaned_data['rcv_qty'],
                                        consignment_value=f.cleaned_data['consignment_value'],
                                        is_overruled=True
                                    )
                                    messages.warning(request, f.balance_alert)
                                else:
                                    btb_opening_request_models.BTBPaymentBreakdown.objects.create(
                                        payment_request=payment_instance,
                                        pi_breakdown=f.cleaned_data['id'],
                                        received_qty=f.cleaned_data['rcv_qty'],
                                        consignment_value=f.cleaned_data['consignment_value']
                                    )

                        messages.success(request, "BTB Payment Request Created successfully!!")
                        return redirect('btb-opening-index')

                except Exception as e:
                    print(e)
                    messages.error(request, "Acceptance Request is not created")

            
        
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")

            # Show formset errors
            for form_item in pi_material_formset:
                for field, errors in form_item.errors.items():
                    for error in errors:
                        messages.error(request, f"{field.capitalize()}: {error}")
        
    
   
    context = {
        'form': form,
        'doc_form':doc_form
    }

    return render(request, 'merchant_app/btb_payment/create.html', context)

@login_required
def payment_request_delete(request,id,pk):
    try:
        payment_request = btb_opening_request_models.BtbPaymentRequests.objects.get(id=pk)
        payment_request.delete()
        messages.success(request, "Successfully Deleted")
    except Exception as e:
        messages.error(request, "Can not be deleted.Error {}".format(e))
    return redirect('btb_opening_update',id)



@login_required
def payment_request_update(request,id,pk):

    payment_request = btb_opening_request_models.BtbPaymentRequests.objects.get(id=pk)

    form = btb_opening_request_forms.BTBPaymnetRequestUpdateForm(instance=payment_request)

    if request.method=='POST':
        form=btb_opening_request_forms.BTBPaymnetRequestUpdateForm(request.POST,instance=payment_request)
        if form.is_valid():
            form.save()
            messages.success(request, 'Updated Successfully')
            return redirect('btb_opening_update',id)
        else:
            messages.error(request,'Invalid Input. Error {}'.format(form.errors))
            return redirect('btb_opening_update',id)
    context={
        'payment_request': payment_request,
        'form':form
    }
    return render(request, 'merchant_app/btb_payment/update.html', context)
            

# PI UPLOAD DETAILS

@login_required
def btb_positions_details_view(request, pk):
    btb_payment_request_obj = btb_opening_request_models.BtbPaymentRequests.objects.get(id=pk)
    try:
        doc_obj=btb_opening_request_models.BTBPaymentDocumentChecklists.objects.get(payment_request=btb_payment_request_obj)
    except:
        doc_obj = None
    if request.method == 'POST':
        form = pi_upload_forms.MANAGERSBTBpaymenttatusForm(request.POST)
        doc_form=btb_opening_request_forms.BTBPaymentDocumentChecklistForm(request.POST,instance=doc_obj)
        new_status = request.POST.get('f_nd_b_submission')
        if new_status == 'submitted':
            if not btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=btb_payment_request_obj).exists():
                messages.error(request, "Please enter at least one material in materials details.")
                return redirect("btb_position_details", btb_payment_request_obj.id)
            btb_payment_request_obj.manager_approval_status = new_status
            btb_payment_request_obj.save()
            messages.success(request, "FNB Submission status updated.")
            return redirect('btb-opening-index')
        if form.is_valid():
            status = form.cleaned_data['manager_approval_status']

            btb_payment_request_obj.manager_approval_status = status
            btb_payment_request_obj.mdr_approver = request.user
            if form.cleaned_data['manager_comment']:
                btb_payment_request_obj.manager_comment = form.cleaned_data['manager_comment']
            if status == 'Approved':
                btb_payment_request_obj.f_nd_b_submission = 'submitted_from_merchant'
            btb_payment_request_obj.save()
            return redirect('btb-opening-index')
        if doc_form.is_valid():
            doc_form.save()
            messages.success(request, "Document Checklist updated.")
            return redirect('btb_position_details',pk)
    else:
        form = pi_upload_forms.MANAGERSBTBpaymenttatusForm()
  
    btb_payment_obj=back_to_back_models.BTBPayments.objects.filter(payment_request__id=pk).first()
    if btb_payment_obj:
        btb_settlement_obj=btb_settlement_models.BTBSettlement.objects.filter(btb_payment_request__id=btb_payment_obj.id).first()
    else:
        btb_settlement_obj= None
    pids=btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=btb_payment_request_obj).values_list('pi',flat=True).distinct()
    pi_details = files_models.BacklogPI.objects.filter(id__in=list(pids)).prefetch_related("documents")
    # pi_documents = files_models.BacklogPIDocument.objects.filter(backlog_pi_id__in=list(pi_details))
    payment_breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(payment_request=btb_payment_request_obj)
    fndb_submission_choices = pi_upload_forms.submission_status_choice
    doc_form=btb_opening_request_forms.BTBPaymentDocumentChecklistForm(instance=doc_obj)
    context = {
        "get_obj": btb_payment_request_obj,
        "payment_breakdown_obj": payment_breakdown_obj,
        "fndb_submission_choices": fndb_submission_choices,
        # "pi_documents": pi_documents,
        'form':form,
        'doc_obj':doc_obj,
        'doc_form':doc_form,
        'pi_details':pi_details,
        'btb_payment_obj':btb_payment_obj,
        'btb_settlement_obj':btb_settlement_obj,

    }
    return render(request, 'merchant_app/btb_payment/btb_positions_details.html', context)

@login_required
def btb_positions_delete_view(request, pk):
    try:
        get_obj = get_object_or_404(btb_opening_request_models.BtbPaymentRequests, id=pk)
        get_obj.delete()
        messages.success(request, "BTB Positions Deleted Successfully!!!")
        return redirect("btb-opening-index")
    except Exception as e:
        messages.error(request, "Delete is not possible.Error {}".format(e))
        return redirect("btb-opening-index")

@login_required
def btb_position_breakdown_create(request, pk):
    get_obj = btb_opening_request_models.BtbPaymentRequests.objects.get(id=pk)
    #btb_payment_breakdown_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.get(payment_request=pk)
    related_item = get_obj
    # form = btb_opening_request_forms.BTBPaymentBreakdownForm(item=related_item)
    if request.method == "POST":
        form = btb_opening_request_forms.BTBPaymentBreakdownForm(request.POST, item=related_item)
        if form.is_valid():
            try:
                breakdown = form.save(commit=False)
                pi = form.cleaned_data.get('pi')
                if not btb_opening_request_models.BtbPaymentPIs.objects.filter(pi=pi, payment_request=get_obj).exists():
                    btb_opening_request_models.BtbPaymentPIs.objects.create(pi=pi, payment_request=get_obj)
                 
                if hasattr(form, 'balance_alert'):
                    breakdown.payment_request = get_obj
                    breakdown.is_overruled = True
                    breakdown.save()
                    messages.warning(request, form.balance_alert)
                else:
                    breakdown.payment_request = get_obj
                    breakdown.save()
                messages.success(request, "BTB Positions Breakdown Created Successfully!!!")
                return redirect("btb_position_details", get_obj.id)
            except IntegrityError as e:
                if 'Duplicate entry' in str(e):
                    messages.error(request, "This PI Breakdown is already added to this BTB Payment Request.")
                else:
                    messages.error(request, f"Database error: {e}")
                return redirect("btb_position_details", get_obj.id)
        else:
            print(form.errors)
    else:
        form = btb_opening_request_forms.BTBPaymentBreakdownForm(item=related_item)
    context = {
        'form': form
    }
    return render(request, 'merchant_app/btb_payment/create_breakdown.html', context)

@login_required
def btb_position_breakdown_update(request, pk):
    get_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.get(id=pk)
    related_item = get_obj.pi_breakdown.pi
    form = btb_opening_request_forms.BTBPaymentBreakdownUpdateForm(instance=get_obj, item=related_item, consignment_obj=get_obj)
    if request.method == "POST":
        form = btb_opening_request_forms.BTBPaymentBreakdownUpdateForm(request.POST, instance=get_obj, item=related_item, consignment_obj=get_obj)
        if form.is_valid():
            breakdown_instance = form.save(commit=False)
            if hasattr(form, 'balance_alert'):
                breakdown_instance.is_overruled = True
                breakdown_instance.save()
                messages.warning(request, form.balance_alert)
            else:
                breakdown_instance.is_overruled = False
                breakdown_instance.save()
            messages.success(request, "BTB Positions Breakdown Updated Successfully!!!")
            return redirect("btb_position_details", get_obj.payment_request.id)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            # return redirect("btb_position_details", get_obj.payment_request.id)
    else:
        form = btb_opening_request_forms.BTBPaymentBreakdownUpdateForm(instance=get_obj, item=related_item, consignment_obj=get_obj)
    context = {
        'form': form
    }
    return render(request, 'merchant_app/btb_payment/update_breakdown.html', context)

@login_required
def btb_position_breakdown_delete(request, pk):
    get_obj = get_object_or_404(btb_opening_request_models.BTBPaymentBreakdown, id=pk)
    get_obj.delete()
    messages.success(request, "BTB Positions Breakdown Deleted Successfully!!!")
    return redirect("btb_position_details", get_obj.payment_request.id)

# AJAX PI LOAD

@login_required
def ajax_load_btb_lc_from_file(request):
    file_id = request.GET.get('file_id')
    supplier_id = request.GET.get('supplier_id')
    btb_obj = back_to_back_models.BTBLCs.objects.filter(parent_file__id=file_id, supplier=supplier_id)
    return render(request, 'merchant_app/btb_payment/load_btb_lc_from_file.html', {"btb_obj": btb_obj})


@login_required
def ajax_load_pi_details(request):
    pi_id = request.GET.getlist('piID[]') 
    pi_details = files_models.BacklogPI.objects.filter(
        id__in=pi_id
    ).prefetch_related("documents")
    context = {
        'pi_details': pi_details,
    }
    return render(request, 'merchant_app/btb_payment/load_pi_details.html', context)


@login_required
def ajax_load_items_data(request):
    item_id = request.GET.get("item_id")
    item = files_models.BacklogPIBreakdown.objects.select_related('pi').get(id=item_id)
    unit = str(item.backlog_budget_costing.unit) if item.backlog_budget_costing.unit else ''
    item_data = {
        'hs_code': item.hs_code,
        'qty': item.qty,
        'pi_value': item.pi.pi_value,
        'balance': item.balance,
        'unit': unit
    }
    return JsonResponse({'item_obj': item_data})

@login_required
def ajax_load_pi_from_btb_lc(request):
    btb_lc_id = request.GET.get('btb_lc_id')
    lc_obj = back_to_back_models.LCOpenedRequests.objects.filter(btb_lc=btb_lc_id).values_list('old_request', flat=True)

    try:
        user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user, module__name='f_nd_b')
        user_type = getattr(user_obj, 'user_type', None)
    except f_nd_b_user_models.AccountAllUsers.DoesNotExist:
        user_obj = None
        user_type = None

    if user_type == "dept_admin":
        pi_obj = files_models.BacklogPI.objects.filter(id__in=list(lc_obj))
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
        pi_obj = files_models.BacklogPI.objects.filter(~Q(is_uploaded = True),id__in=list(lc_obj),budget__team__id__in=list(teams))
    else:
        pi_obj = files_models.BacklogPI.objects.filter(id__in=list(lc_obj))


    return render(request, 'merchant_app/btb_payment/load_pi_from_btb_lc.html', {"pi_obj": pi_obj})