# Metadata Table

| Field | Value |
|---|---|
| **Project Type** | Mod |
| **Title** | Ambient Luminescence |
| **Slug** | `ambient-luminescence` |
| **Summary** | Zero-allocation Euclidean dynamic lights with underwater flame rules and async hot-reload config for Fabric & NeoForge 1.21.1. |
| **Categories** | Optimization, Technology, Utility |
| **Loaders** | Fabric, NeoForge |
| **Minecraft Versions** | 1.21.1 |
| **License** | MIT |

---

# Ambient Luminescence — Zero-Allocation Dynamic Lights Engine (MC 1.21.1)

**Ambient Luminescence** is a high-efficiency, zero-allocation client-side dynamic lighting engine for **Minecraft 1.21.1**, engineered natively for **Fabric** and **NeoForge**.

Built from the ground up to eliminate garbage collection stutters and frame-time spikes common in traditional dynamic light mods, Ambient Luminescence precomputes a 4,096-entry 3D Euclidean distance Look-Up Table (LUT) at startup and evaluates photometric falloff with `0 B/frame` heap allocations inside the render loop.

---

## Key Architectural Features (English)

- **Zero-Allocation 3D Euclidean LUT (`0 B/frame`)**: Built on FastUtil primitive double-buffered spatial maps (`Long2IntMaps.fastIterable`) and a precomputed `double[][][] DIST_LEN` lookup table. Zero `BlockPos` or `Vec3d` heap instantiations during Sodium/Vanilla chunk light rebuilds.
- **Native Multi-Loader Architecture (Fabric & NeoForge)**: Shared common photometric core compiled with Java 21 for **Fabric Loader `>= 0.16.5`** and **NeoForge `>= 21.1.65`**.
- **Full Minecraft 1.21.1 & Trial Chambers Registry**:
  - **Copper Bulbs** across all 4 oxidation stages (`Unaffected`, `Exposed`, `Weathered`, `Oxidized`) with accurate lit/unlit photometrics.
  - **Vault & Ominous Vault**, **Trial Spawner**, and **Crafter** states.
  - **BlockItemStateProperties Precision**: Accurately distinguishes charged vs. discharged `respawn_anchor` (`charges=0`), wet vs. dry `sea_pickle` (`waterlogged=false`), and all 16 candle colors.
  - **Entities & Projectiles**: Dynamic illumination for `Allay`, `Blaze`, `MagmaCube`, `EndCrystal`, `SpectralArrow`, `DragonFireball`, `WitherSkull`, `FireworkRocketEntity`, burning entities, dropped items, and glowing armor/helmets.
- **Physical Underwater Flame Rules**: Differentiates between submerged dropped items/projectiles (`entity.isInWater()`) and fully submerged players/mobs (`living.isUnderWater()`), automatically quenching open-flame items (torches, campfires, candles, lanterns) underwater while preserving aquatic/magic sources (Soul Fire, Sea Pickles, Conduit, Amethyst, End Rod).
- **Async Hot-Reload & World-Unload Flush**: Non-blocking JSON config (`config/ambient_luminescence.json`) polled asynchronously every 100 client ticks with instant section flush on toggle or world leave to prevent ghost lights.

---

## The Minecraft Studio Synergic Triptych

Ambient Luminescence is the dynamic lighting pillar of the **Minecraft Studio Synergic Triptych**, engineered to interoperate seamlessly with:

1. **[Aetheria LabPBR 32x](https://modrinth.com/resourcepack/aetheria-labpbr-32x)**: Complete 32x32 LabPBR 1.3 resource pack with 1,620 asset sets (4,860 RGBA PNGs), pixel-aligned tangent normals, POM heightmaps, and emissive masks.
2. **[Luminary Shaders](https://modrinth.com/shader/luminary-shaders-pbr)**: High-performance Iris deferred shader pipeline (`<= 3.8 ms` on Balanced profile) with Multi-Scatter GGX, Beer-Lambert water caustics, and 8-tap Cavity AO.
3. **[Minecraft Studio — Synergic Triptych (1-Click Modpack)](https://modrinth.com/modpack/minecraft-studio-triptych)**: Official bundle for Modrinth App and Prism Launcher.

- **Interactive Showcase & Visual QA Sheets**: [https://t0mm4s0m4tte.github.io/minecraft-studio/](https://t0mm4s0m4tte.github.io/minecraft-studio/)
- **Source Code & Release Notes (MIT)**: [https://github.com/t0mm4s0m4tte/minecraft-studio/releases/tag/v2.2.1](https://github.com/t0mm4s0m4tte/minecraft-studio/releases/tag/v2.2.1)

---

## Installation & Requirements

1. Install **Minecraft 1.21.1** with **Fabric Loader** (`>= 0.16.5` + Fabric API) or **NeoForge** (`>= 21.1.65`).
2. Download the JAR matching your loader:
   - `ambient_luminescence-fabric-2.2.1.jar`
   - `ambient_luminescence-neoforge-2.2.1.jar`
3. Place the JAR into your `.minecraft/mods/` folder.
4. *(Recommended)* Pair with **Sodium** + **Iris Shaders** + **Luminary Shaders** + **Aetheria LabPBR 32x** for full real-time LabPBR specular and normal responsiveness.

---

# Ambient Luminescence — Motore di Luci Dinamiche (Italiano)

**Ambient Luminescence** è il motore di illuminazione dinamica client-side ad altissima efficienza e zero allocazioni per frame (`0 B/frame`) per **Minecraft 1.21.1**, sviluppato nativamente per **Fabric** e **NeoForge**.

### Caratteristiche Principali
- **Zero-Allocation Euclidean Distance LUT**: Precalcola una tabella tridimensionale di 4.096 voci all'avvio ed utilizza mappe primitive FastUtil a doppio buffer, eliminando qualsiasi allocazione su heap (`Vec3d` o `BlockPos`) durante il rendering dei chunk.
- **Copertura Completa Minecraft 1.21.1 & Trial Chambers**: Supporto nativo per tutti i 4 stadi di ossidazione dei *Copper Bulb*, *Vault*, *Ominous Vault*, *Trial Spawner*, *Crafter*, stati precisi per *Respawn Anchor* e *Sea Pickle*, oltre a proiettili ed entità luminose.
- **Regole Fisiche di Immersione Subacquea**: Spegnimento automatico delle fiamme libere (torce, lanterne, falò, candele) quando immerse in acqua, mantenendo attive le sorgenti acquatiche e magiche (*Soul Fire*, *Conduit*, *Sea Pickle*, *End Rod*).
- **Configurazione Asincrona Hot-Reload**: Ricarica automatica di `config/ambient_luminescence.json` senza bloccare il thread di gioco e pulizia istantanea delle sezioni luminose al cambio mondo.

### Licenza
Rilasciato sotto licenza Open Source **MIT License**.
