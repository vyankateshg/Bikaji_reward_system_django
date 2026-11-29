from django.db import models
# Create your models here.

from django.contrib.auth.models import AbstractUser
from django.db import models
from .manager import CustomUserManager


class User(AbstractUser):

    username = None  # We don't need username anymore

    phone = models.CharField(
        max_length=15,
        unique=True,
        error_messages={
            "unique": "A user with this phone number already exists."
        }
    )

    ROLE_CHOICES = [
        ("Admin", "Admin"),
        ("Customer", "Customer"),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="Customer"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Use phone as the authentication field
    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = []

    # Custom user manager
    objects = CustomUserManager()

    def __str__(self):
        return f"{self.phone} ({self.role})"