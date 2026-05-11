"""
stocks/urls.py
"""
from django.urls import path
from . import views

app_name = 'stocks'

urlpatterns = [
    path('', views.StockListView.as_view(), name='stock_list'),
    path('<int:pk>/mouvement/', views.MouvementView.as_view(), name='mouvement'),
    path('variations/', views.VariationListView.as_view(), name='variation_list'),
    path('fournisseurs/', views.FournisseurListView.as_view(), name='fournisseur_list'),
    path('fournisseurs/creer/', views.FournisseurCreateView.as_view(), name='fournisseur_create'),
    path('fournisseurs/<int:pk>/modifier/', views.FournisseurUpdateView.as_view(), name='fournisseur_update'),
    path('fournisseurs/<int:pk>/supprimer/', views.FournisseurDeleteView.as_view(), name='fournisseur_delete'),
    path('approvs/', views.ApprovListView.as_view(), name='approv_list'),
    path('approvs/creer/', views.ApprovCreateView.as_view(), name='approv_create'),
    path('approvs/<int:pk>/reception/', views.ApprovReceptionView.as_view(), name='approv_reception'),
]
