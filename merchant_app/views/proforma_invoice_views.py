from ..forms import procurement_forms, proforma_invoice_forms
from django.shortcuts import render,redirect, get_object_or_404
from merchant_app.models import procurement_models,fabric_models,merchant_team_models,accessory_models,wash_models, supplier_models,lot_number_models,size_scale_models,proforma_invoice_models,finance_companies_models,merchant_team_user_models,style_models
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
from mother_organization_app.models import branch_models

def proforma_create_view(request):
    # if request.user.is_superuser:
        proforma_invoice_form = proforma_invoice_forms.SuperuserProformaInvoiceCreateForm()
        proforma_lot_form = proforma_invoice_forms.SuperuserProformaLotCreateForm()
        TramsConditions_formset=proforma_invoice_forms.TramsConditionsCreateFormset()
        if request.user.is_superuser == True:
            proforma_lot_form.fields['lot_number'].queryset =lot_number_models.LotNumbers.objects.all()
        elif request.user.marchant_user_type == 'merchant_mother_admin':
            proforma_lot_form.fields['lot_number'].queryset =lot_number_models.LotNumbers.BuyerProformaPOs.objects.filter(purchase_number__mother_organization__id = request.user.mother_organization.id)
        elif request.user.marchant_user_type == 'merchant_sister_admin':
            proforma_lot_form.fields['lot_number'].queryset =lot_number_models.LotNumbers.objects.filter(purchase_number__mother_organization__id = request.user.mother_organization.id,purchase_number__sister_organization_id__id=request.user.sister_organization.id,)
        elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
            teams=merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team',flat=True)
            proforma_lot_form.fields['lot_number'].queryset =lot_number_models.LotNumbers.objects.filter(purchase_number__style__team__id__in=list(teams))
        if request.method == 'POST':
            proforma_invoice_form = proforma_invoice_forms.SuperuserProformaInvoiceCreateForm(request.POST)
            print('proforma_invoice_form',proforma_invoice_form.errors)
            proforma_lot_form = proforma_invoice_forms.SuperuserProformaLotCreateForm(request.POST)
            print('proforma_lot_form',proforma_lot_form.errors)
            TramsConditions_formset=proforma_invoice_forms.TramsConditionsCreateFormset(request.POST)

            if proforma_invoice_form.is_valid() and proforma_lot_form.is_valid() and TramsConditions_formset.is_valid() :
                lot_number=list(request.POST.getlist('lot_number'))
                print('lot_number',lot_number)
                lot_list=[]
                for lot in lot_number:
                    # try:
                    lot_obj=size_scale_models.SizeScales.objects.filter(lot_number__id=lot)
                    # except:
                    #     pass
                    if lot_obj:
                        print('lot',lot_obj)
                        lot_list.append(lot_obj) 
                if lot_list:
                    beneficiary_company=proforma_invoice_form.cleaned_data['beneficiary']
                    proforma_invoice_form.save(commit=False)
                    proforma_invoice_form.beneficiary=beneficiary_company
                    f=proforma_invoice_form.save()
                    proforma=proforma_invoice_models.BuyerProformaInvoices.objects.get(id=f.id)
                    for form in TramsConditions_formset:
                        tramsconditions = form.save(commit=False)
                        if tramsconditions.terms is not None:
                            tramsconditions.proforma_invoice =  proforma
                            print(tramsconditions.terms)
                            tramsconditions.save()
                        else:
                            continue
                    lot_number=list(request.POST.getlist('lot_number'))
                    print('lot_number',lot_number)
                    lot_list=[]
                    for lot in lot_number:
                        # try:
                        lot_object=lot_number_models.LotNumbers.objects.get(id=int(lot))
                        proforma_invoice_models.BuyerProformaPOs.objects.create(proforma_invoice=proforma,lot_number=lot_object,po_number=lot_object.purchase_number)
                        lot_obj=size_scale_models.SizeScales.objects.filter(lot_number__id=lot_object.id)
                        # except:
                        #     pass
                        if lot_obj:
                            print('lot',lot_obj)
                            lot_list.append(lot_obj) 
                    finance_companies=finance_companies_models.FinanceCompanies.objects.get(id=beneficiary_company.id)
                    trams_obj=proforma_invoice_models.BuyerProformaTermsConditions.objects.filter(proforma_invoice__id=f.id)
                
                    context = {
                            'invoice_form':proforma_invoice_form,
                            'lot_form': proforma_lot_form,
                            'lot_list':lot_list,
                            'TramsConditions_formset':TramsConditions_formset,
                            'proforma':proforma,
                            'finance_companies':finance_companies,
                            'trams_obj':trams_obj,
                            'beneficiary_company':beneficiary_company,
                        }
                    return render(request, 'merchant_app/proforma_invoice/create.html', context)
                else:
                    messages.warning(request, 'Warning: Entry Size Wise Quantity for This Lot')
                    return redirect('proforma_index')
                    
        context = {
            'invoice_form':proforma_invoice_form,
            'lot_form': proforma_lot_form,
            'TramsConditions_formset':TramsConditions_formset,
        }

        return render(request, 'merchant_app/proforma_invoice/create.html', context)
 


def proforma_index_view(request):
    
    proforma_invoice=proforma_invoice_models.BuyerProformaPOs.objects.all()
    context={
        'proforma_invoice':proforma_invoice,
    }
    return render(request, 'merchant_app/proforma_invoice/index.html', context)



def proforma_print_report_view(request,id):
    proforma=proforma_invoice_models.BuyerProformaInvoices.objects.get(id=id)
    proforma_invoice=proforma_invoice_models.BuyerProformaPOs.objects.filter(proforma_invoice__id=proforma.id)
    lot_list=[]
    for lot in proforma_invoice:
        lot_obj=size_scale_models.SizeScales.objects.filter(lot_number__id=lot.lot_number.id)
        if lot_obj:
            print('lot',lot_obj)
            lot_list.append(lot_obj) 
    trams_obj=proforma_invoice_models.BuyerProformaTermsConditions.objects.filter(proforma_invoice__id=proforma.id)
    context={
        'proforma_invoice':proforma_invoice,
        'proforma':proforma,
        'trams_obj':trams_obj,
        'lot_list':lot_list,
    }
    return render(request, 'merchant_app/proforma_invoice/report.html', context)