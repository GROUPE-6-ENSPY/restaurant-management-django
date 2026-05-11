"""
stocks/forms.py — Formulaires pour la gestion des stocks
"""
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column
from .models import Stock, VariationStock, Fournisseur, Approvisionnement


class MouvementStockForm(forms.Form):
    """Formulaire pour enregistrer un mouvement de stock (entrée ou sortie)."""
    TYPES = [
        ('entree', 'Entrée en stock'),
        ('sortie', 'Sortie de stock'),
    ]
    type_mouvement = forms.ChoiceField(choices=TYPES, label='Type de mouvement')
    quantite = forms.DecimalField(max_digits=12, decimal_places=3, min_value=0.001, label='Quantité')
    motif = forms.CharField(max_length=255, label='Motif', required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(Column('type_mouvement', css_class='col-md-6'), Column('quantite', css_class='col-md-6')),
            'motif',
            Submit('submit', 'Enregistrer le mouvement', css_class='btn btn-primary'),
        )


class FournisseurForm(forms.ModelForm):
    class Meta:
        model = Fournisseur
        fields = ['nom', 'contact', 'telephone', 'email', 'adresse', 'actif']
        widgets = {
            'adresse': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(Column('nom', css_class='col-md-8'), Column('actif', css_class='col-md-4')),
            Row(Column('telephone', css_class='col-md-6'), Column('email', css_class='col-md-6')),
            'contact', 'adresse',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary'),
        )


class ApprovisionnementForm(forms.ModelForm):
    class Meta:
        model = Approvisionnement
        fields = ['fournisseur', 'ingredient', 'quantite', 'prix_total', 'date_commande', 'notes']
        widgets = {
            'date_commande': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(Column('fournisseur', css_class='col-md-6'), Column('ingredient', css_class='col-md-6')),
            Row(Column('quantite', css_class='col-md-4'), Column('prix_total', css_class='col-md-4'),
                Column('date_commande', css_class='col-md-4')),
            'notes',
            Submit('submit', 'Commander', css_class='btn btn-primary'),
        )
