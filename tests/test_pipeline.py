"""
Quick sanity tests for the parsing and matching pipeline.
Does NOT test src/llm_insights.py since that requires a live API key —
test that manually through the Streamlit UI once your .env is set up.

Run with: python tests/test_pipeline.py
(Run from the project root so imports resolve correctly.)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.matcher import get_top_keywords, rank_resumes
from src.pdf_parser import extract_text_from_path


def test_matcher_ranks_correctly():
    jd = "Looking for a Python developer with SQL and data analysis experience."
    resumes = [
        {"filename": "good.pdf", "text": "Experienced Python developer skilled in SQL and data analysis.", "word_count": 10},
        {"filename": "bad.pdf", "text": "Professional chef with experience in Italian cuisine.", "word_count": 8},
    ]
    df = rank_resumes(jd, resumes)
    assert df.iloc[0]["filename"] == "good.pdf", "Expected the relevant resume to rank first"
    assert df.iloc[0]["score"] > df.iloc[1]["score"]
    print("test_matcher_ranks_correctly: PASSED")


def test_matcher_empty_jd_raises():
    try:
        rank_resumes("", [{"filename": "a.pdf", "text": "something", "word_count": 1}])
        raise AssertionError("Expected ValueError for empty JD")
    except ValueError:
        print("test_matcher_empty_jd_raises: PASSED")


def test_get_top_keywords_runs():
    jd = "We need experience with Kubernetes, Docker, and CI/CD pipelines."
    resume = "I have worked with Docker in past projects."
    keywords = get_top_keywords(jd, resume)
    assert isinstance(keywords, list)
    print("test_get_top_keywords_runs: PASSED")


def test_pdf_parsing_on_generated_samples():
    sample_dir = os.path.join(os.path.dirname(__file__), "..", "sample_data", "resumes")
    if not os.path.isdir(sample_dir):
        print("test_pdf_parsing_on_generated_samples: SKIPPED (run sample_data/generate_sample_resumes.py first)")
        return
    pdfs = [f for f in os.listdir(sample_dir) if f.endswith(".pdf")]
    assert pdfs, "No sample PDFs found"
    for pdf in pdfs:
        result = extract_text_from_path(os.path.join(sample_dir, pdf))
        assert not result.error, f"Failed to parse {pdf}: {result.error}"
        assert result.word_count > 10, f"Suspiciously low word count for {pdf}"
    print(f"test_pdf_parsing_on_generated_samples: PASSED ({len(pdfs)} files)")


if __name__ == "__main__":
    test_matcher_ranks_correctly()
    test_matcher_empty_jd_raises()
    test_get_top_keywords_runs()
    test_pdf_parsing_on_generated_samples()
    print("\nAll tests passed.")
