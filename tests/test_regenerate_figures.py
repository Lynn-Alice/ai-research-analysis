# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

from datetime import datetime, timezone

import pandas as pd
import pytest

from scripts import regenerate_figures


def test_latest_fetch_date_uses_cached_utc_date():
    counts = pd.DataFrame(
        {
            "year": [2026, 2026, 2025],
            "fetched_at": [
                "2026-12-06",
                "2026-12-07",
                "2025-12-31",
            ],
        }
    )

    assert regenerate_figures._latest_fetch_date(
        counts,
        2026,
    ).isoformat() == "2026-12-07"


def test_latest_fetch_date_rejects_missing_date():
    counts = pd.DataFrame(
        {
            "year": [2026],
            "fetched_at": [None],
        }
    )

    with pytest.raises(RuntimeError, match="缺少有效的 fetched_at"):
        regenerate_figures._latest_fetch_date(counts, 2026)


def test_regenerate_figures_uses_cached_inputs_only(tmp_path, monkeypatch):
    fixed_now = datetime(2026, 12, 7, tzinfo=timezone.utc)

    class FixedDateTime:
        @classmethod
        def now(cls, tz=None):
            assert tz is timezone.utc
            return fixed_now

    monkeypatch.setattr(regenerate_figures, "datetime", FixedDateTime)

    counts_path = tmp_path / "counts.csv"
    samples_path = tmp_path / "samples.csv"
    mapping_path = tmp_path / "category_map.csv"

    pd.DataFrame(
        {
            "year": [2026],
            "fetched_at": ["2026-12-07"],
        }
    ).to_csv(counts_path, index=False)
    samples_path.write_text("cached samples", encoding="utf-8")
    mapping_path.write_text("cached mapping", encoding="utf-8")

    monkeypatch.setattr(regenerate_figures.config, "COUNTS_CSV", counts_path)
    monkeypatch.setattr(regenerate_figures.config, "SAMPLES_CSV", samples_path)
    monkeypatch.setattr(
        regenerate_figures.config,
        "CATEGORY_MAP_CSV",
        mapping_path,
    )

    years = [2024, 2025, 2026]
    wide = pd.DataFrame(
        {
            "cs.AI": [10, 11, 12],
            "cs.CL": [20, 21, 22],
            "cs.CV": [30, 31, 32],
            "cs.LG": [40, 41, 42],
            "cs.RO": [50, 51, 52],
            "cs.IR": [60, 61, 62],
            "cs.SD": [70, 71, 72],
            "UNION": [100, 110, 120],
        },
        index=years,
    )
    shares = pd.DataFrame(
        {
            category: [0.1, 0.2, 0.3]
            for category in [
                "cs.CL",
                "cs.CV",
                "cs.LG",
                "cs.RO",
                "cs.IR",
                "cs.SD",
            ]
        },
        index=years,
    )
    correlation = object()

    monkeypatch.setattr(
        regenerate_figures.analyzer,
        "load_counts",
        lambda: wide,
    )
    monkeypatch.setattr(
        regenerate_figures.analyzer,
        "share_table",
        lambda _: shares,
    )
    monkeypatch.setattr(
        regenerate_figures.analyzer,
        "share_correlation",
        lambda _: correlation,
    )

    directions = [
        category
        for category in regenerate_figures.config.DIRECTION_CATEGORIES
        if category != "cs.AI"
    ]
    samples = pd.DataFrame(
        {
            "primary_category": [
                category
                for category in directions
                for _ in range(5)
            ]
        }
    )
    monkeypatch.setattr(
        regenerate_figures.classifier,
        "load_balanced_samples",
        lambda requested: samples
        if requested == directions
        else pytest.fail("unexpected category selection"),
    )
    monkeypatch.setattr(
        regenerate_figures.classifier,
        "split_data",
        lambda _: ("X_train", "X_test", "y_train", "y_test"),
    )

    class FakeModel:
        def fit(self, X, y):
            assert X == "X_train"
            assert y == "y_train"
            return self

    monkeypatch.setattr(
        regenerate_figures.classifier,
        "build_model",
        lambda estimator: FakeModel(),
    )
    monkeypatch.setattr(
        regenerate_figures.classifier,
        "evaluate",
        lambda model, X, y: ("confusion-matrix", "report"),
    )

    generated = {}
    monkeypatch.setattr(
        regenerate_figures.visualizer,
        "plot_share_trends",
        lambda table, as_of=None: generated.update(
            trend=(table, as_of)
        ),
    )
    monkeypatch.setattr(
        regenerate_figures.visualizer,
        "plot_correlation_heatmap",
        lambda matrix, period=None: generated.update(
            correlation=(matrix, period)
        ),
    )
    monkeypatch.setattr(
        regenerate_figures.visualizer,
        "plot_confusion_matrix",
        lambda matrix: generated.update(confusion=matrix),
    )

    regenerate_figures.regenerate_figures()

    assert generated["trend"][0] is shares
    assert generated["trend"][1] == pd.Timestamp("2026-12-07").date()
    assert generated["correlation"][0] is correlation
    assert generated["correlation"][1] == (2024, 2025)
    assert generated["confusion"] == "confusion-matrix"


def test_regenerate_figures_fails_when_cache_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(
        regenerate_figures.config,
        "COUNTS_CSV",
        tmp_path / "missing-counts.csv",
    )
    monkeypatch.setattr(
        regenerate_figures.config,
        "SAMPLES_CSV",
        tmp_path / "missing-samples.csv",
    )
    monkeypatch.setattr(
        regenerate_figures.config,
        "CATEGORY_MAP_CSV",
        tmp_path / "missing-map.csv",
    )

    with pytest.raises(FileNotFoundError, match="无法离线重新生成图表"):
        regenerate_figures.regenerate_figures()
