"""
client/forms.py — Formulaires pour l'espace client
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from accounts.models import CustomUser, Role
from commandes.models import Reservation, Facture


class ClientRegistrationForm(UserCreationForm):
    """Formulaire d'inscription client."""
    first_name = forms.CharField(
        max_length=150, label='Prénom',
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': 'Votre prénom'
        })
    )
    last_name = forms.CharField(
        max_length=150, label='Nom',
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': 'Votre nom'
        })
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control', 'placeholder': 'votre@email.com'
        })
    )
    telephone = forms.CharField(
        max_length=20, label='Téléphone', required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': '+237 6XX XXX XXX'
        })
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username', 'email', 'telephone', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': "Nom d'utilisateur"
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control', 'placeholder': 'Mot de passe'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control', 'placeholder': 'Confirmer le mot de passe'
        })

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = Role.CLIENT
        if commit:
            user.save()
        return user


class ClientLoginForm(forms.Form):
    """Formulaire de connexion client."""
    username = forms.CharField(
        label="Nom d'utilisateur",
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': "Nom d'utilisateur"
        })
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 'placeholder': 'Mot de passe'
        })
    )


class ClientReservationForm(forms.Form):
    """Formulaire de réservation client simplifié."""
    date = forms.DateField(
        label='Date',
        widget=forms.DateInput(attrs={
            'type': 'date', 'class': 'form-control'
        })
    )
    heure = forms.TimeField(
        label='Heure',
        widget=forms.TimeInput(attrs={
            'type': 'time', 'class': 'form-control'
        })
    )
    nb_personnes = forms.IntegerField(
        min_value=1, max_value=20, label='Nombre de personnes',
        widget=forms.NumberInput(attrs={
            'class': 'form-control', 'placeholder': '2'
        })
    )
    notes = forms.CharField(
        required=False, label='Notes (optionnel)',
        widget=forms.Textarea(attrs={
            'class': 'form-control', 'rows': 3,
            'placeholder': 'Demandes spéciales, allergies...'
        })
    )


class ClientPaymentForm(forms.Form):
    """Formulaire de paiement client."""
    mode_paiement = forms.ChoiceField(
        choices=Facture.ModePaiement.choices,
        label='Mode de paiement',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
