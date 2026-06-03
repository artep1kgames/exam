from django.db import models
from django.conf import settings


class ServiceType(models.TextChoices):
    GENERAL = "general", "Общий клининг"
    DEEP = "deep", "Генеральная уборка"
    AFTER_REPAIR = "after_repair", "Послестроительная уборка"
    DRY_CLEANING = "dry_cleaning", "Химчистка ковров и мебели"
    OTHER = "other", "Иная услуга"


class PaymentType(models.TextChoices):
    CASH = "cash", "Наличные"
    CARD = "card", "Банковская карта"


class RequestStatus(models.TextChoices):
    NEW = "new", "Новая заявка"
    IN_WORK = "in_work", "В работе"
    DONE = "done", "Выполнено"
    CANCELLED = "cancelled", "Отменено"


class CleaningRequest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cleaning_requests",
    )
    address = models.CharField("Адрес", max_length=255)
    contact_phone = models.CharField("Телефон", max_length=32)
    service_type = models.CharField("Вид услуги", max_length=32, choices=ServiceType.choices)
    other_service_text = models.CharField(
        "Описание иной услуги",
        max_length=255,
        blank=True,
        default="",
    )
    desired_datetime = models.DateTimeField("Желаемые дата и время")
    payment_type = models.CharField("Тип оплаты", max_length=16, choices=PaymentType.choices)
    status = models.CharField("Статус", max_length=16, choices=RequestStatus.choices, default=RequestStatus.NEW)
    cancel_reason = models.CharField("Причина отмены", max_length=255, blank=True, default="")
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"

    def __str__(self) -> str:
        return f"Заявка #{self.pk} ({self.get_status_display()})"
