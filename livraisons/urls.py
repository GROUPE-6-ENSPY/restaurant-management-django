"""
livraisons/urls.py — Routes du module livraisons avec vue livreur
"""
from django.urls import path
from . import views

app_name = 'livraisons'

urlpatterns = [
    # Livraisons générales
    path('', views.LivraisonListView.as_view(), name='livraison_list'),
    path('creer/', views.LivraisonCreateView.as_view(), name='livraison_create'),
    path('<int:pk>/modifier/', views.LivraisonUpdateView.as_view(), name='livraison_update'),
    path('<int:pk>/statut/', views.LivraisonStatutView.as_view(), name='livraison_statut'),

    # Vue dédiée livreur
    path('mes-livraisons/', views.MesLivraisonsView.as_view(), name='mes_livraisons'),

    # Véhicules
    path('vehicules/', views.VehiculeListView.as_view(), name='vehicule_list'),
    path('vehicules/creer/', views.VehiculeCreateView.as_view(), name='vehicule_create'),
    path('vehicules/<int:pk>/modifier/', views.VehiculeUpdateView.as_view(), name='vehicule_update'),

    # Déplacements
    path('deplacements/', views.DeplacementListView.as_view(), name='deplacement_list'),
    path('deplacements/creer/', views.DeplacementCreateView.as_view(), name='deplacement_create'),
]
