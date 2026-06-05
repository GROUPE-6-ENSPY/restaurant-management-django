"""
cuisine/views.py — Vues RBAC pour la gestion des tâches cuisine
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, View
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from .models import TacheCuisine
from .forms import TacheCuisineForm, StatutTacheForm
from accounts.mixins import ChefCuisinierMixin, CuisinierMixin


# ─── VUES CHEF CUISINIER ──────────────────────────────────────────────────────

class TacheListChefView(ChefCuisinierMixin, ListView):
    """Chef cuisinier : toutes les tâches, avec filtres."""
    model = TacheCuisine
    template_name = 'cuisine/tache_list_chef.html'
    context_object_name = 'taches'
    paginate_by = 20

    def get_queryset(self):
        qs = TacheCuisine.objects.select_related('cuisinier', 'chef').all()
        statut = self.request.GET.get('statut')
        priorite = self.request.GET.get('priorite')
        cuisinier_id = self.request.GET.get('cuisinier')
        if statut:
            qs = qs.filter(statut=statut)
        if priorite:
            qs = qs.filter(priorite=priorite)
        if cuisinier_id:
            qs = qs.filter(cuisinier_id=cuisinier_id)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from accounts.models import CustomUser, Role
        ctx['statuts'] = TacheCuisine.Statut.choices
        ctx['priorites'] = TacheCuisine.Priorite.choices
        ctx['cuisiniers'] = CustomUser.objects.filter(role=Role.CUISINIER, is_active=True)
        ctx['statut_actif'] = self.request.GET.get('statut', '')
        ctx['priorite_active'] = self.request.GET.get('priorite', '')
        ctx['cuisinier_actif'] = self.request.GET.get('cuisinier', '')
        ctx['nb_en_attente'] = TacheCuisine.objects.filter(statut='en_attente').count()
        ctx['nb_en_cours'] = TacheCuisine.objects.filter(statut='en_cours').count()
        ctx['nb_terminees'] = TacheCuisine.objects.filter(statut='termine').count()
        return ctx


class TacheCreateView(ChefCuisinierMixin, CreateView):
    """Chef cuisinier : créer une nouvelle tâche."""
    model = TacheCuisine
    form_class = TacheCuisineForm
    template_name = 'cuisine/tache_form.html'
    success_url = reverse_lazy('cuisine:tache_list_chef')

    def form_valid(self, form):
        form.instance.chef = self.request.user
        messages.success(self.request, f"Tâche '{form.instance.titre}' créée et assignée.")
        return super().form_valid(form)


class TacheUpdateView(ChefCuisinierMixin, UpdateView):
    """Chef cuisinier : modifier une tâche."""
    model = TacheCuisine
    form_class = TacheCuisineForm
    template_name = 'cuisine/tache_form.html'
    success_url = reverse_lazy('cuisine:tache_list_chef')

    def form_valid(self, form):
        messages.success(self.request, "Tâche mise à jour.")
        return super().form_valid(form)


class TacheDeleteView(ChefCuisinierMixin, DeleteView):
    """Chef cuisinier : supprimer une tâche."""
    model = TacheCuisine
    template_name = 'cuisine/tache_confirm_delete.html'
    success_url = reverse_lazy('cuisine:tache_list_chef')

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Tâche supprimée.")
        return super().delete(request, *args, **kwargs)


class TacheDetailView(LoginRequiredMixin, DetailView):
    """Détail d'une tâche — accessible chef et cuisinier assigné."""
    model = TacheCuisine
    template_name = 'cuisine/tache_detail.html'
    context_object_name = 'tache'

    def get_queryset(self):
        user = self.request.user
        from accounts.models import Role
        if user.role in (Role.CHEF_CUISINIER, Role.ADMINISTRATEUR) or user.is_superuser:
            return TacheCuisine.objects.all()
        # Le cuisinier ne voit que ses tâches
        return TacheCuisine.objects.filter(cuisinier=user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['statut_form'] = StatutTacheForm(instance=self.object)
        return ctx


# ─── VUES CUISINIER ───────────────────────────────────────────────────────────

class MesTachesView(CuisinierMixin, ListView):
    """Cuisinier : liste de ses propres tâches."""
    model = TacheCuisine
    template_name = 'cuisine/tache_list_cuisinier.html'
    context_object_name = 'taches'
    paginate_by = 15

    def get_queryset(self):
        from accounts.models import Role
        user = self.request.user
        # Le chef peut voir toutes les tâches, le cuisinier seulement les siennes
        if user.role == Role.CUISINIER:
            qs = TacheCuisine.objects.filter(cuisinier=user)
        else:
            qs = TacheCuisine.objects.all()
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs.select_related('chef')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['statuts'] = TacheCuisine.Statut.choices
        ctx['statut_actif'] = self.request.GET.get('statut', '')
        return ctx


class TacheChangerStatutView(CuisinierMixin, View):
    """Cuisinier : changer le statut d'une tâche assignée."""

    def post(self, request, pk):
        from accounts.models import Role
        user = request.user
        if user.role == Role.CUISINIER:
            tache = get_object_or_404(TacheCuisine, pk=pk, cuisinier=user)
        else:
            tache = get_object_or_404(TacheCuisine, pk=pk)

        form = StatutTacheForm(request.POST, instance=tache)
        if form.is_valid():
            tache = form.save(commit=False)
            if tache.statut == TacheCuisine.Statut.TERMINE:
                tache.date_completion = timezone.now()
            tache.save()
            messages.success(request, f"Statut mis à jour : {tache.get_statut_display()}")
        else:
            messages.error(request, "Erreur lors de la mise à jour du statut.")

        # Rediriger selon le rôle
        if user.role == Role.CUISINIER:
            return redirect('cuisine:mes_taches')
        return redirect('cuisine:tache_list_chef')
