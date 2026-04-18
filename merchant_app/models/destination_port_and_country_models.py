from django.db import models

class DestinationPort(models.Model):
    name = models.CharField(max_length=250)

    def __str__(self):
        return self.name
    
class DestinationCountry(models.Model):
    name = models.CharField(max_length=200)
    business_type = models.CharField(max_length=30, choices=(('export_country', "Export Country"),('import_country','Import Country'),('both', 'Both')),  default='export_country')

    def __str__(self):
        return self.name