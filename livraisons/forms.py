"""
livraisons/forms.py — Formulaires pour les livraisons
"""
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column
from .models import Livraison, Vehicule, Deplacement


class LivraisonForm(forms.ModelForm):
    class Meta:
        model = Livraison
        fields = ['commande', 'adresse', 'instructions', 'date_livraison_prevue']
        widgets = {
            'date_livraison_prevue': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'adresse': forms.Textarea(attrs={'rows': 2}),
            'instructions': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from commandes.models import Commande
        self.fields['commande'].queryset = Commande.objects.filter(
            type_commande='livraison', livraison__isnull=True
        )
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Créer la livraison', css_class='btn btn-primary'))


class VehiculeForm(forms.ModelForm):
    class Meta:
        model = Vehicule
        fields = ['immatriculation', 'type_vehicule', 'disponible', 'notes']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Enregistrer', css_class='btn btn-primary'))


class DeplacementForm(forms.ModelForm):
    class Meta:
        model = Deplacement
        fields = ['chauffeur', 'vehicule', 'destination', 'date_depart', 'notes', 'distance_km']
        widgets = {
            'date_depart': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['vehicule'].queryset = Vehicule.objects.filter(disponible=True)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Planifier', css_class='btn btn-primary'))
