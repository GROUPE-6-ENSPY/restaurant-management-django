"""
dashboard/views.py — Tableau de bord analytique
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.db.models import Sum, Count
from django.db.models.functions import TruncDate
from django.utils import timezone
import json


class DashboardIndexView(LoginRequiredMixin, TemplateView):
    """Vue principale du tableau de bord — accessible à tous les utilisateurs connectés."""
    template_name = 'dashboard/index.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from commandes.models import Commande, Facture, LigneCommande
        from stocks.models import Stock

        now = timezone.now()
        debut_mois = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        # ── Indicateurs clés ────────────────────────────────────────────────
        factures_mois = Facture.objects.filter(statut='paye', date_emission__gte=debut_mois)
        ctx['ca_mois'] = factures_mois.aggregate(total=Sum('montant'))['total'] or 0
        ctx['nb_commandes_mois'] = Commande.objects.filter(date_commande__gte=debut_mois).count()
        ctx['nb_commandes_en_attente'] = Commande.objects.filter(statut='en_attente').count()
        ctx['nb_commandes_en_preparation'] = Commande.objects.filter(statut='en_preparation').count()

        # ── Alertes stock ────────────────────────────────────────────────────
        all_stocks = list(Stock.objects.select_related('ingredient').all())
        ctx['stocks_critiques'] = [s for s in all_stocks if s.est_critique()]
        ctx['nb_stocks_critiques'] = len(ctx['stocks_critiques'])

        # ── Graphique : CA journalier des 30 derniers jours ─────────────────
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

        # ── Graphique : commandes par statut ─────────────────────────────────
        statuts_qs = Commande.objects.values('statut').annotate(count=Count('id'))
        ctx['statut_labels'] = json.dumps([s['statut'] for s in statuts_qs])
        ctx['statut_data'] = json.dumps([s['count'] for s in statuts_qs])

        # ── Top 5 plats les plus commandés ────────────────────────────────────
        top_plats = (
            LigneCommande.objects.values('plat__nom')
            .annotate(total_qte=Sum('quantite'))
            .order_by('-total_qte')[:5]
        )
        ctx['top_plats_labels'] = json.dumps([p['plat__nom'] for p in top_plats])
        ctx['top_plats_data'] = json.dumps([p['total_qte'] for p in top_plats])

        # ── Dernières commandes ───────────────────────────────────────────────
        ctx['dernieres_commandes'] = Commande.objects.select_related(
            'serveur', 'table'
        ).order_by('-date_commande')[:8]

        return ctx
