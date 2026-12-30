"""The CEO: works out which agent roles a business objective needs,
then builds each agent with a role, instructions, and an approved
tool list -- nothing an agent can call that wasn't explicitly granted.
"""
from dataclasses import dataclass, field
from typing import List, Optional

from config import ROLE_LIBRARY
import forge_client


@dataclass
class AgentSpec:
    role: str
    instructions: str
    tools: List[str] = field(default_factory=list)


def identify_roles(objective: str) -> List[str]:
    """Which roles does this objective need? Keyword heuristic by default,
    refined by an LLM only if FORGE_ENDPOINT is actually reachable."""
    objective_lower = objective.lower()
    heuristic_matches = [
        role for role, cfg in ROLE_LIBRARY.items()
        if any(kw in objective_lower for kw in cfg["keywords"])
    ]

    reply = forge_client.ask_llm(
        "Business objective: " + objective + "\n"
        "Which of these roles does it need: " + ", ".join(ROLE_LIBRARY) + "? "
        "Reply with only a comma separated list of role names from that list."
    )
    if reply:
        llm_matches = [role for role in ROLE_LIBRARY if role in reply.lower()]
        if llm_matches:
            return llm_matches

    return heuristic_matches


def build_agent(role: str, tools_override: Optional[List[str]] = None) -> AgentSpec:
    if role not in ROLE_LIBRARY:
        raise ValueError(f"Unknown agent role: {role}")
    cfg = ROLE_LIBRARY[role]
    tools = list(cfg["tools"]) if tools_override is None else list(tools_override)
    return AgentSpec(role=role, instructions=cfg["instructions"], tools=tools)
