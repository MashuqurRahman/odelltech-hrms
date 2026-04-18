

from .models import sister_organization_models,branch_models
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender = 'mother_organization_app.SisterOrganizations')
def create_branch(sender, instance, created, **kwargs):
    if instance.has_branch_concern == True:
        if created:
            branch_models.Branches.objects.create(mother_organization=instance.mother_organization, sister_organization=instance, name_en = instance.name_en, name_bn=instance.name_bn)

@receiver(post_save, sender = 'mother_organization_app.MotherOrganizations')
def create_sister_organization(sender, instance, created, **kwargs):
    if instance.has_sister_concern == False:
        if created:
            sister_organization_models.SisterOrganizations.objects.create(mother_organization=instance, name_en = instance.name_en, name_bn=instance.name_bn, has_branch_concern = True)