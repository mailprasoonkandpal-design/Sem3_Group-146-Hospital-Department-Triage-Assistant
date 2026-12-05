"""Fixed-rule triage engine and emergency detector.

The engine never diagnoses: it only sums the department weights attached to
each reported symptom (from data/triage_rules.json) and returns the department
with the highest score, plus a human-readable trace of the rules that fired.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Iterable, Optional

from . import config
from .nlu import NLU


@dataclass
class TriageResult:
    department: Optional[str]
    scores: dict[str, int] = field(default_factory=dict)
    ambiguous_options: list[str] = field(default_factory=list)
    source: str = "rules"          # rules | age_rule | default | primary_symptom
    reason: str = ""
    trace: list[str] = field(default_factory=list)

    @property
    def is_ambiguous(self) -> bool:
        return self.department is None and len(self.ambiguous_options) > 1


@dataclass
class EmergencyResult:
    category: str                  # medical | mental_health
    trigger: str


class TriageEngine:
    def __init__(self, rules_path=config.TRIAGE_RULES_PATH):
        self.rules = json.loads(open(rules_path, encoding="utf-8").read())
        self.symptom_rules: dict[str, dict[str, int]] = {
            k: v["departments"] for k, v in self.rules["symptoms"].items()
        }
        self.default_department: str = self.rules["default_department"]
        self.departments = sorted(self.rules["department_aliases"].keys())

    def triage(self, symptoms: Iterable[str], age: Optional[int] = None,
               primary_symptom: Optional[str] = None, labels: Optional[dict] = None) -> TriageResult:
        labels = labels or {}
        symptoms = list(symptoms)
        trace: list[str] = []

        # Rule 1: age-based routing (e.g. children -> Paediatrics)
        if age is not None:
            for rule in self.rules["age_rules"]:
                if age <= rule["max_age"]:
                    trace.append(f"age_rule: age {age} <= {rule['max_age']} -> {rule['department']}")
                    return TriageResult(rule["department"], source="age_rule", reason=rule["reason"], trace=trace)

        if not symptoms:
            trace.append(f"no recognised symptoms -> default {self.default_department}")
            return TriageResult(self.default_department, source="default",
                                reason="no specific rule matched, so the general OPD is the safe default",
                                trace=trace)

        # Rule 2: weighted symptom -> department scores
        scores: dict[str, int] = {}
        for s in symptoms:
            weight_multiplier = 2 if s == primary_symptom else 1
            for dept, w in self.symptom_rules.get(s, {}).items():
                scores[dept] = scores.get(dept, 0) + w * weight_multiplier
                trace.append(f"'{s}' -> {dept} +{w * weight_multiplier}")
        if not scores:
            return TriageResult(self.default_department, source="default",
                                reason="no specific rule matched", trace=trace)

        best = max(scores.values())
        leaders = sorted(d for d, v in scores.items() if v == best)
        if len(leaders) > 1:
            trace.append(f"tie at score {best}: {leaders}")
            return TriageResult(None, scores=scores, ambiguous_options=leaders, trace=trace)

        dept = leaders[0]
        contributing = [s for s in symptoms if dept in self.symptom_rules.get(s, {})]
        return TriageResult(
            dept, scores=scores, source="primary_symptom" if primary_symptom else "rules",
            reason=f"your symptoms ({', '.join(labels.get(c, c) for c in contributing)}) map to {dept} under the hospital's triage rules",
            trace=trace,
        )


class EmergencyDetector:
    def __init__(self, rules_path=config.EMERGENCY_RULES_PATH):
        rules = json.loads(open(rules_path, encoding="utf-8").read())
        self.phrases: list[tuple[str, str]] = []
        for category, phrases in rules["phrases"].items():
            for p in phrases:
                self.phrases.append((p.lower(), category))
        self.phrases.sort(key=lambda p: len(p[0]), reverse=True)
        self.combos = rules["combos"]

    def check(self, normalised_text: str, symptoms: Iterable[str]) -> Optional[EmergencyResult]:
        # mental-health phrases are checked first and are never discounted by negation cues
        for phrase, category in self.phrases:
            for m in re.finditer(rf"\b{re.escape(phrase)}\b", normalised_text):
                if category == "mental_health" or not NLU.is_negated(normalised_text, m.start()):
                    return EmergencyResult(category, phrase)
        present = set(symptoms)
        for combo in self.combos:
            if all(s in present for s in combo["all"]):
                return EmergencyResult("medical", combo["reason"])
        return None
