"""Approved tools the workforce agents are allowed to call.

Every tool here is a plain deterministic function: no network access, no
paid API, no LLM call. They're intentionally small and boring -- the point
is that a "workforce" is only as trustworthy as the tools you hand it.
"""
import ast
import re

STOPWORDS = {
    "the", "a", "an", "and", "or", "to", "of", "in", "on", "for", "is",
    "are", "we", "our", "us", "with", "at", "by", "this", "that", "it",
    "be", "as", "from", "will", "must", "new", "about",
}

FAQ_DB = {
    "password": "To reset your password, use the 'forgot password' link on the login page.",
    "refund": "Refunds are processed within 5 business days of a cancellation request.",
    "billing": "Billing questions should include your invoice number for a faster answer.",
    "cancel": "You can cancel from the account settings page at any time.",
}

URGENT_KEYWORDS = ["crash", "down", "breach", "lost data", "outage", "security", "data loss"]


# -- sales --------------------------------------------------------------

def lead_score(company_size: int, budget: int, engaged: bool) -> dict:
    """Score a lead 0-100 from three plain business signals."""
    score = 0
    score += min(40, company_size // 25)
    score += min(40, budget // 2500)
    score += 20 if engaged else 0
    score = max(0, min(100, score))
    return {"score": score, "tier": "hot" if score >= 70 else "warm" if score >= 40 else "cold"}


def draft_outreach_email(name: str, product: str) -> str:
    return (
        f"Subject: Quick question about {product}\n\n"
        f"Hi {name},\n\n"
        f"I'll keep this short -- we built {product} for teams like yours. "
        f"Worth a 15 minute look?\n\nBest"
    )


# -- research -------------------------------------------------------------

def extract_keywords(text: str, top_n: int = 5) -> list:
    words = re.findall(r"[a-zA-Z]+", text.lower())
    counts = {}
    for w in words:
        if w in STOPWORDS or len(w) < 3:
            continue
        counts[w] = counts.get(w, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [w for w, _ in ranked[:top_n]]


def summarize_text(text: str, max_sentences: int = 2) -> str:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    return " ".join(sentences[:max_sentences])


# -- coding -----------------------------------------------------------------

def lint_code(code: str) -> dict:
    try:
        ast.parse(code)
        return {"valid": True, "error": None}
    except SyntaxError as e:
        return {"valid": False, "error": f"line {e.lineno}: {e.msg}"}


def count_functions(code: str) -> int:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return 0
    return sum(1 for node in ast.walk(tree) if isinstance(node, ast.FunctionDef))


# -- content ------------------------------------------------------------

def generate_blog_outline(topic: str, points: int = 3) -> list:
    outline = [f"Introduction to {topic}"]
    outline += [f"Key point {i + 1} about {topic}" for i in range(points)]
    outline.append("Conclusion and call to action")
    return outline


def _count_syllables(word: str) -> int:
    word = word.lower()
    groups = re.findall(r"[aeiouy]+", word)
    count = len(groups)
    if word.endswith("e") and count > 1:
        count -= 1
    return max(1, count)


def readability_score(text: str) -> float:
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    words = re.findall(r"[a-zA-Z]+", text)
    if not sentences or not words:
        return 0.0
    syllables = sum(_count_syllables(w) for w in words)
    score = 206.835 - 1.015 * (len(words) / len(sentences)) - 84.6 * (syllables / len(words))
    return round(score, 1)


# -- support ------------------------------------------------------------

def faq_lookup(question: str) -> str:
    q = question.lower()
    for key, answer in FAQ_DB.items():
        if key in q:
            return answer
    return "No FAQ match found -- route to a human."


def route_ticket(message: str) -> dict:
    m = message.lower()
    priority = "high" if any(kw in m for kw in URGENT_KEYWORDS) else "normal"
    return {"priority": priority}
