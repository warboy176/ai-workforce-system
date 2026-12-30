"""Tests an agent against its role's fixed test cases before it's
allowed to deploy. Every check here calls a real tool function and
inspects a real return value -- there's no model output involved,
so there's nothing to fake a pass on.
"""
from dataclasses import dataclass, field
from typing import List

from config import ROLE_LIBRARY, TOOL_FUNCS


@dataclass
class TestReport:
    role: str
    passed: bool
    failures: List[str] = field(default_factory=list)


def run_tests(agent) -> TestReport:
    failures = []
    for case in ROLE_LIBRARY[agent.role]["test_cases"]:
        tool_name = case["tool"]
        if tool_name not in agent.tools:
            failures.append(f"tool '{tool_name}' not approved for this agent")
            continue
        func = TOOL_FUNCS[tool_name]
        try:
            result = func(**case["input"])
        except Exception as e:
            failures.append(f"tool '{tool_name}' raised {e!r}")
            continue
        if not case["check"](result):
            failures.append(f"tool '{tool_name}' failed its check on input {case['input']}")
    return TestReport(role=agent.role, passed=not failures, failures=failures)
