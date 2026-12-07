import pandas as pd

from src.cleaner import clean_papers


def test_clean_papers_normalizes_ids_text_and_dates():
    raw = pd.DataFrame(
        [
            {
                "arxiv_id": "2612.12345v1",
                "title": "  A   Sample\\n Paper ",
                "abstract": "Line one\\n\\nLine two",
                "published": "2026-12-01T12:00:00Z",
                "primary_category": "cs.CL",
                "categories": "cs.CL;cs.AI",
            },
            {
                "arxiv_id": "2612.12345v2",
                "title": "A later duplicate",
                "abstract": "Duplicate record",
                "published": "2026-12-02T12:00:00Z",
                "primary_category": "cs.CL",
                "categories": "cs.CL",
            },
        ]
    )

    cleaned = clean_papers(raw)

    assert len(cleaned) == 1
    assert cleaned.loc[0, "arxiv_id"] == "2612.12345"
    assert cleaned.loc[0, "title"] == "A Sample Paper"
    assert cleaned.loc[0, "abstract"] == "Line one Line two"
    assert cleaned.loc[0, "year"] == 2026
    assert cleaned.loc[0, "month"] == 12
