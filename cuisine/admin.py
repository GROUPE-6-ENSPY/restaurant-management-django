"""
cuisine/admin.py
"""
from django.contrib import admin
from .models import TacheCuisine


@admin.register(TacheCuisine)
class TacheCuisineAdmin(admin.ModelAdmin):
    list_display = ['titre', 'cuisinier', 'chef', 'priorite', 'statut', 'date_creation', 'date_echeance']
    list_filter = ['statut', 'priorite', 'cuisinier']
    search_fields = ['titre', 'description', 'cuisinier__first_name', 'cuisinier__last_name']
    ordering = ['-date_creation']
    readonly_fields = ['date_creation', 'date_completion']
