"""Tests for ImportMailingService and EmailService."""

from pathlib import Path
from unittest.mock import patch

import openpyxl
import pytest

from apps.mailings.models import Mailing
from apps.mailings.services import EmailService, ImportMailingService
from tests.factories import MailingFactory


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_valid_file(mock_sleep: object, valid_xlsx: Path) -> None:
    service = ImportMailingService()

    result = service.import_from_xlsx(valid_xlsx)

    assert result.total_processed == 3
    assert result.created == 3
    assert result.skipped == 0
    assert result.errors == 0
    assert Mailing.objects.count() == 3
    assert all(m.status == "sent" for m in Mailing.objects.all())


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_skips_duplicates(mock_sleep: object, valid_xlsx: Path) -> None:
    MailingFactory(external_id="EXT-001")
    service = ImportMailingService()

    result = service.import_from_xlsx(valid_xlsx)

    assert result.skipped == 1
    assert result.created == 2


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_invalid_email(mock_sleep: object, tmp_path: Path) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["external_id", "user_id", "email", "subject", "message"])
    ws.append(["EXT-001", 1, "bademail", "Subj", "Msg"])
    path = tmp_path / "bad_email.xlsx"
    wb.save(path)
    service = ImportMailingService()

    result = service.import_from_xlsx(path)

    assert result.errors == 1
    assert Mailing.objects.count() == 0


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_invalid_user_id(mock_sleep: object, tmp_path: Path) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["external_id", "user_id", "email", "subject", "message"])
    ws.append(["EXT-001", 0, "a@b.com", "Subj", "Msg"])
    path = tmp_path / "bad_uid.xlsx"
    wb.save(path)
    service = ImportMailingService()

    result = service.import_from_xlsx(path)

    assert result.errors == 1
    assert Mailing.objects.count() == 0


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_empty_subject(mock_sleep: object, tmp_path: Path) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["external_id", "user_id", "email", "subject", "message"])
    ws.append(["EXT-001", 1, "a@b.com", "", "Msg"])
    path = tmp_path / "empty_subj.xlsx"
    wb.save(path)
    service = ImportMailingService()

    result = service.import_from_xlsx(path)

    assert result.errors == 1
    assert Mailing.objects.count() == 0


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_empty_external_id(mock_sleep: object, tmp_path: Path) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["external_id", "user_id", "email", "subject", "message"])
    ws.append(["", 1, "a@b.com", "Subj", "Msg"])
    path = tmp_path / "empty_ext.xlsx"
    wb.save(path)
    service = ImportMailingService()

    result = service.import_from_xlsx(path)

    assert result.errors == 1
    assert Mailing.objects.count() == 0


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_empty_file(mock_sleep: object, empty_xlsx: Path) -> None:
    service = ImportMailingService()

    result = service.import_from_xlsx(empty_xlsx)

    assert result.total_processed == 0
    assert result.created == 0


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_mixed_rows(mock_sleep: object, mixed_xlsx: Path) -> None:
    MailingFactory(external_id="EXT-001")
    service = ImportMailingService()

    result = service.import_from_xlsx(mixed_xlsx)

    # Rows: EXT-001(skip), uid=0(err), bademail(err), ""ext(err), ""subj(err), ""msg(err), EXT-007(ok)
    assert result.total_processed == 7
    assert result.skipped == 1
    assert result.errors == 5
    assert result.created == 1


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_dry_run(mock_sleep: object, valid_xlsx: Path) -> None:
    service = ImportMailingService()

    result = service.import_from_xlsx(valid_xlsx, dry_run=True)

    assert result.created == 3
    assert Mailing.objects.count() == 0


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_import_idempotent(mock_sleep: object, valid_xlsx: Path) -> None:
    service = ImportMailingService()
    service.import_from_xlsx(valid_xlsx)

    result = service.import_from_xlsx(valid_xlsx)

    assert result.skipped == 3
    assert result.created == 0
    assert Mailing.objects.count() == 3


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_send_email_updates_status(mock_sleep: object) -> None:
    mailing = MailingFactory(status="pending")

    EmailService.send(mailing)

    mailing.refresh_from_db()
    assert mailing.status == "sent"
    assert mailing.sent_at is not None


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_send_email_logs_message(mock_sleep: object) -> None:
    mailing = MailingFactory(email="test@example.com", subject="Test Subject")

    with patch("apps.mailings.services.logger") as mock_logger:
        EmailService.send(mailing)

    mock_logger.info.assert_called_once_with("Send EMAIL to %s: %s", "test@example.com", "Test Subject")
