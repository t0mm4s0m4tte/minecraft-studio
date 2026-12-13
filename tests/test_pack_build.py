import importlib.util
import json
import unittest
from pathlib import Path

try:
    import numpy as np
    from PIL import Image
except ImportError:  # pack build dependencies are optional
    np = None

PACK = Path(__file__).resolve().parent.parent / "packs" / "aetheria-labpbr-32x"
BLOCK = PACK / "assets" / "minecraft" / "textures" / "block"


@unittest.skipIf(np is None, "numpy/Pillow not installed")
class PackBuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("build_pack", PACK / "scripts" / "build_full_pack_32x.py")
        cls.build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.build)

    def specular(self, name, rgb=(120, 110, 100)):
        albedo = np.full((4, 4, 3), rgb, dtype=np.float32)
        return self.build.generate_specular_map(name, albedo, np.full((4, 4), 255, np.uint8))

    def test_token_classification(self):
        for name in ("bedrock", "grass_block_side", "bamboo_planks"):
            self.assertLessEqual(int(self.specular(name)[..., 2].max()), 64, name)
        self.assertEqual(int(self.specular("red_bed")[..., 2].max()), 165)

    def test_ore_metalness_only_on_vein(self):
        albedo = np.full((4, 4, 3), 125, dtype=np.float32)
        albedo[0, 0] = (216, 175, 147)
        spec = self.build.generate_specular_map("iron_ore", albedo, np.full((4, 4), 255, np.uint8))
        self.assertEqual(int(spec[0, 0, 1]), 230)
        self.assertLess(int(spec[1:, 1:, 1].max()), 230)

    def test_normals_capped_on_hard_edges(self):
        rgb = np.zeros((8, 8, 3), dtype=np.float32)
        rgb[::2] = 255
        rgb[:, ::3] = 0
        normal = self.build.generate_normal_map(rgb, np.full((8, 8), 255, np.uint8), False, True)
        x, y = (normal[..., i] / 127.5 - 1 for i in (0, 1))
        self.assertGreaterEqual(float(np.sqrt(1 - x * x - y * y).min() * 255), 150)

    def test_built_water_is_neutral_and_animated(self):
        water = np.array(Image.open(BLOCK / "water_still.png").convert("RGBA"))
        self.assertLessEqual(int(np.ptp(water[..., :3])), 30)
        for name in ("water_still", "water_flow", "lava_still", "lava_flow", "nether_portal"):
            anim = json.loads((BLOCK / f"{name}.png.mcmeta").read_text(encoding="utf-8"))["animation"]
            self.assertTrue(anim.get("interpolate") and anim.get("frametime"), name)


if __name__ == "__main__":
    unittest.main()
