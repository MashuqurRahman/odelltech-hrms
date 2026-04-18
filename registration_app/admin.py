from django.contrib import admin
from .models import user_models

# Register your models here.

from .models import user_models
from django.contrib.auth.admin import UserAdmin




class CustomUserModelAdmin(UserAdmin):
    # add_form = CustomUserCreationForm
    # form = CustomUserChangeForm
    model = user_models.Users
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ()}),
    )
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('marchant_user_type','special_users','account_user_type','sample_user_type','support_user_type','signature','ie_users','marchant_special_users','ie_support_user','central_management_user','image','commercial_user_type','odelltech_user',)}),
    )
    # fieldsets = UserAdmin.fieldsets + (
        
    # )
  

admin.site.register(user_models.Users,CustomUserModelAdmin)
admin.site.register(user_models.SpecialUserRoles)
