from django.db import models
from books.models import Book
from accounts.models import CustomUser
from django.utils import timezone
from datetime import timedelta

class Rental(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    rent_date = models.DateField(default=timezone.now)
    due_date = models.DateField(default=timezone.now() + timedelta(days=7))
    returned = models.BooleanField(default=False)
    fine = models.PositiveIntegerField(default=0)  # calculate fine if overdue

    def __str__(self):
        return f"{self.book.title} rented by {self.student.username}"
