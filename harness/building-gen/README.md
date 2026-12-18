# building-gen

**Modular 3/4 Top-Down RPG Building & Multi-Topology Compound Generator** for [OpenRPGMaker](https://github.com/MovieHolic-Plex/OpenRPGMaker).

> **Architectural Division of Labor:**
> - **`S` · `M` buildings (`3×4 ~ 8×8`)** → single-piece Carbon 1-pass sprites via `object-gen-v2`.
> - **`L` · `XL` landmarks & compounds (`9×8 ~ 24×18`)** → **modular tileset assembly** via **`building-gen`** (`~18–30` small crisp parts + monumental `4×3~6×3` portals + 8 diverse construction topologies + content-addressed tile deduplication).

## Synthesized Foundations

`building-gen` unifies six battle-tested subsystems across OpenRPGMaker:

1. **`building-kit` (`r7/r8` projection & valley joins):** Receding `gable_front` wings (`^` `gable_valley` seam into `ridge_side` roofs) + stepped `depth` ground lines (zero flat front-elevation cardboard).
2. **`beodeul-massing` (36 adversarial VQA anti-slop rules):** Zero interior dark-ink (`ramp[0]`) grid lines (`interior_dark0_ratio <= 0.28`), staggered ashlar/brick courses, distinct `mA` / `mB` bays.
3. **`object-gen-v2` (12 genre-locked palettes & `oprn-store-pack/1`):** Strict RGB palette lock (`pv=0`), binary alpha (`av=0`), zero `#000000` (`pb=0`), Carbon Medium (`gemini-4-carbon`, `medium`) small-part sweet spot (`1×1 ~ 6×3` tiles).
4. **Monumental Portals & Connectors:** Oversized 2-storey portals (`4×3 ~ 6×3` = `64~96×48`px: triple palace gates, revolving glass atriums, ER vehicle canopies, blast shutters), 2F skybridges over walkable roads, open 1F piloti/arcade loggias, and wide granite/jade terrace stairs.
5. **8 Canonical Construction Topologies (`C4` diversity gate):** `courtyard_u`, `skybridge_twin`, `asymmetric_tower_l`, `cruciform_portico`, `terrace_acropolis`, `canopy_annex`, `arcade_hall`, `cloister_quad`.
6. **Content-Addressed Tile Deduplication + 4-Locale Signboards:** `pack` interns identical `(16×16 RGBA, passability, layer)` cells across all compounds and modular parts (saving **60–80%** chipset tiles) and emits `parts.entrance` + Mode-1 `parts.sign` (`ko/en/ja/zh`).

## Quickstart

```bash
# 1. Scaffold a new modular building kit
python3 -m building_gen.cli init-kit ./kits/murim-sect --palette palettes/murim-wuxia.json

# 2. Verify P1-P6 part gates & C1-C4 compound topology/tier gates
python3 -m building_gen.cli verify ./kits/murim-sect/kit.json

# 3. Assemble L/XL compound PNGs & render dual QA sheets (parts + in-world ground scale)
python3 -m building_gen.cli assemble ./kits/murim-sect/kit.json
python3 -m building_gen.cli sheet ./kits/murim-sect/kit.json

# 4. Compile deduplicated oprn-store-pack/1 bundle
python3 -m building_gen.cli pack ./kits/murim-sect/kit.json --out ./kits/murim-sect/dist-pack
```
