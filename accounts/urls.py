from django.urls import path
from . import views

urlpatterns = [
    # Authentication URLs
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Student URLs
    path('student/books/', views.student_all_books, name='student_all_books'),
    path('student/rentals/', views.student_rented_books, name='student_rented_books'),
    path('student/profile/', views.student_profile, name='student_profile'),

    # Custom Admin Dashboard URLs
    path('dashboard/books/', views.admin_all_books, name='admin_all_books'),
    path('dashboard/book/edit/<int:book_id>/', views.admin_edit_book, name='admin_edit_book'),
    path('dashboard/book/delete/<int:book_id>/', views.admin_delete_book, name='admin_delete_book'),
    path('dashboard/book/rent/<int:book_id>/', views.admin_rent_book_form, name='admin_rent_book'),

    path('dashboard/rentals/', views.admin_rendered_books, name='admin_rendered_books'),
    # path('dashboard/rental/<int:rental_id>/', views.admin_view_rental_details, name='admin_view_rental_details'),
    path('dashboard/rental/return/<int:rental_id>/', views.admin_mark_returned, name='admin_mark_returned'),

    path('dashboard/students/', views.admin_student_details, name='admin_student_details'),
    path('dashboard/student/edit/<int:student_id>/', views.admin_edit_student, name='admin_edit_student'),
    path('dashboard/student/delete/<int:student_id>/', views.admin_delete_student, name='admin_delete_student'),
]
