from django.db import models
from registration_app.models import user_models
from . import destination_port_and_country_models

supplier_type = (
    ('', '--SELECT--'),
    ('fabrics', 'Fabrics'),
    ('accessories', 'Accessories'),
    ('wash', 'Wash'),
    ('all', 'ALL')
)


supplier_origin_choices = (
    ('', '--SELECT--'),
    ('foreign', 'Foreign'),
    ('local','Local'),
    ('aepz', "AEPZ"),
    ('depz', "DEPZ"),
    ('cepz','CEPZ')
)



class ActiveSuppliersManager(models.Manager):
    def get_queryset(self):
        # Override the default queryset to filter by is_active=True
        return super().get_queryset().filter(is_active=True)

class Suppliers(models.Model):
    supplier_name = models.TextField()
    supplier_address = models.TextField()
    created_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='supplier_created_by_user', blank=True, null=True)
    contact_person =  models.TextField(null=True, blank=True)
    email = models.TextField(null=True, blank=True)
    contact_number = models.CharField(max_length=100)
    supplier_type = models.CharField(max_length=100,choices=supplier_type,null=True)

    supplier_origin = models.CharField(max_length=100, choices=supplier_origin_choices, default='local')
    supplier_country = models.ForeignKey(destination_port_and_country_models.DestinationCountry, on_delete=models.PROTECT,  null=True, default=None)

    is_active = models.BooleanField(default=True,blank=True)
    objects =  ActiveSuppliersManager()
    all_objects = models.Manager() 


    
    def __str__(self):
        return str(self.supplier_name)
    
    # def deactivate(self):
    #     self.is_active = False
    #     self.save()

    # def activate(self):
    #     self.is_active = True
    #     self.save()