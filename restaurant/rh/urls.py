"""
rh/urls.py
"""
from django.urls import path
from . import views

app_name = 'rh'

urlpatterns = [
    path('employes/', views.EmployeListView.as_view(), name='employe_list'),
    path('employes/<int:pk>/', views.EmployeDetailView.as_view(), name='employe_detail'),
    path('employes/creer/', views.EmployeCreateView.as_view(), name='employe_create'),
    path('employes/<int:pk>/modifier/', views.EmployeUpdateView.as_view(), name='employe_update'),
    path('employes/<int:pk>/supprimer/', views.EmployeDeleteView.as_view(), name='employe_delete'),
    path('postes/', views.PosteListView.as_view(), name='poste_list'),
    path('postes/creer/', views.PosteCreateView.as_view(), name='poste_create'),
    path('postes/<int:pk>/modifier/', views.PosteUpdateView.as_view(), name='poste_update'),
    path('postes/<int:pk>/supprimer/', views.PosteDeleteView.as_view(), name='poste_delete'),
]
