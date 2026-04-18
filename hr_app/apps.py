import os
import threading
import schedule
import time
from django.apps import AppConfig
from django.utils.timezone import now


class HrAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'hr_app'

    def ready(self):
        import hr_app.signals  # Keep your signals import

        
