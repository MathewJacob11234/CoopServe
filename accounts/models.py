
from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    CUSTOMER = "customer"
    PROVIDER = "provider"

    ROLE_CHOICES = [
        (CUSTOMER, "Customer"),
        (PROVIDER, "Service Provider"),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    # The workspace currently being used.
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=CUSTOMER
    )

    # Remembers whether this account has provider access,
    # even while the active workspace is Customer.
    is_provider = models.BooleanField(default=False)

    phone = models.CharField(max_length=15, blank=True)
    city = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"
