"""
produits/urls.py
"""
from django.urls import path
from . import views

app_name = 'produits'

urlpatterns = [
    # Plats
    path('plats/', views.PlatListView.as_view(), name='plat_list'),
    path('plats/<int:pk>/', views.PlatDetailView.as_view(), name='plat_detail'),
    path('plats/creer/', views.PlatCreateView.as_view(), name='plat_create'),
    path('plats/<int:pk>/modifier/', views.PlatUpdateView.as_view(), name='plat_update'),
    path('plats/<int:pk>/supprimer/', views.PlatDeleteView.as_view(), name='plat_delete'),
    # Recettes
    path('recettes/', views.RecetteListView.as_view(), name='recette_list'),
    path('recettes/<int:pk>/', views.RecetteDetailView.as_view(), name='recette_detail'),
    path('recettes/creer/', views.RecetteCreateView.as_view(), name='recette_create'),
    path('recettes/<int:pk>/modifier/', views.RecetteUpdateView.as_view(), name='recette_update'),
    path('recettes/<int:pk>/supprimer/', views.RecetteDeleteView.as_view(), name='recette_delete'),
    # Ingrédients
    path('ingredients/', views.IngredientListView.as_view(), name='ingredient_list'),
    path('ingredients/creer/', views.IngredientCreateView.as_view(), name='ingredient_create'),
    path('ingredients/<int:pk>/modifier/', views.IngredientUpdateView.as_view(), name='ingredient_update'),
    path('ingredients/<int:pk>/supprimer/', views.IngredientDeleteView.as_view(), name='ingredient_delete'),
    # Menus
    path('menus/', views.MenuListView.as_view(), name='menu_list'),
    path('menus/creer/', views.MenuCreateView.as_view(), name='menu_create'),
    path('menus/<int:pk>/modifier/', views.MenuUpdateView.as_view(), name='menu_update'),
    path('menus/<int:pk>/supprimer/', views.MenuDeleteView.as_view(), name='menu_delete'),
]
