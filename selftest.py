"""End-to-end self-test. No LLM calls: role identification here always
falls back to the keyword heuristic because nothing is listening on the
FORGE_ENDPOINT in this environment, which is exactly the no-API path the
project is meant to work on by default. Exits non-zero on any failure.
"""
import sys

from agent_factory import build_agent, identify_roles
from testing_framework import run_tests
from task_manager import deploy_agent, deploy_workforce
from workflow_coordinator import coordinate

OBJECTIVE = (
    "Launch a new product: research competitors and market trends, "
    "build a sales pitch to win new customers, write blog content for "
    "launch day, build a signup automation script, and handle customer "
    "support tickets."
)

checks = []


def check(label, condition):
    checks.append((label, bool(condition)))
    print(("ok  " if condition else "FAIL") + " - " + label)


# 1. The CEO identifies all five roles from one objective.
roles = identify_roles(OBJECTIVE)
check("identifies sales role", "sales" in roles)
check("identifies research role", "research" in roles)
check("identifies coding role", "coding" in roles)
check("identifies content role", "content" in roles)
check("identifies support role", "support" in roles)

# 2. Every identified agent gets a role, instructions, and an approved tool list.
built = {role: build_agent(role) for role in roles}
check("every agent has instructions", all(a.instructions for a in built.values()))
check("every agent has approved tools", all(a.tools for a in built.values()))

# 3. Agents are tested before deployment, and a well-formed agent deploys clean.
deployments = deploy_workforce(OBJECTIVE, roles=roles)
check("all five roles deployed", all(r["deployed"] for r in deployments.values()))
check("deployment ran a real test, not a stub", all(
    r["attempts"][0]["passed"] for r in deployments.values()
))

# 4. Revision: strip an agent's tools so its first test run genuinely fails,
#    then confirm deploy_agent revises (restores the missing tool) and
#    retests until it passes -- within MAX_RETRIES attempts.
crippled = deploy_agent("coding", tools_override=[])
check("a tool-less agent fails its first test", crippled["attempts"][0]["passed"] is False)
check("revise+retest recovers and deploys", crippled["deployed"] is True)
check("recovery took more than one attempt", len(crippled["attempts"]) > 1)

# 5. A role that never gets its required tool back stays failed, not silently "passed".
report = run_tests(build_agent("coding", tools_override=["lint_code"]))
check("partial tool set still caught by testing", report.passed is False)
check("failure reason names the missing tool", "count_functions" in " ".join(report.failures))

# 6. Coordination splits the objective across the deployed roles.
plan = coordinate(OBJECTIVE, list(deployments.keys()))
check("sales gets a sales clause", any("pitch" in c for c in plan["sales"]))
check("research gets a research clause", any("competitors" in c for c in plan["research"]))
check("coding gets a coding clause", any("script" in c for c in plan["coding"]))
check("content gets a content clause", any("blog" in c for c in plan["content"]))
check("support gets a support clause", any("support" in c for c in plan["support"]))

print()
if all(ok for _, ok in checks):
    print("SELFTEST PASS")
    sys.exit(0)
else:
    print("SELFTEST FAIL")
    sys.exit(1)
