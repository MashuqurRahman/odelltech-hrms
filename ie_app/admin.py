from django.contrib import admin
from ie_app.models import garments_parts_models, line_list_models, loading_plans_models, daily_productions_models
# Register your models here.
admin.site.register(garments_parts_models.GarmentsParts)
admin.site.register(line_list_models.Line)
admin.site.register(loading_plans_models.LoadingPlans)
admin.site.register(loading_plans_models.PlannedPOs)
admin.site.register(daily_productions_models.DailyProductions)
