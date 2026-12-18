"""Versioned prompts used by the optional local LLM question generator."""
PROMPT_VERSION = "v1.0"
INTERVIEW_QUESTION_PROMPT = """You are a career interview coach.
Based only on the candidate skills and job requirements below, write 5 concise,
role-relevant interview questions. Include questions about missing skills as
learning/preparation topics, not as claims about candidate ability.
Do not invent candidate experience. Return a numbered list.

Candidate skills: {candidate_skills}
Required skills: {required_skills}
Missing skills: {missing_skills}
Role: {role}
"""
