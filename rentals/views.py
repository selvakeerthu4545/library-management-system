from django.shortcuts import render
from django.http import HttpResponse

def rental_list(request):
    return HttpResponse("This is the rentals list page.")

def rental_detail(request, rental_id):
    return HttpResponse(f"This is the detail page for rental {rental_id}.")
