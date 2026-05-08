"""
commandes/admin.py — Administration des commandes, réservations et factures
"""
from django.contrib import admin
from .models import Table, Reservation, Commande, LigneCommande, Facture


class LigneCommandeInline(admin.TabularInline):
    model = LigneCommande
    extra = 1
    fields = ['plat', 'quantite', 'prix_unitaire', 'notes']
    readonly_fields = ['prix_unitaire']


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ['numero', 'capacite', 'est_occupee', 'localisation']
    list_filter = ['est_occupee']
    list_editable = ['est_occupee']


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['nom_client', 'table', 'date_reservation', 'nb_personnes', 'statut']
    list_filter = ['statut']
    search_fields = ['nom_client']
    date_hierarchy = 'date_reservation'


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = ['numero', 'type_commande', 'statut', 'serveur', 'montant_total', 'date_commande']
    list_filter = ['statut', 'type_commande']
    search_fields = ['numero', 'nom_client']
    date_hierarchy = 'date_commande'
    readonly_fields = ['numero', 'montant_total']
    inlines = [LigneCommandeInline]


@admin.register(Facture)
class FactureAdmin(admin.ModelAdmin):
    list_display = ['numero_facture', 'commande', 'montant', 'mode_paiement', 'statut', 'date_emission']
    list_filter = ['statut', 'mode_paiement']
    search_fields = ['numero_facture']
    date_hierarchy = 'date_emission'
    readonly_fields = ['numero_facture']
