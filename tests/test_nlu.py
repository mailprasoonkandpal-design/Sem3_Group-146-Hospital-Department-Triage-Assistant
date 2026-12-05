from datetime import date

import pytest

from triage_assistant.nlu import NLU

TODAY = date(2026, 12, 3)  # Thursday
nlu = NLU()


def parse(text, awaiting=None):
    return nlu.parse(text, today=TODAY, awaiting=awaiting)


def test_multiple_details_in_one_message():
    r = parse("I've had a bad headache and dizziness for 3 days, I'm 42. Can I come Friday morning?")
    assert r.symptoms == ["headache", "dizziness"]
    assert r.duration == "3 days"
    assert r.age == 42
    assert r.date == date(2026, 12, 4)
    assert r.session == "morning"


def test_negation_is_not_counted_as_symptom():
    r = parse("I have cough and fever but no headache")
    assert "headache" not in r.symptoms
    assert r.negated_symptoms == ["headache"]


def test_correction_phrase_marks_old_symptom_negated():
    r = parse("actually it's knee pain, not back pain")
    assert r.symptoms == ["joint pain"]
    assert r.negated_symptoms == ["back pain"]
    assert r.is_correction


def test_age_is_not_confused_with_duration():
    r = parse("my 6 year old son has had stomach pain since yesterday")
    assert r.age == 6
    assert r.duration == "since yesterday"
    assert r.date is None  # 'since yesterday' is a duration, not a booking date


def test_typo_tolerance():
    r = parse("hedache and vomitting")
    assert set(r.symptoms) == {"headache", "vomiting"}
    assert r.fuzzy_matches


@pytest.mark.parametrize("text,expected", [
    ("tomorrow", date(2026, 12, 4)),
    ("next monday", date(2026, 12, 7)),
    ("12 dec", date(2026, 12, 12)),
    ("dec 15th", date(2026, 12, 15)),
    ("08/12", date(2026, 12, 8)),
    ("2026-12-10", date(2026, 12, 10)),
    ("last sunday", date(2026, 11, 29)),
])
def test_date_parsing(text, expected):
    assert parse(text).date == expected


def test_invalid_calendar_date():
    assert parse("31 feb").date_error


def test_invalid_age_rejected():
    r = parse("150", awaiting="age")
    assert r.age is None and r.age_invalid


def test_diagnosis_request_intent():
    assert "diagnosis_request" in parse("do I have dengue?").intents
    assert "diagnosis_request" in parse("which medicine should I take").intents


def test_name_only_taken_when_asked():
    assert parse("Ravi Kumar", awaiting="name").name == "Ravi Kumar"
    assert parse("Ravi Kumar").name is None
