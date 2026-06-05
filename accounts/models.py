"""
accounts/models.py — Gestion des utilisateurs et des rôles (RBAC)
Architecture : Modèle utilisateur personnalisé avec héritage proxy par rôle
"""
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.utils.translation import gettext_lazy as _


# ─────────────────────────────────────────────────────────────────────────────
# Choix de rôles
# ─────────────────────────────────────────────────────────────────────────────
class Role(models.TextChoices):
    ADMINISTRATEUR = 'administrateur', _('Administrateur')
    DIRECTEUR = 'directeur', _('Directeur')
    CHEF_CUISINIER = 'chef_cuisinier', _('Chef Cuisinier')
    CUISINIER = 'cuisinier', _('Cuisinier')
    SERVEUR = 'serveur', _('Serveur')
    CAISSIER = 'caissier', _('Caissier')
    GESTIONNAIRE_STOCK = 'gestionnaire_stock', _('Gestionnaire de Stock')
    LIVREUR = 'livreur', _('Livreur')
    CLIENT = 'client', _('Client')


# ─────────────────────────────────────────────────────────────────────────────
# Modèle utilisateur principal
# ─────────────────────────────────────────────────────────────────────────────
class CustomUser(AbstractUser):
    """
    Extension du modèle utilisateur Django avec gestion des rôles,
    informations personnelles et photo de profil.
    """
    role = models.CharField(
        max_length=30,
        choices=Role.choices,
        default=Role.SERVEUR,
        verbose_name=_('Rôle'),
    )
    telephone = models.CharField(max_length=20, blank=True, verbose_name=_('Téléphone'))
    photo = models.ImageField(upload_to='profils/', blank=True, null=True, verbose_name=_('Photo'))
    date_embauche = models.DateField(null=True, blank=True, verbose_name=_('Date d\'embauche'))

    # Champs hérités redéfinis pour éviter les conflits avec related_name
    groups = models.ManyToManyField(
        Group,
        verbose_name=_('Groupes'),
        blank=True,
        related_name='custom_user_set',
        related_query_name='custom_user',
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name=_('Permissions utilisateur'),
        blank=True,
        related_name='custom_user_set',
        related_query_name='custom_user',
    )

    class Meta:
        verbose_name = _('Utilisateur')
        verbose_name_plural = _('Utilisateurs')
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    # ─── Helpers de rôle ───────────────────────────────────────────────────
    def is_administrateur(self):
        return self.role == Role.ADMINISTRATEUR

    def is_directeur(self):
        return self.role == Role.DIRECTEUR

    def is_chef_cuisinier(self):
        return self.role == Role.CHEF_CUISINIER

    def is_cuisinier(self):
        return self.role == Role.CUISINIER

    def is_serveur(self):
        return self.role == Role.SERVEUR

    def is_gestionnaire_stock(self):
        return self.role == Role.GESTIONNAIRE_STOCK

    def is_caissier(self):
        return self.role == Role.CAISSIER

    def is_livreur(self):
        return self.role == Role.LIVREUR

    def is_client(self):
        return self.role == Role.CLIENT

    def has_dashboard_access(self):
        """Seuls l'admin et le directeur peuvent voir le tableau de bord analytique."""
        return self.role in (Role.ADMINISTRATEUR, Role.DIRECTEUR)

    def has_stock_access(self):
        """Admin, directeur et gestionnaire de stock."""
        return self.role in (Role.ADMINISTRATEUR, Role.DIRECTEUR, Role.GESTIONNAIRE_STOCK)

    def has_rh_access(self):
        """Réservé à l'admin et au directeur."""
        return self.role in (Role.ADMINISTRATEUR, Role.DIRECTEUR)

    def has_cuisine_access(self):
        """Chef cuisinier et cuisinier."""
        return self.role in (Role.ADMINISTRATEUR, Role.CHEF_CUISINIER, Role.CUISINIER)
