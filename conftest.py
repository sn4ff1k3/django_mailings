"""Root conftest: shared XLSX fixtures for all test directories."""

from pathlib import Path

import openpyxl
import pytest


@pytest.fixture
def valid_xlsx(tmp_path: Path) -> Path:
    """XLSX with 3 valid rows."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["external_id", "user_id", "email", "subject", "message"])
    ws.append(["EXT-001", 1, "a@b.com", "Subj 1", "Msg 1"])
    ws.append(["EXT-002", 2, "c@d.com", "Subj 2", "Msg 2"])
    ws.append(["EXT-003", 3, "e@f.com", "Subj 3", "Msg 3"])
    path = tmp_path / "valid.xlsx"
    wb.save(path)
    return path


@pytest.fixture
def empty_xlsx(tmp_path: Path) -> Path:
    """XLSX with only headers, no data rows."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["external_id", "user_id", "email", "subject", "message"])
    path = tmp_path / "empty.xlsx"
    wb.save(path)
    return path


@pytest.fixture
def mixed_xlsx(tmp_path: Path) -> Path:
    """XLSX with valid, invalid, and duplicate-ready rows."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["external_id", "user_id", "email", "subject", "message"])
    ws.append(["EXT-001", 1, "a@b.com", "Subj 1", "Msg 1"])
    ws.append(["EXT-002", 0, "c@d.com", "Subj 2", "Msg 2"])
    ws.append(["EXT-003", 3, "bademail", "Subj 3", "Msg 3"])
    ws.append(["", 4, "e@f.com", "Subj 4", "Msg 4"])
    ws.append(["EXT-005", 5, "g@h.com", "", "Msg 5"])
    ws.append(["EXT-006", 6, "i@j.com", "Subj 6", ""])
    ws.append(["EXT-007", 7, "k@l.com", "Subj 7", "Msg 7"])
    path = tmp_path / "mixed.xlsx"
    wb.save(path)
    return path


@pytest.fixture
def wrong_headers_xlsx(tmp_path: Path) -> Path:
    """XLSX with incorrect headers."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["wrong", "headers", "here"])
    ws.append(["data", "row", "1"])
    path = tmp_path / "wrong_headers.xlsx"
    wb.save(path)
    return path


@pytest.fixture
def csv_file(tmp_path: Path) -> Path:
    """A .csv file (wrong extension)."""
    path = tmp_path / "data.csv"
    path.write_text("a,b,c\n1,2,3\n")
    return path
