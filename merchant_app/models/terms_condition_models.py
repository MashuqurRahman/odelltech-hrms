from django.db import models
from merchant_app.models import merchant_team_models, registered_department_models, purchase_order_models, style_models
from registration_app.models import user_models
from mother_organization_app.models import sister_organization_models, branch_models, mother_organization_models
from . import choices



class PaymentTerms(models.Model): #used in tenor and booking sheet
    payment_term_choices = (
    ('', '--SELECT--'),
    ('acceptance_date', 'Acceptance Date'),
    ('bl_date', 'BL Date'),
    ('delivery_date', 'Delivery Date'),
    ('advance','Advance'),
    ('at_sight', 'At Sight'),
    ('ftt', 'FTT')
)
    terms = models.CharField(max_length=150, choices=payment_term_choices)
    days_need = models.IntegerField(default=0)
    terms_short_name = models.CharField(max_length=100)
    created_by = models.ForeignKey(user_models.Users, on_delete=models.CASCADE, related_name='payment_terms_user')
    type = models.CharField(choices=choices.payment_terms_type, max_length=20, default='merchant')
    class Meta:
        unique_together=('terms','days_need')

    @property
    def get_payment_terms_display_name(self):
        return "{} days of {}".format(self.days_need, self.get_my_choice_display_name)
        
    @property
    def get_my_choice_display_name(self):
        choice_mapping = dict(self.payment_term_choices)
        return choice_mapping.get(self.terms, "Unknown Choice")

    def __str__(self):
        if self.terms!='advance' and self.terms != 'at_sight':
            return "{} days of {}".format(self.days_need, self.get_my_choice_display_name)
        else:
            return "{}".format(self.get_my_choice_display_name)

class QuotationTermsConditions(models.Model):
    quotation = models.ForeignKey('Quotations', on_delete=models.CASCADE, related_name='quotation_terms_conditions')
    term = models.CharField(max_length=150)
    condition = models.TextField()

    def __str__(self):
        return "Terms : {} Condition : {}".format(self.terms, self.conditions)