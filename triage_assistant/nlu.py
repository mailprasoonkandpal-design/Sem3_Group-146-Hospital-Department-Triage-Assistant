"""Natural-language understanding: turns one user message into structured data.

Rule-based and deterministic on purpose: every extraction can be traced and
unit-tested. Pipeline per message:

    normalise -> age -> duration -> (strip those spans) -> symptoms (with negation)
              -> date -> session -> name -> department mentions -> intents
"""
from __future__ import annotations

import calendar
import difflib
import json
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional

from . import config

# ---------------------------------------------------------------------------
# Lexicons
# ---------------------------------------------------------------------------
NUMBER_WORDS = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "couple of": 2, "a couple of": 2,
    "few": 3, "a few": 3,
}
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_abbr) if m}  # jan -> 1

NEGATION_CUES = re.compile(r"\b(no|not|without|never|none|denies|neither|nor)\b")
CLAUSE_BREAK = re.compile(r"[,.;!?]|\bbut\b|\band\b|\bactually\b|\binstead\b")

CORRECTION_CUES = re.compile(
    r"\b(actually|instead|change|changed|sorry|i meant|correction|rather|make it|my mistake|wrong)\b"
)
ADDITIVE_CUES = re.compile(r"\b(also|too|as well|plus|in addition|along with)\b")

AFFIRM = re.compile(
    r"^(yes|yeah|yep|yup|y|ok|okay|sure|correct|confirm|confirmed|go ahead|book it|"
    r"please do|please book|sounds good|that is fine|fine|right|perfect|done|haan|ha)\b"
)
DENY = re.compile(r"^(no|nope|nah|n|do not|dont|not really|wrong|not correct|negative)\b")
RESET = re.compile(r"\b(start over|restart|reset|new booking|book another|another token)\b")
QUIT = re.compile(r"^(cancel|stop|quit|exit|bye|goodbye|cancel it|forget it)\b")
RETRY = re.compile(r"\b(retry|try again|again)\b")
GREETING = re.compile(r"^(hi|hello|hey|good morning|good afternoon|good evening|namaste)\b")
THANKS = re.compile(r"\b(thanks|thank you|thx)\b")

DIAGNOSIS_REQUEST = [
    r"\bdo i have\b", r"\bwhat (disease|illness|condition|infection)\b", r"\bwhat is wrong with me\b",
    r"\bdiagnos", r"\b(which|what) (medicine|medication|tablet|drug|antibiotic|pill)s?\b",
    r"\bprescri", r"\bdosage\b", r"\bshould i take\b", r"\bis (it|this) (serious|cancer|covid|dengue|malaria|an infection|infection)\b",
    r"\bwhat (could|might) (it|this) be\b", r"\bhome remed",
]
OUT_OF_SCOPE = [
    r"\b(bill|billing|invoice|payment|insurance|claim|refund)\b", r"\blab reports?\b", r"\bmy reports?\b",
    r"\bvisiting hours\b", r"\badmission\b", r"\bpharmacy\b", r"\bweather\b", r"\bcricket\b",
    r"\bjoke\b", r"\bparking\b", r"\bcanteen\b",
]
NOT_SURE = re.compile(r"\b(not sure|do not know|no idea|cannot remember|do not remember)\b")


def normalise(text: str) -> str:
    t = text.lower().strip()
    t = t.replace("’", "'").replace("‘", "'")
    replacements = {
        "can't": "cannot", "won't": "will not", "don't": "do not", "doesn't": "does not",
        "didn't": "did not", "isn't": "is not", "i'm": "i am", "it's": "it is", "i've": "i have",
        "haven't": "have not", "that's": "that is", "what's": "what is", "let's": "let us",
        "dont": "do not", "cant": "cannot", "im": "i am", "ive": "i have",
    }
    for k, v in replacements.items():
        t = re.sub(rf"(?<![a-z']){re.escape(k)}(?![a-z'])", v, t)
    t = re.sub(r"\s+", " ", t)
    return t


# ---------------------------------------------------------------------------
# Result object
# ---------------------------------------------------------------------------
@dataclass
class NLUResult:
    raw: str
    text: str
    symptoms: list[str] = field(default_factory=list)          # positive mentions (canonical)
    negated_symptoms: list[str] = field(default_factory=list)  # "no fever", "not back pain"
    age: Optional[int] = None
    age_invalid: Optional[str] = None
    duration: Optional[str] = None
    date: Optional[date] = None
    date_error: Optional[str] = None
    session: Optional[str] = None
    name: Optional[str] = None
    departments: list[str] = field(default_factory=list)
    choice: Optional[int] = None
    intents: set[str] = field(default_factory=set)
    is_correction: bool = False
    is_additive: bool = False
    fuzzy_matches: dict[str, str] = field(default_factory=dict)
    labels: dict[str, str] = field(default_factory=dict)        # canonical -> user's own words

    def has_slot_values(self) -> bool:
        return any([
            self.symptoms, self.negated_symptoms, self.age is not None, self.duration,
            self.date, self.session, self.name, self.departments, self.choice is not None,
        ])

    def summary(self) -> dict:
        return {
            "symptoms": self.symptoms, "negated": self.negated_symptoms, "age": self.age,
            "duration": self.duration, "date": self.date.isoformat() if self.date else None,
            "date_error": self.date_error, "session": self.session, "name": self.name,
            "departments": self.departments, "choice": self.choice,
            "intents": sorted(self.intents), "correction": self.is_correction,
            "fuzzy": self.fuzzy_matches,
        }


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------
class NLU:
    def __init__(self, rules_path=config.TRIAGE_RULES_PATH):
        rules = json.loads(open(rules_path, encoding="utf-8").read())
        self.synonyms: list[tuple[str, str]] = []
        for canonical, spec in rules["symptoms"].items():
            for syn in spec["synonyms"]:
                self.synonyms.append((syn.lower(), canonical))
        # longest phrases first so "lower back pain" wins over "back pain"
        self.synonyms.sort(key=lambda p: len(p[0]), reverse=True)
        self.single_word_synonyms = {s: c for s, c in self.synonyms if " " not in s and len(s) >= 5}
        self.dept_aliases: list[tuple[str, str]] = []
        for dept, aliases in rules["department_aliases"].items():
            for a in aliases:
                self.dept_aliases.append((a.lower(), dept))
        self.dept_aliases.sort(key=lambda p: len(p[0]), reverse=True)

    # -- public -------------------------------------------------------------
    def parse(self, raw: str, today: Optional[date] = None, awaiting: Optional[str] = None) -> NLUResult:
        today = today or config.today()
        text = normalise(raw)
        r = NLUResult(raw=raw, text=text)
        work = text  # spans are blanked out of `work` as they are consumed

        work = self._extract_age(work, r, awaiting)
        work = self._extract_duration(work, r, awaiting)
        work = self._extract_symptoms(work, r)
        if r.age is None and r.age_invalid is None and r.symptoms:
            m = re.search(r",\s*(\d{1,3})\s*\.?\s*$", work)
            if m and 0 < int(m.group(1)) <= 120:
                r.age = int(m.group(1))
                work = self._blank(work, m.start(), m.end())
        work = self._extract_date(work, r, today)
        self._extract_session(work, r)
        self._extract_name(text, r, awaiting)
        self._extract_departments(text, r)
        self._extract_choice(text, r, awaiting)
        self._extract_intents(text, r)
        return r

    # -- helpers ------------------------------------------------------------
    @staticmethod
    def _blank(s: str, start: int, end: int) -> str:
        return s[:start] + " " * (end - start) + s[end:]

    @staticmethod
    def is_negated(text: str, start: int) -> bool:
        """True if a negation cue appears in the same clause shortly before `start`."""
        prefix = text[:start]
        breaks = list(CLAUSE_BREAK.finditer(prefix))
        if breaks:
            prefix = prefix[breaks[-1].end():]
        window = " ".join(prefix.split()[-4:])
        return bool(NEGATION_CUES.search(window))

    def _extract_age(self, work: str, r: NLUResult, awaiting: Optional[str]) -> str:
        patterns = [
            (r"\b(\d{1,3})\s*-?\s*months?\s*-?\s*old\b", True),
            (r"\b(\d{1,3})\s*-?\s*(?:years?|yrs?|yr)\s*-?\s*old\b", False),
            (r"\bage(?:d)?\s*(?:is|:|of)?\s*(\d{1,3})\b", False),
            (r"\bi am (\d{1,3})(?!\s*(?:days?|weeks?|months?|hours?|kg|kgs|cm|%))\b", False),
            (r"\b(?:son|daughter|child|baby|kid|boy|girl|father|mother|wife|husband) is (\d{1,3})\b(?!\s*(?:days?|weeks?|months?))", False),
        ]
        for pat, months in patterns:
            m = re.search(pat, work)
            if m:
                value = int(m.group(1))
                age = 0 if months else value
                if months and value > 36:
                    age = value // 12
                if age > 120:
                    r.age_invalid = f"{value} is not a valid age"
                else:
                    r.age = age
                return self._blank(work, m.start(), m.end())
        if awaiting == "age":
            m = re.fullmatch(r"\s*(?:it is |age )?(-?\d{1,4})\s*(?:years?|yrs?)?\s*", work)
            if m:
                value = int(m.group(1))
                if 0 <= value <= 120:
                    r.age = value
                else:
                    r.age_invalid = f"{value} is not a valid age"
                return self._blank(work, m.start(), m.end())
        return work

    def _extract_duration(self, work: str, r: NLUResult, awaiting: Optional[str]) -> str:
        num = r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten|a couple of|couple of|a few|few|an|a)"
        m = re.search(
            rf"\b(?:for|since|from|over|about|around|almost|nearly)?\s*(?:the\s+)?(?:past|last)?\s*{num}\s+(hours?|days?|weeks?|months?|years?)\b(?:\s+(?:now|ago))?",
            work,
        )
        if m:
            n_raw, unit = m.group(1), m.group(2)
            n = int(n_raw) if n_raw.isdigit() else NUMBER_WORDS.get(n_raw, 1)
            unit = unit.rstrip("s")
            r.duration = f"{n} {unit}{'s' if n != 1 else ''}"
            return self._blank(work, m.start(), m.end())
        m = re.search(
            r"\b(?:since|from|started|starting)\s+(yesterday|last night|this morning|morning|today|last week|last month|"
            r"monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
            work,
        )
        if m:
            r.duration = f"since {m.group(1)}"
            return self._blank(work, m.start(), m.end())
        m = re.search(r"\b(?:for )?(a week|a month|a day|an hour)\b", work)
        if m:
            r.duration = "1 " + m.group(1).split()[-1]
            return self._blank(work, m.start(), m.end())
        if awaiting == "duration":
            if NOT_SURE.search(work):
                r.duration = "not sure"
                return work
            m = re.search(r"\b(yesterday|last night|this morning|today|last week)\b", work)
            if m:
                r.duration = f"since {m.group(1)}"
                return self._blank(work, m.start(), m.end())
        return work

    def _extract_symptoms(self, work: str, r: NLUResult) -> str:
        hits: list[tuple[int, str, bool]] = []  # (position, canonical, negated)
        for syn, canonical in self.synonyms:
            for m in re.finditer(rf"\b{re.escape(syn)}\b", work):
                hits.append((m.start(), canonical, self.is_negated(work, m.start())))
                r.labels.setdefault(canonical, syn)
                work = self._blank(work, m.start(), m.end())
        # fuzzy fallback for single-word typos ("hedache", "diarrohea")
        for m in re.finditer(r"\b[a-z]{5,}\b", work):
            word = m.group(0)
            close = difflib.get_close_matches(word, self.single_word_synonyms.keys(), n=1, cutoff=0.85)
            if close:
                hits.append((m.start(), self.single_word_synonyms[close[0]], self.is_negated(work, m.start())))
                r.labels.setdefault(self.single_word_synonyms[close[0]], close[0])
                r.fuzzy_matches[word] = close[0]
                work = self._blank(work, m.start(), m.end())
        hits.sort()  # keep the order the user mentioned them in
        pos = [c for _, c, neg in hits if not neg]
        neg = [c for _, c, n in hits if n]
        r.symptoms = list(dict.fromkeys(pos))
        # a symptom both affirmed and negated in one message: keep the affirmation
        r.negated_symptoms = [c for c in dict.fromkeys(neg) if c not in r.symptoms]
        return work

    def _extract_date(self, work: str, r: NLUResult, today: date) -> str:
        def resolve(d: date, span):
            r.date = d
            return self._blank(work, *span)

        m = re.search(r"\bday after tomorrow\b", work)
        if m:
            return resolve(today + timedelta(days=2), m.span())
        m = re.search(r"\btomorrow\b", work)
        if m:
            return resolve(today + timedelta(days=1), m.span())
        m = re.search(r"\byesterday\b", work)
        if m:
            return resolve(today - timedelta(days=1), m.span())
        m = re.search(r"\b(today|tonight)\b", work)
        if m:
            return resolve(today, m.span())
        m = re.search(r"\b(?:(next|this|coming|last)\s+)?(" + "|".join(WEEKDAYS) + r")\b", work)
        if m:
            target = WEEKDAYS.index(m.group(2))
            delta = (target - today.weekday()) % 7
            if m.group(1) == "next" and delta == 0:
                delta = 7
            if m.group(1) == "last":
                delta = delta - 7 if delta else -7
            return resolve(today + timedelta(days=delta), m.span())
        m = re.search(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", work)
        if m:
            return self._make_date(work, r, int(m.group(1)), int(m.group(2)), int(m.group(3)), m.span())
        month_re = "|".join(MONTHS)
        m = re.search(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s*(?:of\s+)?({month_re})[a-z]*\b", work)
        if m:
            return self._make_date(work, r, None, MONTHS[m.group(2)], int(m.group(1)), m.span(), today)
        m = re.search(rf"\b({month_re})[a-z]*\s+(\d{{1,2}})(?:st|nd|rd|th)?\b", work)
        if m:
            return self._make_date(work, r, None, MONTHS[m.group(1)], int(m.group(2)), m.span(), today)
        m = re.search(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", work)
        if m:  # Indian format dd/mm[/yyyy]
            year = int(m.group(3)) if m.group(3) else None
            if year is not None and year < 100:
                year += 2000
            return self._make_date(work, r, year, int(m.group(2)), int(m.group(1)), m.span(), today)
        return work

    def _make_date(self, work, r, year, month, day, span, today=None):
        today = today or config.today()
        try:
            if year is None:
                d = date(today.year, month, day)
                if d < today - timedelta(days=1):
                    d = date(today.year + 1, month, day)
            else:
                d = date(year, month, day)
            r.date = d
        except ValueError:
            r.date_error = "that date does not exist on the calendar"
        return self._blank(work, *span)

    def _extract_session(self, work: str, r: NLUResult) -> None:
        m = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)", work)
        if m:
            hour = int(m.group(1)) % 12
            if m.group(3).startswith("p"):
                hour += 12
            r.session = "morning" if hour < 13 else "afternoon"
            return
        if re.search(r"\b(morning|forenoon|before noon|early)\b", work):
            r.session = "morning"
        elif re.search(r"\b(afternoon|evening|after lunch|after noon)\b", work):
            r.session = "afternoon"

    def _extract_name(self, text: str, r: NLUResult, awaiting: Optional[str]) -> None:
        m = re.search(r"\b(?:my name is|name is|patient name is|call me)\s+([a-z][a-z .'-]{1,40}?)(?=[,.!?]|\band\b|$)", text)
        if m:
            r.name = m.group(1).strip().title()
            return
        if awaiting == "name":
            candidate = re.sub(r"^(it is|i am|name|its)\s+", "", text).strip(" .!")
            if (re.fullmatch(r"[a-z][a-z .'-]{1,40}", candidate)
                    and not AFFIRM.match(candidate) and not DENY.match(candidate)
                    and not r.symptoms and r.date is None and r.session is None
                    and len(candidate.split()) <= 4):
                r.name = candidate.title()

    def _extract_departments(self, text: str, r: NLUResult) -> None:
        work = text
        for alias, dept in self.dept_aliases:
            m = re.search(rf"\b{re.escape(alias)}\b", work)
            if m and dept not in r.departments:
                r.departments.append(dept)
                work = self._blank(work, m.start(), m.end())

    def _extract_choice(self, text: str, r: NLUResult, awaiting: Optional[str]) -> None:
        if awaiting not in ("pick_alternative", "clarify_department", "choose_department"):
            return
        ordinals = {"first": 1, "second": 2, "third": 3, "1st": 1, "2nd": 2, "3rd": 3}
        m = re.fullmatch(r"\s*(?:option\s*)?(\d)\s*\.?\s*", text)
        if m:
            r.choice = int(m.group(1))
            return
        m = re.search(r"\b(?:option\s*(\d)|(first|second|third|1st|2nd|3rd)(?: one| option)?)\b", text)
        if m:
            r.choice = int(m.group(1)) if m.group(1) else ordinals[m.group(2)]

    def _extract_intents(self, text: str, r: NLUResult) -> None:
        if AFFIRM.match(text):
            r.intents.add("affirm")
        if DENY.match(text):
            r.intents.add("deny")
        if RESET.search(text):
            r.intents.add("reset")
        if QUIT.match(text):
            r.intents.add("quit")
        if RETRY.search(text):
            r.intents.add("retry")
        if GREETING.match(text):
            r.intents.add("greet")
        if THANKS.search(text):
            r.intents.add("thanks")
        if any(re.search(p, text) for p in DIAGNOSIS_REQUEST):
            r.intents.add("diagnosis_request")
        if any(re.search(p, text) for p in OUT_OF_SCOPE):
            r.intents.add("out_of_scope")
        r.is_correction = bool(CORRECTION_CUES.search(text)) or bool(re.search(r"\bnot\b.+\bbut\b", text))
        r.is_additive = bool(ADDITIVE_CUES.search(text))
