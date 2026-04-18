from django.apps import AppConfig


class MotherOrganizationAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'mother_organization_app'

    def ready(self):
        import mother_organization_app.signals