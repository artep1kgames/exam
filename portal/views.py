from __future__ import annotations

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import AdminStatusForm, CleaningRequestForm, LoginForm, RegistrationForm
from .models import CleaningRequest


def _is_admin(user) -> bool:
    return bool(user and user.is_authenticated and user.is_staff)


@require_http_methods(["GET"])
def home(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("portal:requests_list")
    return render(request, "portal/home.html")


@require_http_methods(["GET", "POST"])
def register(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("portal:requests_list")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Регистрация успешна.")
        return redirect("portal:requests_list")
    return render(request, "portal/register.html", {"form": form})


@require_http_methods(["GET", "POST"])
def sign_in(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("portal:requests_list")

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.cleaned_data["user"])
        return redirect("portal:requests_list")
    return render(request, "portal/login.html", {"form": form})


@require_http_methods(["POST"])
def sign_out(request: HttpRequest) -> HttpResponse:
    logout(request)
    return redirect("portal:home")


@login_required
@require_http_methods(["GET"])
def requests_list(request: HttpRequest) -> HttpResponse:
    items = CleaningRequest.objects.filter(user=request.user).all()
    return render(request, "portal/requests_list.html", {"items": items})


@login_required
@require_http_methods(["GET", "POST"])
def request_new(request: HttpRequest) -> HttpResponse:
    form = CleaningRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj: CleaningRequest = form.save(commit=False)
        obj.user = request.user
        obj.save()
        messages.success(request, "Заявка создана.")
        return redirect("portal:requests_list")
    return render(request, "portal/request_new.html", {"form": form})


@user_passes_test(_is_admin)
@require_http_methods(["GET"])
def admin_requests(request: HttpRequest) -> HttpResponse:
    items = CleaningRequest.objects.select_related("user").all()
    return render(request, "portal/admin_requests.html", {"items": items})


@user_passes_test(_is_admin)
@require_http_methods(["GET", "POST"])
def admin_request_edit(request: HttpRequest, request_id: int) -> HttpResponse:
    obj = get_object_or_404(CleaningRequest, pk=request_id)
    form = AdminStatusForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Статус обновлён.")
        return redirect("portal:admin_requests")
    return render(request, "portal/admin_request_edit.html", {"obj": obj, "form": form})
