"""
rh/admin.py — Administration des ressources humaines
"""
from django.contrib import admin
from .models import Poste, Employe, Affectation


class AffectationInline(admin.TabularInline):
    model = Affectation
    extra = 0
    fields = ['poste', 'date_debut', 'date_fin']


@admin.register(Poste)
class PosteAdmin(admin.ModelAdmin):
    list_display = ['titre', 'salaire_base', 'actif']
    list_filter = ['actif']
    search_fields = ['titre']


@admin.register(Employe)
class EmployeAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'poste', 'type_contrat', 'salaire', 'actif', 'date_embauche']
    list_filter = ['actif', 'type_contrat', 'poste']
    search_fields = ['utilisateur__first_name', 'utilisateur__last_name', 'utilisateur__username']
    inlines = [AffectationInline]


@admin.register(Affectation)
class AffectationAdmin(admin.ModelAdmin):
    list_display = ['employe', 'poste', 'date_debut', 'date_fin']
    list_filter = ['poste']
    date_hierarchy = 'date_debut'
