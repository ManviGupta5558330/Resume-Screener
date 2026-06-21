"""
Classical ML matching: TF-IDF + Cosine Similarity between a job description
and a batch of resumes. Runs instantly on CPU, no GPU or API calls needed.
"""

from typing import List

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def rank_resumes(jd_text: str, resumes: List[dict]) -> pd.DataFrame:
    """
    Rank resumes by similarity to a job description.

    Args:
        jd_text: the job description as plain text.
        resumes: list of dicts with keys 'filename', 'text', 'word_count'.

    Returns:
        DataFrame with columns [rank, filename, score, word_count],
        sorted by score descending. Score is 0-100.
    """
    if not jd_text.strip():
        raise ValueError("Job description text is empty.")

    valid_resumes = [r for r in resumes if r["text"].strip()]
    if not valid_resumes:
        raise ValueError("No resumes contained extractable text.")

    corpus = [jd_text] + [r["text"] for r in valid_resumes]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=5000,
        min_df=1,
    )
    tfidf_matrix = vectorizer.fit_transform(corpus)

    jd_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]

    scores = cosine_similarity(jd_vector, resume_vectors).flatten()

    rows = []
    for resume, score in zip(valid_resumes, scores):
        rows.append(
            {
                "filename": resume["filename"],
                "score": round(float(score) * 100, 2),
                "word_count": resume["word_count"],
            }
        )

    df = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)
    df["rank"] = df.index + 1
    return df[["rank", "filename", "score", "word_count"]]


def get_top_keywords(jd_text: str, resume_text: str, top_n: int = 15) -> List[str]:
    """
    Fast, no-API fallback: JD keywords/phrases that don't appear in the resume text.
    Useful as a quick gap check before spending an LLM call.
    """
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=50)
    try:
        vectorizer.fit([jd_text])
    except ValueError:
        return []
    jd_terms = set(vectorizer.get_feature_names_out())
    resume_lower = resume_text.lower()
    missing = [term for term in jd_terms if term not in resume_lower]
    return missing[:top_n]
