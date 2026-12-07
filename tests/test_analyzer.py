import pandas as pd

import config
from src import analyzer


def test_share_table_uses_union_denominator(monkeypatch):
    monkeypatch.setattr(
        config,
        "DIRECTION_CATEGORIES",
        ["cs.CL", "cs.CV"],
    )
    wide = pd.DataFrame(
        {
            "cs.CL": [40],
            "cs.CV": [70],
            "UNION": [100],
        },
        index=[2025],
    )

    shares = analyzer.share_table(wide)

    assert shares.loc[2025, "cs.CL"] == 0.4
    assert shares.loc[2025, "cs.CV"] == 0.7
    # Multi-label categories may legitimately sum to more than 100%.
    assert shares.loc[2025].sum() == 1.1


def test_share_correlation_excludes_cs_ai_by_default():
    shares = pd.DataFrame(
        {
            "cs.AI": [0.1, 0.2, 0.3],
            "cs.CL": [0.2, 0.3, 0.4],
            "cs.CV": [0.4, 0.3, 0.2],
        },
        index=[2022, 2023, 2024],
    )

    corr = analyzer.share_correlation(shares)

    assert list(corr.columns) == ["cs.CL", "cs.CV"]
    assert "cs.AI" not in corr.index
