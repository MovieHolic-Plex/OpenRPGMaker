---
name: object-gen-v2
description: >
  OPRN v5 Architecture: Batch-produce authentic 16px-grid 3/4 top-down RPG
  non-building objects, furniture, props, machines, vehicles, trees, and
  terrains in strict 1-pass batches using Gemini 4 Carbon (thought_level: medium).
  Separates Global OPRN Craft Spine (IMG 1 + IMG 2) from Per-Chipset Palette &
  Style-Sheet (IMG 3). All buildings, shops, kiosks, and stalls MUST use
  building-gen (modular assembly), never object-gen.
---

# object-gen-v2 (v5 Architecture) — Carbon Medium 1-Pass Non-Building Object Skill

> **Non-Building Scope (STRICT):** ALL buildings, shops, kiosks, booths, rooftops, and stalls MUST be built as modular assemblies via `building-gen`, NEVER as standalone PNGs here. `object-gen-v2` is strictly for furniture, props, machines, vehicles, trees/foliage, signs, railings, and terrains.
> **Model Warning (CRITICAL):** This workflow is tuned specifically for **`gemini-4-carbon` with `thought_level: "medium"`**. Running it on weaker models or low reasoning frequently regresses into flat `fillRect` rectangles with harsh black outlines.

## v5 Two-Axis Architecture (Unified Craft × Free Per-Chipset Palette)

Every Carbon worker receives an exact **3-Image Reference Pack** separating global craft from world-specific color mood:

1. **Axis 1 — Global Fixed Craft Spine (identical across every chipset):**
   - **IMG 1 (3/4 Geometry):** `harness-data/object-gate/view34-pairs.png` (8 real WRONG/RIGHT pixel-art pairs).
   - **IMG 2 (OPRN House Craft):** `references/guides/house-craft-sheet.png` — (1) material-tinted 1px sel-out (zero `#000000`), (2) 45° top-left key light + 1px front bevel + 1px overhang lip, (3) 2–4px cluster texture (no flat `fillRect`), (4) 2px opaque grounded contact shadow, (5) `24×32` hero scale anchor + 6 non-building gold anchors.
2. **Axis 2 — Per-Chipset Variable Palette & Style-Sheet (never force one palette across unrelated genres):**
   - **IMG 3 (Chipset Style-Sheet):** `chipsets/<chipset>/style-sheet.png` (4–6 non-building gold anchors + hue-grouped color swatches) + `chipsets/<chipset>/palette.json` (or genre `palettes/<genre>.json`).
   - **Phase 0 (Free-Color Seed):** For a brand-new chipset, run `init-task <dir> --chipset <id> --phase 0 --items ...` and `verify --free-palette --check-craft` using `objectgen_v2.primitives` (`MaterialCanvas` `(material, tone)` state machine + `make_ramp(..., steps=7)` + `box3`/`cyl3`/`blob`/`outline()`/`foot_shadow`). Once 3–6 gold anchors pass QA, run `chipset-sheet <id> <anchors...> --extract-palette` to freeze `chipsets/<id>/style-sheet.png` and `palette.json`.
   - **Phase 1+ (Mass Production):** Run `init-task <dir> --chipset <id> --items ...` to bind all 3 reference images (`brief.json`) and scaffold a clean `MaterialCanvas`-backed `gen.py` enforcing the v5 context hard-cap (`≤4` standard or `≤2` large props per fresh worker).

## Core Principles

1. **Strict 3/4 Top-Down Perspective**
   - Top plane is clearly visible (typically 25–45% of object height), front vertical face shows depth and material detail, and top-left daylight casts soft bottom-right shadows.
   - Never draw flat side elevations or isometric diamond bases.
2. **Material-Colored Soft Contours & Selective Outlining (`Sel-Out`, Zero Pure-Black Boxes)**
   - Outline materials with the darkest shade of *their own* ramp (`wood[0]`, `steel[0]`, `navy[0]`, `concrete[0]`, `kuro[0]`), never `#000000`. Apply **Selective Outlining (`sel-out`)**: open top-left sunlit rims (foliage crowns, boulders, crystals) with sunlit/mid-tone ramp colors and reserve darkest ramp shades for shaded bottom-right overhangs, ground contact, and deep occlusion crevices between overlapping volumes.
3. **Strict Worldview Palette Lock & Binary Alpha**
   - Every opaque pixel MUST match an exact RGB value from the target worldview's locked palette (`palettes/{fable-city,hunter-gate,murim-wuxia,occult-zombie,wasteland-ruins,gothic-manor,farm-valley,pirate-isles,prehistoric,sengoku-edo,sky-island,snow-north}.json` — never force `fable-city.json` onto cool/dark worldviews!) → **`palette_violations == 0`**.
   - Alpha MUST be strictly `0` or `255` → **`alpha_violations == 0`** (no exterior semi-transparent anti-aliasing halos).
4. **Derek Yu Pixel-Art Craft Laws (Empirically Verified A/B — `2026-12-13` v3.1)**
   - **Sculpt 3D Clay Volumes & Pass the Squint Test (Ban Pillow Shading, Banding & Cardboard Shapes):** Sculpt forms like 3D clay under a single upper-left light source so 3–4 bold clusters of light and dark read at `1×`. Strictly ban **pillow shading** (concentric outline-inward shading), **banding** (parallel rainbow contour rings), `fillEllipse` lollipop spheres, and stiff symmetrical **cardboard grid designs**.
   - **Distinct Value Steps (`3–4` Separated Tones per Material):** Avoid muddling 7 adjacent ramp steps on one small plane; select 3–4 clearly separated ramp steps (`highlight`, `lit midtone`, `core shadow`, `deep crevice/sel-out`) so every dot does maximum work at `1×`.
   - **Chunky Pixels Rule (`≥ 2–5px` Protrusions):** Never draw 1px-thin branches, roots, bamboo stalks, ropes, crystal shards, or vehicle pillars; give every protrusion `2–5px` thickness so it carries both a lit side and a shaded underside.
   - **Contiguous `3–8px` Clusters & Explicit `1px` Dithering/Hash-Confetti Ban:** Shade foliage, bark, stone, and rusted metal with contiguous `3–8px` pixel clusters (allowing 1–2px *internal* AA at corner joins only). **NEVER** scatter `1px` random `hash()` salt-and-pepper dots or `1px` checkerboard dithering across foliage crowns or surfaces.
   - **Clean Anti-Jaggy Contours:** Keep curve segment lengths progressing monotonically (`4-2-1-1-2-4`, not `3-2-3-1`) and strip unintentional L-corner double-pixels and stray 1px pimples.
5. **Context Hard-Cap v3 — Small One-Shot Isolated Batches + 4-Object Isolated VQA (STRICT — `2026-12-13` v3.1)**
   - **NEVER overload a single worker with 8–10+ sprites or a 1,500–2,000+ line monolithic script** (empirical 100-object audits showed packing 10 sprites per script degrades late/complex sprites into 2px flat elevations, 0° profiles, or pixel soup). Enforce strict per-worker ceilings:
     - **Standard Props & Furniture (`≤32×48`)**: **max 3–4 sprites per fresh worker** (concise `gen.py`, ~400–600 lines).
     - **Large / Complex Hero Sprites (`≥48×48`, multi-tree groves, elder trees, bridges)**: **max 1–2 sprites per fresh worker**.
     - **Vehicles (`≥4×2`)**: **2–4 unique chassis per Carbon Medium worker** (color/flip variants derived programmatically from clean parameterized chassis modules, never hand-pasted 50× in one file).
     - **Modular Part Kits (`building-gen`, street stalls/pojangmacha)**: **1 kit (8–16 parts) per worker**.
   - **One-Shot Worker Disposal:** Each worker reads `harness-data/object-gate/view34-pairs.png` (8 real WRONG/RIGHT pairs) + 2–3 relevant gold-standard reference PNGs (`references/`) + the locked palette + Derek Yu Craft Laws **before** writing code, writes **one** clean Python(Pillow) generator script, validates `palette_violations == 0` & `alpha_violations == 0` programmatically, saves `1×` and `4×` (NEAREST) PNGs, and **stops immediately** (never reuse a worker session across multiple batches or multi-pass polish loops).
   - **Isolated 4-Object VQA & Fresh Redraw:** Render 2×2 left-ruler + `1×` preview contact sheets (**max 4 sprites per sheet**) and judge each sheet in a fresh isolated VQA context (e.g. `gemini-4-hydrogen`, `medium`) against `view34-pairs.png` (include `references/mc-prop-kr-porter-blue-r.png` / `mc-prop-kr-porter-nose.png` whenever judging vehicles or vehicle wrecks!). For any FAIL, spawn a brand-new blank-slate worker (**1–2 sprites max**, never reading the broken script) and accept only after Before/After A/B verification passes.

## Worker Brief Template (v5)

Use `object-gen-v2 init-task <dir> --chipset <id> --items id:WxH[:label]...` to scaffold each Carbon Medium (`thought_level: medium`) worker:
1. **Strict One-Shot Context Hard-Cap:** 1–4 sprites max (`≤48×48`: max 4; `≥64px`: max 2; budget `<= 4` units enforced by `init-task`), one concise Python script importing `objectgen_v2.primitives`, zero post-output polish loops, zero session reuse across batches.
2. **Exact 3-Image Reference Pack:**
   - `IMG 1`: `harness-data/object-gate/view34-pairs.png` (geometry)
   - `IMG 2`: `references/guides/house-craft-sheet.png` (global OPRN craft + 24×32 hero scale)
   - `IMG 3`: `chipsets/<chipset>/style-sheet.png` (world palette & anchors; omitted only in `--phase 0` free-color seed)
3. **Per-Sprite Micro-Spec (1–4 non-building items):**
   - `id`, exact pixel dimensions (multiples of 16; `>=64×80` building footprints blocked unless `--allow-large-prop`).
   - Specific material details (top plane, props on top, front face texture, legs/plinth, 2px contact shadow) so the sprite reads unmistakably at 1×.

## Urban / Modern City Standards (Non-Building Vehicles & Trees)

When generating **modern urban vehicles or street trees**, anchor strictly to the Urban Gold Standards in `references/` (`index.json#urbanStandards`). *(All buildings, shops, kiosks, and stalls are modular `building-gen` assemblies and have been purged from `object-gen-v2/references/`.)*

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
   - **v3 Organic + Anti-Repetition Terrain Recipe (`gpt-6.3-astra medium` verified, `2026-12-15`):** For terrain packs (`roads`, `water`, `biome`, `cliff`), `gpt-6.3-astra` (`reasoningEffort: "medium"`) is officially supported alongside Carbon Medium when applying three rules: (a) keep `b00` strictly directionless & non-stamping (confine landmark moss/cracks/shells/bubbles to `b01..b15`), (b) break uniform grid/trig patterns with hand-pixelled variable-size flagstones, irregular plank lengths, and weathered natural patina, and (c) sculpt `cliff-34` middle faces on a **continuous 48×32 wrapping canvas** sliced into 3 seamless variants (`face_top_m0..m2`, `face_bot_m0..m2`) + 2 rim variants (`rim_n0/n1`, `rim_s0/s1`) and explicitly pick `style="natural", organic_pit_rim=True` for natural waterways vs `style="stone", recessed_collar=True` for urban canals.
   - In `spec.json`, set `"place": "ground"` on all terrains/floors (and `"passage": "blocked"` on water/liquid terrains) so `pack` places them on `lower` while preserving liquid collision.

## Verification, v5 Chipset & Packing Commands

```bash
# Build global OPRN House Craft Sheet (IMG 2/3)
object-gen-v2 build-craft-sheet

# Build a per-chipset Style-Sheet (IMG 3/3) + optional extracted palette from Phase 0 seed anchors
object-gen-v2 chipset-sheet <chipset_id> <anchor1.png> <anchor2.png> ... --extract-palette

# Scaffold a v5 1-shot worker (enforces <=4 standard / <=2 large cap & non-building guard)
object-gen-v2 init-task <task_dir> --chipset <chipset_id> --items id1:32x32:Name,id2:32x48:Name [--phase 0|1]

# Validate 1x object PNGs against chipset palette (or --free-palette for Phase 0) + v5 craft & non-building gates
object-gen-v2 verify <pieces_dir> --chipset <chipset_id> --check-craft --forbid-building-footprint --no-pure-black

# Validate walkable land terrains: exact shared-seam 4x4 + low-contrast caps + SHA-bound Carbon 4 Medium VQA receipt
object-gen-v2 verify-terrain <ground_masters_dir> --palette palettes/fable-city.json --manifest <ground_manifest.json> --require-vqa <ground_vqa.json>

# Validate animated liquids (magma / water): exact shared-seam 4x4 (--liquid skips ground contrast caps) + SHA-bound VQA receipt
object-gen-v2 verify-terrain <liquid_masters_dir> --liquid --palette palettes/fable-city.json --manifest <liquid_manifest.json> --require-vqa <liquid_vqa.json>

# Generate 4x contact sheets (20 sprites per sheet) + optional Before/After HTML
object-gen-v2 sheet <pieces_dir> --out <qa_dir> [--html] [--before-dir <old_x1_dir>]

# Initialize a batch spec (pass --palette for non-Fable genre palettes) and pack into oprn-store-pack/1
object-gen-v2 init-batch <batch_dir> [--palette palettes/<genre>.json]
object-gen-v2 pack <spec.json> --out <pack_dir> [--palette palettes/<genre>.json]
```

## Notes on OpenRPGMaker 3/4 Gate & Store Policy

- Local packs produced by `object-gen-v2 pack` import into OpenRPGMaker Workshop with `local:object-gen` provenance.
- Publishing to the public Asset Store still requires passing OpenRPGMaker's `object-gate` policy; bundle baking inside OpenRPGMaker uses `owner-waive` where explicitly approved by the project owner.
