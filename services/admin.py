from django.contrib import admin
from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "provider",
        "category",
        "price",
        "city",
        "is_active",
    )

    list_filter = ("category", "city", "is_active")

    search_fields = (
        "title",
        "provider__username",
        "city",
    )