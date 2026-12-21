"""Vault package (images + Markdown) and Muse Inbox notification."""
import json
import os
import sys
import urllib.request
from pathlib import Path

from PIL import Image

from .renderer import IMG

# The portineria listens on the Tailscale address only, not on 127.0.0.1.
MUSE_URL = "http://100.94.168.109:8090/api/muse/notifiche"


def _export(rel, pack, prefix):
    """Copy a source image next to the post as PNG, so the package is usable from any machine."""
    name = f"{prefix}-{Path(rel).stem}.png"
    with Image.open(IMG / rel) as im:
        im.convert("RGB").save(pack / name)
    return name


def _block(text):
    return f"```text\n{text}\n```\n"


def write_package(pack, item, copy, slot, slides):
    x_images = ", ".join(f"`{_export(r, pack, f'x{n}')}`" for n, r in enumerate(item["x_images"], 1))
    out = [f"# {item['title']} ({slot.isoformat()}, 15:00-18:00 CET)\n",
           "Bozza automatica: pubblicazione manuale.\n",
           "## Instagram (@luminarytriptych), carosello 4:5\n",
           "".join(f"![[{p.name}]]\n" for p in slides),
           _block(copy["instagram"]),
           "## X (@triptychmc)\n",
           f"Immagini: {x_images}\n"]
    if len(copy["x"]) > 1:
        out.append("Thread: prima immagine sul tweet 1, seconda sul tweet 2.\n")
    out += [_block(t) for t in copy["x"]]
    out += ["Reply con link:\n", _block(copy["x_reply"]), "## Reddit (r/MinecraftShaders)\n"]
    if "reddit" in copy:
        reddit = copy["reddit"]
        names = ", ".join(f"`{_export(r, pack, 'reddit')}`" for r in reddit["images"])
        out += [f"Solo screenshot nudi 16:9: {names}\n", "Titolo:\n", _block(reddit["title"]),
                "Primo commento:\n", _block(reddit["comment"])]
    else:
        out.append("Nessun post Reddit per questo slot.\n")
    path = pack / "post.md"
    path.write_text("\n".join(out).rstrip("\n") + "\n\n", encoding="utf-8", newline="\n")
    return path


def send_muse(text):
    url = os.environ.get("MUSE_NOTIFICHE_URL") or MUSE_URL
    headers = {"Content-Type": "application/json"}
    token = os.environ.get("MUSE_BRIDGE_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps({"sorgente": "triptych-marketing", "testo": text[:4000]}).encode("utf-8")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body, headers, method="POST"), timeout=10):
            return True
    except (OSError, ValueError) as exc:
        print(f"Muse notification failed: {type(exc).__name__}", file=sys.stderr)
        return False
