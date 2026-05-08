"""
accounts/admin.py — Enregistrement des modèles dans l'interface d'administration
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin personnalisé pour le modèle CustomUser."""
    list_display = ['username', 'get_full_name', 'email', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering = ['last_name', 'first_name']

    fieldsets = UserAdmin.fieldsets + (
        (_('Informations Restaurant'), {
            'fields': ('role', 'telephone', 'photo', 'date_embauche'),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (_('Informations Restaurant'), {
            'fields': ('role', 'first_name', 'last_name', 'email', 'telephone'),
        }),
    )
