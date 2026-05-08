"""
produits/views.py — Vues CBV pour la gestion des produits, recettes et menus
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.db import transaction
from .models import Plat, Recette, Menu, Ingredient, Categorie
from .forms import PlatForm, RecetteForm, MenuForm, IngredientForm, CompositionFormSet


# ─────────────────────────────────────────────────────────────────────────────
# Mixin cuisine
# ─────────────────────────────────────────────────────────────────────────────
class CuisineAccessMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        return u.is_administrateur() or u.is_chef_cuisinier() or u.is_directeur()

    def handle_no_permission(self):
        messages.error(self.request, "Accès refusé : rôle insuffisant.")
        return redirect('dashboard:index')


# ─────────────────────────────────────────────────────────────────────────────
# Plats
# ─────────────────────────────────────────────────────────────────────────────
class PlatListView(LoginRequiredMixin, ListView):
    model = Plat
    template_name = 'produits/plat_list.html'
    context_object_name = 'plats'
    paginate_by = 12

    def get_queryset(self):
        qs = Plat.objects.select_related('categorie', 'recette').all()
        q = self.request.GET.get('q')
        cat = self.request.GET.get('categorie')
        dispo = self.request.GET.get('disponible')
        if q:
            qs = qs.filter(nom__icontains=q)
        if cat:
            qs = qs.filter(categorie_id=cat)
        if dispo == 'oui':
            qs = qs.filter(disponible=True)
        elif dispo == 'non':
            qs = qs.filter(disponible=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = Categorie.objects.all()
        ctx['search'] = self.request.GET.get('q', '')
        return ctx


class PlatDetailView(LoginRequiredMixin, DetailView):
    model = Plat
    template_name = 'produits/plat_detail.html'


class PlatCreateView(CuisineAccessMixin, CreateView):
    model = Plat
    form_class = PlatForm
    template_name = 'produits/plat_form.html'
    success_url = reverse_lazy('produits:plat_list')

    def form_valid(self, form):
        messages.success(self.request, f"Plat « {form.instance.nom} » créé avec succès.")
        return super().form_valid(form)


class PlatUpdateView(CuisineAccessMixin, UpdateView):
    model = Plat
    form_class = PlatForm
    template_name = 'produits/plat_form.html'
    success_url = reverse_lazy('produits:plat_list')

    def form_valid(self, form):
        messages.success(self.request, f"Plat « {form.instance.nom} » modifié.")
        return super().form_valid(form)


class PlatDeleteView(CuisineAccessMixin, DeleteView):
    model = Plat
    template_name = 'produits/plat_confirm_delete.html'
    success_url = reverse_lazy('produits:plat_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Plat supprimé.")
        return super().delete(request, *args, **kwargs)


# ─────────────────────────────────────────────────────────────────────────────
# Recettes
# ─────────────────────────────────────────────────────────────────────────────
class RecetteListView(LoginRequiredMixin, ListView):
    model = Recette
    template_name = 'produits/recette_list.html'
    context_object_name = 'recettes'
    paginate_by = 10

    def get_queryset(self):
        qs = Recette.objects.prefetch_related('ingredients').all()
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(nom__icontains=q)
        return qs


class RecetteDetailView(LoginRequiredMixin, DetailView):
    model = Recette
    template_name = 'produits/recette_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['compositions'] = self.object.compositionrecette_set.select_related('ingredient').all()
        return ctx


class RecetteCreateView(CuisineAccessMixin, CreateView):
    model = Recette
    form_class = RecetteForm
    template_name = 'produits/recette_form.html'
    success_url = reverse_lazy('produits:recette_list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx['formset'] = CompositionFormSet(self.request.POST)
        else:
            ctx['formset'] = CompositionFormSet()
        return ctx

    def form_valid(self, form):
        ctx = self.get_context_data()
        formset = ctx['formset']
        with transaction.atomic():
            form.instance.createur = self.request.user
            self.object = form.save()
            if formset.is_valid():
                formset.instance = self.object
                formset.save()
            else:
                return self.form_invalid(form)
        messages.success(self.request, f"Recette « {self.object.nom} » créée.")
        return redirect(self.success_url)


class RecetteUpdateView(CuisineAccessMixin, UpdateView):
    model = Recette
    form_class = RecetteForm
    template_name = 'produits/recette_form.html'
    success_url = reverse_lazy('produits:recette_list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx['formset'] = CompositionFormSet(self.request.POST, instance=self.object)
        else:
            ctx['formset'] = CompositionFormSet(instance=self.object)
        return ctx

    def form_valid(self, form):
        ctx = self.get_context_data()
        formset = ctx['formset']
        with transaction.atomic():
            self.object = form.save()
            if formset.is_valid():
                formset.instance = self.object
                formset.save()
            else:
                return self.form_invalid(form)
        messages.success(self.request, f"Recette « {self.object.nom} » modifiée.")
        return redirect(self.success_url)


class RecetteDeleteView(CuisineAccessMixin, DeleteView):
    model = Recette
    template_name = 'produits/recette_confirm_delete.html'
    success_url = reverse_lazy('produits:recette_list')


# ─────────────────────────────────────────────────────────────────────────────
# Ingrédients
# ─────────────────────────────────────────────────────────────────────────────
class IngredientListView(LoginRequiredMixin, ListView):
    model = Ingredient
    template_name = 'produits/ingredient_list.html'
    context_object_name = 'ingredients'
    paginate_by = 15

    def get_queryset(self):
        qs = Ingredient.objects.prefetch_related('stock').all()
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(nom__icontains=q)
        return qs


class IngredientCreateView(CuisineAccessMixin, CreateView):
    model = Ingredient
    form_class = IngredientForm
    template_name = 'produits/ingredient_form.html'
    success_url = reverse_lazy('produits:ingredient_list')

    def form_valid(self, form):
        from stocks.models import Stock
        response = super().form_valid(form)
        Stock.objects.get_or_create(ingredient=self.object)
        messages.success(self.request, f"Ingrédient « {self.object.nom} » créé avec son stock.")
        return response


class IngredientUpdateView(CuisineAccessMixin, UpdateView):
    model = Ingredient
    form_class = IngredientForm
    template_name = 'produits/ingredient_form.html'
    success_url = reverse_lazy('produits:ingredient_list')


class IngredientDeleteView(CuisineAccessMixin, DeleteView):
    model = Ingredient
    template_name = 'produits/ingredient_confirm_delete.html'
    success_url = reverse_lazy('produits:ingredient_list')


# ─────────────────────────────────────────────────────────────────────────────
# Menus
# ─────────────────────────────────────────────────────────────────────────────
class MenuListView(LoginRequiredMixin, ListView):
    model = Menu
    template_name = 'produits/menu_list.html'
    context_object_name = 'menus'
    paginate_by = 10


class MenuCreateView(CuisineAccessMixin, CreateView):
    model = Menu
    form_class = MenuForm
    template_name = 'produits/menu_form.html'
    success_url = reverse_lazy('produits:menu_list')

    def form_valid(self, form):
        form.instance.createur = self.request.user
        messages.success(self.request, "Menu créé.")
        return super().form_valid(form)


class MenuUpdateView(CuisineAccessMixin, UpdateView):
    model = Menu
    form_class = MenuForm
    template_name = 'produits/menu_form.html'
    success_url = reverse_lazy('produits:menu_list')


class MenuDeleteView(CuisineAccessMixin, DeleteView):
    model = Menu
    template_name = 'produits/menu_confirm_delete.html'
    success_url = reverse_lazy('produits:menu_list')
