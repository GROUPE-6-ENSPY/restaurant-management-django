"""
accounts/forms.py — Formulaires d'authentification et de gestion des utilisateurs
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm, UserChangeForm
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field
from .models import CustomUser, Role


class LoginForm(AuthenticationForm):
    """Formulaire de connexion personnalisé."""
    username = forms.CharField(
        label='Adresse email ou nom d\'utilisateur',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Votre identifiant',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe',
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Field('username'),
            Field('password'),
            Submit('submit', 'Se connecter', css_class='btn btn-primary w-100 mt-3'),
        )


class UtilisateurCreationForm(UserCreationForm):
    """Formulaire de création d'un utilisateur."""
    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email', 'role', 'telephone',
                  'date_embauche', 'photo', 'password1', 'password2']
        widgets = {
            'date_embauche': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('first_name', css_class='col-md-6'),
                Column('last_name', css_class='col-md-6'),
            ),
            Row(
                Column('username', css_class='col-md-6'),
                Column('email', css_class='col-md-6'),
            ),
            Row(
                Column('role', css_class='col-md-6'),
                Column('telephone', css_class='col-md-6'),
            ),
            Row(
                Column('date_embauche', css_class='col-md-6'),
                Column('photo', css_class='col-md-6'),
            ),
            Row(
                Column('password1', css_class='col-md-6'),
                Column('password2', css_class='col-md-6'),
            ),
            Submit('submit', 'Créer l\'utilisateur', css_class='btn btn-primary'),
        )


class UtilisateurModificationForm(UserChangeForm):
    """Formulaire de modification d'un utilisateur (admin)."""
    password = None  # Masquer le champ mot de passe

    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email', 'role', 'telephone',
                  'date_embauche', 'photo', 'is_active']
        widgets = {
            'date_embauche': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('first_name', css_class='col-md-6'),
                Column('last_name', css_class='col-md-6'),
            ),
            Row(
                Column('username', css_class='col-md-6'),
                Column('email', css_class='col-md-6'),
            ),
            Row(
                Column('role', css_class='col-md-6'),
                Column('telephone', css_class='col-md-6'),
            ),
            Row(
                Column('date_embauche', css_class='col-md-6'),
                Column('is_active', css_class='col-md-6'),
            ),
            'photo',
            Submit('submit', 'Enregistrer', css_class='btn btn-success'),
        )


class ProfilForm(forms.ModelForm):
    """Formulaire de modification du profil personnel (utilisateur connecté)."""
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'telephone', 'photo']
        widgets = {
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'email': 'Adresse email',
            'telephone': 'Téléphone',
            'photo': 'Photo de profil',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('first_name', css_class='col-md-6'),
                Column('last_name', css_class='col-md-6'),
            ),
            Row(
                Column('email', css_class='col-md-6'),
                Column('telephone', css_class='col-md-6'),
            ),
            'photo',
            Submit('submit', 'Mettre à jour mon profil', css_class='btn btn-primary'),
        )


class EmployeeCreationForm(UserCreationForm):
    """Formulaire de création d'employé par le directeur."""
    ROLES_EMPLOYES = [
        (Role.CHEF_CUISINIER, 'Chef Cuisinier'),
        (Role.CUISINIER, 'Cuisinier'),
        (Role.SERVEUR, 'Serveur'),
        (Role.GESTIONNAIRE_STOCK, 'Gestionnaire de Stock'),
        (Role.LIVREUR, 'Livreur'),
        (Role.CAISSIER, 'Caissier'),
    ]

    role = forms.ChoiceField(
        choices=ROLES_EMPLOYES,
        label='Poste / Rôle',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username', 'role', 'telephone', 'password1', 'password2']
        labels = {
            'first_name': 'Prénom',
            'last_name': 'Nom de famille',
            'username': "Nom d'utilisateur (login)",
            'telephone': 'Téléphone (optionnel)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['telephone'].required = False
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('first_name', css_class='col-md-6'),
                Column('last_name', css_class='col-md-6'),
            ),
            Row(
                Column('username', css_class='col-md-6'),
                Column('role', css_class='col-md-6'),
            ),
            'telephone',
            Row(
                Column('password1', css_class='col-md-6'),
                Column('password2', css_class='col-md-6'),
            ),
            Submit('submit', 'Créer le compte employé', css_class='btn btn-success btn-lg mt-2'),
        )
