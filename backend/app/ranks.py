"""Strict bilingual academic-rank classification (mirrors the app's AcademicRankClassifier)."""
from __future__ import annotations

import re

ASSISTANT, ASSOCIATE, FULL = "ASSISTANT", "ASSOCIATE", "FULL"
ORDER = (ASSISTANT, ASSOCIATE, FULL)

_I = re.IGNORECASE
_ASSISTANT = [
    re.compile(r"(?<!teaching\s)(?<!research\s)(?<!lab\s)\bassist(?:ant|\.)(?=[\s/,&a-z.]{0,30}prof)", _I),
    re.compile(r"[أا]ستاذ\s*مساعد"),
]
_ASSOCIATE = [
    re.compile(r"(?<!research\s)\bassoc(?:iate|\.)(?=[\s/,&a-z.]{0,30}prof)", _I),
    re.compile(r"[أا]ستاذ\s*مشارك"),
]
_FULL_EXPLICIT = re.compile(r"\bfull\b(?=[\s/,&a-z.]{0,20}prof)", _I)
_FULL = [
    re.compile(r"\bprofessor\b", _I),
    re.compile(r"بروف[ي]?سور"),
    re.compile(r"(?:^|[\s/،,(])[أا]ستاذ(?!\s*(?:مساعد|مشارك))(?:\s*دكتور)?(?:$|[\s/،,)])"),
]
_STRIP = [
    re.compile(r"(?:assist(?:ant|\.)|assoc(?:iate|\.)|full)[\s/,&a-z.]{0,30}?prof\w*", _I),
    re.compile(r"[أا]ستاذ\s*(?:مساعد|مشارك)"),
]
_OPEN_RANK = re.compile(r"open[\s-]+rank|all\s+ranks|جميع\s+الرتب", _I)
_EXCLUDED = [
    re.compile(r"post[\s-]?doc|postdoctoral", _I),
    re.compile(r"\b(?:lab(?:oratory)?|research)\s+(?:technician|assistant|associate|scientist)\b", _I),
    re.compile(r"\bteaching\s+assistant\b|\btechnician\b", _I),
    re.compile(r"ما\s*بعد\s*الدكتوراه|فني\s*مختبر|معيد"),
]


def classify(text: str) -> list[str]:
    """Return the eligible ranks named in `text`, in ASSISTANT→FULL order. Empty = not eligible."""
    t = (text or "").replace(" ", " ")
    ranks: set[str] = set()
    if any(p.search(t) for p in _ASSISTANT):
        ranks.add(ASSISTANT)
    if any(p.search(t) for p in _ASSOCIATE):
        ranks.add(ASSOCIATE)
    stripped = t
    for p in _STRIP:
        stripped = p.sub(" ", stripped)
    if _FULL_EXPLICIT.search(t) or any(p.search(stripped) for p in _FULL):
        ranks.add(FULL)
    if _OPEN_RANK.search(t):
        ranks.update(ORDER)
    if not ranks and any(p.search(t) for p in _EXCLUDED):
        return []
    return [r for r in ORDER if r in ranks]


PHYSIOLOGY_KEYWORDS_EN = ("physiology", "medical physiology", "human physiology", "clinical physiology", "physiological sciences")
PHYSIOLOGY_KEYWORDS_AR = ("علم وظائف الأعضاء", "وظائف الأعضاء", "الفسيولوجيا", "فسيولوجيا", "الفيزيولوجيا", "فيزيولوجيا")
_PHYSIO = re.compile(
    r"physiolog|" + "|".join(re.escape(k) for k in PHYSIOLOGY_KEYWORDS_AR),
    _I,
)
# "Exercise physiology" in sports-science or "plant physiology" are kept only if medicine/health context exists.
_NON_MEDICAL = re.compile(r"plant\s+physiology|crop\s+physiology|animal\s+science", _I)


def is_physiology(text: str) -> bool:
    if not text or not _PHYSIO.search(text):
        return False
    return not _NON_MEDICAL.search(text)
