from django import forms
from f_nd_b_app.models import advance_payment_receiving_models

class AdvancePaymentReceivingForm(forms.ModelForm):
    class Meta:
        model = advance_payment_receiving_models.AdvancePaymentReceivings
        fields = "__all__"
        labels = {
            'relevent_document': "Relevant Document"
        }
        widgets = {
            'remarks': forms.Textarea(attrs=({'rows':1, 'cols': 1}))
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['order'].empty_label = "--SELECT--"

class AdvancePaymentRevisionForm(forms.ModelForm):
    class Meta:
        model = advance_payment_receiving_models.AdvancePaymentRevisions
        fields = "__all__"
        exclude = ('adv_payment_receiving',)
        labels = {
            'adv_payment_receiving': "Payment Receiving",
            'value': '',
            'remarks': ''
        }
        widgets = {
            'remarks': forms.Textarea(attrs={
                'rows':1, 
                'cols': 1,
                'placeholder': "Write Remarks"
            }),
            'value': forms.TextInput(attrs={
                'placeholder': "Enter Revision Value",
                'class': "form-control"
            })
        }



class FDBCForm(forms.ModelForm):
    class Meta:
        model = advance_payment_receiving_models.FDBC
        fields = "__all__"
        labels = {
            'fdbc': "FDBC"
        }