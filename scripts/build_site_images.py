"""Build the website's texture plates and WebGL atlases from the real Aetheria pack.

Run from the repo root: python scripts/build_site_images.py
Writes docs/img/plate-{colour,normal,specular}.png (4x, for the Textures section)
and docs/img/atlas-{albedo,normal,spec,height}.png (1x, opaque RGB, for the live preview).
With a folder argument, instead builds the hero, Before/After and benchmark images from real screenshots.
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
TEX = ROOT / "packs/aetheria-labpbr-32x/assets/minecraft/textures/block"
OUT = ROOT / "docs/img"
BLOCKS = [
    "stone_bricks", "deepslate_diamond_ore", "chiseled_copper", "cut_copper",
    "oxidized_cut_copper", "gold_block", "amethyst_block", "oak_planks",
    "chiseled_tuff_bricks", "prismarine_bricks", "mossy_cobblestone", "polished_blackstone_bricks",
]
COLS, ROWS, SIZE = 4, 3, 32
BG = (22, 28, 26)  # --p-bg


def load(name, suffix):
    return Image.open(TEX / f"{name}{suffix}.png").convert("RGBA").resize((SIZE, SIZE), Image.NEAREST)


def flat(im):
    base = Image.new("RGB", im.size, BG)
    base.paste(im, mask=im.split()[3])
    return base


def plate(suffix, out, scale=4, gap=4):
    t = SIZE * scale
    im = Image.new("RGB", (COLS * t + (COLS - 1) * gap, ROWS * t + (ROWS - 1) * gap), BG)
    for i, b in enumerate(BLOCKS):
        src = load(b, suffix)
        # channel maps: show the raw RGB data, ignore the alpha (height / emission)
        tile = flat(src) if suffix == "" else src.convert("RGB")
        im.paste(tile.resize((t, t), Image.NEAREST), ((i % COLS) * (t + gap), (i // COLS) * (t + gap)))
    im.save(OUT / out, optimize=True)


def atlas(suffix, out, pick):
    im = Image.new("RGB", (COLS * SIZE, ROWS * SIZE))
    for i, b in enumerate(BLOCKS):
        im.paste(pick(load(b, suffix)), ((i % COLS) * SIZE, (i // COLS) * SIZE))
    im.save(OUT / out, optimize=True)


# #light: each item on the dark ground with a glow sized by its in-game light level (0-15)
LIGHTS = [
    [("item_lantern", 15), ("item_lava_bucket", 15), ("torch", 14), ("item_glow_berries", 14)],
    [("item_sea_pickle", 12), ("soul_torch", 10), ("item_spectral_arrow", 10)],
    [("copper_bulb_lit", 15), ("exposed_copper_bulb_lit", 12), ("weathered_copper_bulb_lit", 8), ("oxidized_copper_bulb_lit", 4)],
]
WARM, SOUL = (255, 178, 96), (96, 214, 230)


def light_plot(out, cell=256, item=128):
    w, h = 4 * cell, 3 * cell
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    import math
    px = glow.load()
    spots = []
    for r, row in enumerate(LIGHTS):
        x0 = (w - len(row) * cell) // 2  # short rows sit centred
        for c, (name, level) in enumerate(row):
            spots.append((x0 + c * cell + cell // 2, r * cell + cell // 2, level, SOUL if name == "soul_torch" else WARM, name))
    for y in range(h):
        for x in range(w):
            acc = [0.0, 0.0, 0.0]
            for cx, cy, level, col, _ in spots:
                rad = 24 + level * 11
                d = math.hypot(x - cx, y - cy) / rad
                if d < 1.6:
                    k = (level / 15) * 0.55 * math.exp(-3.2 * d * d)
                    for i in range(3):
                        acc[i] += col[i] * k
            px[x, y] = tuple(min(255, int(BG[i] + acc[i])) for i in range(3))
    for cx, cy, _, _, name in spots:
        src = Image.open(OUT / "tex" / f"{name}.png").convert("RGBA").resize((item, item), Image.NEAREST)
        glow.paste(src, (cx - item // 2, cy - item // 2), src)
    glow.save(OUT / out, optimize=True)


# real in-game screenshots -> hero, social card, before/after pairs and the F3 benchmark shot
PAIRS = {  # site name: (before, after)
    "water": ("overworld_water_off", "overworld_water_on"),
    "cherry": ("overworld_cherry_off", "overworld_cherry_on"),
    "trial": ("overworld_trial_off", "overworld_trial_on_torch"),
    "nether": ("nether_slider1_off", "nether_slider1_on"),
}


def marketing(src):
    def shot(name):
        return Image.open(src / f"{name}.png").convert("RGB")

    def jpg(im, size, path, centering=(0.5, 0.5)):
        fitted = ImageOps.fit(im, size, Image.LANCZOS, centering=centering)
        fitted.save(path, quality=82, optimize=True, progressive=True)

    hero = shot("overworld_water_on")
    jpg(hero, (1920, 1080), OUT / "hero-1920.jpg")
    jpg(hero, (960, 540), OUT / "hero-960.jpg")
    jpg(hero, (800, 726), OUT / "hero-phone.jpg", (0.65, 0.5))  # keeps the lantern reflection
    jpg(hero, Image.open(OUT.parent / "share.jpg").size, OUT.parent / "share.jpg")
    (OUT / "compare").mkdir(exist_ok=True)
    for key, names in PAIRS.items():
        for name, state in zip(names, ("off", "on-torch" if key == "trial" else "on")):
            shot(name).resize((1280, 720), Image.LANCZOS).save(OUT / "compare" / f"{key}-{state}.webp", quality=82, method=6)
    # full size: the F3 text has to stay readable in the lightbox
    shot("benchmark_gtx1650_balanced").save(OUT / "benchmark-gtx1650.webp", quality=82, method=6)


if __name__ == "__main__":
    if len(sys.argv) > 1:  # python scripts/build_site_images.py <folder of screenshots>
        marketing(Path(sys.argv[1]))
        sys.exit("ok")
    light_plot("light-plot.png")
    plate("", "plate-colour.png")
    plate("_n", "plate-normal.png")
    plate("_s", "plate-specular.png")
    atlas("", "atlas-albedo.png", flat)
    atlas("_n", "atlas-normal.png", lambda m: m.convert("RGB"))  # R,G normal xy; B AO
    atlas("_s", "atlas-spec.png", lambda m: m.convert("RGB"))  # R smoothness; G F0/metal; B porosity
    atlas("_n", "atlas-height.png", lambda m: Image.merge("RGB", [m.split()[3]] * 3))  # height from alpha
    print("ok")
