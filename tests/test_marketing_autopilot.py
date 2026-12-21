import datetime as dt
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

from scripts.marketing_autopilot import cli, generator, notify, renderer

MON = dt.date(2026, 12, 28)
THU = dt.date(2026, 12, 31)
ITEMS = generator.load_backlog()


def x_len(text):
    return len(re.sub(r"https?://\S+", "x" * 23, text))


class Selection(unittest.TestCase):
    def test_slot_follows_run_day(self):
        self.assertEqual(generator.next_slot(MON), (dt.date(2026, 12, 29), "showcase"))
        self.assertEqual(generator.next_slot(THU), (dt.date(2027, 1, 1), "devlog"))

    def test_skips_produced_and_filters_type(self):
        first = generator.select_item(ITEMS, {}, "showcase")
        second = generator.select_item(ITEMS, {"produced": {first["id"]: {}}}, "showcase")
        self.assertNotEqual(first["id"], second["id"])
        self.assertEqual(second["type"], "showcase")

    def test_forced_and_exhausted(self):
        self.assertEqual(generator.select_item(ITEMS, {}, "showcase", "devlog-02-gtx1650")["type"], "devlog")
        done = {"produced": {i["id"]: {} for i in ITEMS}}
        with self.assertRaises(LookupError):
            generator.select_item(ITEMS, done, "devlog")


class Copy(unittest.TestCase):
    def test_backlog_formats_and_assets(self):
        self.assertEqual(len(ITEMS), 6)
        for item in ITEMS:
            with self.subTest(item["id"]):
                copy = generator.build_copy(item)
                self.assertIn("#irisshaders", copy["instagram"])
                self.assertLessEqual(len(copy["instagram"]), 2200)
                self.assertEqual(len(copy["x"]), 1 if item["type"] == "showcase" else 3)
                self.assertEqual(len(item["x_images"]), 2)
                for post in copy["x"] + [copy["x_reply"]]:
                    self.assertLessEqual(x_len(post), 280, post)
                self.assertIn(generator.LINK, copy["x_reply"])
                images = [s["image"] for s in item["slides"]] + item["x_images"]
                for rel in images + item.get("reddit", {}).get("images", []):
                    self.assertTrue((renderer.IMG / rel).is_file(), rel)

    def test_reddit_14_days(self):
        day = dt.date(2026, 12, 29)
        self.assertTrue(generator.reddit_due({}, day))
        self.assertFalse(generator.reddit_due({"last_reddit_post": "2026-12-16"}, day))
        self.assertTrue(generator.reddit_due({"last_reddit_post": "2026-12-15"}, day))

    def test_llm_cannot_add_numbers(self):
        with mock.patch.dict("os.environ", {"OLLAMA_MODEL": "m"}), \
             mock.patch.object(generator, "_ollama", return_value="Now 900 fps"):
            self.assertEqual(generator.refine("Budget 3.8 ms"), "Budget 3.8 ms")


class Render(unittest.TestCase):
    def check(self, engine):
        with tempfile.TemporaryDirectory() as tmp:
            paths = renderer.render(ITEMS[0], Path(tmp), engine=engine)
            self.assertEqual(len(paths), 4)
            for p in paths:
                with Image.open(p) as im:
                    self.assertEqual((im.format, im.size), ("PNG", (1080, 1350)))

    def test_pillow(self):
        self.check("pillow")

    def test_default_engine(self):
        self.check("auto")


class Run(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.vault = Path(self.tmp.name) / "vault"
        self.state = Path(self.tmp.name) / "state.json"
        self.args = ["--vault", str(self.vault), "--state", str(self.state), "--engine", "pillow",
                     "--date", MON.isoformat()]

    def test_run_saves_package_state_and_notifies_once(self):
        with mock.patch("urllib.request.urlopen") as post:
            self.assertEqual(cli.main(["--run", *self.args]), 0)
            self.assertEqual(cli.main(["--run", *self.args]), 0)  # same slot: no second package
        self.assertEqual(post.call_count, 1)
        body = json.loads(post.call_args.args[0].data)
        self.assertIn("2026-12-29", body["testo"])
        (pack,) = (self.vault / "02 - Conoscenza" / "Marketing-Triptych").iterdir()
        md = (pack / "post.md").read_text(encoding="utf-8")
        self.assertTrue(md.endswith("\n"))
        self.assertIn("r/MinecraftShaders", md)
        self.assertEqual(len(list(pack.glob("slide-*.png"))), 4)
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertEqual(len(state["produced"]), 1)
        self.assertEqual(state["last_reddit_post"], "2026-12-29")

    def test_dry_run_touches_nothing(self):
        out = Path(self.tmp.name) / "out"
        with mock.patch("urllib.request.urlopen") as post:
            self.assertEqual(cli.main(["--dry-run", *self.args, "--out", str(out)]), 0)
        post.assert_not_called()
        self.assertFalse(self.state.exists())
        self.assertFalse(self.vault.exists())

    def test_muse_down_is_not_fatal(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError("down")):
            self.assertFalse(notify.send_muse("ciao"))


if __name__ == "__main__":
    unittest.main()
