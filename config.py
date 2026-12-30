"""Role definitions for the workforce: keywords the CEO matches an
objective against, the instructions an agent gets, the tools it's
approved to call, and the test cases it has to pass before deployment.
"""
import os

import tools

MAX_RETRIES = 3

# OpenAI-compatible endpoint used ONLY for the optional "smarter role
# identification" path. Defaults to a local Ollama server. Everything else
# in this project runs without it.
FORGE_ENDPOINT = os.getenv("FORGE_ENDPOINT", "http://localhost:11434/v1")
FORGE_MODEL = os.getenv("FORGE_MODEL", "llama3.2")
FORGE_API_KEY = os.getenv("FORGE_API_KEY", "ollama")

ROLE_LIBRARY = {
    "sales": {
        "keywords": ["sales", "sell", "pitch", "lead gen", "outreach", "revenue", "deal closing"],
        "instructions": (
            "You are the Sales Agent. Score inbound leads and draft outreach emails "
            "using only the approved tools. Never invent pricing or guarantees."
        ),
        "tools": ["lead_score", "draft_outreach_email"],
        "test_cases": [
            {
                "tool": "lead_score",
                "input": {"company_size": 500, "budget": 50000, "engaged": True},
                "check": lambda r: isinstance(r, dict) and r.get("tier") in ("hot", "warm"),
            },
            {
                "tool": "draft_outreach_email",
                "input": {"name": "Alex", "product": "Widget"},
                "check": lambda r: isinstance(r, str) and "Alex" in r and "Widget" in r,
            },
        ],
    },
    "research": {
        "keywords": ["research", "competitor", "market trend", "analy", "survey", "data analysis"],
        "instructions": (
            "You are the Research Agent. Extract keywords and summarize text you are given. "
            "You have no live internet access -- work only from the text provided."
        ),
        "tools": ["extract_keywords", "summarize_text"],
        "test_cases": [
            {
                "tool": "extract_keywords",
                "input": {
                    "text": "Our competitors are cutting prices. Competitors focus on price. "
                            "We need a pricing strategy that beats every competitor.",
                    "top_n": 3,
                },
                "check": lambda r: isinstance(r, list) and len(r) == 3,
            },
            {
                "tool": "summarize_text",
                "input": {
                    "text": "This is sentence one. This is sentence two. This is sentence three.",
                    "max_sentences": 2,
                },
                "check": lambda r: "sentence one" in r and "sentence three" not in r,
            },
        ],
    },
    "coding": {
        "keywords": ["script", "automation", "code", "develop", "integrate", "signup flow", "software"],
        "instructions": (
            "You are the Coding Agent. Lint and inspect code snippets for syntax errors "
            "before anything ships. Never execute untrusted code."
        ),
        "tools": ["lint_code", "count_functions"],
        "test_cases": [
            {
                "tool": "lint_code",
                "input": {"code": "def foo():\n    return 1\n"},
                "check": lambda r: r.get("valid") is True,
            },
            {
                "tool": "count_functions",
                "input": {"code": "def a():\n    pass\ndef b():\n    pass\n"},
                "check": lambda r: r == 2,
            },
        ],
    },
    "content": {
        "keywords": ["blog", "content", "article", "write a post", "press release", "copywriting"],
        "instructions": (
            "You are the Content Agent. Draft blog outlines and check readability "
            "before handing copy to a human for final review."
        ),
        "tools": ["generate_blog_outline", "readability_score"],
        "test_cases": [
            {
                "tool": "generate_blog_outline",
                "input": {"topic": "AI Workforces", "points": 3},
                "check": lambda r: isinstance(r, list) and len(r) == 5,
            },
            {
                "tool": "readability_score",
                "input": {"text": "This is a simple sentence. It is easy to read."},
                "check": lambda r: isinstance(r, float),
            },
        ],
    },
    "support": {
        "keywords": ["support ticket", "customer support", "faq", "help desk", "complaint", "customer service"],
        "instructions": (
            "You are the Support Agent. Answer FAQs from the knowledge base and route "
            "tickets by urgency. Escalate anything you can't answer."
        ),
        "tools": ["faq_lookup", "route_ticket"],
        "test_cases": [
            {
                "tool": "faq_lookup",
                "input": {"question": "How do I reset my password?"},
                "check": lambda r: "password" in r.lower(),
            },
            {
                "tool": "route_ticket",
                "input": {"message": "The server is down and we lost data"},
                "check": lambda r: r.get("priority") == "high",
            },
        ],
    },
}

TOOL_FUNCS = {name: getattr(tools, name) for name in (
    "lead_score", "draft_outreach_email", "extract_keywords", "summarize_text",
    "lint_code", "count_functions", "generate_blog_outline", "readability_score",
    "faq_lookup", "route_ticket",
)}
