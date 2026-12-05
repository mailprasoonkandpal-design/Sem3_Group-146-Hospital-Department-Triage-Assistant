from triage_assistant.triage import EmergencyDetector, TriageEngine

engine = TriageEngine()
detector = EmergencyDetector()


def test_symptoms_map_to_department():
    assert engine.triage(["chest pain"], 50).department == "Cardiology"
    assert engine.triage(["skin rash"], 25).department == "Dermatology"
    assert engine.triage(["joint pain", "back pain"], 60).department == "Orthopaedics"


def test_child_routed_to_paediatrics():
    r = engine.triage(["stomach pain"], 6)
    assert r.department == "Paediatrics" and r.source == "age_rule"


def test_tie_is_reported_as_ambiguous():
    r = engine.triage(["cough", "cold"], 35)
    assert r.is_ambiguous
    assert set(r.ambiguous_options) == {"ENT", "General Medicine", "Pulmonology"}


def test_primary_symptom_breaks_tie():
    r = engine.triage(["cough", "cold"], 35, primary_symptom="cough")
    assert r.department == "Pulmonology"


def test_no_symptoms_falls_back_to_default():
    r = engine.triage([], 40)
    assert r.department == "General Medicine" and r.source == "default"


def test_emergency_keywords():
    assert detector.check("i have severe chest pain", []).category == "medical"
    assert detector.check("my father fainted", []) is not None
    assert detector.check("i feel suicidal", []).category == "mental_health"


def test_emergency_symptom_combination():
    assert detector.check("", ["chest pain", "breathlessness"]) is not None


def test_negated_emergency_keyword_ignored():
    assert detector.check("there was no heavy bleeding", []) is None
    assert detector.check("i have a mild headache", ["headache"]) is None
