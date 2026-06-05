"""
cuisine/models.py — Gestion des tâches entre chef cuisinier et cuisiniers
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone


class TacheCuisine(models.Model):
    """
    Tâche assignée par le chef cuisinier à un cuisinier.
    Le chef crée et assigne. Le cuisinier met à jour le statut.
    """

    class Priorite(models.TextChoices):
        BASSE = 'basse', _('Basse')
        NORMALE = 'normale', _('Normale')
        HAUTE = 'haute', _('Haute')
        URGENTE = 'urgente', _('Urgente')

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', _('En attente')
        EN_COURS = 'en_cours', _('En cours')
        TERMINE = 'termine', _('Terminé')
        ANNULE = 'annule', _('Annulé')

    titre = models.CharField(max_length=200, verbose_name=_('Titre'))
    description = models.TextField(blank=True, verbose_name=_('Description'))
    priorite = models.CharField(
        max_length=10, choices=Priorite.choices,
        default=Priorite.NORMALE, verbose_name=_('Priorité')
    )
    statut = models.CharField(
        max_length=15, choices=Statut.choices,
        default=Statut.EN_ATTENTE, verbose_name=_('Statut')
    )
    cuisinier = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True,
        related_name='taches_assignees',
        verbose_name=_('Cuisinier assigné'),
        limit_choices_to={'role': 'cuisinier', 'is_active': True},
    )
    chef = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True,
        related_name='taches_creees',
        verbose_name=_('Chef assigneur'),
    )
    date_creation = models.DateTimeField(default=timezone.now, verbose_name=_('Date de création'))
    date_echeance = models.DateTimeField(null=True, blank=True, verbose_name=_('Échéance'))
    date_completion = models.DateTimeField(null=True, blank=True, verbose_name=_('Date de complétion'))
    commande_liee = models.ForeignKey(
        'commandes.Commande', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='taches_cuisine',
        verbose_name=_('Commande liée'),
    )
    notes_chef = models.TextField(blank=True, verbose_name=_('Notes du chef'))
    notes_cuisinier = models.TextField(blank=True, verbose_name=_('Notes du cuisinier'))

    class Meta:
        verbose_name = _('Tâche cuisine')
        verbose_name_plural = _('Tâches cuisine')
        ordering = ['-date_creation']

    def __str__(self):
        cuisinier_nom = self.cuisinier.get_full_name() if self.cuisinier else 'Non assigné'
        return f"[{self.get_priorite_display().upper()}] {self.titre} → {cuisinier_nom}"

    def marquer_en_cours(self):
        self.statut = self.Statut.EN_COURS
        self.save(update_fields=['statut'])

    def marquer_termine(self):
        self.statut = self.Statut.TERMINE
        self.date_completion = timezone.now()
        self.save(update_fields=['statut', 'date_completion'])

    @property
    def priorite_couleur(self):
        return {
            'basse': 'secondary',
            'normale': 'primary',
            'haute': 'warning',
            'urgente': 'danger',
        }.get(self.priorite, 'secondary')

    @property
    def statut_couleur(self):
        return {
            'en_attente': 'secondary',
            'en_cours': 'info',
            'termine': 'success',
            'annule': 'dark',
        }.get(self.statut, 'secondary')
