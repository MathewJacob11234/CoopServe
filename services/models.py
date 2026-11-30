
from django.db import models
from django.contrib.auth.models import User


class Service(models.Model):
    CATEGORY_CHOICES = [
        ("Cleaning", "Cleaning"),
        ("Plumbing", "Plumbing"),
        ("Electrical", "Electrical"),
        ("Gardening", "Gardening"),
        ("Painting", "Painting"),
        ("Repairs", "Appliance repairs"),
        ("Community", "Community assistance"),
        ("Other", "Other"),
    ]

    provider = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="offered_services"
    )

    title = models.CharField(max_length=120)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        help_text="Starting price in INR"
    )
    city = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        provider_name = (
            self.provider.username if self.provider else "Deleted account"
        )
        return f"{self.title} — {provider_name}"
