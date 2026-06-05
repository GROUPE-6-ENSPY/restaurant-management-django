"""
client/views.py — Vues de l'espace client (inscription, menu, panier, commandes, réservations)
"""
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import TemplateView, ListView, View
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.http import HttpResponse
from django.db import transaction
import datetime
import json

from .forms import ClientRegistrationForm, ClientLoginForm, ClientReservationForm, ClientPaymentForm
from produits.models import Plat, Categorie
from commandes.models import Commande, LigneCommande, Facture, Reservation, Table


class ClientRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin : seuls les clients connectés peuvent accéder."""
    login_url = '/client/login/'

    def test_func(self):
        from accounts.models import Role
        return self.request.user.role == Role.CLIENT


# ─────────────────────────────────────────────────────────────────────────────
# Inscription / Connexion
# ─────────────────────────────────────────────────────────────────────────────
class ClientRegisterView(View):
    """Inscription d'un nouveau client."""
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('client:dashboard')
        form = ClientRegistrationForm()
        return render(request, 'client/register.html', {'form': form})

    def post(self, request):
        form = ClientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bienvenue {user.first_name} ! Votre compte a été créé.')
            return redirect('client:dashboard')
        return render(request, 'client/register.html', {'form': form})


class ClientLoginView(View):
    """Connexion client."""
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('client:dashboard')
        form = ClientLoginForm()
        return render(request, 'client/login.html', {'form': form})

    def post(self, request):
        form = ClientLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bon retour, {user.first_name} !')
                return redirect('client:dashboard')
            else:
                messages.error(request, 'Identifiants incorrects.')
        return render(request, 'client/login.html', {'form': form})


class ClientLogoutView(View):
    """Déconnexion client."""
    def post(self, request):
        logout(request)
        return redirect('landing')

    def get(self, request):
        logout(request)
        return redirect('landing')


# ─────────────────────────────────────────────────────────────────────────────
# Menu en ligne
# ─────────────────────────────────────────────────────────────────────────────
class MenuView(TemplateView):
    """Page du menu — accessible à tous (pas besoin d'être connecté)."""
    template_name = 'client/menu.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        categories = Categorie.objects.prefetch_related('plats').all()
        ctx['categories'] = categories
        ctx['plats'] = Plat.objects.filter(disponible=True).select_related('categorie')
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Panier (session-based)
# ─────────────────────────────────────────────────────────────────────────────
def _get_cart(request):
    """Récupère le panier depuis la session."""
    return request.session.get('cart', {})


def _save_cart(request, cart):
    """Sauvegarde le panier dans la session."""
    request.session['cart'] = cart
    request.session.modified = True


class AddToCartView(View):
    """Ajouter un plat au panier."""
    def post(self, request, plat_id):
        plat = get_object_or_404(Plat, pk=plat_id, disponible=True)
        cart = _get_cart(request)
        key = str(plat_id)
        if key in cart:
            cart[key]['quantity'] += 1
        else:
            cart[key] = {
                'name': plat.nom,
                'price': float(plat.prix),
                'quantity': 1,
                'image': plat.image.url if plat.image else '',
            }
        _save_cart(request, cart)
        messages.success(request, f'{plat.nom} ajouté au panier.')
        return redirect(request.META.get('HTTP_REFERER', 'client:menu'))


class UpdateCartView(View):
    """Modifier la quantité ou supprimer un article du panier."""
    def post(self, request, plat_id):
        cart = _get_cart(request)
        key = str(plat_id)
        action = request.POST.get('action', 'remove')

        if key in cart:
            if action == 'increase':
                cart[key]['quantity'] += 1
            elif action == 'decrease':
                cart[key]['quantity'] -= 1
                if cart[key]['quantity'] <= 0:
                    del cart[key]
            elif action == 'remove':
                del cart[key]

        _save_cart(request, cart)
        return redirect('client:cart')


class CartView(TemplateView):
    """Page du panier."""
    template_name = 'client/cart.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        cart = _get_cart(self.request)
        items = []
        total = 0
        for plat_id, item in cart.items():
            subtotal = item['price'] * item['quantity']
            items.append({
                'id': plat_id,
                'name': item['name'],
                'price': item['price'],
                'quantity': item['quantity'],
                'subtotal': subtotal,
                'image': item.get('image', ''),
            })
            total += subtotal
        ctx['cart_items'] = items
        ctx['cart_total'] = total
        ctx['cart_count'] = sum(i['quantity'] for i in items)
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Passer commande
# ─────────────────────────────────────────────────────────────────────────────
class PlaceOrderView(View):
    """Créer une commande à partir du panier."""
    def post(self, request):
        if not request.user.is_authenticated:
            messages.warning(request, 'Veuillez vous connecter pour commander.')
            return redirect('client:login')

        cart = _get_cart(request)
        if not cart:
            messages.warning(request, 'Votre panier est vide.')
            return redirect('client:menu')

        try:
            with transaction.atomic():
                commande = Commande.objects.create(
                    type_commande=Commande.TypeCommande.A_EMPORTER,
                    nom_client=request.user.get_full_name(),
                    statut=Commande.Statut.EN_ATTENTE,
                )
                for plat_id, item in cart.items():
                    plat = Plat.objects.get(pk=int(plat_id))
                    LigneCommande.objects.create(
                        commande=commande,
                        plat=plat,
                        quantite=item['quantity'],
                        prix_unitaire=plat.prix,
                    )
                commande.calculer_total()

            # Clear cart
            request.session['cart'] = {}
            request.session.modified = True

            messages.success(request, f'Commande {commande.numero} créée avec succès !')
            return redirect('client:order_tracking', pk=commande.pk)
        except Exception as e:
            messages.error(request, f'Erreur lors de la commande : {e}')
            return redirect('client:cart')


# ─────────────────────────────────────────────────────────────────────────────
# Suivi de commande
# ─────────────────────────────────────────────────────────────────────────────
class OrderTrackingView(TemplateView):
    """Page de suivi d'une commande."""
    template_name = 'client/order_tracking.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        commande = get_object_or_404(Commande, pk=kwargs['pk'])
        ctx['commande'] = commande
        ctx['lignes'] = commande.lignes.select_related('plat').all()

        # Status steps for progress bar
        statuses = ['en_attente', 'en_preparation', 'pret', 'servi']
        status_labels = {
            'en_attente': 'En attente',
            'en_preparation': 'En préparation',
            'pret': 'Prêt',
            'servi': 'Servi / Livré',
        }
        current_idx = statuses.index(commande.statut) if commande.statut in statuses else 0
        ctx['status_steps'] = [
            {'key': s, 'label': status_labels[s], 'done': i <= current_idx, 'current': i == current_idx}
            for i, s in enumerate(statuses)
        ]
        return ctx


class OrderStatusAPIView(View):
    """API JSON pour le polling du statut de commande."""
    def get(self, request, pk):
        commande = get_object_or_404(Commande, pk=pk)
        from django.http import JsonResponse
        return JsonResponse({
            'statut': commande.statut,
            'statut_display': commande.get_statut_display(),
        })


# ─────────────────────────────────────────────────────────────────────────────
# Historique commandes & factures
# ─────────────────────────────────────────────────────────────────────────────
class OrderHistoryView(ClientRequiredMixin, TemplateView):
    """Historique des commandes du client."""
    template_name = 'client/order_history.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        name = self.request.user.get_full_name()
        ctx['commandes'] = Commande.objects.filter(
            nom_client=name
        ).prefetch_related('factures').order_by('-date_commande')
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Paiement & Facture
# ─────────────────────────────────────────────────────────────────────────────
class ClientPaymentView(ClientRequiredMixin, View):
    """Page de paiement pour une commande."""
    def get(self, request, pk):
        commande = get_object_or_404(Commande, pk=pk)
        if commande.est_payee():
            messages.info(request, 'Cette commande est déjà payée.')
            return redirect('client:order_history')
        form = ClientPaymentForm()
        return render(request, 'client/payment.html', {
            'commande': commande,
            'lignes': commande.lignes.select_related('plat').all(),
            'form': form,
        })

    def post(self, request, pk):
        commande = get_object_or_404(Commande, pk=pk)
        form = ClientPaymentForm(request.POST)
        if form.is_valid():
            facture = Facture.objects.create(
                commande=commande,
                montant=commande.montant_total,
                mode_paiement=form.cleaned_data['mode_paiement'],
            )
            facture.enregistrer_paiement(form.cleaned_data['mode_paiement'])
            messages.success(request, f'Paiement validé ! Facture {facture.numero_facture} générée.')
            return redirect('client:invoice_pdf', pk=facture.pk)
        return render(request, 'client/payment.html', {
            'commande': commande,
            'lignes': commande.lignes.select_related('plat').all(),
            'form': form,
        })


class ClientInvoicePDFView(View):
    """Télécharger la facture PDF."""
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

        # Header
        p.setFont("Helvetica-Bold", 20)
        p.drawString(2*cm, h - 2.5*cm, "RESTAURANT ENSPY")
        p.setFont("Helvetica", 10)
        p.drawString(2*cm, h - 3.2*cm, "Cuisine Africaine Authentique — Yaoundé, Cameroun")

        p.setFont("Helvetica-Bold", 14)
        p.drawString(2*cm, h - 4.5*cm, f"FACTURE N° {facture.numero_facture}")

        p.setFont("Helvetica", 11)
        p.drawString(2*cm, h - 5.3*cm, f"Date : {facture.date_emission.strftime('%d/%m/%Y %H:%M')}")
        p.drawString(2*cm, h - 5.9*cm, f"Commande : {commande.numero}")
        p.drawString(2*cm, h - 6.5*cm, f"Client : {commande.nom_client or 'Client'}")
        p.drawString(2*cm, h - 7.1*cm, f"Mode de paiement : {facture.get_mode_paiement_display()}")

        # Table header
        y = h - 8.5*cm
        p.setFont("Helvetica-Bold", 11)
        p.drawString(2*cm, y, "Article")
        p.drawString(11*cm, y, "Qté")
        p.drawString(13.5*cm, y, "P.U. (FCFA)")
        p.drawString(17*cm, y, "Total")
        y -= 0.4*cm
        p.line(2*cm, y, 19*cm, y)
        y -= 0.6*cm

        p.setFont("Helvetica", 10)
        for ligne in lignes:
            p.drawString(2*cm, y, str(ligne.plat.nom)[:40])
            p.drawString(11*cm, y, str(ligne.quantite))
            p.drawString(13.5*cm, y, f"{ligne.prix_unitaire:,.0f}")
            p.drawString(17*cm, y, f"{ligne.sous_total():,.0f}")
            y -= 0.6*cm

        # Total
        y -= 0.3*cm
        p.line(2*cm, y, 19*cm, y)
        y -= 0.7*cm
        p.setFont("Helvetica-Bold", 13)
        p.drawString(13.5*cm, y, f"TOTAL : {facture.montant:,.0f} FCFA")
        y -= 1*cm
        p.setFont("Helvetica", 11)
        p.drawString(2*cm, y, f"Statut : {facture.get_statut_display()}")
        y -= 1.5*cm
        p.setFont("Helvetica-Oblique", 10)
        p.drawString(2*cm, y, "Merci pour votre visite ! — Restaurant ENSPY, Groupe 6")

        p.showPage()
        p.save()
        buffer.seek(0)
        return HttpResponse(
            buffer, content_type='application/pdf',
            headers={'Content-Disposition': f'inline; filename="facture_{facture.numero_facture}.pdf"'}
        )


# ─────────────────────────────────────────────────────────────────────────────
# Réservations client
# ─────────────────────────────────────────────────────────────────────────────
class ClientReservationCreateView(View):
    """Formulaire de réservation pour les clients."""
    def get(self, request):
        if not request.user.is_authenticated:
            messages.warning(request, 'Veuillez vous connecter pour réserver.')
            return redirect('client:login')
        form = ClientReservationForm()
        return render(request, 'client/reservation_form.html', {'form': form})

    def post(self, request):
        if not request.user.is_authenticated:
            return redirect('client:login')
        form = ClientReservationForm(request.POST)
        if form.is_valid():
            date = form.cleaned_data['date']
            heure = form.cleaned_data['heure']
            nb = form.cleaned_data['nb_personnes']
            notes = form.cleaned_data.get('notes', '')

            dt = datetime.datetime.combine(date, heure)
            dt = timezone.make_aware(dt) if timezone.is_naive(dt) else dt

            # Find a suitable table
            table = Table.objects.filter(
                est_occupee=False, capacite__gte=nb
            ).order_by('capacite').first()

            if not table:
                messages.error(request, "Désolé, aucune table disponible pour ce nombre de personnes.")
                return render(request, 'client/reservation_form.html', {'form': form})

            reservation = Reservation.objects.create(
                nom_client=request.user.get_full_name(),
                telephone_client=getattr(request.user, 'telephone', ''),
                table=table,
                date_reservation=dt,
                nb_personnes=nb,
                notes=notes,
                statut=Reservation.Statut.EN_ATTENTE,
            )
            messages.success(request, f'Réservation confirmée ! Table {table.numero} le {date} à {heure}.')
            return redirect('client:reservation_confirm', pk=reservation.pk)
        return render(request, 'client/reservation_form.html', {'form': form})


class ClientReservationConfirmView(TemplateView):
    """Page de confirmation de réservation."""
    template_name = 'client/reservation_confirm.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['reservation'] = get_object_or_404(Reservation, pk=kwargs['pk'])
        return ctx


class ClientReservationListView(ClientRequiredMixin, TemplateView):
    """Historique des réservations du client."""
    template_name = 'client/reservation_list.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        name = self.request.user.get_full_name()
        ctx['reservations'] = Reservation.objects.filter(
            nom_client=name
        ).order_by('-date_reservation')
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Tableau de bord client
# ─────────────────────────────────────────────────────────────────────────────
class ClientDashboardView(ClientRequiredMixin, TemplateView):
    """Mon espace — résumé de l'activité du client."""
    template_name = 'client/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        name = self.request.user.get_full_name()

        # Recent orders
        commandes = Commande.objects.filter(nom_client=name).order_by('-date_commande')
        ctx['commandes_recentes'] = commandes[:5]
        ctx['nb_commandes'] = commandes.count()

        # Upcoming reservations
        now = timezone.now()
        reservations = Reservation.objects.filter(
            nom_client=name, date_reservation__gte=now
        ).exclude(statut='annulee').order_by('date_reservation')
        ctx['reservations_venir'] = reservations[:5]
        ctx['nb_reservations'] = reservations.count()

        # Invoices
        factures = Facture.objects.filter(
            commande__nom_client=name
        ).order_by('-date_emission')
        ctx['factures_recentes'] = factures[:5]
        ctx['nb_factures'] = factures.count()

        # Cart count
        cart = _get_cart(self.request)
        ctx['cart_count'] = sum(item['quantity'] for item in cart.values()) if cart else 0

        return ctx
