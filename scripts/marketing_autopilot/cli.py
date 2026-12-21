"""python -m scripts.marketing_autopilot (--dry-run | --run) [--item ID]"""
import argparse
import datetime as dt
import json
import os
import tempfile
from pathlib import Path

from . import generator, notify, renderer


def default_vault():
    windows = Path("C:/Vaults/Ufficio")
    return windows if windows.is_dir() else Path.home() / "ufficio" / "vault"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="scripts.marketing_autopilot", description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="temp output, no state change, no notification")
    mode.add_argument("--run", action="store_true")
    ap.add_argument("--item", help="force a backlog id")
    ap.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--vault", type=Path, default=Path(os.environ.get("TRIPTYCH_VAULT") or default_vault()))
    ap.add_argument("--state", type=Path, default=generator.HERE / "state.json")
    ap.add_argument("--out", type=Path, help="dry-run output folder")
    ap.add_argument("--engine", choices=["auto", "playwright", "pillow"], default="auto")
    args = ap.parse_args(argv)

    state = json.loads(args.state.read_text(encoding="utf-8")) if args.state.is_file() else {}
    slot, kind = generator.next_slot(args.date)
    done = [i for i, v in state.get("produced", {}).items() if v.get("slot") == slot.isoformat()]
    if args.run and done and not args.item:
        print(f"slot {slot} already produced ({done[0]}), nothing to do")
        return 0
    try:
        item = generator.select_item(generator.load_backlog(), state, kind, args.item)
    except LookupError as exc:
        print(exc)
        if args.run:
            notify.send_muse(f"Triptych marketing: nessun pacchetto per {slot}, backlog '{kind}' esaurito o id errato.")
        return 1

    copy = generator.build_copy(item)
    if "reddit" in copy and not generator.reddit_due(state, slot):
        del copy["reddit"]

    if args.run:
        # a missing default vault means a broken machine setup: do not create an orphan one
        if not args.vault.is_dir() and args.vault == default_vault():
            print(f"vault not found: {args.vault}")
            return 1
        pack = args.vault / "02 - Conoscenza" / "Marketing-Triptych" / f"{slot}_{item['slug']}"
    else:
        pack = args.out or Path(tempfile.mkdtemp(prefix="triptych-"))
    slides = renderer.render(item, pack, args.engine)
    post = notify.write_package(pack, item, copy, slot, slides)
    print(f"{item['id']} -> {post}")

    if args.run:
        state.setdefault("produced", {})[item["id"]] = {"slot": slot.isoformat(), "run": args.date.isoformat()}
        if "reddit" in copy:
            # assumes the draft gets posted on the slot day; edit state.json if it does not
            state["last_reddit_post"] = slot.isoformat()
        args.state.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        reddit = " + Reddit" if "reddit" in copy else ""
        notify.send_muse(f"Triptych: pacchetto pronto per {slot} 15:00-18:00 CET. {item['title']} "
                         f"(IG + X{reddit}). Vault: {pack.relative_to(args.vault).as_posix()}/post.md")
    return 0
