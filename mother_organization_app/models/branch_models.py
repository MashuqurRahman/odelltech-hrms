from django.db import models

class Branches(models.Model):
    sister_organization = models.ForeignKey('mother_organization_app.SisterOrganizations', related_name='sister_branch', on_delete=models.PROTECT)
    name_en = models.CharField(max_length=100)
    name_bn = models.CharField(max_length=100)
    division = models.ForeignKey('mother_organization_app.Divisions', on_delete=models.PROTECT, related_name='branch_division', null=True)
    district = models.ForeignKey('mother_organization_app.Districts', on_delete=models.PROTECT, related_name='branch_districs', null=True)
    thana = models.ForeignKey('mother_organization_app.Thanas', on_delete=models.CASCADE, related_name='branch_thana', null=True)
    address_details = models.CharField(max_length=200, null=True)
    mother_organization = models.ForeignKey('mother_organization_app.MotherOrganizations', related_name='sister_mother_branch_organization', on_delete=models.PROTECT)
    branch_logo= models.ImageField(upload_to ='branch_logo/',default=None,blank=True,null=True)
    branch_approver_signature= models.ImageField(upload_to ='branch_approver_signature/',default=None,blank=True,null=True)
    # corresponding_headoffice_branch=models.ForeignKey('self',on_delete=models.SET_NULL, null=True,blank=True,related_name='corresponding_headoffice_branches',verbose_name='Corresponding Head Office Branch')
    is_central_management=models.BooleanField(default=False)
    def __str__(self):
        return self.name_en



    


