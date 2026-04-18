
from django.db import models

# Create your models here.


class Divisions(models.Model):
    name = models.CharField(max_length=25, null=True,default=None)
    bn_name = models.CharField(max_length=25,null=True,default=None)
    url = models.CharField(max_length=50, null=True,default=None)

    def __str__(self):
        return str(self.name)

class Districts(models.Model):
    name = models.CharField(max_length=120,default=None)
    bn_name = models.CharField(max_length=25,default=None)
    lat = models.CharField(max_length=15,default=None)
    lon = models.CharField(max_length=150,default=None)
    url = models.CharField(max_length=50,default=None)
    division = models.ForeignKey(Divisions, on_delete=models.CASCADE, related_name='distric_division')

    def __str__(self):
        return str(self.name)

class Thanas(models.Model):
    name = models.CharField(max_length=120)
    bn_name = models.CharField(max_length=25,default=None)
    district = models.ForeignKey(Districts,on_delete=models.CASCADE, related_name='thana_district')
    url = models.CharField(max_length=50,default=None)
    def __str__(self):
        return str(self.name)

class SisterOrganizations(models.Model):
    mother_organization = models.ForeignKey('mother_organization_app.MotherOrganizations', related_name='sister_mother_organization', on_delete=models.PROTECT,null=True)
    name_en = models.CharField(max_length=100,null=True)
    name_bn = models.CharField(max_length=100,null=True)
    division = models.ForeignKey('mother_organization_app.Divisions', on_delete=models.PROTECT, related_name='sister_organization_division',default=None,null=True)
    district = models.ForeignKey('mother_organization_app.Districts', on_delete=models.PROTECT, related_name='sister_organization_districs',default=None,null=True)
    thana = models.ForeignKey('mother_organization_app.Thanas', on_delete=models.CASCADE, related_name='sister_organization_thana',default=None,null=True)
    address_details = models.CharField(max_length=200,null=True)
    website_address = models.CharField(max_length=200,null=True)
    has_branch_concern = models.BooleanField(default=False)


    def __str__(self):
        return self.name_en


