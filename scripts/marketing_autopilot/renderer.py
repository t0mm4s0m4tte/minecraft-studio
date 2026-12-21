"""Four 1080x1350 slides: HTML/CSS via Playwright, Pillow when Playwright is unavailable."""
import html
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT / "docs" / "img"
FONTS = ROOT / "docs" / "assets" / "fonts"
W, H, PAD = 1080, 1350, 88
BG, INK, MUTED, COPPER = "#0F1012", "#ECE8E1", "#9A958C", "#C98A52"
BADGE = "IRIS + SODIUM · <= 3.8 MS"
LINK_TEXT = "t0mm4s0m4tte.github.io/minecraft-studio"

CSS = f"""
@font-face{{font-family:E;src:url("{(FONTS / 'epilogue-latin.woff2').as_uri()}");font-weight:100 900}}
@font-face{{font-family:M;src:url("{(FONTS / 'jetbrains-mono-latin.woff2').as_uri()}");font-weight:100 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:{BG};color:{INK};font-family:E,system-ui,sans-serif;
padding:{PAD}px;display:flex;flex-direction:column;overflow:hidden}}
.mono{{font-family:M,monospace;font-size:26px;letter-spacing:.06em;color:{COPPER}}}
h1{{font-size:96px;line-height:1.02;font-weight:750;letter-spacing:-.02em;text-wrap:balance}}
h2{{font-size:64px;line-height:1.1;font-weight:700}}
p{{font-size:36px;line-height:1.4;color:{MUTED}}}
.rule{{width:120px;height:6px;background:{COPPER};margin:48px 0}}
.shot{{margin:auto -{PAD}px;width:{W}px;max-height:860px;object-fit:contain}}
.foot{{display:flex;justify-content:space-between;align-items:center}}
.badge{{border:2px solid {COPPER};padding:16px 22px}}
li{{list-style:none;font-size:36px;line-height:1.35;padding:28px 0;border-top:1px solid #2A2B2F}}
"""


def _pages(item):
    e = html.escape
    yield (f'<div class="mono">LUMINARY TRIPTYCH</div><div style="margin:auto 0"><h1>{e(item["title"])}</h1>'
           f'<div class="rule"></div><p>{e(item["subtitle"])}</p></div><div class="foot">'
           f'<span class="mono badge">{e(BADGE)}</span><span class="mono">SWIPE -&gt;</span></div>')
    for slide in item["slides"]:
        yield (f'<div class="mono">{e(slide["label"])}</div>'
               f'<img class="shot" src="{(IMG / slide["image"]).as_uri()}"><p>{e(slide["note"])}</p>')
    points = "".join(f"<li>{e(p)}</li>" for p in item["points"])
    yield (f'<div class="mono">BREAKDOWN</div><div style="margin:auto 0"><h2>{e(item["title"])}</h2>'
           f'<div class="rule"></div><ul>{points}</ul></div><h2>Link in bio</h2>'
           f'<p>MIT License · open source</p><div class="mono" style="margin-top:28px">{LINK_TEXT}</div>')


def _render_playwright(item, paths):
    from playwright.sync_api import sync_playwright

    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        for body, path in zip(_pages(item), paths):
            # written to disk so the page has a file:// origin and may load local images and fonts
            source = Path(tmp) / "slide.html"
            source.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{body}', encoding="utf-8")
            page.goto(source.as_uri(), wait_until="load")
            page.evaluate("document.fonts.ready")
            page.screenshot(path=str(path))
        browser.close()


def _font(size, mono=False, weight="Regular"):
    name = "jetbrains-mono-latin.woff2" if mono else "epilogue-latin.woff2"
    for source in (str(FONTS / name), "DejaVuSansMono.ttf" if mono else "DejaVuSans.ttf"):
        try:
            font = ImageFont.truetype(source, size)
        except OSError:
            continue
        try:
            font.set_variation_by_name(weight)
        except (OSError, ValueError):
            pass  # static font
        return font
    return ImageFont.load_default(size)


def _wrap(draw, text, font, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and draw.textlength(trial, font=font) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def _text(draw, y, text, font, fill=INK, leading=1.3):
    for line in _wrap(draw, text, font, W - 2 * PAD):
        draw.text((PAD, y), line, font=font, fill=fill)
        y += int(font.size * leading)
    return y


def _render_pillow(item, paths):
    mono, body = _font(26, mono=True), _font(36)
    title, head = _font(92, weight="Bold"), _font(60, weight="Bold")

    def canvas(kicker):
        im = Image.new("RGB", (W, H), BG)
        draw = ImageDraw.Draw(im)
        _text(draw, PAD, kicker, mono, COPPER)
        return im, draw

    im, d = canvas("LUMINARY TRIPTYCH")
    y = _text(d, 390, item["title"], title, leading=1.08)
    d.rectangle((PAD, y + 40, PAD + 120, y + 46), fill=COPPER)
    _text(d, y + 100, item["subtitle"], body, MUTED)
    bottom = H - PAD - 34
    width = d.textlength(BADGE, font=mono)
    d.rectangle((PAD, bottom - 20, PAD + width + 44, bottom + 46), outline=COPPER, width=2)
    d.text((PAD + 22, bottom), BADGE, font=mono, fill=COPPER)
    d.text((W - PAD, bottom), "SWIPE ->", font=mono, fill=COPPER, anchor="ra")
    im.save(paths[0])

    for slide, path in zip(item["slides"], paths[1:3]):
        im, d = canvas(slide["label"])
        with Image.open(IMG / slide["image"]) as src:
            shot = src.convert("RGBA")
        scale = min(W / shot.width, 860 / shot.height)
        shot = shot.resize((round(shot.width * scale), round(shot.height * scale)), Image.LANCZOS)
        im.paste(shot, ((W - shot.width) // 2, (H - shot.height) // 2), shot)
        note_height = len(_wrap(d, slide["note"], body, W - 2 * PAD)) * int(36 * 1.3)
        _text(d, H - PAD - note_height, slide["note"], body, MUTED)
        im.save(path)

    im, d = canvas("BREAKDOWN")
    y = _text(d, 200, item["title"], head, leading=1.12)
    d.rectangle((PAD, y + 30, PAD + 120, y + 36), fill=COPPER)
    y += 90
    for point in item["points"]:
        d.line((PAD, y, W - PAD, y), fill="#2A2B2F")
        y = _text(d, y + 24, point, body) + 24
    _text(d, H - PAD - 200, "Link in bio", head)
    _text(d, H - PAD - 108, "MIT License · open source", body, MUTED)
    _text(d, H - PAD - 30, LINK_TEXT, mono, COPPER)
    im.save(paths[3])


def render(item, out_dir, engine="auto"):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [out_dir / f"slide-{n}.png" for n in range(1, 5)]
    if engine != "pillow":
        try:
            _render_playwright(item, paths)
            return paths
        except Exception as exc:  # missing package, missing browser, launch failure
            if engine == "playwright":
                raise
            print(f"playwright unavailable ({type(exc).__name__}), using Pillow", file=sys.stderr)
    _render_pillow(item, paths)
    return paths
