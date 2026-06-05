"""
cuisine/urls.py — Routes du module cuisine
"""
from django.urls import path
from . import views

app_name = 'cuisine'

urlpatterns = [
    # Vues Chef Cuisinier
    path('taches/', views.TacheListChefView.as_view(), name='tache_list_chef'),
    path('taches/creer/', views.TacheCreateView.as_view(), name='tache_create'),
    path('taches/<int:pk>/', views.TacheDetailView.as_view(), name='tache_detail'),
    path('taches/<int:pk>/modifier/', views.TacheUpdateView.as_view(), name='tache_update'),
    path('taches/<int:pk>/supprimer/', views.TacheDeleteView.as_view(), name='tache_delete'),

    # Vues Cuisinier
    path('mes-taches/', views.MesTachesView.as_view(), name='mes_taches'),
    path('taches/<int:pk>/statut/', views.TacheChangerStatutView.as_view(), name='tache_statut'),
]
