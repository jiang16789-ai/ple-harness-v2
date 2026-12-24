#!/usr/bin/env python3
"""Regenerate the PLE dev-set writeup figures from ``docs/dev_stats.json``."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys
from typing import Any, Sequence

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import (  # noqa: E402
    FancyArrowPatch,
    FancyBboxPatch,
    Patch,
    Rectangle,
)


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_PATH = SCRIPT_DIR.parent / "dev_stats.json"
DEFAULT_OUTPUT_DIR = SCRIPT_DIR
FIGURE_SIZE = (16.0, 9.0)
FIGURE_DPI = 300

WHITE = "#FFFFFF"
INK = "#17212B"
MUTED = "#596675"
GRID = "#DDE3EA"
BLUE = "#2F6FA3"
DEEP_BLUE = "#174F78"
PALE_BLUE = "#EAF2F8"
TEAL = "#267B84"
AMBER = "#D9972B"
PALE_AMBER = "#FFF5E3"
RED = "#C4544D"
PALE_RED = "#FAECEA"

SCORE_BANDS = (
    ("<0.2", RED),
    ("0.2–0.4", AMBER),
    ("0.4–0.9", BLUE),
    ("≥0.9", DEEP_BLUE),
)

SHORT_TASK_IDS = {
    "backfeed-energization-reply": "backfeed-energization",
    "cooling-water-flush-plan": "cooling-water-flush",
    "data-hall-device-takeoff": "data-hall-takeoff",
    "data-hall-mep-routing-offset": "mep-routing-offset",
    "division-26-specifications": "division-26-specs",
    "emergency-spillway-check": "emergency-spillway",
    "engineers-estimate-check": "engineer-estimate-check",
    "fill-compaction-acceptance": "fill-compaction",
    "fire-test-validation-memo": "fire-test-validation",
    "footing-settlement-verification": "footing-settlement",
    "heat-rejection-life-cycle-cost": "heat-rejection-LCC",
    "permission-to-operate-memo": "permission-to-operate",
    "pre-application-capacity-response": "pre-app-capacity",
    "seismic-diaphragm-shear": "seismic-diaphragm",
    "shoring-design-verification": "shoring-design-verify",
    "solar-supplemental-review": "solar-supp-review",
    "solar-witness-test-package": "solar-witness-package",
}


@dataclass(frozen=True)
class TaskResult:
    """Validated values used by the figures for one dev task."""

    task_id: str
    score: float
    seconds: int
    input_tokens: int
    cache_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class Summary:
    """Aggregate statistics derived from a collection of task results."""

    count: int
    score_sum: float
    mean_score: float
    min_score: float
    max_score: float
    min_seconds: int
    max_seconds: int
    mean_input_tokens: float
    cache_share: float
    min_output_tokens: int
    max_output_tokens: int
    perfect_count: int
    seconds_correlation: float
    input_correlation: float


def _numeric(value: Any, field: str, index: int) -> float:
    """Return a finite numeric value or raise a field-specific error."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"record {index}: {field} must be numeric")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"record {index}: {field} must be finite")
    return number


def _integer(value: Any, field: str, index: int, *, minimum: int = 0) -> int:
    """Return an integer at or above ``minimum`` or raise a clear error."""

    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"record {index}: {field} must be an integer")
    if value < minimum:
        raise ValueError(f"record {index}: {field} must be >= {minimum}")
    return value


def validate_tasks(payload: Any) -> list[TaskResult]:
    """Validate the dev-results schema and return immutable plotting records."""

    if not isinstance(payload, list) or not payload:
        raise ValueError("dev stats must be a non-empty JSON list")

    records: list[TaskResult] = []
    seen_ids: set[str] = set()
    for index, raw in enumerate(payload):
        if not isinstance(raw, dict):
            raise ValueError(f"record {index}: expected a JSON object")

        task_id = raw.get("id")
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError(f"record {index}: id must be a non-empty string")
        if task_id in seen_ids:
            raise ValueError(f"record {index}: duplicate id {task_id!r}")
        seen_ids.add(task_id)

        if raw.get("measured") is not True:
            raise ValueError(f"record {index}: measured must be true")
        if raw.get("status") != "ok":
            raise ValueError(f"record {index}: status must be 'ok'")
        if not isinstance(raw.get("kind"), str):
            raise ValueError(f"record {index}: kind must be a string")
        if not isinstance(raw.get("graded_by"), str):
            raise ValueError(f"record {index}: graded_by must be a string")
        if "claimed" not in raw or raw["claimed"] is not None:
            raise ValueError(f"record {index}: claimed must be null")

        score = _numeric(raw.get("score"), "score", index)
        if not 0.0 <= score <= 1.0:
            raise ValueError(f"record {index}: score must be within [0, 1]")
        seconds = _integer(raw.get("seconds"), "seconds", index, minimum=1)

        tokens = raw.get("tokens")
        if not isinstance(tokens, dict):
            raise ValueError(f"record {index}: tokens must be an object")
        input_tokens = _integer(tokens.get("input"), "tokens.input", index)
        cache_tokens = _integer(tokens.get("cache"), "tokens.cache", index)
        output_tokens = _integer(tokens.get("output"), "tokens.output", index)
        if input_tokens == 0:
            raise ValueError(f"record {index}: tokens.input must be positive")
        if cache_tokens > input_tokens:
            raise ValueError(
                f"record {index}: tokens.cache cannot exceed tokens.input"
            )

        records.append(
            TaskResult(
                task_id=task_id,
                score=score,
                seconds=seconds,
                input_tokens=input_tokens,
                cache_tokens=cache_tokens,
                output_tokens=output_tokens,
            )
        )
    return records


def load_tasks(path: Path) -> list[TaskResult]:
    """Load and validate task results from a UTF-8 JSON file."""

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc
    return validate_tasks(payload)


def pearson_correlation(left: Sequence[float], right: Sequence[float]) -> float:
    """Compute Pearson's r without adding a statistical-library dependency."""

    if len(left) != len(right) or len(left) < 2:
        raise ValueError("correlation requires equal sequences of length >= 2")
    left_mean = sum(left) / len(left)
    right_mean = sum(right) / len(right)
    covariance = sum(
        (left_value - left_mean) * (right_value - right_mean)
        for left_value, right_value in zip(left, right, strict=True)
    )
    left_scale = math.sqrt(sum((value - left_mean) ** 2 for value in left))
    right_scale = math.sqrt(sum((value - right_mean) ** 2 for value in right))
    if left_scale == 0.0 or right_scale == 0.0:
        return math.nan
    return covariance / (left_scale * right_scale)


def summarize(tasks: Sequence[TaskResult]) -> Summary:
    """Derive all headline statistics used across the four figures."""

    if not tasks:
        raise ValueError("cannot summarize an empty task collection")
    scores = [task.score for task in tasks]
    seconds = [float(task.seconds) for task in tasks]
    input_tokens = [float(task.input_tokens) for task in tasks]
    total_input = sum(task.input_tokens for task in tasks)
    return Summary(
        count=len(tasks),
        score_sum=sum(scores),
        mean_score=sum(scores) / len(tasks),
        min_score=min(scores),
        max_score=max(scores),
        min_seconds=min(task.seconds for task in tasks),
        max_seconds=max(task.seconds for task in tasks),
        mean_input_tokens=total_input / len(tasks),
        cache_share=sum(task.cache_tokens for task in tasks) / total_input,
        min_output_tokens=min(task.output_tokens for task in tasks),
        max_output_tokens=max(task.output_tokens for task in tasks),
        perfect_count=sum(task.score == 1.0 for task in tasks),
        seconds_correlation=pearson_correlation(seconds, scores),
        input_correlation=pearson_correlation(input_tokens, scores),
    )


def configure_style() -> None:
    """Apply a deterministic, publication-oriented Matplotlib style."""

    plt.rcParams.update(
        {
            "figure.facecolor": WHITE,
            "axes.facecolor": WHITE,
            "savefig.facecolor": WHITE,
            "font.family": "DejaVu Sans",
            "font.size": 12,
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.titlecolor": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.edgecolor": GRID,
            "axes.linewidth": 0.8,
            "figure.dpi": 100,
            "savefig.dpi": FIGURE_DPI,
        }
    )


def save_figure(figure: Figure, path: Path) -> None:
    """Save a fixed-size white PNG and close its Matplotlib resources."""

    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(
        path,
        dpi=FIGURE_DPI,
        facecolor=WHITE,
        edgecolor="none",
        metadata={"Software": "Matplotlib; docs/figures/make_figures.py"},
    )
    plt.close(figure)


def make_cover(summary: Summary, output_path: Path) -> None:
    """Create the white-background title card and its three findings."""

    figure = plt.figure(figsize=FIGURE_SIZE, facecolor=WHITE)
    axis = figure.add_axes((0.0, 0.0, 1.0, 1.0))
    axis.set_xlim(0.0, 1.0)
    axis.set_ylim(0.0, 1.0)
    axis.axis("off")

    axis.add_patch(Rectangle((0.0, 0.965), 1.0, 0.035, color=DEEP_BLUE))
    axis.text(
        0.075,
        0.885,
        "PHYSICAL-ENGINEERING'S LAST EXAM  /  DEV SET",
        color=BLUE,
        fontsize=14,
        fontweight="bold",
        va="center",
    )
    axis.text(
        0.075,
        0.785,
        f"PLE dev: {summary.count}/{summary.count} tasks graded",
        fontsize=34,
        fontweight="bold",
        va="center",
    )
    axis.text(
        0.075,
        0.705,
        "budget-capped minimal harness  ·  deepseek-flash  ·  "
        "AGENT_BUDGET_SEC=3600",
        color=MUTED,
        fontsize=16,
        va="center",
    )

    axis.text(
        0.075,
        0.495,
        f"{summary.mean_score:.3f}",
        color=DEEP_BLUE,
        fontsize=78,
        fontweight="bold",
        va="center",
    )
    axis.text(
        0.082,
        0.385,
        "MEAN SCORE",
        color=MUTED,
        fontsize=14,
        fontweight="bold",
        va="center",
    )
    axis.plot((0.315, 0.315), (0.37, 0.61), color=GRID, linewidth=1.5)

    metrics = (
        (str(summary.count), "measured tasks"),
        (f"{summary.score_sum:.2f}", "total score"),
        (f"{summary.min_score:.1f}–{summary.max_score:.1f}", "score range"),
    )
    metric_x = (0.38, 0.57, 0.76)
    for x_position, (value, label) in zip(metric_x, metrics, strict=True):
        axis.text(
            x_position,
            0.515,
            value,
            color=INK,
            fontsize=31,
            fontweight="bold",
            va="center",
        )
        axis.text(
            x_position,
            0.445,
            label,
            color=MUTED,
            fontsize=13,
            va="center",
        )

    perfect_noun = "task" if summary.perfect_count == 1 else "tasks"
    highlights = (
        (RED, "Hard feasibility gates dominate failures"),
        (AMBER, "No detectable score–cost correlation"),
        (BLUE, f"{summary.perfect_count} {perfect_noun} at 1.0"),
    )
    card_x = (0.075, 0.385, 0.695)
    for x_position, (accent, text) in zip(card_x, highlights, strict=True):
        axis.add_patch(
            FancyBboxPatch(
                (x_position, 0.135),
                0.265,
                0.13,
                boxstyle="round,pad=0.012,rounding_size=0.012",
                linewidth=0.9,
                edgecolor=GRID,
                facecolor="#F8FAFC",
            )
        )
        axis.add_patch(
            Rectangle((x_position, 0.135), 0.008, 0.13, color=accent, linewidth=0)
        )
        axis.text(
            x_position + 0.025,
            0.20,
            text,
            fontsize=12.5,
            fontweight="bold",
            va="center",
        )

    save_figure(figure, output_path)


def _architecture_box(
    axis: Any,
    bounds: tuple[float, float, float, float],
    title: str,
    body: str,
    accent: str,
    fill: str,
) -> None:
    """Draw one consistently styled box in architecture-axis coordinates."""

    x_position, y_position, width, height = bounds
    axis.add_patch(
        FancyBboxPatch(
            (x_position, y_position),
            width,
            height,
            boxstyle="round,pad=0.012,rounding_size=0.015",
            linewidth=1.4,
            edgecolor=accent,
            facecolor=fill,
        )
    )
    axis.add_patch(
        Rectangle(
            (x_position, y_position + height - 0.012),
            width,
            0.012,
            color=accent,
            linewidth=0,
        )
    )
    axis.text(
        x_position + 0.025,
        y_position + height - 0.075,
        title,
        fontsize=16,
        fontweight="bold",
        va="center",
    )
    axis.text(
        x_position + 0.025,
        y_position + height - 0.14,
        body,
        color=MUTED,
        fontsize=12.5,
        linespacing=1.55,
        va="top",
    )


def _architecture_arrow(
    axis: Any,
    start: tuple[float, float],
    end: tuple[float, float],
    label: str,
    *,
    bidirectional: bool = False,
    label_offset: tuple[float, float] = (0.0, 0.025),
) -> None:
    """Connect architecture boxes with a labelled directional arrow."""

    axis.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="<|-|>" if bidirectional else "-|>",
            mutation_scale=16,
            linewidth=1.7,
            color=INK,
            shrinkA=1,
            shrinkB=1,
        )
    )
    midpoint_x = (start[0] + end[0]) / 2 + label_offset[0]
    midpoint_y = (start[1] + end[1]) / 2 + label_offset[1]
    axis.text(
        midpoint_x,
        midpoint_y,
        label,
        color=MUTED,
        fontsize=10.5,
        ha="center",
        va="center",
        bbox={"facecolor": WHITE, "edgecolor": "none", "pad": 1.5},
    )


def make_architecture(output_path: Path) -> None:
    """Create the minimal harness architecture diagram."""

    figure = plt.figure(figsize=FIGURE_SIZE, facecolor=WHITE)
    axis = figure.add_axes((0.0, 0.0, 1.0, 1.0))
    axis.set_xlim(0.0, 1.0)
    axis.set_ylim(0.0, 1.0)
    axis.axis("off")

    axis.text(
        0.055,
        0.91,
        "Minimal PLE harness: one loop, three tools, explicit time budget",
        fontsize=26,
        fontweight="bold",
        va="center",
    )
    axis.text(
        0.055,
        0.855,
        "The model acts through serve.py; grading reads the finalized task files.",
        color=MUTED,
        fontsize=13,
        va="center",
    )

    task_bounds = (0.055, 0.515, 0.195, 0.245)
    agent_bounds = (0.315, 0.46, 0.31, 0.355)
    model_bounds = (0.69, 0.515, 0.255, 0.245)
    grader_bounds = (0.315, 0.135, 0.31, 0.19)
    artifact_bounds = (0.69, 0.135, 0.255, 0.19)

    _architecture_box(
        axis,
        task_bounds,
        "PLE dev task container",
        "filesystem/\ninstruction.md",
        BLUE,
        PALE_BLUE,
    )
    _architecture_box(
        axis,
        agent_bounds,
        "serve.py agent loop",
        "system prompt\n3 tools: bash · read_file · write_file\n"
        "WRAP_UP 240 s\nAGENT_BUDGET_SEC=3600",
        DEEP_BLUE,
        "#F4F8FB",
    )
    _architecture_box(
        axis,
        model_bounds,
        "Model",
        "deepseek-flash  [dev]\ngoogle-cloud/gemini-3.8-flash\n[submitted]",
        TEAL,
        "#EEF7F7",
    )
    _architecture_box(
        axis,
        grader_bounds,
        "Grader",
        "deterministic checks\nrubric LLM judge",
        AMBER,
        PALE_AMBER,
    )
    _architecture_box(
        axis,
        artifact_bounds,
        "artifacts/ in harness",
        "deliverables · scores\nrun records",
        BLUE,
        PALE_BLUE,
    )

    _architecture_arrow(axis, (0.25, 0.638), (0.315, 0.638), "task context")
    _architecture_arrow(
        axis,
        (0.625, 0.638),
        (0.69, 0.638),
        "API / tool loop",
        bidirectional=True,
    )
    _architecture_arrow(
        axis,
        (0.47, 0.46),
        (0.47, 0.325),
        "finalized files",
        label_offset=(0.065, 0.0),
    )
    _architecture_arrow(
        axis,
        (0.625, 0.23),
        (0.69, 0.23),
        "score + export",
    )

    axis.text(
        0.055,
        0.055,
        "Budget guard: in-flight calls are cancelled at the dev deadline; "
        "the final 240 s are reserved for wrap-up.",
        color=MUTED,
        fontsize=11.5,
        va="center",
    )

    save_figure(figure, output_path)


def score_band(score: float) -> tuple[str, str]:
    """Return the requested band label and color for a score."""

    if score < 0.2:
        return SCORE_BANDS[0]
    if score < 0.4:
        return SCORE_BANDS[1]
    if score < 0.9:
        return SCORE_BANDS[2]
    return SCORE_BANDS[3]


def short_task_id(task_id: str) -> str:
    """Return a concise, unique display label for a known long task ID."""

    return SHORT_TASK_IDS.get(task_id, task_id)


def _band_legend_handles(*, markers: bool) -> list[Any]:
    """Build consistent score-band legend handles for points or bars."""

    if markers:
        return [
            Line2D(
                [0],
                [0],
                marker="o",
                linestyle="none",
                markerfacecolor=color,
                markeredgecolor=WHITE,
                markeredgewidth=0.8,
                markersize=8,
                label=label,
            )
            for label, color in SCORE_BANDS
        ]
    return [
        Patch(facecolor=color, edgecolor="none", label=label)
        for label, color in SCORE_BANDS
    ]


def _format_correlation(value: float) -> str:
    """Format a signed correlation or return n/a for a constant sample."""

    if math.isnan(value):
        return "n/a"
    return f"{value:+.2f}".replace("-", "−")


def make_score_vs_cost(
    tasks: Sequence[TaskResult], summary: Summary, output_path: Path
) -> None:
    """Create score-versus-time and score-versus-input-token scatter panels."""

    figure, axes = plt.subplots(1, 2, figsize=FIGURE_SIZE, sharey=True)
    figure.subplots_adjust(left=0.065, right=0.97, top=0.78, bottom=0.16, wspace=0.11)
    figure.suptitle(
        f"No score–cost correlation — {summary.count} dev tasks",
        x=0.065,
        y=0.93,
        ha="left",
        fontsize=26,
        fontweight="bold",
    )
    figure.text(
        0.065,
        0.865,
        "Observed Pearson r: "
        f"{_format_correlation(summary.seconds_correlation)} wall-clock  ·  "
        f"{_format_correlation(summary.input_correlation)} input tokens  ·  "
        f"dashed line = mean {summary.mean_score:.3f}",
        color=MUTED,
        fontsize=13,
        ha="left",
    )

    scores = [task.score for task in tasks]
    seconds = [task.seconds for task in tasks]
    input_millions = [task.input_tokens / 1_000_000 for task in tasks]
    point_colors = [score_band(task.score)[1] for task in tasks]
    panels = (
        (axes[0], seconds, "A  ·  Wall-clock time", "Seconds per task"),
        (
            axes[1],
            input_millions,
            "B  ·  Input token volume",
            "Input tokens (millions, incl. cached)",
        ),
    )

    for axis, x_values, title, x_label in panels:
        axis.scatter(
            x_values,
            scores,
            s=92,
            c=point_colors,
            edgecolors=WHITE,
            linewidths=1.1,
            alpha=0.96,
            zorder=3,
        )
        axis.axhline(
            summary.mean_score,
            color=INK,
            linewidth=1.4,
            linestyle=(0, (5, 4)),
            zorder=1,
        )
        axis.set_title(title, loc="left", fontsize=16, fontweight="bold", pad=14)
        axis.set_xlabel(x_label, fontsize=13, labelpad=10)
        axis.set_ylim(-0.035, 1.055)
        axis.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
        axis.grid(axis="y", color=GRID, linewidth=0.9, alpha=0.8)
        axis.set_axisbelow(True)
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(axis="both", labelsize=11.5)
        axis.margins(x=0.08)
        axis.text(
            0.985,
            summary.mean_score + 0.018,
            f"mean {summary.mean_score:.3f}",
            transform=axis.get_yaxis_transform(),
            color=INK,
            fontsize=10.5,
            fontweight="bold",
            ha="right",
            va="bottom",
            bbox={"facecolor": WHITE, "edgecolor": "none", "pad": 1.5},
        )

    axes[0].set_ylabel("Dev task score", fontsize=13, labelpad=10)
    perfect_task = next((task for task in tasks if task.score == 1.0), None)
    fastest_task = min(tasks, key=lambda task: (task.seconds, task.task_id))
    if perfect_task is not None:
        axes[0].annotate(
            f"{perfect_task.task_id}\nperfect · {perfect_task.seconds} s",
            xy=(perfect_task.seconds, perfect_task.score),
            xytext=(42, -48),
            textcoords="offset points",
            fontsize=10.5,
            fontweight="bold",
            color=DEEP_BLUE,
            arrowprops={
                "arrowstyle": "-",
                "color": DEEP_BLUE,
                "linewidth": 1.2,
                "connectionstyle": "arc3,rad=0.12",
            },
            ha="left",
            va="top",
        )
    axes[0].annotate(
        f"{fastest_task.task_id}\ncheapest by wall-clock · "
        f"{fastest_task.seconds} s · "
        f"score {fastest_task.score:.3f}",
        xy=(fastest_task.seconds, fastest_task.score),
        xytext=(38, 42),
        textcoords="offset points",
        fontsize=10.5,
        fontweight="bold",
        color=RED,
        arrowprops={
            "arrowstyle": "-",
            "color": RED,
            "linewidth": 1.2,
            "connectionstyle": "arc3,rad=-0.12",
        },
        ha="left",
        va="bottom",
    )

    figure.legend(
        handles=_band_legend_handles(markers=True),
        title="Score band",
        ncol=4,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.052),
        frameon=False,
        fontsize=10.5,
        title_fontsize=10.5,
        handletextpad=0.5,
        columnspacing=1.8,
    )
    figure.text(
        0.97,
        0.045,
        f"All runs: {summary.min_seconds}–{summary.max_seconds:,} s  ·  "
        f"3,600 s cap  ·  {summary.cache_share:.1%} of input tokens cached",
        color=MUTED,
        fontsize=10.5,
        ha="right",
    )

    save_figure(figure, output_path)


def make_failure_breakdown(
    tasks: Sequence[TaskResult], summary: Summary, output_path: Path
) -> None:
    """Create a sorted, band-colored horizontal bar chart for all tasks."""

    ordered = sorted(tasks, key=lambda task: (-task.score, task.task_id))
    labels = [short_task_id(task.task_id) for task in ordered]
    if len(labels) != len(set(labels)):
        raise ValueError("short task labels must remain unique")

    scores = [task.score for task in ordered]
    colors = [score_band(task.score)[1] for task in ordered]
    positions = list(range(len(ordered)))
    band_counts = {
        band_label: sum(score_band(task.score)[0] == band_label for task in ordered)
        for band_label, _ in SCORE_BANDS
    }
    lowest_count = min(8, len(ordered))

    figure, axis = plt.subplots(figsize=FIGURE_SIZE)
    figure.subplots_adjust(left=0.27, right=0.955, top=0.80, bottom=0.10)
    figure.suptitle(
        f"Dev task score breakdown — {summary.count}/{summary.count} graded",
        x=0.055,
        y=0.94,
        ha="left",
        fontsize=26,
        fontweight="bold",
    )
    figure.text(
        0.055,
        0.875,
        "Sorted high to low  ·  "
        + "  ·  ".join(
            f"{band_label}: {band_counts[band_label]}"
            for band_label, _ in SCORE_BANDS
        )
        + f"  ·  bold labels = {lowest_count} lowest",
        color=MUTED,
        fontsize=13,
        ha="left",
    )

    axis.barh(
        positions,
        scores,
        height=0.68,
        color=colors,
        edgecolor="none",
        zorder=2,
    )
    axis.axvline(
        summary.mean_score,
        color=INK,
        linewidth=1.5,
        linestyle=(0, (5, 4)),
        zorder=3,
    )
    axis.text(
        summary.mean_score + 0.012,
        -0.72,
        f"mean {summary.mean_score:.3f}",
        fontsize=10.5,
        fontweight="bold",
        color=INK,
        ha="left",
        va="center",
        bbox={"facecolor": WHITE, "edgecolor": "none", "pad": 1.5},
    )
    axis.set_yticks(positions, labels)
    axis.invert_yaxis()
    axis.set_xlim(0.0, 1.075)
    axis.set_xlabel("Dev task score", fontsize=13, labelpad=10)
    axis.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    axis.grid(axis="x", color=GRID, linewidth=0.9, alpha=0.85)
    axis.set_axisbelow(True)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(axis="x", labelsize=11.5)
    axis.tick_params(axis="y", labelsize=9.7, length=0, pad=8)

    lowest_positions = set(positions[-lowest_count:])
    for tick_position, tick_label in zip(positions, axis.get_yticklabels(), strict=True):
        if tick_position in lowest_positions:
            tick_label.set_fontweight("bold")
            tick_label.set_color(INK)

    for position in sorted(lowest_positions):
        task = ordered[position]
        axis.text(
            max(task.score + 0.012, 0.012),
            position,
            f"{task.score:.3f}",
            color=INK,
            fontsize=9.5,
            fontweight="bold",
            ha="left",
            va="center",
            zorder=4,
        )

    axis.legend(
        handles=_band_legend_handles(markers=False),
        title="Score band",
        ncol=4,
        loc="lower right",
        bbox_to_anchor=(1.0, 1.012),
        frameon=False,
        fontsize=10.5,
        title_fontsize=10.5,
        handlelength=1.4,
        columnspacing=1.5,
    )
    save_figure(figure, output_path)


def generate_figures(
    tasks: Sequence[TaskResult], summary: Summary, output_dir: Path
) -> list[Path]:
    """Generate all four writeup figures from validated task results."""

    configure_style()
    outputs = [
        output_dir / "cover.png",
        output_dir / "fig1_architecture.png",
        output_dir / "fig2_score_vs_cost.png",
        output_dir / "fig3_failure_breakdown.png",
    ]
    make_cover(summary, outputs[0])
    make_architecture(outputs[1])
    make_score_vs_cost(tasks, summary, outputs[2])
    make_failure_breakdown(tasks, summary, outputs[3])
    return outputs


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse paths and the validation-only smoke-test option."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="validate the input and print derived statistics without plotting",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Validate the input and regenerate the requested figures."""

    args = parse_args(argv)
    try:
        tasks = load_tasks(args.data)
        summary = summarize(tasks)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.validate_only:
        print(
            f"validated {summary.count} tasks: sum={summary.score_sum:.6f}, "
            f"mean={summary.mean_score:.6f}"
        )
        return 0

    try:
        outputs = generate_figures(tasks, summary, args.output_dir)
    except (OSError, ValueError) as exc:
        print(f"error: cannot generate figures: {exc}", file=sys.stderr)
        return 2
    for output in outputs:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
