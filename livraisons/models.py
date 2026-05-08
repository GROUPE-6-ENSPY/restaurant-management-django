"""
livraisons/models.py — Modèles pour la gestion des livraisons et de la flotte
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone


# ─────────────────────────────────────────────────────────────────────────────
# Véhicule
# ─────────────────────────────────────────────────────────────────────────────
class Vehicule(models.Model):
    """Véhicule de livraison disponible."""

    class TypeVehicule(models.TextChoices):
        MOTO = 'moto', _('Moto')
        VOITURE = 'voiture', _('Voiture')
        CAMIONNETTE = 'camionnette', _('Camionnette')
        VELO = 'velo', _('Vélo')

    immatriculation = models.CharField(max_length=20, unique=True, verbose_name=_('Immatriculation'))
    type_vehicule = models.CharField(
        max_length=20, choices=TypeVehicule.choices,
        default=TypeVehicule.MOTO, verbose_name=_('Type')
    )
    disponible = models.BooleanField(default=True, verbose_name=_('Disponible'))
    notes = models.TextField(blank=True, verbose_name=_('Notes'))

    class Meta:
        verbose_name = _('Véhicule')
        verbose_name_plural = _('Véhicules')
        ordering = ['immatriculation']

    def __str__(self):
        dispo = '✅' if self.disponible else '❌'
        return f"{self.immatriculation} ({self.get_type_vehicule_display()}) {dispo}"


# ─────────────────────────────────────────────────────────────────────────────
# Déplacement
# ─────────────────────────────────────────────────────────────────────────────
class Deplacement(models.Model):
    """Déplacement effectué par un chauffeur."""

    class Statut(models.TextChoices):
        PLANIFIE = 'planifie', _('Planifié')
        EN_COURS = 'en_cours', _('En cours')
        TERMINE = 'termine', _('Terminé')
        ANNULE = 'annule', _('Annulé')

    chauffeur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True,
        related_name='deplacements', verbose_name=_('Chauffeur')
    )
    vehicule = models.ForeignKey(
        Vehicule, on_delete=models.SET_NULL, null=True,
        related_name='deplacements', verbose_name=_('Véhicule')
    )
    destination = models.CharField(max_length=300, verbose_name=_('Destination'))
    date_depart = models.DateTimeField(default=timezone.now, verbose_name=_('Date de départ'))
    date_arrivee = models.DateTimeField(null=True, blank=True, verbose_name=_('Date d\'arrivée'))
    statut = models.CharField(
        max_length=20, choices=Statut.choices,
        default=Statut.PLANIFIE, verbose_name=_('Statut')
    )
    distance_km = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True,
        verbose_name=_('Distance (km)')
    )
    notes = models.TextField(blank=True, verbose_name=_('Notes'))

    class Meta:
        verbose_name = _('Déplacement')
        verbose_name_plural = _('Déplacements')
        ordering = ['-date_depart']

    def __str__(self):
        return f"{self.chauffeur} → {self.destination} ({self.get_statut_display()})"


# ─────────────────────────────────────────────────────────────────────────────
# Livraison
# ─────────────────────────────────────────────────────────────────────────────
class Livraison(models.Model):
    """Livraison d'une commande — liaison entre Commande et Déplacement."""

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', _('En attente')
        EN_ROUTE = 'en_route', _('En route')
        LIVREE = 'livree', _('Livrée')
        ECHOUEE = 'echouee', _('Échouée')

    commande = models.OneToOneField(
        'commandes.Commande', on_delete=models.CASCADE,
        related_name='livraison', verbose_name=_('Commande')
    )
    deplacement = models.ForeignKey(
        Deplacement, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='livraisons', verbose_name=_('Déplacement')
    )
    statut = models.CharField(
        max_length=20, choices=Statut.choices,
        default=Statut.EN_ATTENTE, verbose_name=_('Statut')
    )
    adresse = models.TextField(verbose_name=_('Adresse de livraison'))
    instructions = models.TextField(blank=True, verbose_name=_('Instructions'))
    date_livraison_prevue = models.DateTimeField(null=True, blank=True,
                                                  verbose_name=_('Livraison prévue'))
    date_livraison_effective = models.DateTimeField(null=True, blank=True,
                                                     verbose_name=_('Livraison effective'))

    class Meta:
        verbose_name = _('Livraison')
        verbose_name_plural = _('Livraisons')
        ordering = ['-commande__date_commande']

    def __str__(self):
        return f"Livraison #{self.pk} — {self.commande.numero} ({self.get_statut_display()})"
