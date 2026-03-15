"""Tests for the Mailing model."""

import pytest
from django.db import IntegrityError

from tests.factories import MailingFactory


@pytest.mark.django_db
def test_mailing_str() -> None:
    mailing = MailingFactory(external_id="EXT-001", email="a@b.com")

    result = str(mailing)

    assert result == "Mailing EXT-001 → a@b.com"


@pytest.mark.django_db
def test_mailing_default_status() -> None:
    mailing = MailingFactory()

    assert mailing.status == "pending"


@pytest.mark.django_db
def test_external_id_unique_constraint() -> None:
    MailingFactory(external_id="EXT-DUP")

    with pytest.raises(IntegrityError):
        MailingFactory(external_id="EXT-DUP")
