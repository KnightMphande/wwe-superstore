"""Application configuration for the store app."""

from django.apps import AppConfig


class StoreConfig(AppConfig):
    """Configure Django's store application."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'store'
