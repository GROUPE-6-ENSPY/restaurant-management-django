"""
dashboard/urls.py — Routes du dashboard par rôle
"""
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Dispatch automatique selon le rôle
    path('', views.DashboardDispatchView.as_view(), name='index'),

    # Dashboards spécifiques par rôle
    path('admin/', views.DashboardAdminView.as_view(), name='admin'),
    path('directeur/', views.DashboardDirecteurView.as_view(), name='directeur'),
    path('chef/', views.DashboardChefView.as_view(), name='chef'),
    path('cuisinier/', views.DashboardCuisinierView.as_view(), name='cuisinier'),
    path('serveur/', views.DashboardServeurView.as_view(), name='serveur'),
    path('livreur/', views.DashboardLivreurView.as_view(), name='livreur'),
    path('stock/', views.DashboardStockView.as_view(), name='stock'),
]
