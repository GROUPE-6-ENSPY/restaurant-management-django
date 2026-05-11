"""
commandes/models.py — Modèles pour la gestion des commandes, réservations et factures
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone
import uuid


# ─────────────────────────────────────────────────────────────────────────────
# Table du restaurant
# ─────────────────────────────────────────────────────────────────────────────
class Table(models.Model):
    """Table physique du restaurant."""
    numero = models.PositiveSmallIntegerField(unique=True, verbose_name=_('Numéro'))
    capacite = models.PositiveSmallIntegerField(verbose_name=_('Capacité (couverts)'))
    est_occupee = models.BooleanField(default=False, verbose_name=_('Est occupée'))
    localisation = models.CharField(max_length=100, blank=True, verbose_name=_('Localisation'),
                                   help_text='Ex : Terrasse, Salle principale…')

    class Meta:
        verbose_name = _('Table')
        verbose_name_plural = _('Tables')
        ordering = ['numero']

    def __str__(self):
        statut = '🔴 Occupée' if self.est_occupee else '🟢 Libre'
        return f"Table {self.numero} ({self.capacite} couverts) — {statut}"

    def reserver(self):
        self.est_occupee = True
        self.save()

    def liberer(self):
        self.est_occupee = False
        self.save()


# ─────────────────────────────────────────────────────────────────────────────
# Réservation
# ─────────────────────────────────────────────────────────────────────────────
class Reservation(models.Model):
    """Réservation d'une table par un client."""

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', _('En attente')
        CONFIRMEE = 'confirmee', _('Confirmée')
        ANNULEE = 'annulee', _('Annulée')
        TERMINEE = 'terminee', _('Terminée')

    nom_client = models.CharField(max_length=200, verbose_name=_('Nom du client'))
    telephone_client = models.CharField(max_length=20, blank=True, verbose_name=_('Téléphone'))
    table = models.ForeignKey(
        Table, on_delete=models.PROTECT,
        related_name='reservations', verbose_name=_('Table')
    )
    date_reservation = models.DateTimeField(verbose_name=_('Date et heure de réservation'))
    nb_personnes = models.PositiveSmallIntegerField(verbose_name=_('Nombre de personnes'))
    statut = models.CharField(
        max_length=20, choices=Statut.choices,
        default=Statut.EN_ATTENTE, verbose_name=_('Statut')
    )
    notes = models.TextField(blank=True, verbose_name=_('Notes'))
    serveur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reservations_gerees', verbose_name=_('Serveur')
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Réservation')
        verbose_name_plural = _('Réservations')
        ordering = ['date_reservation']

    def __str__(self):
        return f"Réservation {self.nom_client} — Table {self.table.numero} ({self.date_reservation:%d/%m/%Y %H:%M})"


# ─────────────────────────────────────────────────────────────────────────────
# Commande
# ─────────────────────────────────────────────────────────────────────────────
class Commande(models.Model):
    """Commande passée au restaurant."""

    class TypeCommande(models.TextChoices):
        SUR_PLACE = 'sur_place', _('Sur place')
        LIVRAISON = 'livraison', _('Livraison')
        A_EMPORTER = 'a_emporter', _('À emporter')

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', _('En attente')
        EN_PREPARATION = 'en_preparation', _('En préparation')
        PRET = 'pret', _('Prêt')
        SERVI = 'servi', _('Servi')
        LIVRE = 'livre', _('Livré')
        ANNULE = 'annule', _('Annulé')

    numero = models.CharField(max_length=20, unique=True, editable=False, verbose_name=_('N° Commande'))
    type_commande = models.CharField(
        max_length=20, choices=TypeCommande.choices,
        default=TypeCommande.SUR_PLACE, verbose_name=_('Type')
    )
    statut = models.CharField(
        max_length=20, choices=Statut.choices,
        default=Statut.EN_ATTENTE, verbose_name=_('Statut')
    )
    table = models.ForeignKey(
        Table, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='commandes', verbose_name=_('Table')
    )
    nom_client = models.CharField(max_length=200, blank=True, verbose_name=_('Nom du client'))
    adresse_livraison = models.TextField(blank=True, verbose_name=_('Adresse de livraison'))
    serveur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name='commandes_gerees', verbose_name=_('Serveur')
    )
    date_commande = models.DateTimeField(default=timezone.now, verbose_name=_('Date de commande'))
    notes = models.TextField(blank=True, verbose_name=_('Notes'))
    montant_total = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name=_('Montant total (FCFA)')
    )

    class Meta:
        verbose_name = _('Commande')
        verbose_name_plural = _('Commandes')
        ordering = ['-date_commande']

    def save(self, *args, **kwargs):
        if not self.numero:
            # Génération automatique du numéro de commande
            prefix = 'CMD'
            date_str = timezone.now().strftime('%Y%m%d')
            unique = str(uuid.uuid4().int)[:4]
            self.numero = f"{prefix}-{date_str}-{unique}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.numero} — {self.get_statut_display()} ({self.montant_total} FCFA)"

    def calculer_total(self):
        """Recalcule et sauvegarde le montant total à partir des lignes."""
        total = sum(ligne.sous_total() for ligne in self.lignes.all())
        self.montant_total = total
        self.save(update_fields=['montant_total'])
        return total

    def changer_statut(self, nouveau_statut):
        """Change le statut de la commande."""
        self.statut = nouveau_statut
        self.save(update_fields=['statut'])

    def est_payee(self):
        """Vérifie si une facture payée existe pour cette commande."""
        return self.factures.filter(statut='paye').exists()


# ─────────────────────────────────────────────────────────────────────────────
# Ligne de commande
# ─────────────────────────────────────────────────────────────────────────────
class LigneCommande(models.Model):
    """Détail d'un produit dans une commande."""
    commande = models.ForeignKey(
        Commande, on_delete=models.CASCADE,
        related_name='lignes', verbose_name=_('Commande')
    )
    plat = models.ForeignKey(
        'produits.Plat', on_delete=models.PROTECT,
        related_name='lignes_commande', verbose_name=_('Plat')
    )
    quantite = models.PositiveSmallIntegerField(default=1, verbose_name=_('Quantité'))
    prix_unitaire = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name=_('Prix unitaire (FCFA)')
    )
    notes = models.CharField(max_length=255, blank=True, verbose_name=_('Notes spéciales'))

    class Meta:
        verbose_name = _('Ligne de commande')
        verbose_name_plural = _('Lignes de commande')

    def save(self, *args, **kwargs):
        # Copie automatique du prix du plat si non renseigné
        if not self.prix_unitaire:
            self.prix_unitaire = self.plat.prix
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quantite}× {self.plat.nom} — {self.sous_total()} FCFA"

    def sous_total(self):
        return self.quantite * self.prix_unitaire


# ─────────────────────────────────────────────────────────────────────────────
# Facture
# ─────────────────────────────────────────────────────────────────────────────
class Facture(models.Model):
    """Facture générée pour une commande."""

    class ModePaiement(models.TextChoices):
        ESPECES = 'especes', _('Espèces')
        CARTE = 'carte', _('Carte bancaire')
        MOBILE_MONEY = 'mobile_money', _('Mobile Money')
        VIREMENT = 'virement', _('Virement bancaire')

    class StatutFacture(models.TextChoices):
        EN_ATTENTE = 'en_attente', _('En attente')
        PAYE = 'paye', _('Payée')
        ANNULE = 'annule', _('Annulée')

    commande = models.ForeignKey(
        Commande, on_delete=models.PROTECT,
        related_name='factures', verbose_name=_('Commande')
    )
    numero_facture = models.CharField(max_length=30, unique=True, editable=False,
                                      verbose_name=_('N° Facture'))
    montant = models.DecimalField(max_digits=12, decimal_places=2, verbose_name=_('Montant (FCFA)'))
    mode_paiement = models.CharField(
        max_length=20, choices=ModePaiement.choices,
        default=ModePaiement.ESPECES, verbose_name=_('Mode de paiement')
    )
    statut = models.CharField(
        max_length=20, choices=StatutFacture.choices,
        default=StatutFacture.EN_ATTENTE, verbose_name=_('Statut')
    )
    date_emission = models.DateTimeField(default=timezone.now, verbose_name=_('Date d\'émission'))
    date_paiement = models.DateTimeField(null=True, blank=True, verbose_name=_('Date de paiement'))
    notes = models.TextField(blank=True, verbose_name=_('Notes'))

    class Meta:
        verbose_name = _('Facture')
        verbose_name_plural = _('Factures')
        ordering = ['-date_emission']

    def save(self, *args, **kwargs):
        if not self.numero_facture:
            date_str = timezone.now().strftime('%Y%m%d')
            unique = str(uuid.uuid4().int)[:4]
            self.numero_facture = f"FAC-{date_str}-{unique}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.numero_facture} — {self.montant} FCFA ({self.get_statut_display()})"

    def enregistrer_paiement(self, mode):
        """Enregistre le paiement de la facture."""
        self.statut = self.StatutFacture.PAYE
        self.mode_paiement = mode
        self.date_paiement = timezone.now()
        self.save()
