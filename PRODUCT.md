# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML/CSS/JS in `docs/`, served by GitHub Pages at https://t0mm4s0m4tte.github.io/minecraft-studio/ (replaces the previous `docs/index.html`). No build step.

## Users

Minecraft Java 1.21.1 players who want the game to look better without losing frame rate. They arrive from Modrinth, CurseForge, Reddit (r/feedthebeast, r/fabricmc, r/MinecraftShaders), X and the Iris Discord, and decide in a minute whether to install. Their job: get a pre-calibrated graphics setup that just works on their PC.

## Product Purpose

Minecraft Studio — Synergic Triptych is three open-source (MIT) components built to one technical contract so they work together with zero setup:

1. **Ambient Luminescence** — client mod (Fabric + NeoForge) for dynamic light from held items, dropped items, mobs and projectiles; zero per-frame allocations.
2. **Aetheria LabPBR 32x** — 32x resource pack with LabPBR 1.3 normal, AO, height, smoothness, F0/metal, porosity/SSS and emission maps for every vanilla 1.21.1 block (1,015) and item (605): 1,620 sets, 4,860 PNGs, 54 anti-tiling blockstates.
3. **Luminary Shaders** — Iris GLSL shader pack with GGX PBR, Beer-Lambert water, POM, SSR, bloom, volumetric godrays and three profiles: Potato (<= 1.2 ms), Balanced (<= 3.8 ms, default), Cinematic (<= 6.5 ms) GPU budget.

Success: a player installs the one-click `.mrpack` modpack (Modrinth App / Prism Launcher) or the individual parts.

## Positioning

Pack, shader and light mod come from one team under one contract (`docs/TECHNICAL_CONTRACT.md`), so the shader reads the pack's LabPBR channels exactly and the mod's light feeds the shader without double counting. Mixed third-party setups need manual calibration and often break speculars or stutter.

## Operating Context

Requires Minecraft Java 1.21.1, Java 21, Fabric Loader >= 0.16.5 + Fabric API (or NeoForge 21.1.65+), Sodium and Iris. Distribution: Modrinth, CurseForge, GitHub Releases (v2.2.0, 2026-11-21).

## Capabilities and Constraints

- Version 2.2.0 LTS, MIT license, open source on GitHub.
- GPU budgets are targets, not measured benchmarks across hardware.
- Not affiliated with Mojang or Microsoft; must not use Minecraft logos or trade dress.

## Brand Commitments

- Names: "Minecraft Studio", "Synergic Triptych", "Ambient Luminescence", "Aetheria LabPBR 32x", "Luminary Shaders".
- Logos: `docs/branding/*_logo_512.png`.
- Creator handle: t0mm4s0m4tte (GitHub Sponsors).

## Evidence on Hand

- Hero render: `docs/branding/minecraft_studio_hero_banner.png`.
- QA sheets: `docs/branding/aetheria_32x_showcase_grid.png`, `labpbr_channel_breakdown.png`, `contact_sheet_3x3.png`, `contact_sheet_lit.png`.
- Real textures with `_n` / `_s` maps: `packs/aetheria-labpbr-32x/assets/minecraft/textures/`.
- No user testimonials, download counts or measured benchmarks: never fabricate them.

## Product Principles

1. Frame rate is a feature: always state the budget next to the beauty.
2. One install, zero calibration.
3. Show the real textures and maps, not mood art.
4. Open and verifiable: link the code and the contract.
