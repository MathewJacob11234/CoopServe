from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile
from .models import Service


class ServiceMarketplaceTests(TestCase):

    def setUp(self):
        self.provider = User.objects.create_user(
            username="provider",
            password="StrongPass!9284"
        )

        Profile.objects.create(
            user=self.provider,
            role=Profile.PROVIDER
        )

        self.customer = User.objects.create_user(
            username="customer",
            password="StrongPass!9284"
        )

        Profile.objects.create(
            user=self.customer,
            role=Profile.CUSTOMER
        )

        self.service = Service.objects.create(
            provider=self.provider,
            title="Home Cleaning",
            category="Cleaning",
            description="House cleaning service",
            price=Decimal("500.00"),
            city="Phagwara",
        )

    def test_public_marketplace_only_shows_active_services(self):
        Service.objects.create(
            provider=self.provider,
            title="Inactive Painting",
            category="Painting",
            description="Not published",
            price=Decimal("700.00"),
            city="Phagwara",
            is_active=False,
        )

        response = self.client.get(reverse("service_list"))

        self.assertContains(response, "Home Cleaning")
        self.assertNotContains(response, "Inactive Painting")

    def test_provider_cannot_edit_another_providers_service(self):
        other = User.objects.create_user(
            username="other",
            password="StrongPass!9284"
        )

        Profile.objects.create(
            user=other,
            role=Profile.PROVIDER
        )

        self.client.login(
            username="other",
            password="StrongPass!9284"
        )

        response = self.client.get(
            reverse("service_edit", args=[self.service.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_customer_cannot_publish_service(self):
        self.client.login(
            username="customer",
            password="StrongPass!9284"
        )

        response = self.client.get(reverse("service_create"))

        self.assertRedirects(
            response,
            reverse("dashboard")
        )

    def test_unpublish_preserves_service_record(self):
        self.client.login(
            username="provider",
            password="StrongPass!9284"
        )

        response = self.client.post(
            reverse("service_delete", args=[self.service.pk])
        )

        self.assertRedirects(
            response,
            reverse("dashboard")
        )

        self.service.refresh_from_db()

        self.assertFalse(self.service.is_active)

        self.assertTrue(
            Service.objects.filter(pk=self.service.pk).exists()
        )