import pytest

from scenarios import SCENARIOS
from triage_assistant.dialogue import DialogueManager

from conftest import converse


def run_scenario(dm, scenario):
    replies = []
    for turn in scenario["turns"]:
        if turn == "<OUTAGE>":
            dm.service.simulate_outage(1)
            continue
        replies.append(dm.handle(turn))
    return replies


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[s["id"] for s in SCENARIOS])
def test_scenario(dm, scenario):
    replies = run_scenario(dm, scenario)
    state = dm.state
    for key, expected in scenario["expect"].items():
        assert getattr(state, key) == expected, f"{scenario['id']}: {key}={getattr(state, key)!r}"
    if state.stage == "booked":
        # the confirmation must report what the mock service actually stored
        stored = dm.service.get_token(state.token["token_id"])
        assert stored is not None
        assert stored["token_id"] in replies[-1]


def test_no_diagnosis_wording(dm):
    reply = converse(dm, "Do I have dengue? I have fever for 2 days")
    assert "can't diagnose" in reply
    assert "dengue" not in reply.lower()


def test_no_write_without_confirmation(dm):
    converse(dm, "knee pain for 2 weeks, I am 55", "yes", "monday morning", "Asha")
    assert dm.state.awaiting == "confirm_booking"
    assert dm.service._load_bookings() == []


def test_outage_reports_failure_honestly(dm):
    converse(dm, "I have ear pain for 2 days, I am 29", "yes", "monday", "morning", "Kiran")
    dm.service.simulate_outage(1)
    reply = dm.handle("yes")
    assert "Nothing has been booked" in reply
    assert dm.state.token is None and dm.service._load_bookings() == []


def test_date_change_after_slot_check_rechecks(dm):
    converse(dm, "I have ear pain for 2 days, I am 29", "yes", "monday", "morning", "Kiran")
    reply = dm.handle("make it friday instead")
    assert "re-check availability" in reply
    assert dm.state.date == "2026-12-04" and dm.state.slot_checked


def test_gibberish_input(dm):
    reply = dm.handle("asdf qwerty")
    assert dm.state.symptoms == [] and "more detail" in reply


def test_reset(dm):
    converse(dm, "I have fever for 2 days, I am 30")
    reply = dm.handle("start over")
    assert dm.state.symptoms == [] and "start over" in reply.lower()


def test_emergency_blocks_booking_even_later(dm):
    converse(dm, "I have a headache for 2 days, I am 40", "yes")
    reply = dm.handle("now my face is drooping and I have slurred speech")
    assert dm.state.stage == "emergency" and "112" in reply
    assert "won't book" in dm.handle("book tomorrow morning")
