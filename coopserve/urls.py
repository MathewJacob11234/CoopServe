from django.contrib import admin
from django.urls import path, include

from services import views as service_views


urlpatterns = [
    path("admin/", admin.site.urls),

    path("", service_views.home, name="home"),

    path("accounts/", include("accounts.urls")),

    path("services/", include("services.urls")),

    path("bookings/", include("bookings.urls")),
]