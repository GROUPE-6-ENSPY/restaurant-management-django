"""
client/context_processors.py — Injecte le nombre d'articles dans le panier pour tous les templates client
"""


def cart_context(request):
    """Ajoute cart_count à tous les templates."""
    cart = request.session.get('cart', {})
    count = sum(item.get('quantity', 0) for item in cart.values()) if cart else 0
    return {'cart_count': count}
