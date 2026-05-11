"""
produits/models.py — Modèles pour la gestion des produits, recettes et menus
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


# ─────────────────────────────────────────────────────────────────────────────
# Catégorie de plat
# ─────────────────────────────────────────────────────────────────────────────
class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True, verbose_name=_('Nom'))
    description = models.TextField(blank=True, verbose_name=_('Description'))
    ordre = models.PositiveSmallIntegerField(default=0, verbose_name=_('Ordre d\'affichage'))

    class Meta:
        verbose_name = _('Catégorie')
        verbose_name_plural = _('Catégories')
        ordering = ['ordre', 'nom']

    def __str__(self):
        return self.nom


# ─────────────────────────────────────────────────────────────────────────────
# Ingrédient
# ─────────────────────────────────────────────────────────────────────────────
class Ingredient(models.Model):
    """Ingrédient de base utilisé dans les recettes."""
    nom = models.CharField(max_length=150, unique=True, verbose_name=_('Nom'))
    unite_mesure = models.CharField(max_length=20, verbose_name=_('Unité de mesure'),
                                   help_text='kg, litre, pièce, sachet…')
    seuil_critique = models.DecimalField(
        max_digits=10, decimal_places=3, default=0,
        verbose_name=_('Seuil critique'),
        help_text='Quantité minimale déclenchant une alerte'
    )
    prix_unitaire = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        verbose_name=_('Prix unitaire (FCFA)')
    )
    description = models.TextField(blank=True, verbose_name=_('Description'))
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Ingrédient')
        verbose_name_plural = _('Ingrédients')
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} ({self.unite_mesure})"

    def get_stock(self):
        """Retourne l'objet Stock associé, ou None."""
        try:
            return self.stock
        except Exception:
            return None

    def est_en_alerte(self):
        """Vrai si le stock actuel est inférieur ou égal au seuil critique."""
        stock = self.get_stock()
        if stock:
            return stock.quantite_actuelle <= self.seuil_critique
        return False


# ─────────────────────────────────────────────────────────────────────────────
# Recette
# ─────────────────────────────────────────────────────────────────────────────
class Recette(models.Model):
    """Recette de préparation d'un plat."""

    class NiveauDifficulte(models.IntegerChoices):
        FACILE = 1, _('Facile')
        MOYEN = 2, _('Moyen')
        DIFFICILE = 3, _('Difficile')
        EXPERT = 4, _('Expert')

    nom = models.CharField(max_length=200, verbose_name=_('Nom de la recette'))
    temps_cuisson = models.PositiveIntegerField(
        verbose_name=_('Temps de cuisson (min)'), default=15
    )
    instructions = models.TextField(verbose_name=_('Instructions de préparation'))
    niveau_difficulte = models.IntegerField(
        choices=NiveauDifficulte.choices,
        default=NiveauDifficulte.MOYEN,
        verbose_name=_('Niveau de difficulté')
    )
    nb_portions = models.PositiveSmallIntegerField(default=1, verbose_name=_('Nombre de portions'))
    createur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='recettes_creees',
        verbose_name=_('Créateur')
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    ingredients = models.ManyToManyField(
        Ingredient,
        through='CompositionRecette',
        related_name='recettes',
        verbose_name=_('Ingrédients')
    )

    class Meta:
        verbose_name = _('Recette')
        verbose_name_plural = _('Recettes')
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def cout_revient(self):
        """Calcule le coût de revient de la recette en FCFA."""
        total = sum(
            comp.quantite * comp.ingredient.prix_unitaire
            for comp in self.compositionrecette_set.all()
        )
        return total


# ─────────────────────────────────────────────────────────────────────────────
# Composition Recette (relation N-N avec quantité)
# ─────────────────────────────────────────────────────────────────────────────
class CompositionRecette(models.Model):
    """Table de liaison entre Recette et Ingredient avec la quantité nécessaire."""
    recette = models.ForeignKey(Recette, on_delete=models.CASCADE, verbose_name=_('Recette'))
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT, verbose_name=_('Ingrédient'))
    quantite = models.DecimalField(
        max_digits=10, decimal_places=3, verbose_name=_('Quantité nécessaire')
    )

    class Meta:
        verbose_name = _('Composition de recette')
        verbose_name_plural = _('Compositions de recettes')
        unique_together = ('recette', 'ingredient')

    def __str__(self):
        return f"{self.quantite} {self.ingredient.unite_mesure} de {self.ingredient.nom}"


# ─────────────────────────────────────────────────────────────────────────────
# Plat
# ─────────────────────────────────────────────────────────────────────────────
class Plat(models.Model):
    """Plat proposé à la carte du restaurant."""
    nom = models.CharField(max_length=200, verbose_name=_('Nom du plat'))
    description = models.TextField(blank=True, verbose_name=_('Description'))
    prix = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_('Prix (FCFA)'))
    disponible = models.BooleanField(default=True, verbose_name=_('Disponible'))
    categorie = models.ForeignKey(
        Categorie, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='plats', verbose_name=_('Catégorie')
    )
    recette = models.OneToOneField(
        Recette, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='plat', verbose_name=_('Recette associée')
    )
    image = models.ImageField(upload_to='plats/', blank=True, null=True, verbose_name=_('Image'))
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Plat')
        verbose_name_plural = _('Plats')
        ordering = ['categorie', 'nom']

    def __str__(self):
        return f"{self.nom} — {self.prix} FCFA"

    def marge_beneficiaire(self):
        """Calcule la marge bénéficiaire si une recette est associée."""
        if self.recette:
            cout = self.recette.cout_revient()
            if cout > 0:
                return ((self.prix - cout) / cout) * 100
        return None


# ─────────────────────────────────────────────────────────────────────────────
# Menu
# ─────────────────────────────────────────────────────────────────────────────
class Menu(models.Model):
    """Menu du restaurant — ensemble de plats pour une période donnée."""
    nom = models.CharField(max_length=200, verbose_name=_('Nom du menu'))
    description = models.TextField(blank=True, verbose_name=_('Description'))
    date_debut = models.DateField(verbose_name=_('Date de début'))
    date_fin = models.DateField(verbose_name=_('Date de fin'))
    actif = models.BooleanField(default=True, verbose_name=_('Actif'))
    plats = models.ManyToManyField(Plat, related_name='menus', verbose_name=_('Plats inclus'))
    createur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='menus_crees',
        verbose_name=_('Créé par')
    )

    class Meta:
        verbose_name = _('Menu')
        verbose_name_plural = _('Menus')
        ordering = ['-date_debut']

    def __str__(self):
        return f"{self.nom} ({self.date_debut} → {self.date_fin})"
