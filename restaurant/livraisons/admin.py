"""
livraisons/admin.py — Administration des livraisons et véhicules
"""
from django.contrib import admin
from .models import Vehicule, Deplacement, Livraison


@admin.register(Vehicule)
class VehiculeAdmin(admin.ModelAdmin):
    list_display = ['immatriculation', 'type_vehicule', 'disponible']
    list_filter = ['type_vehicule', 'disponible']
    list_editable = ['disponible']


@admin.register(Deplacement)
class DeplacementAdmin(admin.ModelAdmin):
    list_display = ['chauffeur', 'vehicule', 'destination', 'date_depart', 'statut']
    list_filter = ['statut']
    date_hierarchy = 'date_depart'
    search_fields = ['destination', 'chauffeur__username']


@admin.register(Livraison)
class LivraisonAdmin(admin.ModelAdmin):
    list_display = ['commande', 'statut', 'adresse', 'date_livraison_prevue', 'date_livraison_effective']
    list_filter = ['statut']
    search_fields = ['commande__numero', 'adresse']
