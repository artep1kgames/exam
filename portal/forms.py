from __future__ import annotations

import re
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User

from .models import CleaningRequest, RequestStatus, ServiceType


PHONE_RE = re.compile(r"^\+7\(\d{3}\)-\d{3}-\d{2}-\d{2}$")
FIO_RE = re.compile(r"^[А-Яа-яЁё\s]+$")


class RegistrationForm(forms.Form):
    login = forms.CharField(label="Логин", max_length=150)
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput, min_length=6)
    fio = forms.CharField(label="ФИО", max_length=150)
    phone = forms.CharField(label="Телефон", max_length=32, help_text="Формат: +7(XXX)-XXX-XX-XX")
    email = forms.EmailField(label="Email", max_length=254)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.EmailInput, forms.PasswordInput)):
                field.widget.attrs.setdefault("class", "form-control")

    def clean_fio(self) -> str:
        fio = self.cleaned_data["fio"].strip()
        if not FIO_RE.match(fio):
            raise forms.ValidationError("ФИО должно содержать только кириллицу и пробелы.")
        return fio

    def clean_phone(self) -> str:
        phone = self.cleaned_data["phone"].strip()
        if not PHONE_RE.match(phone):
            raise forms.ValidationError("Телефон должен быть в формате +7(XXX)-XXX-XX-XX.")
        return phone

    def clean_login(self) -> str:
        login = self.cleaned_data["login"].strip()
        if User.objects.filter(username=login).exists():
            raise forms.ValidationError("Логин уже занят.")
        return login

    def save(self) -> User:
        user = User(
            username=self.cleaned_data["login"],
            first_name=self.cleaned_data["fio"],
            email=self.cleaned_data["email"],
        )
        user.set_password(self.cleaned_data["password"])
        user.save()
        # phone stored via last_name to avoid custom user model (exam-time optimization)
        user.last_name = self.cleaned_data["phone"]
        user.save(update_fields=["last_name"])
        return user


class LoginForm(forms.Form):
    login = forms.CharField(label="Логин", max_length=150)
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.PasswordInput)):
                field.widget.attrs.setdefault("class", "form-control")

    def clean(self):
        cleaned = super().clean()
        user = authenticate(username=cleaned.get("login"), password=cleaned.get("password"))
        if user is None:
            raise forms.ValidationError("Неверный логин или пароль.")
        cleaned["user"] = user
        return cleaned


class CleaningRequestForm(forms.ModelForm):
    class Meta:
        model = CleaningRequest
        fields = [
            "address",
            "contact_phone",
            "desired_datetime",
            "service_type",
            "other_service_text",
            "payment_type",
        ]
        widgets = {
            "desired_datetime": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.EmailInput, forms.PasswordInput, forms.DateTimeInput)):
                field.widget.attrs.setdefault("class", "form-control")
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")

    def clean_contact_phone(self) -> str:
        phone = self.cleaned_data["contact_phone"].strip()
        if not PHONE_RE.match(phone):
            raise forms.ValidationError("Телефон должен быть в формате +7(XXX)-XXX-XX-XX.")
        return phone

    def clean(self):
        cleaned = super().clean()
        service_type = cleaned.get("service_type")
        other_text = (cleaned.get("other_service_text") or "").strip()
        if service_type == ServiceType.OTHER and not other_text:
            self.add_error("other_service_text", "Опишите, какая именно услуга требуется.")
        return cleaned


class AdminStatusForm(forms.ModelForm):
    class Meta:
        model = CleaningRequest
        fields = ["status", "cancel_reason"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")

    def clean(self):
        cleaned = super().clean()
        status = cleaned.get("status")
        reason = (cleaned.get("cancel_reason") or "").strip()
        if status == RequestStatus.CANCELLED and not reason:
            self.add_error("cancel_reason", "При отмене обязательно укажите причину.")
        if status != RequestStatus.CANCELLED:
            cleaned["cancel_reason"] = ""
        return cleaned
