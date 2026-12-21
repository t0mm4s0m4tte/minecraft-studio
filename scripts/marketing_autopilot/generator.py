"""Backlog selection, state rules and deterministic copy (optional Ollama polish)."""
import datetime as dt
import json
import os
import re
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINK = "https://t0mm4s0m4tte.github.io/minecraft-studio/"
HASHTAGS = "#minecraft #minecraftshaders #minecraft121 #irisshaders #sodiummod #labpbr #minecraftmods"
SLOTS = {1: "showcase", 4: "devlog"}  # Tuesday, Friday
REDDIT_MIN_DAYS = 14


def load_backlog(path=HERE / "backlog.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def next_slot(today):
    """First Tuesday or Friday strictly after `today`."""
    for offset in range(1, 8):
        day = today + dt.timedelta(days=offset)
        if day.weekday() in SLOTS:
            return day, SLOTS[day.weekday()]


def select_item(items, state, kind, item_id=None):
    for item in items:
        if item_id:
            if item["id"] == item_id:
                return item
        elif item["type"] == kind and item["id"] not in state.get("produced", {}):
            return item
    raise LookupError(f"unknown item: {item_id}" if item_id else f"no unproduced '{kind}' item left in the backlog")


def reddit_due(state, day):
    last = state.get("last_reddit_post")
    return not last or (day - dt.date.fromisoformat(last)).days >= REDDIT_MIN_DAYS


def _ollama(prompt):
    url = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
    body = {"model": os.environ["OLLAMA_MODEL"], "prompt": prompt, "stream": False}
    req = urllib.request.Request(f"{url}/api/generate", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as res:
        return json.loads(res.read())["response"].strip()


def refine(text):
    """Polish with a local model if OLLAMA_MODEL is set; keep the template otherwise."""
    if not os.environ.get("OLLAMA_MODEL"):
        return text
    try:
        out = _ollama("Tighten this caption. Plain technical English, no hype, no emoji, "
                      "do not add facts. Return only the caption.\n\n" + text)
    except (OSError, ValueError, KeyError):
        return text
    # ponytail: only guards against invented numbers and runaway length; the post is reviewed by hand anyway
    added = set(re.findall(r"\d+", out)) - set(re.findall(r"\d+", text))
    return out if out and not added and len(out) <= len(text) * 1.2 else text


def build_copy(item):
    copy = {
        "instagram": f"{refine(item['instagram'])}\n\nBefore/after and source: link in bio. MIT licensed.\n\n{HASHTAGS}",
        "x": list(item["x"]),
        "x_reply": f"Before/after slider and LabPBR inspector, in the browser:\n{LINK}",
    }
    if "reddit" in item:
        reddit = item["reddit"]
        copy["reddit"] = {**reddit, "comment": reddit["comment"].format(link=LINK)}
    return copy
