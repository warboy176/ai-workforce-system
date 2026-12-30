"""CLI entry point. Give it a business objective; it identifies which
agent roles are needed, builds and tests each one, and shows how the
work would be split across them.

    python main.py "Research competitors, draft a sales pitch, write
    launch blog content, build a signup script, and staff customer support."
"""
import sys

from task_manager import deploy_workforce
from agent_factory import identify_roles
from workflow_coordinator import coordinate

DEFAULT_OBJECTIVE = (
    "Launch a new product: research competitors and market trends, "
    "build a sales pitch to win new customers, write blog content for "
    "launch day, build a signup automation script, and handle customer "
    "support tickets."
)


def main():
    objective = " ".join(sys.argv[1:]) or DEFAULT_OBJECTIVE
    print(f"Business objective: {objective}\n")

    roles = identify_roles(objective)
    if not roles:
        print("No known role matches this objective. Nothing to deploy.")
        return
    print(f"CEO identified roles: {', '.join(roles)}\n")

    deployments = deploy_workforce(objective, roles=roles)
    for role, result in deployments.items():
        status = "DEPLOYED" if result["deployed"] else "FAILED"
        print(f"[{role}] {status} after {len(result['attempts'])} attempt(s)")
        for attempt in result["attempts"]:
            mark = "pass" if attempt["passed"] else "fail: " + "; ".join(attempt["failures"])
            print(f"    attempt {attempt['attempt']}: {mark}")

    print("\nCoordination plan:")
    plan = coordinate(objective, [r for r, res in deployments.items() if res["deployed"]])
    for role, clauses in plan.items():
        if clauses:
            print(f"  {role}: {clauses}")


if __name__ == "__main__":
    main()
