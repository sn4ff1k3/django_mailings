"""Tests for the import_mailings management command."""

from io import StringIO
from pathlib import Path
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.mailings.models import Mailing


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_command_success_output(mock_sleep: object, valid_xlsx: Path) -> None:
    out = StringIO()

    call_command("import_mailings", str(valid_xlsx), stdout=out)

    output = out.getvalue()
    assert "=== Import Results ===" in output
    assert "Created: 3" in output
    assert "Total processed: 3" in output


@pytest.mark.django_db
def test_command_file_not_found() -> None:
    with pytest.raises(CommandError):
        call_command("import_mailings", "/nonexistent/file.xlsx")


@pytest.mark.django_db
def test_command_wrong_extension(csv_file: Path) -> None:
    with pytest.raises(CommandError):
        call_command("import_mailings", str(csv_file))


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_command_wrong_headers(mock_sleep: object, wrong_headers_xlsx: Path) -> None:
    with pytest.raises(CommandError):
        call_command("import_mailings", str(wrong_headers_xlsx))


@pytest.mark.django_db
@patch("apps.mailings.services.sleep")
def test_command_dry_run(mock_sleep: object, valid_xlsx: Path) -> None:
    out = StringIO()

    call_command("import_mailings", str(valid_xlsx), "--dry-run", stdout=out)

    assert Mailing.objects.count() == 0
