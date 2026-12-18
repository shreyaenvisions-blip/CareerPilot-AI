"""Local FastMCP stdio server exposing no more than four focused tools."""
from fastmcp import FastMCP
from src.agent.tools import extract_skills as _extract, compute_skill_overlap as _score, save_prep_sheet as _save

mcp = FastMCP("CareerPilot Local Tools")

@mcp.tool()
def extract_skills(text: str) -> list[str]:
    """Extract canonical job-related skills from resume or job-description text."""
    return _extract(text)

@mcp.tool()
def compute_skill_overlap(candidate_skills: list[str], required_skills: list[str]) -> dict:
    """Compute deterministic skill coverage, matched skills, and missing skills."""
    return _score(candidate_skills, required_skills)

@mcp.tool()
def save_prep_sheet(report_json: str, output_path: str = "careerpilot_prep_sheet.md") -> str:
    """Save a JSON report as a Markdown interview preparation sheet."""
    import json
    return _save(json.loads(report_json), output_path)

if __name__ == "__main__":
    mcp.run(transport="stdio")
