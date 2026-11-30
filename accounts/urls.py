
from django.urls import path
from django.contrib.auth.views import LogoutView

from . import views


urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("switch-role/", views.switch_role, name="switch_role"),
    path("provider-setup/", views.provider_setup, name="provider_setup"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("profile/", views.view_profile, name="view_profile"),
    path("profile/delete/", views.delete_account, name="delete_account"),
]
