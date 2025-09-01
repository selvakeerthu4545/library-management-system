from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),

    # Root URL redirects to login page
    path('', lambda request: redirect('login'), name='root'),

    # Accounts app
    path('', include('accounts.urls')),

    # Books app URLs
    path('books/', include('books.urls')),

    # Rentals app URLs
    path('rentals/', include('rentals.urls')),
]
