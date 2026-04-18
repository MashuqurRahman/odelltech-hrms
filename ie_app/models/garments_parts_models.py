from django.db import models

class GarmentsParts(models.Model):
    garments_parts = models.CharField(max_length=180, unique=True)

    def __str__(self):
        return self.garments_parts