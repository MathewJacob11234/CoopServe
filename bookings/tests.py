from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Profile
from services.models import Service
from .models import Booking


class BookingFlowTests(TestCase):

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

        self.other_customer = User.objects.create_user(
            username="othercustomer",
            password="StrongPass!9284"
        )

        Profile.objects.create(
            user=self.other_customer,
            role=Profile.CUSTOMER
        )

        self.service = Service.objects.create(
            provider=self.provider,
            title="Home Cleaning",
            category="Cleaning",
            description="House cleaning service",
            price=Decimal("500.00"),
            city="Phagwara"
        )

        self.booking = Booking.objects.create(
            customer=self.customer,
            service=self.service,
            booking_date=timezone.localdate() + timedelta(days=2),
            address="Phagwara, Punjab",
            status="Pending"
        )

    def test_customer_can_view_own_booking(self):
        self.client.login(
            username="customer",
            password="StrongPass!9284"
        )

        response = self.client.get(
            reverse("booking_detail", args=[self.booking.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_other_customer_cannot_view_booking(self):
        self.client.login(
            username="othercustomer",
            password="StrongPass!9284"
        )

        response = self.client.get(
            reverse("booking_detail", args=[self.booking.pk])
        )

        self.assertRedirects(
            response,
            reverse("dashboard")
        )

    def test_provider_can_accept_pending_booking(self):
        self.client.login(
            username="provider",
            password="StrongPass!9284"
        )

        response = self.client.post(
            reverse(
                "update_booking_status",
                args=[self.booking.pk]
            ),
            {"status": "Accepted"}
        )

        self.booking.refresh_from_db()

        self.assertEqual(self.booking.status, "Accepted")

        self.assertRedirects(
            response,
            reverse("booking_detail", args=[self.booking.pk])
        )

    def test_provider_cannot_complete_pending_booking(self):
        self.client.login(
            username="provider",
            password="StrongPass!9284"
        )

        self.client.post(
            reverse(
                "update_booking_status",
                args=[self.booking.pk]
            ),
            {"status": "Completed"}
        )

        self.booking.refresh_from_db()

        self.assertEqual(self.booking.status, "Pending")

    def test_customer_can_cancel_pending_booking(self):
        self.client.login(
            username="customer",
            password="StrongPass!9284"
        )

        self.client.post(
            reverse("cancel_booking", args=[self.booking.pk])
        )

        self.booking.refresh_from_db()

        self.assertEqual(self.booking.status, "Cancelled")

    def test_customer_cannot_cancel_accepted_booking(self):
        self.booking.status = "Accepted"
        self.booking.save()

        self.client.login(
            username="customer",
            password="StrongPass!9284"
        )

        self.client.post(
            reverse("cancel_booking", args=[self.booking.pk])
        )

        self.booking.refresh_from_db()

        self.assertEqual(self.booking.status, "Accepted")

    def test_duplicate_active_booking_is_prevented(self):
        self.client.login(
            username="customer",
            password="StrongPass!9284"
        )

        response = self.client.post(
            reverse("create_booking", args=[self.service.pk]),
            {
                "booking_date": self.booking.booking_date.isoformat(),
                "address": "Another address",
                "notes": "",
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            Booking.objects.filter(
                customer=self.customer,
                service=self.service,
                booking_date=self.booking.booking_date,
                status__in=["Pending", "Accepted"]
            ).count(),
            1
        )

    def test_provider_cannot_book_own_service(self):
        self.client.login(
            username="provider",
            password="StrongPass!9284"
        )

        response = self.client.get(
            reverse("create_booking", args=[self.service.pk])
        )

        self.assertRedirects(
            response,
            reverse("service_detail", args=[self.service.pk])
        )