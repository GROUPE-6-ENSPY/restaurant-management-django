"""
URL Configuration principale — Restaurant Management System
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView


def landing_view(request):
    """Vue de la page d'accueil avec plats mis en avant."""
    from django.shortcuts import render
    from produits.models import Plat
    featured = Plat.objects.filter(disponible=True).order_by('-prix')[:8]
    return render(request, 'landing.html', {'featured_dishes': featured})

urlpatterns = [
    # Administration Django
    path('admin/', admin.site.urls),

    # Landing page publique
    path('', landing_view, name='landing'),

    # Espace client
    path('client/', include('client.urls', namespace='client')),

    # Redirection staff vers le dashboard
    path('staff/', RedirectView.as_view(url='/dashboard/', permanent=False)),

    # Applications internes (staff)
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    path('produits/', include('produits.urls', namespace='produits')),
    path('commandes/', include('commandes.urls', namespace='commandes')),
    path('stocks/', include('stocks.urls', namespace='stocks')),
    path('rh/', include('rh.urls', namespace='rh')),
    path('livraisons/', include('livraisons.urls', namespace='livraisons')),
    path('cuisine/', include('cuisine.urls', namespace='cuisine')),
]

# Servir les fichiers média en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Personnalisation de l'interface admin
admin.site.site_header = "Restaurant ENSPY — Administration"
admin.site.site_title = "Gestion Restaurant"
admin.site.index_title = "Tableau de bord Administrateur"
