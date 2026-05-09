from django.urls import path
from apps.dashboard import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    path('users/', views.manage_users, name='users'),
    path('products/', views.manage_products, name='products'),
    path('orders/', views.manage_orders, name='orders'),
    path('categories/', views.manage_categories, name='categories'),
    path('reviews/', views.manage_reviews, name='reviews'),
]
