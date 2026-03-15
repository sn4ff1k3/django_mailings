"""Mailing model and status enum."""

from django.db import models

from apps.common.models import TimeStampedModel


class MailingStatus(models.TextChoices):
    """Mailing processing status."""

    PENDING = "pending", "Pending"
    SENT = "sent", "Sent"
    FAILED = "failed", "Failed"


class Mailing(TimeStampedModel):
    """Single mailing record imported from XLSX."""

    external_id = models.CharField(max_length=255, unique=True, db_index=True)
    user_id = models.PositiveIntegerField()
    email = models.EmailField()
    subject = models.CharField(max_length=500)
    message = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=MailingStatus.choices,
        default=MailingStatus.PENDING,
    )
    error_message = models.TextField(blank=True, default="")
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Mailing {self.external_id} → {self.email}"
