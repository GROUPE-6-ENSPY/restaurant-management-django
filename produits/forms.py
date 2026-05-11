"""
produits/forms.py — Formulaires pour les produits, recettes et menus
"""
from django import forms
from django.forms import inlineformset_factory
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field
from .models import Plat, Recette, CompositionRecette, Menu, Ingredient, Categorie


class PlatForm(forms.ModelForm):
    class Meta:
        model = Plat
        fields = ['nom', 'description', 'prix', 'disponible', 'categorie', 'recette', 'image']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(Column('nom', css_class='col-md-8'), Column('prix', css_class='col-md-4')),
            'description',
            Row(Column('categorie', css_class='col-md-6'), Column('recette', css_class='col-md-6')),
            Row(Column('image', css_class='col-md-8'), Column('disponible', css_class='col-md-4')),
            Submit('submit', 'Enregistrer', css_class='btn btn-primary'),
        )


class RecetteForm(forms.ModelForm):
    class Meta:
        model = Recette
        fields = ['nom', 'temps_cuisson', 'instructions', 'niveau_difficulte', 'nb_portions']
        widgets = {
            'instructions': forms.Textarea(attrs={'rows': 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Enregistrer', css_class='btn btn-primary'))


class IngredientForm(forms.ModelForm):
    class Meta:
        model = Ingredient
        fields = ['nom', 'unite_mesure', 'seuil_critique', 'prix_unitaire', 'description']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(Column('nom', css_class='col-md-8'), Column('unite_mesure', css_class='col-md-4')),
            Row(Column('seuil_critique', css_class='col-md-6'), Column('prix_unitaire', css_class='col-md-6')),
            'description',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary'),
        )


class MenuForm(forms.ModelForm):
    class Meta:
        model = Menu
        fields = ['nom', 'description', 'date_debut', 'date_fin', 'actif', 'plats']
        widgets = {
            'date_debut': forms.DateInput(attrs={'type': 'date'}),
            'date_fin': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'plats': forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Enregistrer', css_class='btn btn-primary'))


# FormSet pour les ingrédients d'une recette
CompositionFormSet = inlineformset_factory(
    Recette, CompositionRecette,
    fields=['ingredient', 'quantite'],
    extra=3, can_delete=True
)
