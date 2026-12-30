"""Deploys agents: build, test, and if a test fails, revise the agent
and retest, up to MAX_RETRIES times. "Revise" here means restoring
whatever approved tool the agent was missing -- a small, honest stand-in
for the kind of fix a real revision step would make.
"""
from typing import List, Optional

from agent_factory import build_agent, identify_roles
from testing_framework import run_tests
from config import MAX_RETRIES


def deploy_agent(role: str, tools_override: Optional[List[str]] = None) -> dict:
    attempts = []
    agent = build_agent(role, tools_override=tools_override)
    for attempt in range(1, MAX_RETRIES + 1):
        report = run_tests(agent)
        attempts.append({"attempt": attempt, "passed": report.passed, "failures": list(report.failures)})
        if report.passed:
            return {"role": role, "agent": agent, "deployed": True, "attempts": attempts}

        missing = {
            f.split("'")[1] for f in report.failures if f.startswith("tool '") and "not approved" in f
        }
        if not missing:
            break
        agent = build_agent(role, tools_override=list(set(agent.tools) | missing))

    return {"role": role, "agent": agent, "deployed": False, "attempts": attempts}


def deploy_workforce(objective: str, roles: Optional[List[str]] = None) -> dict:
    roles = identify_roles(objective) if roles is None else roles
    return {role: deploy_agent(role) for role in roles}
