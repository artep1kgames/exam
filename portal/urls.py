from django.urls import path

from . import views


app_name = "portal"

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.sign_in, name="login"),
    path("logout/", views.sign_out, name="logout"),
    path("requests/", views.requests_list, name="requests_list"),
    path("requests/new/", views.request_new, name="request_new"),
    path("admin/requests/", views.admin_requests, name="admin_requests"),
    path("admin/requests/<int:request_id>/", views.admin_request_edit, name="admin_request_edit"),
]
