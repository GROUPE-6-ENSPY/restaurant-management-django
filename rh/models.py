"""
rh/models.py — Modèles pour la gestion des Ressources Humaines
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone


# ─────────────────────────────────────────────────────────────────────────────
# Poste
# ─────────────────────────────────────────────────────────────────────────────
class Poste(models.Model):
    """Poste occupé dans le restaurant."""
    titre = models.CharField(max_length=150, unique=True, verbose_name=_('Titre du poste'))
    description = models.TextField(blank=True, verbose_name=_('Description'))
    salaire_base = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name=_('Salaire de base (FCFA)')
    )
    actif = models.BooleanField(default=True, verbose_name=_('Actif'))

    class Meta:
        verbose_name = _('Poste')
        verbose_name_plural = _('Postes')
        ordering = ['titre']

    def __str__(self):
        return self.titre


# ─────────────────────────────────────────────────────────────────────────────
# Employé
# ─────────────────────────────────────────────────────────────────────────────
class Employe(models.Model):
    """Fiche RH d'un employé du restaurant."""

    class Sexe(models.TextChoices):
        HOMME = 'H', _('Homme')
        FEMME = 'F', _('Femme')

    class Contrat(models.TextChoices):
        CDI = 'cdi', _('CDI')
        CDD = 'cdd', _('CDD')
        STAGE = 'stage', _('Stage')
        FREELANCE = 'freelance', _('Freelance')

    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='employe_profil',
        verbose_name=_('Compte utilisateur')
    )
    poste = models.ForeignKey(
        Poste, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='employes', verbose_name=_('Poste actuel')
    )
    sexe = models.CharField(max_length=1, choices=Sexe.choices, blank=True, verbose_name=_('Sexe'))
    date_naissance = models.DateField(null=True, blank=True, verbose_name=_('Date de naissance'))
    date_embauche = models.DateField(default=timezone.now, verbose_name=_('Date d\'embauche'))
    type_contrat = models.CharField(
        max_length=20, choices=Contrat.choices,
        default=Contrat.CDI, verbose_name=_('Type de contrat')
    )
    salaire = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name=_('Salaire mensuel (FCFA)')
    )
    telephone = models.CharField(max_length=20, blank=True, verbose_name=_('Téléphone'))
    adresse = models.TextField(blank=True, verbose_name=_('Adresse'))
    numero_cni = models.CharField(max_length=30, blank=True, verbose_name=_('N° CNI'))
    actif = models.BooleanField(default=True, verbose_name=_('Actif'))
    superviseur = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='subordonnes', verbose_name=_('Superviseur')
    )

    class Meta:
        verbose_name = _('Employé')
        verbose_name_plural = _('Employés')
        ordering = ['utilisateur__last_name', 'utilisateur__first_name']

    def __str__(self):
        return f"{self.utilisateur.get_full_name()} — {self.poste or 'Sans poste'}"

    def anciennete_annees(self):
        """Nombre d'années d'ancienneté."""
        delta = timezone.now().date() - self.date_embauche
        return delta.days // 365


# ─────────────────────────────────────────────────────────────────────────────
# Affectation (historique des postes)
# ─────────────────────────────────────────────────────────────────────────────
class Affectation(models.Model):
    """Historique des affectations d'un employé à des postes."""
    employe = models.ForeignKey(
        Employe, on_delete=models.CASCADE,
        related_name='affectations', verbose_name=_('Employé')
    )
    poste = models.ForeignKey(
        Poste, on_delete=models.PROTECT,
        related_name='affectations', verbose_name=_('Poste')
    )
    date_debut = models.DateField(verbose_name=_('Date de début'))
    date_fin = models.DateField(null=True, blank=True, verbose_name=_('Date de fin'))
    notes = models.TextField(blank=True, verbose_name=_('Notes'))

    class Meta:
        verbose_name = _('Affectation')
        verbose_name_plural = _('Affectations')
        ordering = ['-date_debut']

    def __str__(self):
        fin = self.date_fin or 'En cours'
        return f"{self.employe} → {self.poste} ({self.date_debut} → {fin})"
