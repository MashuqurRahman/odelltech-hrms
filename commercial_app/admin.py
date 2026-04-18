from django.contrib import admin

from commercial_app.models import export_models
# Register your models here.
admin.site.register(export_models.InvoiceNumber)