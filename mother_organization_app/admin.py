from django.contrib import admin

# Register your models here.
from mother_organization_app.models import branch_models 
from django.contrib.auth.admin import UserAdmin


admin.site.register(branch_models.Branches)