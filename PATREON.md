# What if AI could build its own employees?

An Instagram post has been doing numbers this month with the pitch of an "AI CEO" that identifies what a business needs and creates specialized agents for sales, research, coding, content and support -- each one with a role, instructions, and approved tools, tested before deployment and revised when it fails. Comment a word, get a "full setup guide" for free. That's the hook. The actual mechanism underneath a pitch like that is not exotic, and there is no reason it should live behind a comment-to-unlock funnel.

So I rebuilt the mechanism and put it up for free: github.com/warboy176/ai-workforce-system

It's five small Python files. You hand it a business objective as plain text, it matches that objective against five fixed role definitions (sales, research, coding, content, support), builds an agent for each one with an explicit allow-list of tools it's permitted to call, runs each tool through real test cases, and if a test fails, restores whatever the agent was missing and retests. Then it splits your objective into clauses and routes each one to whichever role fits. All of it runs offline with zero API keys. There's an optional hook to sharpen the role-matching with a local Ollama model if you want it, but nothing requires a paid key.

What it is not: not a general-purpose multi-agent framework, not an LLM doing open-ended reasoning by default, not connected to the internet, not a replacement for an actual sales or support team. The tools are deliberately small -- lead scoring, email templates, FAQ lookup, blog outlines, code linting. Scaffolding, not a hire.

This is free, and the repo stays free. A paid V2 only happens if real usage surfaces something worth building properly -- a harder coordination problem, a tool that actually needs more than a template. Until then, this is the whole thing, no guide to unlock.

Witness me.
