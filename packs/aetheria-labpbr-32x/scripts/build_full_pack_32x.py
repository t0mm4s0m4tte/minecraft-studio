"""Build Full Pack 32x LabPBR 1.3 for Minecraft 1.21.1.

Processes all block and item textures from the vanilla 1.21.1 JAR,
upscaling them to 32x using Scale2x / EPX with sub-texel micro-detailing,
generating LabPBR 1.3 normal (_n.png) and specular (_s.png) maps.
Albedos listed in handcrafted_albedos.txt are kept; everything else is rebuilt.
"""

from concurrent.futures import ProcessPoolExecutor
import io
import json
import math
import os
import sys
import time
import zipfile

import numpy as np
from PIL import Image

VANILLA_JAR = os.environ.get("MC_VANILLA_JAR", os.path.expandvars(r"%APPDATA%\.minecraft\versions\1.21.1\1.21.1.jar"))
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK_TARGET_DIR = os.path.join(BASE_DIR, "assets", "minecraft", "textures", "block")
ITEM_TARGET_DIR = os.path.join(BASE_DIR, "assets", "minecraft", "textures", "item")
ENV_TARGET_DIR = os.path.join(BASE_DIR, "assets", "minecraft", "textures", "environment")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "handcrafted_albedos.txt"), encoding="utf-8") as _f:
    HANDCRAFTED = set(_f.read().split())

# Max tangential tilt of the normal map: 0.6 -> nz >= 0.8
MAX_TILT = 0.6

# Empty vanilla animations get explicit timing; liquids and portal also interpolate
MCMETA_OVERRIDES = {
    "water_still": {"frametime": 2, "interpolate": True},
    "water_flow": {"frametime": 1, "interpolate": True},
    "lava_still": {"interpolate": True},
    "lava_flow": {"interpolate": True},
    "nether_portal": {"frametime": 1, "interpolate": True},
    "fire_1": {"frametime": 1},
    "soul_fire_1": {"frametime": 1},
    "respawn_anchor_top": {"frametime": 1},
}

LIQUIDS = {"water_still", "water_flow", "water_overlay", "lava_still", "lava_flow"}


def has_token(name: str, *words: str) -> bool:
    """Whole-token match: "bed" matches red_bed but not bedrock."""
    padded = f"_{name}_"
    return any(f"_{w}_" in padded for w in words)


def luminance(rgb: np.ndarray) -> np.ndarray:
    return (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255.0


def generate_environment_textures():
    """Generates procedural high-definition 32x rain and snow textures."""
    import random
    os.makedirs(ENV_TARGET_DIR, exist_ok=True)
    width, height = 128, 512

    # 1. Rain Texture: fine semi-transparent raindrops with smooth vertical fade
    rain_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    random.seed(1337)
    for _ in range(60):
        cx = random.randint(0, width - 1)
        cy = random.randint(0, height - 1)
        streak_len = random.randint(14, 28)
        base_alpha = random.randint(90, 160)
        base_r, base_g, base_b = 180, 205, 235
        for dy in range(streak_len):
            py = (cy + dy) % height
            progress = dy / float(streak_len - 1)
            fade = math.sin(progress * math.pi) ** 1.2
            a = int(base_alpha * fade)
            if a > 0:
                rain_img.putpixel((cx, py), (base_r, base_g, base_b, a))
                halo_a = int(a * 0.25)
                if halo_a > 0:
                    rain_img.putpixel(((cx - 1) % width, py), (base_r, base_g, base_b, halo_a))
                    rain_img.putpixel(((cx + 1) % width, py), (base_r, base_g, base_b, halo_a))
    rain_path = os.path.join(ENV_TARGET_DIR, "rain.png")
    rain_img.save(rain_path)

    # 2. Snow Texture: soft circular microscopic snowflakes
    snow_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    random.seed(4242)
    for _ in range(90):
        fx = random.randint(0, width - 1)
        fy = random.randint(0, height - 1)
        flake_radius = random.choice([1, 2, 2, 3])
        max_alpha = random.randint(180, 240)
        for dy in range(-flake_radius, flake_radius + 1):
            for dx in range(-flake_radius, flake_radius + 1):
                dist = math.sqrt(dx * dx + dy * dy)
                if dist <= flake_radius:
                    px = (fx + dx) % width
                    py = (fy + dy) % height
                    falloff = max(0.0, 1.0 - (dist / float(flake_radius + 0.5)))
                    alpha = int(max_alpha * (falloff ** 1.3))
                    if alpha > 0:
                        cur_a = snow_img.getpixel((px, py))[3]
                        snow_img.putpixel((px, py), (245, 250, 255, min(255, cur_a + alpha)))
    snow_path = os.path.join(ENV_TARGET_DIR, "snow.png")
    snow_img.save(snow_path)
    print(f"Generated environment textures: rain.png, snow.png in {ENV_TARGET_DIR}")

POM_FLAT_KEYWORDS = {
    "flower", "sapling", "grass", "fern", "vine", "lily", "rail", "ladder", "pane",
    "door", "trapdoor", "torch", "lantern", "candle", "chain", "web", "crop", "wheat",
    "carrot", "potato", "beetroot", "stem", "kelp", "seagrass", "coral", "amethyst_bud",
    "cluster", "pointed_dripstone", "scaffolding", "bars", "grate", "spawner", "carpet",
    "snow", "bed", "cake", "comparator", "repeater", "redstone_dust", "lever", "button",
    "tripwire", "bamboo", "azalea", "dripleaf", "roots", "sprouts", "fungus", "mushroom",
    "sugar_cane", "cactus", "dead_bush", "fire", "campfire", "bell", "anvil", "grindstone",
    "lectern", "stonecutter", "brewing_stand", "cauldron", "hopper", "chorus", "end_rod",
    "lightning_rod", "heavy_core", "dragon_egg", "pink_petals", "pitcher", "torchflower",
    "sculk_vein", "sensor", "shrieker", "frogspawn", "hanging_sign", "sign",
    "flowering", "leaves", "portal"
}


def is_pom_flat(name_lower: str, is_item: bool, has_transparent_pixels: bool) -> bool:
    if is_item:
        return True
    if has_transparent_pixels:
        return True
    if "grass_block_top" in name_lower:
        return False
    return has_token(name_lower, *POM_FLAT_KEYWORDS)


def scale2x_epx(img_rgba: np.ndarray) -> np.ndarray:
    """Scale2x / EPX algorithm vectorized in NumPy on RGBA image (H, W, 4).

    Input: (H, W, 4) uint8
    Output: (2H, 2W, 4) uint8
    """
    h, w, c = img_rgba.shape
    p = img_rgba.astype(np.int32)

    # Shifted neighbors with clamp border
    a = np.pad(p[:-1, :, :], ((1, 0), (0, 0), (0, 0)), mode="edge")  # up
    d = np.pad(p[1:, :, :], ((0, 1), (0, 0), (0, 0)), mode="edge")  # down
    c_left = np.pad(p[:, :-1, :], ((0, 0), (1, 0), (0, 0)), mode="edge")  # left
    b = np.pad(p[:, 1:, :], ((0, 0), (0, 1), (0, 0)), mode="edge")  # right

    def is_equal(x, y):
        # Color distance on RGB < 18 and same alpha state (or difference < 18)
        rgb_diff = np.max(np.abs(x[..., :3] - y[..., :3]), axis=-1)
        a_diff = np.abs(x[..., 3] - y[..., 3])
        return (rgb_diff < 18) & (a_diff < 18)

    eq_c_a = is_equal(c_left, a)
    eq_c_d = is_equal(c_left, d)
    eq_a_b = is_equal(a, b)
    eq_b_d = is_equal(b, d)

    cond_e0 = eq_c_a & (~eq_c_d) & (~eq_a_b)
    cond_e1 = eq_a_b & (~eq_c_a) & (~eq_b_d)
    cond_e2 = eq_c_d & (~eq_b_d) & (~eq_c_a)
    cond_e3 = eq_b_d & (~eq_a_b) & (~eq_c_d)

    e0 = np.where(cond_e0[..., None], c_left, p)
    e1 = np.where(cond_e1[..., None], a, p)
    e2 = np.where(cond_e2[..., None], d, p)
    e3 = np.where(cond_e3[..., None], b, p)

    # Assemble into (2H, 2W, 4)
    out = np.empty((2 * h, 2 * w, c), dtype=np.int32)
    out[0::2, 0::2] = e0
    out[0::2, 1::2] = e1
    out[1::2, 0::2] = e2
    out[1::2, 1::2] = e3

    # Strictly preserve alpha without spurious partial alpha on cutouts
    # If original alpha was 0, keep 0. If 255, keep 255.
    return out.astype(np.uint8)


def generate_normal_map(albedo_rgb: np.ndarray, albedo_alpha: np.ndarray, pom_flat: bool, is_rock_or_metal: bool) -> np.ndarray:
    """Generates LabPBR 1.3 Normal + AO + Height (_n.png) from albedo.
    albedo_rgb: (H, W, 3) float 0..255
    albedo_alpha: (H, W) uint8

    Gaussian pre-blur + Scharr gradient, tilt capped at MAX_TILT.
    """
    h, w = albedo_alpha.shape
    mode = "edge" if pom_flat else "wrap"

    def shift(img, dy, dx):
        return np.pad(img, 1, mode=mode)[1 - dy:1 - dy + h, 1 - dx:1 - dx + w]

    lum = luminance(albedo_rgb)
    for axis in (0, 1):  # separable [1, 2, 1] blur removes texel noise
        step = (1, 0) if axis == 0 else (0, 1)
        lum = (shift(lum, *step) + 2 * lum + shift(lum, -step[0], -step[1])) / 4.0

    def scharr(sy, sx):
        # Difference between the neighbour row/column at (sy, sx) and its opposite
        side = (sx, sy)
        return (
            3 * (shift(lum, sy + side[0], sx + side[1]) - shift(lum, -sy + side[0], -sx + side[1]))
            + 10 * (shift(lum, sy, sx) - shift(lum, -sy, -sx))
            + 3 * (shift(lum, sy - side[0], sx - side[1]) - shift(lum, -sy - side[0], -sx - side[1]))
        ) / 16.0

    strength = 2.6 if is_rock_or_metal else 1.8
    # shift(img, 0, 1) reads the left neighbour, shift(img, -1, 0) the one below
    dx = scharr(0, 1) * strength
    dy = scharr(-1, 0) * strength
    return encode_normal(dx, dy, lum, albedo_alpha, pom_flat)


def encode_normal(dx, dy, lum, albedo_alpha, pom_flat) -> np.ndarray:
    len_xy = np.sqrt(dx * dx + dy * dy)
    scale = np.where(len_xy > MAX_TILT, MAX_TILT / np.maximum(len_xy, 1e-5), 1.0)

    # Red & Green: normal vector mapped to 0..255
    n_r = np.clip(128.0 + dx * scale * 127.0, 0, 255).astype(np.uint8)
    n_g = np.clip(128.0 + dy * scale * 127.0, 0, 255).astype(np.uint8)

    # Blue: Ambient Occlusion (AO)
    ao = np.clip(235.0 + (lum - np.mean(lum)) * 70.0, 190, 255).astype(np.uint8)

    # Alpha: Height (POM), shallow relief relative to the texture's own range
    if pom_flat:
        height = np.full(lum.shape, 255, dtype=np.uint8)
    else:
        rel = (lum - lum.min()) / max(float(lum.max() - lum.min()), 0.25)
        height = np.clip(190.0 + rel * 64.0, 190, 254).astype(np.uint8)

    normal_rgba = np.stack([n_r, n_g, ao, height], axis=-1)

    # Where albedo alpha == 0, force _n = (128, 128, 255, 255)
    normal_rgba[albedo_alpha == 0] = [128, 128, 255, 255]
    return normal_rgba


def ore_vein_mask(name_lower: str, rgb: np.ndarray) -> np.ndarray:
    """Pixels that belong to the mineral vein, not to the host rock."""
    lum = luminance(rgb)
    chroma = rgb.max(axis=-1) - rgb.min(axis=-1)
    if name_lower.startswith("nether_"):  # netherrack is itself saturated
        return (lum > np.median(lum) + 0.15) & (rgb[..., 1] > rgb[..., 0] * 0.5)
    if has_token(name_lower, "coal"):
        return lum < np.median(lum) - 0.12
    return chroma > 30


def generate_specular_map(name_lower: str, albedo_rgb: np.ndarray, albedo_alpha: np.ndarray) -> np.ndarray:
    """Generates LabPBR 1.3 Specular map (_s.png) based on material classification.
    R: Roughness (perceptual smoothness inverted: high R = smoother)
    G: F0 / Metalness (230..237 = metal, dielectric < 230)
    B: Porosity / Subsurface Scattering (SSS)
    A: Emissive (1..254)
    """
    h, w, _ = albedo_rgb.shape
    l_lum = luminance(albedo_rgb)

    def has(*words):
        return has_token(name_lower, *words)

    r_ch = np.zeros((h, w), dtype=np.uint8)
    g_ch = np.zeros((h, w), dtype=np.uint8)
    b_ch = np.zeros((h, w), dtype=np.uint8)
    a_ch = np.zeros((h, w), dtype=np.uint8)

    r_alb = albedo_rgb[..., 0]
    g_alb = albedo_rgb[..., 1]
    b_alb = albedo_rgb[..., 2]

    # Tool detection for per-pixel handle vs head
    is_tool = has("sword", "pickaxe", "axe", "shovel", "hoe", "trident", "arrow", "mace", "spyglass", "brush")
    tool_handle_mask = np.zeros((h, w), dtype=bool)
    if is_tool and not has("golden", "copper"):
        tool_handle_mask = (r_alb > b_alb * 1.4) & (g_alb > b_alb * 1.1) & (albedo_alpha > 0)

    # Material categorization
    # A. Metals
    is_gold = has("gold", "golden", "bell", "clock")
    is_iron = has(
        "iron", "anvil", "chain", "minecart", "bucket", "shears", "compass",
        "piston", "hopper", "cauldron", "rail", "bars", "heavy_core", "mace", "shield"
    ) and not is_gold
    is_copper = has("copper", "lightning_rod", "spyglass", "brush") and not is_gold
    is_netherite = has("netherite", "ancient_debris", "lodestone")

    # B. Gems, Glass, Crystals
    is_gem = has(
        "diamond", "emerald", "amethyst", "lapis", "prismarine_crystals",
        "heart_of_the_sea", "ender_pearl"
    )
    is_glass_ice = has("glass", "ice", "conduit", "potion", "bottle")
    is_mineral_crystal = has(
        "quartz", "calcite", "bone", "shell", "turtle_scute", "armadillo"
    )

    # C. Emissives
    is_emissive = has(
        "lava", "fire", "magma", "glowstone", "sea_lantern", "shroomlight", "torch", "lantern",
        "froglight", "jack_o_lantern", "beacon", "end_rod", "blaze", "glow_ink",
        "glow_berries", "glow_item_frame", "ender_eye", "nether_star", "experience_bottle",
        "dragon_breath", "crying_obsidian", "respawn_anchor", "sculk_catalyst",
        "sculk_sensor", "calibrated_sculk_sensor", "sculk_shrieker", "amethyst_cluster",
        "torchflower", "redstone_lamp_on", "nether_portal", "lit", "on"
    )

    # D. Foliage, Plants, Organics
    is_soil_block = name_lower.startswith("grass_block_") and name_lower != "grass_block_top"
    is_organic = not is_soil_block and has(
        "leaves", "grass", "seagrass", "fern", "vine", "vines", "lily", "flower", "cornflower",
        "sunflower", "torchflower", "sapling", "azalea", "moss", "dripleaf", "kelp", "coral",
        "cactus", "sugar_cane", "bamboo", "melon", "pumpkin", "apple", "berry", "berries",
        "carrot", "potato", "beetroot", "chorus", "mushroom", "fungus", "wart", "slime",
        "honey", "wax", "sponge", "wool", "carpet", "bed", "banner", "leather", "meat",
        "beef", "porkchop", "chicken", "mutton", "rabbit", "cod", "salmon", "bread",
        "cookie", "cake", "pie", "stew", "soup", "egg", "feather", "string", "web",
        "paper", "book"
    )

    # E. Woods & Barks (checked before organics, so bamboo planks stay wood)
    is_wood = has(
        "log", "wood", "stem", "hyphae", "planks", "stripped", "door", "trapdoor",
        "fence", "gate", "sign", "boat", "chest", "barrel", "crafting_table", "bookshelf",
        "lectern", "composter", "note_block", "jukebox", "loom", "cartography",
        "fletching", "smithing", "stick", "bowl", "bow", "crossbow", "fishing_rod",
        "bamboo_block", "bamboo_mosaic"
    ) and not has("mushroom_stem", "melon_stem", "pumpkin_stem", "attached")

    # Mineral defaults
    is_smooth_mineral = has("polished", "smooth", "glazed", "obsidian", "tiles")

    is_ore = has("ore")

    def set_rock():
        r_ch[:] = np.clip(40.0 + l_lum * 45.0, 25, 95).astype(np.uint8)
        g_ch[:] = 12
        b_ch[:] = 48

    # Classification Assignment
    if is_ore:
        set_rock()
        vein = ore_vein_mask(name_lower, albedo_rgb)
        metal = 230 if has("iron") else 234 if has("gold") else 233 if has("copper") else None
        r_ch[vein] = 200 if metal else 235 if has("diamond", "emerald", "lapis", "quartz") else 90
        g_ch[vein] = metal if metal else 42 if has("diamond", "emerald", "lapis") else 12
        b_ch[vein] = 0
    elif is_iron:
        r_val = np.clip(185.0 + l_lum * 55.0, 160, 240).astype(np.uint8)
        r_ch[:] = r_val
        g_ch[:] = 230
        b_ch[:] = 0
    elif is_gold:
        r_val = np.clip(205.0 + l_lum * 45.0, 180, 248).astype(np.uint8)
        r_ch[:] = r_val
        g_ch[:] = 234
        b_ch[:] = 0
    elif is_copper:
        # Per-pixel oxidized patina check
        is_patina = g_alb > (r_alb * 1.08)
        r_ch[:] = np.where(is_patina, 75, 195)
        g_ch[:] = np.where(is_patina, 12, 233)
        b_ch[:] = np.where(is_patina, 45, 0)
    elif is_netherite:
        r_val = np.clip(170.0 + l_lum * 50.0, 145, 225).astype(np.uint8)
        r_ch[:] = r_val
        g_ch[:] = 235
        b_ch[:] = 0
    elif is_gem:
        r_ch[:] = 235
        g_ch[:] = 42
        b_ch[:] = 110
    elif is_glass_ice:
        r_ch[:] = 242
        g_ch[:] = 24
        b_ch[:] = 85
    elif is_mineral_crystal:
        r_ch[:] = 145
        g_ch[:] = 18
        b_ch[:] = 75
    elif is_wood:
        r_ch[:] = np.clip(55.0 + l_lum * 45.0, 40, 105).astype(np.uint8)
        g_ch[:] = 10
        b_ch[:] = 32
    elif is_organic:
        if has("slime", "honey"):
            r_ch[:] = 215
            g_ch[:] = 20
            b_ch[:] = 210
        else:
            r_ch[:] = np.clip(45.0 + l_lum * 45.0, 35, 110).astype(np.uint8)
            g_ch[:] = 10
            b_ch[:] = 165
    elif is_smooth_mineral:
        r_val = np.clip(135.0 + l_lum * 55.0, 115, 195).astype(np.uint8)
        r_ch[:] = r_val
        g_ch[:] = 16
        b_ch[:] = 20
    else:
        set_rock()

    # Tool handle override (wood)
    if is_tool:
        r_ch[tool_handle_mask] = 65
        g_ch[tool_handle_mask] = 10
        b_ch[tool_handle_mask] = 30
        if has("diamond"):
            blade_mask = ~tool_handle_mask
            r_ch[blade_mask] = 235
            g_ch[blade_mask] = 42
        elif has("stone"):
            blade_mask = ~tool_handle_mask
            r_ch[blade_mask] = 55
            g_ch[blade_mask] = 12

    # Emissive channel
    if name_lower.startswith("lava"):
        # Every molten pixel glows, crust included
        a_ch[:] = np.clip(160.0 + l_lum * 120.0, 160, 254).astype(np.uint8)
    elif is_emissive:
        # Bright or glowing pixels
        emissive_mask = (l_lum > 0.45) | (b_alb > 180) | ((r_alb > 200) & (g_alb > 100))
        emiss_val = np.clip(l_lum * 235.0, 90, 250).astype(np.uint8)
        a_ch[:] = np.where(emissive_mask, emiss_val, 0)

    specular_rgba = np.stack([r_ch, g_ch, b_ch, a_ch], axis=-1)

    # Where albedo alpha == 0, force _s = (0, 0, 0, 0)
    zero_mask = albedo_alpha == 0
    specular_rgba[zero_mask] = [0, 0, 0, 0]

    return specular_rgba


def upscale_soft(frame: np.ndarray) -> np.ndarray:
    """2x bilinear upscale with wrap-around, so tiling liquids stay seamless."""
    size = (frame.shape[1], frame.shape[0])
    padded = np.pad(frame, ((2, 2), (2, 2), (0, 0)), mode="wrap")
    big = Image.fromarray(padded, "RGBA").resize((padded.shape[1] * 2, padded.shape[0] * 2), Image.BILINEAR)
    return np.array(big)[4:4 + size[1] * 2, 4:4 + size[0] * 2]


def water_maps(albedo: np.ndarray, phase: float):
    """Soft periodic wave normal + water specular. phase in [0, 1) loops seamlessly."""
    h, w, _ = albedo.shape
    y, x = np.indices((h, w)) / np.array([h, w]).reshape(2, 1, 1)
    a = 2 * np.pi * (x + 2 * y + phase)
    b = 2 * np.pi * (2 * x - y - phase)
    dx = 0.09 * np.cos(a) + 0.08 * np.cos(b)
    dy = 0.13 * np.cos(a) - 0.05 * np.cos(b)
    alpha = albedo[..., 3]
    normal = encode_normal(dx, dy, np.full((h, w), 0.5), alpha, True)
    spec = np.zeros((h, w, 4), dtype=np.uint8)
    spec[alpha > 0] = [250, 5, 0, 0]  # very smooth, F0 = 0.02
    return normal, spec


def liquid_frame(name: str, src: np.ndarray, phase: float):
    soft = upscale_soft(src)
    lum = luminance(soft[..., :3].astype(np.float32))
    if name.startswith("water"):
        # Neutral gray (biome tint colours it): keep only a trace of the vanilla pattern
        gray = np.clip(180.0 + (lum - lum.mean()) * 255.0 * 0.2, 165, 195).astype(np.uint8)
        soft[..., :3] = gray[..., None]
        normal, spec = water_maps(soft, phase)
    else:
        # Dark crust -> orange magma -> yellow hot spots, driven by vanilla motion
        stops = [0.25, 0.42, 0.55, 0.80]
        colors = np.array([[120, 28, 6], [200, 62, 6], [235, 120, 16], [255, 214, 90]])
        for c in range(3):
            soft[..., c] = np.interp(lum, stops, colors[:, c]).astype(np.uint8)
        f_rgb = soft[..., :3].astype(np.float32)
        normal = generate_normal_map(f_rgb, soft[..., 3], False, False)
        spec = generate_specular_map(name, f_rgb, soft[..., 3])
    return soft, normal, spec


def split_frames(img: np.ndarray):
    h, w, _ = img.shape
    if h > w and h % w == 0:
        return [img[i * w:(i + 1) * w] for i in range(h // w)]
    return [img]


def process_texture_task(task: dict) -> dict:
    """Processes a single texture entry: upscaling and LabPBR map generation."""
    name = task["name"]          # e.g. "stone.png"
    target_dir = task["target_dir"]
    is_item = task["is_item"]

    base_stem = os.path.splitext(name)[0]
    name_lower = base_stem.lower()
    out_path = os.path.join(target_dir, base_stem)

    keep = not is_item and base_stem in HANDCRAFTED and os.path.exists(out_path + ".png")
    if keep:
        with Image.open(out_path + ".png") as img:
            src_frames = split_frames(np.array(img.convert("RGBA")))
    else:
        with Image.open(io.BytesIO(task["image_bytes"])) as img:
            src_frames = split_frames(np.array(img.convert("RGBA")))

    is_rock_or_metal = not is_item and not has_token(name_lower, "leaves", "flower", "grass", "plant", "wool", "wood", "planks")

    # Handcrafted assets keep their tuned emissive channel
    hand_emissive = []
    if keep and os.path.exists(out_path + "_s.png"):
        with Image.open(out_path + "_s.png") as img:
            hand_emissive = split_frames(np.array(img.convert("RGBA")))

    albedos, normals, speculars = [], [], []
    for f_idx, src in enumerate(src_frames):
        if name_lower in LIQUIDS:
            albedo, normal, spec = liquid_frame(name_lower, src, f_idx / len(src_frames))
        else:
            albedo = src if keep else scale2x_epx(src)
            rgb = albedo[..., :3].astype(np.float32)
            alpha = albedo[..., 3]
            pom_flat = is_pom_flat(name_lower, is_item, bool(np.any(alpha < 250)))
            normal = generate_normal_map(rgb, alpha, pom_flat, is_rock_or_metal)
            spec = generate_specular_map(name_lower, rgb, alpha)
            if f_idx < len(hand_emissive):
                spec[..., 3] = hand_emissive[f_idx][..., 3]
        albedos.append(albedo)
        normals.append(normal)
        speculars.append(spec)

    os.makedirs(target_dir, exist_ok=True)
    if not keep:
        Image.fromarray(np.vstack(albedos), "RGBA").save(out_path + ".png", "PNG", optimize=False)
    Image.fromarray(np.vstack(normals), "RGBA").save(out_path + "_n.png", "PNG", optimize=False)
    Image.fromarray(np.vstack(speculars), "RGBA").save(out_path + "_s.png", "PNG", optimize=False)

    # Handle .mcmeta
    mcmeta_bytes = task.get("mcmeta_bytes")
    mcmeta_copied = False
    if mcmeta_bytes:
        mcmeta_json = json.loads(mcmeta_bytes.decode("utf-8"))
        anim = mcmeta_json.get("animation")
        if anim is not None:
            for key in ("width", "height"):
                if key in anim:
                    anim[key] *= 2
            anim.update(MCMETA_OVERRIDES.get(name_lower, {}))
        with open(out_path + ".png.mcmeta", "w", encoding="utf-8", newline="\n") as f:
            json.dump(mcmeta_json, f, indent=2)
        mcmeta_copied = True

    return {
        "status": "skipped" if keep else "generated",
        "name": name,
        "is_item": is_item,
        "mcmeta": mcmeta_copied,
    }


def main():
    start_time = time.time()
    print("=" * 70)
    print("AETHERIA LABPBR 32X - FULL PACK 100% COVERAGE PIPELINE (MC 1.21.1)")
    print("=" * 70)

    if not os.path.exists(VANILLA_JAR):
        print(f"ERROR: Vanilla jar not found at {VANILLA_JAR}")
        sys.exit(1)

    os.makedirs(BLOCK_TARGET_DIR, exist_ok=True)
    os.makedirs(ITEM_TARGET_DIR, exist_ok=True)

    with zipfile.ZipFile(VANILLA_JAR, "r") as z:
        all_names = set(z.namelist())

        block_pngs = sorted([
            f for f in all_names
            if f.startswith("assets/minecraft/textures/block/")
            and f.endswith(".png")
            and not f.endswith("_n.png")
            and not f.endswith("_s.png")
            and "/" not in f[len("assets/minecraft/textures/block/"):]
        ])

        item_pngs = sorted([
            f for f in all_names
            if f.startswith("assets/minecraft/textures/item/")
            and f.endswith(".png")
            and not f.endswith("_n.png")
            and not f.endswith("_s.png")
            and "/" not in f[len("assets/minecraft/textures/item/"):]
        ])

        print(f"Vanilla JAR extracted: {len(block_pngs)} block textures, {len(item_pngs)} item textures.")

        tasks = []
        for p in block_pngs:
            fname = os.path.basename(p)
            img_data = z.read(p)
            meta_name = p + ".mcmeta"
            meta_data = z.read(meta_name) if meta_name in all_names else None
            tasks.append({
                "rel_path": p,
                "name": fname,
                "target_dir": BLOCK_TARGET_DIR,
                "is_item": False,
                "image_bytes": img_data,
                "mcmeta_bytes": meta_data,
            })

        for p in item_pngs:
            fname = os.path.basename(p)
            img_data = z.read(p)
            meta_name = p + ".mcmeta"
            meta_data = z.read(meta_name) if meta_name in all_names else None
            tasks.append({
                "rel_path": p,
                "name": fname,
                "target_dir": ITEM_TARGET_DIR,
                "is_item": True,
                "image_bytes": img_data,
                "mcmeta_bytes": meta_data,
            })

    # Handcrafted textures with no vanilla counterpart still get fresh maps
    jar_blocks = {os.path.basename(p) for p in block_pngs}
    for stem in sorted(HANDCRAFTED):
        if f"{stem}.png" not in jar_blocks:
            tasks.append({"name": f"{stem}.png", "target_dir": BLOCK_TARGET_DIR, "is_item": False, "image_bytes": None})

    print(f"Total tasks prepared: {len(tasks)} (Block: {len(block_pngs)}, Item: {len(item_pngs)})")

    skipped_count = 0
    generated_blocks = 0
    generated_items = 0
    mcmeta_count = 0

    max_workers = min(os.cpu_count() or 4, 16)
    print(f"Executing batch generation with ProcessPoolExecutor (workers={max_workers})...")

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(process_texture_task, tasks, chunksize=16))

    for res in results:
        if res["status"] == "skipped":
            skipped_count += 1
        else:
            if res["is_item"]:
                generated_items += 1
            else:
                generated_blocks += 1
            if res.get("mcmeta"):
                mcmeta_count += 1

    # Count actual files in target directories
    generate_environment_textures()
    final_block_pngs = [f for f in os.listdir(BLOCK_TARGET_DIR) if f.endswith(".png")]
    final_block_albedos = [f for f in final_block_pngs if not f.endswith("_n.png") and not f.endswith("_s.png")]
    final_item_pngs = [f for f in os.listdir(ITEM_TARGET_DIR) if f.endswith(".png")]
    final_item_albedos = [f for f in final_item_pngs if not f.endswith("_n.png") and not f.endswith("_s.png")]

    final_block_mcmeta = [f for f in os.listdir(BLOCK_TARGET_DIR) if f.endswith(".png.mcmeta")]
    final_item_mcmeta = [f for f in os.listdir(ITEM_TARGET_DIR) if f.endswith(".png.mcmeta")]

    elapsed = time.time() - start_time
    print("-" * 70)
    print(f"Pipeline executed in {elapsed:.2f} seconds!")
    print(f"Handcrafted albedos kept (maps rebuilt): {skipped_count}")
    print(f"Newly generated blocks: {generated_blocks} (3 files each = {generated_blocks * 3} PNGs)")
    print(f"Newly generated items: {generated_items} (3 files each = {generated_items * 3} PNGs)")
    print(f"Animation metadata copied/adapted: {mcmeta_count}")
    print("-" * 70)
    print("DIRECTORY STATUS:")
    print(f"  textures/block/ -> {len(final_block_albedos)} albedos, {len(final_block_pngs)} total PNGs, {len(final_block_mcmeta)} .mcmeta")
    print(f"  textures/item/  -> {len(final_item_albedos)} albedos, {len(final_item_pngs)} total PNGs, {len(final_item_mcmeta)} .mcmeta")
    print("=" * 70)


if __name__ == "__main__":
    main()
