"""
commandes/views.py — Vues CBV pour la gestion des commandes, factures et réservations
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, View
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponse, JsonResponse
from django.db import transaction
from django.utils import timezone
from .models import Commande, LigneCommande, Facture, Reservation, Table
from .forms import (CommandeForm, LigneCommandeFormSet, StatutCommandeForm,
                    FactureForm, ReservationForm)


# ─────────────────────────────────────────────────────────────────────────────
# Commandes
# ─────────────────────────────────────────────────────────────────────────────
class CommandeListView(LoginRequiredMixin, ListView):
    model = Commande
    template_name = 'commandes/commande_list.html'
    context_object_name = 'commandes'
    paginate_by = 15

    def get_queryset(self):
        qs = Commande.objects.select_related('serveur', 'table').all()
        statut = self.request.GET.get('statut')
        type_c = self.request.GET.get('type')
        q = self.request.GET.get('q')
        if statut:
            qs = qs.filter(statut=statut)
        if type_c:
            qs = qs.filter(type_commande=type_c)
        if q:
            qs = qs.filter(numero__icontains=q) | qs.filter(nom_client__icontains=q)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['statuts'] = Commande.Statut.choices
        ctx['types'] = Commande.TypeCommande.choices
        ctx['statut_actif'] = self.request.GET.get('statut', '')
        ctx['type_actif'] = self.request.GET.get('type', '')
        return ctx


class CommandeDetailView(LoginRequiredMixin, DetailView):
    model = Commande
    template_name = 'commandes/commande_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['lignes'] = self.object.lignes.select_related('plat').all()
        ctx['statut_form'] = StatutCommandeForm(instance=self.object)
        return ctx


class CommandeCreateView(LoginRequiredMixin, CreateView):
    model = Commande
    form_class = CommandeForm
    template_name = 'commandes/commande_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx['lignes_formset'] = LigneCommandeFormSet(self.request.POST)
        else:
            ctx['lignes_formset'] = LigneCommandeFormSet()
        return ctx

    def form_valid(self, form):
        ctx = self.get_context_data()
        formset = ctx['lignes_formset']

        # Valider le formset AVANT de sauvegarder quoi que ce soit
        if not formset.is_valid():
            # Remettre les erreurs visibles et ne rien sauvegarder
            return self.render_to_response(ctx)

        try:
            with transaction.atomic():
                form.instance.serveur = self.request.user
                self.object = form.save()
                formset.instance = self.object
                instances = formset.save(commit=False)
                for ligne in instances:
                    if not ligne.prix_unitaire:
                        ligne.prix_unitaire = ligne.plat.prix
                    ligne.commande = self.object
                    ligne.save()
                formset.save_m2m()
                self.object.calculer_total()
                # Marquer la table comme occupée
                if self.object.table:
                    self.object.table.reserver()
        except Exception as e:
            form.add_error(None, f"Erreur lors de la création : {e}")
            return self.render_to_response(ctx)

        messages.success(self.request, f"Commande {self.object.numero} créée avec succès.")
        return redirect('commandes:commande_detail', pk=self.object.pk)


class CommandeUpdateStatutView(LoginRequiredMixin, View):
    """Vue AJAX/POST pour changer le statut d'une commande."""
    def post(self, request, pk):
        commande = get_object_or_404(Commande, pk=pk)
        form = StatutCommandeForm(request.POST, instance=commande)
        if form.is_valid():
            form.save()
            if commande.statut == Commande.Statut.SERVI and commande.table:
                commande.table.liberer()
            messages.success(request, f"Statut mis à jour : {commande.get_statut_display()}")
        return redirect('commandes:commande_detail', pk=pk)


class CommandeDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Commande
    template_name = 'commandes/commande_confirm_delete.html'
    success_url = reverse_lazy('commandes:commande_list')

    def test_func(self):
        u = self.request.user
        return u.is_administrateur() or u.is_directeur()


# ─────────────────────────────────────────────────────────────────────────────
# Factures & Paiement
# ─────────────────────────────────────────────────────────────────────────────
class FactureCreateView(LoginRequiredMixin, View):
    """Génère et enregistre la facture d'une commande."""
    def get(self, request, commande_pk):
        commande = get_object_or_404(Commande, pk=commande_pk)
        # Vérifier si une facture existe déjà
        facture_existante = commande.factures.filter(statut='paye').first()
        if facture_existante:
            messages.warning(request, "Une facture payée existe déjà pour cette commande.")
            return redirect('commandes:commande_detail', pk=commande_pk)
        form = FactureForm()
        return render(request, 'commandes/facture_form.html', {'commande': commande, 'form': form})

    def post(self, request, commande_pk):
        commande = get_object_or_404(Commande, pk=commande_pk)
        form = FactureForm(request.POST)
        if form.is_valid():
            facture = Facture.objects.create(
                commande=commande,
                montant=commande.montant_total,
                mode_paiement=form.cleaned_data['mode_paiement'],
                notes=form.cleaned_data.get('notes', ''),
            )
            facture.enregistrer_paiement(form.cleaned_data['mode_paiement'])
            commande.changer_statut(Commande.Statut.SERVI)
            messages.success(request, f"Facture {facture.numero_facture} enregistrée et paiement validé.")
            return redirect('commandes:facture_detail', pk=facture.pk)
        return render(request, 'commandes/facture_form.html', {'commande': commande, 'form': form})


class FactureDetailView(LoginRequiredMixin, DetailView):
    model = Facture
    template_name = 'commandes/facture_detail.html'


class FactureListView(LoginRequiredMixin, ListView):
    model = Facture
    template_name = 'commandes/facture_list.html'
    context_object_name = 'factures'
    paginate_by = 15

    def get_queryset(self):
        qs = Facture.objects.select_related('commande').all()
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs


class FacturePDFView(LoginRequiredMixin, View):
    """Génère la facture en PDF avec ReportLab."""
    def get(self, request, pk):
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import cm
        import io

        facture = get_object_or_404(Facture, pk=pk)
        commande = facture.commande
        lignes = commande.lignes.select_related('plat').all()

        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=A4)
        w, h = A4

        # En-tête
        p.setFont("Helvetica-Bold", 18)
        p.drawString(2*cm, h - 2*cm, "🍽 RESTAURANT ENSPY")
        p.setFont("Helvetica", 12)
        p.drawString(2*cm, h - 2.8*cm, f"FACTURE N° {facture.numero_facture}")
        p.drawString(2*cm, h - 3.4*cm, f"Date : {facture.date_emission.strftime('%d/%m/%Y %H:%M')}")
        p.drawString(2*cm, h - 4*cm, f"Commande : {commande.numero}")
        p.drawString(2*cm, h - 4.6*cm, f"Client : {commande.nom_client or 'Client comptoir'}")

        # Tableau des lignes
        y = h - 6*cm
        p.setFont("Helvetica-Bold", 11)
        p.drawString(2*cm, y, "Article")
        p.drawString(11*cm, y, "Qté")
        p.drawString(14*cm, y, "P.U.")
        p.drawString(17*cm, y, "Total")
        y -= 0.5*cm
        p.line(2*cm, y, 19*cm, y)
        y -= 0.6*cm

        p.setFont("Helvetica", 10)
        for ligne in lignes:
            p.drawString(2*cm, y, str(ligne.plat.nom)[:40])
            p.drawString(11*cm, y, str(ligne.quantite))
            p.drawString(14*cm, y, f"{ligne.prix_unitaire} FCFA")
            p.drawString(17*cm, y, f"{ligne.sous_total()} FCFA")
            y -= 0.6*cm

        # Total
        y -= 0.4*cm
        p.line(2*cm, y, 19*cm, y)
        y -= 0.7*cm
        p.setFont("Helvetica-Bold", 12)
        p.drawString(14*cm, y, f"TOTAL : {facture.montant} FCFA")
        y -= 0.8*cm
        p.setFont("Helvetica", 11)
        p.drawString(14*cm, y, f"Mode : {facture.get_mode_paiement_display()}")
        y -= 1.5*cm
        p.drawString(2*cm, y, "Merci de votre visite !")

        p.showPage()
        p.save()
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf',
                            headers={'Content-Disposition': f'inline; filename="facture_{facture.numero_facture}.pdf"'})


# ─────────────────────────────────────────────────────────────────────────────
# Réservations
# ─────────────────────────────────────────────────────────────────────────────
class ReservationListView(LoginRequiredMixin, ListView):
    model = Reservation
    template_name = 'commandes/reservation_list.html'
    context_object_name = 'reservations'
    paginate_by = 15


class ReservationCreateView(LoginRequiredMixin, CreateView):
    model = Reservation
    form_class = ReservationForm
    template_name = 'commandes/reservation_form.html'
    success_url = reverse_lazy('commandes:reservation_list')

    def form_valid(self, form):
        form.instance.serveur = self.request.user
        messages.success(self.request, "Réservation créée avec succès.")
        return super().form_valid(form)


class ReservationUpdateView(LoginRequiredMixin, UpdateView):
    model = Reservation
    form_class = ReservationForm
    template_name = 'commandes/reservation_form.html'
    success_url = reverse_lazy('commandes:reservation_list')


class ReservationDeleteView(LoginRequiredMixin, DeleteView):
    model = Reservation
    template_name = 'commandes/reservation_confirm_delete.html'
    success_url = reverse_lazy('commandes:reservation_list')


# ─────────────────────────────────────────────────────────────────────────────
# Tables
# ─────────────────────────────────────────────────────────────────────────────
class TableListView(LoginRequiredMixin, ListView):
    model = Table
    template_name = 'commandes/table_list.html'
    context_object_name = 'tables'
