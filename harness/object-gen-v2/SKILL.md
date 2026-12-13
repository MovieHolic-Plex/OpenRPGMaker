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
4. **Context Hard-Cap v3 — Small One-Shot Isolated Batches + 4-Object Isolated VQA (STRICT — `2026-12-13`)**
   - **NEVER overload a single worker with 8–10+ sprites or a 1,500–2,000+ line monolithic script** (empirical 100-object audits showed packing 10 sprites per script degrades late/complex sprites into 2px flat elevations, 0° profiles, or pixel soup). Enforce strict per-worker ceilings:
     - **Standard Props & Furniture (`≤32×48`)**: **max 3–4 sprites per fresh worker** (concise `gen.py`, ~400–600 lines).
     - **Large / Complex Hero Sprites (`≥48×48`)**: **max 1–2 sprites per fresh worker**.
     - **Vehicles (`≥4×2`)**: **2–4 unique chassis per Carbon Medium worker** (color/flip variants derived programmatically from clean parameterized chassis modules, never hand-pasted 50× in one file).
     - **Modular Part Kits (`building-gen`, street stalls/pojangmacha)**: **1 kit (8–16 parts) per worker**.
   - **One-Shot Worker Disposal:** Each worker reads `harness-data/object-gate/view34-pairs.png` (8 real WRONG/RIGHT pairs) + 2–3 relevant gold-standard reference PNGs (`references/`) + the locked palette **before** writing code, writes **one** clean Python(Pillow) generator script, validates `palette_violations == 0` & `alpha_violations == 0` programmatically, saves `1×` and `4×` (NEAREST) PNGs, and **stops immediately** (never reuse a worker session across multiple batches or multi-pass polish loops).
   - **Isolated 4-Object VQA & Fresh Redraw:** Render 2×2 ruler contact sheets (**max 4 sprites per sheet**) and judge each sheet in a fresh isolated VQA context (e.g. `gemini-4-hydrogen`, `medium`) against `view34-pairs.png`. For any FAIL, spawn a brand-new blank-slate worker (**1–2 sprites max**, never reading the broken script) and accept only after Before/After A/B verification passes.

## Worker Brief Template

Give each Carbon Medium (`thought_level: medium`) worker:
1. **Strict One-Shot Context Hard-Cap:** 1–4 sprites max (`≤32×48`: 3–4; `≥48×48`: 1–2), one concise Python script, zero post-output polish loops, zero session reuse across batches, zero repository edits outside the designated batch directory.
2. **References:** `harness-data/object-gate/view34-pairs.png` + 2–3 relevant anchors from `references/` (matching category: outdoor, indoor, vehicle, building) + locked palette path (`palettes/fable-city.json`).
3. **Per-Sprite Micro-Spec (1–4 items):**
   - `id`, exact pixel dimensions (`16×16`, `32×16`, `16×32`, `32×32`, `48×32`, `32×64`, etc. — always multiples of 16).
   - Specific architectural/material details (top plane, props on top, front face texture, legs/plinth, contact shadow) so the sprite reads unmistakably at 1×.

## Urban / Modern City Standards (CRITICAL — Truck · Keyaki Tree · Korean Facade Standard)

When generating **modern urban / Korean city buildings, vehicles, or street trees**, anchor strictly to the Urban Gold Standards in `references/` (`index.json#urbanStandards`):

1. **Unified City Vehicle Scale & Type C Orthographic 3/4 Camera Law (Anchored to `mc-prop-kr-porter-blue-r` `5×2`, `mc-prop-kr-porter-nose` `2×3`, and Type C `mc-veh-*` fleet)**
   - **Type C Orthographic 3/4 Perspective (MANDATORY):** Every horizontal edge (roof north edge, roof eave, hood/trunk top, beltline, chassis bottom sill) MUST stay **strictly horizontal (0° slope)** with **30–36% visible roof/cargo top plane** (sunroof, rooftop HVAC pods, ladders, lightbars, cargo ribs). **BOTH 0° flat side-scroller profiles (`FAIL_A`) AND diagonal/isometric skewed front windshields (`FAIL_B`, parallelogram nose) are strictly banned.**
   - Never mix mismatched legacy footprints (`5×3` balloon sedans, `3×3` bloated front cars, or `5×2` compressed city buses). Enforce `urbanClass` in `spec.json` / `--urban-class`:
     - `bike-side`: **`2×2`** (`32×32`) · `bike-nose`: **`1×2`** (`16×32`)
     - `car-side` (승용차·세단·택시·경찰차·SUV 가로 측면 3/4): **`4×2`** (`64×32` px, body length `56–62px` — strictly 1 step smaller than a `5×2` 1-ton truck!)
     - `car-nose` (승용차·택시·SUV 세로 정면/후면 주차): **`2×3`** (`32×48` px, body width `26–28px` — fits inside a `3×3` bay with side clearance; never `3×3`!)
     - `truck-side` (1톤 화물트럭·봉고·승합밴·구급차 가로 측면 3/4): **`5×2`** (`80×32` px, `references/mc-prop-kr-porter-blue-r.png` gold standard: 30–35% visible cab roof & cargo bed/tarp top, diagonal glass reflection, bed ribs, wheel arches + rims, solid contact shadow)
     - `truck-nose` (1톤 트럭·승합밴 세로 정면/후면 주차): **`2×3`** (`32×48` px, `references/mc-prop-kr-porter-nose.png` gold standard)
     - `bus-side` (마을·시내 간선버스·소방차 가로 측면 3/4): **`6×2`** (`96×32` px) or **`7×3`** (`112×48` px) · `bus-nose`: **`2×4`** (`32×64` px, `references/mc-c-campus-school-bus.png`)
2. **Clustered Foliage Street Tree Standard (Anchored to `mc-c-city-tree-keyaki` `3×4`)**
   - Read `references/mc-c-city-tree-keyaki.png` (`3×4`, `48×64` px) before drawing any urban tree (`tree-boulevard` = **`3×4`**, `tree-sidewalk` = **`2×3`**).
   - **NEVER** draw smooth circular/oval gradient "lollipop" balls with dark outlines (`fillEllipse` / radial distance ramp). Sculpt 5–9 overlapping multi-lobed leaf clusters (`2–5px` cluster tufts across 4–5 ramp tones: sunlit top-left crown, mid-tone leaf pockets, deep cool-shadow recesses between lobes), textured furrowed bark trunk with root flare or granite/cast-iron tree grate base, and solid 2-step contact shadow.
3. **Korean / Modern Urban Building Facade & Signage Standard (Anchored to `mc-bld-kr-cafe` `4×6` & `mc-bld-kr-cinema` `6×9`)**
   - **Bold, Crisp Readable Korean Fascia Signage (`12–15px` signboard band, `9×10` Hangul pixel glyphs + 1px drop shadow):** Follow `references/mc-bld-kr-cafe.png` (`봄날커피`) and `references/mc-bld-kr-cinema.png` (`별빛시네마`) — draw clear, high-contrast Korean shop/civic signs (`9w×10h` crisp Hangul syllables inside a framed `12–15px` fascia band) that read unmistakably at 1×. **NEVER** shrink Korean signs down to cramped `6–8px` unreadable squiggles, and never leave commercial buildings completely signless.
   - **Zero Flat Vector-Box Anti-Pattern & Rich 3/4 Rooftop Depth:** Never draw legacy ruler-flat monochrome rectangular boxes (flat grey slabs with a plain grey box AC, featureless horizontal teal stripes without mullions/sills, or signless grey storefronts) or harsh white `X` diagonals across every window pane. Always sculpt a 3/4 recessed roof slab + parapet coping (`20–30%` top depth) with realistic rooftop equipment (AC condensers, vents, skylight, water tank, or terrace rail), articulated brick/granite/louver/mullion courses, and warm interior showcase depth behind 1F glass storefronts.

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
3. **Preserve Crisp Beodeul Architectural Shapes, Shared-Seam 4×4 (`objectgen_v2.terrain`), Zero Wrong Halo & 1-Cycle Carbon 4 Medium Adversarial VQA (`2026-12-01`)**:
   - Draw `64×64` (`4×4` `16×16` sub-cells `b00..b15`) stone/plank/ripple/magma-plate textures at Beodeul human scale (`8px` course/board height = 2 courses per 16px tile; crisp `2–5px` water glints; polygonal basalt magma crust plates — **NEVER** `sin/cos` contour amoeba splotches!).
   - **Shared-Seam & Phase-Locked Animation Law (`FRAME_SEAM == 0`, `FLOW_DESYNC == 0`):** Every sub-cell `b00..b15` MUST share exact 16px-periodic RGBA border pixels on `x in {0,15}` and `y in {0,15}` while varying interior pixels (`2..13`). Border masks (`m != 255`) sample `b00` at 1:1 scale (never 4× downsampled!). For animated liquids (`<id>-f0..f{N-1}.png`), standing vats/ponds/bogs/canals/springs MUST use closed harmonic orbital sway (`0..2..0` px, zero conveyor-belt scroll), and flowing streams MUST advect interior `b01..b15` wavelets at the exact same velocity vector as `b00` (`verify-terrain --liquid` enforces `loop_wrap_ratio` in `[0.65, 1.32]`, `inner_border_motion_ratio <= 1.55`, `subcell_motion_ratio` in `[0.75, 1.35]`, and `max_flow_delta <= 1` with zero opposite-sign jerks).
   - **Zero Forced Meadow-Grass Halo:** Liquids (`synthesize_basin_47`, `inset=0` 3/4 north retaining wall `4–5px` + `1–2px` E/W/S stone/rock lip) and stone/paved/earth/sand/snow slabs (`synthesize_curb_47`, `inset=0` 3/4 bevel curb) MUST NOT bake green meadow grass around their edges so they sit cleanly on stone, dirt, snow, or dungeon floors. Use `synthesize_turf_47` ONLY for meadow grass/flower/clover/heather turf variants.
   - **Mandatory 1-Cycle `gemini-4-carbon (medium)` Adversarial VQA (`--require-vqa`):** Render dual-context (grass + stone) composite QA cards via `render_dual_context_qa_card` (5×4 pool/plaza + 2-wide channel + L-bend + frame strip), run an independent `gemini-4-carbon` (`thought_level: "medium"`) adversarial VQA pass checking all 5 failure modes (`FRAME_SEAM`, `STUTTER_16PX`, `WRONG_HALO`, `AMOEBA_BLOB`, `FLAT_34_BANK`), redraw any item scoring `< 8.0` or `FAIL` in 1 cycle, and pass `object-gen-v2 verify-terrain <dir> --manifest <manifest.json> --require-vqa <vqa.json>`.
   - In `spec.json`, set `"place": "ground"` on all terrains/floors (and `"passage": "blocked"` on water/liquid terrains) so `pack` places them on `lower` while preserving liquid collision.

## Verification & Packing Commands

```bash
# Validate every 1x object PNG against locked palette & binary alpha
object-gen-v2 verify <pieces_dir> --palette palettes/fable-city.json --no-pure-black

# Validate walkable land terrains: exact shared-seam 4x4 + low-contrast caps + SHA-bound Carbon 4 Medium VQA receipt
object-gen-v2 verify-terrain <ground_masters_dir> --palette palettes/fable-city.json --manifest <ground_manifest.json> --require-vqa <ground_vqa.json>

# Validate animated liquids (magma / water): exact shared-seam 4x4 (--liquid skips ground contrast caps) + SHA-bound VQA receipt
object-gen-v2 verify-terrain <liquid_masters_dir> --liquid --palette palettes/fable-city.json --manifest <liquid_manifest.json> --require-vqa <liquid_vqa.json>

# Generate 4x contact sheets (20 sprites per sheet) + optional Before/After HTML
object-gen-v2 sheet <pieces_dir> --out <qa_dir> [--html] [--before-dir <old_x1_dir>]

# Pack approved pieces into an OpenRPGMaker oprn-store-pack/1 folder
object-gen-v2 pack <spec.json> --out <pack_dir>
```

## Notes on OpenRPGMaker 3/4 Gate & Store Policy

- Local packs produced by `object-gen-v2 pack` import into OpenRPGMaker Workshop with `local:object-gen` provenance.
- Publishing to the public Asset Store still requires passing OpenRPGMaker's `object-gate` policy; bundle baking inside OpenRPGMaker uses `owner-waive` where explicitly approved by the project owner.
