# Metadata Table

| Field | Value |
|---|---|
| **Project Type** | Shader |
| **Title** | Luminary Shaders |
| **Slug** | `luminary-shaders-pbr` |
| **Summary** | High-performance Iris deferred shaders with Multi-Scatter GGX, Beer-Lambert caustics, and world-space synchronized foliage shadows. |
| **Categories** | Realistic, Performance, PBR |
| **Loaders** | Iris, Oculus, OptiFine |
| **Minecraft Versions** | 1.21.1 |
| **License** | MIT |

---

# Luminary Shaders — High-Performance LabPBR 1.3 Deferred Shaders (MC 1.21.1)

**Luminary Shaders** is a physically based deferred rendering pipeline for **Iris / Oculus / OptiFine** on **Minecraft 1.21.1**, engineered in GLSL `#version 330 compatibility` with a strict competitive frame-time budget (`<= 3.8 ms` at 1440p on the default *Balanced* profile).

Designed to deliver cinematic, energy-conserving physically based lighting without sacrificing survival gameplay fluidity, Luminary Shaders combines full **LabPBR 1.3** decoding, Multi-Scatter GGX reflectance, world-space synchronized foliage shadows, and Beer-Lambert water optics.

---

## Technical Rendering Features (English)

- **Multi-Scatter GGX & Native LabPBR 1.3 Pipeline**:
  - Strictly linearizes albedo (`sRGB -> Linear`) before BRDF evaluation and applies Turquin multi-scatter energy compensation, preventing unnatural darkening on rough metals and dielectrics.
  - Full decoding of `_n.png` (tangent-space X/Y normals with Z reconstruction, material cavity AO, and self-shadowed POM heightmaps) and `_s.png` (perceptual smoothness, dielectric `F0` and hardcoded metal presets `230..237`, porosity/wetness, foliage/wax Subsurface Scattering, and `1..254` emissive luminance).
- **Absolute World-Space Foliage Waving & Shadow Sync**:
  - Wind displacement is anchored to absolute world coordinates (`worldPos.xyz + cameraPosition`) identically across both `gbuffers_terrain.vsh` and `shadow.vsh`, eliminating shadow detachment or flickering on waving leaves and grass.
- **World-Space Beer-Lambert Water & Solar Caustics**:
  - Physical RGB light absorption across water column depth paired with animated underwater caustics projected along the world-space solar vector via `gbufferModelViewInverse`.
- **View-Invariant Hand & Entity IBL**:
  - Cotangent 3D normal mapping and horizon-aligned environment reflections (`dot(R, normalize(upPosition))`) on all held items and entities, completely immune to camera pitch/roll color shifts.
- **8-Tap Screen-Space Cavity AO & Energy-Preserving SSR**:
  - Balanced 8-tap screen-space cavity ambient occlusion, binary-refined Screen-Space Reflections with roughness jitter, 5-tap Tent Bloom, Rayleigh-Mie atmospheric godrays, and Khronos PBR Neutral / AgX tone mapping with TAA.

---

## Integrated Performance Profiles

| Profile | Shadow Map | LabPBR 1.3 & POM | Reflections (SSR) & AO | Volumetric Light | Target GPU Budget (1440p) |
|---|---|---|---|---|---|
| **Potato (`0`)** | Off | Base Albedo + Fast Emissive | Sky IBL Fallback | Fast Fog | `<= 1.2 ms` |
| **Balanced (`1` - Default)** | 2048x Soft Filtered | Full GGX + 10-Step POM | 12-Step SSR + 4-Tap AO | 8-Step Dithered Godrays | `<= 3.8 ms` |
| **Cinematic (`2`)** | 4096x PCSS Soft Shadows | Full GGX + 16-Step Self-Shadowed POM | 24-Step Binary SSR + 8-Tap Cavity AO | 16-Step Godrays + Water Caustics + DoF | `<= 6.5 ms` |

---

## The Minecraft Studio Synergic Triptych

Luminary Shaders reaches peak visual fidelity when paired with the other two pillars of the **Minecraft Studio Synergic Triptych**:

1. **[Aetheria LabPBR 32x](https://modrinth.com/resourcepack/aetheria-labpbr-32x)**: 1,620 handcrafted 32x32 LabPBR 1.3 texture sets calibrated specifically for Luminary's GGX and POM curves.
2. **[Ambient Luminescence](https://modrinth.com/mod/ambient-luminescence)**: Zero-allocation dynamic lighting mod (Fabric & NeoForge) that injects smooth real-time torch and entity lights into the pipeline.
3. **[Minecraft Studio — Synergic Triptych (1-Click Modpack)](https://modrinth.com/modpack/minecraft-studio-triptych)**: Official 1-click bundle for Modrinth App and Prism Launcher.

- **Interactive Showcase & GPU Benchmarks**: [https://t0mm4s0m4tte.github.io/minecraft-studio/](https://t0mm4s0m4tte.github.io/minecraft-studio/)
- **Source Code & Release Notes (MIT)**: [https://github.com/t0mm4s0m4tte/minecraft-studio/releases/tag/v2.2.1](https://github.com/t0mm4s0m4tte/minecraft-studio/releases/tag/v2.2.1)

---

## Installation

1. Install **Minecraft 1.21.1** with **Fabric** (or **NeoForge**) and **Sodium + Iris Shaders** (or OptiFine).
2. Download `Luminary-Shaders-2.2.1.zip`.
3. Place the `.zip` file into your `.minecraft/shaderpacks/` folder.
4. In-game, navigate to **Options -> Video Settings -> Shader Packs**, select **Luminary Shaders**, and click **Apply**.
5. Adjust the quality profile (*Potato*, *Balanced*, or *Cinematic*) anytime via the Shader Options menu.

---

# Luminary Shaders — Shader Deferred LabPBR 1.3 (Italiano)

**Luminary Shaders** è una pipeline di rendering deferred per **Iris / Oculus / OptiFine** in **Minecraft 1.21.1**, progettata per offrire illuminazione fisicamente corretta e pieno supporto **LabPBR 1.3** mantenendo un frame time estremamente ridotto (`<= 3.8 ms` sul profilo *Balanced*).

### Funzionalità Principali
- **Multi-Scatter GGX & LabPBR 1.3 Nativo**: Conservazione dell'energia ottica sui metalli ruvidi, normal mapping 3D anche su mano ed entità in prima persona, Parallax Occlusion Mapping (POM) e Subsurface Scattering (SSS).
- **Ombre e Vegetazione Sincronizzate in World-Space**: Zero sfarfallio o distacco tra la geometria delle foglie mosse dal vento e la mappa delle ombre.
- **Acqua Beer-Lambert & Caustiche Solari**: Assorbimento fisico della luce in profondità, riflessi Screen-Space (SSR) e caustiche subacquee allineate al vettore solare.
- **3 Profili Qualitativi Integrati**: *Potato* (`<= 1.2 ms`), *Balanced* (`<= 3.8 ms`), *Cinematic* (`<= 6.5 ms`).

### Licenza
Rilasciato sotto licenza Open Source **MIT License**.
