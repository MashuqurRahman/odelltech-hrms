from django.db.models.signals import post_save
from django.dispatch import receiver
from payroll_app.models import increment_models

@receiver(post_save, sender=increment_models.Increments)
def create_increment_approval(sender, instance, created, **kwargs):
    if created:
        central_level_id=increment_models.IncreamentSisterOrganizationEnlistment.objects.filter(sister_organization=instance.sister_organization).values_list('approval_level',flat=True)
        approval_levels_central_id = increment_models.IncreamentApprovalLevel.objects.filter(is_central_user=True,is_active=True,id__in=list(central_level_id)).values_list('id',flat=True)
        approval_levels_management_id = increment_models.IncreamentApprovalLevel.objects.filter(is_management=True,is_active=True).values_list('id',flat=True)

        approval_levels_ids = increment_models.IncreamentApprovalLevel.objects.filter(branch=instance.branch,is_active=True).values_list('id',flat=True)
        all_id=set(list(approval_levels_central_id)+list(approval_levels_management_id)+list(approval_levels_ids))
        approval_levels = increment_models.IncreamentApprovalLevel.objects.filter(id__in=list(all_id))

        # Create an IncrementApprovalStatus for each approval level
        for level in approval_levels:
                
            increment_models.IncrementApprovalStatus.objects.create(
                request=instance,
                level=level,
                # approved_by=level.user,
                status='approved' if level.is_branch else 'pending',  # Set status based on condition
                approved_amount=instance.increment_amount if level.is_branch else None  # Set ap
            )
