<img src="cover.png" alt="ai-workforce-system" width="100%">

# ai-workforce-system

**An open-source rebuild of the "AI CEO that hires its own AI employees" pitch going around Instagram right now.**

A post from seb.ai describes a system where an "AI CEO" reads a business objective, spins up specialized agents for sales, research, coding, content and support, assigns each one a role, instructions and approved tools, tests them before deploying, and revises+retests the ones that fail. That's a legitimate pattern worth having -- it just doesn't need a product or a paid setup guide behind it. This is that pattern, built as five small Python modules, runnable offline, with a test suite that actually proves each step.

## What it does

- Reads a business objective (plain text) and matches it against five role definitions (sales, research, coding, content, support) to decide which agents are needed.
- Builds each agent as a `role` + `instructions` + an explicit `tools` allow-list -- an agent can only call tools it was granted.
- Runs each agent's tools through real test cases before calling it "deployed." Nothing passes on a string compare against a hardcoded answer; every check inspects a real function's output.
- If a test fails, revises the agent (restores whatever tool it was missing) and retests, up to `MAX_RETRIES` times.
- Splits the objective into clauses and routes each clause to whichever deployed role's keywords match best -- that's the "coordination" step.
- Can optionally sharpen role identification with any OpenAI-compatible chat endpoint (Ollama by default via `FORGE_ENDPOINT` / `FORGE_MODEL` / `FORGE_API_KEY`). If that endpoint isn't reachable, it silently falls back to the keyword heuristic -- the whole system works with zero API keys.

## Run it

```
pip install -r requirements.txt
python3 main.py
python3 selftest.py
```

Pass your own objective as an argument: `python3 main.py "Research competitors and write a launch blog post."`

## What it is not

- Not a generalized multi-agent framework -- five roles, ten tools, all fixed and all local.
- Not an LLM-powered reasoner by default. Role matching is a keyword heuristic; plugging in an LLM via `FORGE_ENDPOINT` only refines which roles get picked, it doesn't change what the tools do.
- Not connected to the internet. "Research" means extracting keywords and summarizing text you hand it, not live web search.
- Not a sales, support, or content team replacement. The tools are deliberately small (lead scoring, email drafting, FAQ lookup, blog outlines, code linting) -- useful scaffolding, not a hire.

## The honest limits

- "Tests agents before deploying them" means running each tool against 1-2 fixed test cases, not evaluating open-ended agent behavior.
- "Revises and retests" currently only knows how to fix one failure mode: a missing approved tool. It won't rewrite bad instructions or catch a tool that's wrong but doesn't error.
- Role identification is substring matching on keywords. It will misfire on objectives phrased very differently from the examples in `config.py`.
- The FAQ lookup, blog outlines, and email drafts are templates, not generated prose -- that's the tradeoff for running with no API key and no internet.

## How it fits together

| File | What it's for |
|---|---|
| `config.py` | Role definitions: keywords, instructions, approved tools, test cases. |
| `tools.py` | The actual deterministic tools agents are allowed to call. |
| `forge_client.py` | Optional OpenAI-compatible LLM call, with silent fallback. |
| `agent_factory.py` | The "CEO": matches objectives to roles, builds agent specs. |
| `testing_framework.py` | Runs an agent's tools against its test cases. |
| `task_manager.py` | Deploys an agent: test, revise on failure, retest. |
| `workflow_coordinator.py` | Splits an objective into clauses and routes each to a role. |
| `main.py` | CLI entry point: run the whole pipeline on an objective. |
| `selftest.py` | End-to-end proof that every claim above actually happens. |

Built by Warboy. Free, and it stays free.
