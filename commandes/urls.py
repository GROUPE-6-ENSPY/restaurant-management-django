"""
commandes/urls.py
"""
from django.urls import path
from . import views

app_name = 'commandes'

urlpatterns = [
    # Commandes
    path('', views.CommandeListView.as_view(), name='commande_list'),
    path('<int:pk>/', views.CommandeDetailView.as_view(), name='commande_detail'),
    path('creer/', views.CommandeCreateView.as_view(), name='commande_create'),
    path('<int:pk>/statut/', views.CommandeUpdateStatutView.as_view(), name='commande_statut'),
    path('<int:pk>/supprimer/', views.CommandeDeleteView.as_view(), name='commande_delete'),
    # Factures
    path('factures/', views.FactureListView.as_view(), name='facture_list'),
    path('<int:commande_pk>/facturer/', views.FactureCreateView.as_view(), name='facture_create'),
    path('factures/<int:pk>/', views.FactureDetailView.as_view(), name='facture_detail'),
    path('factures/<int:pk>/pdf/', views.FacturePDFView.as_view(), name='facture_pdf'),
    # Réservations
    path('reservations/', views.ReservationListView.as_view(), name='reservation_list'),
    path('reservations/creer/', views.ReservationCreateView.as_view(), name='reservation_create'),
    path('reservations/<int:pk>/modifier/', views.ReservationUpdateView.as_view(), name='reservation_update'),
    path('reservations/<int:pk>/supprimer/', views.ReservationDeleteView.as_view(), name='reservation_delete'),
    # Tables
    path('tables/', views.TableListView.as_view(), name='table_list'),
]
