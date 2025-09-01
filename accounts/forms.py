from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    is_admin_user = models.BooleanField(default=False)  # True = Admin, False = Student

    def __str__(self):
        return self.username
