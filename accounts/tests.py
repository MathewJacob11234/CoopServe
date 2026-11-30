from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Profile


class AccountFlowTests(TestCase):

    def test_registration_creates_profile_with_selected_role(self):
        response = self.client.post(reverse("register"), {
            "username": "newcustomer",
            "first_name": "New",
            "last_name": "Customer",
            "email": "new@example.com",
            "role": Profile.CUSTOMER,
            "phone": "9876543210",
            "city": "Phagwara",
            "password1": "StrongPass!9284",
            "password2": "StrongPass!9284",
        })

        self.assertRedirects(response, reverse("dashboard"))

        user = User.objects.get(username="newcustomer")

        self.assertEqual(user.profile.role, Profile.CUSTOMER)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_profile_edit_is_only_for_authenticated_user(self):
        response = self.client.get(reverse("edit_profile"))

        self.assertEqual(response.status_code, 302)

    def test_login_rejects_external_next_redirect(self):
        user = User.objects.create_user(
            username="member",
            password="StrongPass!9284"
        )

        Profile.objects.create(
            user=user,
            role=Profile.CUSTOMER
        )

        response = self.client.post(
            reverse("login") + "?next=https://evil.example",
            {
                "username": "member",
                "password": "StrongPass!9284",
                "next": "https://evil.example",
            }
        )

        self.assertRedirects(response, reverse("dashboard"))