from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ("OFFICER", "Officer"),
        ("SUPERVISOR", "Supervisor"),
        ("UNIT_ADMIN", "Unit Admin"),
        ("SYSTEM_ADMIN", "System Admin"),
    )

    role = models.CharField(max_length=30, choices=ROLE_CHOICES)
    police_unit = models.ForeignKey(
        "dashboard.PoliceUnit",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="users"
    )

    def __str__(self):
        return f"{self.username} ({self.role})"


class AnonymousSession(models.Model):
    session_id = models.CharField(max_length=50, unique=True)
    pin = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Session: {self.session_id}"
