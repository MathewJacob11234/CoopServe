
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST

from accounts.models import Profile
from services.models import Service
from .models import Booking
from .forms import BookingForm


@login_required
def create_booking(request, service_id):
    service = get_object_or_404(
        Service,
        pk=service_id,
        is_active=True
    )

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.role != Profile.CUSTOMER:
        messages.error(
            request,
            "Only customers can book services."
        )
        return redirect("service_detail", pk=service.pk)

    if service.provider_id == request.user.id:
        messages.error(
            request,
            "You cannot book your own service."
        )
        return redirect("service_detail", pk=service.pk)

    form = BookingForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        booking_date = form.cleaned_data["booking_date"]

        duplicate = Booking.objects.filter(
            customer=request.user,
            service=service,
            booking_date=booking_date,
            status__in=["Pending", "Accepted"]
        ).exists()

        if duplicate:
            form.add_error(
                None,
                "You already have an active booking for this service on that date."
            )
        else:
            booking = form.save(commit=False)
            booking.customer = request.user
            booking.service = service
            booking.status = "Pending"
            booking.save()

            messages.success(
                request,
                "Your booking request has been submitted."
            )

            return redirect(
                "booking_detail",
                pk=booking.pk
            )

    return render(
        request,
        "bookings/booking_form.html",
        {
            "form": form,
            "service": service,
        }
    )


@login_required
@require_POST
def update_booking_status(request, pk):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.role != Profile.PROVIDER:
        messages.error(
            request,
            "Only service providers can update booking statuses."
        )
        return redirect("dashboard")

    booking = get_object_or_404(
        Booking.objects.select_related(
            "service",
            "customer"
        ),
        pk=pk,
        service__provider=request.user
    )

    new_status = request.POST.get("status")

    allowed_transitions = {
        "Pending": ["Accepted", "Rejected"],
        "Accepted": ["Completed"],
    }

    if new_status not in allowed_transitions.get(
        booking.status, []
    ):
        messages.error(
            request,
            "This booking status change is not allowed."
        )
        return redirect("booking_detail", pk=booking.pk)

    booking.status = new_status
    booking.save(update_fields=["status"])

    messages.success(
        request,
        f"Booking marked as {new_status.lower()}."
    )

    return redirect("booking_detail", pk=booking.pk)


@login_required
@require_POST
def cancel_booking(request, pk):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.role != Profile.CUSTOMER:
        messages.error(
            request,
            "Only customers can cancel bookings."
        )
        return redirect("dashboard")

    booking = get_object_or_404(
        Booking,
        pk=pk,
        customer=request.user
    )

    if booking.status != "Pending":
        messages.error(
            request,
            "Only pending bookings can be cancelled."
        )
    else:
        booking.status = "Cancelled"
        booking.save(update_fields=["status"])

        messages.success(
            request,
            "Your booking has been cancelled."
        )

    return redirect("booking_detail", pk=booking.pk)


@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(
        Booking.objects.select_related(
            "service",
            "customer",
            "service__provider"
        ),
        pk=pk
    )

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    is_customer = (
        booking.customer_id == request.user.id
        and profile.role == Profile.CUSTOMER
    )

    is_provider = (
        booking.service.provider_id == request.user.id
        and profile.role == Profile.PROVIDER
    )

    if not is_customer and not is_provider:
        messages.error(
            request,
            "You do not have permission to view this booking."
        )
        return redirect("dashboard")

    provider = booking.service.provider

    if provider:
        try:
            provider_city = provider.profile.city or booking.service.city
        except Profile.DoesNotExist:
            provider_city = booking.service.city
    else:
        provider_city = booking.service.city

    return render(
        request,
        "bookings/booking_detail.html",
        {
            "booking": booking,
            "is_customer": is_customer,
            "is_provider": is_provider,
            "provider_city": provider_city,
        }
    )
