from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('order/', views.order_create, name='order_create'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),
    path('contact/', views.contact_view, name='contact'),
    path('api/order/<int:order_id>/', views.api_order_detail, name='api_order_detail'),
]
