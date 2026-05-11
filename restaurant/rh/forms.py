"""
rh/forms.py — Formulaires pour la gestion RH
"""
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column
from .models import Employe, Poste, Affectation


class EmployeForm(forms.ModelForm):
    class Meta:
        model = Employe
        fields = ['utilisateur', 'poste', 'sexe', 'date_naissance', 'date_embauche',
                  'type_contrat', 'salaire', 'telephone', 'adresse', 'numero_cni', 'actif', 'superviseur']
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
            'date_embauche': forms.DateInput(attrs={'type': 'date'}),
            'adresse': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(Column('utilisateur', css_class='col-md-8'), Column('sexe', css_class='col-md-4')),
            Row(Column('date_naissance', css_class='col-md-6'), Column('date_embauche', css_class='col-md-6')),
            Row(Column('poste', css_class='col-md-6'), Column('superviseur', css_class='col-md-6')),
            Row(Column('type_contrat', css_class='col-md-6'), Column('salaire', css_class='col-md-6')),
            Row(Column('telephone', css_class='col-md-6'), Column('numero_cni', css_class='col-md-6')),
            'adresse', 'actif',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary'),
        )


class PosteForm(forms.ModelForm):
    class Meta:
        model = Poste
        fields = ['titre', 'description', 'salaire_base', 'actif']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Enregistrer', css_class='btn btn-primary'))
