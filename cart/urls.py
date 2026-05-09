from django.urls import path
from apps.cart import views

app_name = 'cart'

urlpatterns = [
    path('', views.cart_view, name='view'),
    path('api/add/', views.cart_add_api, name='api_add'),
    path('api/update/', views.cart_update_api, name='api_update'),
    path('api/remove/', views.cart_remove_api, name='api_remove'),
]
