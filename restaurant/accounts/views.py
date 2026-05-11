"""
accounts/views.py — Vues pour l'authentification et la gestion des utilisateurs
"""
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from .models import CustomUser
from .forms import LoginForm, UtilisateurCreationForm, UtilisateurModificationForm


# ─────────────────────────────────────────────────────────────────────────────
# Mixin : accès réservé à l'administrateur
# ─────────────────────────────────────────────────────────────────────────────
class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_administrateur() or self.request.user.is_staff


# ─────────────────────────────────────────────────────────────────────────────
# Authentification
# ─────────────────────────────────────────────────────────────────────────────
class RestaurantLoginView(LoginView):
    """Vue de connexion personnalisée."""
    form_class = LoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def form_invalid(self, form):
        messages.error(self.request, _('Identifiants incorrects. Veuillez réessayer.'))
        return super().form_invalid(form)


class RestaurantLogoutView(LogoutView):
    """Vue de déconnexion."""
    next_page = 'accounts:login'


# ─────────────────────────────────────────────────────────────────────────────
# Gestion des utilisateurs
# ─────────────────────────────────────────────────────────────────────────────
class UtilisateurListView(AdminRequiredMixin, ListView):
    """Liste de tous les utilisateurs — réservé à l'administrateur."""
    model = CustomUser
    template_name = 'accounts/utilisateur_list.html'
    context_object_name = 'utilisateurs'
    paginate_by = 15

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.GET.get('q')
        role = self.request.GET.get('role')
        if search:
            qs = qs.filter(
                username__icontains=search
            ) | qs.filter(
                first_name__icontains=search
            ) | qs.filter(
                last_name__icontains=search
            )
        if role:
            qs = qs.filter(role=role)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from .models import Role
        ctx['roles'] = Role.choices
        ctx['search'] = self.request.GET.get('q', '')
        ctx['role_actif'] = self.request.GET.get('role', '')
        return ctx


class UtilisateurCreateView(AdminRequiredMixin, CreateView):
    """Création d'un utilisateur."""
    model = CustomUser
    form_class = UtilisateurCreationForm
    template_name = 'accounts/utilisateur_form.html'
    success_url = reverse_lazy('accounts:utilisateur_list')

    def form_valid(self, form):
        messages.success(self.request, _('Utilisateur créé avec succès.'))
        return super().form_valid(form)


class UtilisateurUpdateView(AdminRequiredMixin, UpdateView):
    """Modification d'un utilisateur."""
    model = CustomUser
    form_class = UtilisateurModificationForm
    template_name = 'accounts/utilisateur_form.html'
    success_url = reverse_lazy('accounts:utilisateur_list')

    def form_valid(self, form):
        messages.success(self.request, _('Utilisateur modifié avec succès.'))
        return super().form_valid(form)


class UtilisateurDeleteView(AdminRequiredMixin, DeleteView):
    """Suppression d'un utilisateur."""
    model = CustomUser
    template_name = 'accounts/utilisateur_confirm_delete.html'
    success_url = reverse_lazy('accounts:utilisateur_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, _('Utilisateur supprimé.'))
        return super().delete(request, *args, **kwargs)


class ProfilView(LoginRequiredMixin, DetailView):
    """Vue du profil de l'utilisateur connecté."""
    model = CustomUser
    template_name = 'accounts/profil.html'
    context_object_name = 'utilisateur'

    def get_object(self):
        return self.request.user
