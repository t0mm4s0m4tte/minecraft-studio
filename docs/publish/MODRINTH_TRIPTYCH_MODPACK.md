# Metadata Table

| Field | Value |
|---|---|
| **Project Type** | Modpack |
| **Title** | Minecraft Studio — Synergic Triptych |
| **Slug** | `minecraft-studio-triptych` |
| **Summary** | Zero-click LabPBR 1.3 32x Resource Pack, Luminary Iris Shaders & Ambient Luminescence Dynamic Lights bundle for MC 1.21.1. |
| **Categories** | Lightweight, Optimization, Vanilla+ |
| **Loaders** | Fabric |
| **Minecraft Versions** | 1.21.1 |
| **License** | MIT |

---

# Minecraft Studio — Synergic Triptych (MC 1.21.1 LabPBR Suite)

**Minecraft Studio — Synergic Triptych** is the official all-in-one visual and dynamic lighting modpack bundle for **Minecraft 1.21.1** (Fabric), uniting three open-source (MIT) components engineered under a single Technical Architecture Contract for the **Iris + Sodium** rendering pipeline.

Instead of combining mismatched mods, textures, and shaders that cause GC frame stutters, crushed caves, or broken metallic reflections, the Synergic Triptych delivers a pre-calibrated, zero-compromise **LabPBR 1.3** experience out of the box.

---

## Included Triptych Components (English)

### 1. [Ambient Luminescence (v2.2.1)](https://modrinth.com/mod/ambient-luminescence)
*Zero-allocation client-side dynamic lighting engine.*
- **0 B/frame Render Loop**: Precomputed 4,096-entry 3D Euclidean distance LUT and double-buffered FastUtil primitive maps eliminate per-frame heap allocations and GC micro-stutters.
- **Full 1.21.1 Trial Chambers & Underwater Rules**: Native photometric profiles for all 4 Copper Bulb oxidation stages, Vaults, Ominous Vaults, Trial Spawners, Crafters, and glowing projectiles, plus realistic underwater flame quenching for torches and campfires.

### 2. [Aetheria LabPBR 32x (v2.2.1)](https://modrinth.com/resourcepack/aetheria-labpbr-32x)
*Complete 32x32 LabPBR 1.3 resource pack (1,620 asset sets / 4,860 RGBA PNGs).*
- **100% Vanilla 1.21.1 Coverage**: Every block (1,015) and item (605) includes pixel-aligned tangent-space normals, Material AO, and POM heightmaps (`_n.png`), plus perceptual smoothness, dielectric/metal `F0` reflectance (`230..237`), porosity/SSS, and calibrated emission (`_s.png`).
- **54 Anti-Tiling Blockstates**: Weighted 4-way random rotations on natural terrain and stonework to eliminate grid repetition.

### 3. [Luminary Shaders (v2.2.1)](https://modrinth.com/shader/luminary-shaders-pbr)
*High-efficiency Iris GLSL deferred shader pipeline.*
- **Competitive GPU Budget**: Tuned for real survival gameplay at `<= 1.2 ms` (*Potato*), `<= 3.8 ms` (*Balanced* default), and `<= 6.5 ms` (*Cinematic*).
- **Physical Rendering Stack**: Multi-Scatter GGX energy compensation, world-space synchronized waving foliage shadows, Beer-Lambert water absorption with solar caustics, 8-tap Cavity AO, Screen-Space Reflections (SSR), and Khronos PBR Neutral / AgX tone mapping with TAA.

---

## Useful Links & Documentation

- **Interactive Web Showcase & Visual QA Contact Sheets**: [https://t0mm4s0m4tte.github.io/minecraft-studio/](https://t0mm4s0m4tte.github.io/minecraft-studio/)
- **GitHub Repository & Release v2.2.1 (MIT)**: [https://github.com/t0mm4s0m4tte/minecraft-studio/releases/tag/v2.2.1](https://github.com/t0mm4s0m4tte/minecraft-studio/releases/tag/v2.2.1)
- **Issue Tracker**: [https://github.com/t0mm4s0m4tte/minecraft-studio/issues](https://github.com/t0mm4s0m4tte/minecraft-studio/issues)

---

# Minecraft Studio — Synergic Triptych (Italiano)

Bundle ufficiale 1-click per **Modrinth App** e **Prism Launcher** che riunisce i tre componenti open-source (MIT) dell'ecosistema grafico **Minecraft Studio v2.2.1 LTS** per **Minecraft 1.21.1**:

1. **[Ambient Luminescence v2.2.1](https://modrinth.com/mod/ambient-luminescence)**: Motore di illuminazione dinamica a zero allocazioni (`0 B/frame`) basato su Look-Up Table euclidea 3D, con spegnimento fisico delle fiamme sott'acqua e pieno supporto ai blocchi *Trial Chambers* 1.21.1.
2. **[Aetheria LabPBR 32x v2.2.1](https://modrinth.com/resourcepack/aetheria-labpbr-32x)**: Resource pack completo LabPBR 1.3 (1.620 asset set / 4.860 file PNG RGBA) con mappe normali `_n`, altezza POM, riflettanza metallica `_s`, Subsurface Scattering e 54 blockstate anti-tiling.
3. **[Luminary Shaders v2.2.1](https://modrinth.com/shader/luminary-shaders-pbr)**: Pipeline shader deferred per Iris/Sodium (`<= 3.8 ms` sul profilo *Balanced*) con Multi-Scatter GGX, acqua fisica Beer-Lambert, caustiche solari, riflessi SSR e tone mapping AgX.

### Licenza
Rilasciato sotto licenza Open Source **MIT License**.
