"""Management command to import mailings from an XLSX file."""

from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandError

from apps.common.exceptions import MailingImportError
from apps.mailings.services import ImportMailingService


class Command(BaseCommand):
    """Import mailings from XLSX file."""

    help = "Import mailings from XLSX file"

    def add_arguments(self, parser: Any) -> None:
        """Define file_path positional arg and --dry-run flag."""
        parser.add_argument("file_path", type=str, help="Path to XLSX file")
        parser.add_argument(
            "--dry-run",
            action="store_true",
            default=False,
            help="Read file without writing to DB or sending",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        """Execute the import command."""
        file_path = options["file_path"]
        dry_run = options["dry_run"]

        self.stdout.write(f"Processing {file_path}...")

        def on_row_event(row_num: int, event_type: str, message: str) -> None:
            self.stdout.write(f"Row {row_num}: {message}")

        service = ImportMailingService()
        try:
            result = service.import_from_xlsx(
                Path(file_path),
                dry_run=dry_run,
                on_row_event=on_row_event,
            )
        except MailingImportError as e:
            raise CommandError(str(e)) from e

        self.stdout.write("")
        self.stdout.write("=== Import Results ===")
        self.stdout.write(f"Total processed: {result.total_processed}")
        self.stdout.write(f"Created: {result.created}")
        self.stdout.write(f"Skipped (duplicates): {result.skipped}")
        self.stdout.write(f"Errors: {result.errors}")
