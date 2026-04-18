from django.db import models
class ActiveBuyerManager(models.Manager):
    def get_queryset(self):
        # Override the default queryset to filter by is_active=True
        return super().get_queryset().filter(is_active=True)

class ActiveAgentManager(models.Manager):
    def get_queryset(self):
        # Override the default queryset to filter by is_active=True
        return super().get_queryset().filter(is_active=True)

class Buyers(models.Model):
    name = models.CharField(max_length=250)
    address = models.TextField(blank=True, null=True)
    contact = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    is_active = models.BooleanField(default=False)
    all_objects = models.Manager() 
    objects = ActiveBuyerManager()
    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.name

class BuyerNotifiers(models.Model):
    buyer = models.ForeignKey(Buyers, on_delete=models.PROTECT, related_name='buyer_name')
    name = models.CharField(max_length=250)
    address = models.TextField(blank=True, null=True)
    contact = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    all_objects = models.Manager() 
    objects = ActiveBuyerManager()

    def __str__(self):
        return f"{self.name} ({self.buyer})"

class BuyerBanks(models.Model):
    buyer = models.ForeignKey(Buyers, on_delete=models.PROTECT, related_name='buyer_name_bank')
    name = models.CharField(max_length=250)
    address = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    all_objects = models.Manager() 
    objects = ActiveBuyerManager()
    def __str__(self):
        return f"{self.name}"

    

class BuyerAgents(models.Model):
    name = models.CharField(max_length=160)
    address = models.TextField(null=True,blank=True)
    contact = models.TextField(null=True,blank=True)
    is_active = models.BooleanField(default=False)
    all_objects = models.Manager() 
    objects = ActiveAgentManager()

    def __str__(self):
        return f"{self.name}"



