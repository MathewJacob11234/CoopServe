
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect

from accounts.models import Profile
from .models import Service
from .forms import ServiceForm


def home(request):
    featured_services = Service.objects.filter(
        is_active=True,
        provider__isnull=False
    ).select_related("provider")[:6]

    return render(request, "home.html", {
        "featured_services": featured_services
    })


def service_list(request):
    services = Service.objects.filter(
        is_active=True,
        provider__isnull=False
    ).select_related("provider")

    # Keyword search
    query = request.GET.get("q", "").strip()

    if query:
        services = services.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(city__icontains=query) |
            Q(category__icontains=query) |
            Q(provider__username__icontains=query) |
            Q(provider__first_name__icontains=query) |
            Q(provider__last_name__icontains=query)
        )

    # Category filter
    category = request.GET.get("category", "").strip()

    valid_categories = {
        value for value, label in Service.CATEGORY_CHOICES
    }

    if category in valid_categories:
        services = services.filter(category=category)
    else:
        category = ""

    # City filter
    city = request.GET.get("city", "").strip()

    if city:
        services = services.filter(city__icontains=city)

    # Price filters
    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()

    min_value = None
    max_value = None
    filter_error = ""

    if min_price:
        try:
            min_value = Decimal(min_price)

            if not min_value.is_finite() or min_value < 0:
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            min_price = ""
            min_value = None
            filter_error = "Please enter a valid minimum price."

    if max_price:
        try:
            max_value = Decimal(max_price)

            if not max_value.is_finite() or max_value < 0:
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            max_price = ""
            max_value = None
            filter_error = "Please enter a valid maximum price."

    # Validate the price range
    if (
        min_value is not None
        and max_value is not None
        and min_value > max_value
    ):
        filter_error = (
            "Minimum price cannot be greater than maximum price."
        )
        min_value = None
        max_value = None
        min_price = ""
        max_price = ""

    if min_value is not None:
        services = services.filter(price__gte=min_value)

    if max_value is not None:
        services = services.filter(price__lte=max_value)

    # Sorting
    sort = request.GET.get("sort", "newest")

    sort_options = {
        "newest": "-created_at",
        "price_low": "price",
        "price_high": "-price",
    }

    if sort not in sort_options:
        sort = "newest"

    services = services.order_by(sort_options[sort])

    return render(request, "services/service_list.html", {
        "services": services,
        "query": query,
        "selected_category": category,
        "categories": Service.CATEGORY_CHOICES,
        "city": city,
        "min_price": min_price,
        "max_price": max_price,
        "sort": sort,
        "result_count": services.count(),
        "filter_error": filter_error,
    })



def service_detail(request, pk):
    service = get_object_or_404(
        Service.objects.select_related(
            "provider",
            "provider__profile"
        ),
        pk=pk,
        is_active=True,
        provider__isnull=False
    )

    try:
        provider_city = service.provider.profile.city or service.city
    except Profile.DoesNotExist:
        provider_city = service.city

    is_provider_owner = False

    if request.user.is_authenticated:
        profile, _ = Profile.objects.get_or_create(
            user=request.user
        )

        is_provider_owner = (
            service.provider_id == request.user.id
            and profile.role == Profile.PROVIDER
        )

    return render(request, "services/service_detail.html", {
        "service": service,
        "provider_city": provider_city,
        "is_provider_owner": is_provider_owner,
    })



@login_required
def service_create(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.role != Profile.PROVIDER:
        messages.error(
            request,
            "Only service providers can publish services."
        )
        return redirect("dashboard")

    form = ServiceForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        service = form.save(commit=False)
        service.provider = request.user
        service.save()

        messages.success(
            request,
            "Your service has been published."
        )

        return redirect("dashboard")

    return render(request, "services/service_form.html", {
        "form": form,
        "heading": "Publish a service",
    })


@login_required
def service_edit(request, pk):
    # Allow providers to edit both published and unpublished services.
    service = get_object_or_404(
        Service,
        pk=pk,
        provider=request.user
    )

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.role != Profile.PROVIDER:
        messages.error(
            request,
            "Only service providers can manage services."
        )
        return redirect("dashboard")

    form = ServiceForm(
        request.POST or None,
        instance=service
    )

    if request.method == "POST" and form.is_valid():
        form.save()

        messages.success(request, "Service updated.")

        return redirect("dashboard")

    return render(request, "services/service_form.html", {
        "form": form,
        "heading": "Edit service",
    })


@login_required
def service_delete(request, pk):
    service = get_object_or_404(
        Service,
        pk=pk,
        provider=request.user,
        is_active=True
    )

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.role != Profile.PROVIDER:
        messages.error(
            request,
            "Only service providers can manage services."
        )
        return redirect("dashboard")

    if request.method == "POST":
        service.is_active = False
        service.save(update_fields=["is_active"])

        messages.success(
            request,
            "Service unpublished. Its existing booking history has been preserved."
        )

        return redirect("dashboard")

    return render(
        request,
        "services/service_confirm_delete.html",
        {"service": service}
    )
