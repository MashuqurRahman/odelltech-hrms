from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from hr_app.models import employee_models
from .registered_department_models import UserHistory, MerchantDepartments
from merchant_app.models import merchant_team_models,buyer_info_models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
# from merchant_app.models.procurement_models import CompanyAddress
import re
from . import choices
sample_recevied_status =(
    ('', '--SELECT--'),
    ('not_recevied','Not Recevied'),
    ('received','Received')
)

sample_approval_status = (
    ('on_progress', 'On Progress'),
    ('Pending', 'Pending'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
)

costings_approval_status = (
    ('on_progress', 'On Progress'),
    ('Pending', 'Pending'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
)

is_cost_submit_status_choices = (
    ('', '--SELECT--'),
    ('Not Submit', 'Not Submitted'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
    ('Pending', 'Pending'),
)


def no_special_characters_validator(value):
    special_characters_pattern = re.compile(r'[!@#$%^&*(),.?":{}|<>]')
    if special_characters_pattern.search(value):
        raise ValidationError('Special Characters Are Not Allowed.')




class Styles(UserHistory):
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='style_user', on_delete=models.PROTECT,)
    style_number = models.CharField(max_length=150)
    mode_of_price=models.CharField(max_length=150,choices=choices.mode_of_price)
    mode_of_order = models.CharField(max_length=150,choices=choices.budget_mode_of_order_choices,default='fob')
    style_description = models.CharField(max_length=150)
    season = models.CharField(max_length=150,blank=True, null=True,validators=[no_special_characters_validator])
    brand = models.CharField(max_length=150, blank=True, null=True)
    buyer_old_char = models.CharField(max_length=150, blank=True, null=True)
    buyer = models.ForeignKey(buyer_info_models.Buyers, related_name='style_buyer', on_delete=models.SET_NULL, blank=True, null=True)
    ex_factory = models.DateField(blank=True, null=True)
    inquiry_recevie_date = models.DateField(blank=True, null=True)
    buyer_target_price = models.FloatField(blank=True, null=True,validators = [MinValueValidator(0)])
    revised_date = models.DateField(blank=True, null=True)
    factory = models.ForeignKey('FinanceCompanies', related_name='financecompanies_factory', on_delete=models.PROTECT,blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    agent_old_char = models.CharField(max_length=150, blank=True, null=True)
    agent = models.ForeignKey(buyer_info_models.BuyerAgents, related_name='style_agent', on_delete=models.SET_NULL, blank=True, null=True)
    consumption = models.FileField(blank=True, null=True, upload_to ='merchandising/consumption/')
    minimarker = models.FileField(blank=True, null=True, upload_to ='merchandising/minimarker/')
    techpack = models.FileField(blank=True, null=True, upload_to ='merchandising/techpack/')
    is_user_lock = models.BooleanField(default=False)
    original_sample_recevied_status = models.CharField(max_length=100,choices = sample_recevied_status, blank=True, null=True)
    sample_approval_status = models.CharField(choices = sample_approval_status, max_length=100, blank=True, null=True)
    sample_submit_status = models.BooleanField(blank=True, null=True)
    costing_submit_status = models.BooleanField(blank=True, null=True)
    costing_approval_status = models.CharField(choices= costings_approval_status, default='pending', max_length=100, blank=True, null=True)
    budget_approval_status = models.CharField(choices= costings_approval_status, default='on_progress', max_length=100, blank=True, null=True)
    costing_rejection_comment = models.TextField(blank=True, null=True)
    is_lock = models.BooleanField(blank=True, null=True)
    is_material_submit = models.BooleanField(default=False)
    is_cost_submit_status = models.CharField(default="Not Submit", choices=  is_cost_submit_status_choices, max_length=20)
    team = models.ForeignKey(merchant_team_models.MerchantTeams, related_name='style_team', on_delete=models.PROTECT, blank=True, null=True)
    employee = models.ForeignKey(employee_models.Employees, related_name='style_employee', on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='style_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='style_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='style_branch',blank=True, null=True, on_delete=models.PROTECT)
    department=models.ForeignKey(MerchantDepartments,related_name='style_department',blank=True, null=True,on_delete=models.PROTECT)
    year = models.IntegerField(default=None, validators=[MinValueValidator(0)])
    production_factory = models.ForeignKey('CompanyAddress',on_delete=models.PROTECT, blank=True, null=True)
    approx_quantity = models.IntegerField(default=None, validators = [MinValueValidator(0)], blank=True, null=True)
    moq=models.IntegerField(default=None, validators = [MinValueValidator(0)], blank=True, null=True)
    spec_sheet = models.FileField(blank=True, null=True, upload_to ='merchandising/spec_sheet/')
    folding_method = models.CharField(max_length=200, blank=True, null=True)
    destination = models.CharField(max_length=150,blank=True,null=True)
    sub_contract_factroy = models.CharField(max_length=150, blank=True, null=True)
    sketch = models.FileField(blank=True, null=True, upload_to ='merchandising/sketch/')
    copy_date = models.DateField(blank=True, null=True)
    
    class Meta:
        unique_together = ('style_number','year','season')
        ordering = ['-id']

    def __str__(self):
        return str(self.style_number)

    def save(self, *args, **kwargs):
        self.year=self.inquiry_recevie_date.year
        if self.pk:  # Check if it's an update (existing record)
            print('self.techpack',self.techpack)
        super(Styles, self).save(*args, **kwargs)
    def clean(self):
        super().clean()
        if self.inquiry_recevie_date is not None and self.ex_factory is not None:
            if self.inquiry_recevie_date >= self.ex_factory:
                raise ValidationError({'ex_factory': 'Exfactory Date Must be Greater Than Inquiry Date'})
        if self.approx_quantity:
            if self.moq:
                 raise ValidationError({'moq': 'The Approximate Quantity and Minimum Order Quantity (MOQ) are mutually exclusive and cannot coexist with dual values'})
            
    @property
    def buyer_display(self):
        if self.buyer_old_char:
            return {
                'buyer': self.buyer_old_char,
                'buyer_old':True
            }
        else:
            return {
                'buyer': self.buyer,
                'buyer_old':False
            }

        
            
    
    
