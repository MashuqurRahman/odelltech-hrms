
from django.db import models

class RomansNumbers(models.Model):
    roman_no=models.CharField(max_length=150)
    numbers=models.IntegerField()

    def __str__(self):
        return str(self.roman_no)