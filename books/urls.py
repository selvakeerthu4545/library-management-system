from django.urls import path
from . import views  # imports views from books app

urlpatterns = [
    path('', views.book_list, name='book_list'),  # e.g., http://127.0.0.1:8000/books/
    path('<int:book_id>/', views.book_detail, name='book_detail'),  # book detail page
]
