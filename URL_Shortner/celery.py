import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'URL_Shortner.settings')

app = Celery('URL_Shortner')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()