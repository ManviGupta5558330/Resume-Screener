"""
LLM-powered insight generation.

For the top-ranked resume(s), this calls a cloud LLM (OpenAI or Gemini) to extract
missing/weak skills relative to the job description and generate targeted interview
questions. Provider is selected via the LLM_PROVIDER environment variable.
"""

import json
import os
import re
from dataclasses import dataclass, field
from typing import List

PROMPT_TEMPLATE = """You are an expert technical recruiter. Compare the JOB DESCRIPTION and the CANDIDATE RESUME below.

JOB DESCRIPTION:
{jd_text}

CANDIDATE RESUME:
{resume_text}

Respond with ONLY a valid JSON object (no markdown fences, no extra commentary) in this exact shape:
{{
  "summary": "one or two sentence overview of how well this candidate fits the role",
  "missing_skills": ["skill or experience gap 1", "skill or experience gap 2", "skill or experience gap 3"],
  "interview_questions": [
    "specific interview question targeting gap 1",
    "specific interview question targeting gap 2",
    "specific interview question targeting gap 3",
    "specific interview question targeting gap 4",
    "specific interview question targeting gap 5"
  ]
}}
"""


@dataclass
class InsightResult:
    summary: str = ""
    missing_skills: List[str] = field(default_factory=list)
    interview_questions: List[str] = field(default_factory=list)
    error: str = ""


def _extract_json(raw_text: str) -> dict:
    """Some models wrap JSON in markdown fences despite instructions not to. Strip those first."""
    cleaned = re.sub(r"^```(json)?|```$", "", raw_text.strip(), flags=re.MULTILINE).strip()
    return json.loads(cleaned)


def _call_openai(prompt: str, model: str) -> str:
    from openai import OpenAI

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in your .env file.")
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=600,
    )
    return response.choices[0].message.content


def _call_gemini(prompt: str, model: str) -> str:
    import google.generativeai as genai

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in your .env file.")
    genai.configure(api_key=api_key)
    gemini_model = genai.GenerativeModel(model)
    response = gemini_model.generate_content(prompt)
    return response.text


def generate_insights(jd_text: str, resume_text: str) -> InsightResult:
    """Generate missing-skill and interview-question insights for one resume."""
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    # Truncate very long inputs to keep prompts within reasonable token limits.
    prompt = PROMPT_TEMPLATE.format(jd_text=jd_text[:6000], resume_text=resume_text[:6000])

    try:
        if provider == "openai":
            model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
            raw = _call_openai(prompt, model)
        elif provider == "gemini":
            model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            raw = _call_gemini(prompt, model)
        else:
            return InsightResult(error=f"Unknown LLM_PROVIDER '{provider}'. Use 'openai' or 'gemini' in your .env file.")

        parsed = _extract_json(raw)
        return InsightResult(
            summary=parsed.get("summary", ""),
            missing_skills=parsed.get("missing_skills", []),
            interview_questions=parsed.get("interview_questions", []),
        )
    except json.JSONDecodeError:
        return InsightResult(error="The model's response could not be parsed as JSON. Try again, or check the model name in your .env file.")
    except Exception as e:
        return InsightResult(error=f"LLM call failed: {str(e)}")
