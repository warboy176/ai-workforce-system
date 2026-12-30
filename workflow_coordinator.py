"""Splits a business objective into clauses and assigns each one to
whichever deployed role's keywords match best. This is the
"coordination" step -- a plain text router, not a planner.
"""
import re
from typing import List

from config import ROLE_LIBRARY


def split_objective(objective: str) -> List[str]:
    parts = re.split(r",|;|:| and ", objective)
    return [p.strip() for p in parts if p.strip()]


def coordinate(objective: str, roles: List[str]) -> dict:
    clauses = split_objective(objective)
    plan = {role: [] for role in roles}
    plan["unassigned"] = []

    for clause in clauses:
        clause_lower = clause.lower()
        best_role, best_score = None, 0
        for role in roles:
            score = sum(1 for kw in ROLE_LIBRARY[role]["keywords"] if kw in clause_lower)
            if score > best_score:
                best_role, best_score = role, score
        plan[best_role if best_role else "unassigned"].append(clause)

    return plan
