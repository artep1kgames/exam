from django.apps import AppConfig
from django.db.models.signals import post_migrate
import os


class PortalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'portal'

    def ready(self):
        post_migrate.connect(ensure_exam_admin_user, sender=self)


def ensure_exam_admin_user(**kwargs):
    from django.contrib.auth import get_user_model

    User = get_user_model()
    username = os.getenv("EXAM_ADMIN_USERNAME", "adminka")
    password = os.getenv("EXAM_ADMIN_PASSWORD", "password")

    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "is_staff": True,
            "is_superuser": True,
        },
    )
    if created:
        user.set_password(password)
        user.save(update_fields=["password"])
