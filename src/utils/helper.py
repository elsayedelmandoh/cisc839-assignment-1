"""Project-wide helpers functions"""

from __future__ import annotations
import json
import pathlib
from typing import Any
import pandas as pd
from scipy import stats
from cliffs_delta import cliffs_delta
from src.config.settings import HF_ROOT, OUTLIER_PERCENTILE

def save_json(data: Any, filepath: str | pathlib.Path, indent: int = 2) -> None:
    """Write *data* to *filepath* as JSON."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent)


def read_json(filepath: str | pathlib.Path) -> Any:
    """Return JSON data loaded from *filepath*."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def filter_pr_df(df: pd.DataFrame, agent: str) -> pd.DataFrame:
    """Return *df* after applying agent-specific PR filters."""
    agent_key = agent.lower()
    if agent_key == "claude_code":
        mask = df["body"].str.contains("Co-Authored-By: Claude", case=False, na=False)
        return df.loc[mask]
    if agent_key == "copilot":
        mask = df["user"].str.lower() == "copilot"
        return df.loc[mask]
    return df


def mann_u_and_cliffs_delta(
    dist1: pd.Series, dist2: pd.Series
) -> tuple[float, float, float, str]:
    """Run Mann-Whitney U and Cliff's delta, return (u, p, d, size)."""
    d, size = cliffs_delta(dist1, dist2)
    u, p = stats.mannwhitneyu(dist1, dist2, alternative="two-sided")
    return u, p, d, size


def load_data() -> dict[str, pd.DataFrame]:
    """Load AIDev-pop tables from HuggingFace and return as a dict."""
    tables = {
        "pr":                  f"{HF_ROOT}/pull_request.parquet",
        "human_pr":            f"{HF_ROOT}/human_pull_request.parquet",
        "pr_reviews":          f"{HF_ROOT}/pr_reviews.parquet",
        "pr_review_comments":  f"{HF_ROOT}/pr_review_comments_v2.parquet",  # filename is _v2 on HF
        "pr_commit_details":   f"{HF_ROOT}/pr_commit_details.parquet",
        "pr_task_type":        f"{HF_ROOT}/pr_task_type.parquet",
        "human_pr_task_type":  f"{HF_ROOT}/human_pr_task_type.parquet",
    }
    data = {name: pd.read_parquet(path) for name, path in tables.items()}
    for name, df in data.items():
        print(f"  {name:25s} {len(df):>10,} rows")
    return data


def prepare_analysis_df(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Combine agentic + human PRs, filter merged, compute metrics,
    remove top-percentile outliers by code churn.

    Returns the analysis-ready dataframe.
    """
    pr_df = data["pr"].copy()
    human_pr_df = data["human_pr"].copy()

    human_pr_df["agent"] = "Human"
    human_pr_df["is_agentic"] = False
    pr_df["is_agentic"] = True

    all_prs = pd.concat([pr_df, human_pr_df], ignore_index=True)
    all_prs = all_prs[all_prs["merged_at"].notna()].copy()
    all_prs["created_at"] = pd.to_datetime(all_prs["created_at"])
    all_prs["merged_at"] = pd.to_datetime(all_prs["merged_at"])

    # ── Metric 1: formal review count per PR (from pr_reviews; agentic only) ──
    # Note: pr_reviews only covers agentic PRs; human PR review data is absent
    # from this dataset.  We set n_formal_reviews=NaN for human PRs and expose
    # has_review_data so downstream notebooks can filter appropriately.
    rev_df = data["pr_reviews"]
    formal_review_counts = (
        rev_df.groupby("pr_id").size().rename("n_formal_reviews")
    )
    all_prs = all_prs.merge(
        formal_review_counts, left_on="id", right_index=True, how="left",
    )
    all_prs["has_review_data"] = all_prs["n_formal_reviews"].notna()
    all_prs["n_formal_reviews"] = all_prs["n_formal_reviews"].fillna(0).astype(int)

    # ── Metric 1b: inline review-comment count per PR (agentic only) ──
    rc_df = data["pr_review_comments"]
    if "pr_id" in rc_df.columns:
        rc_pr_id = rc_df["pr_id"]
    else:
        rc_with_pr = rc_df.merge(
            rev_df[["id", "pr_id"]],
            left_on="pull_request_review_id",
            right_on="id",
            suffixes=("", "_review"),
        )
        rc_pr_id = rc_with_pr["pr_id"]

    review_comment_counts = rc_pr_id.value_counts().rename("n_review_comments")
    all_prs = all_prs.merge(
        review_comment_counts, left_on="id", right_index=True, how="left",
    )
    all_prs["n_review_comments"] = all_prs["n_review_comments"].fillna(0).astype(int)

    # ── Metric 2: time-to-merge (hours) ──
    all_prs["time_to_merge_hours"] = (
        (all_prs["merged_at"] - all_prs["created_at"]).dt.total_seconds() / 3600
    )

    churn = (
        data["pr_commit_details"]
        .groupby("pr_id")
        .agg(
            total_additions=("additions", "sum"),
            total_deletions=("deletions", "sum"),
            total_files_changed=("filename", "nunique"),
        )
    )
    churn["total_churn"] = churn["total_additions"] + churn["total_deletions"]
    all_prs = all_prs.merge(churn, left_on="id", right_index=True, how="left")
    all_prs["total_churn"] = all_prs["total_churn"].fillna(0)

    threshold = all_prs["total_churn"].quantile(OUTLIER_PERCENTILE / 100)
    before = len(all_prs)
    all_prs = all_prs[all_prs["total_churn"] <= threshold].copy()
    print(f"\n  Churn threshold (p{OUTLIER_PERCENTILE}): {threshold:,.0f} lines")
    print(f"  Outliers removed: {before - len(all_prs):,}")
    print(f"  Final PR count:   {len(all_prs):,}")

    return all_prs
