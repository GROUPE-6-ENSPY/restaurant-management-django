"""
livraisons/urls.py
"""
from django.urls import path
from . import views

app_name = 'livraisons'

urlpatterns = [
    path('', views.LivraisonListView.as_view(), name='livraison_list'),
    path('creer/', views.LivraisonCreateView.as_view(), name='livraison_create'),
    path('<int:pk>/modifier/', views.LivraisonUpdateView.as_view(), name='livraison_update'),
    path('vehicules/', views.VehiculeListView.as_view(), name='vehicule_list'),
    path('vehicules/creer/', views.VehiculeCreateView.as_view(), name='vehicule_create'),
    path('vehicules/<int:pk>/modifier/', views.VehiculeUpdateView.as_view(), name='vehicule_update'),
    path('deplacements/', views.DeplacementListView.as_view(), name='deplacement_list'),
    path('deplacements/creer/', views.DeplacementCreateView.as_view(), name='deplacement_create'),
]
