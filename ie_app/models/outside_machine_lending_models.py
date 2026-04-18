from django.db import models
from django.core.exceptions import ValidationError
from ie_app.models import ie_organization_models
from . import choices
from registration_app.models import user_models
from ..models import machine_models

class OutsideMachineLendings(models.Model):
    lended_from = models.ForeignKey(ie_organization_models.ProductionUnits, on_delete=models.PROTECT, related_name='out_side_machine_land_from',blank=True,null=True)
    lended_to = models.ForeignKey(ie_organization_models.ProductionUnits, on_delete=models.PROTECT, related_name='out_side_machine_lended_to',blank=True,null=True)
    lend_to_others=models.CharField(max_length=200,blank=True,null=True)
    lend_from_others=models.CharField(max_length=200,blank=True,null=True)
    rent_per_day = models.FloatField(default=0, blank=True, null=True)
    hand_over_date = models.DateField(blank=True, null=True)
    tentative_return_date = models.DateField(blank=True, null=True)
    actual_return_date = models.DateField(blank=True, null=True)
    terms_conditions=models.TextField()
    created_by_user=models.ForeignKey(user_models.Users,on_delete=models.PROTECT,related_name='out_side_machine_careted_user',blank=True, null=True)
    updated_by_user=models.ForeignKey(user_models.Users,on_delete=models.PROTECT,related_name='out_side_machine_updated_user',blank=True, null=True)
    def save(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        if user:
            if not self.pk:  # instance is being created
                self.created_by_user = user
            self.updated_by_user = user
        super().save(*args, **kwargs)
    def __str__(self):
        return f"Lending - From: {self.lended_from or self.lend_from_others} To: {self.lended_to or self.lend_to_others}"
    
    def clean(self):
        super().clean()

        errors = {}
       
        if getattr(self, 'tentative_return_date', None) and getattr(self, 'hand_over_date', None) and self.tentative_return_date < self.hand_over_date:
            errors['tentative_return_date'] = 'Tentative date should be greater than Handover date'
           
        if getattr(self, 'actual_return_date', None) and getattr(self, 'hand_over_date', None) and self.actual_return_date < self.hand_over_date:
            errors['actual_return_date'] = 'Actual date should be greater than Handover date'
           
        
        if getattr(self, 'lended_from', None) is not None and getattr(self, 'lended_to', None) is not None and self.lended_from == self.lended_to:
            errors['lended_to'] = "Source and Destination should not be same."

        if errors:
            raise ValidationError(errors)


class Outsidemachies(models.Model):
    machine = models.ForeignKey(machine_models.Machines, on_delete=models.PROTECT, related_name='machine_outside_machine')
    outside_machine = models.ForeignKey(OutsideMachineLendings, on_delete=models.PROTECT, related_name='outside_machine_lendings_machine')
    is_returned = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.machine} - {'Returned' if self.is_returned else 'Not Returned'}"