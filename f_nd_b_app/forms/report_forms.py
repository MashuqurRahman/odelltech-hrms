from django import forms

from ..models import files_models,back_to_back_models,beneficiary_companies

from merchant_app.models import supplier_models
filter_type=(
    ('', '--SELECT--'),
    ('maturity_date', 'Maturity Date'),
    ('maturity_value', 'Maturity Value'),
    ('payment_date', 'Payment Date'),
    ('payment_value', 'Payment Value'),
    ('due_date', 'Due Date'),
    ('opening_date', 'BTB LC Date'),
)
status=(
    ('', '--SELECT--'),
    ('pending', 'Pending'),
    ('completed', 'Completed'),
)
class ConsignmentForm(forms.Form):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all())   
    type = forms.ChoiceField(choices=filter_type, required=False, label="Type") 
    supplier=forms.ModelChoiceField(
        queryset=supplier_models.Suppliers.objects.all(),
        required=False,
        label="Supplier",
        empty_label="-- All Supplier --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    order_no = forms.ModelChoiceField(
        queryset=files_models.BacklogBudgets.objects.all(),
        required=False,
        label="Order",
        empty_label="-- All Orders --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    status = forms.ChoiceField(
        choices=status,
        required=False
    )

    btb_lc=forms.ModelChoiceField(
        queryset=back_to_back_models.BTBLCs.objects.all(),
        required=False,
        label="BTB LC",
        empty_label="-- All BTB LC --",
        widget=forms.Select(attrs={'class': 'form-select'})

    )
    from_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="From Date"
    )
    to_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="To Date"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
class FilePerformanceReportForm(forms.Form):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"


class OldBudgetCostingForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogBudgetCosting
        fields = ('parent_file','order_no',)
        exclude='__all__'
        labels = {
            'order_no': "Order No",
            'parent_file': "File",
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.none()
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['order_no'].empty_label = "--SELECT--"
        if 'parent_file' in self.data:
            try:
                file_id = int(self.data.get('parent_file'))
                self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file__id=file_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
goods_type = (
    ('', '--SELECT--'),
    ('fabric', 'Fabric'),
    ('accessories', 'Accessories'),
    ('wash', 'Wash'),
    ('embroidery', 'Embroidery'),
    ('print', 'Print'),
    ('combined', 'Combined'),
)
class OldBudgetLendCostingForm(forms.ModelForm):
    type = forms.ChoiceField(choices=goods_type, required=False, label="Goods Type")
    class Meta:
        model = files_models.BacklogBudgetCosting
        fields = ('parent_file','order_no',)
        exclude='__all__'
        labels = {
            'order_no': "Order No",
            'parent_file': "File",
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.none()
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['order_no'].empty_label = "--SELECT--"




class AcceptanceFilterForm(forms.Form):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all(),required=False,)   
    type = forms.ChoiceField(choices=filter_type, required=False, label="Type") 
    supplier=forms.ModelChoiceField(
        queryset=supplier_models.Suppliers.objects.all(),
        required=False,
        label="Supplier",
        empty_label="-- All Supplier --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    order_no = forms.ModelChoiceField(
        queryset=files_models.BacklogBudgets.objects.all(),
        required=False,
        label="Order",
        empty_label="-- All Orders --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    status = forms.ChoiceField(
        choices=status,
        required=False
    )

    btb_lc=forms.ModelChoiceField(
        queryset=back_to_back_models.BTBLCs.objects.all(),
        required=False,
        label="BTB LC",
        empty_label="-- All BTB LC --",
        widget=forms.Select(attrs={'class': 'form-select'})

    )
    from_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="From Date"
    )
    to_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="To Date"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"

# class CompanyFileFilterForm(forms.Form):

#     company = forms.ModelMultipleChoiceField(
#         queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
#         required=False,
#         widget=forms.SelectMultiple(attrs={'class': 'form-control'}),
#     )

#     file = forms.ModelMultipleChoiceField(
#         queryset=files_models.Files.objects.all(),
#         required=False,
#         widget=forms.SelectMultiple(attrs={'class': 'form-control'}),
#     )
class CompanyFileFilterForm(forms.Form):
    company = forms.ModelMultipleChoiceField(
        queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-control', 'id': 'id_company'}),
    )

    file = forms.ModelMultipleChoiceField(
        queryset=files_models.Files.objects.all(),  # temporary, will override
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-control', 'id': 'id_file'}),
    )

    def __init__(self, *args, **kwargs):
        company_id = kwargs.pop('company_id', None)
        super().__init__(*args, **kwargs)

        if company_id:
            self.fields['file'].queryset = files_models.Files.objects.all()
class CompanyFileFilterForm(forms.Form):
    company = forms.ModelMultipleChoiceField(
        queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-control', 'id': 'id_company'}),
    )

    file = forms.ModelMultipleChoiceField(
        queryset=files_models.Files.objects.all(),  # temporary, will override
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-control', 'id': 'id_file'}),
    )

    def __init__(self, *args, **kwargs):
        company_id = kwargs.pop('company_id', None)
        super().__init__(*args, **kwargs)

        if company_id:
            self.fields['file'].queryset = files_models.Files.objects.all()

purpose_choices=(
    ('','--SELECT--'),
    ('salary','Salary'),

    ('special_ecc','Special ECC'),
    ('revolving_ecc','Revolving ECC'),
    ('ecc_adjustment','ECC Adjustment'),
    ('force_loan','Force Loan'),
    ('others','Others')
)
class LoanFilterForm(forms.Form):
    company = forms.ModelMultipleChoiceField(
        queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-control', 'id': 'id_company'}),
    )

    file = forms.ModelMultipleChoiceField(
        queryset=files_models.Files.objects.filter(is_active=True),  # temporary, will override
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-control', 'id': 'id_file'}),
    )
    purpose = forms.ChoiceField(
        choices=purpose_choices,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    def __init__(self, *args, **kwargs):
        company_id = kwargs.pop('company_id', None)
        super().__init__(*args, **kwargs)

        if company_id:
            self.fields['file'].queryset = files_models.Files.objects.filter(is_active=True)