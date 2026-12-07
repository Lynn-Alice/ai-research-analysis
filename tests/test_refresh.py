# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

import json
from datetime import datetime, timedelta, timezone

from scripts import refresh


def write_state(path, refreshed_at):
    path.write_text(
        json.dumps({"last_successful_refresh_utc": refreshed_at.isoformat()}),
        encoding="utf-8",
    )


def test_should_skip_refresh_before_48_hours(tmp_path, monkeypatch):
    state_path = tmp_path / "refresh_state.json"
    write_state(state_path, datetime.now(timezone.utc) - timedelta(hours=47))
    monkeypatch.setattr(refresh, "STATE_PATH", state_path)

    assert refresh.should_skip_refresh() is True


def test_should_allow_refresh_after_48_hours(tmp_path, monkeypatch):
    state_path = tmp_path / "refresh_state.json"
    write_state(state_path, datetime.now(timezone.utc) - timedelta(hours=49))
    monkeypatch.setattr(refresh, "STATE_PATH", state_path)

    assert refresh.should_skip_refresh() is False


def test_force_refresh_bypasses_interval(tmp_path, monkeypatch):
    state_path = tmp_path / "refresh_state.json"
    write_state(state_path, datetime.now(timezone.utc) - timedelta(hours=1))
    monkeypatch.setattr(refresh, "STATE_PATH", state_path)

    assert refresh.should_skip_refresh(force=True) is False


def test_missing_refresh_state_allows_initial_refresh(tmp_path, monkeypatch):
    monkeypatch.setattr(refresh, "STATE_PATH", tmp_path / "missing.json")

    assert refresh.should_skip_refresh() is False
