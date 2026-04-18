from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from merchant_app.models import merchant_team_models, terms_condition_models
from merchant_app.forms import merchant_team_forms
from django.contrib import messages
from datetime import date
from django.http import HttpResponseRedirect
from django.urls import reverse
from ..forms import terms_conditions_forms


@login_required
def payment_terms_create_views(request):
    form = terms_conditions_forms.PaymentTermsCreateForm()
    if request.method=="POST":
        form= terms_conditions_forms.PaymentTermsCreateForm(request.POST)
        if form.is_valid():
            terms = form.save(commit=False)
            terms.created_by= request.user
            terms.save()
            messages.success(request, "Term Added successfully !!")

            return redirect('payment_terms_index')
    context={
        'form': form
    }
    return render(request,'merchant_app/terms_conditions/payment_terms/create.html', context)




    
@login_required
def payment_terms_index_views(request):
    terms = terms_condition_models.PaymentTerms.objects.all().order_by('-id')
    context = {
        'terms':terms,
    }

    return render(request, 'merchant_app/terms_conditions/payment_terms/index.html', context)

@login_required
def payment_terms_delete(request,id):
    terms = terms_condition_models.PaymentTerms.objects.get(id=id)
    try:
        terms.delete()
        messages.success(request, "Term deleted successfully !!")

    except Exception as e:
        messages.error(request, "Term is not deleted. Error {}".format(e))


    return redirect('payment_terms_index')



  