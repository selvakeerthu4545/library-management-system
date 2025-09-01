from django.shortcuts import render
from django.http import HttpResponse

def book_list(request):
    return HttpResponse("This is the book list page.")

def book_detail(request, book_id):
    return HttpResponse(f"This is the detail page for book {book_id}.")
