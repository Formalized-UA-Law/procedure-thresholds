#!/usr/bin/env python3
"""Tie the procedure-thresholds kernel to lines of three procedure codes.

Two kinds of wording are read.

In the Civil Procedure Code and the Code of Administrative Procedure: a sum
compared with a number of subsistence minimums for able-bodied persons,
``не перевищує``, ``перевищує`` or ``менше``, with one number or with one number
for legal persons and one for natural persons.

In article 180 of the Criminal Procedure Code: four brackets of the term of
imprisonment the offence carries, each with a range of the money penalty on a
surety.

Every line of the first two codes that writes ``розмірів прожиткового мінімуму``
must either yield a condition or stand in the table of lines known to be fines,
bail and the like. Anything else stops the build.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS = ROOT.parent / "source-of-truth"
DEFAULT_SKELETON = ROOT.parent / "skeleton"

CORPUS_COMMIT = "736055ecb1cecf8a1a739a04ae59545ebcbd44fd"
SKELETON_COMMIT = "19efb0127dc0829e390e164e9a661e62ed630a57"

ACTS = {
    "civilProcedure": {
        "nreg": "1618-15",
        "editionDate": "2026-11-25",
        "sourceSha256": "40d86198268359534651c4aa3bcf03853908e20376de1d2e22cff58da6c3c15a",
        "articles": 525,
        # Fines: a range, not a condition.
        "otherLines": [3849, 3867, 3873],
    },
    "administrativeProcedure": {
        "nreg": "2747-15",
        "editionDate": "2026-10-23",
        "sourceSha256": "3060a3436353bd764a2861d58c58eb5e4e387127202857762acfdd63e2b31845",
        "articles": 409,
        # Fines and the bail of a foreigner: ranges, not conditions.
        "otherLines": [4088, 4103, 8642, 12155],
    },
    "criminalProcedure": {
        "nreg": "4651-17",
        "editionDate": "2026-11-28",
        "sourceSha256": "57ebc2bf4eb4af591b18612825d00194a4d30ff0c138f4e7da9ddad6556fa470",
        "articles": 679,
        "otherLines": [],
    },
}
SURETY_ARTICLE = (180,)

HEADING_RE = re.compile(r"^###### Стаття\s+(\d+(?:\s*-\s*\d+)*)\.?\s*(.*)$")
SECTION_RE = re.compile(r"^#{1,5}\s+\S")
PART_RE = re.compile(r"^(\d+)\\\.\s")
POINT_RE = re.compile(r"^(\d+(?:-\d+)?)\)\s")
LINK_RE = re.compile(r"\[([^\]]*)\]\([^)]*\)")

MINIMUMS = "розмірів прожиткового мінімуму для працездатних осіб"
NUMBERS = {
    "двох": 2,
    "трьох": 3,
    "п'яти": 5,
    "десяти": 10,
    "десять": 10,
    "двадцяти": 20,
    "тридцяти": 30,
    "п'ятдесяти": 50,
    "шістдесяти": 60,
    "вісімдесят": 80,
    "ста": 100,
    "сто": 100,
    "двісті п'ятдесят": 250,
    "двохсот п'ятдесяти": 250,
    "п'ятсот": 500,
}
NUMBER = "(" + "|".join(sorted(NUMBERS, key=len, reverse=True)) + ")"
COMPARISONS = {"не перевищує": "le", "перевищує": "gt", "менше": "lt"}
COMPARE = "(не перевищує|перевищує|менше)"
SPLIT_RE = re.compile(
    COMPARE
    + " для юридичних осіб "
    + NUMBER
    + " "
    + MINIMUMS
    + " для фізичних осіб та фізичних осіб підприємців "
    + NUMBER
    + " "
    + MINIMUMS
)
PLAIN_RE = re.compile(COMPARE + " " + NUMBER + " " + MINIMUMS)
SUMS = "від " + NUMBER + " до " + NUMBER + " " + MINIMUMS
BRACKETS = [
    (re.compile("на строк не більше " + NUMBER + " років або інше більш м'яке покарання " + SUMS), "upTo"),
    (re.compile("на строк від " + NUMBER + " до " + NUMBER + " років " + SUMS), "fromTo"),
    (re.compile("на строк понад " + NUMBER + " років " + SUMS), "over"),
]


class ParseError(ValueError):
    pass


def parse_key(raw: str) -> tuple[int, ...]:
    parts = tuple(int(piece) for piece in re.split(r"\s*-\s*", raw) if piece)
    if not parts or len(parts) > 3 or any(part <= 0 for part in parts):
        raise ParseError(f"article key: {raw}")
    return parts


def code_of(key: tuple[int, ...]) -> int:
    a = key[0]
    b = key[1] if len(key) > 1 else 0
    c = key[2] if len(key) > 2 else 0
    if b >= 100 or c >= 100:
        raise ParseError(f"article key does not fit the code: {key}")
    return a * 10000 + b * 100 + c


def soften(line: str) -> str:
    text = (
        line.replace("’", "'")
        .replace("‘", "'")
        .replace("ʼ", "'")
        .replace("`", "'")
    )
    text = LINK_RE.sub(r"\1", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("\\", "")
    text = text.lower()
    text = re.sub(r"[^0-9a-zа-яіїєґ'\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def conditions_in(soft: str) -> list[dict]:
    """Every comparison with a number of subsistence minimums on one line."""
    found = []
    rest = soft
    for match in SPLIT_RE.finditer(soft):
        cmp = COMPARISONS[match.group(1)]
        found.append({"person": "legal", "cmp": cmp, "count": NUMBERS[match.group(2)], "at": match.start()})
        found.append({"person": "natural", "cmp": cmp, "count": NUMBERS[match.group(3)], "at": match.start()})
    rest = SPLIT_RE.sub(" ", soft)
    for match in PLAIN_RE.finditer(rest):
        found.append(
            {"person": "any", "cmp": COMPARISONS[match.group(1)], "count": NUMBERS[match.group(2)], "at": match.start()}
        )
    rest = PLAIN_RE.sub(" ", rest)
    if found and MINIMUMS in rest:
        raise ParseError("a number of subsistence minimums was left unread")
    for item in found:
        del item["at"]
    return found


def bracket_in(soft: str) -> dict | None:
    for pattern, shape in BRACKETS:
        match = pattern.search(soft)
        if not match:
            continue
        numbers = [NUMBERS[group] for group in match.groups()]
        if shape == "upTo":
            low, high = None, numbers[0]
        elif shape == "fromTo":
            low, high = numbers[0], numbers[1]
        else:
            low, high = numbers[0], None
        return {
            "shape": shape,
            "lowYears": low,
            "highYears": high,
            "sumLow": numbers[-2],
            "sumHigh": numbers[-1],
        }
    return None


def walk(lines: list[str], act: str) -> dict:
    conditions: list[dict] = []
    brackets: list[dict] = []
    other: list[int] = []
    article: dict | None = None
    seen: dict[tuple[int, ...], int] = defaultdict(int)
    headings = 0
    struck = False
    for line_no, line in enumerate(lines, 1):
        opening = "/\\*" in line
        closing = "\\*/" in line
        if line.lstrip().startswith(">"):
            if closing:
                struck = False
            continue
        heading = HEADING_RE.match(line)
        if heading:
            key = parse_key(heading.group(1))
            headings += 1
            seen[key] += 1
            article = {
                "key": key,
                "code": code_of(key),
                "headingOrdinal": seen[key],
                "part": None,
                "excluded": "виключено" in heading.group(2).lower(),
            }
            struck = (struck or opening) and not closing
            continue
        if SECTION_RE.match(line):
            article = None
            struck = (struck or opening) and not closing
            continue
        inside = struck or opening
        struck = (struck or opening) and not closing
        if inside or article is None or not line.strip() or line.startswith("<a "):
            continue
        part = PART_RE.match(line)
        if part:
            article["part"] = int(part.group(1))
        point = POINT_RE.match(line)
        soft = soften(line)
        base = {
            "act": act,
            "article": "-".join(str(piece) for piece in article["key"]),
            "code": article["code"],
            "headingOrdinal": article["headingOrdinal"],
            "part": article["part"],
            "point": point.group(1) if point else None,
            "line": line_no,
            "excluded": article["excluded"],
        }
        if act == "criminalProcedure":
            if article["key"] != SURETY_ARTICLE:
                continue
            try:
                bracket = bracket_in(soft)
            except KeyError as exc:
                raise ParseError(f"{act} line {line_no}: number {exc}") from exc
            if bracket is None and MINIMUMS in soft:
                raise ParseError(f"{act} line {line_no}: surety penalty without a bracket")
            if bracket is not None:
                brackets.append({**base, **bracket})
            continue
        if MINIMUMS not in soft:
            continue
        try:
            found = conditions_in(soft)
        except ParseError as exc:
            raise ParseError(f"{act} line {line_no}: {exc}") from exc
        if not found:
            other.append(line_no)
        for index, item in enumerate(found, 1):
            conditions.append({**base, "index": index, **item})
    return {"conditions": conditions, "brackets": brackets, "other": other, "headings": headings}


# What each condition is about. The key is (act, line, person).
ROLES = {
    ("civilProcedure", 797, "any"): "smallClaim",
    ("civilProcedure", 803, "any"): "notSmallByCourt",
    ("civilProcedure", 821, "any"): "consumerSmallClaim",
    ("civilProcedure", 4449, "any"): "orderOnContract",
    ("civilProcedure", 7563, "any"): "notSimplified",
    ("civilProcedure", 7671, "any"): "noHearing",
    ("civilProcedure", 9693, "any"): "appealWithoutNotice",
    ("civilProcedure", 10077, "any"): "noCassation",
    ("administrativeProcedure", 719, "any"): "generalOnlyDamage",
    ("administrativeProcedure", 728, "legal"): "generalOnlyRecovery",
    ("administrativeProcedure", 728, "natural"): "generalOnlyRecovery",
    ("administrativeProcedure", 767, "legal"): "minorRecovery",
    ("administrativeProcedure", 767, "natural"): "minorRecovery",
    ("administrativeProcedure", 7157, "any"): "notSimplifiedDamage",
    ("administrativeProcedure", 7166, "legal"): "notSimplifiedRecovery",
    ("administrativeProcedure", 7166, "natural"): "notSimplifiedRecovery",
    ("administrativeProcedure", 7304, "legal"): "writtenRecovery",
    ("administrativeProcedure", 7304, "natural"): "writtenRecovery",
}
# (act, article, part, line, person, cmp, count)
EXPECTED_CONDITIONS = [
    ("civilProcedure", "19", 6, 797, "any", "le", 30),
    ("civilProcedure", "19", 6, 803, "any", "gt", 80),
    ("civilProcedure", "19", 6, 821, "any", "le", 60),
    ("civilProcedure", "161", 1, 4449, "any", "le", 100),
    ("civilProcedure", "274", 4, 7563, "any", "gt", 250),
    ("civilProcedure", "279", 6, 7671, "any", "le", 30),
    ("civilProcedure", "369", 1, 9693, "any", "lt", 30),
    ("civilProcedure", "389", 3, 10077, "any", "le", 250),
    ("administrativeProcedure", "12", 4, 719, "any", "gt", 100),
    ("administrativeProcedure", "12", 4, 728, "legal", "gt", 500),
    ("administrativeProcedure", "12", 4, 728, "natural", "gt", 80),
    ("administrativeProcedure", "12", 6, 767, "legal", "le", 100),
    ("administrativeProcedure", "12", 6, 767, "natural", "le", 30),
    ("administrativeProcedure", "257", 4, 7157, "any", "gt", 100),
    ("administrativeProcedure", "257", 4, 7166, "legal", "gt", 500),
    ("administrativeProcedure", "257", 4, 7166, "natural", "gt", 100),
    ("administrativeProcedure", "263", 1, 7304, "legal", "le", 100),
    ("administrativeProcedure", "263", 1, 7304, "natural", "le", 30),
]
# Pairs of conditions set side by side: (name, act, line, person, line, person).
PAIRS = [
    ("damageBothArticles", "administrativeProcedure", 719, "any", 7157, "any"),
    ("legalBothArticles", "administrativeProcedure", 728, "legal", 7166, "legal"),
    ("naturalBothArticles", "administrativeProcedure", 728, "natural", 7166, "natural"),
    ("smallClaimAndHearing", "civilProcedure", 797, "any", 7671, "any"),
    ("smallClaimAndAppeal", "civilProcedure", 797, "any", 9693, "any"),
    ("simplifiedAndCassation", "civilProcedure", 10077, "any", 7563, "any"),
]
EXPECTED_RELATIONS = ["same", "same", "differentNumber", "same", "differentEnd", "cleanCut"]
# (line, part, point, lowYears, highYears, sumLow, sumHigh)
EXPECTED_BRACKETS = [
    (6272, 5, "1", None, 3, 2, 5),
    (6278, 5, "2", 3, 5, 5, 10),
    (6284, 5, "3", 5, 10, 10, 20),
    (6290, 5, "4", 10, None, 20, 50),
]


def relation(first: dict, second: dict) -> str:
    """How two conditions stand to each other. Mirrors `relation` in Lean."""
    upper = {"le", "lt"}
    if first["cmp"] == second["cmp"]:
        return "same" if first["count"] == second["count"] else "differentNumber"
    if first["count"] != second["count"]:
        return "other"
    if {first["cmp"], second["cmp"]} == upper or {first["cmp"], second["cmp"]} == {"gt", "ge"}:
        return "differentEnd"
    if {first["cmp"], second["cmp"]} in ({"le", "gt"}, {"lt", "ge"}):
        return "cleanCut"
    return "other"


def find(conditions: list[dict], act: str, line: int, person: str) -> dict:
    found = [c for c in conditions if (c["act"], c["line"], c["person"]) == (act, line, person)]
    if len(found) != 1:
        raise ParseError(f"condition {act} {line} {person}: {len(found)}")
    return found[0]


def pairs_of(conditions: list[dict]) -> list[dict]:
    result = []
    for name, act, line_a, person_a, line_b, person_b in PAIRS:
        first = find(conditions, act, line_a, person_a)
        second = find(conditions, act, line_b, person_b)
        result.append(
            {
                "name": name,
                "act": act,
                "firstLine": line_a,
                "firstPerson": person_a,
                "secondLine": line_b,
                "secondPerson": person_b,
                "relation": relation(first, second),
            }
        )
    return result


def git_head(path: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_against_skeleton(records: list[dict], skeleton: Path) -> None:
    saved = json.loads((skeleton / "data" / "skeleton.json").read_text(encoding="utf-8"))
    for name, pin in ACTS.items():
        act = next(item for item in saved["acts"] if item["slug"] == pin["nreg"])
        if act["lean"] != name or len(act["articles"]) != pin["articles"]:
            raise ParseError(f"skeleton {name} changed")
        groups: dict[int, list[dict]] = defaultdict(list)
        for article in act["articles"]:
            groups[article["code"]].append(article)
        for record in records:
            if record["act"] != name:
                continue
            group = groups.get(record["code"])
            if not group or len(group) != 1 or record["headingOrdinal"] != 1:
                raise ParseError(f"{name} line {record['line']}: code {record['code']} is not one article")
            if group[0]["excluded"] or record["excluded"]:
                raise ParseError(f"{name} line {record['line']}: excluded article")


def check_corpus(data: dict) -> None:
    found = [
        (c["act"], c["article"], c["part"], c["line"], c["person"], c["cmp"], c["count"])
        for c in data["conditions"]
    ]
    if found != EXPECTED_CONDITIONS:
        raise ParseError(f"conditions {found}")
    if any(c["role"] is None for c in data["conditions"]):
        raise ParseError("a condition has no role")
    for name, pin in ACTS.items():
        if data["otherLines"][name] != pin["otherLines"]:
            raise ParseError(f"{name}: lines without a condition {data['otherLines'][name]}")
    brackets = [
        (b["line"], b["part"], b["point"], b["lowYears"], b["highYears"], b["sumLow"], b["sumHigh"])
        for b in data["brackets"]
    ]
    if brackets != EXPECTED_BRACKETS:
        raise ParseError(f"brackets {brackets}")
    relations = [pair["relation"] for pair in data["pairs"]]
    if relations != EXPECTED_RELATIONS:
        raise ParseError(f"relations {relations}")


def self_test() -> None:
    split = conditions_in(
        soften(
            "у сумі, що перевищує: для юридичних осіб - п’ятсот розмірів прожиткового мінімуму для працездатних осіб; "
            "для фізичних осіб та фізичних осіб - підприємців - сто розмірів прожиткового мінімуму для працездатних осіб;"
        )
    )
    if [(x["person"], x["cmp"], x["count"]) for x in split] != [("legal", "gt", 500), ("natural", "gt", 100)]:
        raise ParseError(f"split {split}")
    plain = conditions_in(soften("ціна позову не перевищує тридцяти розмірів прожиткового мінімуму для працездатних осіб;"))
    if [(x["person"], x["cmp"], x["count"]) for x in plain] != [("any", "le", 30)]:
        raise ParseError(f"plain {plain}")
    less = conditions_in(soften("з ціною позову менше тридцяти розмірів прожиткового мінімуму для працездатних осіб"))
    if [(x["cmp"], x["count"]) for x in less] != [("lt", 30)]:
        raise ParseError(f"less {less}")
    if conditions_in(soften("штраф у сумі від одного до десяти розмірів прожиткового мінімуму для працездатних осіб")):
        raise ParseError("a fine was read as a condition")
    try:
        conditions_in(
            soften(
                "не перевищує тридцяти розмірів прожиткового мінімуму для працездатних осіб або "
                "сорока розмірів прожиткового мінімуму для працездатних осіб"
            )
        )
    except ParseError:
        pass
    else:
        raise ParseError("an unread number was accepted")
    if relation({"cmp": "le", "count": 30}, {"cmp": "lt", "count": 30}) != "differentEnd":
        raise ParseError("relation")


def lean_option(value: int | None) -> str:
    return "none" if value is None else f"some {value}"


def lean_condition(c: dict) -> str:
    return (
        f"{{ act := Act.{c['act']}, code := {c['code']}, headingOrdinal := {c['headingOrdinal']}, "
        f"part := {c['part']}, line := {c['line']}, index := {c['index']}, person := Person.{c['person']}, "
        f"role := Role.{c['role']}, cmp := Cmp.{c['cmp']}, count := {c['count']} }}"
    )


def lean_bracket(b: dict) -> str:
    return (
        f"{{ code := {b['code']}, headingOrdinal := {b['headingOrdinal']}, part := {b['part']}, "
        f"point := {b['point']}, line := {b['line']}, lowYears := {lean_option(b['lowYears'])}, "
        f"highYears := {lean_option(b['highYears'])}, sumLow := {b['sumLow']}, sumHigh := {b['sumHigh']} }}"
    )


def lean_pair(pair: dict) -> str:
    return (
        f"{{ act := Act.{pair['act']}, firstLine := {pair['firstLine']}, firstPerson := Person.{pair['firstPerson']}, "
        f"secondLine := {pair['secondLine']}, secondPerson := Person.{pair['secondPerson']} }}"
    )


def emit_lean(data: dict) -> str:
    conditions = data["conditions"]
    brackets = data["brackets"]

    def count(act: str, line: int, person: str) -> int:
        return find(conditions, act, line, person)["count"]

    kas = "administrativeProcedure"
    cpc = "civilProcedure"
    n12, n257 = count(kas, 728, "natural"), count(kas, 7166, "natural")
    l12, l257 = count(kas, 728, "legal"), count(kas, 7166, "legal")
    d12, d257 = count(kas, 719, "any"), count(kas, 7157, "any")
    small, hearing, appeal = count(cpc, 797, "any"), count(cpc, 7671, "any"), count(cpc, 9693, "any")
    cassation, general = count(cpc, 10077, "any"), count(cpc, 7563, "any")
    minor_natural = count(kas, 767, "natural")
    b1, b2, b3, b4 = brackets
    lines = [
        "import ProcedureThresholds.Basic",
        "",
        "set_option maxHeartbeats 0",
        "set_option maxRecDepth 20000",
        "",
        "namespace ProcedureThresholds.Generated",
        "",
        "open ProcedureThresholds",
        "",
        f"/- Corpus commit `{data['corpusCommit']}`. -/",
        "",
        "def conditions : List Condition := [",
        *[f"  {lean_condition(c)}," for c in conditions],
        "]",
        "",
        "def pairs : List Pair := [",
        *[f"  {lean_pair(pair)}," for pair in data["pairs"]],
        "]",
        "",
        "def brackets : List Bracket := [",
        *[f"  {lean_bracket(b)}," for b in brackets],
        "]",
        "",
        "theorem conditions_ok : conditionsOk conditions = true := by decide",
        f"theorem condition_count : conditions.length = {len(conditions)} := rfl",
        f"theorem bracket_count : brackets.length = {len(brackets)} := rfl",
        "",
        "/-- How the two conditions of every pair stand to each other. -/",
        "theorem pair_relations :",
        "    pairs.map (pairRelation conditions) = [",
        *[f"      some Relation.{pair['relation']}," for pair in data["pairs"]],
        "    ] := by decide",
        "",
        "/-- The numbers the theorems below use, as stored. -/",
        "theorem pair_numbers :",
        "    pairs.map (pairCounts conditions) = [",
        f"      some ({d12}, {d257}),",
        f"      some ({l12}, {l257}),",
        f"      some ({n12}, {n257}),",
        f"      some ({small}, {hearing}),",
        f"      some ({small}, {appeal}),",
        f"      some ({cassation}, {general}),",
        "    ] := by decide",
        "",
        "/-- For every sum and every subsistence minimum: the two articles of the Code of",
        "Administrative Procedure answer differently for a natural person exactly when the",
        "sum is above the lower number and not above the higher one. -/",
        "theorem natural_persons_band (a M : Nat) :",
        f"    (holds Cmp.gt {n12} a M ∧ ¬ holds Cmp.gt {n257} a M) ↔ ({n12} * M < a ∧ a ≤ {n257} * M) := by",
        f"  show ({n12} * M < a ∧ ¬ {n257} * M < a) ↔ _",
        "  omega",
        "",
        "/-- The reverse never happens. -/",
        "theorem natural_persons_never_the_other_way (a M : Nat) :",
        f"    ¬ (holds Cmp.gt {n257} a M ∧ ¬ holds Cmp.gt {n12} a M) := by",
        f"  show ¬ ({n257} * M < a ∧ ¬ {n12} * M < a)",
        "  omega",
        "",
        "/-- A natural person's case in that band is not a minor one either. -/",
        "theorem the_band_is_not_minor (a M : Nat) (h : holds Cmp.gt {n12} a M) :".replace("{n12}", str(n12)),
        f"    ¬ holds Cmp.le {minor_natural} a M := by",
        f"  have h' : {n12} * M < a := h",
        f"  show ¬ a ≤ {minor_natural} * M",
        "  omega",
        "",
        "/-- For legal persons the two articles agree for every sum. -/",
        "theorem legal_persons_agree (a M : Nat) :",
        f"    holds Cmp.gt {l12} a M ↔ holds Cmp.gt {l257} a M := Iff.rfl",
        "",
        "theorem damage_claims_agree (a M : Nat) :",
        f"    holds Cmp.gt {d12} a M ↔ holds Cmp.gt {d257} a M := Iff.rfl",
        "",
        "/-- For every claim and every subsistence minimum: the small claim of article 19 and",
        "the appeal without notice of article 369 of the Civil Procedure Code part ways",
        "exactly at the number itself. -/",
        "theorem appeal_parts_at_the_number (a M : Nat) :",
        f"    (holds Cmp.le {small} a M ∧ ¬ holds Cmp.lt {appeal} a M) ↔ a = {small} * M := by",
        f"  show (a ≤ {small} * M ∧ ¬ a < {appeal} * M) ↔ _",
        "  omega",
        "",
        "theorem appeal_without_notice_is_a_small_claim (a M : Nat) (h : holds Cmp.lt {appeal} a M) :".replace(
            "{appeal}", str(appeal)
        ),
        f"    holds Cmp.le {small} a M := by",
        f"  have h' : a < {appeal} * M := h",
        f"  show a ≤ {small} * M",
        "  omega",
        "",
        "/-- Every claim is on exactly one side of the cassation number. -/",
        "theorem cassation_cuts_cleanly (a M : Nat) :",
        f"    holds Cmp.le {cassation} a M ↔ ¬ holds Cmp.gt {general} a M := by",
        f"  show a ≤ {cassation} * M ↔ ¬ {general} * M < a",
        "  omega",
        "",
        "/-- The four brackets of article 180 of the Criminal Procedure Code, as stored. -/",
        "theorem bracket_bounds :",
        "    brackets.map (fun b => (b.lowYears, b.highYears)) =",
        f"      [({lean_option(b1['lowYears'])}, {lean_option(b1['highYears'])}), "
        f"({lean_option(b2['lowYears'])}, {lean_option(b2['highYears'])}), "
        f"({lean_option(b3['lowYears'])}, {lean_option(b3['highYears'])}), "
        f"({lean_option(b4['lowYears'])}, {lean_option(b4['highYears'])})] := by decide",
        "",
        "/-- `y` is a term and `k` the number of its units in a year. For every term:",
        "the first and the second bracket both hold exactly at the shared number of years. -/",
        "theorem brackets_one_two_share (y k : Nat) :",
        f"    (inBracket none (some {b1['highYears']}) y k ∧ inBracket (some {b2['lowYears']}) (some {b2['highYears']}) y k) ↔",
        f"      y = {b1['highYears']} * k := by",
        f"  show ((True ∧ y ≤ {b1['highYears']} * k) ∧ ({b2['lowYears']} * k ≤ y ∧ y ≤ {b2['highYears']} * k)) ↔ _",
        "  simp only [true_and]",
        "  omega",
        "",
        "theorem brackets_two_three_share (y k : Nat) :",
        f"    (inBracket (some {b2['lowYears']}) (some {b2['highYears']}) y k ∧",
        f"      inBracket (some {b3['lowYears']}) (some {b3['highYears']}) y k) ↔ y = {b2['highYears']} * k := by",
        f"  show (({b2['lowYears']} * k ≤ y ∧ y ≤ {b2['highYears']} * k) ∧ ({b3['lowYears']} * k ≤ y ∧ y ≤ {b3['highYears']} * k)) ↔ _",
        "  omega",
        "",
        "/-- The last two never hold together: the last one starts strictly above. -/",
        "theorem last_two_brackets_never_overlap (y k : Nat) :",
        f"    ¬ (inBracket (some {b3['lowYears']}) (some {b3['highYears']}) y k ∧ overBracket {b4['lowYears']} y k) := by",
        f"  show ¬ (({b3['lowYears']} * k ≤ y ∧ y ≤ {b3['highYears']} * k) ∧ {b4['lowYears']} * k < y)",
        "  omega",
        "",
        "/-- Every term falls into at least one bracket. -/",
        "theorem every_term_has_a_bracket (y k : Nat) :",
        f"    inBracket none (some {b1['highYears']}) y k ∨ inBracket (some {b2['lowYears']}) (some {b2['highYears']}) y k ∨",
        f"      inBracket (some {b3['lowYears']}) (some {b3['highYears']}) y k ∨ overBracket {b4['lowYears']} y k := by",
        f"  show (True ∧ y ≤ {b1['highYears']} * k) ∨ ({b2['lowYears']} * k ≤ y ∧ y ≤ {b2['highYears']} * k) ∨",
        f"    ({b3['lowYears']} * k ≤ y ∧ y ≤ {b3['highYears']} * k) ∨ {b4['lowYears']} * k < y",
        "  simp only [true_and]",
        "  omega",
        "",
        "/-- The sums of neighbouring brackets meet at one number, so at a shared term the",
        "penalty may be anything from the lower bracket's floor to the higher one's ceiling. -/",
        "theorem bracket_sums_meet :",
        "    brackets.map (fun b => (b.sumLow, b.sumHigh)) =",
        f"      [({b1['sumLow']}, {b1['sumHigh']}), ({b2['sumLow']}, {b2['sumHigh']}), "
        f"({b3['sumLow']}, {b3['sumHigh']}), ({b4['sumLow']}, {b4['sumHigh']})] := by decide",
        "",
        "end ProcedureThresholds.Generated",
        "",
    ]
    return "\n".join(lines)


def build(corpus: Path, skeleton: Path) -> dict:
    self_test()
    if git_head(corpus) != CORPUS_COMMIT:
        raise SystemExit("source-of-truth HEAD is not the pinned commit")
    if git_head(skeleton) != SKELETON_COMMIT:
        raise SystemExit("skeleton HEAD is not the pinned commit")
    conditions: list[dict] = []
    brackets: list[dict] = []
    other: dict[str, list[int]] = {}
    acts = {}
    for name, pin in ACTS.items():
        act = corpus / "acts" / pin["nreg"]
        meta = json.loads((act / "meta.json").read_text(encoding="utf-8"))
        if sha256(act / "source.htm") != pin["sourceSha256"] or meta["sha256"] != pin["sourceSha256"]:
            raise SystemExit(f"{name}: source.htm hash does not match the pin")
        if meta["nreg"] != pin["nreg"] or meta["edition_date"] != pin["editionDate"]:
            raise SystemExit(f"{name}: meta.json does not match the pin")
        text_path = act / "text.md"
        parsed = walk(text_path.read_text(encoding="utf-8").splitlines(), name)
        if parsed["headings"] != pin["articles"]:
            raise ParseError(f"{name}: heading count {parsed['headings']}")
        conditions += parsed["conditions"]
        brackets += parsed["brackets"]
        other[name] = parsed["other"]
        acts[name] = {
            "nreg": pin["nreg"],
            "editionDate": pin["editionDate"],
            "sourceSha256": pin["sourceSha256"],
            "textSha256": sha256(text_path),
            "articleCount": parsed["headings"],
        }
    for record in conditions:
        record["role"] = ROLES.get((record["act"], record["line"], record["person"]))
    data = {
        "corpusCommit": CORPUS_COMMIT,
        "skeletonCommit": SKELETON_COMMIT,
        "acts": acts,
        "conditions": conditions,
        "otherLines": other,
        "brackets": brackets,
    }
    data["pairs"] = pairs_of(conditions)
    data["counts"] = {"condition": len(conditions), "pair": len(data["pairs"]), "bracket": len(brackets)}
    check_against_skeleton(conditions + brackets, skeleton)
    check_corpus(data)
    return data


def write_outputs(data: dict) -> None:
    data_path = ROOT / "data" / "procedure.json"
    lean_path = ROOT / "ProcedureThresholds" / "Generated.lean"
    data_path.parent.mkdir(parents=True, exist_ok=True)
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lean_path.write_text(emit_lean(data), encoding="utf-8")


def main() -> None:
    corpus = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CORPUS
    skeleton = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_SKELETON
    data = build(corpus, skeleton)
    write_outputs(data)
    print(data["counts"])
    for c in data["conditions"]:
        print(f"{c['act']} L{c['line']} art {c['article']} p{c['part']} {c['person']} {c['cmp']} {c['count']} {c['role']}")
    for pair in data["pairs"]:
        print(f"pair {pair['name']} {pair['firstLine']}/{pair['secondLine']} {pair['relation']}")
    for b in data["brackets"]:
        print(f"bracket L{b['line']} {b['lowYears']}..{b['highYears']} years, {b['sumLow']}..{b['sumHigh']}")


if __name__ == "__main__":
    main()
