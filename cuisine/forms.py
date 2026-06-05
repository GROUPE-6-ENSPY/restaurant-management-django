"""
cuisine/forms.py — Formulaires pour la gestion des tâches cuisine
"""
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field
from .models import TacheCuisine
from accounts.models import CustomUser, Role


class TacheCuisineForm(forms.ModelForm):
    """Formulaire de création/modification d'une tâche — réservé au chef cuisinier."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Restreindre les cuisiniers aux actifs avec le rôle cuisinier
        self.fields['cuisinier'].queryset = CustomUser.objects.filter(
            role=Role.CUISINIER, is_active=True
        )
        self.fields['cuisinier'].label = 'Cuisinier assigné'
        self.fields['date_echeance'].widget = forms.DateTimeInput(
            attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'
        )
        if self.instance.pk and self.instance.date_echeance:
            self.initial['date_echeance'] = self.instance.date_echeance.strftime('%Y-%m-%dT%H:%M')

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            'titre',
            'description',
            Row(
                Column('priorite', css_class='col-md-4'),
                Column('cuisinier', css_class='col-md-4'),
                Column('date_echeance', css_class='col-md-4'),
            ),
            'commande_liee',
            'notes_chef',
            Submit('submit', 'Enregistrer la tâche', css_class='btn btn-primary'),
        )

    class Meta:
        model = TacheCuisine
        fields = ['titre', 'description', 'priorite', 'cuisinier', 'date_echeance',
                  'commande_liee', 'notes_chef']


class StatutTacheForm(forms.ModelForm):
    """Formulaire de changement de statut — utilisé par le cuisinier."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            'statut',
            'notes_cuisinier',
            Submit('submit', 'Mettre à jour', css_class='btn btn-success'),
        )

    class Meta:
        model = TacheCuisine
        fields = ['statut', 'notes_cuisinier']
