"""
stocks/views.py — Vues CBV pour la gestion des stocks
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View, DetailView
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from .models import Stock, VariationStock, Fournisseur, Approvisionnement
from .forms import MouvementStockForm, FournisseurForm, ApprovisionnementForm


class StockAccessMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        return u.is_administrateur() or u.is_gestionnaire_stock() or u.is_directeur()

    def handle_no_permission(self):
        messages.error(self.request, "Accès refusé.")
        return redirect('dashboard:index')


# ─────────────────────────────────────────────────────────────────────────────
# Stock
# ─────────────────────────────────────────────────────────────────────────────
class StockListView(LoginRequiredMixin, ListView):
    model = Stock
    template_name = 'stocks/stock_list.html'
    context_object_name = 'stocks'
    paginate_by = 20

    def get_queryset(self):
        qs = Stock.objects.select_related('ingredient').all()
        q = self.request.GET.get('q')
        alerte = self.request.GET.get('alerte')
        if q:
            qs = qs.filter(ingredient__nom__icontains=q)
        if alerte == 'oui':
            # Filtre en Python (pas de jointure complexe)
            ids = [s.pk for s in qs if s.est_critique()]
            qs = Stock.objects.filter(pk__in=ids).select_related('ingredient')
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        all_stocks = Stock.objects.select_related('ingredient').all()
        ctx['nb_alertes'] = sum(1 for s in all_stocks if s.est_critique())
        return ctx


class MouvementView(StockAccessMixin, View):
    """Enregistrement d'un mouvement de stock (entrée ou sortie)."""
    def get(self, request, pk):
        stock = get_object_or_404(Stock, pk=pk)
        form = MouvementStockForm()
        return self._render(request, stock, form)

    def post(self, request, pk):
        stock = get_object_or_404(Stock, pk=pk)
        form = MouvementStockForm(request.POST)
        if form.is_valid():
            type_m = form.cleaned_data['type_mouvement']
            quantite = form.cleaned_data['quantite']
            motif = form.cleaned_data.get('motif', '')
            try:
                if type_m == 'entree':
                    stock.entrer(quantite, utilisateur=request.user, motif=motif)
                    messages.success(request, f"+{quantite} {stock.ingredient.unite_mesure} ajouté au stock.")
                else:
                    stock.sortir(quantite, utilisateur=request.user, motif=motif)
                    messages.success(request, f"-{quantite} {stock.ingredient.unite_mesure} retiré du stock.")
            except ValueError as e:
                messages.error(request, str(e))
            return redirect('stocks:stock_list')
        return self._render(request, stock, form)

    def _render(self, request, stock, form):
        from django.shortcuts import render
        return render(request, 'stocks/mouvement_form.html', {'stock': stock, 'form': form})


class VariationListView(StockAccessMixin, ListView):
    model = VariationStock
    template_name = 'stocks/variation_list.html'
    context_object_name = 'variations'
    paginate_by = 20

    def get_queryset(self):
        return VariationStock.objects.select_related('stock__ingredient', 'utilisateur').all()


# ─────────────────────────────────────────────────────────────────────────────
# Fournisseurs
# ─────────────────────────────────────────────────────────────────────────────
class FournisseurListView(StockAccessMixin, ListView):
    model = Fournisseur
    template_name = 'stocks/fournisseur_list.html'
    context_object_name = 'fournisseurs'
    paginate_by = 15


class FournisseurCreateView(StockAccessMixin, CreateView):
    model = Fournisseur
    form_class = FournisseurForm
    template_name = 'stocks/fournisseur_form.html'
    success_url = reverse_lazy('stocks:fournisseur_list')

    def form_valid(self, form):
        messages.success(self.request, f"Fournisseur « {form.instance.nom} » créé.")
        return super().form_valid(form)


class FournisseurUpdateView(StockAccessMixin, UpdateView):
    model = Fournisseur
    form_class = FournisseurForm
    template_name = 'stocks/fournisseur_form.html'
    success_url = reverse_lazy('stocks:fournisseur_list')


class FournisseurDeleteView(StockAccessMixin, DeleteView):
    model = Fournisseur
    template_name = 'stocks/fournisseur_confirm_delete.html'
    success_url = reverse_lazy('stocks:fournisseur_list')


# ─────────────────────────────────────────────────────────────────────────────
# Approvisionnements
# ─────────────────────────────────────────────────────────────────────────────
class ApprovListView(StockAccessMixin, ListView):
    model = Approvisionnement
    template_name = 'stocks/approv_list.html'
    context_object_name = 'approvs'
    paginate_by = 15

    def get_queryset(self):
        return Approvisionnement.objects.select_related('fournisseur', 'ingredient', 'gestionnaire').all()


class ApprovCreateView(StockAccessMixin, CreateView):
    model = Approvisionnement
    form_class = ApprovisionnementForm
    template_name = 'stocks/approv_form.html'
    success_url = reverse_lazy('stocks:approv_list')

    def form_valid(self, form):
        form.instance.gestionnaire = self.request.user
        messages.success(self.request, "Commande d'approvisionnement créée.")
        return super().form_valid(form)


class ApprovReceptionView(StockAccessMixin, View):
    """Réception d'un approvisionnement et mise à jour du stock."""
    def post(self, request, pk):
        approv = get_object_or_404(Approvisionnement, pk=pk)
        try:
            approv.receptionner()
            messages.success(request, f"Approvisionnement reçu — stock de {approv.ingredient.nom} mis à jour.")
        except Exception as e:
            messages.error(request, f"Erreur : {e}")
        return redirect('stocks:approv_list')
