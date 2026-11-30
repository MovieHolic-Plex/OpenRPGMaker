#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator — Fallen Star (beodeul_city P2) Wave 3:
Medieval-fantasy dungeon / aqueduct / sewer / mining-valley storage & torch props (6 pieces).

Outputs 1x RGBA PNGs into ../pieces/:
  1. fs-p2-bd-aqueduct-sewer-torch-wall.png   (16x16)
  2. fs-p2-bd-aqueduct-sewer-barrel.png       (16x16)
  3. fs-p2-bd-aqueduct-sewer-crate.png        (16x16)
  4. fs-p2-bd-aqueduct-sewer-crate-stack.png  (16x32)
  5. fs-p2-bd-mining-valley-crates.png        (32x32)
  6. fs-p2-bd-aqueduct-sewer-bucket.png       (16x16)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parents[1] / "pieces"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(hx) for hx in hex_list]
        ramps[name] = cols
        for r, g, b, _ in cols:
            allowed.add((r, g, b))
    return ramps, allowed


def grid_to_img(rows: list[str], cmap: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != {w}: {row!r}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            px[x, y] = cmap[ch]
    return im


def set_px(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


# ---------------------------------------------------------------------------
# 1. fs-p2-bd-aqueduct-sewer-torch-wall.png (16x16)
# ---------------------------------------------------------------------------
def make_torch_wall(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        # Layered flame (cream core -> bright yellow -> rich orange -> deep ember rim)
        "W": R["cream"][6],     # #faf3dc white-hot core
        "Y": R["yellow"][5],    # #f8eca0 bright flame yellow
        "y": R["yellow"][4],    # #ecd060 warm gold yellow
        "g": R["yellow"][3],    # #d4ac38 deep gold
        "O": R["orange"][4],    # #e8a448 bright orange
        "o": R["orange"][3],    # #d07a2c rich flame orange
        "a": R["orange"][2],    # #a85420 dark amber
        "r": R["red"][3],       # #b84434 warm flame crimson
        "R": R["red"][2],       # #8e2a30 outer ember edge
        "m": R["red"][1],       # #641a30 deepest ember tip
        # Oil-cloth torch wrap
        "C": R["cream"][4],     # #e4d6a8 fire-lit cloth highlight
        "c": R["cream"][3],     # #cdbd92 lit cloth
        "l": R["cream"][2],     # #ab9a78 mid cloth
        "t": R["straw"][2],     # #857644 cloth fold
        "T": R["straw"][1],     # #5f5230 shaded oil cloth
        # Weathered oak timber torch shaft
        "1": R["wood"][0],      # #1e1420 soft darkwood left edge
        "2": R["wood"][1],      # #33202a dark wood
        "3": R["darkwood"][0],  # #140c14 deepest wood shadow
        "4": R["wood"][4],      # #7e5536 oak mid-light
        "5": R["wood"][5],      # #9b6f44 oak highlight
        "8": R["wood"][2],      # #4a2e2c oak shadow
        "9": R["wood"][3],      # #633f2e oak mid
        "A": R["darkwood"][2],  # #331e22 charred neck / deep grain
        # Forged iron sconce bracket, wall plate & ring
        "E": R["steel"][0],     # #1c1c2c forged iron outline
        "I": R["steel"][1],     # #30303f dark iron
        "H": R["steel"][2],     # #484a58 mid-dark iron
        "F": R["steel"][3],     # #646874 mid-light iron
        "G": R["steel"][4],     # #848a92 iron highlight / rivet
        "S": R["steel"][5],     # #a8aeb0 specular ring glint
        "K": R["kuro"][0],      # #14121f wall contact shadow
    }
    rows = [
        "................",  # 0
        ".......oy.......",  # 1 flickering flame tip
        "......rYYo......",  # 2 upper flame lick
        ".....rOWWya.....",  # 3 bright core forming
        "....ROYWWYyr....",  # 4 full lively flame belly
        "....mOyWYwOm....".replace("w", "y"),  # 5 warm turbulent middle
        ".....RaoOam.....",  # 6 glowing embers meeting pitch cloth
        ".....2Ccct1.....",  # 7 fire-lit cloth-wrapped head
        "...EGS1lT9HFE...",  # 8 forged iron sconce horns + cloth X-wrap
        "...EFGSGFHIIE...",  # 9 heavy forged iron holding ring
        "....EH2548IE....",  # 10 iron wall-plate top + oak torch shaft
        "....EG2598HE....",  # 11 riveted wall backplate + weathered shaft
        ".....E249AIE....",  # 12 lower wall strut + tapered oak shaft
        ".....EFGHIIK....",  # 13 lower iron clamping ring + wall shadow
        "......1483K.....",  # 14 timber butt protruding below clamp
        "......EHIK......",  # 15 forged iron end-cap & shadow
    ]
    return grid_to_img(rows, cmap)


# ---------------------------------------------------------------------------
# 2. fs-p2-bd-aqueduct-sewer-barrel.png (16x16)
# ---------------------------------------------------------------------------
def make_sewer_barrel(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        # Weathered dark-oak & aged cedar highlights (shifted darker/earthier than indoor P0)
        "1": R["wood"][0],      # #1e1420 left/top outline
        "2": R["wood"][1],      # #33202a dark rim
        "3": R["darkwood"][0],  # #140c14 right/bottom outline
        "M": R["darkwood"][1],  # #22141c deep base wood
        "A": R["darkwood"][2],  # #331e22 stave seam / lid recess shadow
        "B": R["darkwood"][3],  # #462a28 damp right-side oak
        "8": R["wood"][2],      # #4a2e2c dark oak stave
        "9": R["wood"][3],      # #633f2e mid-dark oak stave
        "4": R["wood"][4],      # #7e5536 weathered mid oak
        "7": R["wood"][5],      # #9b6f44 warm oak highlight
        "6": R["cedar"][4],     # #b88e5c top-left chime glint
        "5": R["cedar"][5],     # #d2ac78 bung & rim bright spot
        "s": R["soil"][2],      # #604034 earthy damp oak tone
        "w": R["straw"][1],     # #5f5230 subtle sewer-damp weathering
        # Rusted iron hoops (tarnished steel + oxidized rust patches)
        "E": R["steel"][0],     # #1c1c2c iron outline
        "I": R["steel"][1],     # #30303f dark iron
        "H": R["steel"][2],     # #484a58 mid iron
        "F": R["steel"][3],     # #646874 lit iron
        "G": R["steel"][4],     # #848a92 iron glint
        "K": R["steel"][5],     # #a8aeb0 hoop rivet specular
        "r": R["rooftile"][3],  # #a04a38 bright rust patch
        "u": R["brick"][3],     # #893437 mid rust oxidation
        "z": R["brick"][2],     # #6b2c2b dark rust shadow
        "L": R["kuro"][0],      # #14121f ground contact shadow
    }
    rows = [
        "................",  # 0
        ".....122213.....",  # 1 curved back chime outline
        "...1466774983...",  # 2 raised 3/4 oval back rim
        "..1689A94A8B83..",  # 3 recessed lid planks with vertical plank seams
        "..1749A45A9sB3..",  # 4 plank seams + raised cork bung (x=8 '5', ring 'A')
        "..167487489483..",  # 5 crisp 3/4 oval front chime lip
        "..EFu657494zIE..",  # 6 upper rusted hoop sides + front lid lip
        "..1FGKrFFuHI83..",  # 7 upper rusted iron hoop with rivet & rust patches
        "..19A7489sA8B3..",  # 8 weathered oak belly staves & dark vertical seams
        "..14A67849AwB3..",  # 9 belly stave bulge with damp lower-right tone
        "..14A7489sA8A3..",  # 10 lower belly staves
        "..EFr498s9zIIE..",  # 11 lower rusted iron hoop sides
        "...EFKuFHuzIEL..",  # 12 lower rusted iron hoop front + shadow start
        "...1849As8BM3L..",  # 13 tapered bottom dark-oak skirt staves
        "....12MMM333L...",  # 14 curved barrel base
        "......LLLLLL....",  # 15 opaque ground contact shadow
    ]
    return grid_to_img(rows, cmap)


# ---------------------------------------------------------------------------
# Reusable hand-crafted 3/4 oak crate builder (used by sprites 3, 4, 5)
# ---------------------------------------------------------------------------
def draw_crate(
    im: Image.Image,
    R: dict[str, list[tuple[int, int, int, int]]],
    x0: int,
    y0: int,
    w: int,
    h: int,
    top_h: int = 5,
    brace_dir: str = "/",
    tone: str = "oak",
    iron_straps: bool = False,
) -> None:
    """
    Draws a sturdy 3/4 wooden supply crate inside [x0 .. x0+w-1, y0 .. y0+h-1]
    matching P0 fs-p0-crate craft:
      - 1px notched back-top corners for true 3/4 perspective
      - Soft darkwood/steel outlines (zero #000000)
      - Multi-plank 3/4 lid with horizontal plank seams, woodgrain & corner nails
      - Framed front with overhang shadow, vertical stiles, recessed horizontal slats,
        2px beveled diagonal brace with cast shadow, and iron nails/straps.
    """
    out_tl = R["wood"][0]       # #1e1420
    out_top = R["wood"][1]      # #33202a
    out_br = R["darkwood"][0]   # #140c14
    base_dk = R["darkwood"][1]  # #22141c
    crevice = R["darkwood"][2]  # #331e22
    recess_dk = R["darkwood"][3]  # #462a28

    if tone == "cedar":
        lid_ramp = [R["cedar"][6], R["cedar"][5], R["cedar"][4], R["cedar"][3], R["wood"][4], R["wood"][3]]
        frame_lt = R["cedar"][4]
        frame_md = R["wood"][5]
        frame_sh = R["wood"][3]
        slat_lt = R["wood"][4]
        slat_dk = R["wood"][3]
        brace_hi = R["cedar"][5]
        brace_md = R["cedar"][4]
    elif tone == "walnut":
        lid_ramp = [R["cedar"][5], R["cedar"][4], R["wood"][5], R["wood"][4], R["wood"][3], R["wood"][2]]
        frame_lt = R["wood"][5]
        frame_md = R["wood"][4]
        frame_sh = R["wood"][2]
        slat_lt = R["wood"][3]
        slat_dk = R["wood"][2]
        brace_hi = R["cedar"][4]
        brace_md = R["wood"][5]
    else:  # standard weathered sewer/village oak
        lid_ramp = [R["cedar"][6], R["cedar"][5], R["cedar"][4], R["wood"][5], R["wood"][4], R["wood"][3]]
        frame_lt = R["wood"][6]
        frame_md = R["wood"][5]
        frame_sh = R["wood"][3]
        slat_lt = R["wood"][4]
        slat_dk = R["wood"][3]
        brace_hi = R["cedar"][5]
        brace_md = R["wood"][6]

    nail_hi = R["steel"][5]     # #a8aeb0
    nail_lt = R["steel"][4]     # #848a92
    nail_md = R["steel"][3]     # #646874
    nail_dk = R["steel"][2]     # #484a58
    iron_out = R["steel"][1]    # #30303f

    x1 = x0 + w - 1
    y1 = y0 + h - 1
    y_lip = y0 + top_h - 1

    # 1. Notched top back edge (y0): [x0+1 .. x1-1]
    set_px(im, x0 + 1, y0, out_tl)
    for x in range(x0 + 2, x1 - 1):
        set_px(im, x, y0, out_top)
    set_px(im, x1 - 1, y0, out_br)

    # 2. 3/4 Top Plank Plane (y0+1 .. y_lip)
    seam_row = y0 + max(2, (top_h) // 2 + 1)
    if seam_row >= y_lip:
        seam_row = y_lip - 1

    for y in range(y0 + 1, y_lip + 1):
        set_px(im, x0, y, out_tl)
        set_px(im, x1, y, out_br)
        for x in range(x0 + 1, x1):
            t = (x - (x0 + 1)) / max(1, (w - 3))
            idx = min(len(lid_ramp) - 1, int(t * (len(lid_ramp) - 0.5)))
            if y == y_lip:
                # Crisp sunlit front edge of top lid
                col = lid_ramp[max(0, idx - 1)] if t < 0.78 else lid_ramp[idx]
            elif y == seam_row:
                # Horizontal plank seam across the 3/4 lid
                col = R["wood"][3] if ((x + y) % 4 != 0) else R["wood"][2]
            else:
                # Subtle plank grain variation
                grain = -1 if ((x * 3 + y * 5) % 7 == 0 and idx > 0) else (1 if ((x + y) % 5 == 0 and idx + 1 < len(lid_ramp)) else 0)
                col = lid_ramp[idx + grain]
            set_px(im, x, y, col)

    # Optional board joint notch on upper plank for wider crates
    if w >= 14 and seam_row - 1 > y0 + 1:
        jx = x0 + w // 2 + 1
        set_px(im, jx, y0 + 1, R["wood"][3])
        set_px(im, jx, y0 + 2, R["wood"][3])

    # Lid corner nails / iron corner plates
    set_px(im, x0 + 1, y0 + 1, nail_lt)
    set_px(im, x1 - 1, y0 + 1, nail_md)
    set_px(im, x0 + 1, y_lip, nail_hi)
    set_px(im, x1 - 1, y_lip, nail_md)
    if iron_straps:
        set_px(im, x0 + 2, y0 + 1, nail_md)
        set_px(im, x1 - 2, y0 + 1, nail_dk)
        set_px(im, x0 + 2, y_lip, nail_lt)
        set_px(im, x1 - 2, y_lip, nail_dk)

    # 3. Front Vertical Face (y_lip+1 .. y1)
    y_front_top = y_lip + 1
    y_rail_bot = y1 - 1

    # Row y_front_top: under-lip overhang shadow + top frame corners
    set_px(im, x0, y_front_top, out_tl)
    set_px(im, x0 + 1, y_front_top, nail_md)
    for x in range(x0 + 2, x1 - 1):
        set_px(im, x, y_front_top, crevice if x < x1 - 2 else recess_dk)
    set_px(im, x1 - 1, y_front_top, nail_dk)
    set_px(im, x1, y_front_top, out_br)

    # Interior recessed slats + left/right vertical frame stiles
    slat_start = y_front_top + 1
    slat_end = y_rail_bot - 1
    ix0 = x0 + 3 if w >= 13 else x0 + 2
    ix1 = x1 - 3 if w >= 13 else x1 - 2

    for y in range(slat_start, slat_end + 1):
        set_px(im, x0, y, out_tl)
        set_px(im, x1, y, out_br)
        # Left lit vertical stile
        set_px(im, x0 + 1, y, frame_lt if y < (slat_start + slat_end) // 2 else frame_md)
        if ix0 > x0 + 2:
            set_px(im, x0 + 2, y, frame_md if (y % 2 == 0) else slat_lt)
        # Right shaded vertical stile
        set_px(im, x1 - 1, y, R["wood"][2])
        if ix1 < x1 - 2:
            set_px(im, x1 - 2, y, frame_sh if (y % 2 == 0) else R["wood"][2])

        # Recessed horizontal slats with dark plank grooves
        rel_y = y - slat_start
        is_groove = (rel_y % 3 == 2)
        for x in range(ix0, ix1 + 1):
            if x == ix0 or y == slat_start:
                # Inner frame shadow on top & left of recessed panel
                set_px(im, x, y, crevice)
            elif is_groove:
                set_px(im, x, y, crevice if (x % 3 != 0) else base_dk)
            else:
                t = (x - ix0) / max(1, (ix1 - ix0))
                set_px(im, x, y, slat_lt if t < 0.55 else (slat_dk if t < 0.85 else recess_dk))

    # Diagonal wooden brace across [ix0 .. ix1, slat_start .. slat_end]
    span_x = max(1, ix1 - ix0)
    span_y = max(1, slat_end - slat_start)
    for step in range(max(span_x, span_y) + 1):
        t = step / max(1, max(span_x, span_y))
        bx = round(ix0 + t * span_x)
        by = round((slat_end - t * span_y) if brace_dir == "/" else (slat_start + t * span_y))
        set_px(im, bx, by, brace_hi)
        if bx + 1 <= ix1:
            set_px(im, bx + 1, by, brace_md)
        if by + 1 <= slat_end:
            set_px(im, bx, by + 1, base_dk)

    # Nail heads at ends of diagonal brace
    if brace_dir == "/":
        set_px(im, ix0, slat_end, nail_lt)
        set_px(im, ix1, slat_start, nail_lt)
    else:
        set_px(im, ix0, slat_start, nail_lt)
        set_px(im, ix1, slat_end, nail_md)

    # Bottom horizontal frame rail (y_rail_bot)
    set_px(im, x0, y_rail_bot, out_tl)
    set_px(im, x0 + 1, y_rail_bot, nail_md)
    for x in range(x0 + 2, x1 - 1):
        t = (x - (x0 + 2)) / max(1, w - 5)
        col = frame_md if t < 0.35 else (slat_lt if t < 0.7 else frame_sh)
        set_px(im, x, y_rail_bot, col)
    set_px(im, x1 - 1, y_rail_bot, iron_out)
    set_px(im, x1, y_rail_bot, out_br)

    if iron_straps:
        # Extra forged iron corner bracket plates for heavy shipping crates
        set_px(im, x0 + 2, y_front_top, nail_dk)
        set_px(im, x1 - 2, y_front_top, iron_out)
        set_px(im, x0 + 2, y_rail_bot, nail_dk)
        set_px(im, x1 - 2, y_rail_bot, iron_out)

    # Base darkwood grounding row (y1)
    set_px(im, x0, y1, out_tl)
    for x in range(x0 + 1, x1 + 1):
        set_px(im, x, y1, base_dk if x < x0 + w // 2 else out_br)


# ---------------------------------------------------------------------------
# 3. fs-p2-bd-aqueduct-sewer-crate.png (16x16)
# ---------------------------------------------------------------------------
def make_sewer_crate(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw_crate(im, R, x0=1, y0=1, w=14, h=14, top_h=5, brace_dir="/", tone="oak", iron_straps=False)
    # Opaque right-bottom ground contact shadow
    for x in range(2, 15):
        set_px(im, x, 15, R["kuro"][0])
    set_px(im, 15, 14, R["kuro"][0])
    return im


# ---------------------------------------------------------------------------
# 4. fs-p2-bd-aqueduct-sewer-crate-stack.png (16x32)
# ---------------------------------------------------------------------------
def make_sewer_crate_stack(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    # Lower sturdy oak crate (x=1..14, y=15..30), showing exposed 3/4 top lid ledge
    draw_crate(im, R, x0=1, y0=15, w=14, h=16, top_h=5, brace_dir="/", tone="walnut", iron_straps=True)
    for x in range(2, 15):
        set_px(im, x, 31, R["kuro"][0])
    set_px(im, 15, 30, R["kuro"][0])

    # Slightly offset upper crate (x=3..13, y=3..16) resting on the lower crate's 3/4 lid
    draw_crate(im, R, x0=3, y0=3, w=11, h=14, top_h=5, brace_dir="\\", tone="cedar", iron_straps=False)

    # Crisp opaque contact shadow cast by upper crate onto lower crate's 3/4 lid (y=17, x=3..13)
    for x in range(3, 14):
        set_px(im, x, 17, R["darkwood"][0] if x >= 6 else R["darkwood"][1])
    # Right-side shadow cast on lower lid (x=14, y=16..17)
    set_px(im, 13, 16, R["darkwood"][0])
    return im


# ---------------------------------------------------------------------------
# 5. fs-p2-bd-mining-valley-crates.png (32x32)
# ---------------------------------------------------------------------------
def make_mining_valley_crates(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Bottom-Left heavy shipping crate (x=1..15, y=15..30)
    draw_crate(im, R, x0=1, y0=15, w=15, h=16, top_h=5, brace_dir="\\", tone="oak", iron_straps=True)

    # Bottom-Right staggered heavy shipping crate (x=16..30, y=16..30)
    draw_crate(im, R, x0=16, y0=16, w=15, h=15, top_h=5, brace_dir="/", tone="walnut", iron_straps=True)

    # Fill snug contact seam between the two bottom crates (no awkward gap!)
    set_px(im, 15, 16, R["darkwood"][0])
    for y in range(17, 31):
        set_px(im, 15, y, R["darkwood"][0])
        set_px(im, 16, y, R["darkwood"][1] if y < 21 else R["wood"][0])

    # Opaque ground contact shadow (ZERO semi-transparent pixels)
    for x in range(2, 31):
        set_px(im, x, 31, R["kuro"][0])
    set_px(im, 31, 29, R["kuro"][0])
    set_px(im, 31, 30, R["kuro"][0])

    # Top perched shipping crate (x=8..23, y=3..17) with strong 6px 3/4 top plane
    draw_crate(im, R, x0=8, y0=3, w=16, h=15, top_h=6, brace_dir="\\", tone="cedar", iron_straps=True)

    # Crisp contact shadow cast by top crate across both lower crates' 3/4 top lids
    for x in range(8, 25):
        set_px(im, x, 18, R["darkwood"][0] if x >= 15 else R["darkwood"][1])
    set_px(im, 24, 17, R["darkwood"][1])

    # Draped canvas cloth corner on right side of perched crate (x=17..22, y=4..12)
    c0, c1, c2, c3, c4, c5 = (
        R["cream"][0], R["cream"][1], R["cream"][2], R["cream"][3], R["cream"][4], R["cream"][5]
    )
    cloth_pixels = [
        # On 3/4 top plane (y=4..8)
        (18, 4, c2), (19, 4, c3), (20, 4, c4), (21, 4, c2),
        (17, 5, c2), (18, 5, c4), (19, 5, c5), (20, 5, c4), (21, 5, c3), (22, 5, c1),
        (17, 6, c1), (18, 6, c3), (19, 6, c4), (20, 6, c3), (21, 6, c2), (22, 6, c1),
        (18, 7, c2), (19, 7, c4), (20, 7, c5), (21, 7, c3), (22, 7, c2),
        # Folding over the front-right lip (y=8..12)
        (18, 8, c3), (19, 8, c5), (20, 8, c4), (21, 8, c3), (22, 8, c1),
        (18, 9, c0), (19, 9, c3), (20, 9, c4), (21, 9, c2), (22, 9, c0),
        (19, 10, c0), (20, 10, c3), (21, 10, c2), (22, 10, R["darkwood"][2]),
        (20, 11, c0), (21, 11, c1),
        (20, 12, R["darkwood"][2]),
    ]
    for cx, cy, col in cloth_pixels:
        set_px(im, cx, cy, col)

    # Coiled hemp rope resting on top plane beside the cloth (x=11..16, y=5..10)
    r0, r1, r2, r3, r4 = (
        R["straw"][0], R["straw"][1], R["straw"][2], R["straw"][3], R["straw"][4]
    )
    rope_pixels = [
        (12, 5, r2), (13, 5, r4), (14, 5, r3), (15, 5, r2),
        (11, 6, r2), (12, 6, r3), (13, 6, r0), (14, 6, r1), (15, 6, r3), (16, 6, r1),
        (12, 7, r1), (13, 7, r3), (14, 7, r4), (15, 7, r2),
        # Rope tail hanging over front lip
        (14, 8, r3), (15, 8, r1),
        (14, 9, r2), (15, 9, R["darkwood"][2]),
        (14, 10, r1),
    ]
    for rx, ry, col in rope_pixels:
        set_px(im, rx, ry, col)

    return im


# ---------------------------------------------------------------------------
# 6. fs-p2-bd-aqueduct-sewer-bucket.png (16x16)
# ---------------------------------------------------------------------------
def make_sewer_bucket(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        # Curved steel bail handle & twin iron bands
        "E": R["steel"][0],     # #1c1c2c iron outline
        "I": R["steel"][1],     # #30303f dark iron
        "H": R["steel"][2],     # #484a58 mid-dark iron
        "F": R["steel"][3],     # #646874 mid-light iron
        "G": R["steel"][4],     # #848a92 bright steel
        "S": R["steel"][5],     # #a8aeb0 specular steel
        "J": R["steel"][6],     # #cdd2d0 top bail glint
        # Clear blue-tinted water inside open 3/4 rim
        "w": R["glass"][6],     # #c4e0e4 bright water glint
        "W": R["blue"][5],      # #a0c0e0 crisp light-blue ripple
        "b": R["blue"][4],      # #6c98cc clear sky-blue water
        "B": R["blue"][3],      # #4470b0 mid blue water
        "d": R["blue"][2],      # #2c4c90 deep blue water
        "n": R["blue"][1],      # #1c3068 inner rim water shadow
        # Weathered oak staves & open rim
        "1": R["wood"][0],      # #1e1420 left/top wood outline
        "2": R["wood"][1],      # #33202a dark wood rim
        "3": R["darkwood"][0],  # #140c14 right/bottom wood outline
        "M": R["darkwood"][1],  # #22141c base darkwood
        "A": R["darkwood"][2],  # #331e22 stave seam
        "v": R["darkwood"][3],  # #462a28 shaded right stave
        "8": R["wood"][2],      # #4a2e2c stave groove
        "9": R["wood"][3],      # #633f2e mid-dark oak
        "4": R["wood"][4],      # #7e5536 weathered mid oak
        "7": R["wood"][5],      # #9b6f44 lit oak stave
        "6": R["wood"][6],      # #b88c5c rim highlight
        "5": R["cedar"][5],     # #d2ac78 brightest front rim bevel
        "L": R["kuro"][0],      # #14121f ground contact shadow
    }
    rows = [
        "................",  # 0
        ".....EGJSHE.....",  # 1 curved steel bail handle crown
        "...ESF....HFE...",  # 2 arched bail sides with clean air gap underneath
        "..EG16567491FE..",  # 3 bail sides + curved wooden back rim
        "..EF6nbBBdn4HE..",  # 4 handle lugs + inner wet rim & blue water top
        "..IH5nWwBbd9IE..",  # 5 wide 3/4 water surface with bright ripple glint
        "..167dBWbBd983..",  # 6 lower water oval inside open rim
        "..1465567498A3..",  # 7 crisp 3/4 front wooden rim lip
        "..EFGSJGFHIIIE..",  # 8 upper forged-iron band wrapping bucket
        "..197867849Av3..",  # 9 upper weathered oak staves with vertical seams
        "...14874A98v3...",  # 10 tapered middle oak staves
        "...19874A9vM3...",  # 11 lower oak staves
        "...EFSGGFHIIEL..",  # 12 lower forged-iron band + shadow start
        "...194798vMM3L..",  # 13 tapered oak bottom chime
        "....12MMM333L...",  # 14 curved bucket base
        ".....LLLLLLL....",  # 15 opaque ground contact shadow
    ]
    return grid_to_img(rows, cmap)


def verify_image(
    path: Path,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
) -> dict[str, int | str]:
    im = Image.open(path)
    if im.mode != "RGBA":
        raise AssertionError(f"{path.name}: expected RGBA, got {im.mode}")
    if im.size != expected_size:
        raise AssertionError(f"{path.name}: expected size {expected_size}, got {im.size}")

    pv = 0
    av = 0
    pb = 0
    opaque = 0
    for r, g, b, a in im.getdata():
        if a not in (0, 255):
            av += 1
        if a > 0:
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pb += 1
            if (r, g, b) not in allowed_rgb:
                pv += 1
    return {
        "name": path.name,
        "size": f"{im.width}x{im.height}",
        "opaque_px": opaque,
        "palette_violations": pv,
        "alpha_violations": av,
        "pure_black": pb,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, allowed_rgb = load_palette()

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fs-p2-bd-aqueduct-sewer-torch-wall.png", (16, 16), make_torch_wall(ramps)),
        ("fs-p2-bd-aqueduct-sewer-barrel.png", (16, 16), make_sewer_barrel(ramps)),
        ("fs-p2-bd-aqueduct-sewer-crate.png", (16, 16), make_sewer_crate(ramps)),
        ("fs-p2-bd-aqueduct-sewer-crate-stack.png", (16, 32), make_sewer_crate_stack(ramps)),
        ("fs-p2-bd-mining-valley-crates.png", (32, 32), make_mining_valley_crates(ramps)),
        ("fs-p2-bd-aqueduct-sewer-bucket.png", (16, 16), make_sewer_bucket(ramps)),
    ]

    for filename, expected_size, img in specs:
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        stats = verify_image(out_path, expected_size, allowed_rgb)
        print(json.dumps(stats))
        assert stats["palette_violations"] == 0, f"Palette violation in {filename}"
        assert stats["alpha_violations"] == 0, f"Alpha violation in {filename}"
        assert stats["pure_black"] == 0, f"Pure black pixel in {filename}"


if __name__ == "__main__":
    main()
