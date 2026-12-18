#!/usr/bin/env python3
"""Bespoke gold-standard pixel-art generator for prehistoric-b04 (10 items).

Items:
  1. ph-menhir        (16x32) - Tapered prehistoric standing megalith with ochre spiral totem
  2. ph-mushrooms     (16x16) - Cluster of 3 prehistoric forest mushrooms
  3. ph-pigment-pots  (16x16) - Rounded cave-painting pigment mortars (red, white, black) + bone brush
  4. ph-pots          (16x16) - Trio of rounded Neolithic coiled/comb-patterned earthenware jars
  5. ph-quern         (16x16) - Ovoid prehistoric saddle quern (grinding boulder slab + muller + grain)
  6. ph-ribcage       (64x48) - Colossal dinosaur ribcage fossil arch rising from rocky jungle berms
  7. ph-rock-l        (32x32) - Angular diagonal-faceted craggy prehistoric boulder
  8. ph-rock-mossy    (32x32) - Asymmetric sloped jungle boulder draped in lush moss & ferns
  9. ph-rock-outcrop  (48x32) - Grass-topped prehistoric rocky bluff with craggy talus spurs
 10. ph-rock-s        (16x16) - Rounded prehistoric river/field cobble with companion pebble
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "prehistoric-b04_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


RAMPS = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), TRANSPARENT)


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def render_grid(rows: list[str], legend: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    img = new_canvas(w, h)
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != expected {w}: {row!r}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in legend:
                raise KeyError(f"Missing legend key {ch!r} at ({x},{y})")
            img.putpixel((x, y), legend[ch])
    return img


def point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def fill_poly(
    img: Image.Image,
    poly: list[tuple[float, float]],
    col: tuple[int, int, int, int],
) -> None:
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    x0 = max(0, int(math.floor(min(xs))))
    x1 = min(img.width - 1, int(math.ceil(max(xs))))
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(img.height - 1, int(math.ceil(max(ys))))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if point_in_poly(x + 0.5, y + 0.5, poly):
                img.putpixel((x, y), col)


def draw_line(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        put(img, x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def _apply_smart_outline_and_shadow(
    img: Image.Image,
    upper_left_outline: tuple[int, int, int, int],
    dark_outline: tuple[int, int, int, int],
    shadow_rows: int = 2,
) -> Image.Image:
    out = img.copy()
    w, h = img.width, img.height
    for y in range(h):
        for x in range(w):
            if img.getpixel((x, y))[3] > 0:
                continue
            has_nbr = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h and img.getpixel((nx, ny))[3] > 0:
                    has_nbr = True
                    break
            if has_nbr:
                col = upper_left_outline if (x + y) < (w + h) * 0.44 else dark_outline
                out.putpixel((x, y), col)
    base_y = max((y for y in range(h) for x in range(w) if out.getpixel((x, y))[3] > 0), default=0)
    snap = out.copy()
    for y in range(max(0, base_y - 5), base_y + 1):
        for x in range(w):
            if snap.getpixel((x, y))[3] > 0:
                for sy in range(1, shadow_rows + 1):
                    tx, ty = x + 1, y + sy
                    if 0 <= tx < w and 0 <= ty < h and ty >= base_y - 1:
                        if out.getpixel((tx, ty))[3] == 0:
                            out.putpixel((tx, ty), dark_outline)
    return out


# ============================================================================
# 1. ph-menhir (16x32) — Tapered Megalith with Prehistoric Sun-Spiral Carving
# ============================================================================
def make_ph_menhir() -> Image.Image:
    legend = {
        "k": c("kuro", 0),       # deep outline / grounded contact shadow
        "o": c("stone", 0),      # upper-left stone outline
        "1": c("stone", 1),      # deep stone shadow / carved groove
        "2": c("stone", 2),      # mid-dark weathered granite
        "3": c("stone", 3),      # mid granite
        "4": c("stone", 4),      # lit left stone facet
        "5": c("stone", 5),      # bright 3/4 top plane
        "6": c("stone", 6),      # top front ridge gleam
        "p": c("pavement", 1),   # cool right-side shadow facet
        "q": c("pavement", 2),   # cool lower mid-shadow
        "r": c("red", 2),        # deep red-ochre pigment
        "R": c("red", 3),        # mid red-ochre pigment
        "O": c("red", 4),        # sun-kissed ochre highlight
        "y": c("orange", 4),     # warm golden-ochre center eye dot
        "c": c("cream", 5),      # pale chalk ritual dot
        "f": c("foliage", 1),    # deep moss shadow
        "m": c("foliage", 3),    # mid emerald moss
        "M": c("foliage", 5),    # bright emerald moss tuft
        "g": c("lawn", 3),       # lush moss transition
        "s": c("soil", 1),       # dark earth socket at base
    }
    # Organic tapered standing stone (narrower asymmetric chiseled apex, swelling mid-lower body,
    # wedged base stones, true inward-curling spiral + sun-ray dots — zero slash symbol!)
    rows = [
        "................",  # 0
        ".....oooo.......",  # 1  asymmetric chiseled apex
        "....o6555ok.....",  # 2  5px slanted 3/4 top stone plane (y=2..6)
        "....o655444k....",  # 3
        "...o5554434k....",  # 4
        "...o5544333k....",  # 5
        "...o6655443k....",  # 6  sharp 1px sunlit front bevel ridge
        "...o322111pk....",  # 7  1px brow shadow under top bevel
        "...o443322pk....",  # 8
        "...o43c2c21pk...",  # 9  ritual chalk sun-ray dots above spiral
        "...o43OOOO2pk...",  # 10 clean open prehistoric spiral curl (unmistakable coil!)
        "...o4O1331Rpk...",  # 11
        "..ko4O3yy1Rpk...",  # 12 monolith widens organically on left
        "..ko4O31R1Rpk...",  # 13
        "..ko43O11RRpk...",  # 14
        "...o431RRR1pk...",  # 15
        "...o4321112pk...",  # 16
        "..ko443c2c2pk...",  # 17 lower chalk ritual dots
        "..ko433322qpk...",  # 18
        "..ko432112qpkk..",  # 19 stepped chisel notch + fissure
        "..koMMg33221pk..",  # 20 emerald moss cushion growing on rock ledge
        "..kfmMg332q1pk..",  # 21
        "..k43f3322q1pk..",  # 22 broader lower megalith shaft
        "..k4433222q1pk..",  # 23
        "..k43322f211pk..",  # 24
        ".ok4322mM211pko.",  # 25 wedged packing cobbles anchor the monolith
        ".o54k2fmMfk1o54k",  # 26 left & right anchor stones (each with 2px bright 3/4 cap)
        ".k321sfmmfs1431k",  # 27
        ".k21ssffffss21pk",  # 28 grounded stone & dark earth socket
        ".kkkkkkkkkkkkkkk",  # 29 contact shadow
        "..kkkkkkkkkkkkk.",  # 30 directional bottom-right shadow
        "................",  # 31
    ]
    return render_grid(rows, legend)


# ============================================================================
# 2. ph-mushrooms (16x16) — Cluster of 3 Prehistoric Forest Mushrooms
# ============================================================================
def make_ph_mushrooms() -> Image.Image:
    legend = {
        "k": c("kuro", 0),       # grounded shadow / crisp base outline
        "d": c("darkwood", 0),   # warm dark mushroom outline
        "g": c("darkwood", 2),   # under-cap gill shadow
        "r": c("red", 1),        # deep crimson cap shadow
        "R": c("red", 3),        # mid red-ochre cap
        "H": c("red", 4),        # bright sunlit red cap
        "P": c("red", 5),        # top-left cap gleam
        "w": c("cream", 3),      # shaded cap spot / stem mid
        "W": c("cream", 6),      # bright ivory wart / stem highlight
        "c": c("cream", 2),      # stem right shadow
        "C": c("cream", 5),      # stem left lit side
        "o": c("orange", 1),     # amber cap shadow
        "O": c("orange", 3),     # amber cap mid
        "A": c("orange", 4),     # amber cap lit
        "Y": c("yellow", 5),     # amber cap pale spot / gleam
        "f": c("foliage", 1),    # moss shadow
        "m": c("foliage", 3),    # moss mid
        "M": c("foliage", 5),    # moss bright tuft
    }
    rows = [
        "................",  # 0
        "....ddddd.......",  # 1  plump rounded 3/4 hero mushroom cap (y=1..6)
        "...dPPHHRrd.....",  # 2
        "..dPHWWRRRrd....",  # 3
        ".ddHHRRRWWrrd...",  # 4  fuller curved left & right cap skirt
        ".dHRRWRRRrrrddd.",  # 5  2nd golden-amber dome overlaps on right
        "..drrrgrrrdoAAAd",  # 6
        ".dddddgggdoAYOod",  # 7  3rd sprout button on left; dark gill shadow under hero cap
        "dPHRd.dCWdoOOYod",  # 8
        "dRWRd.dCwd.ooood",  # 9
        "drrgd.dCcd.dgggd",  # 10 gills under right amber cap
        ".dCcd.dCwmd.dCcd",  # 11 three curved pale stalks + moss tuft
        ".dCcdmMMmmd.dCcd",  # 12 lush emerald moss around stems
        ".dkkkfmmfkkkkkk.",  # 13 grounded base
        "..kkkkkkkkkkkkk.",  # 14 contact shadow
        "................",  # 15
    ]
    return render_grid(rows, legend)


# ============================================================================
# 3. ph-pigment-pots (16x16) — Rounded Cave-Art Pigment Bowls (Red, White, Black)
# ============================================================================
def make_ph_pigment_pots() -> Image.Image:
    legend = {
        "k": c("kuro", 0),       # outline / grounded shadow / deepest charcoal swirl
        "b": c("kuro", 1),       # charcoal black pigment paste
        "B": c("kuro", 2),       # charcoal pigment mid
        "s": c("kuro", 4),       # glossy charcoal pigment highlight dot
        "d": c("darkwood", 0),   # warm earthen outline
        "n": c("soil", 1),       # left bowl clay deep shadow
        "l": c("soil", 2),       # left bowl clay mid-shadow
        "L": c("soil", 4),       # left bowl clay rim lit
        "E": c("soil", 5),       # left bowl clay rim gleam
        "r": c("red", 2),        # deep red-ochre paste
        "R": c("red", 3),        # mid red-ochre pigment
        "P": c("red", 5),        # bright red-ochre gleam
        "1": c("stone", 1),      # right stone mortar shadow
        "2": c("stone", 3),      # right stone mortar mid
        "3": c("stone", 4),      # right stone mortar rim
        "4": c("stone", 5),      # right stone mortar rim highlight
        "w": c("cream", 4),      # chalk white pigment shade
        "W": c("white", 6),      # pure kaolin chalk-white pigment
        "c": c("cha", 2),        # front terracotta bowl shadow
        "C": c("cha", 4),        # front terracotta bowl mid
        "T": c("cha", 5),        # front terracotta bowl rim
        "H": c("cha", 6),        # front terracotta bowl rim highlight
        "i": c("cream", 5),      # bone brush shaft
        "I": c("cream", 3),      # bone brush shadow
    }
    # All 3 bowls have curved oval rims & tapered rounded bellies (zero 90-deg square corners!)
    rows = [
        "................",  # 0
        "..dddd....kkkk..",  # 1  curved upper arcs of back-left (Red) & back-right (White) bowls
        ".dEELLd..k4433k.",  # 2
        "dEPPRRldk4WWww2k",  # 3  vivid RED ochre basin & bright WHITE chalk basin
        "dLRRrrldk3WWw21k",  # 4
        ".dLLLldddk3332k.",  # 5  4px elliptical mouths (y=2..5) + front bowl upper rim starts
        ".dllndHHHHdk11k.",  # 6  rounded front walls of back bowls + front BLACK bowl rim
        "..dd.dHsBbbTd...",  # 7  thick charcoal-black pigment pool in front terracotta bowl
        ".....dTbbbbTd...",  # 8
        ".dRd.dHTTTCTd...",  # 9  bone paint-stick dipped in red ochre + front bowl lip (4px y=6..9)
        ".diIddCCCCcccd..",  # 10 plump rounded terracotta belly (y=10..12)
        "..diIddCCCcckd..",  # 11
        "...dkk.dcccck...",  # 12 smoothly curved pot base
        "........kkkkkk..",  # 13 grounded contact shadow
        "................",  # 14
        "................",  # 15
    ]
    return render_grid(rows, legend)


# ============================================================================
# 4. ph-pots (16x16) — Trio of Rounded Prehistoric Earthenware Storage Jars
# ============================================================================
def make_ph_pots() -> Image.Image:
    legend = {
        "k": c("kuro", 0),       # grounded contact shadow
        "d": c("darkwood", 0),   # dark earthenware outline / deep hollow mouth
        "h": c("darkwood", 1),   # inner mouth shadow
        "a": c("aka", 2),        # tall terracotta amphora shadow
        "A": c("aka", 4),        # tall terracotta amphora mid
        "L": c("aka", 5),        # tall terracotta amphora lit
        "H": c("aka", 6),        # tall terracotta amphora lip gleam
        "p": c("cream", 4),      # pale clay comb-pattern dot & cord tie
        "s": c("straw", 2),      # stretched rawhide lid shadow
        "S": c("straw", 4),      # stretched rawhide lid mid
        "W": c("straw", 5),      # stretched rawhide lid highlight
        "w": c("wood", 2),       # smoked-clay right jar shadow
        "M": c("wood", 4),       # smoked-clay right jar mid
        "N": c("wood", 5),       # smoked-clay right jar lit
        "c": c("cha", 2),        # front squat pot shadow
        "C": c("cha", 4),        # front squat pot mid
        "T": c("cha", 5),        # front squat pot lit
        "G": c("cha", 7),        # front squat pot rim highlight / chevron dot
    }
    # Rounded ceramic amphorae & pot silhouettes with tapered bases & elliptical 3/4 mouths
    rows = [
        "................",  # 0
        "..dddd..........",  # 1  back-left tall amphora curved lip
        ".dHHLLd...dddd..",  # 2  4px elliptical mouth + back-right rawhide lid arc
        ".dHdhAd..dWWSSd.",  # 3  hollow dark mouth on left; domed rawhide cover on right
        "..dLLAd..dWSSsd.",  # 4  front lip + 4px rounded lid cap
        "..dpApd...dpppd.",  # 5  cord-wrapped necks on both back jars
        ".dLLAaad.dNNMMwd",  # 6  swollen rounded bellies + front pot overlaps below
        "dLLpApaddGGGGdwd",  # 7  comb-dot pattern on left + front pot rim + right jar hip
        "dLLAAadGTddhCTwd",  # 8  front pot 4px elliptical hollow mouth + right jar belly
        ".dLAaaddGGGCTddd",  # 9  front pot sunlit lip + right jar base
        ".dLaaadTTCCCcd..",  # 10 plump rounded front pot belly (y=10..13)
        "..dddd.dTpGpCcd.",  # 11 incised dot ornament across front pot belly
        ".......dTTCCccd.",  # 12
        "........dccccd..",  # 13 tapered rounded pot base
        ".........kkkkk..",  # 14 grounded contact shadow
        "................",  # 15
    ]
    return render_grid(rows, legend)


# ============================================================================
# 5. ph-quern (16x16) — Ovoid Prehistoric Saddle Quern (갈판 + 갈돌)
# ============================================================================
def make_ph_quern() -> Image.Image:
    legend = {
        "k": c("kuro", 0),       # grounded shadow / crisp base outline
        "o": c("stone", 0),      # dark stone outline / chisel fissure
        "1": c("stone", 1),      # deep stone front-wall shadow
        "2": c("stone", 2),      # mid-dark stone front wall
        "3": c("stone", 3),      # mid stone
        "4": c("stone", 4),      # lit stone rim
        "5": c("stone", 5),      # bright 3/4 boulder slab rim
        "6": c("stone", 6),      # upper-left stone gleam
        "p": c("pavement", 2),   # worn concave saddle grinding trough
        "q": c("pavement", 3),   # upper trough surface
        "d": c("darkwood", 1),   # crisp contact shadow under rubbing stone
        "r": c("cedar", 2),      # cylindrical rubbing stone (갈돌) shadow
        "R": c("cedar", 4),      # rubbing stone warm river-cobble mid
        "M": c("cedar", 5),      # rubbing stone lit top
        "H": c("cedar", 6),      # rubbing stone gleam
        "y": c("yellow", 3),     # whole golden grain kernels
        "Y": c("yellow", 4),     # crushed golden meal
        "f": c("cream", 5),      # ground pale flour
        "F": c("cream", 6),      # bright flour highlight
    }
    # Boat/ovoid boulder saddle-quern silhouette (tapered rounded ends, dished trough, zero square box!)
    rows = [
        "................",  # 0
        "....ooooooo.....",  # 1  loaf-shaped rubbing stone (갈돌) resting crosswise on top
        "...oHHMMMRroo...",  # 2  rounded 3/4 top of rubbing stone
        "..o6MRRRRrr54o..",  # 3  ovoid granite slab back-rim emerges around rubbing stone
        ".o65dddddddq43o.",  # 4  shadow under rubbing stone inside concave trough
        ".o5qpYYFFfyqp4o.",  # 5  crushed golden grain & pale flour pooled in saddle basin
        "o65qpyFFffqqp43k",  # 6  widest mid-belly of ovoid boulder slab
        ".o54qpfffqqp43k.",  # 7
        ".o45554ff4443ok.",  # 8  sunlit front lip of dished slab with 2px flour dust
        ".o33221111111pk.",  # 9  chiseled rounded boulder front wall (y=9..12)
        "..o322o222111pk.",  # 10 tapered rounded stone base
        "..k222o21111pk..",  # 11
        "...ko111111kk...",  # 12 curved bottom of boulder slab
        "....kkkkkkkkkk..",  # 13 grounded contact shadow
        "................",  # 14
        "................",  # 15
    ]
    return render_grid(rows, legend)


# ============================================================================
# 6. ph-ribcage (64x48) — Colossal Fossil Ribcage Arch Rising from Earth Berms
# ============================================================================
def _cubic_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    u = 1.0 - t
    return (
        (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0],
        (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1],
    )


def _draw_rib_pair(
    img: Image.Image,
    *,
    cy_crown: float,
    x_attach_off: float,
    x_bulge_off: float,
    y_bulge: float,
    x_base_off: float,
    y_base: float,
    thick_top: float,
    thick_mid: float,
    thick_base: float,
    palette_tier: int,
    cracks_left: list[float],
    cracks_right: list[float],
) -> None:
    """Sculpt one paired curved 3/4 fossil rib arch + organic fossil vertebra."""
    cx = 31.5
    kuro0 = c("kuro", 0)
    wood0 = c("darkwood", 0)

    if palette_tier == 0:
        c_gleam = c("cream", 4)
        c_top = c("cream", 3)
        c_mid = c("cream", 2)
        c_shade = c("straw", 1)
        c_deep = c("straw", 0)
        c_out = kuro0
    elif palette_tier == 1:
        c_gleam = c("cream", 5)
        c_top = c("cream", 4)
        c_mid = c("cream", 3)
        c_shade = c("straw", 2)
        c_deep = c("wood", 2)
        c_out = kuro0
    else:
        c_gleam = c("cream", 6)
        c_top = c("cream", 5)
        c_mid = c("cream", 3)
        c_shade = c("straw", 2)
        c_deep = c("wood", 1)
        c_out = wood0

    for side in (-1.0, 1.0):
        cracks = cracks_left if side < 0 else cracks_right
        # Subtle natural fossil asymmetry
        asym_y = 0.5 if (side > 0 and palette_tier == 2) else 0.0
        p0 = (cx + side * x_attach_off, cy_crown)
        p1 = (cx + side * (x_bulge_off * 0.90), cy_crown - 1.4)
        p2 = (cx + side * (x_bulge_off * 1.13), y_bulge + asym_y)
        p3 = (cx + side * x_base_off, y_base)

        steps = 150
        samples: list[tuple[float, float, float]] = []
        for i in range(steps + 1):
            t = i / steps
            px, py = _cubic_bezier(p0, p1, p2, p3, t)
            if t < 0.42:
                u = t / 0.42
                rad = thick_top * (1 - u) + thick_mid * u
            else:
                u = (t - 0.42) / 0.58
                rad = thick_mid * (1 - u) + thick_base * u
            # Chipped weathered notch on right foreground rib
            if palette_tier == 2 and side > 0 and 0.46 <= t <= 0.52:
                rad *= 0.76
            samples.append((px, py, rad))

        for y in range(0, img.height):
            for x in range(0, img.width):
                fx, fy = x + 0.5, y + 0.5
                best_d = 999.0
                best_rad = 1.0
                best_dx = 0.0
                best_dy = 0.0
                best_t = 0.0
                for idx, (sx, sy, srad) in enumerate(samples):
                    dx = fx - sx
                    dy = fy - sy
                    d = math.hypot(dx, dy)
                    if d - srad < best_d - best_rad:
                        best_d = d
                        best_rad = srad
                        best_dx = dx
                        best_dy = dy
                        best_t = idx / steps

                if best_d <= best_rad + 1.05:
                    if best_d > best_rad:
                        put(img, x, y, c_out)
                    else:
                        nx = best_dx / max(0.35, best_rad)
                        ny = best_dy / max(0.35, best_rad)
                        lit = -0.80 * ny - 0.44 * nx
                        is_crack = any(abs(best_t - ct) < 0.017 and lit < 0.48 for ct in cracks)
                        # Longitudinal bone costal groove near inner-lower curve
                        is_groove = (0.20 < best_t < 0.75) and (-0.36 < lit < -0.18) and palette_tier >= 1
                        if is_crack:
                            put(img, x, y, c_deep)
                        elif is_groove:
                            put(img, x, y, c_shade)
                        elif lit > 0.50:
                            put(img, x, y, c_gleam)
                        elif lit > 0.12:
                            put(img, x, y, c_top)
                        elif lit > -0.26:
                            put(img, x, y, c_mid)
                        elif lit > -0.60:
                            put(img, x, y, c_shade)
                        else:
                            put(img, x, y, c_deep)

    # Organic butterfly-lobed 3/4 fossil vertebra + angled short neural crest (no turret/door!)
    vx = int(round(cx))
    vy = int(round(cy_crown))
    vw = 3 + palette_tier  # 3, 4, 5
    vh = 2 + (1 if palette_tier == 2 else 0)

    for dy in range(-vh - 2, vh + 2):
        for dx in range(-vw - 2, vw + 3):
            px, py = vx + dx, vy + dy
            # Short angled prehistoric neural spine knob leaning slightly upper-left (-1..+1)
            crest_x = dx + (1 if dy < -vh else 0)
            in_crest = abs(crest_x) <= 1 and (-vh - 2 <= dy <= -vh)
            # Winged transverse vertebra centrum (pinched slightly at bottom-center)
            pinch = 0.65 if (dy >= vh - 1 and abs(dx) <= 1) else 1.0
            in_body = (dx * dx) / ((vw + 0.6) ** 2) + (dy * dy) / ((vh * pinch + 0.5) ** 2) <= 1.0
            in_out = (
                (abs(crest_x) <= 2 and -vh - 3 <= dy <= -vh)
                or ((dx * dx) / ((vw + 1.6) ** 2) + (dy * dy) / ((vh * pinch + 1.5) ** 2) <= 1.0)
            )
            if in_crest or in_body:
                if in_crest:
                    col = c_gleam if crest_x <= 0 else c_mid
                elif dy <= -1:
                    col = c_gleam if (dx <= 1 and dy <= -2) else c_top
                elif dy == 0:
                    col = c_top if dx <= 0 else c_mid
                else:
                    # Subtle rounded bone hollow on centrum front face (warm deep bone, not black door!)
                    if abs(dx) <= 1 and dy == 1:
                        col = c_deep
                    else:
                        col = c_mid if dx < 0 else c_shade
                put(img, px, py, col)
            elif in_out:
                put(img, px, py, c_out)


def _build_eruption_berms_base() -> Image.Image:
    """Sculpt continuous craggy 3/4 earth-and-stone embankments BEFORE drawing ribs."""
    kuro0 = c("kuro", 0)
    so0, so1, so2, so3 = [c("soil", i) for i in range(4)]
    st2, st4, st5 = c("stone", 2), c("stone", 4), c("stone", 5)
    pv1, pv2 = c("pavement", 1), c("pavement", 2)

    berm = new_canvas(64, 48)
    # Left unified earth berm receding from foreground (x=2..20, y=45) to rear rib socket (x=11..18, y=30)
    fill_poly(berm, [(12, 30), (18, 30), (19, 37), (20, 43), (15, 45), (3, 45), (2, 40), (8, 35)], so2)
    fill_poly(berm, [(12, 30), (16, 30), (15, 36), (11, 41), (4, 42), (3, 39), (9, 35)], so3)
    fill_poly(berm, [(14, 37), (19, 37), (20, 43), (15, 45), (9, 45), (11, 41)], so1)

    # Right unified earth berm receding from foreground (x=43..61, y=45) to rear rib socket (x=45..51, y=30)
    fill_poly(berm, [(45, 30), (51, 30), (55, 35), (61, 40), (60, 45), (48, 45), (43, 43), (44, 37)], so2)
    fill_poly(berm, [(45, 30), (49, 30), (51, 36), (49, 42), (44, 42), (44, 37)], so3)
    fill_poly(berm, [(51, 34), (55, 35), (61, 40), (60, 45), (49, 45), (51, 40)], so1)

    # Embedded rock slabs at outer edges of the berms
    fill_poly(berm, [(3, 41), (7, 40), (8, 42), (3, 42)], st5)
    fill_poly(berm, [(3, 42), (8, 42), (7, 45), (3, 44)], st2)
    fill_poly(berm, [(55, 40), (59, 40), (60, 42), (55, 42)], st4)
    fill_poly(berm, [(55, 42), (60, 42), (59, 45), (55, 45)], pv1)

    return _apply_smart_outline_and_shadow(berm, so0, kuro0, shadow_rows=1)


def _decorate_rib_ground_sockets(img: Image.Image) -> None:
    """Collar ONLY the exact ground-entry tips of the 6 ribs with upturned earth, stone & ferns."""
    kuro0 = c("kuro", 0)
    so0, so1, so2, so3, so4 = [c("soil", i) for i in range(5)]
    st2, st4, st5 = c("stone", 2), c("stone", 4), c("stone", 5)
    pv1 = c("pavement", 1)
    f1, f2, f3, f4, f5 = [c("foliage", i) for i in range(1, 6)]
    l2, l3, l4 = c("lawn", 2), c("lawn", 3), c("lawn", 4)
    cr2, cr4, cr5 = c("cream", 2), c("cream", 4), c("cream", 5)

    def collar_socket(cx: int, cy: int, rx: int) -> None:
        # Small 2px upturned earth rim directly across the bottom tip of a rib
        for dx in range(-rx, rx + 1):
            put(img, cx + dx, cy, so4 if dx <= 0 else so2)
            put(img, cx + dx, cy + 1, so2 if dx < 0 else so1)
            if abs(dx) == rx:
                put(img, cx + dx, cy + 1, so0)

    # Exact rib ground-entry coordinates: back=(15.5,30.5)/(47.5,30.5), mid=(11.5,37.5)/(51.5,37.5), front=(9,43.5)/(54,43.5)
    collar_socket(15, 31, 2)
    collar_socket(48, 31, 2)
    collar_socket(12, 38, 2)
    collar_socket(51, 38, 2)
    collar_socket(9, 43, 3)
    collar_socket(54, 43, 3)

    # Foreground wedged rocks flanking the front hero rib sockets
    for px, py, col in [
        (12, 42, st5), (13, 42, st4), (14, 43, st4), (12, 43, st2), (13, 43, st2), (14, 44, pv1),
        (50, 42, st5), (51, 42, st4), (49, 43, st4), (50, 43, st2), (51, 43, pv1), (49, 44, pv1),
    ]:
        put(img, px, py, col)

    # Half-buried broken fossil bone shards jutting out at inner arch threshold
    for bx, by, col in [
        (17, 42, kuro0), (18, 41, cr5), (19, 41, cr5), (20, 42, cr4),
        (18, 42, cr4), (19, 42, cr2), (18, 43, kuro0), (19, 43, kuro0), (20, 43, kuro0),
        (44, 41, cr5), (45, 41, cr4), (43, 42, cr5), (44, 42, cr2),
        (43, 43, kuro0), (44, 43, kuro0), (45, 42, kuro0),
    ]:
        put(img, bx, by, col)

    # Organic arching prehistoric fern fronds sprouting from base berms
    def draw_fern_tuft(ox: int, oy: int) -> None:
        for dx, dy, col in [
            (0, 0, f2), (0, -1, l3), (-1, -2, l4), (-2, -2, f5), (-3, -1, l3),
            (1, -1, l3), (2, -2, l4), (3, -1, f4), (0, -2, f5),
        ]:
            put(img, ox + dx, oy + dy, col)

    draw_fern_tuft(6, 44)
    draw_fern_tuft(16, 34)
    draw_fern_tuft(57, 44)
    draw_fern_tuft(47, 34)

    # Slender jungle vine spiraling up the left foreground rib
    for vx, vy, col in [
        (7, 40, f2), (6, 39, l3), (5, 38, f4), (5, 37, l2),
        (6, 35, f3), (7, 34, l4), (6, 32, f4), (5, 31, f5), (5, 30, f2),
        (6, 28, l3), (7, 27, f4),
    ]:
        put(img, vx, vy, col)


def make_ph_ribcage() -> Image.Image:
    # Start with unified earth-and-rock berms on ground plane, then erupt ribs back-to-front!
    img = _build_eruption_berms_base()
    # Pair 0: Back arch
    _draw_rib_pair(
        img,
        cy_crown=6.0,
        x_attach_off=3.2,
        x_bulge_off=19.0,
        y_bulge=17.5,
        x_base_off=16.0,
        y_base=30.5,
        thick_top=1.7,
        thick_mid=2.0,
        thick_base=1.5,
        palette_tier=0,
        cracks_left=[0.38],
        cracks_right=[0.66],
    )
    # Pair 1: Middle arch
    _draw_rib_pair(
        img,
        cy_crown=9.5,
        x_attach_off=4.0,
        x_bulge_off=23.5,
        y_bulge=22.5,
        x_base_off=20.0,
        y_base=37.5,
        thick_top=2.1,
        thick_mid=2.5,
        thick_base=1.8,
        palette_tier=1,
        cracks_left=[0.30, 0.70],
        cracks_right=[0.44],
    )
    # Pair 2: Foreground hero arch
    _draw_rib_pair(
        img,
        cy_crown=13.5,
        x_attach_off=4.8,
        x_bulge_off=27.2,
        y_bulge=28.0,
        x_base_off=22.5,
        y_base=43.0,
        thick_top=2.5,
        thick_mid=3.0,
        thick_base=2.2,
        palette_tier=2,
        cracks_left=[0.34, 0.68],
        cracks_right=[0.28, 0.50, 0.78],
    )
    _decorate_rib_ground_sockets(img)
    return img


# ============================================================================
# 7. ph-rock-l (32x32) — Angular Diagonal-Faceted Prehistoric Boulder
# ============================================================================
def make_ph_rock_l() -> Image.Image:
    img = new_canvas(32, 32)
    st0, st1, st2, st3, st4, st5, st6 = [c("stone", i) for i in range(7)]
    pv1, pv2, pv3 = c("pavement", 1), c("pavement", 2), c("pavement", 3)
    as1 = c("asphalt", 1)
    kuro0 = c("kuro", 0)

    # Organic flared prehistoric boulder silhouette (wider sloped base, asymmetric chiseled peak)
    # 1. Broad 3/4 upper plateau (y=4..14, 10px deep 3/4 top surface!)
    fill_poly(img, [(9, 4), (17, 4), (22, 7), (19, 13), (11, 14), (6, 11)], st5)
    fill_poly(img, [(9, 4), (16, 4), (14, 9), (8, 10), (6, 8)], st6)        # upper-left gleam facet
    fill_poly(img, [(16, 4), (22, 7), (23, 12), (19, 13), (14, 9)], st4)    # mid-right top bevel

    # 2. Stepped eastern shoulder shelf (3/4 secondary top plane y=10..16)
    fill_poly(img, [(22, 10), (26, 12), (28, 16), (22, 17), (19, 13)], st4)
    fill_poly(img, [(22, 10), (25, 12), (23, 15), (20, 13)], st5)

    # 3. Diagonal & oblique craggy front cliff facets (NO vertical/horizontal brick grid!)
    # Far-left sunlit flared slope (x=2..11, y=11..26)
    fill_poly(img, [(6, 11), (11, 14), (9, 21), (4, 24), (2, 19)], st4)
    fill_poly(img, [(9, 21), (13, 19), (11, 27), (5, 26), (4, 24)], st3)
    # Central main oblique granite crag face (x=9..21, y=13..28)
    fill_poly(img, [(11, 14), (19, 13), (22, 20), (18, 28), (11, 27), (9, 21)], st2)
    fill_poly(img, [(11, 14), (17, 13), (15, 20), (10, 20)], pv3)           # upper-central facet
    # Diagonal protruding ridge facet across center-right (x=15..23, y=18..28)
    fill_poly(img, [(16, 19), (21, 17), (23, 22), (18, 28), (14, 27)], pv2)
    # Deep-shaded right talus cliff (x=19..29, y=13..27)
    fill_poly(img, [(19, 13), (22, 17), (28, 16), (30, 22), (26, 27), (18, 28), (22, 21)], pv1)
    fill_poly(img, [(25, 17), (28, 16), (30, 22), (26, 27), (23, 25)], as1)

    # Crisp 1px sunlit ridge highlights along 3/4 top-to-front cliff transitions
    draw_line(img, 6, 11, 11, 14, st6)
    draw_line(img, 11, 14, 19, 13, st5)
    draw_line(img, 22, 17, 27, 16, st5)
    # Stepped diagonal ridge highlight + crevice shadow (natural fracture!)
    draw_line(img, 11, 15, 9, 21, st1)
    draw_line(img, 10, 21, 15, 19, st4)
    draw_line(img, 19, 14, 22, 21, st1)
    draw_line(img, 22, 21, 19, 27, st0)
    draw_line(img, 11, 7, 15, 9, st3)  # subtle weathered top crack

    # Organic wedged talus cobbles at lower-left (x=4..9, y=24..28) & lower-right (x=25..29, y=24..27)
    fill_poly(img, [(5, 23), (8, 23), (10, 25), (4, 25)], st5)
    fill_poly(img, [(4, 25), (10, 25), (9, 28), (5, 27)], st2)
    for px, py, col in [
        (26, 24, st4), (27, 24, st4), (28, 25, st3),
        (25, 25, st3), (26, 25, pv2), (27, 26, pv1), (28, 26, as1),
        # Wild prehistoric grass tuft at base crevice (x=11..14, y=25..28)
        (12, 25, c("foliage", 5)), (11, 26, c("lawn", 4)), (12, 26, c("foliage", 3)),
        (13, 26, c("foliage", 5)), (12, 27, c("foliage", 1)), (13, 27, c("foliage", 2)),
    ]:
        put(img, px, py, col)

    return _apply_smart_outline_and_shadow(img, st0, kuro0, shadow_rows=2)


# ============================================================================
# 8. ph-rock-mossy (32x32) — Sloped Jungle Boulder Draped in Lush Moss & Ferns
# ============================================================================
def make_ph_rock_mossy() -> Image.Image:
    img = new_canvas(32, 32)
    st0, st1, st2, st3, st4, st5 = [c("stone", i) for i in range(6)]
    pv1, pv2, pv3 = c("pavement", 1), c("pavement", 2), c("pavement", 3)
    as1, as2 = c("asphalt", 1), c("asphalt", 2)
    f0, f1, f2, f3, f4, f5, f6 = [c("foliage", i) for i in range(7)]
    l1, l2, l3, l4, l5 = [c("lawn", i) for i in range(1, 6)]
    g3, g4 = c("green", 3), c("green", 4)
    m2, m3 = c("moss", 2), c("moss", 3)
    kuro0 = c("kuro", 0)

    # Asymmetric leaning jungle boulder + companion lower-left mossy stone (wide base x=2..30, tapered crown x=8..23!)
    # Main damp dark-basalt body flaring outward toward ground
    fill_poly(img, [(9, 5), (19, 5), (25, 9), (29, 17), (30, 24), (24, 28), (9, 28), (5, 22), (6, 12)], pv2)
    # Exposed wet basalt shoulder on upper-right (x=19..27, y=8..16)
    fill_poly(img, [(19, 7), (25, 9), (27, 15), (21, 16), (18, 12)], st4)
    fill_poly(img, [(20, 8), (24, 10), (23, 13), (19, 12)], st5)
    # Diagonal-fractured damp front & right basalt faces
    fill_poly(img, [(7, 14), (16, 15), (14, 27), (8, 27), (5, 21)], pv3)
    fill_poly(img, [(16, 15), (22, 15), (24, 21), (20, 28), (14, 28)], pv1)
    fill_poly(img, [(22, 15), (27, 15), (30, 23), (25, 27), (20, 28), (24, 21)], as1)

    # Companion mossy side-boulder nestled at lower-left (x=2..11, y=18..28 — breaks any barrel verticality!)
    fill_poly(img, [(4, 19), (9, 18), (11, 21), (3, 22)], l4)   # mossy 3/4 cap on side boulder
    fill_poly(img, [(3, 22), (11, 21), (10, 27), (4, 27), (2, 24)], pv2)
    fill_poly(img, [(8, 21), (11, 21), (10, 27), (8, 27)], as2)
    draw_line(img, 11, 20, 10, 27, kuro0)

    # Diagonal damp cleft across main stone + subtle algae/lichen patina
    draw_line(img, 17, 16, 14, 27, kuro0)
    draw_line(img, 22, 16, 24, 22, st0)
    for lx, ly in [(11, 25), (12, 26), (17, 26), (18, 27), (22, 26)]:
        put(img, lx, ly, m2)
        put(img, lx, ly - 1, m3)

    # Thick plush 3/4 emerald moss blanket capping main dome (y=4..16, 11px deep!)
    fill_poly(img, [(9, 5), (18, 4), (22, 7), (21, 13), (17, 16), (11, 15), (6, 13), (6, 9)], l2)
    fill_poly(img, [(9, 5), (17, 4), (19, 8), (13, 11), (7, 10), (7, 7)], l4)
    fill_poly(img, [(10, 5), (15, 5), (14, 8), (9, 8)], f5)

    # Multi-layered 2-4px moss cushion clusters
    clusters = [
        (10, 6, f6, g4, l3),
        (14, 5, f6, l5, l2),
        (18, 7, l5, l3, f2),
        (8, 9, f5, l4, f2),
        (12, 9, l5, g3, f2),
        (16, 10, l4, l2, f1),
        (19, 11, l4, f3, f1),
        (8, 12, l4, f3, f1),
        (12, 13, l4, l2, f1),
        (16, 13, l3, f2, f0),
        (5, 19, f5, l4, f2),  # moss cushion on lower-left companion stone
        (8, 19, l4, l2, f1),
    ]
    for cx, cy, hi, mid, lo in clusters:
        put(img, cx, cy, hi)
        put(img, cx + 1, cy, hi)
        put(img, cx - 1, cy + 1, mid)
        put(img, cx, cy + 1, mid)
        put(img, cx + 1, cy + 1, lo)

    # Hanging moss tendrils draping down diagonal clefts (x=15..18, y=15..23) & right shelf (x=22..27, y=17..21)
    for tx, ty, col in [
        (15, 15, l4), (16, 15, l3), (17, 15, f2),
        (15, 16, l3), (16, 16, f3), (17, 16, f1),
        (16, 17, l3), (17, 17, f2), (16, 18, f3), (15, 19, f2), (15, 20, f1), (15, 21, f0),
        (22, 17, l4), (23, 17, l4), (24, 17, l3), (25, 18, f3), (26, 18, f2),
        (22, 18, f3), (23, 18, f2), (24, 18, f1), (23, 19, f1), (24, 19, f0),
    ]:
        put(img, tx, ty, col)

    # 1px overhanging moss shadow onto wet stone below
    for x in range(6, 22):
        for y in range(13, 18):
            if img.getpixel((x, y)) in (pv3, pv2, pv1, st4) and img.getpixel((x, y - 1)) in (l2, l3, f1, f2, f0):
                put(img, x, y, kuro0 if x >= 15 else st0)

    # Arching prehistoric jungle fern frond sprouting from lower-center base cleft (x=12..19, y=24..28)
    for px, py, col in [
        (15, 27, f1), (15, 26, l3), (14, 25, l4), (13, 24, f5), (12, 25, l3),
        (16, 26, f3), (17, 25, l4), (18, 25, f5), (19, 26, f2), (15, 25, f6),
    ]:
        put(img, px, py, col)

    return _apply_smart_outline_and_shadow(img, f0, kuro0, shadow_rows=2)


# ============================================================================
# 9. ph-rock-outcrop (48x32) — Grass-Topped Prehistoric Bluff with Craggy Spurs
# ============================================================================
def make_ph_rock_outcrop() -> Image.Image:
    img = new_canvas(48, 32)
    st0, st1, st2, st3, st4, st5, st6 = [c("stone", i) for i in range(7)]
    pv1, pv2, pv3 = c("pavement", 1), c("pavement", 2), c("pavement", 3)
    as1 = c("asphalt", 1)
    so0, so1 = c("soil", 0), c("soil", 1)
    f0, f1, f2, f3, f4, f5 = [c("foliage", i) for i in range(6)]
    l2, l3, l4, l5 = [c("lawn", i) for i in range(2, 6)]
    g4 = c("green", 4)
    kuro0 = c("kuro", 0)

    # 1. Natural oblique-faceted craggy cliff bluff (NO straight vertical pillar grid!)
    # Far-left flared talus spur (x=2..13, y=11..27)
    fill_poly(img, [(6, 11), (13, 13), (10, 22), (5, 26), (2, 22), (4, 15)], st4)
    fill_poly(img, [(10, 22), (14, 19), (12, 27), (5, 26)], st3)
    # Left-center angled recession + oblique rock shelf (x=10..22, y=13..28)
    fill_poly(img, [(13, 13), (22, 13), (19, 21), (14, 19), (10, 22)], pv3)
    fill_poly(img, [(13, 20), (19, 19), (21, 22), (12, 23)], st4)  # angled 3/4 ledge cap
    fill_poly(img, [(12, 23), (21, 22), (19, 28), (12, 28)], st2)
    # Central bold protruding crag nose (angled ridge from x=24 at top -> x=22 at base: x=19..32)
    fill_poly(img, [(22, 13), (27, 13), (25, 29), (19, 28), (21, 21)], st4)  # sunlit left face of nose
    fill_poly(img, [(27, 13), (33, 13), (31, 28), (25, 29)], st2)            # mid-shaded right face of nose
    # Right-center diagonal cleft & stepped crag (x=31..40, y=12..28)
    fill_poly(img, [(33, 13), (40, 12), (37, 21), (31, 23)], pv2)
    fill_poly(img, [(31, 23), (37, 21), (39, 27), (31, 28)], pv1)
    # Far-right sloped dark talus shoulder (x=37..46, y=11..27)
    fill_poly(img, [(39, 11), (43, 13), (46, 21), (44, 26), (39, 27), (37, 21)], pv1)
    fill_poly(img, [(38, 17), (43, 17), (45, 19), (37, 20)], st3)            # stepped right rock ledge
    fill_poly(img, [(37, 20), (45, 19), (46, 23), (44, 26), (39, 27)], as1)

    # Organic diagonal/stepped geological fissures & sunlit ridge highlights (no `| | |` bars!)
    draw_line(img, 13, 14, 10, 21, st1)
    draw_line(img, 21, 14, 19, 21, st0)
    draw_line(img, 19, 22, 18, 27, st1)
    draw_line(img, 26, 14, 25, 28, st5)   # bright sunlit crest down the protruding central rock nose!
    draw_line(img, 33, 14, 31, 22, st0)
    draw_line(img, 31, 22, 33, 27, kuro0)
    draw_line(img, 39, 13, 37, 20, kuro0)

    # 2. Expansive 3/4 Grassy Meadow Plateau on Top (y=3..14, x=5..42 — 11px deep 3/4 turf plane!)
    fill_poly(
        img,
        [
            (9, 4), (18, 3), (29, 3), (38, 4), (42, 8),
            (41, 12), (35, 14), (25, 14), (15, 14), (7, 13), (5, 9),
        ],
        l3,
    )
    fill_poly(img, [(9, 4), (18, 3), (28, 3), (31, 7), (22, 10), (10, 10), (6, 8)], l4)

    # Clustered 2-4px Beodeul-style prehistoric grass tufts across the plateau
    tufts = [
        (10, 5, f5, l4), (15, 4, g4, l4), (21, 4, f5, l4), (27, 5, l5, l3), (33, 5, l4, l2),
        (8, 8, f5, l4), (13, 7, l5, l3), (19, 7, g4, l3), (25, 8, l4, l2), (37, 7, l4, f2),
        (11, 10, l5, l3), (17, 10, l4, l2), (23, 11, l4, f2), (29, 10, l4, f2), (38, 10, l3, f2),
        (14, 12, l4, f2), (21, 12, l4, f2), (27, 12, l3, f2), (34, 12, l3, f1),
    ]
    for tx, ty, hi, lo in tufts:
        put(img, tx, ty, hi)
        put(img, tx + 1, ty, hi)
        put(img, tx + 2, ty, lo)
        put(img, tx, ty + 1, lo)
        put(img, tx + 1, ty + 1, lo)

    # Embedded weathered boulder peeking out of the right meadow turf (x=31..36, y=6..9)
    for px, py, col in [
        (32, 6, st5), (33, 6, st5), (34, 6, st4),
        (31, 7, st6), (32, 7, st4), (33, 7, st3), (34, 7, st2), (35, 7, st2),
        (31, 8, f2), (32, 8, st2), (33, 8, st1), (34, 8, f1),
    ]:
        put(img, px, py, col)

    # Overhanging ragged turf lip + warm topsoil eave shadow at y=11..16
    lip_y = [
        11, 12, 12, 13, 13, 14, 13, 13, 14, 14, 15, 14, 13, 13, 14, 14, 13, 13,
        14, 15, 14, 13, 13, 14, 14, 13, 13, 14, 13, 13, 12, 12, 13, 12, 12, 11,
    ]
    for i, ly in enumerate(lip_y):
        x = 6 + i
        put(img, x, ly - 1, l4 if (i % 4 < 2) else l3)
        put(img, x, ly, f2 if (i % 3 != 0) else l2)
        put(img, x, ly + 1, so1 if (i % 2 == 0) else so0)
        if i % 6 == 2:
            put(img, x, ly + 1, f3)
            put(img, x, ly + 2, so0)

    # Grounded talus boulders & grass tufts along the foot of the bluff (y=24..29)
    fill_poly(img, [(5, 25), (9, 25), (10, 27), (4, 27)], st4)
    fill_poly(img, [(4, 27), (10, 27), (9, 29), (5, 28)], st2)
    fill_poly(img, [(33, 25), (37, 25), (38, 27), (32, 27)], st3)
    fill_poly(img, [(32, 27), (38, 27), (37, 29), (33, 29)], pv1)

    for mx, my in [(14, 19), (11, 26), (20, 27), (30, 27), (39, 17)]:
        put(img, mx, my, f5)
        put(img, mx + 1, my, l3)
        put(img, mx, my + 1, f1)

    return _apply_smart_outline_and_shadow(img, f0, kuro0, shadow_rows=2)


# ============================================================================
# 10. ph-rock-s (16x16) — Rounded Prehistoric Cobble with Companion Pebble
# ============================================================================
def make_ph_rock_s() -> Image.Image:
    legend = {
        "k": c("kuro", 0),       # grounded shadow / base outline
        "o": c("stone", 0),      # upper stone outline / natural chip
        "1": c("stone", 1),      # deep stone underside
        "2": c("stone", 2),      # shaded stone belly
        "3": c("stone", 3),      # mid stone
        "4": c("stone", 4),      # lit stone top
        "5": c("stone", 5),      # bright 3/4 stone dome
        "6": c("stone", 6),      # upper-left stone gleam
        "p": c("pavement", 1),   # cool right-side shadow
        "q": c("pavement", 2),   # cool mid-right stone
        "f": c("foliage", 1),    # moss shadow
        "m": c("foliage", 3),    # moss mid
        "M": c("foliage", 5),    # moss highlight
    }
    # Smoothly tapered rounded silhouette on all sides (no 7px flat left edge!)
    rows = [
        "................",  # 0
        "................",  # 1
        "................",  # 2
        ".....ooooo......",  # 3
        "...oo55554ok....",  # 4  5px rounded 3/4 sun-lit top dome (y=4..8)
        "..o56655443ok...",  # 5
        "..o55554433qk...",  # 6
        "..o45443332qpk..",  # 7
        "..o4332o22qpkk..",  # 8  natural stone chip + companion pebble on right
        "...o32222qko43k.",  # 9  tapered left curve + companion pebble 2px bright top
        "..kMM2221pk542k.",  # 10 emerald moss tuft + companion pebble rounded belly
        "..kfmM111pk21pk.",  # 11
        "...kkffkkkk1pkk.",  # 12 grounded stone base
        "....kkkkkkkkkkk.",  # 13 contact shadow
        ".....kkkkkkkkk..",  # 14
        "................",  # 15
    ]
    return render_grid(rows, legend)


GENERATORS = {
    "ph-menhir": (16, 32, make_ph_menhir),
    "ph-mushrooms": (16, 16, make_ph_mushrooms),
    "ph-pigment-pots": (16, 16, make_ph_pigment_pots),
    "ph-pots": (16, 16, make_ph_pots),
    "ph-quern": (16, 16, make_ph_quern),
    "ph-ribcage": (64, 48, make_ph_ribcage),
    "ph-rock-l": (32, 32, make_ph_rock_l),
    "ph-rock-mossy": (32, 32, make_ph_rock_mossy),
    "ph-rock-outcrop": (48, 32, make_ph_rock_outcrop),
    "ph-rock-s": (16, 16, make_ph_rock_s),
}


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate prehistoric-b04 sprites.")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR, help="Output directory")
    args = ap.parse_args()

    out_dir: Path = args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    for item_id, (exp_w, exp_h, fn) in GENERATORS.items():
        img = fn()
        if (img.width, img.height) != (exp_w, exp_h):
            raise RuntimeError(
                f"{item_id}: size {(img.width, img.height)} != expected {(exp_w, exp_h)}"
            )
        out_path = out_dir / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"Generated {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
