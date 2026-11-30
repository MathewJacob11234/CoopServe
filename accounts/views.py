
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.hashers import check_password
from django.db import transaction
from django.shortcuts import render, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from .forms import (
    RegisterForm,
    UserProfileForm,
    ProfileDetailsForm,
    ProviderSetupForm,
)
from .models import Profile

from bookings.models import Booking
from services.models import Service


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    initial_role = request.GET.get("role", Profile.CUSTOMER)

    if initial_role not in [Profile.CUSTOMER, Profile.PROVIDER]:
        initial_role = Profile.CUSTOMER

    form = RegisterForm(
        request.POST or None,
        initial={"role": initial_role}
    )

    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)

        messages.success(
            request,
            "Your CoopServe account has been created."
        )

        return redirect("dashboard")

    return render(request, "accounts/register.html", {
        "form": form
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    next_url = request.POST.get("next") or request.GET.get("next", "")

    form = AuthenticationForm(
        request,
        data=request.POST or None
    )

    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())

        messages.success(request, "Welcome back!")

        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)

        return redirect("dashboard")

    return render(request, "accounts/login.html", {
        "form": form,
        "next": next_url,
    })


@login_required
@require_POST
def switch_role(request):
    new_role = request.POST.get("role")

    if new_role not in [Profile.CUSTOMER, Profile.PROVIDER]:
        messages.error(request, "Invalid account type.")
        return redirect("dashboard")

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if new_role == profile.role:
        messages.info(
            request,
            f"You are already using the {profile.get_role_display()} workspace."
        )
        return redirect("dashboard")

    if new_role == Profile.PROVIDER:
        if not profile.is_provider:
            return redirect("provider_setup")

        profile.role = Profile.PROVIDER
        profile.save(update_fields=["role"])

        messages.success(
            request,
            "Switched to your Provider workspace."
        )

    else:
        profile.role = Profile.CUSTOMER
        profile.save(update_fields=["role"])

        messages.success(
            request,
            "Switched to your Customer workspace."
        )

    return redirect("dashboard")


@login_required
@require_http_methods(["GET", "POST"])
def provider_setup(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.is_provider:
        profile.role = Profile.PROVIDER
        profile.save(update_fields=["role"])

        messages.info(
            request,
            "Your provider account is already set up."
        )
        return redirect("dashboard")

    form = ProviderSetupForm(
        request.POST or None,
        instance=profile
    )

    if request.method == "POST" and form.is_valid():
        profile = form.save(commit=False)
        profile.role = Profile.PROVIDER
        profile.is_provider = True
        profile.save()

        messages.success(
            request,
            "Your provider profile is ready. You can now publish services."
        )

        return redirect("dashboard")

    return render(
        request,
        "accounts/provider_setup.html",
        {
            "form": form,
            "profile": profile,
        }
    )


@login_required
def dashboard(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.role == Profile.PROVIDER:
        my_services = Service.objects.filter(
            provider=request.user
        )

        incoming = Booking.objects.filter(
            service__provider=request.user
        ).select_related(
            "service",
            "customer",
            "service__provider"
        )

        pending_count = incoming.filter(
            status="Pending"
        ).count()

        return render(
            request,
            "accounts/provider_dashboard.html",
            {
                "profile": profile,
                "my_services": my_services,
                "incoming": incoming,
                "pending_count": pending_count,
            }
        )

    my_bookings = Booking.objects.filter(
        customer=request.user
    ).select_related(
        "service",
        "service__provider"
    )

    return render(
        request,
        "accounts/customer_dashboard.html",
        {
            "profile": profile,
            "my_bookings": my_bookings,
        }
    )


@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    user_form = UserProfileForm(
        request.POST or None,
        instance=request.user
    )

    profile_form = ProfileDetailsForm(
        request.POST or None,
        instance=profile
    )

    if request.method == "POST":
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()

            messages.success(
                request,
                "Your profile has been updated successfully."
            )

            return redirect("view_profile")

    return render(
        request,
        "accounts/profile_edit.html",
        {
            "user_form": user_form,
            "profile_form": profile_form,
            "profile": profile,
        }
    )


@login_required
def view_profile(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.role == Profile.PROVIDER:
        services = Service.objects.filter(
            provider=request.user
        )

        bookings = Booking.objects.filter(
            service__provider=request.user
        )
    else:
        services = Service.objects.none()

        bookings = Booking.objects.filter(
            customer=request.user
        )

    completed_bookings = bookings.filter(
        status="Completed"
    ).count()

    return render(
        request,
        "accounts/profile_view.html",
        {
            "profile": profile,
            "services": services,
            "bookings": bookings,
            "completed_bookings": completed_bookings,
        }
    )


@login_required
@require_http_methods(["GET", "POST"])
def delete_account(request):
    if request.method == "POST":
        password = request.POST.get("password", "")
        confirmation = request.POST.get("confirm_delete")

        if not check_password(password, request.user.password):
            messages.error(
                request,
                "Incorrect password. Your account has not been deleted."
            )
            return render(
                request,
                "accounts/delete_account.html"
            )

        if confirmation != "yes":
            messages.error(
                request,
                "Please confirm that you want to delete your account."
            )
            return render(
                request,
                "accounts/delete_account.html"
            )

        user = request.user

        with transaction.atomic():
            Service.objects.filter(provider=user).update(
                is_active=False
            )

            Booking.objects.filter(customer=user).update(
                address="Deleted account",
                notes=""
            )

            user.delete()

        logout(request)

        messages.success(
            request,
            "Your account has been permanently deleted."
        )

        return redirect("home")

    return render(
        request,
        "accounts/delete_account.html"
    )
