


from django.db.models.signals import post_save
from django.dispatch import receiver
from hr_app.models import employee_models

@receiver(post_save, sender = 'hr_app.LefteeSheet')
def create_branch(sender, instance, created, **kwargs):
    
    if created:
        # print('aaaaaaaaa',number_of_days)
        if instance.employee_type=='left':
            print('sdds')
            employee_models.Employees.objects.filter(id=instance.employee.id).update(emplyment_status = 'left')
