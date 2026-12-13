# Metadata Table

| Field | Value |
|---|---|
| **Project Type** | Resource Pack |
| **Title** | Aetheria LabPBR 32x |
| **Slug** | `aetheria-labpbr-32x` |
| **Summary** | Complete LabPBR 1.3 32x resource pack with 100% 1.21.1 coverage, strict normal/height maps, subsurface scattering, and anti-tiling. |
| **Categories** | Realistic, Modern, 32x |
| **Loaders** | Vanilla, Fabric, NeoForge, Iris, OptiFine |
| **Minecraft Versions** | 1.21.1 |
| **License** | MIT |

---

# Aetheria LabPBR 32x — Physically Based Materials (MC 1.21.1)

**Aetheria LabPBR 32x** is a high-fidelity 32x32 resource pack strictly compliant with the **LabPBR 1.3** standard, engineered specifically for physically based rendering (PBR) shader pipelines in **Minecraft 1.21.1**.

Every material in the pack is crafted and automated-CI validated across three distinct optical layers (Base Albedo RGBA, Tangent Normal/AO/Height `_n.png`, and Specular/Smoothness/F0/Porosity/Emission `_s.png`), delivering consistent photometric response under any sun angle or dynamic light source.

---

## Material & Technical Highlights (English)

- **100% Vanilla 1.21.1 Coverage (1,620 Asset Sets / 4,860 RGBA PNGs)**:
  - **1,015 block textures** and **605 item textures** (540 complete PBR triads + full item normal/specular coverage), passing `validate_labpbr.py --strict --all` with 0 errors.
  - **Complete 1.21.1 Trial Chambers Coverage**: All 4 oxidation stages of Copper Bulbs (lit, unlit, powered), Vault, Ominous Vault, Trial Spawner, Crafter, Chiseled & Polished Tuff family, Copper Grates, Mace, Wind Charge, and Breeze Rod.
- **Strict LabPBR 1.3 Channel Encoding**:
  - **`_n.png` (Normal + Occlusion + Height)**:
    - `Red` = Tangent-Space Normal X
    - `Green` = Tangent-Space Normal Y (Z reconstructed in shader)
    - `Blue` = Material Ambient Occlusion (cavity depth)
    - `Alpha` = Parallax Occlusion Mapping (POM) Heightmap (`1..255`, preventing `0` parallax black holes)
  - **`_s.png` (Physical Surface Properties)**:
    - `Red` = Perceptual Smoothness (`1.0 - Roughness`)
    - `Green` = Base Reflectance `F0` (`0..229` dielectrics, `230..237` hardcoded LabPBR metal presets for Iron, Gold, Copper, Chrome, etc.)
    - `Blue` = Porosity (`0..64` for wet darkening) & Subsurface Scattering / SSS (`65..255` for foliage, wax, quartz, and marble)
    - `Alpha` = Emissive Intensity (`0..254`, strictly avoiding `255` sky-fallback reserved byte)
- **54 Anti-Tiling Blockstates**: 4-way weighted rotational variants (`0 deg / 90 deg / 180 deg / 270 deg`) across 54 natural terrain and structural blocks (stone, deepslate, tuff, granite, diorite, andesite, mud, clay, bricks, moss, blackstone, prismarine, terracotta, obsidian), eliminating repetitive grid patterns over large vistas.
- **Albedo PBR Sanitization**: All base textures are calibrated within the physical `30..240 sRGB` luminance window so deferred shaders never clip highlights or crush shadow detail.

---

## The Minecraft Studio Synergic Triptych

Aetheria LabPBR 32x achieves its full visual potential when paired with the other two pillars of the **Minecraft Studio Synergic Triptych**:

1. **[Luminary Shaders](https://modrinth.com/shader/luminary-shaders-pbr)**: The companion Iris deferred shader pack calibrated specifically for Aetheria's POM depth, Multi-Scatter GGX roughness curves, and metallic F0 presets (`<= 3.8 ms` on Balanced profile).
2. **[Ambient Luminescence](https://modrinth.com/mod/ambient-luminescence)**: Zero-allocation dynamic lighting mod (Fabric & NeoForge) that brings real-time specular reflections to caves and handheld torches.
3. **[Minecraft Studio — Synergic Triptych (1-Click Modpack)](https://modrinth.com/modpack/minecraft-studio-triptych)**: Official 1-click bundle for Modrinth App and Prism Launcher.

- **Interactive Showcase & Visual QA Contact Sheets**: [https://t0mm4s0m4tte.github.io/minecraft-studio/](https://t0mm4s0m4tte.github.io/minecraft-studio/)
- **Source Code & CI Validator (MIT)**: [https://github.com/t0mm4s0m4tte/minecraft-studio/releases/tag/v2.2.1](https://github.com/t0mm4s0m4tte/minecraft-studio/releases/tag/v2.2.1)

---

## Installation

1. Download `Aetheria-LabPBR-32x-2.2.1.zip`.
2. Move the `.zip` file into your `.minecraft/resourcepacks/` folder.
3. In Minecraft, open **Options -> Resource Packs**, move **Aetheria LabPBR 32x** to the active right-hand column, and click **Done**.
4. Enable a LabPBR 1.3 compatible shader pack (such as **[Luminary Shaders](https://modrinth.com/shader/luminary-shaders-pbr)** on Iris or OptiFine) to activate 3D normals, POM depth, and metallic reflections.

---

# Aetheria LabPBR 32x — Materiali Fisici LabPBR 1.3 (Italiano)

**Aetheria LabPBR 32x** è un pacchetto di risorse ad alta fedeltà a 32x32 pixel per blocco conforme allo standard **LabPBR 1.3**, progettato per le pipeline shader fisicamente corrette (PBR) di **Minecraft 1.21.1**.

### Caratteristiche Principali
- **Copertura Completa 1.21.1 (1.620 Asset Sets / 4.860 File PNG)**: Include tutti i blocchi e gli oggetti vanilla (1.015 blocchi + 605 oggetti) e l'intero catalogo *Trial Chambers* (Copper Bulb in tutti i 4 stadi di ossidazione, Vault, Ominous Vault, Trial Spawner, Crafter, famiglia Tuff, Mace, Wind Charge).
- **Codifica Rigorosa LabPBR 1.3**:
  - `_n.png`: Normali tangent-space (R/G), Occlusione Ambientale del materiale (B) e Heightmap per Parallax Occlusion Mapping (A).
  - `_s.png`: Perceptual Smoothness (R), Riflettanza di base `F0` dielettrici/metalli (G), Porosità e Subsurface Scattering (B), Emissione calibrata `1..254` (A).
- **54 Blockstates Anti-Tiling**: Rotazioni pesate casuali su 54 blocchi naturali e architettonici per eliminare la ripetizione visiva su ampie superfici.

### Licenza
Rilasciato sotto licenza Open Source **MIT License**.
