"""
commandes/forms.py — Formulaires pour la gestion des commandes, réservations et factures
"""
from django import forms
from django.forms import inlineformset_factory
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column
from .models import Commande, LigneCommande, Facture, Reservation, Table


class CommandeForm(forms.ModelForm):
    class Meta:
        model = Commande
        fields = ['type_commande', 'table', 'nom_client', 'adresse_livraison', 'notes']
        widgets = {
            'adresse_livraison': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Seules les tables libres sont proposées
        self.fields['table'].queryset = Table.objects.filter(est_occupee=False)
        self.fields['table'].required = False
        self.helper = FormHelper()
        self.helper.form_tag = False    # Le tag <form> est géré dans le template
        self.helper.disable_csrf = True  # CSRF géré dans le template
        self.helper.layout = Layout(
            Row(Column('type_commande', css_class='col-md-6'), Column('table', css_class='col-md-6')),
            'nom_client', 'adresse_livraison', 'notes',
        )


class LigneCommandeForm(forms.ModelForm):
    class Meta:
        model = LigneCommande
        fields = ['plat', 'quantite', 'notes']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from produits.models import Plat
        self.fields['plat'].queryset = Plat.objects.filter(disponible=True).select_related('categorie')


LigneCommandeFormSet = inlineformset_factory(
    Commande, LigneCommande,
    form=LigneCommandeForm,
    fields=['plat', 'quantite', 'notes'],
    extra=2, can_delete=True, min_num=1, validate_min=True
)


class StatutCommandeForm(forms.ModelForm):
    """Formulaire simplifié pour changer le statut d'une commande."""
    class Meta:
        model = Commande
        fields = ['statut']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Mettre à jour', css_class='btn btn-warning'))


class FactureForm(forms.ModelForm):
    class Meta:
        model = Facture
        fields = ['mode_paiement', 'notes']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            'mode_paiement', 'notes',
            Submit('submit', 'Valider le paiement', css_class='btn btn-success'),
        )


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ['nom_client', 'telephone_client', 'table', 'date_reservation', 'nb_personnes', 'notes']
        widgets = {
            'date_reservation': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(Column('nom_client', css_class='col-md-8'), Column('telephone_client', css_class='col-md-4')),
            Row(Column('table', css_class='col-md-6'), Column('date_reservation', css_class='col-md-6')),
            Row(Column('nb_personnes', css_class='col-md-4')),
            'notes',
            Submit('submit', 'Réserver', css_class='btn btn-primary'),
        )
