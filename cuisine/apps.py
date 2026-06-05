"""
cuisine/apps.py
"""
from django.apps import AppConfig


class CuisineConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cuisine'
    verbose_name = 'Gestion Cuisine'
