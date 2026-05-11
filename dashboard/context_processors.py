"""
dashboard/context_processors.py
Injecte dans tous les templates le nombre d'alertes stock critiques,
accessible via {{ nb_stocks_critiques }} dans base.html.
"""


def stock_alerts(request):
    """Retourne le nombre de stocks critiques si l'utilisateur est connecté."""
    if not request.user.is_authenticated:
        return {'nb_stocks_critiques': 0}
    try:
        from stocks.models import Stock
        all_stocks = Stock.objects.select_related('ingredient').all()
        nb = sum(1 for s in all_stocks if s.est_critique())
        return {'nb_stocks_critiques': nb}
    except Exception:
        return {'nb_stocks_critiques': 0}
