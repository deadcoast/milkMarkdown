# Central rule→severity mapping. Keep conservative defaults and override here.
# Nametypes: severity keys are "err" | "warn" | "info".
RULE_SEVERITY = {
    # Long lines are often CI-breaking in house styles → treat as error
    "MD013": "err",
    # Headings / spacing: warn by default, can escalate per team policy
    "MD001": "warn",
    "MD002": "warn",
    "MD022": "warn",
    "MD032": "warn",
    "MD041": "err",
}


def map_rule(rule_names: str) -> str:
    # rule_names may be "MD013,MD033" (comma-joined)
    for name in (rule_names or "").split(","):
        name = name.strip()
        if name in RULE_SEVERITY:
            return RULE_SEVERITY[name]
    # default: warn (not info) to keep attention high; adjust if desired
    return "warn"
