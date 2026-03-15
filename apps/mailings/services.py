"""Business logic: XLSX import and email sending simulation."""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from random import randint
from time import sleep

import openpyxl
from django.db import IntegrityError
from django.utils import timezone

from apps.common.exceptions import InvalidFileFormat, InvalidHeaders
from apps.mailings.models import Mailing, MailingStatus

logger = logging.getLogger(__name__)


@dataclass
class ImportResult:
    """Counters for a single import run."""

    total_processed: int = 0
    created: int = 0
    skipped: int = 0
    errors: int = 0


class EmailService:
    """Simulates email sending with sleep + log.

    In production, replace sleep+log with a real SMTP client.
    """

    @staticmethod
    def send(mailing: Mailing) -> None:
        """Simulate sending an email with random delay."""
        try:
            sleep(randint(5, 20))  # noqa: S311
            logger.info("Send EMAIL to %s: %s", mailing.email, mailing.subject)
            mailing.status = MailingStatus.SENT
            mailing.sent_at = timezone.now()
            mailing.save(update_fields=["status", "sent_at", "updated_at"])
        except (OSError, ConnectionError, TimeoutError) as e:
            mailing.status = MailingStatus.FAILED
            mailing.error_message = str(e)
            mailing.save(update_fields=["status", "error_message", "updated_at"])


class ImportMailingService:
    """Import mailings from XLSX file with validation and deduplication."""

    EXPECTED_HEADERS = ["external_id", "user_id", "email", "subject", "message"]

    def import_from_xlsx(
        self,
        file_path: Path,
        *,
        dry_run: bool = False,
        on_row_event: Callable[[int, str, str], None] | None = None,
    ) -> ImportResult:
        """Parse XLSX, validate rows, create Mailing records, send emails."""
        self._validate_file(file_path)
        wb = openpyxl.load_workbook(file_path, read_only=True)
        ws = wb.active
        rows = ws.iter_rows()
        headers = [cell.value for cell in next(rows)]
        self._validate_headers(headers)

        result = ImportResult()
        for row_num, row in enumerate(rows, start=2):
            result.total_processed += 1
            if result.total_processed % 100 == 0:
                logger.info("Progress: %d rows processed", result.total_processed)

            values = [cell.value for cell in row]
            parsed = self._validate_row(row_num, values, result, on_row_event)
            if parsed is None:
                continue

            external_id, user_id, email, subject, message = parsed

            if Mailing.objects.filter(external_id=external_id).exists():
                result.skipped += 1
                if on_row_event:
                    on_row_event(row_num, "skipped", f"Skipped {external_id} (already exists)")
                continue

            if dry_run:
                result.created += 1
                if on_row_event:
                    on_row_event(row_num, "created", f"Created mailing {external_id} → {email}")
                continue

            try:
                mailing = Mailing.objects.create(
                    external_id=external_id,
                    user_id=user_id,
                    email=email,
                    subject=subject,
                    message=message,
                    status=MailingStatus.PENDING,
                )
            except IntegrityError:
                result.skipped += 1
                if on_row_event:
                    on_row_event(row_num, "skipped", f"Skipped {external_id} (already exists)")
                continue

            result.created += 1
            if on_row_event:
                on_row_event(row_num, "created", f"Created mailing {external_id} → {email}")

            EmailService.send(mailing)
            if on_row_event:
                on_row_event(row_num, "sent", f"Send EMAIL to {email}: {subject}")

        wb.close()
        return result

    @staticmethod
    def _validate_file(file_path: Path) -> None:
        """Check file exists and has .xlsx extension."""
        if not file_path.exists() or file_path.suffix != ".xlsx":
            raise InvalidFileFormat()

    def _validate_headers(self, headers: list[object]) -> None:
        """Check that header row matches expected column names."""
        str_headers = [str(h).strip().lower() if h else "" for h in headers]
        if str_headers != self.EXPECTED_HEADERS:
            raise InvalidHeaders()

    @staticmethod
    def _validate_row(
        row_num: int,
        values: list[object],
        result: ImportResult,
        on_row_event: Callable[[int, str, str], None] | None,
    ) -> tuple[str, int, str, str, str] | None:
        """Validate and parse a single row, return None on failure."""
        if len(values) < 5:
            result.errors += 1
            if on_row_event:
                on_row_event(row_num, "error", f"Error in row {row_num}: not enough columns")
            return None

        raw_ext_id, raw_user_id, raw_email, raw_subject, raw_message = values[:5]

        external_id = str(raw_ext_id).strip() if raw_ext_id else ""
        if not external_id:
            result.errors += 1
            if on_row_event:
                on_row_event(row_num, "error", f"Error in row {row_num}: empty external_id")
            return None

        try:
            user_id = int(str(raw_user_id))
        except (TypeError, ValueError):
            result.errors += 1
            if on_row_event:
                on_row_event(row_num, "error", f"Error in row {row_num}: invalid user_id")
            return None
        if user_id <= 0:
            result.errors += 1
            if on_row_event:
                on_row_event(row_num, "error", f"Error in row {row_num}: invalid user_id")
            return None

        email = str(raw_email).strip() if raw_email else ""
        if "@" not in email or "." not in email.split("@")[-1]:
            result.errors += 1
            if on_row_event:
                on_row_event(row_num, "error", f"Error in row {row_num}: invalid email format")
            return None

        subject = str(raw_subject).strip() if raw_subject else ""
        if not subject:
            result.errors += 1
            if on_row_event:
                on_row_event(row_num, "error", f"Error in row {row_num}: empty subject")
            return None

        message = str(raw_message).strip() if raw_message else ""
        if not message:
            result.errors += 1
            if on_row_event:
                on_row_event(row_num, "error", f"Error in row {row_num}: empty message")
            return None

        return external_id, user_id, email, subject, message
