from django import forms
from ..models import tna_models

class TnaHeadCreateForm(forms.ModelForm):
    
    class Meta:
        model = tna_models.TnaHeads
        fields = "__all__"   
        # exclude = ('created_by_user',)  

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class TnaHeadUpdateForm(forms.ModelForm):
    
    class Meta:
        model = tna_models.TnaHeads
        fields = "__all__"   
        # exclude = ('created_by_user',)  

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class TnaCalculationCreateUpdateForm(forms.ModelForm):
    
    class Meta:
        model = tna_models.TnaCalulations
        fields = "__all__"   
        # exclude = ('created_by_user',)  

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class TnaStatusCreateUpdateForm(forms.ModelForm):
    class Meta:
        model = tna_models.TNAStatus
        fields = "__all__"   
        exclude = ('lot',)  
class  TNAAccessoriesStatusCreateUpdateForm(forms.ModelForm):
    class Meta:
        model = tna_models.AccessoriesTNAStatus
        fields = '__all__'
        exclude = ('accessories','lot',)
    

class  TNAFabricsStatusCreateUpdateForm(forms.ModelForm):
    class Meta:
        model = tna_models.FabricTNAStatus
        fields = '__all__'
        exclude = ('fabric',)
    