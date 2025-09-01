from django.urls import path
from . import views

urlpatterns = [
    path('', views.rental_list, name='rental_list'),
    path('<int:rental_id>/', views.rental_detail, name='rental_detail'),
]
