"""
produits/admin.py — Administration des produits, recettes et menus
"""
from django.contrib import admin
from .models import Categorie, Ingredient, Recette, CompositionRecette, Plat, Menu


class CompositionRecetteInline(admin.TabularInline):
    model = CompositionRecette
    extra = 2
    fields = ['ingredient', 'quantite']


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ['nom', 'ordre']
    ordering = ['ordre']


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'unite_mesure', 'seuil_critique', 'prix_unitaire']
    search_fields = ['nom']
    list_filter = ['unite_mesure']


@admin.register(Recette)
class RecetteAdmin(admin.ModelAdmin):
    list_display = ['nom', 'temps_cuisson', 'niveau_difficulte', 'createur']
    search_fields = ['nom']
    list_filter = ['niveau_difficulte']
    inlines = [CompositionRecetteInline]


@admin.register(Plat)
class PlatAdmin(admin.ModelAdmin):
    list_display = ['nom', 'categorie', 'prix', 'disponible']
    list_filter = ['categorie', 'disponible']
    search_fields = ['nom']
    list_editable = ['disponible', 'prix']


@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ['nom', 'date_debut', 'date_fin', 'actif']
    list_filter = ['actif']
    filter_horizontal = ['plats']
