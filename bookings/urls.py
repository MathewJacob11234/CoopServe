from django.urls import path
from . import views


urlpatterns = [
    path(
        "create/<int:service_id>/",
        views.create_booking,
        name="create_booking",
    ),

    path(
        "<int:pk>/",
        views.booking_detail,
        name="booking_detail",
    ),

    path(
        "<int:pk>/status/",
        views.update_booking_status,
        name="update_booking_status",
    ),

    path(
        "<int:pk>/cancel/",
        views.cancel_booking,
        name="cancel_booking",
    ),
]
