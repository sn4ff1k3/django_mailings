"""Read-only Django admin for Mailing."""

from django.contrib import admin
from django.http import HttpRequest

from apps.mailings.models import Mailing


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    """Read-only admin for viewing imported mailings."""

    list_display = ("external_id", "user_id", "email", "subject", "status", "sent_at", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("external_id", "email", "subject")
    readonly_fields = (
        "external_id",
        "user_id",
        "email",
        "subject",
        "message",
        "status",
        "error_message",
        "sent_at",
        "created_at",
        "updated_at",
    )
    list_per_page = 50

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Disable adding records via admin."""
        return False

    def has_delete_permission(self, request: HttpRequest, obj: Mailing | None = None) -> bool:
        """Disable deleting records via admin."""
        return False
