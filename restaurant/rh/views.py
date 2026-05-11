"""
rh/views.py — Vues CBV pour la gestion des Ressources Humaines
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import redirect
from .models import Employe, Poste, Affectation
from .forms import EmployeForm, PosteForm


class RHAccessMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        return u.is_administrateur() or u.is_directeur()

    def handle_no_permission(self):
        messages.error(self.request, "Accès réservé à l'administration.")
        return redirect('dashboard:index')


# ─────────────────────────────────────────────────────────────────────────────
# Employés
# ─────────────────────────────────────────────────────────────────────────────
class EmployeListView(RHAccessMixin, ListView):
    model = Employe
    template_name = 'rh/employe_list.html'
    context_object_name = 'employes'
    paginate_by = 15

    def get_queryset(self):
        qs = Employe.objects.select_related('utilisateur', 'poste').all()
        q = self.request.GET.get('q')
        poste = self.request.GET.get('poste')
        if q:
            qs = qs.filter(utilisateur__first_name__icontains=q) | \
                 qs.filter(utilisateur__last_name__icontains=q)
        if poste:
            qs = qs.filter(poste_id=poste)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['postes'] = Poste.objects.filter(actif=True)
        return ctx


class EmployeDetailView(RHAccessMixin, DetailView):
    model = Employe
    template_name = 'rh/employe_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['affectations'] = self.object.affectations.select_related('poste').order_by('-date_debut')
        return ctx


class EmployeCreateView(RHAccessMixin, CreateView):
    model = Employe
    form_class = EmployeForm
    template_name = 'rh/employe_form.html'
    success_url = reverse_lazy('rh:employe_list')

    def form_valid(self, form):
        messages.success(self.request, "Employé créé avec succès.")
        return super().form_valid(form)


class EmployeUpdateView(RHAccessMixin, UpdateView):
    model = Employe
    form_class = EmployeForm
    template_name = 'rh/employe_form.html'
    success_url = reverse_lazy('rh:employe_list')

    def form_valid(self, form):
        messages.success(self.request, "Employé modifié.")
        return super().form_valid(form)


class EmployeDeleteView(RHAccessMixin, DeleteView):
    model = Employe
    template_name = 'rh/employe_confirm_delete.html'
    success_url = reverse_lazy('rh:employe_list')


# ─────────────────────────────────────────────────────────────────────────────
# Postes
# ─────────────────────────────────────────────────────────────────────────────
class PosteListView(RHAccessMixin, ListView):
    model = Poste
    template_name = 'rh/poste_list.html'
    context_object_name = 'postes'


class PosteCreateView(RHAccessMixin, CreateView):
    model = Poste
    form_class = PosteForm
    template_name = 'rh/poste_form.html'
    success_url = reverse_lazy('rh:poste_list')

    def form_valid(self, form):
        messages.success(self.request, "Poste créé.")
        return super().form_valid(form)


class PosteUpdateView(RHAccessMixin, UpdateView):
    model = Poste
    form_class = PosteForm
    template_name = 'rh/poste_form.html'
    success_url = reverse_lazy('rh:poste_list')


class PosteDeleteView(RHAccessMixin, DeleteView):
    model = Poste
    template_name = 'rh/poste_confirm_delete.html'
    success_url = reverse_lazy('rh:poste_list')
