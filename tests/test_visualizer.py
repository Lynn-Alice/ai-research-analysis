# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

from datetime import datetime, timezone

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from src import visualizer


def test_save_figure_adds_utc_generation_timestamp(tmp_path, monkeypatch):
    class FixedDateTime:
        @classmethod
        def now(cls, tz=None):
            assert tz is timezone.utc
            return datetime(2026, 12, 7, 14, 15, 16, tzinfo=timezone.utc)

    monkeypatch.setattr(visualizer, "datetime", FixedDateTime)
    monkeypatch.setattr(visualizer.config, "FIGURES_DIR", tmp_path)

    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])

    visualizer._save_figure(fig, "timestamp.png")

    timestamp = fig.texts[-1]
    assert timestamp.get_text() == "生成于 2026-12-07 14:15:16 UTC"
    assert timestamp.get_position() == (0.995, 0.012)
    assert timestamp.get_ha() == "right"

    output_path = tmp_path / "timestamp.png"
    assert output_path.is_file()
    assert output_path.stat().st_size > 0
