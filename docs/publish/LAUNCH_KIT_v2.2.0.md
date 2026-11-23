# Kit Ufficiale di Lancio & Comunicazione — Minecraft Studio v2.2.0 LTS

Questo documento raccoglie tutti i testi definitivi pronti al copia-incolla per il lancio pubblico del trittico **Minecraft Studio v2.2.0 LTS** dopo l'approvazione dei moderatori su **Modrinth** e **CurseForge**.

---

## 0. Tabella di Controllo Link & Stato Piattaforme

Prima di pubblicare ciascuna ondata, verifica che gli URL corrispondenti rispondano con `HTTP 200` (non più in stato *Under Review*):

| Componente | Modrinth URL | CurseForge URL (Project ID) |
|---|---|---|
| **Bundle Modpack 1-Click** | https://modrinth.com/modpack/minecraft-studio-triptych | https://www.curseforge.com/minecraft/modpacks/minecraft-studio-synergic-triptych (`1825120`) |
| **Aetheria LabPBR 32x** | https://modrinth.com/resourcepack/aetheria-labpbr-32x | https://www.curseforge.com/minecraft/texture-packs/aetheria-labpbr-32x (`1825113`) |
| **Luminary Shaders** | https://modrinth.com/shader/luminary-shaders-pbr | https://www.curseforge.com/minecraft/shaders/luminary-shaders (`1825117`) |
| **Ambient Luminescence** | https://modrinth.com/mod/ambient-luminescence | https://www.curseforge.com/minecraft/mc-mods/ambient-luminescence (`1825105`) |
| **Vetrina Interattiva Live** | https://t0mm4s0m4tte.github.io/minecraft-studio/ | — |
| **GitHub Release v2.2.0** | https://github.com/t0mm4s0m4tte/minecraft-studio/releases/tag/v2.2.0 | — |

---

## 1. ONDATA 1 — Discord Tecnici (Appena Modrinth Approva)

### 1A. Discord `shaderLABS` — Canale `#shader-showcase` / `#pack-showcase`

```markdown
**Minecraft Studio v2.2.0 LTS — Open-Source Synergic LabPBR 1.3 Triptych (MC 1.21.1)**

Hi everyone! We just released **v2.2.0 LTS** of **Minecraft Studio**, an open-source (MIT) three-part rendering suite built specifically around the **LabPBR 1.3** standard for Minecraft **1.21.1** (Iris 1.8+ & Sodium 0.6+).

Instead of treating textures, shaders, and dynamic lighting as separate layers with mismatched material calibration, we engineered and validated them under a single Technical Architecture Contract:

- **Luminary Shaders (Iris Deferred GLSL 330)**:
  - Strict `sRGB -> Linear` (`pow(rgb, 2.2)`) conversion before lighting and BRDF evaluation.
  - Full LabPBR 1.3 decoding (`_n` tangent X/Y + Z reconstruction, Material AO in Blue, POM Heightmap in Alpha; `_s` Smoothness, dielectric `F0 = (G/255)^2` & hardcoded metal presets `230..237`, porosity/SSS, emission `1..254`).
  - Multi-Scatter GGX energy compensation, world-space Beer-Lambert water with SSR, Rayleigh-Mie atmospheric scattering, and Khronos PBR Neutral / AgX tone mapping + TAA.
  - 3 calibrated GPU frame budgets at 1080p: **Potato** (`<= 1.5 ms`), **Balanced** (`<= 3.8 ms`), **Cinematic** (`<= 7.5 ms`).
- **Aetheria LabPBR 32x Resource Pack**:
  - **1,620** handcrafted 32x textures (**1,015** blocks + **605** items, **540** complete PBR triads Base + `_n` + `_s`), 100% validated via automated CI (`validate_labpbr.py --strict`, 0 errors).
  - Full 1.21.1 **Trial Chambers** material coverage (Copper Bulbs across all 4 oxidation stages and lit/powered states, Vault, Ominous Vault, Crafter, Tuff family, Mace, Wind Charge, Breeze Rod).
- **Ambient Luminescence (Fabric & NeoForge 1.21.1)**:
  - Zero-allocation dynamic lights engine powered by a precomputed 4,096-entry 3D Euclidean LUT (`0 B/frame` heap allocations in the render loop), underwater flame extinction rules, and async JSON hot-reload.

**Links & Downloads:**
- **Interactive Technical Showcase & Visual QA Sheets**: https://t0mm4s0m4tte.github.io/minecraft-studio/
- **1-Click Modpack Bundle (`.mrpack`)**: https://modrinth.com/modpack/minecraft-studio-triptych
- **Luminary Shaders**: https://modrinth.com/shader/luminary-shaders-pbr
- **Aetheria LabPBR 32x**: https://modrinth.com/resourcepack/aetheria-labpbr-32x
- **Ambient Luminescence Mod**: https://modrinth.com/mod/ambient-luminescence
- **Source Code & CI Pipeline (MIT)**: https://github.com/t0mm4s0m4tte/minecraft-studio

Feedback on our LabPBR channel calibration and GGX response curves is very welcome!
```

### 1B. Discord `Iris Shaders` — Canale `#showcase`

```markdown
**Luminary Shaders + Aetheria LabPBR 32x + Ambient Luminescence (v2.2.0 LTS for MC 1.21.1)**

We built a complete open-source visual stack tailored for **Iris 1.8.0+ & Sodium 0.6.0+** on Minecraft **1.21.1**:
1. **Luminary Shaders** — Deferred pipeline calibrated for high-FPS survival gameplay (`<= 3.8 ms` on Balanced profile) with full LabPBR 1.3 specular/normal decoding, world-space water, and AgX tone mapping.
2. **Aetheria LabPBR 32x** — 1,620 textures (540 full `_n`/`_s` PBR triads) including every 1.21.1 Trial Chambers block and item.
3. **Ambient Luminescence** — Zero-allocation Euclidean LUT dynamic lighting mod for Fabric & NeoForge (`0 B/frame` GC pressure) that integrates cleanly with Sodium chunk rebuilds.

- **Try the 1-Click Bundle on Modrinth**: https://modrinth.com/modpack/minecraft-studio-triptych
- **Shaders Standalone**: https://modrinth.com/shader/luminary-shaders-pbr
- **Resource Pack Standalone**: https://modrinth.com/resourcepack/aetheria-labpbr-32x
- **Dynamic Lights Mod**: https://modrinth.com/mod/ambient-luminescence
- **Visual QA & Benchmarks**: https://t0mm4s0m4tte.github.io/minecraft-studio/
```

---

## 2. ONDATA 2 — Reddit Community Drop (Modrinth + CurseForge Live)

### 2A. Reddit `r/feedthebeast` (Taglio Ingegneristico & Modding 1.21.1)

**Title:**
`[1.21.1] I built an open-source (MIT) graphic triptych for Fabric & NeoForge: a 0 B/frame Euclidean LUT Dynamic Lights mod, 1,620 LabPBR 32x textures, and a 3.8ms Iris Deferred shader pack`

**Body:**
```markdown
Over the past months I worked on a recurring issue in modded Minecraft 1.21.1: when you combine a random dynamic lights mod, a resource pack, and a shader pack, you often end up with GC frame stutters in caves, mismatched metal reflectance values, and dark/crushed Trial Chambers.

To solve this systematically, I built **Minecraft Studio v2.2.0 LTS**, an open-source (MIT) three-part ecosystem where all three components share a single Technical Architecture Contract:

### 1. Ambient Luminescence (Fabric 0.16.5+ & NeoForge 21.1.65+)
- **Zero-Allocation Render Loop (`0 B/frame`)**: Precomputes a 4,096-entry 3D Euclidean distance LUT at startup. Zero `BlockPos` or `Vec3d` allocations per frame inside the Sodium `LightDataAccess` hook.
- **1.21.1 Trial Chambers & Underwater Rules**: Native photometrics for Copper Bulbs (all 4 oxidation stages), Vault, Ominous Vault, Crafter, Breeze projectiles, plus automatic flame quenching when submerged in water (while keeping Soul Fire, Sea Pickles, and Amethyst active).
- **Async Hot-Reload**: Lock-free `AtomicReference` config reload.

### 2. Aetheria LabPBR 32x (1,620 PNG Assets)
- **540 Full LabPBR 1.3 Triads** (`1,015` block textures + `605` item textures): Every block has pixel-aligned tangent-space normals, Material AO, POM heightmaps (`_n.png`), smoothness, dielectric/metal F0 (`230..237`), porosity/SSS, and emission (`_s.png`).
- **Automated CI Validation**: Every single PNG is checked by `validate_labpbr.py --strict` for dielectric sRGB bounds (`30-240 sRGB`) and normal vector normalization.

### 3. Luminary Shaders (Iris Deferred Pipeline)
- **Strict GPU Budget**: Built for actual survival/modpack playability, not just static screenshots. Runs in `<= 1.5 ms` (`Potato`), `<= 3.8 ms` (`Balanced`), or `<= 7.5 ms` (`Cinematic`).
- **Physical Pipeline**: `sRGB -> Linear` conversion, Multi-Scatter GGX specular, world-space Beer-Lambert water (no UV atlas seams), Rayleigh-Mie sky, and Khronos PBR Neutral / AgX tone mapping with TAA.

---

### Downloads & Links

- **Interactive Web Showcase & Visual QA Contact Sheets**: https://t0mm4s0m4tte.github.io/minecraft-studio/
- **GitHub Repository & Source (MIT)**: https://github.com/t0mm4s0m4tte/minecraft-studio

**Modrinth:**
- 1-Click Modpack Bundle (`.mrpack`): https://modrinth.com/modpack/minecraft-studio-triptych
- Ambient Luminescence (Fabric/NeoForge): https://modrinth.com/mod/ambient-luminescence
- Aetheria LabPBR 32x: https://modrinth.com/resourcepack/aetheria-labpbr-32x
- Luminary Shaders: https://modrinth.com/shader/luminary-shaders-pbr

**CurseForge:**
- 1-Click Modpack Bundle: https://www.curseforge.com/minecraft/modpacks/minecraft-studio-synergic-triptych
- Ambient Luminescence (Fabric/NeoForge): https://www.curseforge.com/minecraft/mc-mods/ambient-luminescence
- Aetheria LabPBR 32x: https://www.curseforge.com/minecraft/texture-packs/aetheria-labpbr-32x
- Luminary Shaders: https://www.curseforge.com/minecraft/shaders/luminary-shaders

Every component works standalone or together as a 1-click bundle. Let me know how it performs on your rig!
```

### 2B. Reddit `r/Minecraft` / `r/MinecraftShaders` (Taglio Visivo & Trial Chambers)

**Title:**
`We handcrafted 1,620 LabPBR 32x textures and a lightweight 3.8ms deferred shader to make 1.21.1 Trial Chambers copper, vaults, and dynamic lights shine without killing FPS`

**Body:**
```markdown
We just published **v2.2.0 LTS** of our open-source graphic triptych for **Minecraft 1.21.1**:
- **Aetheria LabPBR 32x**: 1,620 32x textures with physical normal maps, roughness, metallic reflectance on Copper Bulbs across all 4 oxidation stages, Vaults, Ominous Vaults, and Crafters.
- **Luminary Shaders**: An Iris deferred shader tuned to keep high frame rates (`<= 3.8 ms` on Balanced profile) while rendering physical copper/gold specular highlights and volumetric fog.
- **Ambient Luminescence**: Smooth handheld dynamic lights for Fabric and NeoForge with underwater torch rules.

- **Visual Breakdown & Full-Res QA Sheets**: https://t0mm4s0m4tte.github.io/minecraft-studio/
- **Modrinth (1-Click Bundle & Standalones)**: https://modrinth.com/modpack/minecraft-studio-triptych
- **CurseForge (1-Click Bundle & Standalones)**: https://www.curseforge.com/minecraft/modpacks/minecraft-studio-synergic-triptych
- **GitHub Source (MIT)**: https://github.com/t0mm4s0m4tte/minecraft-studio
```

---

## 3. ONDATA 3 — Thread X / Twitter & Social Short Copy

```text
1/3 Minecraft Studio v2.2.0 LTS is live for Minecraft 1.21.1.
An open-source (MIT) graphic triptych engineered under one technical contract:
• 1,620 LabPBR 1.3 32x textures
• <= 3.8ms Iris Deferred Shader (Multi-Scatter GGX + AgX)
• 0 B/frame Dynamic Lights Mod (Fabric & NeoForge)

Showcase: https://t0mm4s0m4tte.github.io/minecraft-studio/

2/3 Built for real survival FPS and full 1.21.1 Trial Chambers coverage:
Every Copper Bulb oxidation stage, Vault, Ominous Vault, and Crafter has calibrated F0 reflectance, tangent-space normals, POM heightmaps, and emissive channels.

3/3 Available standalone or as a 1-click bundle on Modrinth, CurseForge, and GitHub Releases:
• Modrinth: https://modrinth.com/modpack/minecraft-studio-triptych
• CurseForge: https://www.curseforge.com/minecraft/modpacks/minecraft-studio-synergic-triptych
• GitHub (MIT): https://github.com/t0mm4s0m4tte/minecraft-studio
```
