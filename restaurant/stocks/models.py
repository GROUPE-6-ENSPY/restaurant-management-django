"""
stocks/models.py — Modèles pour la gestion des stocks, mouvements et fournisseurs
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone
from produits.models import Ingredient


# ─────────────────────────────────────────────────────────────────────────────
# Stock
# ─────────────────────────────────────────────────────────────────────────────
class Stock(models.Model):
    """État du stock pour un ingrédient donné (relation 1-1)."""
    ingredient = models.OneToOneField(
        Ingredient, on_delete=models.CASCADE,
        related_name='stock', verbose_name=_('Ingrédient')
    )
    quantite_actuelle = models.DecimalField(
        max_digits=12, decimal_places=3, default=0,
        verbose_name=_('Quantité actuelle')
    )
    derniere_mise_a_jour = models.DateTimeField(
        default=timezone.now, verbose_name=_('Dernière mise à jour')
    )

    class Meta:
        verbose_name = _('Stock')
        verbose_name_plural = _('Stocks')
        ordering = ['ingredient__nom']

    def __str__(self):
        alerte = ' ⚠️' if self.est_critique() else ''
        return f"{self.ingredient.nom} — {self.quantite_actuelle} {self.ingredient.unite_mesure}{alerte}"

    def est_critique(self):
        """Vrai si la quantité actuelle est inférieure ou égale au seuil critique."""
        return self.quantite_actuelle <= self.ingredient.seuil_critique

    def entrer(self, quantite, utilisateur=None, motif='Approvisionnement'):
        """Ajoute une quantité au stock et enregistre le mouvement."""
        self.quantite_actuelle += quantite
        self.derniere_mise_a_jour = timezone.now()
        self.save()
        VariationStock.objects.create(
            stock=self,
            type_mouvement=VariationStock.TypeMouvement.ENTREE,
            quantite=quantite,
            motif=motif,
            utilisateur=utilisateur,
        )

    def sortir(self, quantite, utilisateur=None, motif='Consommation'):
        """Retire une quantité du stock et enregistre le mouvement."""
        if quantite > self.quantite_actuelle:
            raise ValueError(f"Stock insuffisant : disponible={self.quantite_actuelle}, demandé={quantite}")
        self.quantite_actuelle -= quantite
        self.derniere_mise_a_jour = timezone.now()
        self.save()
        VariationStock.objects.create(
            stock=self,
            type_mouvement=VariationStock.TypeMouvement.SORTIE,
            quantite=quantite,
            motif=motif,
            utilisateur=utilisateur,
        )


# ─────────────────────────────────────────────────────────────────────────────
# Variation / Mouvement de Stock
# ─────────────────────────────────────────────────────────────────────────────
class VariationStock(models.Model):
    """Historique de chaque mouvement de stock (entrée/sortie)."""

    class TypeMouvement(models.TextChoices):
        ENTREE = 'entree', _('Entrée')
        SORTIE = 'sortie', _('Sortie')
        AJUSTEMENT = 'ajustement', _('Ajustement')

    stock = models.ForeignKey(
        Stock, on_delete=models.CASCADE,
        related_name='variations', verbose_name=_('Stock')
    )
    type_mouvement = models.CharField(
        max_length=20, choices=TypeMouvement.choices, verbose_name=_('Type de mouvement')
    )
    quantite = models.DecimalField(
        max_digits=12, decimal_places=3, verbose_name=_('Quantité')
    )
    motif = models.CharField(max_length=255, blank=True, verbose_name=_('Motif'))
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name=_('Utilisateur')
    )
    date_mouvement = models.DateTimeField(default=timezone.now, verbose_name=_('Date'))

    class Meta:
        verbose_name = _('Variation de stock')
        verbose_name_plural = _('Variations de stock')
        ordering = ['-date_mouvement']

    def __str__(self):
        signe = '+' if self.type_mouvement == self.TypeMouvement.ENTREE else '-'
        return f"{signe}{self.quantite} {self.stock.ingredient.unite_mesure} de {self.stock.ingredient.nom}"


# ─────────────────────────────────────────────────────────────────────────────
# Fournisseur
# ─────────────────────────────────────────────────────────────────────────────
class Fournisseur(models.Model):
    """Fournisseur d'ingrédients."""
    nom = models.CharField(max_length=200, verbose_name=_('Nom'))
    contact = models.CharField(max_length=200, blank=True, verbose_name=_('Contact'))
    telephone = models.CharField(max_length=20, blank=True, verbose_name=_('Téléphone'))
    email = models.EmailField(blank=True, verbose_name=_('E-mail'))
    adresse = models.TextField(blank=True, verbose_name=_('Adresse'))
    actif = models.BooleanField(default=True, verbose_name=_('Actif'))
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Fournisseur')
        verbose_name_plural = _('Fournisseurs')
        ordering = ['nom']

    def __str__(self):
        return self.nom


# ─────────────────────────────────────────────────────────────────────────────
# Approvisionnement
# ─────────────────────────────────────────────────────────────────────────────
class Approvisionnement(models.Model):
    """Commande d'approvisionnement auprès d'un fournisseur."""

    class Statut(models.TextChoices):
        EN_COMMANDE = 'en_commande', _('En commande')
        RECU = 'recu', _('Reçu')
        ANNULE = 'annule', _('Annulé')

    fournisseur = models.ForeignKey(
        Fournisseur, on_delete=models.PROTECT,
        related_name='approvisionnements', verbose_name=_('Fournisseur')
    )
    ingredient = models.ForeignKey(
        Ingredient, on_delete=models.PROTECT,
        related_name='approvisionnements', verbose_name=_('Ingrédient')
    )
    quantite = models.DecimalField(
        max_digits=12, decimal_places=3, verbose_name=_('Quantité commandée')
    )
    prix_total = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name=_('Prix total (FCFA)')
    )
    statut = models.CharField(
        max_length=20, choices=Statut.choices,
        default=Statut.EN_COMMANDE, verbose_name=_('Statut')
    )
    date_commande = models.DateField(default=timezone.now, verbose_name=_('Date de commande'))
    date_reception = models.DateField(null=True, blank=True, verbose_name=_('Date de réception'))
    gestionnaire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name='approvisionnements_geres', verbose_name=_('Gestionnaire')
    )
    notes = models.TextField(blank=True, verbose_name=_('Notes'))

    class Meta:
        verbose_name = _('Approvisionnement')
        verbose_name_plural = _('Approvisionnements')
        ordering = ['-date_commande']

    def __str__(self):
        return f"{self.ingredient.nom} × {self.quantite} — {self.fournisseur.nom} ({self.get_statut_display()})"

    def receptionner(self):
        """Réceptionne l'approvisionnement et met à jour le stock."""
        from django.db import transaction
        with transaction.atomic():
            self.statut = self.Statut.RECU
            self.date_reception = timezone.now().date()
            self.save()
            # Mise à jour du stock
            stock, _ = Stock.objects.get_or_create(ingredient=self.ingredient)
            stock.entrer(
                self.quantite,
                motif=f"Réception approvisionnement #{self.pk} — {self.fournisseur.nom}"
            )
