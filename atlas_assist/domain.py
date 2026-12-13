"""Editorial checks for a local issue draft. See GUIDELINES.md and AGENTS.md."""

import re

DESCRIPTION = (
    "Compare a bounty draft's tier, labels, listed XTM and acceptance criteria. "
    "Supply the tier before any risk adjustment and mark risk areas explicitly."
)
TIERS = {"S": 15000, "M": 60000, "L": 150000, "XL": 450000}
TIER = {"type": "string", "enum": list(TIERS)}
SCHEMA = {
    "type": "object",
    "properties": {
        "base_tier": TIER,
        "draft_tier": TIER,
        "xtm": {"type": "integer", "minimum": 0, "maximum": 10**9},
        "labels": {"type": "array", "maxItems": 32,
                   "items": {"type": "string", "maxLength": 80}},
        "risk_areas": {"type": "array", "maxItems": 4, "items": {
            "type": "string", "enum": ["wallet", "signing", "bridge", "consensus"]}},
        "criteria": {"type": "array", "maxItems": 20,
                     "items": {"type": "string", "maxLength": 600}},
    },
    "required": ["base_tier", "draft_tier", "xtm", "labels", "risk_areas", "criteria"],
    "additionalProperties": False,
}
EXAMPLE = {
    "base_tier": "S", "draft_tier": "S", "xtm": 15000,
    "labels": ["bounty", "bounty-S"], "risk_areas": ["wallet"],
    "criteria": ["The example opens.", "A sample is shown.", "Add tests if feasible."],
}


def analyse(data: dict) -> dict:
    tier = data["draft_tier"]
    findings = []
    labels = data["labels"]
    sizes = [label for label in labels if label.startswith("bounty-")]
    if labels.count("bounty") != 1 or sizes != ["bounty-" + tier] or "E-bounty" in labels:
        findings.append(f"Align labels with bounty and bounty-{tier}. Remove legacy tiers.")
    if data["xtm"] != TIERS[tier]:
        findings.append(f"Reconcile the listed amount with tier {tier} in GUIDELINES.md.")
    expected = data["base_tier"]
    if data["risk_areas"]:
        order = list(TIERS)
        expected = None if expected == "XL" else order[order.index(expected) + 1]
        findings.append("Request additional risk review before deciding the tier.")
    if expected is None:
        findings.append("The adjustment exceeds XL. Refer sizing to a maintainer.")
    elif tier != expected:
        findings.append(f"Check the draft against the adjusted tier {expected}.")
    criteria = data["criteria"]
    if not 3 <= len(criteria) <= 5:
        findings.append("Provide three to five distinct criteria.")
    seen = {}
    for i, criterion in enumerate(criteria, 1):
        key = " ".join(criterion.casefold().split()).rstrip(".")
        if not key or re.search(r"\b(todo|tbd|if feasible|if possible|automatically)\b", key):
            findings.append(f"Specify a testable outcome for criterion {i}.")
        if key in seen:
            findings.append(f"Criterion {i} repeats criterion {seen[key]}.")
        seen.setdefault(key, i)
    return {
        "tier_after_risk_adjustment": expected,
        "findings": findings,
        "scope": "Draft only. A maintainer must assess scope, testability and final sizing.",
    }
