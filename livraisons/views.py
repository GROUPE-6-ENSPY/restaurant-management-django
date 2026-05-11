"""
livraisons/views.py — Vues CBV pour les livraisons
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from .models import Livraison, Vehicule, Deplacement
from .forms import LivraisonForm, VehiculeForm, DeplacementForm


class LivraisonListView(LoginRequiredMixin, ListView):
    model = Livraison
    template_name = 'livraisons/livraison_list.html'
    context_object_name = 'livraisons'
    paginate_by = 15

    def get_queryset(self):
        qs = Livraison.objects.select_related('commande', 'deplacement__chauffeur',
                                               'deplacement__vehicule').all()
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['statuts'] = Livraison.Statut.choices
        return ctx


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


class DeplacementCreateView(LoginRequiredMixin, CreateView):
    model = Deplacement
    form_class = DeplacementForm
    template_name = 'livraisons/deplacement_form.html'
    success_url = reverse_lazy('livraisons:deplacement_list')

    def form_valid(self, form):
        # Marquer le véhicule comme non disponible
        vehicule = form.instance.vehicule
        if vehicule:
            vehicule.disponible = False
            vehicule.save()
        messages.success(self.request, "Déplacement planifié.")
        return super().form_valid(form)
