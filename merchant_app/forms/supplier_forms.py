from django import forms
from ..models import supplier_models

class SupplierCreateForms(forms.ModelForm):
    
    class Meta:
        model = supplier_models.Suppliers
        fields = "__all__"   
        exclude = ('created_by_user',)  
        widgets = {
          'contact_person': forms.Textarea(attrs={'rows':1}),
          'email': forms.Textarea(attrs={'rows':1}),
          'supplier_address': forms.Textarea(attrs={'rows':1}),
          'supplier_name': forms.Textarea(attrs={'rows':1}),
          
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)



