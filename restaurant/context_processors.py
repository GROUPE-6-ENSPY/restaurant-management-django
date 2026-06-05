"""
restaurant/context_processors.py — Variables globales disponibles dans tous les templates
"""
from django.conf import settings


def restaurant_globals(request):
    """
    Injecte des variables globales utiles dans tous les templates.
    Appelé par TEMPLATES['OPTIONS']['context_processors'] dans settings.py
    """
    context = {}

    if request.user.is_authenticated:
        # Badge stock critique dans la navbar (visible par admin, directeur, gestionnaire_stock)
        try:
            from stocks.models import Stock
            from accounts.models import Role
            if request.user.role in (Role.ADMINISTRATEUR, Role.DIRECTEUR, Role.GESTIONNAIRE_STOCK):
                all_stocks = Stock.objects.select_related('ingredient').all()
                context['nb_stocks_critiques'] = sum(1 for s in all_stocks if s.est_critique())
            else:
                context['nb_stocks_critiques'] = 0
        except Exception:
            context['nb_stocks_critiques'] = 0
    else:
        context['nb_stocks_critiques'] = 0

    return context
