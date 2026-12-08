#!/usr/bin/env python3
"""Wild-Frontier Wave 2 — Batch 6: Dungeon Light Shafts, Iron Gates, Torches, Traps & Floor Decals (16 Assets).

Crafts genuine `object-gen-v2` Carbon 4 Medium pixel art strictly locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255 ONLY, strict 3/4 oblique top-down perspective,
top-left lighting, grounded shadows):

  Light Overlays & Torches (4):
    1. `cave-skylight-beam.png`          (48x64, 3x4) — delicate airy angled sunlit cavern shafts & floor dapple
    2. `shrine-cyan-light-pillar.png`    (32x64, 2x4) — glowing Sheikah cyan sacred light pillar & motes
    3. `dungeon-wall-torch-lit.png`      (16x32, 1x2) — wrought-iron wall sconce holding blazing torch
    4. `dungeon-brazier-bowl.png`        (32x32, 2x2) — stone-and-iron floor fire brazier with coals & flame

  Gates, Locks & Traps (4):
    5. `dungeon-portcullis-closed.png`   (48x48, 3x3) — stone dungeon archway sealed with riveted iron grid
    6. `dungeon-portcullis-open.png`     (48x48, 3x3) — matching 48x48 stone archway with raised iron spikes (walkable!)
    7. `dungeon-key-pedestal.png`        (32x32, 2x2) — carved stone lock pedestal with glowing gold keyhole
    8. `dungeon-pressure-plate-stone.png`(16x16, 1x1) — raised bevelled carved stone dungeon floor switch

  Walkable Cavern & Dungeon Floor Decals (8):
    9. `cave-puddle-shallow.png`         (32x32, 2x2) — reflective cavern dripwater puddle with ripples
   10. `cave-moss-carpet.png`            (32x32, 2x2) — damp bioluminescent blue-green cavern moss patch
   11. `cave-cobweb-corner-nw.png`       (32x32, 2x2) — delicate pale-grey pixel cobweb in NW corner
   12. `cave-cobweb-corner-ne.png`       (32x32, 2x2) — delicate pale-grey pixel cobweb in NE corner
   13. `dungeon-rubble-pile.png`         (32x32, 2x2) — fallen stone masonry bricks, tile shards & dust
   14. `dungeon-bone-pile.png`           (32x16, 2x1) — scattered bleached adventurer/monster bones & ribcage
   15. `dungeon-cracked-floor.png`       (32x32, 2x2) — deep branching floor fracture cracks overlay
   16. `dungeon-iron-grate.png`          (32x32, 2x2) — recessed dark-iron drainage floor grating over pit
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
OUT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "dungeon-fx"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w2_vqa/w2_b6_dungeon_fx_4x.png"
)

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16

# Ordered 4x4 Bayer matrix normalized to [0.0, 1.0) for crisp binary-alpha pixel dithering
BAYER4: tuple[tuple[float, ...], ...] = (
    (0.0 / 16.0, 8.0 / 16.0, 2.0 / 16.0, 10.0 / 16.0),
    (12.0 / 16.0, 4.0 / 16.0, 14.0 / 16.0, 6.0 / 16.0),
    (3.0 / 16.0, 11.0 / 16.0, 1.0 / 16.0, 9.0 / 16.0),
    (15.0 / 16.0, 7.0 / 16.0, 13.0 / 16.0, 5.0 / 16.0),
)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        out[name] = cols
    return out


R = load_ramps()


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), CLEAR)


def px(im: Image.Image, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def hspan(im: Image.Image, y: int, x0: int, x1: int, col: RGBA) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    if 0 <= y < im.height:
        for x in range(max(0, x0), min(im.width - 1, x1) + 1):
            im.putpixel((x, y), col)


def vspan(im: Image.Image, x: int, y0: int, y1: int, col: RGBA) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    if 0 <= x < im.width:
        for y in range(max(0, y0), min(im.height - 1, y1) + 1):
            im.putpixel((x, y), col)


def fill_rect(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(max(0, y0), min(im.height - 1, y1) + 1):
        for x in range(max(0, x0), min(im.width - 1, x1) + 1):
            im.putpixel((x, y), col)


def draw_line(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(im, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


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
# 1. `cave-skylight-beam.png` (48x64, 3x4)
#    Delicate, airy angled sunlit cavern shafts (~18-22% sparse ray coverage):
#    3 distinct thin diagonal golden-cream rays separated by clear dark air
#    channels + scattered floating 1px dust motes + crisp, soft-edged dappled
#    elliptical sunlit highlight patch on the floor. Strictly binary alpha 0|255!
# ==============================================================================
def build_cave_skylight_beam() -> Image.Image:
    im = new_canvas(48, 64)

    c_wht = R["white"][6]       # #fcfaf4 crisp pinpoint glint / dust mote
    c_crm6 = R["cream"][6]      # #faf3dc bright ivory sunlight ray & floor core
    c_crm5 = R["cream"][5]      # #f2e8c4 warm golden-cream ray filament
    c_yel5 = R["yellow"][5]     # #f8eca0 soft pale sunlit gold accent
    c_crm4 = R["cream"][4]      # #e4d6a8 delicate outer cream wisp & floor rim
    c_str5 = R["straw"][5]      # #e4dca4 soft muted pale-gold air wisp
    c_crm3 = R["cream"][3]      # #cdbd92 subtle outer stone dapple edge

    # 1) Three distinct, sleek, parallel 3:1 diagonal golden-cream sun-shafts
    #    (exact 3px-vertical : 1px-right pixel-art rhythm -> zero jag, zero checkerboard mesh,
    #    separated by wide 5-6px completely transparent cavern air channels!).
    def paint_ray_3to1(
        x_at_y0: int,
        y0: int,
        y1: int,
        core_hi: RGBA,
        core_lo: RGBA,
        edge_wisp: RGBA | None = None,
        gap_rows: set[int] | None = None,
    ) -> None:
        gaps = gap_rows or set()
        for y in range(y0, y1 + 1):
            if y in gaps:
                continue
            dy = y - y0
            rx = x_at_y0 + (dy // 3)
            step_in_run = dy % 3
            # Soft fade at top skylight entry and lower merge
            is_tip = (y - y0 < 4) or (y1 - y < 3)
            col = core_lo if (is_tip or step_in_run == 2) else core_hi
            px(im, rx, y, col)
            # Optional delicate companion wisp on middle pixel of every other 3px step
            # (gives the primary central shaft soft 1.5px luminosity without clumping)
            if edge_wisp is not None and not is_tip and step_in_run == 1 and ((dy // 3) % 2 == 0):
                px(im, rx + 1, y, edge_wisp)

    # Ray A (left thin shaft): x=5 at y=6 -> x=20 at y=51 (airy breaks keep it wispy)
    paint_ray_3to1(
        x_at_y0=5,
        y0=6,
        y1=52,
        core_hi=c_crm5,
        core_lo=c_crm4,
        edge_wisp=None,
        gap_rows={11, 21, 22, 34, 45},
    )

    # Ray B (main central sun-shaft): x=12 at y=3 -> x=28 at y=51 (sleek golden-cream core + soft wisp)
    paint_ray_3to1(
        x_at_y0=12,
        y0=3,
        y1=51,
        core_hi=c_crm6,
        core_lo=c_yel5,
        edge_wisp=c_crm4,
        gap_rows={16, 32},
    )
    # Faint secondary filament hugging left side of main Ray B along mid-upper span
    paint_ray_3to1(
        x_at_y0=11,
        y0=7,
        y1=47,
        core_hi=c_crm5,
        core_lo=c_str5,
        edge_wisp=None,
        gap_rows={10, 11, 17, 18, 24, 25, 31, 32, 38, 39, 44},
    )

    # Ray C (right secondary shaft): x=20 at y=5 -> x=35 at y=50
    paint_ray_3to1(
        x_at_y0=20,
        y0=5,
        y1=51,
        core_hi=c_yel5,
        core_lo=c_crm4,
        edge_wisp=None,
        gap_rows={10, 19, 29, 30, 41},
    )

    # 2) Crisp, soft-edged 3/4 elliptical sunlit highlight patch on the cavern floor
    #    Centered at (cx=27.8, cy=54.5, rx=11.8, ry=4.1) where all 3 shafts land!
    spot_cx, spot_cy = 27.8, 54.5
    spot_rx, spot_ry = 11.8, 4.1
    for y in range(50, 60):
        for x in range(15, 42):
            r = math.hypot((x - spot_cx) / spot_rx, (y - spot_cy) / spot_ry)
            if r > 1.04:
                continue

            h = _hash2d(x, y, 523)
            if r <= 0.34:
                # Crisp warm-ivory sunlit center highlight
                col = c_wht if (r < 0.16 or h > 0.68) else c_crm6
                px(im, x, y, col)
            elif r <= 0.60:
                # Warm golden-cream inner pool with subtle dappled flagstone breathing pixels
                if h > 0.14 and not (y == 55 and x in (23, 24)):
                    px(im, x, y, c_crm5 if h > 0.52 else c_yel5)
            elif r <= 0.84:
                # Soft-edged sunlit ellipse rim
                if h > 0.36:
                    px(im, x, y, c_crm4 if h > 0.66 else c_str5)
            else:
                # Delicate dappled outer edge feathering onto surrounding stone
                if h > 0.72:
                    px(im, x, y, c_crm3)

    # 3) Scattered floating 1px sunlit dust motes (strictly isolated 1px glints — 0 neighbors!)
    candidate_motes: tuple[tuple[int, int, RGBA], ...] = (
        (9, 9, c_crm5),
        (16, 8, c_wht),
        (24, 11, c_yel5),
        (4, 14, c_str5),
        (10, 15, c_wht),
        (17, 14, c_crm6),
        (26, 17, c_crm4),
        (8, 21, c_yel5),
        (14, 20, c_wht),
        (21, 21, c_crm5),
        (29, 23, c_str5),
        (11, 27, c_crm6),
        (18, 26, c_wht),
        (24, 28, c_yel5),
        (31, 29, c_crm4),
        (13, 33, c_str5),
        (20, 32, c_wht),
        (27, 34, c_crm6),
        (34, 35, c_crm4),
        (15, 39, c_yel5),
        (22, 38, c_wht),
        (29, 40, c_crm5),
        (36, 41, c_str5),
        (18, 45, c_crm6),
        (25, 44, c_wht),
        (32, 45, c_yel5),
        (38, 47, c_crm4),
    )
    for mx, my, mcol in candidate_motes:
        # Enforce strict 8-neighbor isolation so every mote stays a pure 1px floating speck!
        if all(
            im.getpixel((mx + dx, my + dy))[3] == 0
            for dy in (-1, 0, 1)
            for dx in (-1, 0, 1)
            if 0 <= mx + dx < im.width and 0 <= my + dy < im.height
        ):
            px(im, mx, my, mcol)

    return im


# ==============================================================================
# 2. `shrine-cyan-light-pillar.png` (32x64, 2x4)
#    Vertical glowing Sheikah cyan sacred light pillar with fluted vertical
#    energy streams, concentric sacred floor ring, and rising glowing motes.
#    Strictly binary alpha 0|255!
# ==============================================================================
def build_shrine_cyan_light_pillar() -> Image.Image:
    im = new_canvas(32, 64)

    c_white = R["white"][6]     # #fcfaf4 pure sacred mote core
    c_ice = R["glass"][6]       # #c4e0e4 bright ice-cyan filament
    c_mint = R["teal"][5]       # #a4dcc0 luminous Sheikah aqua-cyan
    c_sky = R["glass"][5]       # #86b8c8 glowing mid sky-cyan
    c_aqua = R["teal"][4]       # #6cbca0 mid sacred teal-cyan
    c_azr = R["glass"][4]       # #5490a8 outer Sheikah azure dither
    c_deep = R["glass"][3]      # #346a86 deep cyan aura edge
    c_cobalt = R["blue"][3]     # #4470b0 outer sacred ring accent

    cx = 15.5
    ring_cy = 54.5

    # 1) Vertical fluted sacred cyan pillar (y=1..55)
    for y in range(1, 56):
        # Smooth flare toward the sacred floor ring (y=40..55) and soft fade at ceiling (y=1..8)
        flare = 1.0 + (0.34 * ((y - 40) / 15.0) ** 1.8 if y > 40 else 0.0)
        half_w = 9.2 * flare
        top_fade = min(1.0, (y / 7.5) ** 0.85)

        for x in range(2, 30):
            u = abs(x - cx) / half_w
            if u > 1.0:
                continue

            # Vertical fluted energy filaments (intense center core + twin outer Sheikah aura ribbons)
            flute = 0.5 + 0.5 * math.cos((x - cx) * 1.25)
            core = math.exp(-((u / 0.36) ** 2))
            density = min(0.86, (0.64 * core + 0.30 * (1.0 - u) * flute) * top_fade)

            # Vertical streaming dither pattern
            b = BAYER4[(y + (x & 1)) & 3][x & 3]
            if density > b + 0.07:
                if u < 0.20:
                    col = c_ice if ((x + y) & 1) == 0 else c_mint
                elif u < 0.44:
                    col = c_sky if (y & 1) == 0 else c_aqua
                elif u < 0.70:
                    col = c_azr
                else:
                    col = c_deep if ((x + y) & 1) == 0 else c_cobalt
                px(im, x, y, col)

    # 2) Sacred Sheikah concentric elliptical floor ring & rune nodes (cx=15.5, cy=54.5)
    outer_rx, outer_ry = 13.8, 6.2
    for y in range(47, 63):
        for x in range(1, 31):
            dx = (x - cx) / outer_rx
            dy = (y - ring_cy) / outer_ry
            r = math.hypot(dx, dy)
            if r > 1.04:
                continue

            b = BAYER4[y & 3][x & 3]
            # Crisp outer sacred glyph ring (0.84 <= r <= 0.98)
            if 0.83 <= r <= 0.98:
                if b < 0.78:
                    col = c_ice if r < 0.91 else c_sky
                    px(im, x, y, col)
            # Secondary inner harmonic ring (0.50 <= r <= 0.63)
            elif 0.50 <= r <= 0.63:
                if b < 0.74:
                    col = c_mint if ((x + y) & 1) == 0 else c_ice
                    px(im, x, y, col)
            # Luminous central energy pool (r < 0.34)
            elif r < 0.34:
                if b < 0.88:
                    col = c_white if r < 0.16 else c_ice
                    px(im, x, y, col)
            # Dithered energy field between rings
            elif r < 0.83:
                if b < 0.32:
                    px(im, x, y, c_azr if r > 0.63 else c_aqua)
            else:
                if b < 0.20:
                    px(im, x, y, c_deep)

    # 4 cardinal Sheikah ring glyph nodes on the outer ellipse
    for nx, ny in ((2, 54), (29, 54), (15, 48), (16, 61)):
        px(im, nx, ny, c_white)
        px(im, nx + (1 if nx < 16 else -1), ny, c_ice)

    # 3) Rising sacred cyan pixel motes & diamond sparkles
    motes = [
        (15, 6, True),
        (11, 13, False),
        (20, 16, True),
        (14, 22, False),
        (18, 28, True),
        (10, 33, False),
        (21, 37, False),
        (15, 41, True),
        (12, 46, False),
        (19, 45, False),
    ]
    for mx, my, is_diamond in motes:
        px(im, mx, my, c_white)
        if is_diamond:
            px(im, mx - 1, my, c_ice)
            px(im, mx + 1, my, c_ice)
            px(im, mx, my - 1, c_mint)
            px(im, mx, my + 1, c_mint)

    return im


# ==============================================================================
# 3. `dungeon-wall-torch-lit.png` (16x32, 1x2)
#    Wrought-iron wall sconce holding a blazing orange-gold dungeon torch in
#    crisp 3/4 oblique perspective with riveted wall plate, cresset ring & sparks.
# ==============================================================================
def build_dungeon_wall_torch_lit() -> Image.Image:
    legend: dict[str, RGBA] = {
        # Cast shadow & forged dark iron sconce
        "s": R["asphalt"][0],   # #1c1a2c subtle wall cast shadow
        "k": R["kuro"][0],      # #14121f deepest forged iron crease (non-black!)
        "i": R["kuro"][1],      # #201e30 dark wrought iron body
        "m": R["steel"][2],     # #484a58 mid forged iron plate
        "l": R["steel"][3],     # #646874 top-left lit iron bevel
        "h": R["steel"][4],     # #848a92 bright iron ring rim
        "r": R["steel"][5],     # #a8aeb0 steel rivet glint
        # Pitch-soaked wooden torch handle & burning coal head
        "w": R["darkwood"][1],  # #22141c charred torch head / shadow
        "b": R["wood"][2],      # #4a2e2c dark oiled wood shaft
        "u": R["wood"][4],      # #7e5536 warm lit wood shaft
        "c": R["cedar"][4],     # #b88e5c sunlit wood shaft edge
        # Blazing multi-tongue dungeon flame
        "e": R["brick"][3],     # #893437 dark ember tip
        "R": R["red"][3],       # #b84434 licking crimson outer flame
        "F": R["red"][4],       # #d86a44 bright red-orange flame tongue
        "o": R["orange"][3],    # #d07a2c rich dungeon orange flame
        "O": R["orange"][4],    # #e8a448 blazing golden-orange body
        "A": R["orange"][5],    # #f6cc7c bright amber-gold inner flame
        "Y": R["yellow"][4],    # #ecd060 hot golden flame heart
        "G": R["yellow"][5],    # #f8eca0 intense white-gold core
        "W": R["cream"][6],     # #faf3dc incandescent core pinpoint
    }
    rows = (
        "................",
        ".......o...R....",
        "......FO...e....",
        "......OYR.......",
        ".....FOYOF......",
        "....RFOAOFR.....",
        "....oOAGAFR.....",
        "...RFOYGYOFR....",
        "...oOAGWGAOo....",
        "...FOYGWGAYF....",
        "....oOYWYOo.....",
        "....RFAAAOe.....",
        ".....ewOwe......",
        "....hlhhhlm.....",
        "....imwwwki.....",
        ".....ikbki......",
        ".....lmmmi......",
        "....rlmmmir.....",
        "....imcubki.....",
        "....imcubkis....",
        "....imhhlkis....",
        "....ilikbkis....",
        "....imlubkis....",
        "....rlmbkir.....",
        ".....immkis.....",
        "......hlki......",
        "......ubks......",
        "......bks.......",
        ".......s........",
        "................",
        "................",
        "................",
    )
    return canvas_from_ascii(rows, legend)


# ==============================================================================
# 4. `dungeon-brazier-bowl.png` (32x32, 2x2)
#    Heavy stone-and-iron floor fire brazier in strict 3/4 oblique top-down view:
#    carved stepped stone plinth, 3 wrought-iron claw legs, riveted cauldron bowl
#    with a wide visible 3/4 elliptical coal bed, glowing embers & roaring flame!
# ==============================================================================
def build_dungeon_brazier_bowl() -> Image.Image:
    im = new_canvas(32, 32)

    # Grounded shadow & dark wrought-iron ramp
    c_shd = R["asphalt"][0]     # #1c1a2c floor contact shadow
    c_k0 = R["kuro"][0]         # #14121f deepest iron shadow / char crevice
    c_k1 = R["kuro"][1]         # #201e30 dark forged iron underside
    c_k2 = R["kuro"][2]         # #2f2e42 shaded iron belly
    c_st1 = R["steel"][1]       # #30303f dark iron bowl curve
    c_st2 = R["steel"][2]       # #484a58 mid forged iron
    c_st3 = R["steel"][3]       # #646874 lit iron plane
    c_st4 = R["steel"][4]       # #848a92 sunlit top-left iron rim bevel
    c_st5 = R["steel"][5]       # #a8aeb0 steel rivet / rim specular

    # Carved dungeon stone pedestal plinth
    c_p0 = R["pavement"][0]     # #2a2640 stone plinth shadow
    c_p1 = R["pavement"][1]     # #403a56 stone vertical riser shade
    c_p2 = R["pavement"][2]     # #5a546c stone mid riser
    c_p3 = R["pavement"][3]     # #767084 stone 3/4 top face
    c_p4 = R["pavement"][4]     # #948e98 sunlit top-left stone bevel
    c_p5 = R["concrete"][4]     # #b0aaa6 stone corner highlight

    # Glowing coal bed & roaring 3-tongue dungeon flame
    c_coal_dk = R["brick"][1]   # #4a2236 dark cooling coal crust
    c_coal_md = R["brick"][2]   # #6b2c2b warm ember crust
    c_red_dk = R["red"][2]      # #8e2a30 deep red coal glow
    c_red = R["red"][3]         # #b84434 crimson coal / outer flame tongue
    c_red_hi = R["red"][4]      # #d86a44 bright red-orange flame lick
    c_org_dk = R["orange"][2]   # #a85420 dark amber flame edge
    c_org = R["orange"][3]      # #d07a2c rich blazing orange
    c_org_hi = R["orange"][4]   # #e8a448 hot golden-orange body
    c_amb = R["orange"][5]      # #f6cc7c luminous amber inner flame
    c_yel = R["yellow"][4]      # #ecd060 bright gold flame heart
    c_yel_hi = R["yellow"][5]   # #f8eca0 intense white-gold core
    c_wht = R["cream"][6]       # #faf3dc white-hot coal/flame center

    cx = 15.5

    # 1) Grounded elliptical floor shadow (cy=27.0, rx=12.5, ry=3.6)
    for y in range(23, 31):
        for x in range(3, 29):
            r = math.hypot((x - cx) / 12.5, (y - 27.2) / 3.5)
            if r <= 1.0:
                px(im, x, y, c_k0 if r < 0.72 else c_shd)

    # 2) Stepped octagonal stone pedestal plinth (y=22..28, x=6..25)
    # 3/4 top surface of stone base (y=22..25)
    hspan(im, 22, 8, 23, c_p4)
    px(im, 8, 22, c_p5)
    hspan(im, 23, 7, 24, c_p3)
    px(im, 7, 23, c_p4)
    px(im, 8, 23, c_p4)
    hspan(im, 24, 6, 25, c_p3)
    px(im, 6, 24, c_p4)
    px(im, 25, 24, c_p2)
    # Front stone bevel & vertical riser (y=25..28)
    hspan(im, 25, 6, 25, c_p4)
    hspan(im, 25, 19, 25, c_p2)
    hspan(im, 26, 6, 25, c_p2)
    hspan(im, 26, 18, 25, c_p1)
    hspan(im, 27, 6, 25, c_p1)
    hspan(im, 27, 16, 25, c_p0)
    hspan(im, 28, 7, 24, c_k0)
    # Stone mortar block joints on front riser
    vspan(im, 12, 26, 27, c_p0)
    vspan(im, 19, 26, 27, c_k0)

    # 3) Heavy cauldron iron belly (y=15..23)
    for y in range(15, 24):
        t = (y - 15) / 8.0
        half_w = 11.2 * math.sqrt(max(0.18, 1.0 - 0.62 * (t ** 1.65)))
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, half_w)
            if x == x0 or x == x1 or y == 23:
                col = c_k0
            elif y in (18, 19):
                # Decorative riveted iron girth band around cauldron waist
                col = c_st4 if nx < -0.35 else (c_st3 if nx < 0.2 else (c_st2 if nx < 0.65 else c_k1))
            else:
                # Top-left lit curved iron cauldron belly + subtle warm bounce on upper rim
                col = c_st3 if nx < -0.45 else (c_st2 if nx < 0.1 else (c_st1 if nx < 0.55 else c_k1))
                if y >= 21:
                    col = c_k1 if nx > -0.2 else c_k2
            px(im, x, y, col)

    # Bright steel rivets along the iron girth band (y=18)
    for rx in (7, 11, 15, 20, 24):
        px(im, rx, 18, c_st5 if rx <= 15 else c_st3)
        px(im, rx, 19, c_k1)

    # 3 wrought-iron claw legs gripping cauldron sides down onto stone plinth (left, center-front, right)
    # Left claw leg
    for lx, ly, lc in (
        (5, 17, c_st4), (4, 18, c_st4), (4, 19, c_st3), (5, 19, c_k1),
        (4, 20, c_st3), (5, 20, c_k1), (5, 21, c_st3), (6, 21, c_k1),
        (5, 22, c_st4), (6, 22, c_st2), (5, 23, c_st3), (6, 23, c_k0),
    ):
        px(im, lx, ly, lc)
    # Right claw leg
    for lx, ly, lc in (
        (26, 17, c_st2), (27, 18, c_st2), (27, 19, c_st1), (26, 19, c_k0),
        (27, 20, c_st1), (26, 20, c_k0), (26, 21, c_st2), (25, 21, c_k0),
        (26, 22, c_st2), (25, 22, c_k1), (26, 23, c_k1), (25, 23, c_k0),
    ):
        px(im, lx, ly, lc)
    # Center-front forged iron claw strut (x=14..17, y=20..25)
    for y in range(20, 26):
        px(im, 14, y, c_st3 if y < 24 else c_st4)
        px(im, 15, y, c_st4 if y in (20, 24) else c_st3)
        px(im, 16, y, c_st2)
        px(im, 17, y, c_k0)

    # 4) Wide 3/4 elliptical iron cauldron rim & glowing coal bed (cy=14.0, rx=11.8, ry=4.6)
    rim_cy = 14.0
    for y in range(9, 20):
        for x in range(3, 29):
            r_out = math.hypot((x - cx) / 11.8, (y - rim_cy) / 4.6)
            r_in = math.hypot((x - cx) / 9.4, (y - (rim_cy + 0.2)) / 3.2)
            if r_out > 1.0:
                continue
            if r_in > 1.0:
                # Thick bevelled 3/4 iron lip
                if r_out > 0.90:
                    col = c_k1 if (y < rim_cy and x < cx) else c_k0
                elif y <= rim_cy - 0.5:
                    # Back inner lip illuminated warmly by fire!
                    col = c_org_dk if abs(x - cx) < 5.5 else (c_st4 if x < cx else c_st3)
                else:
                    # Front 3/4 top rim bevel catching top-left light + firelight glint
                    col = c_st5 if (x < cx - 2 and r_in < 1.15) else (c_st4 if x < cx + 3 else c_st2)
                px(im, x, y, col)
            else:
                # Glowing bed of dark coals & incandescent embers inside the 3/4 bowl!
                h = _hash2d(x, y, 607)
                if r_in < 0.42:
                    col = c_yel if h > 0.55 else (c_org_hi if h > 0.2 else c_red_hi)
                elif r_in < 0.76:
                    col = c_org if h > 0.62 else (c_red if h > 0.28 else c_coal_md)
                else:
                    col = c_red_dk if h > 0.55 else (c_coal_dk if h > 0.22 else c_k0)
                px(im, x, y, col)

    # 5) Roaring multi-tongued dungeon fire rising from the center of the coal bed (y=1..15)
    flame_legend: dict[str, RGBA] = {
        "e": c_coal_md,
        "r": c_red,
        "R": c_red_hi,
        "o": c_org,
        "O": c_org_hi,
        "A": c_amb,
        "Y": c_yel,
        "G": c_yel_hi,
        "W": c_wht,
    }
    flame_rows = (
        ".......o....r.....",  # y=1
        "......Ro...Ro.....",  # y=2
        "......OR...OYr....",  # y=3
        "..r..rOYr.rOYR....",  # y=4
        ".Ro..ROAOrROAOr...",  # y=5
        ".ORr.OAGAOoAGAOr..",  # y=6
        ".rOYROYGWOAYGYOR..",  # y=7
        "..OAOAGWGAAGWGAOr.",  # y=8
        ".rOAGYGWGYGWGYGAOr",  # y=9
        ".ROYGWGWGYGWGWGYOR",  # y=10
        "..oAGWGWGYGWGWGAo.",  # y=11
        "..rOYGWGWGWGWGYOr.",  # y=12
        "...oOAGYGWGYGAOo..",  # y=13
        "....rOOAYGYAOOrr..",  # y=14
    )
    for fy, row in enumerate(flame_rows, start=1):
        for fx_off, ch in enumerate(row):
            if ch != ".":
                px(im, 7 + fx_off, fy, flame_legend[ch])

    return im


# ==============================================================================
# Shared 48x48 Outer Carved Stone Dungeon Archway Builder
# Locked 1:1 pixel-for-pixel identical across BOTH `dungeon-portcullis-closed.png`
# (48x48) and `dungeon-portcullis-open.png` (48x48):
#   - 5px-deep 3/4 oblique stone top slab (y=1..5: bright top-left bevel + weathered ashlar)
#   - Crisp 1px overhanging front lip (y=6) + carved ashlar lintel & keystone (y=7..14)
#   - 2px under-lintel cast shadow (y=15..16)
#   - Sturdy grounded masonry side piers (x=2..11 and x=36..45, outward plinths x=1..11 & x=36..46)
#   - Clean 24px wide (x=12..35) x 30px tall (y=17..46, +y=47 base) archway opening!
# ==============================================================================
def _build_dungeon_archway_frame() -> Image.Image:
    im = new_canvas(48, 48)

    c_shd = R["asphalt"][0]     # #1c1a2c floor contact shadow
    c_k0 = R["kuro"][0]         # #14121f deep mortar / cast shadow
    c_k1 = R["kuro"][1]         # #201e30 dark stone contour / soffit shadow
    c_p0 = R["pavement"][0]     # #2a2640 deep shaded stone / mortar groove
    c_p1 = R["pavement"][1]     # #403a56 dark dressed dungeon ashlar
    c_p2 = R["pavement"][2]     # #5a546c mid shaded ashlar block
    c_p3 = R["pavement"][3]     # #767084 standard lit front stone face
    c_p4 = R["pavement"][4]     # #948e98 sunlit 3/4 top stone slab
    c_p5 = R["pavement"][5]     # #b2aca8 bright top-left stone bevel & front lip
    c_c5 = R["concrete"][5]     # #cdc8ba crisp keystone top-left crest glint
    c_m1 = R["moss"][1]         # #3a4526 damp dungeon moss crevice
    c_m2 = R["moss"][2]         # #566432 mossy stone highlight tuck

    # 1) Back-edge stone contour (y=0) + 5px-deep 3/4 Oblique Stone Top Slab (y=1..5, x=1..46)
    hspan(im, 0, 2, 45, c_k1)
    for y in range(1, 6):
        slab_col = c_p5 if y == 1 else (c_p4 if y <= 3 else c_p3)
        hspan(im, y, 2, 45, slab_col)
        px(im, 1, y, c_k1)
        px(im, 2, y, c_p5 if y <= 4 else c_p4)  # bright west top-left bevel
        px(im, 45, y, c_p2)                     # shaded east slab edge
        px(im, 46, y, c_k0)

    # Weathered ashlar block joints & subtle stone grain across the 5px 3/4 top slab
    for jx in (10, 19, 28, 37):
        vspan(im, jx, 1, 5, c_p2 if jx < 30 else c_p1)
        if jx not in (19, 28):
            vspan(im, jx + 1, 1, 4, c_p5 if jx < 28 else c_p4)
    hspan(im, 3, 3, 18, c_p2)
    hspan(im, 4, 3, 9, c_p4)
    hspan(im, 3, 29, 44, c_p2)
    # Subtle weathered chips & moss flecks on top slab
    for wx, wy, wc in ((6, 2, c_p3), (14, 4, c_p2), (33, 2, c_p3), (41, 4, c_p2), (8, 5, c_m2), (39, 2, c_m1)):
        px(im, wx, wy, wc)

    # Raised central keystone crown on 3/4 top slab (x=19..28, y=0..5)
    fill_rect(im, 20, 1, 27, 5, c_p4)
    hspan(im, 0, 19, 28, c_k1)
    hspan(im, 1, 20, 27, c_c5)
    px(im, 20, 2, c_c5)
    vspan(im, 19, 1, 5, c_k1)
    vspan(im, 28, 1, 5, c_k0)

    # 2) Crisp 1px Overhanging Front Lip (y=6, x=1..46)
    hspan(im, 6, 2, 34, c_p5)
    hspan(im, 6, 35, 45, c_p4)
    hspan(im, 6, 20, 27, c_c5)
    px(im, 1, 6, c_k1)
    px(im, 46, 6, c_k0)

    # 3) Sturdy Carved Ashlar Front Lintel Beam & Trapezoidal Keystone (y=7..14, x=2..45)
    # Upper cornice step shadow right under the 1px overhanging front lip (y=7)
    hspan(im, 7, 2, 45, c_p1)
    px(im, 2, 7, c_k1)
    px(im, 45, 7, c_k0)

    # Dressed weathered lintel blocks (y=8..13)
    for y in range(8, 14):
        hspan(im, y, 3, 18, c_p3)
        hspan(im, y, 29, 44, c_p2)
        px(im, 2, y, c_k1)
        px(im, 3, y, c_p4)   # top-left lit west lintel quoin bevel
        px(im, 44, y, c_p1)  # shaded east lintel quoin bevel
        px(im, 45, y, c_k0)

    # Lintel block joints: horizontal course over outer pier headers + radial voussoir seams
    hspan(im, 11, 3, 11, c_p0)
    hspan(im, 12, 3, 10, c_p4)
    hspan(im, 11, 36, 44, c_p0)
    hspan(im, 12, 37, 43, c_p3)
    vspan(im, 11, 8, 13, c_p0)
    vspan(im, 12, 8, 13, c_p4)
    vspan(im, 36, 8, 13, c_p0)
    vspan(im, 37, 8, 13, c_p3)
    # Angled arch voussoir joints leaning inward toward central keystone
    draw_line(im, 15, 8, 16, 13, c_p0)
    draw_line(im, 16, 8, 17, 13, c_p4)
    draw_line(im, 32, 8, 31, 13, c_p0)
    draw_line(im, 33, 8, 32, 13, c_p3)
    # Weathered stone nicks on lintel fascia
    for wx, wy, wc in ((6, 9, c_p2), (7, 9, c_p2), (13, 12, c_p2), (40, 9, c_p1), (39, 13, c_m1)):
        px(im, wx, wy, wc)

    # Crisp 1px lower lintel architrave molding (y=14, x=2..45)
    hspan(im, 14, 3, 19, c_p4)
    hspan(im, 14, 28, 44, c_p3)
    px(im, 2, 14, c_k1)
    px(im, 44, 14, c_p1)
    px(im, 45, 14, c_k0)

    # Protruding carved trapezoidal central keystone across front lintel (y=7..14, x=19..28 -> 20..27)
    for ky in range(7, 15):
        kx0 = 19 if ky <= 10 else 20
        kx1 = 28 if ky <= 10 else 27
        k_fill = c_p4 if ky <= 9 else (c_p3 if ky <= 13 else c_p2)
        hspan(im, ky, kx0, kx1, k_fill)
        px(im, kx0, ky, c_k1)
        px(im, kx0 + 1, ky, c_p5 if ky <= 11 else c_p4)
        px(im, kx1 - 1, ky, c_p2 if ky <= 11 else c_p1)
        px(im, kx1, ky, c_k0)
    # Carved inner keystone relief boss
    hspan(im, 9, 22, 25, c_p5)
    hspan(im, 12, 22, 25, c_p1)

    # 4) 2px Under-Lintel Cast Shadow (y=15..16) across both pier tops and archway soffit!
    # Pier top cast shadow (x=2..11 and x=36..45)
    for sx0, sx1 in ((2, 11), (36, 45)):
        hspan(im, 15, sx0, sx1, c_k0)
        hspan(im, 16, sx0, sx1, c_p0)
        px(im, sx0, 16, c_k1)
        px(im, sx1, 16, c_k0)
    # Archway soffit 2px under-lintel cast shadow (x=12..35, y=15..16) + subtle corner corbel tucks
    hspan(im, 15, 12, 35, c_k0)
    hspan(im, 16, 12, 35, c_k1)
    px(im, 12, 16, c_k0)
    px(im, 13, 16, c_p0)
    px(im, 34, 16, c_p0)
    px(im, 35, 16, c_k0)

    # 5) Sturdy Grounded Masonry Side Piers: Left (x=2..11) & Right (x=36..45), y=17..46
    #    Leaves an exact 24px wide (x=12..35) x 30px tall (y=17..46) central archway opening!
    pier_y0 = 17
    plinth_y0 = 42
    pier_bot = 46

    for side_x0, side_x1, is_left in ((2, 11, True), (36, 45, False)):
        base_face = c_p3 if is_left else c_p2
        hi_bevel = c_p4 if is_left else c_p3
        top_glint = c_p5 if is_left else c_p4
        fill_rect(im, side_x0, pier_y0, side_x1, plinth_y0 - 1, base_face)

        # Left & right vertical pier contours + 3/4 top-left lighting on jambs!
        # Note: Top-left light illuminates outer-left of left pier (x=3) AND inner-left jamb of right pier (x=37)!
        vspan(im, side_x0, pier_y0, plinth_y0 - 1, c_k1)
        vspan(im, side_x0 + 1, pier_y0, plinth_y0 - 1, c_p4)
        vspan(im, side_x1 - 1, pier_y0, plinth_y0 - 1, c_p1)
        vspan(im, side_x1, pier_y0, plinth_y0 - 1, c_k0)

        # 5 dressed ashlar masonry courses (5px each: y=17..21, 22..26, 27..31, 32..36, 37..41)
        for course_idx, cy in enumerate(range(pier_y0, plinth_y0, 5)):
            if cy > pier_y0:
                hspan(im, cy, side_x0 + 1, side_x1 - 1, c_p0)
                hspan(im, cy + 1, side_x0 + 1, side_x1 - 2, hi_bevel)
                px(im, side_x0 + 1, cy + 1, top_glint)
            # Alternating staggered vertical block joints
            jx = (side_x0 + 5) if (course_idx % 2 == 0) else (side_x0 + 3 if is_left else side_x0 + 6)
            y_top = cy + (1 if cy > pier_y0 else 0)
            vspan(im, jx, y_top, min(plinth_y0 - 1, cy + 4), c_p0)
            vspan(im, jx + 1, y_top, min(plinth_y0 - 1, cy + 4), hi_bevel)

        # Weathered surface pits & damp moss tucks on piers
        if is_left:
            for wx, wy, wc in ((5, 19, c_p2), (8, 25, c_p2), (4, 30, c_p2), (7, 35, c_p1), (4, 40, c_m2), (9, 41, c_m1)):
                px(im, wx, wy, wc)
        else:
            for wx, wy, wc in ((39, 20, c_p1), (42, 25, c_p1), (38, 34, c_p3), (41, 35, c_p1), (38, 41, c_m1), (43, 40, c_m2)):
                px(im, wx, wy, wc)

        # Grounded stepped stone plinth base (y=42..46): widens 1px OUTWARD only (x=1..11 and x=36..46)
        # so inner jambs stay strictly at x=11 and x=36, preserving the full 24px (x=12..35) opening!
        px0 = side_x0 - 1 if is_left else side_x0
        px1 = side_x1 if is_left else side_x1 + 1
        hspan(im, plinth_y0, px0 + 1, px1 - 1, c_p5 if is_left else c_p4)
        px(im, px0, plinth_y0, c_k1)
        px(im, px1, plinth_y0, c_k0)

        fill_rect(im, px0 + 1, plinth_y0 + 1, px1 - 1, pier_bot - 1, c_p2 if is_left else c_p1)
        hspan(im, plinth_y0 + 1, px0 + 1, px1 - 2, c_p3 if is_left else c_p2)
        vspan(im, px0, plinth_y0 + 1, pier_bot, c_k1)
        vspan(im, px0 + 1, plinth_y0 + 1, pier_bot - 1, c_p4 if is_left else c_p3)
        vspan(im, px1 - 1, plinth_y0 + 1, pier_bot - 1, c_p1 if is_left else c_p0)
        vspan(im, px1, plinth_y0 + 1, pier_bot, c_k0)
        vspan(im, (px0 + px1) // 2, plinth_y0 + 1, pier_bot - 1, c_p0)
        hspan(im, pier_bot, px0, px1, c_k0)

        # Damp moss tucked along grounded plinth foot + 1px grounded floor contact shadow (y=47)
        px(im, px0 + 2, pier_bot - 1, c_m2 if is_left else c_m1)
        px(im, px1 - 2, pier_bot - 1, c_m1)
        hspan(im, 47, px0, px1, c_shd)

    return im


# ==============================================================================
# 5. `dungeon-portcullis-closed.png` (48x48, 3x3)
#    Outer 48x48 carved stone archway locked 1:1 with `open`; heavy riveted
#    dark-iron grid bars fill the full 24x30px archway (x=12..35, y=17..46)
#    cleanly down to a grounded stone threshold & sill shadow (y=45..47).
# ==============================================================================
def build_dungeon_portcullis_closed() -> Image.Image:
    im = _build_dungeon_archway_frame()

    c_shd = R["asphalt"][0]     # #1c1a2c grounded sill contact shadow
    c_k0 = R["kuro"][0]         # #14121f deepest forged iron shadow
    c_k1 = R["kuro"][1]         # #201e30 dark wrought iron bar/strap
    c_st1 = R["steel"][1]       # #30303f shaded lower iron bar
    c_st2 = R["steel"][2]       # #484a58 mid forged iron
    c_st3 = R["steel"][3]       # #646874 lit iron strap bevel
    c_st4 = R["steel"][4]       # #848a92 sunlit vertical iron bar bevel
    c_st5 = R["steel"][5]       # #a8aeb0 bright steel rivet glint
    c_p1 = R["pavement"][1]     # #403a56 recessed stone sill shade
    c_p2 = R["pavement"][2]     # #5a546c recessed stone sill lip

    # Grounded stone threshold sill & sill cast shadow across x=12..35 (y=45..47)
    hspan(im, 45, 12, 35, c_p2)
    hspan(im, 46, 12, 35, c_p1)
    hspan(im, 46, 13, 34, c_k0)  # deep portcullis iron-to-sill socket shadow
    hspan(im, 47, 12, 35, c_shd)

    # 3 heavy riveted horizontal wrought-iron cross-straps across the 24px opening (x=12..35)
    cross_ys = (21, 29, 37)
    for cy in cross_ys:
        hspan(im, cy, 12, 35, c_st3)
        hspan(im, cy + 1, 12, 35, c_k1)
        hspan(im, cy + 2, 12, 35, c_k0)

    # 4 symmetric 3px-wide heavy vertical forged iron bars filling y=17..45:
    # Gaps: 12..13 (2px) | 14..16 (3px) | 17..19 (3px) | 20..22 (3px) | 23..24 (2px)
    #       | 25..27 (3px) | 28..30 (3px) | 31..33 (3px) | 34..35 (2px)
    bar_xs = (14, 20, 25, 31)
    for bx in bar_xs:
        for y in range(17, 44):
            px(im, bx, y, c_st4 if y < 40 else c_st3)
            px(im, bx + 1, y, c_st2 if y < 40 else c_st1)
            px(im, bx + 2, y, c_k0)
        # Tapered forged iron spike tips seating cleanly into the y=45..46 sill shadow
        px(im, bx, 44, c_st3)
        px(im, bx + 1, 44, c_st2)
        px(im, bx + 2, 44, c_k0)
        px(im, bx + 1, 45, c_k0)

    # Bright forged steel rivets at every bar-and-strap intersection
    for cy in cross_ys:
        for bx in bar_xs:
            px(im, bx + 1, cy + 1, c_st5)

    return im


# ==============================================================================
# 6. `dungeon-portcullis-open.png` (48x48, 3x3)
#    Upgraded from 48x32 to full 48x48 with outer carved stone archway locked
#    1:1 pixel-for-pixel identical to `closed`! Only the bottom 4px (y=17..20)
#    of raised iron portcullis spikes peek neatly under the top lintel, leaving
#    27px (y=21..47) x 24px (x=12..35) 100% transparent walkable clearance!
# ==============================================================================
def build_dungeon_portcullis_open() -> Image.Image:
    im = _build_dungeon_archway_frame()

    c_k0 = R["kuro"][0]         # #14121f deepest forged iron shadow
    c_k1 = R["kuro"][1]         # #201e30 dark wrought iron strap
    c_st2 = R["steel"][2]       # #484a58 mid forged iron
    c_st3 = R["steel"][3]       # #646874 lit iron bevel
    c_st4 = R["steel"][4]       # #848a92 sunlit spike shoulder
    c_st5 = R["steel"][5]       # #a8aeb0 steel rivet glint

    # Bottom 4px (y=17..20) of raised portcullis peeking directly beneath y=16 lintel shadow:
    # y=17: raised lower horizontal iron cross-strap tucked under the soffit
    hspan(im, 17, 12, 35, c_k1)
    hspan(im, 17, 13, 34, c_st2)

    # y=18..20: 4 symmetric forged iron spike teeth aligned 1:1 with `closed` bar columns
    bar_xs = (14, 20, 25, 31)
    for bx in bar_xs:
        px(im, bx, 17, c_st3)
        px(im, bx + 1, 17, c_st5)  # rivet glint on raised strap
        px(im, bx + 2, 17, c_k0)
        # Spike shoulder (y=18)
        px(im, bx, 18, c_st4)
        px(im, bx + 1, 18, c_st2)
        px(im, bx + 2, 18, c_k0)
        # Tapered spike bevel (y=19)
        px(im, bx, 19, c_k1)
        px(im, bx + 1, 19, c_st4)
        px(im, bx + 2, 19, c_k0)
        # Sharp 1px forged iron point (y=20)
        px(im, bx + 1, 20, c_k0)

    # Enforce 100% completely transparent walkable clearance across x=12..35, y=21..47 (24px x 27px!)
    for y in range(21, 48):
        for x in range(12, 36):
            px(im, x, y, CLEAR)

    return im


# ==============================================================================
# 7. `dungeon-key-pedestal.png` (32x32, 2x2)
#    Ancient carved dungeon stone lock pedestal with a deep 9px 3/4 top altar
#    tablet inlaid with golden runes & a glowing golden keyhole escutcheon on front!
# ==============================================================================
def build_dungeon_key_pedestal() -> Image.Image:
    im = new_canvas(32, 32)

    c_shd = R["asphalt"][0]     # #1c1a2c floor contact shadow
    c_k0 = R["kuro"][0]         # #14121f keyhole bore / deepest recess
    c_k1 = R["kuro"][1]         # #201e30 dark carved stone contour
    c_p0 = R["pavement"][0]     # #2a2640 deep stone groove
    c_p1 = R["pavement"][1]     # #403a56 shaded stone riser
    c_p2 = R["pavement"][2]     # #5a546c mid carved stone
    c_p3 = R["pavement"][3]     # #767084 lit stone pillar face
    c_p4 = R["pavement"][4]     # #948e98 sunlit 3/4 top altar plane
    c_p5 = R["pavement"][5]     # #b2aca8 top-left bevel highlight
    c_c5 = R["concrete"][5]     # #cdc8ba crisp NW stone corner glint

    # Sacred glowing dungeon-gold lock inlay ramp
    c_g_dk = R["yellow"][1]     # #7a5420 dark bronze-gold bevel
    c_g_brz = R["yellow"][2]    # #aa8024 antique bronze-gold trim
    c_g_md = R["yellow"][3]     # #d4ac38 warm dungeon gold
    c_g_hi = R["yellow"][4]     # #ecd060 glowing golden lock plate
    c_g_glw = R["yellow"][5]    # #f8eca0 radiant golden keyhole rim
    c_g_wht = R["cream"][6]     # #faf3dc sacred golden glint
    c_moss = R["moss"][2]       # #566432 ancient moss tuck

    # 1) Grounded base shadow (x=5..27, y=27..30)
    fill_rect(im, 6, 28, 26, 30, c_shd)
    hspan(im, 29, 5, 27, c_shd)
    hspan(im, 28, 6, 25, c_k0)

    # 2) Stepped Carved Stone Plinth Base (x=6..25, y=23..28)
    # 3/4 top ledge of plinth (y=23..24)
    hspan(im, 23, 7, 24, c_k1)
    hspan(im, 24, 6, 25, c_p4)
    px(im, 6, 24, c_k1)
    px(im, 7, 24, c_p5)
    px(im, 25, 24, c_k0)
    # Front riser of plinth (y=25..28)
    fill_rect(im, 7, 25, 24, 27, c_p2)
    hspan(im, 25, 7, 24, c_p3)
    vspan(im, 6, 25, 28, c_k1)
    vspan(im, 7, 25, 27, c_p4)
    vspan(im, 24, 25, 27, c_p1)
    vspan(im, 25, 25, 28, c_k0)
    hspan(im, 28, 6, 25, c_k0)
    # Plinth carved corner steps & moss flecks
    vspan(im, 11, 26, 27, c_p0)
    vspan(im, 20, 26, 27, c_p0)
    px(im, 8, 27, c_moss)
    px(im, 23, 27, c_moss)

    # 3) Fluted Stone Pillar Body (x=8..23, y=14..23)
    fill_rect(im, 8, 14, 23, 23, c_p2)
    vspan(im, 8, 14, 23, c_k1)
    vspan(im, 9, 15, 23, c_p3)
    vspan(im, 10, 15, 23, c_p0)  # Left vertical flute groove
    vspan(im, 21, 15, 23, c_p0)  # Right vertical flute groove
    vspan(im, 22, 15, 23, c_p1)
    vspan(im, 23, 14, 23, c_k0)
    hspan(im, 14, 9, 22, c_k0)   # Crisp undercut eave shadow below altar cap!

    # 4) Glowing Golden Escutcheon & Classic Boss-Keyhole Slot on Front Face (x=12..19, y=15..23)
    fill_rect(im, 12, 15, 19, 22, c_g_md)
    # Ornate bevelled gold shield border
    hspan(im, 15, 12, 19, c_g_glw)
    vspan(im, 12, 15, 22, c_g_hi)
    vspan(im, 19, 15, 22, c_g_dk)
    hspan(im, 22, 12, 19, c_g_dk)
    px(im, 12, 15, c_g_wht)      # Top-left golden specular glint!
    px(im, 12, 22, c_p1)         # Chamfered shield bottom corners
    px(im, 19, 22, c_p1)
    hspan(im, 23, 13, 18, c_g_dk)

    # Radiant inner golden halo around keyhole bore
    fill_rect(im, 13, 16, 18, 21, c_g_hi)
    hspan(im, 16, 14, 17, c_g_glw)
    px(im, 13, 17, c_g_glw)
    px(im, 18, 17, c_g_glw)

    # Classic keyhole silhouette: round upper bore (y=16..18, x=15..16) + flared ward slot (y=19..21)
    fill_rect(im, 15, 16, 16, 18, c_k0)
    px(im, 14, 17, c_k0)
    px(im, 17, 17, c_k0)
    fill_rect(im, 15, 19, 16, 21, c_k0)
    # Glowing gold inner keyhole bevel catchlight
    px(im, 17, 18, c_g_wht)
    px(im, 17, 20, c_g_glw)
    px(im, 14, 20, c_g_glw)

    # 5) Deep 3/4 Top Carved Stone Altar Capital (x=6..25, y=3..13 — 9px visible top plane!)
    hspan(im, 3, 7, 24, c_k1)
    fill_rect(im, 7, 4, 24, 11, c_p4)
    vspan(im, 6, 4, 13, c_k1)
    vspan(im, 25, 4, 13, c_k0)
    # Sunlit top-left stone rim bevel
    hspan(im, 4, 7, 24, c_p5)
    vspan(im, 7, 4, 11, c_p5)
    px(im, 7, 4, c_c5)
    vspan(im, 24, 5, 11, c_p3)

    # Inlaid Golden Sacred Lock Frame & Top Slot Groove on the 3/4 Altar Top (x=9..22, y=5..10)
    hspan(im, 5, 9, 22, c_g_brz)
    hspan(im, 10, 9, 22, c_g_hi)
    vspan(im, 9, 5, 10, c_g_brz)
    vspan(im, 22, 5, 10, c_g_hi)
    px(im, 9, 5, c_g_hi)
    px(im, 22, 10, c_g_glw)
    # Central top golden seal & mechanism slot connecting to front keyhole
    fill_rect(im, 13, 6, 18, 9, c_g_md)
    hspan(im, 6, 13, 18, c_g_glw)
    fill_rect(im, 15, 7, 16, 8, c_k0)  # Upper mechanism pin slot
    vspan(im, 15, 9, 11, c_g_glw)
    vspan(im, 16, 9, 11, c_g_brz)

    # Front overhanging stone capital eave (y=12..13, 2px thick bevelled overhang)
    hspan(im, 12, 7, 24, c_p5)
    px(im, 24, 12, c_p3)
    hspan(im, 13, 7, 24, c_p2)
    # Golden channel continuing over front lip into the escutcheon!
    px(im, 15, 12, c_g_wht)
    px(im, 16, 12, c_g_hi)
    px(im, 15, 13, c_g_hi)
    px(im, 16, 13, c_g_md)

    return im


# ==============================================================================
# 8. `dungeon-pressure-plate-stone.png` (16x16, 1x1)
#    Raised bevelled carved stone dungeon floor switch tile in strict 3/4 view:
#    sunken floor mechanism trench, 9px 3/4 top carved switch face with bronze
#    corner pins & engraved diamond rune, and 3px raised front stone riser!
# ==============================================================================
def build_dungeon_pressure_plate_stone() -> Image.Image:
    legend: dict[str, RGBA] = {
        "k": R["kuro"][0],      # #14121f recessed floor mechanism socket gap
        "d": R["kuro"][1],      # #201e30 deep switch rim shadow
        "s": R["pavement"][0],  # #2a2640 engraved rune groove / dark riser
        "r": R["pavement"][1],  # #403a56 shaded 3/4 front stone riser
        "m": R["pavement"][2],  # #5a546c mid front stone riser / east bevel
        "f": R["pavement"][3],  # #767084 carved stone 3/4 top switch face
        "l": R["pavement"][4],  # #948e98 lit top stone plane
        "h": R["pavement"][5],  # #b2aca8 sunlit top-left stone bevel
        "C": R["concrete"][5],  # #cdc8ba crisp NW corner highlight
        "g": R["yellow"][2],    # #aa8024 antique bronze corner pin shade
        "G": R["yellow"][4],    # #ecd060 glinting bronze switch pin / rune center
    }
    rows = (
        "................",
        "..dddddddddddd..",
        ".dChhhhhhhhhhmd.",
        ".dhGllllllllgmd.",
        ".dhlfffslffflmd.",
        ".dhlffslsffflmd.",
        ".dhlfslGlsfflmd.",
        ".dhlffslsffflmd.",
        ".dhlfffslffflmd.",
        ".dhgffffffffgmd.",
        ".dhlhhhhhhhhmmd.",
        ".dmmmmmmmmmmmrd.",
        ".drrrrrrrrrrrrsk",
        ".dsssssssssssskk",
        "..kkkkkkkkkkkk..",
        "................",
    )
    return canvas_from_ascii(rows, legend)


# ==============================================================================
# 9. `cave-puddle-shallow.png` (32x32, 2x2)
#    Reflective cavern dripwater puddle with organic multi-lobed shoreline,
#    darkened wet-stone edge, deep reflective cavern water & cyan/white ripples!
# ==============================================================================
def build_cave_puddle_shallow() -> Image.Image:
    im = new_canvas(32, 32)

    c_wet_out = R["asphalt"][1] # #2a2838 damp darkened cavern stone outer rim
    c_wet_in = R["kawara"][0]   # #1b1a33 wet inner shore ring
    c_dp0 = R["glass"][0]       # #0e1630 deepest cavern ceiling reflection
    c_dp1 = R["glass"][1]       # #162a4a deep cold cavern water
    c_mid = R["glass"][2]       # #224868 mid reflective puddle blue
    c_lit = R["glass"][3]       # #346a86 lighter water gradient toward SE
    c_rip1 = R["glass"][4]      # #5490a8 outer dripwater ripple ring
    c_rip2 = R["glass"][5]      # #86b8c8 bright cyan inner ripple
    c_spec = R["glass"][6]      # #c4e0e4 ice-cyan specular highlight
    c_glint = R["white"][6]     # #fcfaf4 crisp ceiling drip pinpoint glint

    # Two overlapping organic lobes (main puddle + smaller SW splash lobe) + 1 tiny SE droplet
    for y in range(2, 30):
        for x in range(2, 30):
            ang1 = math.atan2(y - 15.0, x - 16.5)
            wob1 = 0.12 * math.sin(ang1 * 3.0 + 0.5) + 0.08 * math.cos(ang1 * 5.0 - 0.9)
            d1 = math.hypot((x - 16.5) / 11.8, (y - 15.0) / 8.8) + wob1

            d2 = math.hypot((x - 8.5) / 5.4, (y - 20.5) / 4.0)
            # Smooth union of main pool & SW lobe
            r = min(d1, d2) - (0.08 if (d1 < 1.15 and d2 < 1.15) else 0.0)

            if r > 1.0:
                continue
            elif r > 0.90:
                col = c_wet_out
            elif r > 0.80:
                # North/west shore sits in slight overhang shadow; south/east catches subtle rim light
                col = c_wet_in if (y < 16 or x < 15) else c_dp1
            else:
                # Reflective cavern depth gradient (deeper NW reflection, brighter SE shallow water)
                grad = ((x - 8) * 0.55 + (y - 8) * 0.75) / 22.0
                if grad < 0.30:
                    col = c_dp0
                elif grad < 0.58:
                    col = c_dp1
                elif grad < 0.82:
                    col = c_mid
                else:
                    col = c_lit
            px(im, x, y, col)

    # Small satellite splash droplet puddle in SE (cx=25.5, cy=24.5)
    for dy in range(-2, 3):
        for dx in range(-3, 4):
            rd = math.hypot(dx / 3.0, dy / 2.1)
            if rd <= 1.0:
                px(im, 25 + dx, 24 + dy, c_wet_out if rd > 0.72 else (c_mid if dy >= 0 else c_dp1))
    px(im, 25, 24, c_rip2)

    # Concentric elliptical dripwater ripple rings around drip impact center (cx=18.0, cy=14.0)
    rcx, rcy = 18.0, 14.0
    for y in range(8, 22):
        for x in range(9, 27):
            if im.getpixel((x, y))[3] == 0:
                continue
            rr = math.hypot((x - rcx) / 6.8, (y - rcy) / 4.2)
            # Outer gentle broken ripple ellipse
            if 0.86 <= rr <= 1.02 and ((x + y) % 3 != 0):
                px(im, x, y, c_rip1 if y < rcy else c_rip2)
            # Inner crisp cyan ripple ellipse
            elif 0.42 <= rr <= 0.56:
                px(im, x, y, c_spec if (x < rcx and y < rcy) else c_rip2)

    # Crisp drip impact center & diagonal ceiling stalactite reflection streak
    px(im, 18, 14, c_glint)
    px(im, 17, 14, c_spec)
    for sx, sy, sc in (
        (11, 11, c_spec), (12, 11, c_glint), (13, 11, c_rip2),
        (10, 12, c_rip1), (11, 12, c_rip2),
        (8, 20, c_rip2), (9, 20, c_spec),
    ):
        px(im, sx, sy, sc)

    return im


# ==============================================================================
# 10. `cave-moss-carpet.png` (32x32, 2x2)
#     Damp bioluminescent blue-green cavern moss patch decal: lush multi-cushion
#     creeping subterranean moss with velvety 3/4 shading & glowing aqua spores!
# ==============================================================================
def build_cave_moss_carpet() -> Image.Image:
    im = new_canvas(32, 32)

    c_edge = R["midori"][0]     # #12222c damp cavern shadow skirt
    c_dk = R["midori"][1]       # #1c3638 deep blue-green moss base
    c_shd = R["teal"][1]        # #144a50 rich shaded cavern moss
    c_mid = R["teal"][2]        # #20706c vibrant damp blue-green moss
    c_grn = R["green"][2]       # #247048 emerald cavern moss blend
    c_lit = R["teal"][3]        # #3c9888 sunlit/glowing blue-green cushion top
    c_bio = R["teal"][4]        # #6cbca0 bioluminescent aqua-green crest
    c_spore = R["teal"][5]      # #a4dcc0 glowing mint-cyan spore tip
    c_glint = R["glass"][6]     # #c4e0e4 pinpoint bioluminescent spore glint

    # Multi-cushion creeping moss silhouette (3 major overlapping cushions + 2 creeping tendrils)
    lobes = (
        (14.0, 14.5, 10.2, 7.8),
        (20.5, 18.0, 7.8, 6.2),
        (9.5, 19.5, 6.4, 5.0),
        (22.0, 10.5, 4.8, 3.8),
        (8.0, 10.0, 4.2, 3.2),
    )

    for y in range(2, 30):
        for x in range(2, 30):
            best = 9.0
            best_idx = 0
            for idx, (lx, ly, lrx, lry) in enumerate(lobes):
                ang = math.atan2(y - ly, x - lx)
                wob = 0.10 * math.sin(ang * 4.0 + idx * 1.3) + 0.07 * math.cos(ang * 6.0 - idx)
                d = math.hypot((x - lx) / lrx, (y - ly) / lry) + wob
                if d < best:
                    best = d
                    best_idx = idx

            if best > 1.0:
                continue

            lx, ly, lrx, lry = lobes[best_idx]
            # Top-left cushion dome shading inside each pillowy moss mound
            nx = (x - lx) / lrx
            ny = (y - ly) / lry
            h = _hash2d(x, y, 733)

            if best > 0.88:
                col = c_edge if (ny > 0.1 or nx > 0.2) else c_dk
            elif best > 0.72:
                col = c_dk if (ny > 0.25 or h < 0.35) else c_shd
            else:
                light = -0.55 * nx - 0.65 * ny + (h - 0.5) * 0.28
                if light > 0.32:
                    col = c_bio if h > 0.58 else c_lit
                elif light > 0.02:
                    col = c_lit if h > 0.45 else c_mid
                elif light > -0.25:
                    col = c_mid if h > 0.40 else c_grn
                else:
                    col = c_shd
            px(im, x, y, col)

    # Clustered bioluminescent spore capsules & tiny satellite moss tufts
    spore_clusters = [
        (11, 11, c_glint), (12, 11, c_spore), (11, 12, c_bio),
        (15, 13, c_spore), (16, 13, c_bio),
        (19, 15, c_glint), (20, 15, c_spore), (19, 16, c_bio),
        (8, 18, c_spore), (9, 18, c_bio),
        (22, 9, c_spore), (13, 17, c_spore), (23, 18, c_bio),
    ]
    for sx, sy, sc in spore_clusters:
        px(im, sx, sy, sc)

    # Tiny detached creeping moss tufts around perimeter for organic grounding
    for tx, ty in ((4, 15), (27, 14), (16, 26), (16, 5)):
        px(im, tx, ty, c_mid)
        px(im, tx + 1, ty, c_lit)
        px(im, tx, ty + 1, c_edge)
        px(im, tx + 1, ty + 1, c_dk)

    return im


# ==============================================================================
# Shared Corner Cobweb Renderer for NW (`11`) and NE (`12`)
# Crafts delicate 1px radial silk anchor spokes & catenary scalloped cross-strands
# with crisp dithered binary-alpha transparency so dark cavern corners show through!
# ==============================================================================
def _build_cobweb_corner(*, is_ne: bool) -> Image.Image:
    im = new_canvas(32, 32)

    c_dew = R["white"][6]       # #fcfaf4 bright silk dewdrop / anchor glint
    c_hi = R["coolwhite"][5]    # #eef2f2 crisp sunlit primary radial thread
    c_lt = R["coolwhite"][4]    # #dde2e8 pale silk strand
    c_md = R["coolwhite"][3]    # #c4cad6 mid silvery cobweb silk
    c_sm = R["coolwhite"][2]    # #a4acbe delicate cross-spiral silk
    c_sh = R["coolwhite"][1]    # #8088a0 faint shaded secondary silk
    c_dk = R["pavement"][3]     # #767084 dusty outer anchor thread

    def put_w(lx: int, ly: int, col: RGBA) -> None:
        rx = (31 - lx) if is_ne else lx
        px(im, rx, ly, col)

    def line_dither(x0: int, y0: int, x1: int, y1: int, col_a: RGBA, col_b: RGBA, *, skip_mod: int = 0) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        step = 0
        while True:
            if skip_mod <= 0 or (step % skip_mod != 0):
                put_w(x0, y0, col_a if (step % 2 == 0) else col_b)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy
            step += 1

    # 1) Delicate gossamer corner anchor hub at (0..3, 0..3) — airy checker, never a solid white blob!
    for y in range(0, 4):
        for x in range(0, 4 - y):
            if (x == 0 and y == 0) or ((x + y) & 1) == 0:
                put_w(x, y, c_hi if (x + y) <= 1 else c_md)

    # Wall & ceiling attachment anchor filaments along x=0 and y=0
    for t in range(2, 28):
        if t % 3 != 1:
            put_w(t, 0, c_lt if t < 12 else c_sm)
            put_w(0, t, c_lt if t < 12 else c_sm)

    # 2) Primary radial silk spokes fanning out from corner (0,0)
    #    Slight asymmetric variation between NW and NE so they look hand-spun, not cloned!
    spokes = (
        [(28, 3), (26, 10), (22, 17), (17, 22), (10, 26), (3, 28)]
        if not is_ne
        else [(27, 3), (25, 9), (22, 16), (16, 22), (9, 25), (3, 27)]
    )
    all_rays = [(28, 0)] + spokes + [(0, 28)]

    for idx, (sx, sy) in enumerate(spokes):
        line_dither(1, 1, sx, sy, c_lt if idx in (1, 2, 3) else c_md, c_sm, skip_mod=4 if idx in (0, 5) else 0)
        put_w(sx, sy, c_hi)

    # 3) Concentric scalloped catenary spiral silk arcs sagging inward toward (0,0)
    #    Drawn via clean Bresenham chord pairs through the bowed midpoint so threads stay 1px thin!
    radii = (6.5, 11.2, 16.2, 21.5, 26.5) if not is_ne else (6.0, 10.8, 15.8, 21.0, 26.0)
    for r_idx, rad in enumerate(radii):
        for seg in range(len(all_rays) - 1):
            # Subtle natural broken strand gap in outer ring for aged dungeon realism!
            if r_idx == 4 and seg == (3 if not is_ne else 2):
                continue
            ax, ay = all_rays[seg]
            bx, by = all_rays[seg + 1]
            la = max(1.0, math.hypot(ax, ay))
            lb = max(1.0, math.hypot(bx, by))
            p0x, p0y = int(round(ax * (rad / la))), int(round(ay * (rad / la)))
            p1x, p1y = int(round(bx * (rad / lb))), int(round(by * (rad / lb)))
            mx = int(round(0.5 * (p0x + p1x) * 0.88))
            my = int(round(0.5 * (p0y + p1y) * 0.88))

            col_a = c_md if r_idx <= 1 else (c_sm if r_idx <= 3 else c_sh)
            col_b = c_sm if r_idx <= 1 else c_sh
            skip = 3 if r_idx >= 3 else 0
            line_dither(p0x, p0y, mx, my, col_a, col_b, skip_mod=skip)
            line_dither(mx, my, p1x, p1y, col_a, col_b, skip_mod=skip)

    # 4) Tiny dangling vertical silk thread & caught dust/dew glints
    hang_x, hang_y0, hang_y1 = (19, 18, 24) if not is_ne else (14, 21, 27)
    for hy in range(hang_y0, hang_y1 + 1):
        if hy != hang_y0 + 2:
            put_w(hang_x, hy, c_dk if hy < hang_y1 else c_dew)

    dews = ((7, 4), (12, 9), (5, 13), (16, 13)) if not is_ne else ((6, 5), (13, 8), (7, 15), (18, 12))
    for dx, dy in dews:
        put_w(dx, dy, c_dew)

    return im


def build_cave_cobweb_corner_nw() -> Image.Image:
    return _build_cobweb_corner(is_ne=False)


def build_cave_cobweb_corner_ne() -> Image.Image:
    return _build_cobweb_corner(is_ne=True)


# ==============================================================================
# 13. `dungeon-rubble-pile.png` (32x32, 2x2)
#     Fallen stone masonry bricks, broken ashlar blocks, cracked slate tile
#     shards, and cavern dust drift in crisp 3/4 oblique perspective!
# ==============================================================================
def build_dungeon_rubble_pile() -> Image.Image:
    im = new_canvas(32, 32)

    c_shd = R["kuro"][0]        # #14121f grounded crevice/contact shadow
    c_dust0 = R["asphalt"][1]   # #2a2838 dark cavern grit
    c_dust1 = R["asphalt"][2]   # #3a3848 coarse crushed stone dust
    c_dust2 = R["pavement"][1]  # #403a56 mid rubble gravel bed
    c_s0 = R["pavement"][0]     # #2a2640 deep brick shadow
    c_s1 = R["pavement"][1]     # #403a56 shaded SE brick riser
    c_s2 = R["pavement"][2]     # #5a546c mid dressed stone face
    c_s3 = R["pavement"][3]     # #767084 lit 3/4 brick top
    c_s4 = R["pavement"][4]     # #948e98 sunlit masonry top
    c_s5 = R["concrete"][4]     # #b0aaa6 sharp NW spalled stone bevel
    c_s6 = R["concrete"][5]     # #cdc8ba bright limestone fracture crest
    c_tile_dk = R["kawara"][2]  # #3b4263 broken blue-slate dungeon tile shard
    c_tile_lt = R["kawara"][4]  # #6a7592 sunlit slate shard bevel
    c_moss = R["moss"][2]       # #566432 damp dungeon moss crumb

    # 1) Organic cavern dust & crushed mortar bed under central pile (cx=15.5, cy=17.5)
    for y in range(6, 29):
        for x in range(3, 29):
            ang = math.atan2(y - 17.5, x - 15.5)
            wob = 0.14 * math.sin(ang * 3.0 + 0.8) + 0.08 * math.cos(ang * 5.0 - 0.5)
            r = math.hypot((x - 15.5) / 11.8, (y - 17.5) / 9.2) + wob
            if r > 1.0:
                continue
            b = BAYER4[y & 3][x & 3]
            if r > 0.80:
                # Feathered dithered dust skirt at outer rubble margin
                if b < 0.42:
                    px(im, x, y, c_dust0 if b < 0.22 else c_dust1)
            else:
                h = _hash2d(x, y, 811)
                px(im, x, y, c_dust2 if h > 0.55 else (c_dust1 if h > 0.22 else c_dust0))

    def draw_brick_34(x0: int, y0: int, w: int, top_h: int, front_h: int, *, warm: bool = False) -> None:
        """Draws one fallen 3/4 masonry stone block with top plane, NW bevel, front riser & shadow."""
        top_col = c_s4 if warm else c_s3
        bev_col = c_s6 if warm else c_s5
        riser_l = c_s2
        riser_r = c_s1
        # Grounded contact shadow 1px below & right
        hspan(im, y0 + top_h + front_h, x0, x0 + w, c_shd)
        vspan(im, x0 + w, y0 + 1, y0 + top_h + front_h, c_shd)
        # 3/4 Top plane
        fill_rect(im, x0, y0, x0 + w - 1, y0 + top_h - 1, top_col)
        hspan(im, y0, x0, x0 + w - 1, bev_col)
        vspan(im, x0, y0, y0 + top_h - 1, bev_col)
        # Vertical 3/4 front riser
        for fy in range(y0 + top_h, y0 + top_h + front_h):
            for fx in range(x0, x0 + w):
                px(im, fx, fy, riser_l if fx < x0 + (w // 2) else riser_r)
        # Outer dark crevice base line
        hspan(im, y0 + top_h + front_h - 1, x0 + 1, x0 + w - 1, c_s0)

    # 2) Back/lower masonry blocks & broken slate tile shards
    draw_brick_34(7, 9, 8, 4, 3, warm=False)
    draw_brick_34(17, 10, 8, 4, 3, warm=True)
    draw_brick_34(5, 16, 7, 3, 3, warm=True)
    draw_brick_34(20, 17, 7, 3, 3, warm=False)

    # Angled broken blue-slate floor tile shard wedged in left-front (x=10..15, y=20..24)
    for sx, sy, sc in (
        (10, 21, c_tile_lt), (11, 20, c_tile_lt), (12, 20, c_tile_lt), (13, 21, c_tile_dk),
        (10, 22, c_tile_dk), (11, 21, c_tile_dk), (12, 21, c_tile_dk), (13, 22, c_tile_dk), (14, 22, c_s0),
        (11, 22, c_tile_dk), (12, 22, c_s0), (13, 23, c_shd), (11, 23, c_shd), (12, 23, c_shd),
    ):
        px(im, sx, sy, sc)

    # 3) Hero tilted upper fallen ashlar capstone resting atop the pile (x=11..20, y=13..20)
    draw_brick_34(11, 13, 9, 4, 3, warm=True)
    # Chipped diagonal fracture notch on capstone's SE corner
    px(im, 19, 13, c_s2)
    px(im, 15, 15, c_s2)
    px(im, 16, 15, c_s5)

    # Small foreground tumbled brick chunk & scattered spalled pebbles
    draw_brick_34(16, 22, 6, 3, 2, warm=False)
    pebbles = [
        (3, 13, c_s4), (4, 13, c_s2), (4, 14, c_shd),
        (27, 13, c_s5), (28, 13, c_s1), (28, 14, c_shd),
        (7, 25, c_s4), (8, 25, c_s1), (8, 26, c_shd),
        (25, 24, c_tile_lt), (26, 24, c_tile_dk), (26, 25, c_shd),
        (14, 7, c_s4), (15, 7, c_shd),
        (12, 19, c_moss), (20, 16, c_moss),
    ]
    for px_x, px_y, pc in pebbles:
        px(im, px_x, px_y, pc)

    return im


# ==============================================================================
# 14. `dungeon-bone-pile.png` (32x16, 2x1)
#     Scattered ancient adventurer/monster bleached bones & ribcage decal:
#     curved 3/4 skeletal ribcage + spine, weathered 3/4 skull with dark eye
#     sockets, crossed femur long-bones & scattered splinters!
# ==============================================================================
def build_dungeon_bone_pile() -> Image.Image:
    legend: dict[str, RGBA] = {
        "k": R["kuro"][0],      # #14121f eye sockets / deep ribcage hollow shadow
        "s": R["stone"][0],     # #2b203f grounded bone contact shadow
        "d": R["stone"][2],     # #6d6363 shaded underside of weathered bone
        "m": R["cream"][2],     # #ab9a78 aged yellowed bone shade
        "b": R["cream"][4],     # #e4d6a8 warm bleached bone midtone
        "i": R["cream"][5],     # #f2e8c4 sunlit ivory bone ridge
        "W": R["white"][6],     # #fcfaf4 crisp bleached skull & rib crest glint
    }
    rows = (
        "................................",
        "....WWWWi.......................",
        "...WWiiibm....WWi..WWi..WWi.....",
        "..WWiibbbms..Wbbm.Wbbm.Wbbm.Wi..",
        "..Wibkkbkkb..ibks.ibks.ibksWbm..",
        "..ibkkibkkbs.mkWWiWbWWiWbWWiks..",
        "...mbikbibms..sbmksbmksbmksmms..",
        "...smbmbbms....ibs.ibs.ibs.sWi..",
        "..iWssssss....iWms.mms.mms.Wbbm.",
        ".Wbbii........Wbm..ss..ss.ibbs..",
        "..msbbiiWWi....mss....iW.ibms...",
        "....ssbbbmms....iWWiiWbbmbms....",
        "......sssss....Wbbbbmmmbmms.....",
        "................mssssssssss.....",
        ".......................iWb......",
        ".......................mss......",
    )
    return canvas_from_ascii(rows, legend)


# ==============================================================================
# 15. `dungeon-cracked-floor.png` (32x32, 2x2)
#     Deep branching floor fracture cracks overlay for crumbling dungeon tiles:
#     sunken central impact pit + 5 jagged branching fissures with authentic
#     top-left lighting (dark NW overhang crevice + lit SE inner fracture lip)!
# ==============================================================================
def build_dungeon_cracked_floor() -> Image.Image:
    im = new_canvas(32, 32)

    c_void = R["kuro"][0]       # #14121f deepest abyssal fracture crevice
    c_crev = R["pavement"][0]   # #2a2640 narrow crack tip / step shadow
    c_shd = R["pavement"][1]    # #403a56 broken north/west crack edge
    c_mid = R["pavement"][2]    # #5a546c bruised stone shoulder
    c_lip = R["pavement"][4]    # #948e98 top-left light catching SE inner crack wall!
    c_glint = R["concrete"][5]  # #cdc8ba sharp spalled fracture edge highlight

    # Jagged tectonic fracture polylines radiating from central collapse (15, 16)
    branches: list[list[tuple[int, int, int]]] = [
        # Main NW fissure (x, y, width_tier: 2=wide, 1=medium, 0=hairline)
        [(15, 16, 2), (12, 14, 2), (10, 11, 1), (7, 9, 1), (5, 5, 0), (3, 3, 0)],
        # NW secondary fork
        [(10, 11, 1), (6, 12, 0), (3, 11, 0)],
        # Main NE fissure
        [(16, 15, 2), (19, 13, 2), (22, 10, 1), (25, 8, 1), (28, 4, 0)],
        # NE east fork
        [(22, 10, 1), (26, 11, 0), (29, 13, 0)],
        # Main SW fissure
        [(14, 17, 2), (11, 19, 2), (9, 22, 1), (6, 24, 1), (4, 28, 0)],
        # SW south fork
        [(9, 22, 1), (11, 26, 0), (10, 29, 0)],
        # Main SE fissure
        [(16, 17, 2), (19, 19, 2), (21, 23, 1), (25, 25, 1), (28, 28, 0)],
        # SE branch
        [(19, 19, 1), (24, 18, 0), (27, 20, 0)],
        # Short north hairline
        [(15, 14, 1), (15, 10, 1), (13, 6, 0), (14, 3, 0)],
    ]

    # Collect fracture skeleton points with width tier
    crack_pts: list[tuple[int, int, int]] = []
    for br in branches:
        for i in range(len(br) - 1):
            x0, y0, w0 = br[i]
            x1, y1, w1 = br[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s_i in range(steps + 1):
                u = s_i / steps
                cx = int(round(x0 + (x1 - x0) * u))
                cy = int(round(y0 + (y1 - y0) * u))
                cw = w0 if u < 0.6 else w1
                crack_pts.append((cx, cy, cw))

    # Pass 1: Paint sunlit SE opposite fracture bevel lip (+1, +1) & bruised NW shoulder (-1, 0)
    for cx, cy, cw in crack_pts:
        if cw >= 1:
            px(im, cx + 1, cy + 1, c_glint if cw == 2 else c_lip)
            px(im, cx, cy + 1, c_lip)
            px(im, cx - 1, cy, c_shd)
        else:
            if (cx + cy) % 2 == 0:
                px(im, cx + 1, cy, c_mid)

    # Pass 2: Carve dark abyssal fracture void over skeleton so void is never overwritten by bevels!
    for cx, cy, cw in crack_pts:
        if cw == 2:
            px(im, cx, cy, c_void)
            px(im, cx - 1, cy, c_crev)
            px(im, cx, cy - 1, c_crev)
        elif cw == 1:
            px(im, cx, cy, c_void)
        else:
            px(im, cx, cy, c_crev)

    # Central sunken collapse pit (x=14..17, y=15..17)
    for px_x, px_y in ((14, 16), (15, 15), (15, 16), (16, 16), (15, 17), (16, 17)):
        px(im, px_x, px_y, c_void)
    px(im, 17, 17, c_glint)
    px(im, 16, 18, c_glint)
    px(im, 17, 16, c_lip)

    # Tiny spalled stone chips kicked out beside the major cracks
    for sx, sy in ((13, 12), (20, 15), (12, 21), (18, 23)):
        px(im, sx, sy, c_glint)
        px(im, sx + 1, sy + 1, c_crev)

    return im


# ==============================================================================
# 16. `dungeon-iron-grate.png` (32x32, 2x2)
#     Recessed dark-iron sewer/dungeon drainage floor grating over a dark pit:
#     chamfered sunken stone curb with visible 3/4 north & west inner reveal
#     walls, deep abyssal pit with faint sewer water glint, and riveted 3D iron bars!
# ==============================================================================
def build_dungeon_iron_grate() -> Image.Image:
    im = new_canvas(32, 32)

    c_pit = R["kuro"][0]        # #14121f abyssal pit void
    c_sewer = R["glass"][0]     # #0e1630 murky deep water below grate
    c_drip = R["glass"][2]      # #224868 subtle deep sewer shimmer

    # Recessed stone curb collar
    c_c0 = R["pavement"][0]     # #2a2640 outer curb joint / deep wall shadow
    c_c1 = R["pavement"][1]     # #403a56 sunken north inner reveal wall (3/4 depth!)
    c_c2 = R["pavement"][2]     # #5a546c sunken west inner reveal wall
    c_c3 = R["pavement"][3]     # #767084 flat stone curb top face
    c_c4 = R["pavement"][4]     # #948e98 sunlit curb bevel
    c_c5 = R["concrete"][5]     # #cdc8ba crisp SE inner curb lip catching top-left light

    # Heavy forged dark-iron grating bars & bolts
    c_i0 = R["kuro"][1]         # #201e30 dark vertical iron bar thickness
    c_i1 = R["steel"][1]        # #30303f shaded iron bar
    c_i2 = R["steel"][2]        # #484a58 mid forged iron bar face
    c_i3 = R["steel"][3]        # #646874 top-left lit iron bar face
    c_i4 = R["steel"][4]        # #848a92 sunlit iron frame bevel
    c_bolt = R["steel"][5]      # #a8aeb0 bright corner rivet bolt
    c_moss = R["midori"][2]     # #2a4e48 damp drainage moss stain on curb

    # 1) Chamfered recessed stone curb collar (x=1..30, y=1..30; corners left transparent!)
    for y in range(1, 31):
        for x in range(1, 31):
            # Chamfer outer 2px corners so outer corners stay transparent (clean floor integration)
            if (x + y <= 3) or ((31 - x) + y <= 3) or (x + (31 - y) <= 3) or ((31 - x) + (31 - y) <= 3):
                continue
            if x in (1, 30) or y in (1, 30):
                px(im, x, y, c_c0)
            else:
                px(im, x, y, c_c3)

    # Curb top-left outer bevel & masonry block joints
    hspan(im, 2, 3, 28, c_c4)
    vspan(im, 2, 3, 28, c_c4)
    for j in (10, 21):
        vspan(im, j, 1, 3, c_c0)
        vspan(im, j, 28, 30, c_c0)
        hspan(im, j, 1, 3, c_c0)
        hspan(im, j, 28, 30, c_c0)

    # 2) Sunken Pit Opening (x=4..27, y=4..27) with true 3/4 North & West Stone Reveal Walls!
    fill_rect(im, 4, 4, 27, 27, c_pit)
    # 3px visible North inner stone drop-wall (y=4..6) & 2px West inner drop-wall (x=4..5)
    fill_rect(im, 4, 4, 27, 6, c_c1)
    hspan(im, 4, 4, 27, c_c0)
    fill_rect(im, 4, 5, 5, 27, c_c2)
    vspan(im, 4, 4, 27, c_c0)
    # Crisp sunlit inner lip on South (y=28) & East (x=28) stone curb edges!
    hspan(im, 28, 4, 28, c_c5)
    vspan(im, 28, 4, 28, c_c4)

    # Subtle murky sewer water reflection deep inside the pit (visible between grate bars!)
    fill_rect(im, 7, 17, 25, 26, c_sewer)
    for wx, wy in ((12, 21), (13, 21), (18, 24), (19, 24)):
        px(im, wx, wy, c_drip)

    # 3) Recessed Forged Dark-Iron Grate Frame & Grid Bars (sunk 2px below floor level: x=5..27, y=6..27)
    # Perimeter iron frame
    hspan(im, 6, 5, 27, c_i3)
    hspan(im, 7, 5, 27, c_i0)
    hspan(im, 26, 5, 27, c_i3)
    hspan(im, 27, 5, 27, c_i0)
    vspan(im, 5, 6, 27, c_i3)
    vspan(im, 6, 7, 26, c_i0)
    vspan(im, 26, 6, 27, c_i2)
    vspan(im, 27, 6, 27, c_i0)

    # Horizontal cross-bars (2 cross-straps at y=13..14 and y=20..21)
    for hy in (13, 20):
        hspan(im, hy, 6, 26, c_i2)
        hspan(im, hy + 1, 6, 26, c_i0)

    # 4 heavy vertical iron grate bars (x=9..10, 14..15, 18..19, 22..23) with 3/4 side wall
    bar_xs = (9, 14, 18, 22)
    for bx in bar_xs:
        for y in range(7, 26):
            px(im, bx, y, c_i4 if y < 16 else c_i3)
            px(im, bx + 1, y, c_i1)
            # 1px dark bar side wall visible in gaps
            if y not in (13, 20):
                px(im, bx + 2, y, c_i0)

    # Rivets at frame corners & cross-bar intersections + damp moss accent on stone curb
    for rx, ry in ((6, 6), (26, 6), (6, 26), (26, 26), (9, 13), (14, 13), (18, 13), (22, 13), (9, 20), (14, 20), (18, 20), (22, 20)):
        px(im, rx, ry, c_bolt if rx < 26 else c_i4)
    px(im, 3, 26, c_moss)
    px(im, 3, 27, c_moss)
    px(im, 27, 3, c_moss)

    return im


# ==============================================================================
# 4x Visual QA Sheet Over Dark Stone Cavern Floor & Dungeon Wall Backdrop
# Beside 24x32 Character from `FantasyPeople1.png`
# ==============================================================================
def _make_dark_cavern_tile(variant: int) -> Image.Image:
    """Crafts a 16x16 dark stone cavern flagstone tile strictly from `fable-city.json`."""
    tile = new_canvas(16, 16)
    c_joint = R["asphalt"][0]   # #1c1a2c dark cavern flagstone seam
    c_base0 = R["asphalt"][1]   # #2a2838 deep cavern slate floor
    c_base1 = R["ibushi"][1]    # #302e42 cool dark cavern stone
    c_lit = R["asphalt"][2]     # #3a3848 subtle flagstone top bevel
    c_speck = R["pavement"][1]  # #403a56 stone mineral grain

    for y in range(16):
        for x in range(16):
            h = _hash2d(x + variant * 17, y + variant * 31, 901)
            col = c_base1 if h > 0.48 else c_base0
            if h > 0.88:
                col = c_speck
            px(tile, x, y, col)

    # Subtle staggered cavern flagstone seams so light shafts & decals read cleanly over textured stone!
    split_x = 7 if (variant % 2 == 0) else 10
    hspan(tile, 0, 0, 15, c_joint)
    hspan(tile, 1, 1, 14, c_lit)
    hspan(tile, 8, 0, 15, c_joint)
    hspan(tile, 9, 1, 14, c_lit)
    vspan(tile, split_x, 0, 7, c_joint)
    vspan(tile, (split_x + 6) % 15 + 1, 8, 15, c_joint)
    return tile


def _make_dungeon_wall_tile(variant: int) -> Image.Image:
    """Crafts a 16x16 dark stone dungeon masonry wall tile strictly from `fable-city.json`."""
    tile = new_canvas(16, 16)
    c_m = R["kuro"][0]          # #14121f deep wall mortar
    c_w0 = R["kuro"][2]         # #2f2e42 dark wall block
    c_w1 = R["pavement"][1]     # #403a56 mid dungeon wall ashlar
    c_wh = R["pavement"][2]     # #5a546c upper brick bevel

    fill_rect(tile, 0, 0, 15, 15, c_w1 if variant % 2 == 0 else c_w0)
    for y_row, jx in ((0, 7), (8, 14)):
        hspan(tile, y_row, 0, 15, c_m)
        hspan(tile, y_row + 1, 0, 15, c_wh)
        vspan(tile, (jx + variant * 3) % 15, y_row, y_row + 7, c_m)
    return tile


def render_qa_sheet_4x(sprites: dict[str, Image.Image], out_path: Path) -> None:
    cols, rows = 20, 14
    sw, sh = cols * T, rows * T  # 320 x 224 native -> 1280 x 896 zoomed 4x (+ 40px header)
    scene = Image.new("RGBA", (sw, sh), R["asphalt"][1])

    floor_variants = [_make_dark_cavern_tile(i) for i in range(8)]
    wall_variants = [_make_dungeon_wall_tile(i) for i in range(4)]

    # 1) Tile dark stone cavern floor everywhere, with a 3-tile-high dungeon masonry wall
    #    along the north band (gy=0..2) so gates, wall torch & NW/NE corner cobwebs sit in context!
    for gy in range(rows):
        for gx in range(cols):
            if gy <= 2:
                scene.paste(wall_variants[(gx + gy) % 4], (gx * T, gy * T))
            else:
                scene.paste(floor_variants[(gy * 3 + gx * 5) % 8], (gx * T, gy * T))

    # Grounded wall-to-floor baseboard shadow along y=48
    for x in range(sw):
        px(scene, x, 47, R["kuro"][0])
        px(scene, x, 48, R["asphalt"][0])

    # 2) Stamp all 16 Dungeon FX, Gate & Decal assets in clean non-overlapping diorama zones!
    # Wall Zone (gy=0..2): Corner cobwebs (NW & NE), Wall Torch, Closed Portcullis, Open Portcullis
    placements: list[tuple[str, int, int]] = [
        ("cave-cobweb-corner-nw.png", 0, 0),            # 11. NW corner cobweb (32x32)
        ("cave-cobweb-corner-ne.png", 288, 0),          # 12. NE corner cobweb (32x32)
        ("dungeon-wall-torch-lit.png", 36, 10),         # 3. Wall torch on masonry wall (16x32)
        ("dungeon-portcullis-closed.png", 66, 2),       # 5. Closed portcullis archway (48x48)
        ("dungeon-portcullis-open.png", 140, 2),        # 6. Open portcullis archway (48x48, identical y=2!)

        # Upper Cavern Floor (y=52..88): Key Pedestal, Fire Brazier, Pressure Plate
        ("dungeon-key-pedestal.png", 210, 48),          # 7. Key pedestal grounded on floor (32x32)
        ("dungeon-brazier-bowl.png", 250, 48),          # 4. Fire brazier bowl grounded on floor (32x32)
        ("dungeon-pressure-plate-stone.png", 290, 62),  # 8. Raised stone pressure plate on floor (16x16)

        # Mid/Lower Left: Light Shafts over dark cavern flagstones (binary-alpha dithering live test!)
        ("cave-skylight-beam.png", 12, 86),             # 1. Angled cavern skylight beam (48x64)
        ("shrine-cyan-light-pillar.png", 76, 86),       # 2. Sheikah cyan light pillar (32x64)

        # Mid Right: Walkable Cavern & Dungeon Floor Decals row A
        ("cave-puddle-shallow.png", 124, 104),          # 9. Reflective cavern puddle (32x32)
        ("cave-moss-carpet.png", 172, 104),             # 10. Bioluminescent cavern moss (32x32)
        ("dungeon-rubble-pile.png", 220, 104),          # 13. Fallen masonry rubble pile (32x32)
        ("dungeon-iron-grate.png", 268, 104),           # 16. Recessed iron drainage grate (32x32)

        # Bottom Row: Floor Cracks & Bleached Bone Pile
        ("dungeon-cracked-floor.png", 124, 164),        # 15. Branching floor cracks (32x32)
        ("dungeon-bone-pile.png", 184, 172),            # 14. Scattered bones & ribcage (32x16)
    ]

    # Carve dark doorway floor recesses behind side-by-side 48x48 closed (66,2) & open (140,2) archways
    for y in range(19, 49):
        for x in range(78, 102):
            px(scene, x, y, floor_variants[0].getpixel((x % 16, y % 16)))
    for y in range(19, 50):
        for x in range(152, 176):
            px(scene, x, y, floor_variants[1].getpixel((x % 16, y % 16)))

    for fname, x, y in placements:
        scene.alpha_composite(sprites[fname], (x, y))

    # 3) Stamp 24x32 RPG characters from FantasyPeople1.png for scale & walkable gate check!
    if CHARSET_PATH.is_file():
        sheet = Image.open(CHARSET_PATH).convert("RGBA")
        hero_a = sheet.crop((24, 0, 48, 32))    # South-facing 24x32 Hero walking right under open portcullis!
        hero_b = sheet.crop((96, 64, 120, 96))  # Side-facing explorer beside decals & bone pile
        scene.alpha_composite(hero_a, (152, 26))
        scene.alpha_composite(hero_b, (244, 160))

    # 4) Nearest-neighbor 4x upscale + crisp dark header & non-overlapping labels
    zoomed = scene.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)
    header_h = 40
    out_im = Image.new("RGBA", (zoomed.width, zoomed.height + header_h), (20, 18, 31, 255))
    out_im.alpha_composite(zoomed, (0, header_h))
    draw = ImageDraw.Draw(out_im)

    draw.text(
        (14, 12),
        "Wild-Frontier W2 B6 -- Dungeon FX, Iron Gates, Torches, Traps & Decals (16 Assets, 4x) | fable-city.json (pv=0, av=0, blk=0)",
        fill=(250, 243, 220, 255),
    )

    labels = [
        (8, 174, "11. cobweb-nw"),
        (122, 214, "3. wall-torch"),
        (246, 250, "5. portcullis-closed (48x48)"),
        (536, 276, "6. portcullis-open (48x48) + Hero"),
        (824, 368, "7. key-pedestal"),
        (988, 368, "4. brazier-bowl"),
        (1124, 368, "8. pressure-plate"),
        (1142, 174, "12. cobweb-ne"),
        (24, 652, "1. cave-skylight-beam (48x64)"),
        (280, 676, "2. shrine-cyan-pillar (32x64)"),
        (490, 588, "9. cave-puddle"),
        (680, 588, "10. cave-moss"),
        (872, 588, "13. rubble-pile"),
        (1066, 588, "16. iron-grate"),
        (484, 830, "15. cracked-floor (32x32)"),
        (728, 804, "14. bone-pile (32x16)"),
        (958, 830, "24x32 Scale Ref"),
    ]
    for lx, ly, txt in labels:
        draw.text((lx + 2, ly + 2), txt, fill=(20, 18, 31, 255))
        draw.text((lx, ly), txt, fill=(242, 232, 196, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_im.save(out_path)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders: list[tuple[str, tuple[int, int], Callable[[], Image.Image]]] = [
        # Light Overlays & Torches (4)
        ("cave-skylight-beam.png", (48, 64), build_cave_skylight_beam),
        ("shrine-cyan-light-pillar.png", (32, 64), build_shrine_cyan_light_pillar),
        ("dungeon-wall-torch-lit.png", (16, 32), build_dungeon_wall_torch_lit),
        ("dungeon-brazier-bowl.png", (32, 32), build_dungeon_brazier_bowl),
        # Gates, Locks & Traps (4)
        ("dungeon-portcullis-closed.png", (48, 48), build_dungeon_portcullis_closed),
        ("dungeon-portcullis-open.png", (48, 48), build_dungeon_portcullis_open),
        ("dungeon-key-pedestal.png", (32, 32), build_dungeon_key_pedestal),
        ("dungeon-pressure-plate-stone.png", (16, 16), build_dungeon_pressure_plate_stone),
        # Walkable Cavern & Dungeon Floor Decals (8)
        ("cave-puddle-shallow.png", (32, 32), build_cave_puddle_shallow),
        ("cave-moss-carpet.png", (32, 32), build_cave_moss_carpet),
        ("cave-cobweb-corner-nw.png", (32, 32), build_cave_cobweb_corner_nw),
        ("cave-cobweb-corner-ne.png", (32, 32), build_cave_cobweb_corner_ne),
        ("dungeon-rubble-pile.png", (32, 32), build_dungeon_rubble_pile),
        ("dungeon-bone-pile.png", (32, 16), build_dungeon_bone_pile),
        ("dungeon-cracked-floor.png", (32, 32), build_dungeon_cracked_floor),
        ("dungeon-iron-grate.png", (32, 32), build_dungeon_iron_grate),
    ]

    print("Wild-Frontier W2 B6 — 16 Dungeon Light Shafts, Iron Gates, Torches, Traps & Floor Decals")
    print("=" * 98)
    print(
        f"{'Asset':<36} {'Size':<8} {'Opaque':>7} {'Cols':>5} "
        f"{'pv':>3} {'av':>3} {'blk':>4} {'dL_span':>8} {'adj_dL':>7}  Status"
    )
    print("-" * 98)

    sprites: dict[str, Image.Image] = {}
    pass_count = 0
    all_ok = True

    for fname, exp_sz, fn in builders:
        im = fn()
        assert im.size == exp_sz, f"{fname}: size {im.size} != expected {exp_sz}"
        out_p = OUT_DIR / fname
        im.save(out_p)
        sprites[fname] = im

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        has_trans = 0 < rep.opaque_pixels < (exp_sz[0] * exp_sz[1])
        ok = (
            rep.ok
            and has_trans
            and rep.palette_violations == 0
            and rep.alpha_violations == 0
            and rep.pure_black_pixels == 0
        )
        if ok:
            pass_count += 1
        else:
            all_ok = False

        status = "PASS" if ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{fname:<36} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4} "
            f"{rep.oklab_dl_span:>8.2f} {rep.adj_oklab_dl:>7.2f}  {status}"
        )

    # Strict architectural invariants for 48x48 portcullis pair
    closed_im = sprites["dungeon-portcullis-closed.png"]
    open_im = sprites["dungeon-portcullis-open.png"]
    for y in range(48):
        for x in range(48):
            if not (12 <= x <= 35 and 17 <= y <= 47):
                assert closed_im.getpixel((x, y)) == open_im.getpixel((x, y)), (
                    f"Outer archway mismatch at ({x},{y})"
                )
    for y in range(21, 48):
        for x in range(12, 36):
            assert open_im.getpixel((x, y))[3] == 0, f"Non-clear walkable pixel in open at ({x},{y})"

    print("-" * 98)
    print(f"Summary: {pass_count}/{len(builders)} Dungeon FX, Gate & Decal Assets PASS (pv=0, av=0, pure_black=0)")

    render_qa_sheet_4x(sprites, QA_SHEET_PATH)
    print(f"QA Sheet (4x): {QA_SHEET_PATH}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
