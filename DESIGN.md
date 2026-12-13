---
name: Minecraft Studio — Synergic Triptych
description: One lighting rig for Minecraft Java 1.21.1, three calibrated parts, one cue stack, one stated frame budget.
colors:
  stage-black: "#161c1a"
  stage-surface: "#1f2725"
  bone: "#e3e2da"
  bone-muted: "#8e948d"
  sage: "#9fc7b8"
  sage-ink: "#161c1a"
  bone-ground: "#e3e2da"
  bone-ground-surface: "#d3d2cb"
  bone-ground-muted: "#555a55"
typography:
  display:
    fontFamily: "Sora, system-ui, sans-serif"
    fontSize: "clamp(38px, 3.24vw + 25.4px, 72px)"
    fontWeight: 400
    letterSpacing: "-0.035em"
  headline:
    fontFamily: "Sora, system-ui, sans-serif"
    fontSize: "clamp(30px, 1.72vw + 23.3px, 48px)"
    fontWeight: 400
    letterSpacing: "-0.035em"
  title:
    fontFamily: "Figtree, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 500
    lineHeight: 1.3
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Figtree, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
  data:
    fontFamily: "Martian Mono, ui-monospace, Menlo, Consolas, monospace"
    fontSize: "14px"
    fontWeight: 500
    fontFeature: "tnum"
rounded:
  sm: "8px"
  md: "12px"
  lg: "20px"
  pill: "999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "48px"
  xxl: "96px"
components:
  button-primary:
    backgroundColor: "{colors.sage}"
    textColor: "{colors.sage-ink}"
    rounded: "{rounded.pill}"
    height: "44px"
    padding: "0 24px"
  button-secondary:
    backgroundColor: "{colors.stage-black}"
    textColor: "{colors.bone}"
    rounded: "{rounded.pill}"
    height: "44px"
    padding: "0 24px"
  cue:
    backgroundColor: "{colors.stage-black}"
    textColor: "{colors.bone}"
    rounded: "{rounded.sm}"
    height: "44px"
  cue-pressed:
    backgroundColor: "{colors.sage}"
    textColor: "{colors.sage-ink}"
  card:
    backgroundColor: "{colors.stage-surface}"
    textColor: "{colors.bone}"
    rounded: "{rounded.lg}"
    padding: "24px"
  nav:
    backgroundColor: "{colors.stage-black}"
    textColor: "{colors.bone}"
    height: "72px"
---

# Design System: Minecraft Studio — Synergic Triptych

## Overview

**Creative North Star: "The Lighting Plot"**

The page reads like a theatrical lighting plot: the game is the stage, the three parts (pack, shader, mod) are fixtures on one rig, and a single 1px sage cable links them to one cue stack. Ground is stage-black green, ink is bone, and sage is the only accent. Real 32x textures appear as whole numbered units at pixel scale; every number (ms, counts, keys) is set in mono.

Density is calm and one-section-per-screen. Proof is shown, not described: a live WebGL relight on #profiles with the frame budget beside it, pinned chapters on #textures. The build refuses the shader-pack default of screenshot plus feature-card grid; open part cards (no panel) sit on the cable instead.

**Key Characteristics:**
- Dark green-black ground, bone text, one sage accent used for action, cable, meter and pressed cues.
- Pill buttons (999px) against soft 8/12/20px panels.
- Mono for all data, tabular numerals.
- Fixed header 72px; full-bleed hero render under it.
- Hairline rules (ink at 11%) instead of shadows.

## Colors

A near-monochrome green-black and bone pair with one desaturated sage.

### Primary
- **Sage Cue** (#9fc7b8): buttons, links, focus, the cable and its arrowheads, the meter fill, pressed cues, hover on part titles.

### Neutral
- **Stage Black** (#161c1a): page ground.
- **Stage Surface** (#1f2725): cards, panels, meter track, relight frame.
- **Bone** (#e3e2da): body and headline ink.
- **Bone Muted** (#8e948d): captions, mono tags, secondary text.
- **Bone Ground** (#e3e2da) with surface (#d3d2cb) and muted (#555a55): the inverted band, with stage-black as its ink and action.

### Named Rules
**The One Cable Rule.** Sage is the only accent; the one 1px cable run is the only connective device. Never add a second hue or a second linking motif.
**The Hairline Rule.** Edges are ink at 11% (20% for controls), never a heavy border or a colored stroke.

## Typography

**Display Font:** Sora (self-hosted woff2, system-ui fallback)
**Body Font:** Figtree (self-hosted, system-ui fallback)
**Label/Mono Font:** Martian Mono (self-hosted, ui-monospace fallback)

**Character:** Sora is geometric and tightly tracked at weight 400; Figtree stays plain; Martian Mono makes numbers read as instrument readouts.

### Hierarchy
- **Display** (400, clamp 38 to 72px, tracking -0.035em): h1 in the hero box.
- **Headline** (400, clamp 30 to 48px): section h2.
- **Title** (500, 20px, 1.3): card titles in Figtree.
- **Body** (400, 16px; lead 18/20px): running text; 16px floor.
- **Data** (500, 12 to 14px mono, tabular): tags on the cable, specs, kbd hints; stat values at clamp 28 to 38px weight 400.

### Named Rules
**The Mono-For-Data Rule.** Milliseconds, counts, versions and key hints are set in Martian Mono with tabular numerals; prose never is.

## Layout

One `.wrap` for header, sections and footer: 1280px max, 80px gutters (48 tablet, 24 phone), 24px column gap. One section per screen: padded 120px above and 72px below, 96/48 on a phone. Three-up part row on a 12-column span-4 grid; the cable is hidden below 1024px. Spacing is a 4/8 scale (4, 8, 12, 16, 24, 32, 48, 64, 96, 128). Heading-to-content gap is 48px (32 phone). Lists that read across use ruled `.rows` (name left, mono value right).

## Elevation & Depth

Flat by default; depth comes from the tonal step between stage-black and stage-surface plus hairline rules. The only shadow in the system is the small pause disc (`0 1px 2px rgb(0 0 0 / .12), 0 4px 12px -4px rgb(0 0 0 / .28)`), a functional control. Open cards rise 2px on hover with no panel.

### Named Rules
**The Flat-At-Rest Rule.** No surface carries a shadow at rest; lift is a 2px translate on hover only.

## Shapes

Soft panels (8/12/20px radius) with pill buttons (999px). Texture plates keep square pixels (`image-rendering: pixelated`) inside a 12px frame. The meter is an 8px bar with 4px radius. Logos sit in 128px 12px-radius tiles.

## Components

### Buttons
- **Shape:** pill (999px), 44px tall, 24px side padding, Figtree 500 16px.
- **Primary:** sage fill, stage-black text; hover mixes 14% ink into the fill.
- **Secondary:** stage-black fill, bone text, 20% ink border.
- **Hover / Focus:** 180ms color transition on `cubic-bezier(.2,.8,.2,1)`; hero CTA pair is "Download the modpack" and "See the three parts".

### Cue buttons
- **Shape:** 8px radius, 44px tall, 1px strong hairline, label plus a mono `kbd` hint.
- **State:** hover borders sage; pressed fills sage with stage-black text; active scales to .97.

### Cards / Containers
- **Corner Style:** 20px; surface fill, hairline border, 24px padding.
- **Open card:** no panel, no border; links that sit on the cable and rise 2px on hover.

### Navigation
- Fixed 72px bar (56 phone) in the page ground, hairline bottom border, mega-menu items, logo in Sora 500 22px, pill CTA at right.

### Meter and budget
- Mono stat value with a muted unit, over an 8px sage bar scaled by load (350ms ease); the ms figure is always shown with the cue.

### Lighting Plot cable
- A 1px sage rule from the pack logo to the mod logo behind the shader, with 8px triangular heads and 12px mono tags ("maps", "light"); desktop only.

## Do's and Don'ts

### Do:
- **Do** state the ms budget next to any beauty claim, in mono.
- **Do** show real 32x textures whole, numbered, with `image-rendering: pixelated`.
- **Do** keep sage to action, cable, meter and pressed state.
- **Do** keep every section to one or two screens with the 120/72 padding.

### Don't:
- **Don't** use a screenshot-plus-feature-card grid for the parts.
- **Don't** set data in the body or display face.
- **Don't** add shadows to resting surfaces.
- **Don't** invent testimonials, download counts or measured benchmarks.
