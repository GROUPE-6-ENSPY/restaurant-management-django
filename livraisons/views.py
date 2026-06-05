"""
livraisons/views.py — Vues CBV pour les livraisons avec RBAC
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from .models import Livraison, Vehicule, Deplacement
from .forms import LivraisonForm, VehiculeForm, DeplacementForm
from accounts.mixins import AdminOrDirecteurMixin


# ─────────────────────────────────────────────────────────────────────────────
# Gestion générale des livraisons (admin/directeur)
# ─────────────────────────────────────────────────────────────────────────────
class LivraisonListView(LoginRequiredMixin, ListView):
    model = Livraison
    template_name = 'livraisons/livraison_list.html'
    context_object_name = 'livraisons'
    paginate_by = 15

    def get_queryset(self):
        qs = Livraison.objects.select_related('commande', 'deplacement__chauffeur',
                                               'deplacement__vehicule').all()
        # Livreur : voir uniquement ses propres livraisons
        from accounts.models import Role
        if self.request.user.role == Role.LIVREUR:
            qs = qs.filter(deplacement__chauffeur=self.request.user)
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['statuts'] = Livraison.Statut.choices
        ctx['statut_actif'] = self.request.GET.get('statut', '')
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Vue dédiée livreur — SES livraisons uniquement
# ─────────────────────────────────────────────────────────────────────────────
class MesLivraisonsView(LoginRequiredMixin, ListView):
    """Livreur : ses livraisons personnelles avec mise à jour statut rapide."""
    model = Livraison
    template_name = 'livraisons/mes_livraisons.html'
    context_object_name = 'livraisons'
    paginate_by = 10

    def get_queryset(self):
        qs = Livraison.objects.filter(
            deplacement__chauffeur=self.request.user
        ).select_related('commande', 'deplacement__vehicule').order_by('-commande__date_commande')
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['statuts'] = Livraison.Statut.choices
        ctx['statut_actif'] = self.request.GET.get('statut', '')
        return ctx


class LivraisonStatutView(LoginRequiredMixin, View):
    """Livreur : changer le statut d'une livraison via POST simple."""

    def post(self, request, pk):
        from accounts.models import Role
        user = request.user
        # Le livreur ne peut changer que ses propres livraisons
        if user.role == Role.LIVREUR:
            livraison = get_object_or_404(Livraison, pk=pk, deplacement__chauffeur=user)
        else:
            livraison = get_object_or_404(Livraison, pk=pk)

        nouveau_statut = request.POST.get('statut')
        statuts_valides = [s[0] for s in Livraison.Statut.choices]

        if nouveau_statut in statuts_valides:
            livraison.statut = nouveau_statut
            if nouveau_statut == Livraison.Statut.LIVREE:
                livraison.date_livraison_effective = timezone.now()
            livraison.save()
            messages.success(request, f"Statut mis à jour : {livraison.get_statut_display()}")
        else:
            messages.error(request, "Statut invalide.")

        if user.role == Role.LIVREUR:
            return redirect('livraisons:mes_livraisons')
        return redirect('livraisons:livraison_list')


class LivraisonCreateView(LoginRequiredMixin, CreateView):
    model = Livraison
    form_class = LivraisonForm
    template_name = 'livraisons/livraison_form.html'
    success_url = reverse_lazy('livraisons:livraison_list')

    def form_valid(self, form):
        messages.success(self.request, "Livraison créée avec succès.")
        return super().form_valid(form)


class LivraisonUpdateView(LoginRequiredMixin, UpdateView):
    model = Livraison
    fields = ['deplacement', 'statut', 'adresse', 'instructions',
              'date_livraison_prevue', 'date_livraison_effective']
    template_name = 'livraisons/livraison_form.html'
    success_url = reverse_lazy('livraisons:livraison_list')

    def form_valid(self, form):
        messages.success(self.request, "Livraison mise à jour.")
        return super().form_valid(form)


# ─────────────────────────────────────────────────────────────────────────────
# Véhicules
# ─────────────────────────────────────────────────────────────────────────────
class VehiculeListView(LoginRequiredMixin, ListView):
    model = Vehicule
    template_name = 'livraisons/vehicule_list.html'
    context_object_name = 'vehicules'


class VehiculeCreateView(LoginRequiredMixin, CreateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'livraisons/vehicule_form.html'
    success_url = reverse_lazy('livraisons:vehicule_list')

    def form_valid(self, form):
        messages.success(self.request, "Véhicule ajouté.")
        return super().form_valid(form)


class VehiculeUpdateView(LoginRequiredMixin, UpdateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'livraisons/vehicule_form.html'
    success_url = reverse_lazy('livraisons:vehicule_list')


# ─────────────────────────────────────────────────────────────────────────────
# Déplacements
# ─────────────────────────────────────────────────────────────────────────────
class DeplacementListView(LoginRequiredMixin, ListView):
    model = Deplacement
    template_name = 'livraisons/deplacement_list.html'
    context_object_name = 'deplacements'
    paginate_by = 15

    def get_queryset(self):
        from accounts.models import Role
        qs = super().get_queryset().select_related('chauffeur', 'vehicule')
        if self.request.user.role == Role.LIVREUR:
            qs = qs.filter(chauffeur=self.request.user)
        return qs


class DeplacementCreateView(LoginRequiredMixin, CreateView):
    model = Deplacement
    form_class = DeplacementForm
    template_name = 'livraisons/deplacement_form.html'
    success_url = reverse_lazy('livraisons:deplacement_list')

    def form_valid(self, form):
        vehicule = form.instance.vehicule
        if vehicule:
            vehicule.disponible = False
            vehicule.save()
        messages.success(self.request, "Déplacement planifié.")
        return super().form_valid(form)
