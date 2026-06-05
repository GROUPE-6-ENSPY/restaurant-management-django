"""
dashboard/views.py — Tableau de bord avec dispatch par rôle
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, RedirectView
from django.db.models import Sum, Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from django.urls import reverse_lazy
import json


def _get_role_dashboard_url(user):
    """Retourne l'URL du dashboard selon le rôle."""
    from accounts.models import Role
    from django.urls import reverse
    mapping = {
        Role.ADMINISTRATEUR:     reverse('dashboard:admin'),
        Role.DIRECTEUR:          reverse('dashboard:directeur'),
        Role.CHEF_CUISINIER:     reverse('dashboard:chef'),
        Role.CUISINIER:          reverse('dashboard:cuisinier'),
        Role.SERVEUR:            reverse('dashboard:serveur'),
        Role.GESTIONNAIRE_STOCK: reverse('dashboard:stock'),
        Role.LIVREUR:            reverse('dashboard:livreur'),
    }
    return mapping.get(user.role, reverse('dashboard:admin'))


class DashboardDispatchView(LoginRequiredMixin, RedirectView):
    """Dispatch vers le bon dashboard selon le rôle de l'utilisateur."""
    def get_redirect_url(self, *args, **kwargs):
        return _get_role_dashboard_url(self.request.user)


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Administrateur
# ─────────────────────────────────────────────────────────────────────────────
class DashboardAdminView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/admin.html'

    def test_func(self):
        from accounts.models import Role
        return self.request.user.role in (Role.ADMINISTRATEUR,) or self.request.user.is_superuser

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from commandes.models import Commande, Facture, LigneCommande, Reservation, Table
        from stocks.models import Stock
        from accounts.models import CustomUser, Role
        from django.db.models.functions import TruncDate, TruncWeek, TruncMonth

        now = timezone.now()
        debut_mois = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        # ── KPI Cards ──────────────────────────────────────────────
        ctx['nb_utilisateurs'] = CustomUser.objects.count()
        ctx['nb_actifs'] = CustomUser.objects.filter(is_active=True).count()
        ctx['nb_commandes_jour'] = Commande.objects.filter(
            date_commande__date=now.date()
        ).count()

        # Today's revenue
        ca_jour = Facture.objects.filter(
            statut='paye', date_emission__date=now.date()
        ).aggregate(total=Sum('montant'))['total'] or 0
        ctx['ca_jour'] = ca_jour

        # Monthly revenue
        factures_mois = Facture.objects.filter(statut='paye', date_emission__gte=debut_mois)
        ctx['ca_mois'] = factures_mois.aggregate(total=Sum('montant'))['total'] or 0

        # Pending reservations
        ctx['nb_reservations_attente'] = Reservation.objects.filter(
            statut='en_attente'
        ).count()

        # Table occupancy
        total_tables = Table.objects.count()
        tables_occupees = Table.objects.filter(est_occupee=True).count()
        ctx['total_tables'] = total_tables
        ctx['tables_occupees'] = tables_occupees
        ctx['tables_libres'] = total_tables - tables_occupees
        ctx['taux_occupation'] = round(
            (tables_occupees / total_tables * 100) if total_tables > 0 else 0
        )

        # ── Chart 1: Revenue over time (daily — last 30 days) ────
        trente_jours = now - timezone.timedelta(days=30)
        ca_daily = (
            Facture.objects.filter(statut='paye', date_emission__gte=trente_jours)
            .annotate(jour=TruncDate('date_emission'))
            .values('jour')
            .annotate(total=Sum('montant'))
            .order_by('jour')
        )
        ctx['ca_daily_labels'] = json.dumps([str(r['jour']) for r in ca_daily])
        ctx['ca_daily_data'] = json.dumps([float(r['total']) for r in ca_daily])

        # Revenue weekly (last 12 weeks) — grouped in Python to avoid MySQL TZ issues
        douze_semaines = now - timezone.timedelta(weeks=12)
        ca_daily_12w = (
            Facture.objects.filter(
                statut='paye', date_emission__gte=douze_semaines, date_emission__isnull=False
            )
            .annotate(jour=TruncDate('date_emission'))
            .values('jour')
            .annotate(total=Sum('montant'))
            .order_by('jour')
        )
        from collections import defaultdict
        weekly_buckets = defaultdict(float)
        for r in ca_daily_12w:
            if r['jour'] is None:
                continue
            week_start = r['jour'] - timezone.timedelta(days=r['jour'].weekday())
            weekly_buckets[str(week_start)] += float(r['total'] or 0)
        weekly_sorted = sorted(weekly_buckets.items())
        ctx['ca_weekly_labels'] = json.dumps([w[0] for w in weekly_sorted])
        ctx['ca_weekly_data'] = json.dumps([w[1] for w in weekly_sorted])

        # Revenue monthly (last 6 months) — grouped in Python
        six_mois = now - timezone.timedelta(days=180)
        ca_daily_6m = (
            Facture.objects.filter(
                statut='paye', date_emission__gte=six_mois, date_emission__isnull=False
            )
            .annotate(jour=TruncDate('date_emission'))
            .values('jour')
            .annotate(total=Sum('montant'))
            .order_by('jour')
        )
        monthly_buckets = defaultdict(float)
        for r in ca_daily_6m:
            if r['jour'] is None:
                continue
            month_key = r['jour'].strftime('%Y-%m')
            monthly_buckets[month_key] += float(r['total'] or 0)
        monthly_sorted = sorted(monthly_buckets.items())
        ctx['ca_monthly_labels'] = json.dumps([m[0] for m in monthly_sorted])
        ctx['ca_monthly_data'] = json.dumps([m[1] for m in monthly_sorted])

        # ── Chart 2: Orders by day (last 30 days) ───────────────
        cmd_par_jour = (
            Commande.objects.filter(date_commande__gte=trente_jours)
            .annotate(jour=TruncDate('date_commande'))
            .values('jour')
            .annotate(count=Count('id'))
            .order_by('jour')
        )
        ctx['cmd_jour_labels'] = json.dumps([str(r['jour']) for r in cmd_par_jour])
        ctx['cmd_jour_data'] = json.dumps([r['count'] for r in cmd_par_jour])

        # ── Chart 3: Top 5 most ordered dishes ──────────────────
        top_plats = (
            LigneCommande.objects.values('plat__nom')
            .annotate(total_qte=Sum('quantite'))
            .order_by('-total_qte')[:5]
        )
        ctx['top_plats_labels'] = json.dumps([p['plat__nom'] for p in top_plats])
        ctx['top_plats_data'] = json.dumps([p['total_qte'] for p in top_plats])

        # ── Chart 4: Table occupancy (donut) ────────────────────
        ctx['table_occ_labels'] = json.dumps(['Occupées', 'Libres'])
        ctx['table_occ_data'] = json.dumps([tables_occupees, total_tables - tables_occupees])

        # ── Existing data ──────────────────────────────────────────
        ctx['utilisateurs_recents'] = CustomUser.objects.order_by('-date_joined')[:5]
        ctx['utilisateurs_par_role'] = [
            {'role': r[1], 'count': CustomUser.objects.filter(role=r[0]).count()}
            for r in Role.choices
        ]

        all_stocks = list(Stock.objects.select_related('ingredient').all())
        ctx['nb_stocks_critiques'] = len([s for s in all_stocks if s.est_critique()])

        # Recent orders
        ctx['dernieres_commandes'] = Commande.objects.select_related(
            'serveur', 'table'
        ).order_by('-date_commande')[:8]

        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Directeur
# ─────────────────────────────────────────────────────────────────────────────
class DashboardDirecteurView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/directeur.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from commandes.models import Commande, Facture, LigneCommande
        from stocks.models import Stock
        from accounts.models import CustomUser

        now = timezone.now()
        debut_mois = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        factures_mois = Facture.objects.filter(statut='paye', date_emission__gte=debut_mois)
        ctx['ca_mois'] = factures_mois.aggregate(total=Sum('montant'))['total'] or 0
        ctx['nb_commandes_mois'] = Commande.objects.filter(date_commande__gte=debut_mois).count()
        ctx['nb_commandes_en_attente'] = Commande.objects.filter(statut='en_attente').count()
        ctx['nb_commandes_en_preparation'] = Commande.objects.filter(statut='en_preparation').count()

        # Graphique CA 30 jours
        trente_jours = now - timezone.timedelta(days=30)
        ca_par_jour = (
            Facture.objects.filter(statut='paye', date_emission__gte=trente_jours)
            .annotate(jour=TruncDate('date_emission'))
            .values('jour')
            .annotate(total=Sum('montant'))
            .order_by('jour')
        )
        ctx['ca_labels'] = json.dumps([str(r['jour']) for r in ca_par_jour])
        ctx['ca_data'] = json.dumps([float(r['total']) for r in ca_par_jour])

        # Commandes par statut
        statuts_qs = Commande.objects.values('statut').annotate(count=Count('id'))
        ctx['statut_labels'] = json.dumps([s['statut'] for s in statuts_qs])
        ctx['statut_data'] = json.dumps([s['count'] for s in statuts_qs])

        # Top 5 plats
        top_plats = (
            LigneCommande.objects.values('plat__nom')
            .annotate(total_qte=Sum('quantite'))
            .order_by('-total_qte')[:5]
        )
        ctx['top_plats_labels'] = json.dumps([p['plat__nom'] for p in top_plats])
        ctx['top_plats_data'] = json.dumps([p['total_qte'] for p in top_plats])

        # Stocks critiques
        all_stocks = list(Stock.objects.select_related('ingredient').all())
        ctx['stocks_critiques'] = [s for s in all_stocks if s.est_critique()]
        ctx['nb_stocks_critiques'] = len(ctx['stocks_critiques'])

        ctx['dernieres_commandes'] = Commande.objects.select_related(
            'serveur', 'table'
        ).order_by('-date_commande')[:8]

        ctx['nb_employes'] = CustomUser.objects.filter(is_active=True).count()
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Chef Cuisinier
# ─────────────────────────────────────────────────────────────────────────────
class DashboardChefView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/chef.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from commandes.models import Commande
        from accounts.models import CustomUser, Role

        ctx['commandes_cuisine'] = Commande.objects.filter(
            statut__in=['en_attente', 'en_preparation']
        ).select_related('serveur', 'table').order_by('date_commande')[:15]

        ctx['nb_en_attente'] = Commande.objects.filter(statut='en_attente').count()
        ctx['nb_en_preparation'] = Commande.objects.filter(statut='en_preparation').count()
        ctx['nb_prets'] = Commande.objects.filter(statut='pret').count()

        cuisiniers = CustomUser.objects.filter(role=Role.CUISINIER, is_active=True)
        ctx['cuisiniers'] = cuisiniers
        ctx['nb_cuisiniers'] = cuisiniers.count()

        # Tâches cuisine (si le module existe)
        try:
            from cuisine.models import TacheCuisine
            ctx['taches_recentes'] = TacheCuisine.objects.select_related(
                'cuisinier'
            ).order_by('-date_creation')[:10]
            ctx['nb_taches_en_attente'] = TacheCuisine.objects.filter(statut='en_attente').count()
            ctx['nb_taches_en_cours'] = TacheCuisine.objects.filter(statut='en_cours').count()
        except Exception:
            ctx['taches_recentes'] = []
            ctx['nb_taches_en_attente'] = 0
            ctx['nb_taches_en_cours'] = 0

        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Cuisinier
# ─────────────────────────────────────────────────────────────────────────────
class DashboardCuisinierView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/cuisinier.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from commandes.models import Commande

        ctx['commandes_actives'] = Commande.objects.filter(
            statut__in=['en_attente', 'en_preparation']
        ).order_by('date_commande')[:10]

        # Mes tâches
        try:
            from cuisine.models import TacheCuisine
            mes_taches = TacheCuisine.objects.filter(cuisinier=self.request.user)
            ctx['mes_taches'] = mes_taches.order_by('priorite', '-date_creation')[:10]
            ctx['nb_mes_taches_en_attente'] = mes_taches.filter(statut='en_attente').count()
            ctx['nb_mes_taches_en_cours'] = mes_taches.filter(statut='en_cours').count()
            ctx['nb_mes_taches_terminees'] = mes_taches.filter(statut='termine').count()
        except Exception:
            ctx['mes_taches'] = []
            ctx['nb_mes_taches_en_attente'] = 0
            ctx['nb_mes_taches_en_cours'] = 0
            ctx['nb_mes_taches_terminees'] = 0

        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Serveur
# ─────────────────────────────────────────────────────────────────────────────
class DashboardServeurView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/serveur.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from commandes.models import Commande, Table

        user = self.request.user
        mes_commandes = Commande.objects.filter(serveur=user).select_related('table')
        ctx['mes_commandes'] = mes_commandes.exclude(statut__in=['servi', 'annule']).order_by('-date_commande')
        ctx['nb_mes_commandes_actives'] = ctx['mes_commandes'].count()
        ctx['dernieres_commandes'] = mes_commandes.order_by('-date_commande')[:8]
        ctx['tables_libres'] = Table.objects.filter(est_occupee=False).count()
        ctx['tables_occupees'] = Table.objects.filter(est_occupee=True).count()
        ctx['commandes_pretes'] = Commande.objects.filter(statut='pret').select_related('table')
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Livreur
# ─────────────────────────────────────────────────────────────────────────────
class DashboardLivreurView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/livreur.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from livraisons.models import Livraison, Deplacement

        user = self.request.user
        mes_livraisons = Livraison.objects.filter(
            deplacement__chauffeur=user
        ).select_related('commande', 'deplacement__vehicule')

        ctx['mes_livraisons_actives'] = mes_livraisons.filter(
            statut__in=['en_attente', 'en_route']
        ).order_by('date_livraison_prevue')

        ctx['nb_en_attente'] = mes_livraisons.filter(statut='en_attente').count()
        ctx['nb_en_route'] = mes_livraisons.filter(statut='en_route').count()
        ctx['nb_livrees'] = mes_livraisons.filter(statut='livree').count()
        ctx['mes_deplacements_actifs'] = Deplacement.objects.filter(
            chauffeur=user, statut__in=['planifie', 'en_cours']
        ).select_related('vehicule')
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Gestionnaire de Stock
# ─────────────────────────────────────────────────────────────────────────────
class DashboardStockView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/stock.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from stocks.models import Stock, VariationStock, Approvisionnement

        all_stocks = Stock.objects.select_related('ingredient').all()
        ctx['stocks_critiques'] = [s for s in all_stocks if s.est_critique()]
        ctx['nb_stocks_critiques'] = len(ctx['stocks_critiques'])
        ctx['nb_ingredients_total'] = all_stocks.count()

        ctx['mouvements_recents'] = VariationStock.objects.select_related(
            'stock__ingredient', 'utilisateur'
        ).order_by('-date_mouvement')[:10]

        ctx['approvs_en_cours'] = Approvisionnement.objects.filter(
            statut='en_commande'
        ).select_related('fournisseur', 'ingredient').order_by('-date_commande')[:8]

        ctx['valeur_stock'] = 0  # Placeholder
        return ctx
