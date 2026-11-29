---
name: object-gen-v2
description: >
  Batch-produce authentic 16px-grid 3/4 top-down RPG objects, furniture, props,
  vehicles, and buildings in strict pure 1-pass batches using Gemini 4 Carbon
  (thought_level: medium). Includes mechanical palette/alpha validation, 4x QA
  contact-sheet generation, and oprn-store-pack/1 export for OpenRPGMaker.
---

# object-gen-v2 — Carbon Medium 1-Pass Object Production Skill

> **Model Warning (CRITICAL):** This workflow is tuned specifically for **`gemini-4-carbon` with `thought_level: "medium"`**. Running it on weaker models or low reasoning frequently regresses into flat `fillRect` rectangles with harsh black outlines.

## Core Principles

1. **Strict 3/4 Top-Down Perspective**
   - Top plane is clearly visible (typically 25–45% of object height), front vertical face shows depth and material detail, and top-left daylight casts soft bottom-right shadows.
   - Never draw flat side elevations or isometric diamond bases.
2. **Material-Colored Soft Contours (Zero Pure-Black Boxes)**
   - Outline every material with the darkest shade of *its own* ramp (`wood[0]`, `steel[0]`, `navy[0]`, `concrete[0]`, `kuro[0]`), never a uniform `#000000` rectangular border.
3. **Strict Palette Lock & Binary Alpha**
   - Every opaque pixel MUST match an exact RGB value from the target locked palette (`palettes/fable-city.json` by default) → **`palette_violations == 0`**.
   - Alpha MUST be strictly `0` or `255` → **`alpha_violations == 0`** (no semi-transparent anti-aliasing halos).
4. **Pure 1-Pass Batch Throughput**
   - Group targets into cohesive thematic packs of **5–6 sprites per Carbon Medium worker** (e.g., 8 workers × 5 sprites = 40 sprites in ~12–15 minutes).
   - Workers read 2–3 gold-standard reference PNGs (`references/`) + any old sprites to replace **before** writing code, then write **one** clean Python(Pillow) generator script for all 5–6 sprites, validate `palette_violations == 0` & `alpha_violations == 0` programmatically, save `1×` and `4×` (NEAREST) PNGs, and **stop immediately** (no per-sprite multi-pass image inspection loop).
   - The coordinator then runs `object-gen-v2 verify` + `object-gen-v2 sheet` to visually inspect all 40 sprites at once on 4× contact sheets and selectively rerolls only sprites with genuine visual flaws.

## Worker Brief Template

Give each Carbon Medium (`thought_level: medium`) worker:
1. **Strict 1-Pass Directive:** One Python script, zero post-output `read_file` or v2 polish, zero repository edits outside the designated scratch directory.
2. **References:** 2–3 relevant anchors from `references/` (matching category: outdoor, indoor, vehicle, building) + locked palette path (`palettes/fable-city.json`).
3. **Per-Sprite Micro-Spec (5–6 items):**
   - `id`, exact pixel dimensions (`16×16`, `32×16`, `16×32`, `32×32`, `48×32`, `32×64`, etc. — always multiples of 16).
   - Specific architectural/material details (top plane, props on top, front face texture, legs/plinth, contact shadow) so the sprite reads unmistakably at 1×.

## Terrain & Indoor Floor Low-Contrast Rules (CRITICAL — Beodeul Standard)

When using `object-gen-v2` to produce **outdoor terrains, 47-blob autotiles, or indoor floors** (`"place": "ground"` in `spec.json`):

1. **NEVER use full-span object ramps (`steel[1..6]`, `wood[0..5]`, `ibushi[1..7]`) on floors or roads!**
   - Object ramps jump `10–14 ΔL` per step (`55–80 ΔL` total), creating harsh black-and-white mortar grids and scanline moiré that overpower furniture, buildings, and characters.
2. **Enforce Strict Low-Contrast Caps (`--max-oklab-dl 20.0 --max-adj-dl 3.2`)**:
   - Use dedicated fine-step ground ramps or close cross-ramp neighbors (`2.5–4.5 ΔL` per step, total `oklab_dl_span <= 18–20`, adjacent pixel energy `adj_oklab_dl <= 3.2`):
     - **Stone plazas, castle flagstones, curbed roads:** `lane` (`#6f6a7c` `L=53.5` → `#a09ba1` `L=69.6`, total `16.1 ΔL`).
     - **Dungeon slate, dark stone, asphalt:** `tarmac` (`#3a3848` `L=34.9` → `#615f6e` `L=49.3`, total `14.4 ΔL`).
     - **Dirt trails, tamped earth, greenhouse loam:** `earth` (`#7e5c44` `L=50.4` → `#a98866` `L=64.9`, total `14.5 ΔL`).
     - **Meadow grass & turf:** `lawn[2..4]` + `moss[3]` (`#3d7b39`, `#4b8c3c`, `#768644`, `#5c9c3d` — `10.3 ΔL` span, clustered in `2–4px` Beodeul `737`-style runs so `adj_oklab_dl ~ 1.4`; **never** use 1px hash pepper noise or giant smooth sine/camo splotches).
     - **Snowfields & marble:** adjacent `coolwhite`/`white` upper steps (`#c4cad6` `83.8` .. `#eef2f2` `95.8`, `<= 12.0 ΔL`).
     - **Oak planks & walnut parquet:** interleaved `darkwood` + `wood` neighbors (`#462a28` `31.9`, `#4a2e2c` `33.5`, `#5c3a30` `38.6`, `#633f2e` `40.5`, `#744e3c` `46.1`, `#7e5536` `48.7` — `16.8 ΔL`).
3. **Preserve Crisp Beodeul Architectural Shapes (Zero Camo Blobs)**:
   - Draw `64×64` (`4×4` toroidal-seamless) stone/plank courses at Beodeul human scale (`8px` course/board height = 2 courses per 16px tile), staggered vertical joints, partial top-edge highlight (`~6%` of pixels, never a 4-sided bright box), and 1px mortar only `1 step (3–4 ΔL)` darker than the slab body.
   - For 47-blob autotiles on `lowerTiles`, fill outer pixels beyond the 3D stone curb / wavy snowbank / scalloped shoreline (`Depression`) with the **exact 16×16-periodic base ground weave** so edge tiles merge seamlessly with zero rectangular halo (`av=0`, `opaque=256`).
   - In `spec.json`, set `"place": "ground"` on all terrains/floors (and `"passage": "blocked"` on water terrains like lakes/canals) so `pack` places them on `lower` while preserving water collision.

## Verification & Packing Commands

```bash
# Validate every 1x object PNG against locked palette & binary alpha
object-gen-v2 verify <pieces_dir> --palette palettes/fable-city.json --no-pure-black

# Validate terrains & indoor floors (enforce low-contrast caps!)
object-gen-v2 verify <terrain_pieces_dir> --palette palettes/fable-city.json --no-pure-black --max-oklab-dl 20.0 --max-adj-dl 3.2

# Generate 4x contact sheets (20 sprites per sheet) + optional Before/After HTML
object-gen-v2 sheet <pieces_dir> --out <qa_dir> [--html] [--before-dir <old_x1_dir>]

# Pack approved pieces into an OpenRPGMaker oprn-store-pack/1 folder
object-gen-v2 pack <spec.json> --out <pack_dir>
```

## Notes on OpenRPGMaker 3/4 Gate & Store Policy

- Local packs produced by `object-gen-v2 pack` import into OpenRPGMaker Workshop with `local:object-gen` provenance.
- Publishing to the public Asset Store still requires passing OpenRPGMaker's `object-gate` policy; bundle baking inside OpenRPGMaker uses `owner-waive` where explicitly approved by the project owner.
