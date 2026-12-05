from datetime import date

import pytest

from triage_assistant.mock_services import ServiceUnavailableError, SlotFullError

FRI = date(2026, 12, 4)
THU = date(2026, 12, 3)


def test_available_slot(service):
    a = service.check_availability("Neurology", FRI, "morning")
    assert a.available and a.remaining == 12 and a.start_time == "10:00"


def test_closed_day_offers_alternatives(service):
    a = service.check_availability("Neurology", THU, "morning")
    assert not a.available and a.reason == "closed"
    assert a.alternatives and a.alternatives[0]["date"] == "2026-12-04"


def test_full_session(service):
    a = service.check_availability("Dermatology", FRI, "morning")
    assert a.reason == "full"
    assert {"date": "2026-12-04", "session": "afternoon"}.items() <= a.alternatives[0].items()


def test_past_and_too_far(service):
    assert service.check_availability("ENT", date(2026, 12, 1), "morning").reason == "past"
    assert service.check_availability("ENT", date(2027, 1, 30), "morning").reason == "too_far"


def test_create_token_persists_and_queues(service):
    t1 = service.create_token(patient_name="A", age=30, department="ENT", d=FRI, session="morning", symptoms=["cold"])
    t2 = service.create_token(patient_name="B", age=31, department="ENT", d=FRI, session="morning", symptoms=["cold"])
    assert t1["token_id"] == "ENT-0412-M-001" and t2["queue_number"] == 2
    assert t2["estimated_time"] == "09:10"
    assert service.get_token(t1["token_id"])["patient_name"] == "A"
    assert service.check_availability("ENT", FRI, "morning").remaining == 18


def test_write_rejected_when_full(service):
    with pytest.raises(SlotFullError):
        service.create_token(patient_name="A", age=30, department="Dermatology", d=FRI, session="morning", symptoms=[])


def test_simulated_outage(service):
    service.simulate_outage(1)
    with pytest.raises(ServiceUnavailableError):
        service.check_availability("ENT", FRI, "morning")
    assert service.check_availability("ENT", FRI, "morning").available  # recovers
