"""
client/urls.py — Routes de l'espace client
"""
from django.urls import path
from . import views

app_name = 'client'

urlpatterns = [
    # Auth
    path('register/', views.ClientRegisterView.as_view(), name='register'),
    path('login/', views.ClientLoginView.as_view(), name='login'),
    path('logout/', views.ClientLogoutView.as_view(), name='logout'),

    # Menu
    path('menu/', views.MenuView.as_view(), name='menu'),

    # Cart
    path('cart/', views.CartView.as_view(), name='cart'),
    path('cart/add/<int:plat_id>/', views.AddToCartView.as_view(), name='add_to_cart'),
    path('cart/update/<int:plat_id>/', views.UpdateCartView.as_view(), name='update_cart'),

    # Orders
    path('order/place/', views.PlaceOrderView.as_view(), name='place_order'),
    path('order/<int:pk>/tracking/', views.OrderTrackingView.as_view(), name='order_tracking'),
    path('order/<int:pk>/status/', views.OrderStatusAPIView.as_view(), name='order_status_api'),
    path('orders/', views.OrderHistoryView.as_view(), name='order_history'),

    # Payment & Invoice
    path('order/<int:pk>/pay/', views.ClientPaymentView.as_view(), name='payment'),
    path('invoice/<int:pk>/pdf/', views.ClientInvoicePDFView.as_view(), name='invoice_pdf'),

    # Reservations
    path('reservation/', views.ClientReservationCreateView.as_view(), name='reservation_create'),
    path('reservation/<int:pk>/confirm/', views.ClientReservationConfirmView.as_view(), name='reservation_confirm'),
    path('reservations/', views.ClientReservationListView.as_view(), name='reservation_list'),

    # Dashboard
    path('', views.ClientDashboardView.as_view(), name='dashboard'),
]
