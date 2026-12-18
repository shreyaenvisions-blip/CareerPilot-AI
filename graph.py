"""Three-node sequential LangGraph workflow with optional Ollama and Langfuse."""
from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END
from src.agent.tools import extract_skills, compute_skill_overlap
from src.prompts import INTERVIEW_QUESTION_PROMPT
from src.config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_NUM_CTX

class CareerState(TypedDict, total=False):
    resume_text: str
    jd_text: str
    role: str
    candidate_skills: list[str]
    required_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    extra_skills: list[str]
    match_score: float
    questions: list[str]
    report: dict
    use_ollama: bool

def _extract_node(state: CareerState) -> dict:
    return {
        "candidate_skills": extract_skills(state.get("resume_text", "")),
        "required_skills": extract_skills(state.get("jd_text", "")),
    }

def _score_node(state: CareerState) -> dict:
    result = compute_skill_overlap(
        state.get("candidate_skills", []),
        state.get("required_skills", []),
    )
    return result

def _fallback_questions(state: CareerState) -> list[str]:
    missing = state.get("missing_skills", [])
    matched = state.get("matched_skills", [])
    role = state.get("role") or "this role"
    questions = [
        f"Describe a project where you applied {skill}." for skill in matched[:2]
    ]
    questions += [
        f"How would you build your proficiency in {skill} for {role}?"
        for skill in missing[:3]
    ]
    questions.append(f"How do you approach learning unfamiliar tools and solving problems in {role}?")
    return questions[:5]

def _generate_node(state: CareerState) -> dict:
    questions = None
    if state.get("use_ollama", False):
        try:
            from langchain_ollama import ChatOllama
            from langchain_core.messages import HumanMessage
            model = ChatOllama(
                model=OLLAMA_MODEL,
                base_url=OLLAMA_BASE_URL,
                num_ctx=OLLAMA_NUM_CTX,
                temperature=0.2,
            )
            prompt = INTERVIEW_QUESTION_PROMPT.format(
                candidate_skills=", ".join(state.get("candidate_skills", [])),
                required_skills=", ".join(state.get("required_skills", [])),
                missing_skills=", ".join(state.get("missing_skills", [])),
                role=state.get("role", "the target role"),
            )
            response = model.invoke([HumanMessage(content=prompt)])
            raw = response.content if isinstance(response.content, str) else str(response.content)
            parsed = [line.strip(" -*0123456789.\\t") for line in raw.splitlines() if line.strip()]
            questions = [q for q in parsed if "?" in q][:5]
        except Exception:
            questions = None
    if not questions:
        questions = _fallback_questions(state)
    report = {
        "candidate_skills": state.get("candidate_skills", []),
        "required_skills": state.get("required_skills", []),
        "matched_skills": state.get("matched_skills", []),
        "missing_skills": state.get("missing_skills", []),
        "extra_skills": state.get("extra_skills", []),
        "match_score": state.get("match_score", 0),
        "questions": questions,
        "role": state.get("role", ""),
    }
    return {"questions": questions, "report": report}

def build_graph():
    workflow = StateGraph(CareerState)
    workflow.add_node("extract_skills", _extract_node)
    workflow.add_node("score_gap", _score_node)
    workflow.add_node("generate_questions", _generate_node)
    workflow.add_edge(START, "extract_skills")
    workflow.add_edge("extract_skills", "score_gap")
    workflow.add_edge("score_gap", "generate_questions")
    workflow.add_edge("generate_questions", END)
    return workflow.compile()

def run_analysis(resume_text: str, jd_text: str, role: str = "", use_ollama: bool = False, callbacks=None, session_id: str | None = None):
    graph = build_graph()
    config: dict[str, Any] = {"recursion_limit": 6}
    if callbacks:
        config["callbacks"] = callbacks
        config["metadata"] = {"project": "careerpilot-ai", "workflow": "sequential-plan-execute", "session_id": session_id or "local-session"}
        config["tags"] = ["careerpilot-ai", "resume-jd-analysis"]
    return graph.invoke({
        "resume_text": resume_text,
        "jd_text": jd_text,
        "role": role,
        "use_ollama": use_ollama,
    }, config=config)
