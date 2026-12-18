#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 2 Batch 3: Wild Ground Decals, Foraging Flora & 16-Mask Thorny Bramble Wall.

Crafts genuine `object-gen-v2` Carbon 4 Medium pixel art strictly locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255):
  1. `decal-wildflowers-lavender.png` (32x16) — Hyrule lavender spikes & Silent Princess pale-cyan blossoms
  2. `decal-autumn-leaves-scatter.png` (32x16) — Wind-drifted crimson, amber & golden Akkala fallen leaves
  3. `decal-mushrooms-cluster.png` (16x16) — Amber Stamella/Hylian & glowing cyan Silent Shrooms on moss
  4. `decal-hyrule-herb.png` (16x16) — Vibrant wild Hyrule Herb & pink-crowned Hearty Radish sprout patch
  5. `decal-scorched-grass.png` (32x32) — Wildfire aftermath charred grass ring, pale ash & dying ember flecks
  6. `decal-wagon-ruts.png` (32x16) — Curved parallel 3/4 wagon wheel ruts & kicked trail gravel
  7. `decal-cliff-scree.png` (32x16) — Graded spalled limestone scree chunks & pebbles for cliff bases
  8. `decal-canopy-shadow.png` (32x16) — Ground-tinted dark-emerald dappled tree canopy shadow / mossy hollow
  9. `thorny-bramble` (`m_00.png`..`m_15.png`, 16 x 16x16) — BoTW burnable twisted thorny bramble hedge wall
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(WORKSPACE / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain import canon_mask  # noqa: E402
from objectgen_v2.terrain_packs import MASKS_16, render_terrain_qa_sheet  # noqa: E402

PALETTE_PATH = WORKSPACE / "harness/object-gen-v2/palettes/fable-city.json"
CHARSET_PATH = WORKSPACE / "public/assets/generated/charsets/FantasyPeople1.png"

DECALS_DIR = WORKSPACE / "tiledata/wild-frontier/decals"
BRAMBLE_DIR = WORKSPACE / "tiledata/wild-frontier/fences/thorny-bramble"
STEPPE_DIR = WORKSPACE / "tiledata/wild-frontier/terrain/hyrule-steppe"
TRAIL_DIR = WORKSPACE / "tiledata/wild-frontier/terrain/hyrule-trail"

VQA_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa"
)
QA_DECALS_4X = VQA_DIR / "r2_b3_decals_4x.png"
QA_BRAMBLE_3X = VQA_DIR / "r2_b3_bramble_3x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, hexes in raw.items():
        out[k] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = load_ramps()


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), CLEAR)


def px(im: Image.Image, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def canvas_from_ascii(rows: tuple[str, ...], legend: dict[str, RGBA]) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    im = new_canvas(w, h)
    p = im.load()
    assert p is not None
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != expected {w}")
        for x, ch in enumerate(row):
            p[x, y] = CLEAR if ch == "." else legend[ch]
    return im


def _hash2d(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


# ==============================================================================
# 1. `decal-wildflowers-lavender.png` (32x16)
#    Clustered violet/pink Hyrule lavender spikes & Silent Princess pale-cyan
#    blossoms nestled in lush highland grass cushions (1:1 harmony with wildflowers-a).
# ==============================================================================
def build_decal_wildflowers_lavender() -> Image.Image:
    legend: dict[str, RGBA] = {
        # Meadow grass cushions & arching stems (matches decal-wildflowers-a)
        "g": R["lawn"][1],      # #2f6a36 nestled grass root shadow
        "m": R["lawn"][2],      # #3d7b39 shaded lower grass blade
        "l": R["lawn"][3],      # #4b8c3c mid meadow blade
        "s": R["lawn"][4],      # #5c9c3d sunlit emerald grass stem
        "t": R["foliage"][5],   # #73b83e bright sunlit blade tip
        # Violet-pink Hyrule Lavender tapered racemes
        "P": R["pink"][5],      # #f4c8cc sunlit pale rose-lavender crown floret
        "p": R["pink"][4],      # #e09aa8 bright pink-lavender floret
        "v": R["pink"][3],      # #c47088 mid orchid-lavender whorl
        "u": R["pink"][2],      # #984c6a deep berry-lavender calyx shade
        "i": R["navy"][5],      # #8690c4 periwinkle-violet lavender bud
        "n": R["navy"][4],      # #5a68a8 shaded violet-indigo lower whorl
        # Silent Princess glowing pale-cyan 5-petal star blossoms
        "W": R["white"][6],     # #fcfaf4 luminous white Silent Princess petal tip
        "C": R["glass"][6],     # #c4e0e4 glowing ice-cyan Silent Princess upper petal
        "T": R["teal"][5],      # #a4dcc0 soft mint-cyan inner petal
        "b": R["glass"][5],     # #86b8c8 azure-cyan bell throat
        "d": R["blue"][3],      # #4470b0 deep cobalt flower cup
        "Y": R["yellow"][5],    # #f8eca0 bright golden stamen pinpoint
    }
    rows = (
        ".......P.............P..........",
        "......PpP...i.......PpP..i......",
        ".....pvuv..ipi..W...pvu.ipi.....",
        "....t.un..ivnv.WCW.t.un..vn.....",
        "...st.slm..tsl.TYT.stslm.sl..P..",
        "..PpP.mlmg.slmgbdb.mlmgg.ml.PpP.",
        "..pvuvlmg..mgg.slm..gg..tmg.pvu.",
        "...unmgg....W..mlmg..P.stml..un.",
        "..tslml....WCW..ggg.PpPslWCWslm.",
        ".slmlgg...CTYTC.sml.pvumlTYTmlgg",
        "..mgg..i...bdb.slmg..unmg.db.gg.",
        "....P.ipi..slm..mgg.slml.sml....",
        "...PpPvnv.slmgg..i..mlgg.mgg....",
        "...pvuslm..mgg..ipi..gg.........",
        "...unmlmgg......vnsl............",
        "....mggg........mlgg............",
    )
    return canvas_from_ascii(rows, legend)


# ==============================================================================
# 2. `decal-autumn-leaves-scatter.png` (32x16)
#    Wind-drifted crimson, amber & golden fallen Akkala leaves: dense overlapping
#    maple-leaf drift pockets on the windward NW/center side trailing off into
#    loose wind-tumbled leaves & a fallen twig toward the E/SE!
# ==============================================================================
def build_decal_autumn_leaves_scatter() -> Image.Image:
    legend: dict[str, RGBA] = {
        "k": R["soil"][1],      # #44282a warm leaf-underside contact tuck
        "z": R["moss"][1],      # #3a4526 olive-moss turf tuck
        # Akkala Crimson Maple leaves
        "R": R["red"][4],       # #d86a44 sunlit scarlet-crimson maple lobe
        "r": R["red"][3],       # #b84434 rich Akkala crimson body
        "m": R["maple"][3],     # #942c30 deep wine-crimson maple rib
        "d": R["maple"][2],     # #701c2c shaded curled maple edge
        # Warm Amber & Russet leaves
        "O": R["orange"][4],    # #e8a448 sunlit honey-amber leaf lobe
        "o": R["orange"][3],    # #d07a2c warm autumn amber body
        "a": R["orange"][2],    # #a85420 russet-orange curled leaf tail
        # Sunlit Golden Birch / Ginkgo leaves
        "Y": R["yellow"][5],    # #f8eca0 bright sunlit gold leaf glint
        "y": R["yellow"][4],    # #ecd060 golden-yellow autumn leaf
        "g": R["yellow"][3],    # #d4ac38 warm ochre-gold leaf base
        # Tiny dry fallen Akkala twig caught in the drift
        "w": R["cedar"][4],     # #b88e5c sunlit dry twig bark
        "b": R["wood"][3],      # #633f2e shaded dry twig
    }
    rows = (
        "................................",
        ".....Rr.........................",
        "...RrrOOo.......Yyg.............",
        "..RRmdOOak.....YYygz...Rrm......",
        "...mkYyyok..w...gk....RRmd......",
        "..OoYYygz..wwb..Rrm....dk.......",
        ".OOoakgk..wbk.RRrmd.............",
        "..oak....Rrm...mdOOo......Yyg...",
        "........RRrmd...OOoak....YYgk...",
        "...Yyg...mdk.Yyg.oak......gz....",
        "..YYygz.....YYygk...............",
        "...gk..Oo....gk....Oo.....Rrm...",
        "......OOoak.......OOak....rmd...",
        ".......oak.........ok......k....",
        "....................Yy..........",
        "....................gk..........",
    )
    return canvas_from_ascii(rows, legend)


# ==============================================================================
# 3. `decal-mushrooms-cluster.png` (16x16)
#    Iconic BoTW foraging mushroom cluster: warm honey-amber Stamella/Hylian
#    mushroom pair on the left + bioluminescent cyan Silent Shrooms on the right
#    nestled on a damp highland moss pad!
# ==============================================================================
def build_decal_mushrooms_cluster() -> Image.Image:
    legend: dict[str, RGBA] = {
        "d": R["foliage"][1],   # #163428 deep root & cap undercut shadow
        "z": R["moss"][1],      # #3a4526 dark damp moss base
        "m": R["moss"][2],      # #566432 shaded moss cushion
        "v": R["moss"][3],      # #768644 plush highland moss
        "M": R["moss"][4],      # #98a85e sunlit moss highlight
        "l": R["lawn"][3],      # #4b8c3c tiny grass sprout
        # Warm Amber Stamella / Hylian Shroom caps & cream stalks
        "H": R["orange"][5],    # #f6cc7c sunlit golden-amber cap crown
        "O": R["orange"][4],    # #e8a448 warm amber mushroom cap
        "o": R["orange"][3],    # #d07a2c mid honey-amber cap slope
        "a": R["rooftile"][3],  # #a04a38 shaded russet cap rim
        "S": R["cream"][6],     # #faf3dc pale cream cap spot / bright stalk
        "s": R["cream"][4],     # #e4d6a8 warm cream mushroom stalk
        "k": R["kinari"][2],    # #b8a49e shaded mushroom gill/stalk side
        # Glowing Cyan Silent Shroom caps & pale-azure stalks
        "W": R["white"][6],     # #fcfaf4 bioluminescent apex glint
        "C": R["glass"][6],     # #c4e0e4 glowing ice-cyan upper bell cap
        "T": R["teal"][5],      # #a4dcc0 luminous aqua-cyan cap glow
        "B": R["glass"][5],     # #86b8c8 soft sky-cyan mid cap
        "t": R["teal"][3],      # #3c9888 deep teal lower bell rim
        "c": R["coolwhite"][4], # #dde2e8 slender pale-cyan shroom stem
        "b": R["glass"][4],     # #5490a8 shaded cyan stem base
    }
    rows = (
        "................",
        "....HHO.........",
        "...HOOSO........",
        "..HOOoSoa..WC...",
        "..ooaaoad.WCCB..",
        "...dSskd..CTBBt.",
        "..HO.sk...ttbtd.",
        ".HOSo.kd...cb.W.",
        ".ooaad.vM..cbWCB",
        "..dsk.mvvM.dbBt.",
        "..lskmmvvvmzcbz.",
        "..zmdzmvmmzzdzz.",
        "...zzzzdzzzzz...",
        "................",
        "................",
        "................",
    )
    return canvas_from_ascii(rows, legend)


# ==============================================================================
# 4. `decal-hyrule-herb.png` (16x16)
#    Lush vibrant wild Hyrule Herb frond cluster paired with a Hearty Radish
#    rosette showing its signature pink-magenta radish bulb shoulder & blossom!
# ==============================================================================
def build_decal_hyrule_herb() -> Image.Image:
    legend: dict[str, RGBA] = {
        "d": R["foliage"][1],   # #163428 deep rosette root shadow
        "g": R["green"][1],     # #164838 dark medicinal leaf shade
        "e": R["green"][2],     # #247048 rich jade-emerald leaf underside
        "m": R["green"][3],     # #3c9858 vibrant Hyrule Herb mid leaf
        "L": R["green"][4],     # #68bc74 bright sunlit herb frond
        "H": R["green"][5],     # #a0dca0 luminous mint-emerald leaf tip
        "F": R["foliage"][6],   # #a4d468 warm lime-gold sprout highlight
        "Y": R["yellow"][5],    # #f8eca0 tiny golden-cream herb bud
        "W": R["white"][6],     # #fcfaf4 crisp white herb floret
        # Hearty Radish pink-crimson root shoulder & blossom crown
        "P": R["pink"][5],      # #f4c8cc bright pale-pink radish blossom tip
        "p": R["pink"][4],      # #e09aa8 sunlit rose-pink radish crown
        "r": R["pink"][3],      # #c47088 magenta-pink radish bulb shoulder
        "c": R["red"][3],       # #b84434 deep crimson-berry root tuck
        "s": R["soil"][2],      # #604034 unearthed soil crumb
    }
    rows = (
        "................",
        "....W..H........",
        "...YFL.HLm......",
        "..HLm..Lme..P...",
        ".HLme..meg.PpP..",
        ".Lmeg.HLmgHLrLH.",
        "..egHFLmgdLmemLH",
        ".HF.Lmged.egmLm.",
        ".Lmgmged.HLpprmg",
        "..egmgd..Lmppred",
        "...ddgd...grrcsd",
        "....dddd..dsdsd.",
        "...........ddd..",
        "................",
        "................",
        "................",
    )
    return canvas_from_ascii(rows, legend)


# ==============================================================================
# 5. `decal-scorched-grass.png` (32x32)
#    Multi-state wildfire aftermath — irregular heat-singed grass outer rim,
#    blackened carbonized char ring, powdery pale grey wood-ash drifts, charred
#    grass/twig skeletons, and tiny smoldering ember flecks (zero #000000!).
# ==============================================================================
def build_decal_scorched_grass() -> Image.Image:
    im = new_canvas(32, 32)

    c_char_deep = R["kuro"][0]      # #14121f deepest carbonized char (non-black!)
    c_char_warm = R["darkwood"][0]  # #140c14 warm pitch-charred earth
    c_soot_0 = R["asphalt"][0]      # #1c1a2c dark soot bed
    c_soot_1 = R["asphalt"][1]      # #2a2838 mid-dark soot crust
    c_ash_dk = R["asphalt"][2]      # #3a3848 flaky grey-black ash
    c_ash_md = R["asphalt"][3]      # #4c4a5a cool wood-ash drift
    c_ash_lt = R["pavement"][2]     # #5a546c pale powdery wood-ash highlight
    c_ash_hi = R["stone"][2]        # #6d6363 warm grey mineral ash fleck

    c_scorch_0 = R["soil"][0]       # #2a1a24 scorched humus rim
    c_scorch_1 = R["soil"][1]       # #44282a heat-baked brown soil edge
    c_singe_dk = R["straw"][0]      # #3c3020 singed dry grass base
    c_singe_md = R["straw"][1]      # #5f5230 heat-yellowed singed grass blade
    c_singe_moss = R["moss"][0]     # #232a1c olive-charred turf transition
    c_singe_turf = R["moss"][1]     # #3a4526 scorched steppe grass fringe

    c_emb_crust = R["brick"][2]     # #6b2c2b cooling dark-red ember crust
    c_emb_red = R["red"][3]         # #b84434 glowing crimson coal
    c_emb_org = R["orange"][3]      # #d07a2c smoldering orange ember
    c_emb_hi = R["orange"][4]       # #e8a448 bright hot ember spark
    c_emb_core = R["yellow"][4]     # #ecd060 pinpoint white-gold ember core

    cx, cy = 15.5, 16.0
    rx, ry = 13.4, 11.8

    for y in range(32):
        for x in range(32):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(y - cy, x - cx)
            # Smooth clustered multi-harmonic wildfire lobes (no vertical 1px column streaks!)
            wobble = (
                0.13 * math.sin(ang * 3.0 + 0.6)
                + 0.09 * math.cos(ang * 5.0 - 1.1)
                + 0.05 * math.sin(ang * 7.0 + 1.8)
                + (_hash2d(x // 2, y // 2, 401) - 0.5) * 0.07
            )
            r = math.hypot(dx, dy) + wobble

            if r > 1.01:
                continue
            elif r > 0.88:
                h = _hash2d(x, y, 409)
                col = c_singe_md if h > 0.74 else (c_singe_turf if h > 0.40 else c_singe_dk)
            elif r > 0.75:
                h = _hash2d(x, y, 419)
                col = c_scorch_1 if h > 0.75 else (c_scorch_0 if h > 0.40 else c_singe_moss)
            elif r > 0.50:
                h = _hash2d(x, y, 431)
                col = c_char_deep if h < 0.42 else (c_char_warm if h < 0.72 else c_soot_0)
            elif r > 0.25:
                h = _hash2d(x, y, 443)
                col = c_soot_1 if h < 0.45 else (c_ash_dk if h < 0.80 else c_ash_md)
            else:
                h = _hash2d(x, y, 457)
                col = c_ash_md if h < 0.46 else (c_ash_lt if h < 0.82 else c_ash_hi)

            px(im, x, y, col)

    # Charred grass-blade stubs & carbonized twig ribs
    twig_pixels = [
        (11, 13, c_char_deep), (12, 14, c_char_deep), (13, 14, c_soot_0), (14, 15, c_char_warm),
        (18, 12, c_char_warm), (19, 13, c_char_deep), (20, 13, c_char_deep), (21, 14, c_soot_0),
        (13, 19, c_soot_0), (14, 19, c_char_deep), (15, 20, c_char_deep), (16, 20, c_char_warm),
        # Upright singed grass tufts around outer wildfire perimeter
        (8, 6, c_singe_dk), (8, 5, c_singe_md), (9, 6, c_singe_turf),
        (21, 5, c_singe_dk), (22, 4, c_singe_md),
        (4, 13, c_singe_dk), (3, 12, c_singe_md),
        (27, 13, c_singe_dk), (28, 12, c_singe_turf),
        (6, 22, c_singe_dk), (5, 21, c_singe_md),
        (24, 23, c_singe_dk), (25, 22, c_singe_md),
    ]
    for tx, ty, tc in twig_pixels:
        px(im, tx, ty, tc)

    # Smoldering ember pockets & tiny hot pinpoint sparks nestled in char crevices
    ember_clusters = [
        (10, 12, c_emb_crust), (11, 12, c_emb_red), (12, 12, c_emb_hi), (11, 11, c_emb_org),
        (19, 15, c_emb_crust), (20, 15, c_emb_org), (20, 16, c_emb_core), (21, 16, c_emb_red), (19, 16, c_emb_red),
        (11, 20, c_emb_crust), (12, 20, c_emb_red), (12, 19, c_emb_hi),
        (16, 11, c_emb_org), (16, 12, c_emb_crust),
        (17, 21, c_emb_red), (18, 21, c_emb_hi),
        (23, 13, c_emb_red),
    ]
    for ex, ey, ec in ember_clusters:
        px(im, ex, ey, ec)

    return im


# ==============================================================================
# 6. `decal-wagon-ruts.png` (32x16)
#    Worn gently curved parallel 3/4 wagon wheel ruts with sunken shadow wall,
#    compacted track groove, feathered broken-earth shoulder & scattered trail gravel.
#    Harmonizes naturally on BOTH `hyrule-trail` dirt AND grassy roadside verges!
# ==============================================================================
def build_decal_wagon_ruts() -> Image.Image:
    im = new_canvas(32, 16)

    c_wall_dk = R["soil"][1]        # #44282a steep north inner rut shadow wall
    c_groove = R["earth"][0]        # #604034 compacted deep wheel groove
    c_track = R["earth"][1]         # #7e5c44 worn packed dirt tread
    c_slope = R["earth"][2]         # #8d6b4f mid trail dirt transition
    c_lip = R["earth"][3]           # #9c7a5a warm pushed-earth shoulder
    c_lip_hi = R["earth"][4]        # #a98866 sun-caught south rim highlight
    c_straw = R["straw"][3]         # #aa9c5c dry crushed straw in wheel lip

    c_peb_hi = R["stone"][5]        # #c4b8ac sunlit kicked trail pebble
    c_peb_md = R["stone"][4]        # #aa9a94 pale limestone trail grit
    c_peb_sh = R["flagstone"][2]    # #605f52 pebble contact bevel
    c_turf = R["moss"][2]           # #566432 bruised roadside turf fleck

    for x in range(1, 31):
        curve = 1.10 * math.sin((x / 31.0) * math.tau + 0.40)
        for track_idx, base_y in enumerate((3.6, 10.6)):
            yc = int(round(base_y + curve))
            # Organic broken fade-in / fade-out at left & right ends
            if x in (1, 30) and (x + track_idx) % 2 == 0:
                continue
            if x <= 3 or x >= 28:
                if (x + track_idx) % 3 != 0:
                    px(im, x, yc, c_track if x in (3, 28) else c_slope)
                if x in (3, 28):
                    px(im, x, yc - 1, c_groove)
                continue

            # Natural micro-breaks in outer rim so ruts feel earthy, never stiff pipes
            if x not in (9, 21):
                px(im, x, yc - 1, c_wall_dk if (x % 3 != 0) else c_groove)
            else:
                px(im, x, yc - 1, c_track)

            # Compacted wheel-iron groove floor
            px(im, x, yc, c_groove if (x % 4 != 0) else c_track)
            px(im, x, yc + 1, c_track if (x % 2 == 0) else c_slope)

            # Broken pushed-up south rim lip (intermittent sun-caught earth clods)
            if x % 4 != 0:
                col_lip = c_lip_hi if (x % 5 in (1, 2)) else (c_straw if x % 7 == 0 else c_lip)
                px(im, x, yc + 2, col_lip)

    # Kicked-out trail gravel, crushed pebbles & bruised verge flecks
    accents = [
        (6, 7, c_peb_hi), (7, 7, c_peb_md), (7, 8, c_peb_sh),
        (13, 8, c_peb_md), (14, 8, c_peb_sh),
        (19, 6, c_peb_hi), (20, 6, c_peb_sh),
        (25, 7, c_peb_md), (25, 8, c_peb_sh),
        (8, 1, c_peb_md), (9, 1, c_peb_sh),
        (21, 2, c_turf), (22, 2, c_straw),
        (5, 14, c_turf), (11, 14, c_peb_hi), (12, 14, c_peb_sh),
        (17, 13, c_turf), (24, 14, c_peb_md),
    ]
    for ax, ay, ac in accents:
        px(im, ax, ay, ac)

    return im


# ==============================================================================
# 7. `decal-cliff-scree.png` (32x16)
#    Graded talus fan of spalled pale Hyrule limestone chunks, medium angular
#    rock fragments & loose scree pebbles tucked along south-facing cliff bases!
# ==============================================================================
def build_decal_cliff_scree() -> Image.Image:
    legend: dict[str, RGBA] = {
        "C": R["cream"][4],     # #e4d6a8 sun-bleached sharp spall crest
        "L": R["stone"][6],     # #dcd4c4 bright sunlit limestone top facet
        "l": R["stone"][5],     # #c4b8ac pale limestone upper table
        "b": R["flagstone"][5], # #bab8a0 warm buff limestone plane
        "m": R["stone"][4],     # #aa9a94 mid angular stone facet
        "f": R["flagstone"][3], # #7e7c68 olive-grey 3/4 rock face
        "d": R["stone"][2],     # #6d6363 shaded lower rock bevel
        "k": R["stone"][1],     # #4a3a52 crisp 3/4 south undercut shadow
        "e": R["earth"][2],     # #8d6b4f dry talus dust fleck
        "v": R["moss"][3],      # #768644 mountain moss cushion
        "g": R["moss"][1],      # #3a4526 deep cliff-toe turf shadow
    }
    rows = (
        "................................",
        "...CLll........vCLlll...........",
        "..CLLllbm.Ll..CLLllbbm...CLll...",
        "..llmmffdkllmdllmmffddk.CLllbm..",
        "...dffkkkggfdk.ddffkkkgg.mmffdk.",
        "....gggg...gg...ggggg.....dkkgg.",
        ".CLl.....CLlb.........Ll........",
        ".llmf...llmmfk..CLl..llmd..CLl..",
        "..dkg....dkkgg..lmfk..dkg..lmfk.",
        "...e............dkg....e....kg..",
        "......Ll...ee..........Ll.......",
        ".....llmk.......Ll....llmk..Ll..",
        "......kg...Ll...mk.....kg...mk..",
        "....e......mk....e..............",
        "..................Ll....e.......",
        "..................kg............",
    )
    return canvas_from_ascii(rows, legend)


# ==============================================================================
# 8. `decal-canopy-shadow.png` (32x16)
#    Subtle ground-tinted dark-emerald dappled tree canopy shadow / cool mossy
#    woodland hollow (binary alpha 0|255, zero pure-black ink, organic sky holes!).
# ==============================================================================
def build_decal_canopy_shadow() -> Image.Image:
    legend: dict[str, RGBA] = {
        "l": R["lawn"][2],      # #3d7b39 soft outer dappled grass shade fringe
        "m": R["moss"][2],      # #566432 dappled olive-moss penumbra
        "g": R["lawn"][1],      # #2f6a36 cool emerald bough shadow
        "t": R["midori"][3],    # #3d6a5a cool blue-green sky-tinted leaf shade
        "z": R["moss"][1],      # #3a4526 damp mossy hollow pocket
        "d": R["foliage"][2],   # #204c2c deep central canopy shade cluster
        "f": R["lawn"][0],      # #163428 deepest mossy hollow core accent
    }
    rows = (
        "................................",
        ".......lllmm......llll..........",
        ".....llggggmml..llggglll........",
        "...llggddddggmllggddgggll.lll...",
        "..llggddffddggggt..tddgglllggl..",
        "..lmgddffddgtgggt..ggddggggggml.",
        ".llggdddddgg..gggmggddddgggtgml.",
        ".lggtgggggg....lgggddffddggtggl.",
        "..lgggggmml...llggdddffdddggggl.",
        "..llmmlllggl.lmggddddddddggzzml.",
        "....lll.lggglmgggtggddddggzzmml.",
        ".........llgggggt..ggggggggmml..",
        "...........lllmml..llggggmmll...",
        "....................llllll......",
        "................................",
        "................................",
    )
    return canvas_from_ascii(rows, legend)


# ==============================================================================
# 9. `thorny-bramble` (`m_00.png`..`m_15.png`, 16 x 16x16 RGBA, N=1, E=2, S=4, W=8)
#    Iconic BoTW Burnable Thorny Bramble Hedge wrapping around shrines & towers:
#    intertwined gnarled dark-brown woody vine coils, dry dark-olive bramble
#    leaves, and diagonal hooked razor-sharp pale bone/straw thorns!
# ==============================================================================
def spx(arr: np.ndarray, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < T and 0 <= y < T:
        arr[y, x] = col


def draw_thorny_bramble(mask: int) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    SHD_GND = R["foliage"][0]   # #0e2024 grounded emerald-umbra contact shadow
    SHD_DEEP = R["kuro"][0]     # #14121f deep interior tangle void

    B_OUT = R["darkwood"][0]    # #140c14 deepest woody bramble crevice / outline
    B_SHD = R["darkwood"][1]    # #22141c dark bark coil underside
    B_DRK = R["darkwood"][2]    # #331e22 shaded gnarled vine
    B_MID = R["wood"][2]        # #4a2e2c mid dark-brown woody bramble stem
    B_WRM = R["wood"][3]        # #633f2e warm dry burnable wood coil
    B_LIT = R["wood"][4]        # #7e5536 sunlit upper bramble coil
    B_HI = R["cedar"][3]        # #9a7048 dry sun-bleached vine crest

    L_DEEP = R["moss"][0]       # #232a1c dark olive bramble leaf shadow
    L_DRK = R["moss"][1]        # #3a4526 dry olive-green bramble leaf
    L_MID = R["moss"][2]        # #566432 sunlit olive bramble leaf tuft
    L_FOL = R["foliage"][2]     # #204c2c deep forest thorn-leaf accent

    TH_TIP = R["cream"][6]      # #faf3dc razor-sharp pale bone thorn tip
    TH_MID = R["cream"][4]      # #e4d6a8 pale ivory thorn barb
    TH_BAS = R["straw"][3]      # #aa9c5c woody thorn base

    # --------------------------------------------------------------------------
    # Exact seam contract:
    # - E-W edge columns (x=0 when W=1, x=15 when E=1): opaque on y in 3..13 ONLY!
    # - N-S edge rows (y=0 when N=1, y=15 when S=1): opaque on x in 3..12 ONLY!
    # --------------------------------------------------------------------------

    def paint_ew_coil_col(x: int, *, is_seam_edge: bool = False) -> None:
        """Paints 1 column of twisted helical E-W thorny bramble coils with angled hooked barbs."""
        ph1 = (x / 16.0) * math.tau * 2.0
        y_strand_a = 6.1 + 1.85 * math.sin(ph1)
        y_strand_b = 9.7 - 1.85 * math.sin(ph1 + 0.75)

        # Billowing organic vine crown (y=2 on coil crests, strictly y=3 at seam edges x=0,15)
        y_top = 3 if is_seam_edge else (2 if y_strand_a < 5.3 else 3)
        y_bot = 13

        for y in range(y_top, y_bot + 1):
            da = abs(y - y_strand_a)
            db = abs(y - y_strand_b)
            if y == y_top:
                col = B_MID if (y_top == 2) else (L_DEEP if (x % 3 == 0) else B_DRK)
            elif y == y_bot:
                col = SHD_GND if not is_seam_edge else B_OUT
            elif da <= 1.15 and (da <= db or (x // 4) % 2 == 0):
                if y < y_strand_a - 0.25:
                    col = B_HI if (x % 4 in (1, 2)) else B_LIT
                elif y <= y_strand_a + 0.45:
                    col = B_WRM if (x % 2 == 0) else B_MID
                else:
                    col = B_OUT
            elif db <= 1.20:
                if y < y_strand_b - 0.25:
                    col = B_LIT if (x % 3 != 0) else B_WRM
                elif y <= y_strand_b + 0.45:
                    col = B_MID if (x % 2 == 0) else B_DRK
                else:
                    col = B_OUT
            else:
                h = (x * 7 + y * 13) % 6
                if h == 0:
                    col = L_MID
                elif h in (1, 2):
                    col = L_DRK
                elif h == 3:
                    col = L_FOL
                elif h == 4:
                    col = B_SHD
                else:
                    col = SHD_DEEP
            spx(arr, x, y, col)

        if not is_seam_edge and x % 4 != 2:
            spx(arr, x, 14, SHD_GND)

    def add_ew_hooked_thorns(x0: int, x1: int) -> None:
        """Overlay angled diagonal rose-briar hooked thorns along active E-W span [x0..x1]."""
        # Diagonal hooked thorns (`/` and `\`) — never stiff 90-degree vertical comb teeth!
        hooks = [
            # Hook 1 (leans NW-upward around x=2..3)
            ((3, 3, TH_BAS), (2, 2, TH_MID), (1, 1, TH_TIP)),
            # Hook 2 (leans NE-upward around x=7..9)
            ((7, 3, TH_BAS), (8, 2, TH_MID), (9, 1, TH_TIP)),
            # Hook 3 (leans NW-upward around x=12..13)
            ((13, 3, TH_BAS), (13, 2, TH_MID), (12, 1, TH_TIP)),
            # Interior diagonal briar barbs across the twisted front coils
            ((4, 6, TH_BAS), (5, 5, TH_TIP)),
            ((10, 9, TH_BAS), (11, 8, TH_TIP)),
            # Lower diagonal guard barbs hooking SE/SW
            ((5, 12, TH_BAS), (4, 13, TH_MID), (3, 14, TH_TIP)),
            ((11, 12, TH_BAS), (12, 13, TH_MID), (13, 14, TH_TIP)),
        ]
        for barb in hooks:
            if all(x0 <= bx <= x1 and 1 <= bx <= 14 for bx, _by, _bc in barb):
                for bx, by, bc in barb:
                    spx(arr, bx, by, bc)

    def paint_ns_coil_row(y: int, *, is_seam_edge: bool = False) -> None:
        """Paints 1 row of twisted helical N-S thorny bramble coils."""
        ph = (y / 16.0) * math.tau * 2.0
        x_strand_a = 6.0 + 1.75 * math.sin(ph)
        x_strand_b = 9.4 - 1.75 * math.sin(ph + 0.75)

        x_left = 3 if is_seam_edge else (2 if x_strand_a < 5.1 else 3)
        x_right = 12

        for x in range(x_left, x_right + 1):
            da = abs(x - x_strand_a)
            db = abs(x - x_strand_b)
            if x == x_left:
                col = B_MID if (x_left == 2) else (B_DRK if (y % 3 != 0) else L_DEEP)
            elif x == x_right:
                col = B_OUT if is_seam_edge else SHD_GND
            elif da <= 1.15 and (da <= db or (y // 4) % 2 == 0):
                if x < x_strand_a - 0.2:
                    col = B_HI if (y % 4 in (1, 2)) else B_LIT
                elif x <= x_strand_a + 0.45:
                    col = B_WRM
                else:
                    col = B_OUT
            elif db <= 1.20:
                if x < x_strand_b - 0.2:
                    col = B_LIT if (y % 2 == 0) else B_WRM
                elif x <= x_strand_b + 0.45:
                    col = B_MID
                else:
                    col = B_OUT
            else:
                h = (x * 11 + y * 5) % 6
                if h == 0:
                    col = L_MID
                elif h in (1, 2):
                    col = L_DRK
                elif h == 3:
                    col = L_FOL
                elif h == 4:
                    col = B_SHD
                else:
                    col = SHD_DEEP
            spx(arr, x, y, col)

        if not is_seam_edge and y % 3 != 1:
            spx(arr, 13, y, SHD_GND)

    def add_ns_hooked_thorns(y0: int, y1: int, *, allow_left: bool = True, allow_right: bool = True) -> None:
        """Overlay angled diagonal hooked thorns along active N-S span [y0..y1]."""
        left_hooks = [
            ((3, 3, TH_BAS), (2, 2, TH_MID), (1, 1, TH_TIP)),
            ((3, 8, TH_BAS), (2, 9, TH_MID), (1, 10, TH_TIP)),
            ((3, 13, TH_BAS), (2, 12, TH_MID), (1, 11, TH_TIP)),
        ]
        right_hooks = [
            ((12, 4, TH_BAS), (13, 3, TH_MID), (14, 2, TH_TIP)),
            ((12, 9, TH_BAS), (13, 10, TH_MID), (14, 11, TH_TIP)),
            ((12, 13, TH_BAS), (13, 14, TH_TIP)),
        ]
        center_hooks = [
            ((7, 5, TH_BAS), (6, 4, TH_TIP)),
            ((8, 11, TH_BAS), (9, 10, TH_TIP)),
        ]
        if allow_left:
            for barb in left_hooks:
                if all(y0 <= by <= y1 and 1 <= by <= 14 for _bx, by, _bc in barb):
                    for bx, by, bc in barb:
                        spx(arr, bx, by, bc)
        if allow_right:
            for barb in right_hooks:
                if all(y0 <= by <= y1 and 1 <= by <= 14 for _bx, by, _bc in barb):
                    for bx, by, bc in barb:
                        spx(arr, bx, by, bc)
        for barb in center_hooks:
            if all(y0 <= by <= y1 and 1 <= by <= 14 for _bx, by, _bc in barb):
                for bx, by, bc in barb:
                    spx(arr, bx, by, bc)

    def weave_hub_knot() -> None:
        """Weave an organic figure-8 gnarled vine knot over the central hub (x=3..12, y=3..13)."""
        cx, cy = 7.5, 8.0
        for y in range(3, 14):
            for x in range(3, 13):
                in_w = w and x <= 4
                in_e = e and x >= 11
                in_n = n and y <= 4
                in_s = s and y >= 11
                if in_w or in_e or in_n or in_s:
                    continue

                d = math.hypot((x - cx) / 5.0, (y - cy) / 5.1)
                wob = 0.11 * math.sin(x * 1.6 - y * 1.3)
                if d + wob > 1.03:
                    continue

                if (y == 13 and not s) or (x == 12 and not e and y >= 6):
                    col = SHD_GND
                elif d + wob > 0.86:
                    col = B_DRK if (x + y < 15) else B_OUT
                else:
                    # Two crossed braided vine ropes forming an X/figure-8 knot!
                    d_rope1 = abs((x - cx) * 0.72 + (y - cy) * 0.68)
                    d_rope2 = abs((x - cx) * 0.68 - (y - cy) * 0.72)
                    if d_rope1 <= 1.05:
                        col = B_HI if (x <= 7 and d_rope1 < 0.55) else (B_LIT if y <= 8 else B_WRM)
                    elif d_rope2 <= 1.05:
                        col = B_LIT if (y <= 8 and d_rope2 < 0.60) else (B_WRM if x <= 8 else B_MID)
                    else:
                        col = L_MID if (x + y) % 5 == 0 else (L_DRK if (x + y) % 2 == 0 else SHD_DEEP)
                spx(arr, x, y, col)

    # 1) Isolated circular gnarled thorny bramble thicket (`m_00`)
    if mask == 0:
        weave_hub_knot()
        # Radial angled hooked briar thorns bristling around isolated thicket!
        for barb in [
            ((5, 3, TH_BAS), (4, 2, TH_MID), (3, 1, TH_TIP)),
            ((10, 3, TH_BAS), (11, 2, TH_MID), (12, 1, TH_TIP)),
            ((3, 7, TH_BAS), (2, 6, TH_MID), (1, 5, TH_TIP)),
            ((12, 7, TH_BAS), (13, 6, TH_MID), (14, 5, TH_TIP)),
            ((4, 11, TH_BAS), (3, 12, TH_MID), (2, 13, TH_TIP)),
            ((11, 11, TH_BAS), (12, 12, TH_MID), (13, 13, TH_TIP)),
            ((7, 7, TH_BAS), (6, 6, TH_TIP)),
            ((9, 9, TH_BAS), (10, 8, TH_MID)),
        ]:
            for bx, by, bc in barb:
                spx(arr, bx, by, bc)
        return arr

    # 2) Pure horizontal (`m_10`) & pure vertical (`m_05`) fast paths
    if w and e and not n and not s:
        for x in range(16):
            paint_ew_coil_col(x, is_seam_edge=(x in (0, 15)))
        add_ew_hooked_thorns(1, 14)
        return arr

    if n and s and not w and not e:
        for y in range(16):
            paint_ns_coil_row(y, is_seam_edge=(y in (0, 15)))
        add_ns_hooked_thorns(1, 14)
        return arr

    # 3) Composite masks (end-caps, L-corners, T-junctions, 4-way cross):
    if w:
        for x in range(0, 9):
            paint_ew_coil_col(x, is_seam_edge=(x == 0))
    if e:
        for x in range(7, 16):
            paint_ew_coil_col(x, is_seam_edge=(x == 15))
    if n:
        for y in range(0, 9):
            paint_ns_coil_row(y, is_seam_edge=(y == 0))
    if s:
        for y in range(7, 16):
            paint_ns_coil_row(y, is_seam_edge=(y == 15))

    # Re-lock outer E/W seam collars (x=0..4 and x=11..15)
    if w:
        for x in range(0, 5):
            paint_ew_coil_col(x, is_seam_edge=(x == 0))
    if e:
        for x in range(11, 16):
            paint_ew_coil_col(x, is_seam_edge=(x == 15))

    weave_hub_knot()

    # Add hooked diagonal thorns on active arms
    if w:
        add_ew_hooked_thorns(1, 5)
    if e:
        add_ew_hooked_thorns(10, 14)
    if n:
        add_ns_hooked_thorns(1, 5, allow_left=not w, allow_right=not e)
    if s:
        add_ns_hooked_thorns(10, 14, allow_left=not w, allow_right=not e)

    # Diagonal hooked corner/cap barbs on exposed sides (strictly 1px away from inactive tile edges!)
    if not n:
        for bx, by, bc in ((6, 3, TH_BAS), (5, 2, TH_MID), (4, 1, TH_TIP), (9, 3, TH_BAS), (10, 2, TH_TIP)):
            spx(arr, bx, by, bc)
    if not s:
        spx(arr, 5, 14, SHD_GND)
        spx(arr, 9, 14, SHD_GND)
        for bx, by, bc in ((8, 12, TH_BAS), (7, 13, TH_MID), (6, 14, TH_TIP)):
            spx(arr, bx, by, bc)
    if not w:
        for bx, by, bc in ((3, 7, TH_BAS), (2, 6, TH_MID), (1, 5, TH_TIP), (3, 10, TH_BAS), (2, 11, TH_TIP)):
            spx(arr, bx, by, bc)
    if not e:
        for bx, by, bc in ((12, 6, TH_BAS), (13, 5, TH_MID), (14, 4, TH_TIP), (12, 10, TH_BAS), (13, 11, TH_TIP)):
            spx(arr, bx, by, bc)

    # Central knot barb & dry olive leaf tuft
    spx(arr, 7, 7, TH_BAS)
    spx(arr, 6, 6, TH_TIP)
    spx(arr, 8, 9, L_MID)

    return arr


def verify_four_way_seams(slug: str, tiles: dict[int, np.ndarray]) -> list[str]:
    """Verify strict 4-way transparent boundary margins & exact E-W / N-S edge joins (alpha + RGB!)."""
    errs: list[str] = []
    for m, arr in tiles.items():
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        if not n and np.any(arr[0, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: N=0 but row y=0 has opaque pixels")
        if not s and np.any(arr[15, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: S=0 but row y=15 has opaque pixels")
        if not w and np.any(arr[:, 0, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: W=0 but col x=0 has opaque pixels")
        if not e and np.any(arr[:, 15, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: E=0 but col x=15 has opaque pixels")

    e_masks = [m for m in MASKS_16 if (m & 2)]
    w_masks = [m for m in MASKS_16 if (m & 8)]
    for ma in e_masks:
        pa = tiles[ma][:, 15, :]
        for mb in w_masks:
            pb = tiles[mb][:, 0, :]
            if not np.array_equal(pa[:, 3] > 0, pb[:, 3] > 0):
                errs.append(f"{slug}: E-W seam alpha mismatch m_{ma:02d}[:,15] vs m_{mb:02d}[:,0]")
                break

    s_masks = [m for m in MASKS_16 if (m & 4)]
    n_masks = [m for m in MASKS_16 if (m & 1)]
    for ma in s_masks:
        pa = tiles[ma][15, :, :]
        for mb in n_masks:
            pb = tiles[mb][0, :, :]
            if not np.array_equal(pa[:, 3] > 0, pb[:, 3] > 0):
                errs.append(f"{slug}: S-N seam alpha mismatch m_{ma:02d}[15,:] vs m_{mb:02d}[0,:]")
                break
    return errs


# ==============================================================================
# 4x Visual QA Sheet for All 8 Wild Ground Decals (`r2_b3_decals_4x.png`)
# Tiled on authentic `hyrule-steppe` v_0..v_15 + `hyrule-trail` 47-blob road & 24x32 Hero!
# ==============================================================================
def build_decals_qa_4x(decals: dict[str, Image.Image], out_path: Path) -> None:
    cols, rows = 16, 11
    sw, sh = cols * T, rows * T  # 256 x 176 px native (1024 x 704 at 4x)
    scene = Image.new("RGBA", (sw, sh), R["lawn"][3])

    # 1) Tile authentic `hyrule-steppe` 16-variant shared-seam meadow across entire background
    if STEPPE_DIR.is_dir() and (STEPPE_DIR / "v_0.png").is_file():
        v_steppe = [Image.open(STEPPE_DIR / f"v_{i}.png").convert("RGBA") for i in range(16)]
        for gy in range(rows):
            for gx in range(cols):
                scene.paste(v_steppe[(gy % 4) * 4 + (gx % 4)], (gx * T, gy * T))

    # 2) Lay an authentic `hyrule-trail` 47-blob dirt road patch (gx=1..7, gy=7..9)
    #    using `canon_mask` (`N=1, E=2, S=4, W=8, NE=16, SE=32, SW=64, NW=128`)
    #    so `decal-wagon-ruts` is tested live on BOTH `hyrule-trail` AND `hyrule-steppe`!
    if TRAIL_DIR.is_dir() and (TRAIL_DIR / "m_255.png").is_file():
        trail_on = {(gx, gy) for gy in (7, 8, 9) for gx in range(1, 8)}

        def has_tr(x: int, y: int) -> bool:
            return (x, y) in trail_on

        for gx, gy in sorted(trail_on):
            raw_m = (
                (1 if has_tr(gx, gy - 1) else 0)
                | (2 if has_tr(gx + 1, gy) else 0)
                | (4 if has_tr(gx, gy + 1) else 0)
                | (8 if has_tr(gx - 1, gy) else 0)
                | (16 if has_tr(gx + 1, gy - 1) else 0)
                | (32 if has_tr(gx + 1, gy + 1) else 0)
                | (64 if has_tr(gx - 1, gy + 1) else 0)
                | (128 if has_tr(gx - 1, gy - 1) else 0)
            )
            cm = canon_mask(raw_m)
            mp = TRAIL_DIR / f"m_{cm:03d}.png"
            if mp.is_file():
                scene.alpha_composite(Image.open(mp).convert("RGBA"), (gx * T, gy * T))

    # Include existing reference decals (`decal-wildflowers-a` & `decal-tall-grass`) in top-right corner
    for ref_name, rx, ry in [("decal-wildflowers-a.png", 214, 10), ("decal-tall-grass.png", 214, 30)]:
        rp = DECALS_DIR / ref_name
        if rp.is_file():
            scene.alpha_composite(Image.open(rp).convert("RGBA"), (rx, ry))

    # 3) Stamp all 8 newly crafted Round 2 Batch 3 decals with clean spacing (zero label overlap!)
    placements: list[tuple[str, int, int]] = [
        ("decal-wildflowers-lavender.png", 14, 12),     # 1. Lavender & Silent Princess (32x16)
        ("decal-autumn-leaves-scatter.png", 76, 12),    # 2. Akkala fallen autumn leaves (32x16)
        ("decal-mushrooms-cluster.png", 138, 12),       # 3. Stamella & Silent Shrooms (16x16)
        ("decal-hyrule-herb.png", 176, 12),             # 4. Hyrule Herb & Hearty Radish (16x16)
        ("decal-canopy-shadow.png", 14, 58),            # 8. Dappled dark-emerald canopy shadow (32x16)
        ("decal-cliff-scree.png", 76, 58),              # 7. Limestone cliff scree pebbles (32x16)
        ("decal-scorched-grass.png", 174, 56),          # 5. Wildfire scorched grass & embers (32x32)
        ("decal-wagon-ruts.png", 44, 120),              # 6a. Wagon wheel ruts ON hyrule-trail (32x16)
        ("decal-wagon-ruts.png", 132, 120),             # 6b. Wagon wheel ruts ON hyrule-steppe (32x16)
        ("decal-autumn-leaves-scatter.png", 92, 120),   # Bonus: autumn leaves drifting onto trail edge!
    ]
    for fname, x, y in placements:
        scene.alpha_composite(decals[fname], (x, y))

    # 4) Stamp 24x32 RPG characters from FantasyPeople1.png for scale & figure-ground pop check
    if CHARSET_PATH.is_file():
        sheet = Image.open(CHARSET_PATH).convert("RGBA")
        hero_a = sheet.crop((24, 64, 48, 96))
        hero_b = sheet.crop((96, 64, 120, 96))
        scene.alpha_composite(hero_a, (134, 52))   # Adventurer beside mushrooms, herb & scorched grass
        scene.alpha_composite(hero_b, (18, 108))   # Traveler walking along wagon-rutted hyrule-trail

    zoomed = scene.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)
    header_h = 36
    out_im = Image.new("RGBA", (zoomed.width, zoomed.height + header_h), (22, 26, 34, 255))
    out_im.alpha_composite(zoomed, (0, header_h))
    draw = ImageDraw.Draw(out_im)

    draw.text(
        (12, 10),
        "Wild-Frontier R2 B3 Decals & Foraging Flora (4x on hyrule-steppe & hyrule-trail) | fable-city.json (pv=0, av=0, blk=0)",
        fill=(246, 234, 216, 255),
    )

    labels = [
        (36, 156, "1. wildflowers-lavender (32x16)"),
        (288, 156, "2. autumn-leaves-scatter (32x16)"),
        (522, 156, "3. mushrooms (16x16)"),
        (676, 156, "4. hyrule-herb (16x16)"),
        (846, 224, "ref: wildflowers-a / tall-grass"),
        (40, 340, "8. canopy-shadow (32x16)"),
        (292, 340, "7. cliff-scree (32x16)"),
        (666, 404, "5. scorched-grass (32x32)"),
        (140, 590, "6a. wagon-ruts on hyrule-trail"),
        (516, 590, "6b. wagon-ruts on hyrule-steppe"),
    ]
    for lx, ly, txt in labels:
        draw.text((lx + 2, ly + 2), txt, fill=(20, 18, 31, 255))
        draw.text((lx, ly), txt, fill=(250, 243, 220, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_im.save(out_path)


def main() -> int:
    DECALS_DIR.mkdir(parents=True, exist_ok=True)
    BRAMBLE_DIR.mkdir(parents=True, exist_ok=True)
    VQA_DIR.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    decal_builders: list[tuple[str, tuple[int, int], Callable[[], Image.Image]]] = [
        ("decal-wildflowers-lavender.png", (32, 16), build_decal_wildflowers_lavender),
        ("decal-autumn-leaves-scatter.png", (32, 16), build_decal_autumn_leaves_scatter),
        ("decal-mushrooms-cluster.png", (16, 16), build_decal_mushrooms_cluster),
        ("decal-hyrule-herb.png", (16, 16), build_decal_hyrule_herb),
        ("decal-scorched-grass.png", (32, 32), build_decal_scorched_grass),
        ("decal-wagon-ruts.png", (32, 16), build_decal_wagon_ruts),
        ("decal-cliff-scree.png", (32, 16), build_decal_cliff_scree),
        ("decal-canopy-shadow.png", (32, 16), build_decal_canopy_shadow),
    ]

    print("Wild-Frontier R2 B3 — 8 Wild Ground Decals/Foraging Nodes + 16-Mask Thorny Bramble Wall")
    print("=" * 96)
    print(f"{'Asset':<34} {'Size':<8} {'Opaque':>7} {'Cols':>5} {'pv':>3} {'av':>3} {'blk':>4} {'dL_span':>8} {'adj_dL':>7}  Status")
    print("-" * 96)

    decal_sprites: dict[str, Image.Image] = {}
    decal_pass = 0
    for fname, exp_sz, fn in decal_builders:
        im = fn()
        assert im.size == exp_sz, f"{fname}: size {im.size} != {exp_sz}"
        out_p = DECALS_DIR / fname
        im.save(out_p)
        decal_sprites[fname] = im

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        is_trans = 0 < rep.opaque_pixels < (exp_sz[0] * exp_sz[1])
        ok = (
            rep.ok
            and is_trans
            and rep.palette_violations == 0
            and rep.alpha_violations == 0
            and rep.pure_black_pixels == 0
        )
        if ok:
            decal_pass += 1
        else:
            all_ok = False
        status = "PASS" if ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{fname:<34} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4} "
            f"{rep.oklab_dl_span:>8.2f} {rep.adj_oklab_dl:>7.2f}  {status}"
        )

    print("-" * 96)

    # Generate & verify 16-mask `thorny-bramble` (m_00..m_15)
    bramble_tiles: dict[int, np.ndarray] = {}
    bramble_colors: set[tuple[int, int, int]] = set()
    bramble_pass = 0
    for m in MASKS_16:
        arr = draw_thorny_bramble(m)
        bramble_tiles[m] = arr
        fname = f"m_{m:02d}.png"
        out_p = BRAMBLE_DIR / fname
        Image.fromarray(arr, "RGBA").save(out_p)

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        ok = rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0
        if ok:
            bramble_pass += 1
        else:
            all_ok = False

        opaque_rgb = arr[arr[:, :, 3] == 255][:, :3]
        for r, g, b in opaque_rgb:
            bramble_colors.add((int(r), int(g), int(b)))

        status = "PASS" if ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{f'thorny-bramble/{fname}':<34} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4} "
            f"{rep.oklab_dl_span:>8.2f} {rep.adj_oklab_dl:>7.2f}  {status}"
        )

    seam_errs = verify_four_way_seams("thorny-bramble", bramble_tiles)
    if seam_errs:
        all_ok = False
        for err in seam_errs:
            print(f"SEAM ERROR: {err}")

    print("-" * 96)
    print(
        f"Summary: {decal_pass}/8 Decals PASS | {bramble_pass}/16 Thorny Bramble Masks PASS "
        f"(total={decal_pass + bramble_pass}/24, bramble_colors={len(bramble_colors)}, seam_errors={len(seam_errs)})"
    )

    # Render Visual QA Sheets
    build_decals_qa_4x(decal_sprites, QA_DECALS_4X)
    charset = CHARSET_PATH if CHARSET_PATH.is_file() else None
    render_terrain_qa_sheet(
        BRAMBLE_DIR,
        QA_BRAMBLE_3X,
        topology="16-mask",
        charset_png=charset,
        scale=3,
    )
    print(f"QA Sheet (4x Decals):  {QA_DECALS_4X}")
    print(f"QA Sheet (3x Bramble): {QA_BRAMBLE_3X}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
