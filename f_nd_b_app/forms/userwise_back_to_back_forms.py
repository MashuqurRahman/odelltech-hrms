from django import forms
from f_nd_b_app.models import back_to_back_models
from merchant_app.models import btb_opening_request_models

############ Dept admin BTBLCs #############

class DeptAdminBTBLCsCreateForm(forms.ModelForm):
    pi = forms.ModelMultipleChoiceField(queryset=btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True))
    pi_value = forms.FloatField(label="PI Value", disabled=True, required=False)
    class Meta:
        model = back_to_back_models.BTBLCs
        fields = '__all__'
        exclude = ('created_date',)
        widgets = {
            'opening_date': forms.DateInput(attrs={"type": "date"}),
            'product_delivery_date': forms.DateInput(attrs={"type": "date"})
        }
        labels = {
            'finance_file': "Finance File",
            'product_delivery_date': "Product Delivery Date",
            'opening_date': "Opening Date",
            'value': "LC Value",
            'lc_no': "LC No"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tenor'].empty_label = "--SELECT--"
        self.fields['finance_file'].empty_label = "--SELECT--"

        self.fields['pi'].label = "PI"

        self.fields['pi'].label_from_instance = self.get_custom_label

    def get_custom_label(self, obj):
        
        return('File : {} Supplier Name : {} PI Number : {}'.format(obj.file_name,obj.supplier,obj.pi.pi_no))

