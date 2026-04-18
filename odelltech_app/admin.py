from django.contrib import admin
from odelltech_app.models import development_planning_models,sprint_models
# Register your models here.
admin.site.register(development_planning_models.DevelopmentPlannings)
admin.site.register(development_planning_models.Planning)
admin.site.register(development_planning_models.Module)
admin.site.register(development_planning_models.SubModule)
admin.site.register(sprint_models.OdellTechPerdayCost)