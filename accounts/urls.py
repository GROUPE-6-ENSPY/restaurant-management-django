"""
accounts/urls.py — Routes pour le module Comptes
"""
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Authentification
    path('login/', views.RestaurantLoginView.as_view(), name='login'),
    path('logout/', views.RestaurantLogoutView.as_view(), name='logout'),

    # Gestion utilisateurs (admin uniquement)
    path('utilisateurs/', views.UtilisateurListView.as_view(), name='utilisateur_list'),
    path('utilisateurs/creer/', views.UtilisateurCreateView.as_view(), name='utilisateur_create'),
    path('utilisateurs/<int:pk>/modifier/', views.UtilisateurUpdateView.as_view(), name='utilisateur_update'),
    path('utilisateurs/<int:pk>/supprimer/', views.UtilisateurDeleteView.as_view(), name='utilisateur_delete'),
    path('utilisateurs/<int:pk>/toggle-actif/', views.UtilisateurToggleActifView.as_view(), name='utilisateur_toggle'),

    # Profil
    path('profil/', views.ProfilView.as_view(), name='profil'),
    path('profil/modifier/', views.ProfilUpdateView.as_view(), name='profil_update'),

    # Gestion des employés (directeur + admin)
    path('employes/', views.EmployeeListView.as_view(), name='employee_list'),
    path('employes/creer/', views.EmployeeCreateView.as_view(), name='employee_create'),
    path('employes/<int:pk>/modifier/', views.EmployeeUpdateView.as_view(), name='employee_update'),
    path('employes/<int:pk>/toggle/', views.EmployeeToggleActifView.as_view(), name='employee_toggle'),
]
