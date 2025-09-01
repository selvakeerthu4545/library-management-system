from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    is_admin_user = models.BooleanField(default=False)  # True = Admin, False = Student

    # Student-specific fields
    full_name = models.CharField(max_length=150, blank=True, null=True)
    reg_no = models.CharField(max_length=50, blank=True, null=True, unique=True)
    batch = models.CharField(max_length=50, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.username
