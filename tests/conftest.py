from datetime import date

import pytest

from triage_assistant.dialogue import DialogueManager
from triage_assistant.mock_services import OPDService

TODAY = date(2026, 12, 3)  # a Thursday; pinned so every test is reproducible


@pytest.fixture
def today_fn():
    return lambda: TODAY


@pytest.fixture
def service(tmp_path, today_fn):
    return OPDService(bookings_path=tmp_path / "bookings.json", today_fn=today_fn)


@pytest.fixture
def dm(service, today_fn):
    manager = DialogueManager(service=service, today_fn=today_fn)
    manager.greet()
    return manager


def converse(manager, *turns):
    """Send several user turns and return the last reply."""
    reply = ""
    for t in turns:
        reply = manager.handle(t)
    return reply
