# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

import pandas as pd
import pytest

import config
from src import fetcher


def paper(arxiv_id, primary_category, published="2019-12-01T12:00:00Z"):
    return {
        "arxiv_id": arxiv_id,
        "title": f"Title {arxiv_id}",
        "abstract": f"Abstract {arxiv_id}",
        "published": published,
        "primary_category": primary_category,
        "categories": primary_category,
    }


def test_fetch_papers_pages_until_primary_category_target_is_met(monkeypatch):
    pages = iter(
        [
            (
                4,
                [
                    paper("already-cachedv2", "cs.CL"),
                    paper("cross-listed", "cs.LG"),
                ],
            ),
            (
                4,
                [
                    paper("new-1", "cs.CL"),
                    paper("new-2", "cs.CL"),
                ],
            ),
        ]
    )
    starts = []

    monkeypatch.setattr(fetcher, "_wait_for_turn", lambda: None)
    monkeypatch.setattr(fetcher, "_request", lambda params: starts.append(params["start"]) or "page")
    monkeypatch.setattr(fetcher, "_parse", lambda _: next(pages))
    monkeypatch.setattr(config, "PAGE_SIZE", 2)

    results = fetcher.fetch_papers(
        "cat:cs.CL",
        max_results=2,
        primary_category="cs.CL",
        exclude_ids={"already-cached"},
    )

    assert [item["arxiv_id"] for item in results] == ["new-1", "new-2"]
    assert starts == [0, 2]


def test_update_counts_keeps_previous_cache_if_refresh_fails(tmp_path, monkeypatch):
    cache_path = tmp_path / "counts.csv"
    original = pd.DataFrame(
        [
            {
                "category": "cs.AI",
                "year": 2025,
                "count": 100,
                "fetched_at": "2025-12-31",
            }
        ]
    )
    original.to_csv(cache_path, index=False)
    monkeypatch.setattr(config, "COUNTS_CSV", cache_path)
    monkeypatch.setattr(config, "DATA_CACHE", tmp_path)

    def fake_count(category, year):
        if category == "cs.CV":
            raise RuntimeError("simulated API failure")
        return 200

    monkeypatch.setattr(fetcher, "count_papers", fake_count)

    with pytest.raises(RuntimeError, match="simulated API failure"):
        fetcher.update_counts(["cs.CL", "cs.CV"], [2025])

    after = pd.read_csv(cache_path)
    pd.testing.assert_frame_equal(after, original)
    assert (tmp_path / "counts.csv.tmp").exists()


def test_collect_samples_fills_an_incomplete_category_year(tmp_path, monkeypatch):
    samples_path = tmp_path / "samples.csv"
    existing = pd.DataFrame(
        [
            {
                "arxiv_id": "existing-id",
                "title": "Existing title",
                "abstract": "Existing abstract",
                "published": "2019-12-31T12:00:00Z",
                "primary_category": "cs.CL",
                "categories": "cs.CL",
                "year": 2019,
                "month": 12,
            }
        ]
    )
    existing.to_csv(samples_path, index=False)
    monkeypatch.setattr(config, "SAMPLES_CSV", samples_path)

    def fake_fetch(query, max_results, primary_category, exclude_ids):
        assert query.startswith("cat:cs.CL")
        assert max_results == 2
        assert primary_category == "cs.CL"
        assert exclude_ids == {"existing-id"}
        return [
            paper("new-id-1", "cs.CL", "2019-12-30T12:00:00Z"),
            paper("new-id-2", "cs.CL", "2019-12-29T12:00:00Z"),
        ]

    monkeypatch.setattr(fetcher, "fetch_papers", fake_fetch)

    result = fetcher.collect_samples(["cs.CL"], [2019], per_query=3)

    assert len(result) == 3
    assert result["arxiv_id"].nunique() == 3
    assert len(pd.read_csv(samples_path)) == 3
