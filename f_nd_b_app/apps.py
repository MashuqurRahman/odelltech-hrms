from django.apps import AppConfig


class FNdBAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'f_nd_b_app'
    def ready(self):
        import f_nd_b_app.signals 