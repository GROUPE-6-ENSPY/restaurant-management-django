"""
accounts/urls.py — Routes pour le module Comptes
"""
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.RestaurantLoginView.as_view(), name='login'),
    path('logout/', views.RestaurantLogoutView.as_view(), name='logout'),
    path('utilisateurs/', views.UtilisateurListView.as_view(), name='utilisateur_list'),
    path('utilisateurs/creer/', views.UtilisateurCreateView.as_view(), name='utilisateur_create'),
    path('utilisateurs/<int:pk>/modifier/', views.UtilisateurUpdateView.as_view(), name='utilisateur_update'),
    path('utilisateurs/<int:pk>/supprimer/', views.UtilisateurDeleteView.as_view(), name='utilisateur_delete'),
    path('profil/', views.ProfilView.as_view(), name='profil'),
]
