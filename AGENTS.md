# AGENTS.md — minecraft-studio

## Constraints & Off-limits
- **Stack**: Minecraft 1.21.1, Java 21 (Temurin), Fabric + NeoForge (Architectury Loom), pipeline **Iris + Sodium** (no OptiFine), shader `#version 330 compatibility`, LabPBR 1.3.
- **Budget GPU**: `<= 3.8 ms` sul profilo `Balanced`; zero allocazioni per frame in `mods/ambient-luminescence`.
- **GitHub Pages (`docs/`)**: zero segreti, `.env*`, profili browser o cartelle tool (`.taste-skill/`, `.impeccable/`, `.enola/`, `.agents/`, `.claude/`).
- **Privacy & CSP**: zero cookie/analytics/Google Fonts (Epilogue e JetBrains Mono self-hosted); CSP `default-src 'self'` → niente `<script>`/`<style>` inline né attributi `style=` (CSS/JS solo esterni, niente hash SHA-256).
- **`.gitignore`**: ignora `*.jpg` tranne `docs/share.jpg` e `docs/img/*.jpg`.
- **SSoT tecnico**: `docs/TECHNICAL_CONTRACT.md`.

## Comandi Operativi
- Valida LabPBR (strict): `python packs/aetheria-labpbr-32x/scripts/validate_labpbr.py --strict --all`
- Compila mod: `cd mods/ambient-luminescence && .\gradlew.bat build`
- Test packager: `python -m unittest discover -s tests -v`
- Release: `python scripts/package_release.py --skip-gradle` (output in `dist/`)

## Pre-Deploy
- Esegui `C:\Vaults\Ufficio\02 - Conoscenza\Checklist Pre-Deploy (Sicurezza + Performance).md`.
- Verifica `git status --short --ignored docs` e console browser senza errori CSP su `index.html` e `privacy.html`.

