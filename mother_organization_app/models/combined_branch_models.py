from django.db import models
from mother_organization_app.models import branch_models

class CombinedBranches(models.Model):
    parent_branch = models.ForeignKey(branch_models.Branches, on_delete=models.PROTECT, related_name='parent_branch_combined_branch')
    combined_brach = models.ForeignKey(branch_models.Branches, on_delete=models.PROTECT, related_name='combined_branch',blank=True,null=True)
    priority = models.IntegerField(default=1)
    is_factory=models.BooleanField(default=False)
    def __str__(self):
        return f"{self.combined_brach.name_en}"
    