from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('customer/<str:customer_id>/', views.customer_detail, name='customer_detail'),
    path('train/', views.trigger_training, name='trigger_training'),
]