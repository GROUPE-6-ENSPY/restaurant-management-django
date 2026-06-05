"""
accounts/views.py — Vues pour l'authentification et la gestion des utilisateurs
"""
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.shortcuts import redirect
from .models import CustomUser, Role
from .forms import LoginForm, UtilisateurCreationForm, UtilisateurModificationForm, ProfilForm, EmployeeCreationForm
from .mixins import AdminOnlyMixin


# ─────────────────────────────────────────────────────────────────────────────
# Mixin : accès réservé à l'administrateur (legacy - kept for compatibility)
# ─────────────────────────────────────────────────────────────────────────────
class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser or self.request.user.role == Role.ADMINISTRATEUR


# ─────────────────────────────────────────────────────────────────────────────
# Authentification
# ─────────────────────────────────────────────────────────────────────────────
class RestaurantLoginView(LoginView):
    """Vue de connexion avec redirection intelligente selon le rôle."""
    form_class = LoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        """Redirige vers le dashboard spécifique au rôle de l'utilisateur."""
        user = self.request.user
        role_to_url = {
            Role.ADMINISTRATEUR:    reverse('dashboard:admin'),
            Role.DIRECTEUR:         reverse('dashboard:directeur'),
            Role.CHEF_CUISINIER:    reverse('dashboard:chef'),
            Role.CUISINIER:         reverse('dashboard:cuisinier'),
            Role.SERVEUR:           reverse('dashboard:serveur'),
            Role.GESTIONNAIRE_STOCK: reverse('dashboard:stock'),
            Role.LIVREUR:           reverse('dashboard:livreur'),
        }
        return role_to_url.get(user.role, reverse('dashboard:index'))

    def form_invalid(self, form):
        messages.error(self.request, _('Identifiants incorrects. Veuillez réessayer.'))
        return super().form_invalid(form)


class RestaurantLogoutView(LogoutView):
    """Vue de déconnexion."""
    next_page = 'accounts:login'


# ─────────────────────────────────────────────────────────────────────────────
# Gestion des utilisateurs (Admin only)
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
        statut = self.request.GET.get('statut')
        if search:
            qs = qs.filter(
                username__icontains=search
            ) | qs.filter(
                first_name__icontains=search
            ) | qs.filter(
                last_name__icontains=search
            ) | qs.filter(
                email__icontains=search
            )
        if role:
            qs = qs.filter(role=role)
        if statut == 'actif':
            qs = qs.filter(is_active=True)
        elif statut == 'inactif':
            qs = qs.filter(is_active=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['roles'] = Role.choices
        ctx['search'] = self.request.GET.get('q', '')
        ctx['role_actif'] = self.request.GET.get('role', '')
        ctx['statut_filtre'] = self.request.GET.get('statut', '')
        ctx['nb_actifs'] = CustomUser.objects.filter(is_active=True).count()
        ctx['nb_inactifs'] = CustomUser.objects.filter(is_active=False).count()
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

    def get_queryset(self):
        # Empêcher l'auto-suppression
        return super().get_queryset().exclude(pk=self.request.user.pk)

    def delete(self, request, *args, **kwargs):
        messages.success(request, _('Utilisateur supprimé.'))
        return super().delete(request, *args, **kwargs)


class UtilisateurToggleActifView(AdminRequiredMixin, UpdateView):
    """Activer/désactiver un compte utilisateur."""
    model = CustomUser
    fields = ['is_active']
    success_url = reverse_lazy('accounts:utilisateur_list')

    def get(self, request, *args, **kwargs):
        user = self.get_object()
        if user.pk == request.user.pk:
            messages.error(request, _("Vous ne pouvez pas désactiver votre propre compte."))
        else:
            user.is_active = not user.is_active
            user.save()
            statut = 'activé' if user.is_active else 'désactivé'
            messages.success(request, _(f"Compte de {user.get_full_name()} {statut}."))
        return redirect('accounts:utilisateur_list')


# ─────────────────────────────────────────────────────────────────────────────
# Profil utilisateur connecté
# ─────────────────────────────────────────────────────────────────────────────
class ProfilView(LoginRequiredMixin, DetailView):
    """Vue du profil de l'utilisateur connecté."""
    model = CustomUser
    template_name = 'accounts/profil.html'
    context_object_name = 'utilisateur'

    def get_object(self):
        return self.request.user


class ProfilUpdateView(LoginRequiredMixin, UpdateView):
    """Modification du profil personnel."""
    model = CustomUser
    form_class = ProfilForm
    template_name = 'accounts/profil_form.html'
    success_url = reverse_lazy('accounts:profil')

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, _('Profil mis à jour avec succès.'))
        return super().form_valid(form)


# ─────────────────────────────────────────────────────────────────────────────
# Gestion des employés par le Directeur
# ─────────────────────────────────────────────────────────────────────────────

class DirecteurRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin : accès réservé à l'administrateur ET au directeur."""
    def test_func(self):
        u = self.request.user
        return u.is_superuser or u.role in (Role.ADMINISTRATEUR, Role.DIRECTEUR)


class EmployeeListView(DirecteurRequiredMixin, ListView):
    """Liste des employés — accessible au directeur et à l'admin."""
    model = CustomUser
    template_name = 'accounts/employee_list.html'
    context_object_name = 'employes'
    paginate_by = 20

    def get_queryset(self):
        # Exclude admin/directeur from the employee list
        return CustomUser.objects.exclude(
            role__in=[Role.ADMINISTRATEUR, Role.DIRECTEUR]
        ).order_by('last_name', 'first_name')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['nb_total'] = self.get_queryset().count()
        ctx['nb_actifs'] = self.get_queryset().filter(is_active=True).count()
        return ctx


class EmployeeCreateView(DirecteurRequiredMixin, CreateView):
    """Création d'un employé par le directeur."""
    model = CustomUser
    form_class = EmployeeCreationForm
    template_name = 'accounts/employee_form.html'
    success_url = reverse_lazy('accounts:employee_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f'Compte créé avec succès pour {self.object.get_full_name()}. '
            f'Login : <strong>{self.object.username}</strong>'
        )
        return response


class EmployeeUpdateView(DirecteurRequiredMixin, UpdateView):
    """Modification d'un employé par le directeur."""
    model = CustomUser
    form_class = EmployeeCreationForm
    template_name = 'accounts/employee_form.html'
    success_url = reverse_lazy('accounts:employee_list')

    def get_form_class(self):
        # En modification, on utilise UtilisateurModificationForm (sans mot de passe)
        return UtilisateurModificationForm

    def form_valid(self, form):
        messages.success(self.request, f'Employé {self.object.get_full_name()} modifié.')
        return super().form_valid(form)


class EmployeeToggleActifView(DirecteurRequiredMixin, UpdateView):
    """Activer/désactiver un employé."""
    model = CustomUser
    fields = ['is_active']
    success_url = reverse_lazy('accounts:employee_list')

    def get(self, request, *args, **kwargs):
        emp = self.get_object()
        emp.is_active = not emp.is_active
        emp.save()
        statut = 'activé' if emp.is_active else 'désactivé'
        messages.success(request, f'Compte de {emp.get_full_name()} {statut}.')
        return redirect('accounts:employee_list')
