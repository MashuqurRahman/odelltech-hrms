from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from merchant_app.models import finance_companies_models
from merchant_app.forms import unit_forms,finanace_company_forms
from datetime import date
@login_required
def finance_companies_index(request):

    if request.user.is_superuser == True:
        finance_companies = finance_companies_models.FinanceCompanies.objects.all()

        context = {
            'finance_companies' : finance_companies
        }

        return render(request, 'merchant_app/settings/finance_companies/index.html', context)
    

@login_required

def finance_companies_create(request):

    if request.user.is_superuser == True:
        form = finanace_company_forms.FinanceCompaniesForm()

        if request.method == 'POST':
            form = finanace_company_forms.FinanceCompaniesForm(request.POST)
            print('error',form.errors)
            if form.is_valid:
                form = form.save(commit=False)
                form.created_date = date.today()
                form.create_by_user = request.user
            
                form.save()
                messages.success(request, 'finance companies is created!!')
                return redirect('finanace_company_index')

        context = {
            'form' : form
        }

        return render(request, 'merchant_app/settings/finance_companies/create.html', context)
    

@login_required

def finance_companies_update(request, id):

    if request.user.is_superuser == True:
        finance_companies = finance_companies_models.FinanceCompanies.objects.get(id=id)
        form = finanace_company_forms.FinanceCompaniesForm(instance = finance_companies)

        if request.method == 'POST':
            form = finanace_company_forms.FinanceCompaniesForm(request.POST, instance = finance_companies)
            if form.is_valid:
                form.save()
                messages.success(request, 'Finanace Company is updated!!')
                return redirect('finanace_company_index')

        context = {
            'form' : form
        }
        return render(request, 'merchant_app/settings/finance_companies/update.html', context)



@login_required

def finance_companies_delete(request, id):

    if request.user.is_superuser == True:
        finance_companies = finance_companies_models.FinanceCompanies.objects.get(id=id)

        try:
            finance_companies.delete()
            messages.success(request, 'Finance Companies Unit is deleted')

        except:
            messages.warning(request, 'Finance Companies Unit can not be deleted')

        return redirect('finanace_company_index')