"""
stocks/admin.py — Administration des stocks et approvisionnements
"""
from django.contrib import admin
from .models import Stock, VariationStock, Fournisseur, Approvisionnement


class VariationStockInline(admin.TabularInline):
    model = VariationStock
    extra = 0
    readonly_fields = ['date_mouvement']
    can_delete = False


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ['ingredient', 'quantite_actuelle', 'est_critique', 'derniere_mise_a_jour']
    list_filter = ['ingredient__unite_mesure']
    search_fields = ['ingredient__nom']
    inlines = [VariationStockInline]
    readonly_fields = ['derniere_mise_a_jour']

    def est_critique(self, obj):
        return obj.est_critique()
    est_critique.boolean = True
    est_critique.short_description = 'Alerte stock'


@admin.register(VariationStock)
class VariationStockAdmin(admin.ModelAdmin):
    list_display = ['stock', 'type_mouvement', 'quantite', 'motif', 'utilisateur', 'date_mouvement']
    list_filter = ['type_mouvement']
    date_hierarchy = 'date_mouvement'
    readonly_fields = ['date_mouvement']


@admin.register(Fournisseur)
class FournisseurAdmin(admin.ModelAdmin):
    list_display = ['nom', 'contact', 'telephone', 'email', 'actif']
    list_filter = ['actif']
    search_fields = ['nom', 'contact']


@admin.register(Approvisionnement)
class ApprovisionnementAdmin(admin.ModelAdmin):
    list_display = ['ingredient', 'fournisseur', 'quantite', 'prix_total', 'statut', 'date_commande']
    list_filter = ['statut']
    date_hierarchy = 'date_commande'
