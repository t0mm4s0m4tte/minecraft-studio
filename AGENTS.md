# AGENTS.md: minecraft-studio

## Constraints / Off-limits
- Minecraft 1.21.1, Java 21, Fabric + NeoForge (Architectury Loom). Shader `#version 330 compatibility`, LabPBR 1.3.
- Budget GPU `<= 3.8 ms` sul profilo `Balanced`.
- `docs/` è pubblicata da GitHub Pages: niente segreti, `.env*`, profili browser o stato di tool (`.taste-skill/`, `.impeccable/`, `.enola/`, `.agents/`, `.claude/`).
- Sito: nessun cookie, analytics o richiesta a terzi (vedi `docs/privacy.html`, da aggiornare prima di cambiare questo).
- CSP `default-src 'self'`: niente `<script>`/`<style>` inline né attributi `style=` nell'HTML.

## Architecture & Flussi
- `mods/ambient-luminescence`: luci dinamiche per entità e oggetti in mano, zero allocazioni per frame.
- `packs/aetheria-labpbr-32x`: texture 32x con normali, AO, roughness, metallic, emission. Validazione: `python packs/aetheria-labpbr-32x/scripts/validate_labpbr.py --strict --all`.
- `shaders/luminary-shaders`: shader pack Iris, profili `Potato` / `Balanced` / `Cinematic`.
- Release: `python scripts/package_release.py --skip-gradle` produce gli artefatti in `dist/`. Test: `python -m unittest discover -s tests -v`.
- Sito statico in `docs/`: `index.html` + `privacy.html`, script in `js/`, CSS e font in `assets/`, immagini in `img/`. `js/relight.js` scarica gli atlanti WebGL solo quando `#profiles` entra in viewport.
- Contratto tecnico (SSoT): `docs/TECHNICAL_CONTRACT.md`.

## Decisions (ADR)
- Pipeline Iris + Sodium, non OptiFine.
- Font self-hosted (Epilogue, JetBrains Mono): nessuna richiesta a Google Fonts.
- CSS e JS in file esterni invece di hash SHA-256 in CSP: gli hash si rompono a ogni modifica.
- `.gitignore` ignora `*.jpg` con eccezioni per `docs/share.jpg` e `docs/img/*.jpg`.

## Checklist Pre-Deploy
- Eseguire `C:\Vaults\Ufficio\02 - Conoscenza\Checklist Pre-Deploy (Sicurezza + Performance).md`.
- `git status --short --ignored docs`: nessun file di tool in `docs/`, nessuna immagine del sito ignorata.
- Console del browser senza errori CSP su `index.html` e `privacy.html`.
