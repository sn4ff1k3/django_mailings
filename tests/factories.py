"""Factory Boy factories for test data."""

import factory

from apps.mailings.models import Mailing


class MailingFactory(factory.django.DjangoModelFactory):
    """Factory for creating Mailing instances in tests."""

    class Meta:
        model = Mailing

    external_id = factory.Sequence(lambda n: f"EXT-{n:03d}")
    user_id = factory.Sequence(lambda n: n + 1)
    email = factory.Sequence(lambda n: f"user{n}@example.com")
    subject = factory.Faker("sentence")
    message = factory.Faker("paragraph")
