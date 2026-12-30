"""Reads the manager's goal. Uses Gemini, and simple word rules if Gemini is unavailable.
The language model only returns words. All money and view numbers come from our own code."""
import json
import re

import requests

MODELS = ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite"]

PROMPT = """You read one message from a brand manager using a creator budget planner.
Reply with JSON only:
{"action": "", "creator_number": null, "which": "", "product": "", "audience": "", "keywords": [], "avoid": []}
action, exactly one of:
 goal = describes what to promote, or what to avoid
 change = only changes the budget or language
 why = asks why a creator was or was not chosen
 remove = take a creator out of the plan
 restore = bring a removed creator back
 approve = approves the plan
 reset = start over
 other = anything else
creator_number: the creator's number only if the manager gave it, else null.
which: if the creator is described instead, one of most_expensive, cheapest, most_views, least_views,
or last (for "it", "this one", "that creator"). Else "".
product, audience, keywords, avoid: fill only for goal, else leave empty.
keywords: up to 8 short words creators would put in video titles, in English and Hindi.
avoid: only topics the manager clearly asked to avoid, in their words. Never guess. Usually empty.
Never include numbers in product, audience, keywords or avoid.
Message: """

ACTIONS = {"goal", "change", "why", "remove", "restore", "approve", "reset", "other"}
WHICH = {"most_expensive", "cheapest", "most_views", "least_views", "last"}

UNITS = ("one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
         "fifteen sixteen seventeen eighteen nineteen").split()
NUMBERS = {word: n for n, word in enumerate(UNITS, 1)}
NUMBERS.update({word: 10 * n for n, word in
                enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)})
WORD = "(?:" + "|".join(sorted(NUMBERS, key=len, reverse=True)) + ")"
PHRASE = rf"\b{WORD}(?:[ -]{WORD})?\b"


def digits(text):
    """'six lakh' -> '6 lakh', 'number five' -> 'number 5'. Done by code, not by the AI."""
    def convert(m):
        return str(sum(NUMBERS[w] for w in re.split("[ -]", m.group().lower())))

    text = re.sub(PHRASE + r"(?=\s*(?:lakh|lac))", convert, text, flags=re.I)
    return re.sub(r"(?:(?<=creator )|(?<=number ))" + PHRASE, convert, text, flags=re.I)


# The manager must actually say one of these before anything is avoided
AVOID_WORDS = r"\b(avoid|exclude|skip|without|no|not|don'?t)\b|मत|बिना|नहीं"

# Backup rules: product name -> (how to spot it in the goal, words to look for in titles)
RULES = {
    "sunscreen": (r"sunscreen|spf|सनस्क्रीन", ["sunscreen", "spf", "सनस्क्रीन"]),
    "face wash": (r"face ?wash|cleanser|फेस ?वॉश", ["face wash", "facewash", "cleanser", "फेस वॉश"]),
    "acne care": (r"acne|pimple|पिंपल|मुहांस", ["acne", "pimple", "पिंपल", "मुहांस"]),
    "serum": (r"serum|niacinamide|vitamin c|सीरम", ["serum", "niacinamide", "vitamin c", "सीरम"]),
    "moisturiser": (r"moisturi[sz]|क्रीम", ["moisturiser", "moisturizer", "cream", "क्रीम"]),
}

BUDGET_WORDS = {"cut", "reduce", "increase", "raise", "change", "set", "make", "it", "the", "my",
                "budget", "to", "now", "only", "rs", "inr", "lakh", "lac", "plan", "for", "please"}


def clean(value):
    """Text from the model, with every digit removed."""
    text = re.sub(r"\d+(\s*[-–+]\s*\d*)?", "", str(value or ""))
    return " ".join(text.split()).strip(" -,")


def tidy(brief):
    """Keep only the shape we expect, so a strange reply cannot break the app."""
    if not isinstance(brief, dict):
        raise ValueError("unexpected reply")

    def words(name):
        items = brief.get(name)
        items = items if isinstance(items, list) else []
        return [w for w in (clean(x) for x in items) if len(w) > 1][:8]

    action, which = str(brief.get("action")), str(brief.get("which"))
    number = brief.get("creator_number")
    return {"action": action if action in ACTIONS else "other",
            "creator_number": number if isinstance(number, int) else None,
            "which": which if which in WHICH else "",
            "product": clean(brief.get("product")), "audience": clean(brief.get("audience")),
            "keywords": words("keywords"), "avoid": words("avoid")}


def ask_gemini(text, key):
    error = "no reply"
    for model in MODELS:
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                headers={"x-goog-api-key": key}, timeout=15,
                json={"contents": [{"parts": [{"text": PROMPT + text}]}],
                      "generationConfig": {"responseMimeType": "application/json"}})
            if r.status_code != 200:
                error = f"error {r.status_code}"
                continue
            parts = r.json()["candidates"][0]["content"]["parts"]
            brief = tidy(json.loads("".join(p.get("text", "") for p in parts)))
            # a creator number counts only if the manager really wrote it
            n = brief["creator_number"]
            if n is not None and not re.search(rf"(?<!\d){n}(?!\d)", digits(text)):
                brief["creator_number"] = None
            if not re.search(AVOID_WORDS, text, re.I):
                brief["avoid"] = []
            brief["source"] = model
            return brief
        except requests.RequestException:
            error = "no reply from Google"
        except (KeyError, IndexError, TypeError, ValueError):
            error = "unreadable reply"
    raise RuntimeError(error)


def rule_read(text):
    """Backup. It does not understand 'avoid ...' requests."""
    found = [(name, words) for name, (spot, words) in RULES.items() if re.search(spot, text, re.I)]
    number = re.search(r"(?:creator|number)[ _]?(\d+)", digits(text), re.I)
    which = next((key for key, spot in [("most_expensive", "most expensive|costliest"),
                                        ("cheapest", "cheapest"), ("last", r"\bthis\b|\bit\b")]
                  if re.search(spot, text, re.I)), "")
    named = bool(number or which)
    if re.search("start over|reset", text, re.I):
        action = "reset"
    elif re.search("approve", text, re.I):
        action = "approve"
    elif named and re.search(r"\bwhy\b", text, re.I):
        action = "why"
    elif named and re.search("bring back|restore|add back", text, re.I):
        action = "restore"
    elif named and re.search("remove|drop|without", text, re.I):
        action = "remove"
    elif found:
        action = "goal"
    else:
        action = "change"
    return {"action": action, "creator_number": int(number.group(1)) if number else None,
            "which": which, "product": " and ".join(n for n, _ in found), "audience": "",
            "keywords": [w for _, words in found for w in words], "avoid": [], "source": "rules"}


def only_budget(text):
    """True for messages such as 'cut to 6 lakh', which need no language model."""
    words = re.findall(r"[^\W\d_]+", text.lower())
    return bool(re.search(r"\d", text)) and all(w in BUDGET_WORDS for w in words)
