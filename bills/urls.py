from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('bills/', views.bill_list, name='bill_list'),
    path('bills/create/', views.bill_create, name='bill_create'),
    path('bills/<int:bill_id>/', views.bill_detail, name='bill_detail'),
    path('dashboard/', views.dashboard, name='dashboard'),
]