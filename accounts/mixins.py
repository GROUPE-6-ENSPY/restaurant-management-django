"""
accounts/mixins.py — Mixins RBAC réutilisables
Fournit un contrôle d'accès granulaire par rôle pour toutes les vues CBV.
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from .models import Role


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Mixin générique RBAC.
    Définir `allowed_roles` dans les sous-classes ou les vues.
    Exemple : allowed_roles = [Role.ADMINISTRATEUR, Role.DIRECTEUR]
    """
    allowed_roles = []
    permission_denied_message = _("Accès refusé : vous n'avez pas les permissions nécessaires.")

    def test_func(self):
        user = self.request.user
        # Les super-admins Django passent toujours
        if user.is_superuser:
            return True
        return user.role in self.allowed_roles

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        messages.error(self.request, self.permission_denied_message)
        return redirect('dashboard:index')


# ─── Mixins spécialisés ────────────────────────────────────────────────────────

class AdminOnlyMixin(RoleRequiredMixin):
    """Réservé à l'administrateur et aux super-admins."""
    allowed_roles = [Role.ADMINISTRATEUR]


class AdminOrDirecteurMixin(RoleRequiredMixin):
    """Réservé à l'administrateur et au directeur."""
    allowed_roles = [Role.ADMINISTRATEUR, Role.DIRECTEUR]


class ChefCuisinierMixin(RoleRequiredMixin):
    """Réservé au chef cuisinier (et admin)."""
    allowed_roles = [Role.ADMINISTRATEUR, Role.CHEF_CUISINIER]


class CuisinierMixin(RoleRequiredMixin):
    """Chef cuisinier et cuisiniers."""
    allowed_roles = [Role.ADMINISTRATEUR, Role.CHEF_CUISINIER, Role.CUISINIER]


class ServeurMixin(RoleRequiredMixin):
    """Serveurs, admin et directeur."""
    allowed_roles = [Role.ADMINISTRATEUR, Role.DIRECTEUR, Role.SERVEUR]


class StockMixin(RoleRequiredMixin):
    """Gestionnaire de stock, admin et directeur."""
    allowed_roles = [Role.ADMINISTRATEUR, Role.DIRECTEUR, Role.GESTIONNAIRE_STOCK]


class LivreurMixin(RoleRequiredMixin):
    """Livreurs uniquement (+ admin)."""
    allowed_roles = [Role.ADMINISTRATEUR, Role.LIVREUR]


class GestionMixin(RoleRequiredMixin):
    """Admin + Directeur : accès gestion globale."""
    allowed_roles = [Role.ADMINISTRATEUR, Role.DIRECTEUR]
