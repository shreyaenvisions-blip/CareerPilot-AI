"""Deterministic, narrowly typed business tools used by the CareerPilot agent."""
import json
import re
from pathlib import Path

SKILL_ALIASES = {
    "python": ["python", "python3"],
    "sql": ["sql", "structured query language"],
    "excel": ["excel", "microsoft excel", "spreadsheets"],
    "power bi": ["power bi", "powerbi"],
    "tableau": ["tableau"],
    "machine learning": ["machine learning", "ml", "scikit-learn", "sklearn"],
    "deep learning": ["deep learning", "pytorch", "tensorflow"],
    "nlp": ["nlp", "natural language processing"],
    "generative ai": ["generative ai", "genai", "llm", "large language model"],
    "prompt engineering": ["prompt engineering"],
    "langchain": ["langchain"],
    "langgraph": ["langgraph"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "data analysis": ["data analysis", "data analytics", "data analyst"],
    "data visualization": ["data visualization", "visualization"],
    "statistics": ["statistics", "statistical analysis"],
    "communication": ["communication", "presentation skills"],
    "project management": ["project management", "agile", "scrum"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "react": ["react", "react.js"],
    "html": ["html"],
    "css": ["css"],
    "git": ["git", "github", "version control"],
    "docker": ["docker", "containerization"],
    "aws": ["aws", "amazon web services"],
    "fastapi": ["fastapi"],
    "rest api": ["rest api", "restful api", "api development"],
}

def _contains_phrase(text: str, phrase: str) -> bool:
    pattern = r"(?<![a-z0-9+#])" + re.escape(phrase.lower()) + r"(?![a-z0-9+#])"
    return re.search(pattern, text.lower()) is not None

def extract_skills(text: str) -> list[str]:
    """Extract canonical skills from text using a transparent alias dictionary."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    found = []
    for canonical, aliases in SKILL_ALIASES.items():
        if any(_contains_phrase(text, alias) for alias in aliases):
            found.append(canonical)
    return sorted(found)

def compute_skill_overlap(candidate_skills: list[str], required_skills: list[str]) -> dict:
    """Return exact skill coverage and missing skills."""
    candidate = sorted(set(s.lower() for s in candidate_skills))
    required = sorted(set(s.lower() for s in required_skills))
    matched = sorted(set(candidate) & set(required))
    missing = sorted(set(required) - set(candidate))
    score = round((len(matched) / len(required)) * 100, 2) if required else 100.0
    return {
        "candidate_skills": candidate,
        "required_skills": required,
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills": sorted(set(candidate) - set(required)),
        "match_score": score,
        "matched_count": len(matched),
        "required_count": len(required),
    }

def save_prep_sheet(report: dict, output_path: str = "careerpilot_prep_sheet.md") -> str:
    """Save a portable Markdown preparation sheet."""
    lines = [
        "# CareerPilot AI — Interview Preparation Sheet", "",
        f"**Skill coverage:** {report.get('match_score', 0)}%",
        "", "## Matched skills",
    ]
    lines += [f"- {s}" for s in report.get("matched_skills", [])] or ["- None identified"]
    lines += ["", "## Skills to develop"]
    lines += [f"- {s}" for s in report.get("missing_skills", [])] or ["- No gaps identified"]
    lines += ["", "## Interview questions"]
    lines += [f"{i}. {q}" for i, q in enumerate(report.get("questions", []), 1)]
    path = Path(output_path)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path.resolve())
