"""Domain exceptions for mailing import."""


class MailingImportError(Exception):
    """Base exception for import errors."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)


class InvalidFileFormat(MailingImportError):
    """File not found or not .xlsx (IMP-001)."""

    def __init__(self) -> None:
        super().__init__("IMP-001", "Invalid file format")


class InvalidHeaders(MailingImportError):
    """First row does not match expected headers (IMP-002)."""

    def __init__(self) -> None:
        super().__init__("IMP-002", "Invalid file headers")
