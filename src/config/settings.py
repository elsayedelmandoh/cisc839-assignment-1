"""Project-wide constants and configuration."""

import pathlib

# ── Paths ────────────────────────────────────────────────────────────────
ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
DATA_DIR = ROOT_DIR / "data"
CLEAN_DIR = ROOT_DIR / "clean_data"
FIG_DIR = ROOT_DIR / "figs"
ANALYSIS_DIR = ROOT_DIR / "analysis"
SCOPE_DIR = ROOT_DIR / "AIDev-pop"

# ── HuggingFace dataset ─────────────────────────────────────────────────
HF_ROOT = "hf://datasets/hao-li/AIDev"

# ── Filtering thresholds ────────────────────────────────────────────────
OUTLIER_PERCENTILE = 95  # remove top-5 % PRs by code churn

# ── Display: colours & ordering ─────────────────────────────────────────
COLOR_MAP: dict[str, str] = {
    "Human": "#56B4E9",
    "OpenAI_Codex": "#D55E00",
    "OpenAI Codex": "#D55E00",
    "Codex": "#F0E442",
    "Devin": "#009E73",
    "Copilot": "#0072B2",
    "GitHub Copilot": "#0072B2",
    "Cursor": "#785EF0",
    "Claude_Code": "#DC267F",
    "Claude Code": "#DC267F",
}

NAME_MAPPING: dict[str, str] = {
    "OpenAI_Codex": "OpenAI Codex",
    "Codex": "OpenAI Codex",
    "Devin": "Devin",
    "Copilot": "GitHub Copilot",
    "Cursor": "Cursor",
    "Claude_Code": "Claude Code",
    "Claude": "Claude Code",
    "Human": "Human",
    "OpenAI Codex": "OpenAI Codex",
    "GitHub Copilot": "GitHub Copilot",
    "Claude Code": "Claude Code",
}

# Back-fill any NAME_MAPPING aliases missing from COLOR_MAP
for _key, _value in NAME_MAPPING.items():
    if _key not in COLOR_MAP:
        COLOR_MAP[_key] = COLOR_MAP[_value]

PREFER_ORDER: list[str] = [
    "Human",
    "OpenAI_Codex",
    "Devin",
    "Copilot",
    "Cursor",
    "Claude_Code",
]

FLOW_ORDER: list[str] = [
    "feat",
    "fix",
    "perf",
    "refactor",
    "style",
    "docs",
    "test",
    "chore",
    "build",
    "ci",
    "other",
]
