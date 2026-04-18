from django.db import models
from .registered_department_models import UserHistory
    
class FinanceCompanies(UserHistory):
    name = models.CharField(max_length=100)
    section_address = models.CharField(max_length=150, default=None,blank=True, null=True)
    division = models.ForeignKey('mother_organization_app.Divisions', on_delete=models.PROTECT, related_name='finance_company_division', null=True,blank=True,)
    district = models.ForeignKey('mother_organization_app.Districts', on_delete=models.PROTECT, related_name='finance_company_district', null=True,blank=True,)
    thana = models.ForeignKey('mother_organization_app.Thanas', on_delete=models.CASCADE, related_name='finance_company_thana', null=True,blank=True,)
    email=models.EmailField(blank=True,null=True)
    phone=models.IntegerField(blank=True,null=True)
    erc_no = models.CharField(max_length=150, blank=True, null=True, default=None)
    irc_no = models.CharField(max_length=150, blank=True, null=True, default=None)
    address = models.TextField(blank=True, null=True, default=None)
    bin_no=models.CharField(max_length=150, blank=True, null=True, default=None)
    mid_no=models.CharField(max_length=150, blank=True, null=True, default=None)
    export_reg_no=models.CharField(max_length=200, blank=True, null=True, default=None)

    def __str__(self):
        return str(self.name)