#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c17_b03 (세탁소·코인빨래방·수선실·맞춤양복점 10종)
1-Pass Blank-Slate Pixel Art Generator (object-gen-v2, fable-city.json locked)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


# ---------------------------------------------------------------------------
# Strict binary-alpha integer pixel primitives (zero anti-aliasing, zero pv/av)
# ---------------------------------------------------------------------------
def new_canvas(w_tiles: int, h_tiles: int) -> Image.Image:
    return Image.new("RGBA", (w_tiles * 16, h_tiles * 16), (0, 0, 0, 0))


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    """Inclusive rectangle [x0..x1] x [y0..y1]."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, c)


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, c)


def frame(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    hline(img, x0, x1, y0, c)
    hline(img, x0, x1, y1, c)
    vline(img, x0, y0, y1, c)
    vline(img, x1, y0, y1, c)


def line_px(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def ellipse_fill(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
) -> None:
    ix0 = int(cx - rx - 1)
    ix1 = int(cx + rx + 1)
    iy0 = int(cy - ry - 1)
    iy1 = int(cy + ry + 1)
    for y in range(iy0, iy1 + 1):
        for x in range(ix0, ix1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                px(img, x, y, c)


def draw_shadow_slab(img: Image.Image, x0: int, y0: int, x1: int, y1: int) -> None:
    """Crisp opaque bottom-right ground contact shadow using dark asphalt/pavement tones."""
    rect(img, x0, y0, x1, y1, R["pavement"][0])
    hline(img, x0 + 1, x1 - 1, y0, R["asphalt"][0])
    vline(img, x0, y0 + 1, y1 - 1, R["asphalt"][0])


# ---------------------------------------------------------------------------
# 1. mo2k-c17-coin-washer-row (3x3 = 48x48, Form-Class A)
#    24시 코인빨래방 대형 드럼세탁기 2연식
# ---------------------------------------------------------------------------
def gen_coin_washer_row() -> Image.Image:
    img = new_canvas(3, 3)  # 48x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    gl = R["glass"]
    ku = R["kuro"]
    pk = R["pink"]
    tl = R["teal"]
    yl = R["yellow"]
    gn = R["green"]
    og = R["orange"]

    # Ground contact shadow (bottom-right)
    rect(img, 4, 44, 46, 46, R["pavement"][0])
    rect(img, 45, 9, 46, 45, R["pavement"][0])
    px(img, 3, 45, R["pavement"][1])
    px(img, 46, 8, R["pavement"][1])

    # Heavy commercial steel plinth base (y=41..44)
    rect(img, 2, 41, 44, 44, ku[1])
    hline(img, 2, 44, 41, ku[0])
    hline(img, 3, 43, 42, ku[2])
    # Leveling rubber feet & drain trap covers
    for fx in (5, 20, 26, 41):
        rect(img, fx, 43, fx + 2, 45, ku[0])
        px(img, fx + 1, 43, ku[3])
    rect(img, 18, 42, 21, 43, st[2])
    rect(img, 39, 42, 42, 43, st[2])

    # Main cabinet outer contour (x=2..44, y=4..41) — strictly parallel vertical sides!
    rect(img, 2, 4, 44, 41, st[0])

    # CLASS A TOP PLANE: y=5..11 (7px deep brushed stainless top deck!)
    rect(img, 3, 5, 43, 11, cw[4])
    hline(img, 3, 43, 5, cw[5])
    hline(img, 3, 22, 6, wh[5])
    # Subtle brushed steel horizontal grain on top plane
    for gx in range(5, 41, 6):
        hline(img, gx, gx + 3, 8, cw[3])
        hline(img, gx + 2, gx + 4, 10, st[5])
    # Center machine divider seam on top plane
    vline(img, 23, 4, 12, st[1])
    vline(img, 24, 5, 11, cw[5])

    # Twin recessed top soap/softener dispenser hatches
    for hx in (7, 28):
        rect(img, hx, 6, hx + 6, 9, st[3])
        hline(img, hx, hx + 6, 6, st[1])
        rect(img, hx + 1, 7, hx + 5, 8, cw[5])
        px(img, hx + 3, 8, st[4])

    # Cozy laundromat detail on right machine top: small pastel detergent bottle & folded towel
    # Folded mint towel on left-center top (x=16..21, y=3..8)
    rect(img, 16, 4, 21, 8, tl[4])
    hline(img, 16, 21, 3, tl[2])
    hline(img, 16, 21, 4, tl[5])
    hline(img, 16, 21, 6, wh[5])
    hline(img, 16, 21, 8, tl[2])
    vline(img, 15, 4, 8, tl[1])
    vline(img, 22, 4, 8, tl[1])
    # Orange detergent bottle on right top (x=37..40, y=2..8)
    rect(img, 37, 4, 40, 8, og[4])
    hline(img, 38, 39, 2, bl[4])
    hline(img, 37, 40, 3, og[5])
    px(img, 38, 6, wh[6])
    px(img, 39, 6, wh[5])
    vline(img, 36, 4, 8, og[1])
    vline(img, 41, 4, 8, og[1])

    # Crisp 1px front lip highlight + 1px under-lip eave shadow
    hline(img, 3, 43, 11, wh[6])
    px(img, 23, 11, st[2])
    hline(img, 3, 43, 12, st[1])

    # Control fascia header band (y=13..20): pastel-blue 24h laundromat trim + brushed steel console
    for ux0, ux1 in ((3, 22), (24, 43)):
        # Upper blue laundromat accent strip
        rect(img, ux0, 13, ux1, 15, bl[3])
        hline(img, ux0, ux1, 13, bl[4])
        # Brushed steel control panel
        rect(img, ux0, 16, ux1, 20, st[5])
        hline(img, ux0, ux1, 20, st[2])

        # Number badge on left ("1" / "2")
        rect(img, ux0 + 1, 14, ux0 + 3, 18, wh[6])
        px(img, ux0 + 2, 15, bl[1])
        px(img, ux0 + 2, 16, bl[1])
        px(img, ux0 + 2, 17, bl[1])

        # Digital LED countdown timer window
        rect(img, ux0 + 5, 15, ux0 + 10, 18, ku[0])
        px(img, ux0 + 6, 16, gn[4])
        px(img, ux0 + 7, 16, gn[5])
        px(img, ux0 + 6, 17, gn[4])
        px(img, ux0 + 9, 16, gn[5])
        px(img, ux0 + 9, 17, gn[4])

        # Temp selector LED buttons
        px(img, ux0 + 12, 16, R["red"][4])
        px(img, ux0 + 13, 16, yl[4])
        px(img, ux0 + 14, 16, bl[4])
        hline(img, ux0 + 12, ux0 + 14, 18, st[3])

        # Heavy coin drop mechanism & slot on right side of fascia
        rect(img, ux1 - 4, 14, ux1 - 1, 19, st[3])
        frame(img, ux1 - 4, 14, ux1 - 1, 19, st[1])
        vline(img, ux1 - 3, 15, 17, ku[0])
        px(img, ux1 - 2, 15, yl[4])  # coin glint
        px(img, ux1 - 2, 18, ku[1])  # coin return

    # Center vertical seam between the two machines
    vline(img, 23, 12, 41, st[0])

    # Lower stainless front body panels (y=21..40)
    for idx, (ux0, ux1, cx) in enumerate(((3, 22, 12.5), (24, 43, 33.5))):
        rect(img, ux0, 21, ux1, 40, cw[3])
        # Left highlight, right gentle shade for stainless steel volume
        vline(img, ux0, 21, 40, cw[5])
        vline(img, ux0 + 1, 21, 40, cw[4])
        vline(img, ux1, 21, 40, st[3])
        vline(img, ux1 - 1, 21, 40, st[4])
        hline(img, ux0, ux1, 21, cw[5])
        hline(img, ux0, ux1, 40, st[2])
        # Subtle recessed lower service panel line
        hline(img, ux0 + 1, ux1 - 1, 39, st[4])

        # GIANT ROUND CHROME-RINGED GLASS PORTHOLE (center cy=30.5, outer r=8.2)
        cy = 30.2
        ellipse_fill(img, cx, cy, 8.2, 8.2, st[1])     # outer dark steel rim contour
        ellipse_fill(img, cx, cy, 7.3, 7.3, st[5])     # thick chrome bezel
        ellipse_fill(img, cx - 0.5, cy - 0.5, 6.8, 6.8, wh[5])  # top-left chrome specular
        ellipse_fill(img, cx + 0.5, cy + 0.5, 6.6, 6.6, st[4])  # lower-right chrome bevel
        ellipse_fill(img, cx, cy, 5.6, 5.6, ku[0])     # rubber gasket ring
        ellipse_fill(img, cx, cy, 4.8, 4.8, gl[1])     # deep drum water interior

        # Tumbling colorful clothes + soapy water & white foam inside drum!
        if idx == 0:
            # Left washer: mid-wash blue water wave + pink & yellow clothes + suds
            ellipse_fill(img, cx - 1.2, cy + 1.0, 3.0, 2.3, pk[3])
            ellipse_fill(img, cx + 1.5, cy + 0.8, 2.5, 2.2, yl[4])
            # Water line & suds across lower half
            for wx in range(int(cx - 4), int(cx + 5)):
                if (wx - cx) ** 2 + (32 - cy) ** 2 <= 21:
                    px(img, wx, 32, gl[3])
                    px(img, wx, 33, gl[4])
            # White foam bubbles
            for bx, by in ((int(cx - 2), 31), (int(cx), 30), (int(cx + 2), 31), (int(cx - 1), 32)):
                px(img, bx, by, wh[6])
        else:
            # Right washer: turquoise wash + coral/orange & white shirts + foam
            ellipse_fill(img, cx - 1.0, cy + 1.2, 2.8, 2.2, wh[4])
            ellipse_fill(img, cx + 1.4, cy + 0.6, 2.4, 2.4, og[4])
            for wx in range(int(cx - 4), int(cx + 5)):
                if (wx - cx) ** 2 + (32 - cy) ** 2 <= 21:
                    px(img, wx, 31, tl[3])
                    px(img, wx, 33, gl[3])
            for bx, by in ((int(cx - 2), 30), (int(cx + 1), 31), (int(cx + 3), 30)):
                px(img, bx, by, wh[6])

        # Crisp diagonal curved glass reflection glint (top-left of porthole)
        line_px(img, int(cx - 3), int(cy - 2), int(cx - 1), int(cy - 4), gl[6])
        px(img, int(cx - 3), int(cy - 1), gl[5])
        px(img, int(cx + 2), int(cy + 3), gl[4])

        # Heavy chrome door hinge on left & slam latch handle on right
        rect(img, int(cx - 8), int(cy - 2), int(cx - 7), int(cy + 2), st[3])
        px(img, int(cx - 8), int(cy - 1), wh[5])
        rect(img, int(cx + 6), int(cy - 2), int(cx + 8), int(cy + 2), st[2])
        rect(img, int(cx + 7), int(cy - 1), int(cx + 8), int(cy + 1), wh[6])

    return img


# ---------------------------------------------------------------------------
# 2. mo2k-c17-coin-dryer-stack (2x3 = 32x48, Form-Class A)
#    코인빨래방 2단 스택형 대형 건조기
# ---------------------------------------------------------------------------
def gen_coin_dryer_stack() -> Image.Image:
    img = new_canvas(2, 3)  # 32x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    ku = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]
    gn = R["green"]
    nv = R["navy"]

    # Ground contact shadow
    rect(img, 5, 44, 29, 46, R["pavement"][0])
    rect(img, 28, 8, 29, 45, R["pavement"][0])

    # Outer commercial dryer tower silhouette (x=3..27, y=2..45)
    rect(img, 3, 3, 27, 45, st[0])

    # CLASS A TOP PLANE (y=4..9 = 6px deep stainless roof + round exhaust duct collar!)
    rect(img, 4, 4, 26, 9, cw[4])
    hline(img, 4, 26, 4, cw[5])
    hline(img, 5, 18, 5, wh[5])
    # Top exhaust vent cylinder with 3/4 ellipse cap (x=11..19, y=1..6)
    ellipse_fill(img, 15.0, 4.8, 4.5, 2.0, st[1])
    rect(img, 11, 2, 19, 5, st[3])
    vline(img, 11, 2, 5, st[1])
    vline(img, 19, 2, 5, st[1])
    vline(img, 12, 2, 5, st[5])
    ellipse_fill(img, 15.0, 2.2, 4.2, 1.6, st[1])
    ellipse_fill(img, 15.0, 2.2, 3.3, 1.1, cw[5])
    px(img, 14, 2, wh[6])

    # Crisp front top bevel & eave shadow
    hline(img, 4, 26, 9, wh[6])
    hline(img, 4, 26, 10, st[1])

    # Pastel-blue top header strip ("DRY 24H")
    rect(img, 4, 11, 26, 12, bl[3])
    hline(img, 4, 16, 11, bl[4])
    px(img, 6, 11, wh[6])
    px(img, 8, 11, wh[6])
    px(img, 10, 11, wh[6])

    # Helper for upper & lower tumbler chambers
    def draw_tumbler_bay(y0: int, y1: int, cy: float, warm_mode: int) -> None:
        rect(img, 4, y0, 26, y1, cw[3])
        vline(img, 4, y0, y1, cw[5])
        vline(img, 5, y0, y1, cw[4])
        vline(img, 26, y0, y1, st[3])
        vline(img, 25, y0, y1, st[4])
        # Louvered air-intake vents at top corners of bay
        for vx in (6, 7, 23, 24):
            px(img, vx, y0 + 1, st[2])

        # Circular tumbler lint/glass door (cx=15, r=6.2)
        cx = 15.0
        ellipse_fill(img, cx, cy, 6.3, 6.0, st[1])
        ellipse_fill(img, cx, cy, 5.4, 5.2, st[5])
        ellipse_fill(img, cx - 0.4, cy - 0.4, 4.9, 4.7, wh[6])
        ellipse_fill(img, cx + 0.4, cy + 0.4, 4.7, 4.5, st[3])
        ellipse_fill(img, cx, cy, 4.1, 3.9, ku[0])
        # Warm glowing perforated steel drum interior + tumbling dry clothes!
        ellipse_fill(img, cx, cy, 3.4, 3.2, R["wood"][2])
        # Honeycomb drum perforations in back
        for px_i in range(13, 18, 2):
            px(img, px_i, int(cy - 2), og[2])
        if warm_mode == 0:
            # Upper dryer: warm fluffy amber/cream & coral towels tumbling
            ellipse_fill(img, cx - 0.8, cy + 0.8, 2.2, 1.6, og[4])
            ellipse_fill(img, cx + 1.2, cy + 0.3, 1.8, 1.6, R["cream"][5])
            px(img, int(cx), int(cy), yl[5])
        else:
            # Lower dryer: pastel pink sweater & sky-blue blanket tumbling
            ellipse_fill(img, cx + 0.8, cy + 0.9, 2.2, 1.6, pk[4])
            ellipse_fill(img, cx - 1.2, cy + 0.4, 1.7, 1.6, bl[5])
            px(img, int(cx), int(cy + 1), wh[6])
        # Glass specular highlight
        px(img, int(cx - 2), int(cy - 2), wh[6])
        px(img, int(cx - 1), int(cy - 2), R["glass"][6])
        # Door pull handle on right
        rect(img, 20, int(cy - 1), 21, int(cy + 1), st[1])
        px(img, 20, int(cy), wh[6])

    # Upper tumbler unit (y=13..24)
    draw_tumbler_bay(13, 24, 18.5, warm_mode=0)

    # CENTER SHARED DUAL DIGITAL TIMER & COIN CONSOLE (y=25..30)
    hline(img, 4, 26, 25, st[1])
    rect(img, 4, 26, 26, 30, nv[1])
    hline(img, 4, 26, 26, nv[2])
    hline(img, 4, 26, 30, ku[0])
    # Upper & lower glowing digital timers (left & right LED windows!)
    rect(img, 5, 27, 10, 29, ku[0])
    px(img, 6, 28, og[5])
    px(img, 7, 28, og[4])
    px(img, 9, 28, og[5])
    # Temp push buttons in middle
    px(img, 12, 27, R["red"][4])
    px(img, 13, 27, yl[4])
    px(img, 14, 27, gn[4])
    px(img, 12, 29, bl[4])
    px(img, 13, 29, wh[5])
    # Second digital timer
    rect(img, 16, 27, 20, 29, ku[0])
    px(img, 17, 28, gn[5])
    px(img, 19, 28, gn[4])
    # Dual coin slot plate on right
    rect(img, 22, 27, 25, 29, st[4])
    px(img, 23, 28, ku[0])
    px(img, 24, 28, yl[4])

    # Lower tumbler unit (y=31..41)
    draw_tumbler_bay(31, 41, 36.2, warm_mode=1)

    # Bottom lint-filter access drawer & dark steel plinth (y=42..45)
    hline(img, 4, 26, 42, st[1])
    rect(img, 4, 43, 26, 44, ku[2])
    hline(img, 10, 20, 43, st[4])  # lint drawer pull bar
    hline(img, 3, 27, 45, ku[0])

    return img


# ---------------------------------------------------------------------------
# 3. mo2k-c17-detergent-vend (2x3 = 32x48, Form-Class A)
#    빨래방 동전교환기 & 세제·바운스 자판기
# ---------------------------------------------------------------------------
def gen_detergent_vend() -> Image.Image:
    img = new_canvas(2, 3)  # 32x48
    bl = R["blue"]
    tl = R["teal"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    ku = R["kuro"]
    og = R["orange"]
    pk = R["pink"]
    yl = R["yellow"]
    gn = R["green"]

    # Ground contact shadow
    rect(img, 5, 44, 29, 46, R["pavement"][0])
    rect(img, 28, 9, 29, 45, R["pavement"][0])

    # Main pastel-blue vending cabinet outer contour (x=3..27, y=3..44)
    rect(img, 3, 3, 27, 44, bl[1])

    # CLASS A TOP PLANE (y=4..9 = 6px deep pastel-blue top surface!)
    rect(img, 4, 4, 26, 9, bl[5])
    hline(img, 4, 26, 4, cw[5])
    hline(img, 5, 20, 5, wh[5])
    # Top ventilation louver & little spare plastic laundry-bag roll box on top
    rect(img, 7, 5, 13, 7, cw[4])
    hline(img, 7, 13, 5, wh[6])
    hline(img, 7, 13, 7, bl[3])
    px(img, 9, 6, pk[4])
    px(img, 10, 6, pk[5])
    hline(img, 17, 23, 6, bl[4])
    hline(img, 17, 23, 7, bl[3])

    # Crisp 1px front top edge highlight + 1px eave shadow
    hline(img, 4, 26, 9, wh[6])
    hline(img, 4, 26, 10, bl[2])

    # Front pastel-blue cabinet body (y=11..43)
    rect(img, 4, 11, 26, 43, bl[4])
    vline(img, 4, 11, 43, bl[5])
    vline(img, 26, 11, 43, bl[3])

    # Illuminated top marquee sign ("SOAP & COIN", y=11..15)
    rect(img, 5, 11, 25, 15, bl[2])
    rect(img, 6, 12, 24, 14, wh[6])
    # Soap bubble & coin icons on lit marquee
    px(img, 8, 13, tl[4])
    px(img, 9, 12, tl[3])
    px(img, 10, 13, bl[4])
    hline(img, 12, 16, 13, bl[3])
    # Gold coin icon on right of marquee
    rect(img, 20, 12, 22, 14, yl[4])
    px(img, 21, 13, yl[5])

    # LEFT SIDE: Glass Showcase Dispenser Window (x=5..18, y=17..33)
    frame(img, 5, 17, 18, 33, bl[1])
    rect(img, 6, 18, 17, 30, gl[1])
    # Lit interior back wall
    rect(img, 7, 18, 16, 29, gl[2])
    # 3 vertical columns of single-use detergent pods, orange Bounce sheets, pink softener!
    # Column 1 (x=7..9): Crisp blue/white Tide-like detergent pod boxes
    for ry in (19, 23, 27):
        rect(img, 7, ry, 9, ry + 2, bl[5])
        px(img, 8, ry + 1, og[4])
        px(img, 7, ry, wh[6])
        hline(img, 7, 9, ry + 3, st[4])  # spiral shelf wire
    # Column 2 (x=11..13): Warm orange Bounce dryer-sheet boxes
    for ry in (19, 23, 27):
        rect(img, 11, ry, 13, ry + 2, og[4])
        px(img, 11, ry, og[5])
        px(img, 12, ry + 1, wh[6])
        hline(img, 11, 13, ry + 3, st[4])
    # Column 3 (x=15..16): Pastel-pink floral softener packs
    for ry in (19, 23, 27):
        rect(img, 15, ry, 16, ry + 2, pk[4])
        px(img, 15, ry, pk[5])
        px(img, 16, ry + 1, wh[6])
        hline(img, 15, 16, ry + 3, st[4])

    # Diagonal glass reflection streak across display window
    line_px(img, 6, 22, 10, 18, gl[5])
    px(img, 7, 22, gl[6])

    # Row of 3 chrome dispense push-buttons beneath showcase (y=31..32)
    rect(img, 6, 31, 17, 32, st[3])
    for bx in (8, 12, 15):
        px(img, bx, 31, wh[6])
        px(img, bx, 32, tl[4])

    # RIGHT SIDE: Integrated Brushed-Steel Coin Changer Module (x=19..25, y=17..33)
    frame(img, 19, 17, 25, 33, st[1])
    rect(img, 20, 18, 24, 32, st[5])
    vline(img, 20, 18, 32, cw[5])
    # Red/Amber LED "500" display
    rect(img, 20, 19, 24, 21, ku[0])
    px(img, 21, 20, R["red"][4])
    px(img, 23, 20, R["red"][5])
    # Glowing green 1000-won bill acceptor slot
    rect(img, 20, 23, 24, 24, ku[1])
    hline(img, 21, 23, 23, gn[4])
    # Coin insert & change status LED
    px(img, 21, 26, yl[4])
    px(img, 23, 26, ku[0])
    # Recessed dark coin-return hopper cup at bottom of changer
    rect(img, 20, 29, 24, 31, ku[0])
    hline(img, 21, 23, 31, st[4])
    px(img, 22, 30, yl[5])  # shiny coins waiting in cup!

    # Bottom wide push-flap product pickup chute (x=6..18, y=35..40)
    frame(img, 6, 35, 18, 40, st[1])
    rect(img, 7, 36, 17, 39, ku[1])
    hline(img, 7, 17, 36, st[4])  # chrome flap hinge bar
    hline(img, 9, 15, 38, ku[3])  # push handle bar

    # Lower right service lock & ventilated base skirt + feet (y=35..45)
    rect(img, 20, 36, 24, 39, bl[3])
    px(img, 22, 37, st[5])
    hline(img, 4, 26, 42, bl[2])
    hline(img, 3, 27, 43, bl[1])
    rect(img, 5, 44, 8, 45, ku[1])
    rect(img, 22, 44, 25, 45, ku[1])

    return img


# ---------------------------------------------------------------------------
# 4. mo2k-c17-laundry-fold-tbl (3x2 = 48x32, Form-Class A)
#    빨래방 빨래 개는 테이블 & 이동식 철제 바구니
# ---------------------------------------------------------------------------
def gen_laundry_fold_tbl() -> Image.Image:
    img = new_canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    pk = R["pink"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    cr = R["cream"]
    rd = R["red"]
    ku = R["kuro"]

    # Ground contact shadows for table (left x=3..31) and wire cart (right x=32..46)
    rect(img, 4, 27, 31, 29, R["pavement"][0])
    rect(img, 33, 27, 46, 29, R["pavement"][0])

    # ---- LEFT: CLASS A OAK-TOP LAUNDROMAT FOLDING TABLE (x=2..30, y=6..28) ----
    # Back tubular steel legs (darker & slightly inset for 3/4 depth)
    rect(img, 5, 16, 6, 25, st[2])
    rect(img, 26, 16, 27, 25, st[2])

    # Lower slatted steel bag/basket storage shelf (x=5..27, y=22..25)
    rect(img, 5, 22, 27, 24, cw[2])
    hline(img, 5, 27, 22, st[2])
    hline(img, 6, 26, 23, cw[4])
    hline(img, 5, 27, 25, st[1])
    # Folded pastel laundry tote resting on lower shelf (x=9..17, y=20..23)
    rect(img, 9, 20, 17, 23, bl[4])
    hline(img, 9, 17, 20, wh[5])
    hline(img, 9, 17, 23, bl[2])

    # Front powder-coated white/steel legs (x=3..4 and x=28..29, y=16..28)
    for lx in (3, 28):
        rect(img, lx, 16, lx + 1, 28, cw[4])
        vline(img, lx, 16, 28, st[1])
        vline(img, lx + 1, 16, 27, wh[5])
        hline(img, lx, lx + 1, 28, ku[1])

    # CLASS A OAK BUTCHER-BLOCK TABLETOP (x=2..30, top plane y=6..13 = 8px deep!)
    frame(img, 2, 6, 30, 16, wd[1])
    rect(img, 3, 7, 29, 13, cd[5])
    hline(img, 3, 29, 7, cd[6])
    # Warm butcher-block oak plank grain lines
    hline(img, 4, 15, 9, cd[4])
    hline(img, 18, 28, 10, fw[4])
    hline(img, 6, 22, 12, cd[4])
    # Crisp 1px front bevel highlight + 2px solid oak slab edge + 1px steel apron shadow
    hline(img, 3, 29, 13, cd[6])
    hline(img, 3, 29, 14, cd[3])
    hline(img, 3, 29, 15, wd[3])
    hline(img, 3, 29, 16, st[2])

    # NEAT STACKS OF FOLDED SWEATERS & TOWELS ON THE TABLETOP!
    # Stack 1 (left, x=5..13, y=2..11): 3 folded sweaters (bottom cream, mid rose-pink, top mint)
    # Shadow on oak top
    hline(img, 6, 14, 12, cd[3])
    # Bottom cream knit sweater
    rect(img, 5, 9, 13, 11, cr[5])
    hline(img, 5, 13, 11, cr[3])
    # Middle blush-pink folded sweater
    rect(img, 5, 6, 13, 8, pk[4])
    hline(img, 5, 13, 8, pk[2])
    px(img, 7, 7, pk[5])
    px(img, 10, 7, pk[5])
    # Top soft cream/sky sweater with visible 3/4 folded top plane (y=2..5)
    frame(img, 5, 2, 13, 5, tl[1])
    rect(img, 6, 3, 12, 4, tl[5])
    hline(img, 6, 12, 5, tl[3])
    vline(img, 4, 6, 11, pk[1])
    vline(img, 14, 6, 11, cr[2])

    # Stack 2 (center, x=16..23, y=4..11): Crisp folded navy & sky-blue Oxford shirts
    hline(img, 17, 24, 12, cd[3])
    rect(img, 16, 9, 23, 11, nv[3])
    hline(img, 16, 23, 11, nv[1])
    rect(img, 16, 5, 23, 8, bl[5])
    hline(img, 16, 23, 4, bl[2])
    hline(img, 17, 22, 5, wh[6])  # crisp shirt collar detail on top!
    hline(img, 16, 23, 8, bl[3])
    vline(img, 15, 5, 11, nv[1])
    vline(img, 24, 5, 11, nv[1])

    # Small softener bottle on right corner of table (x=26..28, y=5..10)
    rect(img, 26, 7, 28, 10, pk[4])
    px(img, 27, 5, wh[6])
    hline(img, 26, 28, 6, pk[5])
    px(img, 27, 8, wh[6])
    hline(img, 26, 28, 11, cd[3])

    # ---- RIGHT: CHROME ROLLING WIRE LAUNDRY CART (x=32..45, y=6..28) ----
    # Optional tall chrome pole hanger rack rising on back-right of cart (classic laundromat cart!)
    vline(img, 44, 3, 11, st[4])
    vline(img, 43, 3, 11, st[1])
    hline(img, 36, 44, 3, st[5])
    hline(img, 36, 43, 2, st[2])
    px(img, 36, 4, st[3])

    # Fluffy clean white & pastel clothes mounded inside wire basket (y=9..19)
    rect(img, 34, 10, 43, 19, wh[5])
    rect(img, 35, 9, 39, 12, wh[6])
    rect(img, 39, 10, 43, 14, cr[5])
    rect(img, 34, 14, 38, 18, bl[5])
    rect(img, 39, 15, 43, 18, pk[5])

    # 3/4 Open Wire Basket Rim with iconic Red Rubber Bumper Guard (y=8..12)
    # Back rubber rim (y=8..9)
    hline(img, 33, 44, 8, rd[1])
    hline(img, 33, 44, 9, rd[3])
    # Left & right angled wire basket sides + front rubber bumper rim (y=11..12)
    hline(img, 32, 45, 11, rd[4])
    hline(img, 33, 44, 12, rd[2])
    px(img, 32, 10, rd[3])
    px(img, 45, 10, rd[2])

    # Crisscrossed chrome wire mesh basket cage (x=33..44, y=13..20)
    vline(img, 33, 12, 20, st[2])
    vline(img, 44, 12, 20, st[1])
    hline(img, 33, 44, 20, st[2])
    hline(img, 34, 43, 19, st[5])
    # Vertical & horizontal chrome wires letting colorful laundry peek through!
    for wx in (35, 38, 41):
        for wy in range(13, 20):
            px(img, wx, wy, st[4] if wy % 2 == 0 else st[5])
    hline(img, 34, 43, 15, st[4])
    hline(img, 34, 43, 17, st[3])

    # Tubular chrome lower wheel frame & 4 swivel caster wheels (Class C/A depth offset!)
    # Back casters (y=24..26)
    rect(img, 35, 24, 36, 26, ku[1])
    rect(img, 41, 24, 42, 26, ku[1])
    # Chrome tubular U-legs (y=21..25)
    vline(img, 34, 21, 25, st[4])
    vline(img, 43, 21, 25, st[3])
    hline(img, 34, 43, 24, st[5])
    hline(img, 34, 43, 25, st[2])
    # Front swivel rubber casters (y=26..28)
    for cx_w in (33, 43):
        px(img, cx_w + 1, 25, st[5])
        rect(img, cx_w, 26, cx_w + 1, 28, ku[0])
        px(img, cx_w, 27, ku[3])

    return img


# ---------------------------------------------------------------------------
# 5. mo2k-c17-dryclean-convey (4x3 = 64x48, Form-Class C)
#    동네 세탁소 자동 회전 옷걸이 컨베이어 랙
# ---------------------------------------------------------------------------
def gen_dryclean_convey() -> Image.Image:
    img = new_canvas(4, 3)  # 64x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    nv = R["navy"]
    bl = R["blue"]
    cd = R["cedar"]
    wd = R["wood"]
    pk = R["pink"]
    yl = R["yellow"]
    tl = R["teal"]
    mp = R["maple"]
    md = R["midori"]
    ku = R["kuro"]
    cr = R["cream"]

    # Ground contact shadow underneath suspended garments & steel H-frame feet
    rect(img, 6, 42, 59, 45, R["pavement"][0])
    hline(img, 8, 57, 46, R["pavement"][1])

    # CLASS C FLOOR H-BASE & STRUCTURAL SUPPORT PILLARS (depth offset: rear rails higher/darker)
    # Rear floor stabilizer crossbar (y=40..41)
    hline(img, 14, 50, 40, st[1])
    hline(img, 14, 50, 41, st[3])
    # Twin floor T-feet on left (x=14..18) and right (x=46..50) extending forward to y=45
    for fx in (15, 47):
        rect(img, fx - 1, 40, fx + 2, 45, st[2])
        vline(img, fx, 40, 44, st[4])
        rect(img, fx - 2, 44, fx + 3, 45, ku[1])
        hline(img, fx - 2, fx + 3, 45, ku[0])
        # Vertical spine post rising up into the center of the oval conveyor!
        rect(img, fx, 7, fx + 1, 40, st[2])
        vline(img, fx, 7, 40, st[3])

    # Left operator control stanchion + yellow foot-pedal switch! (x=3..7, y=22..45)
    vline(img, 5, 11, 44, st[2])
    vline(img, 4, 11, 44, st[1])
    rect(img, 3, 21, 7, 26, yl[3])  # yellow industrial forward/reverse control box
    frame(img, 3, 21, 7, 26, wd[1])
    px(img, 5, 23, R["green"][4])
    px(img, 5, 24, R["red"][4])
    # Wired floor foot pedal at x=3..7, y=43..45
    rect(img, 2, 43, 7, 45, ku[1])
    rect(img, 3, 43, 6, 44, yl[4])

    # ---- BACK ROW OF HANGING GARMENTS (y=8..35, shaded 1-2 steps darker for 3/4 depth!) ----
    back_garments = [
        (9, 15, nv[1], nv[2]),
        (16, 22, cw[1], cw[2]),
        (23, 29, cd[2], cd[3]),
        (30, 36, ku[2], ku[3]),
        (37, 43, bl[2], bl[3]),
        (44, 50, mp[2], mp[3]),
        (51, 56, cw[2], cw[3]),
    ]
    for gx0, gx1, c_dark, c_mid in back_garments:
        mid = (gx0 + gx1) // 2
        px(img, mid, 7, st[3])  # back hook
        rect(img, gx0, 9, gx1, 33, c_mid)
        vline(img, gx0, 9, 33, c_dark)
        vline(img, gx1, 9, 33, c_dark)
        hline(img, gx0, gx1, 34, gl[3])  # back plastic wrap hem

    # ---- OVERHEAD OVAL MECHANIZED CONVEYOR TRACK & MOTOR GEARBOX (y=2..10, x=5..59) ----
    # Back track rail (y=4..5)
    hline(img, 9, 55, 4, st[1])
    hline(img, 8, 56, 5, st[3])
    # Curved left & right oval track turnaround bends (x=5..9 and x=55..59)
    rect(img, 5, 5, 8, 9, st[2])
    vline(img, 5, 6, 8, st[0])
    px(img, 6, 6, st[5])
    rect(img, 56, 5, 59, 9, st[2])
    vline(img, 59, 6, 8, st[0])
    px(img, 57, 6, st[4])

    # Top-center electric drive motor & blue industrial gearbox housing (x=25..38, y=2..6)
    frame(img, 25, 2, 38, 6, bl[0])
    rect(img, 26, 3, 37, 5, bl[3])
    hline(img, 26, 35, 3, bl[4])
    rect(img, 34, 3, 37, 5, st[4])  # motor cylinder end
    px(img, 28, 4, yl[4])           # safety decal
    px(img, 29, 4, yl[5])
    px(img, 31, 4, R["green"][4])   # power indicator LED

    # Front conveyor I-beam track & numbered slot chain (y=7..9, x=7..57)
    hline(img, 7, 57, 7, cw[5])
    hline(img, 6, 58, 8, st[4])
    hline(img, 7, 57, 9, st[1])
    # Conveyor chain teeth slots along front rail
    for sx in range(9, 56, 3):
        px(img, sx, 8, st[2])
        px(img, sx + 1, 8, wh[5])

    # ---- FRONT ROW OF DENSELY HUNG PRESSED GARMENTS IN CLEAR POLY BAGS (y=10..41) ----
    # Each tuple: (x0, x1, bottom_y, body_ramp, tag_color, style)
    # style: 'shirt', 'suit', 'coat', 'blouse', 'slacks'
    front_garments = [
        (7, 13, 38, wh, pk[4], "shirt"),      # Crisp white dress shirt + pink tag
        (13, 20, 39, nv, yl[4], "suit"),      # Navy bespoke wool suit + yellow tag
        (20, 26, 38, bl, pk[4], "shirt"),     # Sky-blue Oxford shirt + pink tag
        (26, 33, 41, cd, tl[4], "coat"),      # Long camel trench coat + cyan tag
        (33, 39, 38, pk, yl[4], "blouse"),    # Pastel blush silk blouse + yellow tag
        (39, 46, 40, ku, pk[4], "suit"),      # Charcoal pinstripe suit + pink tag
        (46, 52, 38, md, yl[4], "coat"),      # Sage/olive wool jacket + yellow tag
        (52, 58, 39, cr, tl[4], "shirt"),     # Cream dress shirt + cyan tag
    ]

    for gx0, gx1, gy1, ramp, tag_c, style in front_garments:
        mid = (gx0 + gx1) // 2
        # Wire hanger hook dropping from front conveyor track (y=9..12)
        px(img, mid, 9, st[5])
        px(img, mid, 10, wh[6])
        line_px(img, mid, 11, gx0 + 1, 13, st[4])
        line_px(img, mid, 11, gx1 - 1, 13, st[3])

        # Garment silhouette with tailored shoulders (y=13..gy1)
        c_out = ramp[1] if len(ramp) > 1 else ku[0]
        c_dark = ramp[2]
        c_mid = ramp[4] if len(ramp) > 4 else ramp[3]
        c_hi = ramp[5] if len(ramp) > 5 else ramp[-1]

        # Shoulder slope
        hline(img, gx0 + 1, gx1 - 1, 13, c_hi)
        rect(img, gx0, 14, gx1, gy1, c_mid)
        # Left sunlit shoulder & crease, right overlapping shadow edge
        vline(img, gx0, 14, gy1, c_out)
        vline(img, gx0 + 1, 14, gy1 - 1, c_hi)
        vline(img, gx1, 14, gy1, c_out)
        vline(img, gx1 - 1, 15, gy1 - 1, c_dark)
        hline(img, gx0 + 1, gx1 - 1, gy1, c_dark)

        # Tailored collar / V-lapel / tie / button details!
        if style == "shirt":
            px(img, mid, 13, wh[6])
            px(img, mid, 14, ramp[2])
            for by in range(16, gy1 - 2, 4):
                px(img, mid, by, c_dark)
        elif style == "suit":
            # Crisp white shirt V-neck + lapels
            px(img, mid, 13, wh[6])
            px(img, mid, 14, wh[5])
            px(img, mid, 15, R["red"][4])  # tie/lining peek
            vline(img, mid - 1, 14, 18, c_hi)
            vline(img, mid + 1, 14, 18, c_dark)
        elif style == "coat":
            vline(img, mid, 14, gy1 - 1, c_dark)
            px(img, mid - 1, 20, wd[2])
            px(img, mid - 1, 24, wd[2])
            hline(img, gx0 + 1, gx1 - 1, 25, c_dark)  # trench belt!
        elif style == "blouse":
            px(img, mid, 14, wh[6])
            px(img, mid - 1, 15, wh[5])
            px(img, mid + 1, 15, wh[5])

        # Bright Dry-Cleaner Paper Claim Ticket Tag pinned near hanger neck!
        px(img, mid + 1, 12, tag_c)
        px(img, mid + 2, 12, tag_c)

        # CLEAR POLY-WRAP PLASTIC SHEEN & FLARED TRANSPARENT BOTTOM HEM!
        # Diagonal white/glass plastic crinkle highlights across garment
        px(img, gx0 + 2, 17, wh[6])
        px(img, gx0 + 3, 18, gl[6])
        px(img, gx0 + 2, 27, gl[6])
        px(img, gx0 + 3, 28, wh[6])
        # Flared clear poly-bag skirt bottom edge (1px below garment hem)
        hline(img, gx0, gx1, gy1 + 1, gl[5])
        px(img, gx0 + 1, gy1 + 1, wh[6])
        px(img, gx1 - 1, gy1 + 1, gl[3])

    return img


# ---------------------------------------------------------------------------
# 6. mo2k-c17-steam-press-iron (3x2 = 48x32, Form-Class C)
#    세탁소 업소용 진공 스팀 다림질 프레스대
# ---------------------------------------------------------------------------
def gen_steam_press_iron() -> Image.Image:
    img = new_canvas(3, 2)  # 48x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    tl = R["teal"]
    og = R["orange"]
    yl = R["yellow"]
    wd = R["wood"]
    ku = R["kuro"]
    cr = R["cream"]
    rd = R["red"]
    gl = R["glass"]
    gn = R["green"]

    # Ground contact shadow under vacuum ironing pedestal & cylindrical steam boiler
    rect(img, 7, 27, 45, 29, R["pavement"][0])
    hline(img, 9, 44, 30, R["pavement"][1])

    # ---- OVERHEAD CHROME SPRING-ANTENNA STEAM HOSE MAST (x=31, y=1..11) ----
    vline(img, 31, 2, 11, st[4])
    px(img, 31, 1, wh[6])
    px(img, 30, 2, st[5])
    # Coiled dark steam & electric cord looping smoothly from mast down to rear of iron
    px(img, 29, 2, ku[1])
    px(img, 28, 3, ku[2])
    px(img, 27, 4, ku[1])
    px(img, 28, 5, ku[2])
    px(img, 27, 6, ku[1])
    px(img, 28, 7, ku[2])
    px(img, 28, 8, ku[1])

    # ---- REAR ELEVATED SWIVEL SLEEVE BUCK (x=15..25, y=4..8) ----
    # Chrome swivel bracket arm rising from rear of table
    vline(img, 24, 7, 10, st[3])
    vline(img, 25, 7, 10, st[5])
    # Padded cream/canvas mini sleeve-pressing board (3px top + 1px front pad edge)
    hline(img, 15, 24, 4, cr[2])
    rect(img, 14, 5, 24, 6, cr[5])
    hline(img, 15, 23, 5, cr[6])
    hline(img, 14, 24, 7, cr[3])
    px(img, 13, 6, cr[4])

    # ---- UNDER-TABLE VACUUM PEDESTAL, EXHAUST DUCT & TWIN FOOT PEDALS (x=9..32, y=17..29) ----
    # Rear angled steel leg & vacuum exhaust pipe (darker for Class C depth)
    vline(img, 10, 17, 26, st[1])
    vline(img, 11, 17, 26, st[2])
    rect(img, 28, 17, 30, 26, st[2])
    # Central industrial blue-grey vacuum suction motor box (x=15..26, y=17..26)
    frame(img, 15, 17, 26, 26, st[0])
    rect(img, 16, 18, 25, 25, st[3])
    vline(img, 16, 18, 25, st[4])
    # Louver grille on vacuum box
    for ly in (20, 22, 24):
        hline(img, 18, 23, ly, st[1])
    # Front diagonal steel brace leg (x=12..14, y=17..28)
    line_px(img, 13, 17, 11, 28, st[4])
    line_px(img, 12, 17, 10, 28, st[1])
    # Heavy base rail & Twin Foot Pedals (suction pedal + steam pedal at y=26..29!)
    rect(img, 10, 27, 31, 28, ku[1])
    # Left blue foot pedal & right yellow/steel foot pedal
    rect(img, 14, 26, 18, 28, bl[3])
    hline(img, 14, 18, 26, bl[5])
    rect(img, 21, 26, 25, 28, yl[3])
    hline(img, 21, 25, 26, yl[5])

    # ---- TAPERED VACUUM IRONING BOARD (x=2..34, y=10..17) ----
    # Classic dry-cleaner silhouette: rounded narrow nose on left (x=2..10), wide rectangular press bed (x=11..34)
    # 6px deep breathable blue-teal silicone vacuum-mesh top plane (y=10..15) + 2px padded rim (y=16..17)
    rect(img, 11, 10, 33, 15, bl[4])
    hline(img, 11, 33, 9, bl[1])
    hline(img, 11, 32, 10, bl[5])
    # Tapered nose on left (x=3..10)
    rect(img, 7, 11, 10, 15, bl[4])
    hline(img, 7, 10, 10, bl[1])
    rect(img, 4, 12, 6, 14, bl[4])
    hline(img, 4, 6, 11, bl[1])
    px(img, 3, 13, bl[5])
    px(img, 2, 13, bl[1])
    px(img, 3, 12, bl[1])
    # Subtle vacuum perforation dots on blue pressing cover
    for vx in range(12, 30, 3):
        px(img, vx, 12, tl[3])
        px(img, vx + 1, 14, bl[3])
    # Padded cool-white skirt edge along front of board (y=15..17)
    hline(img, 4, 6, 15, cw[4])
    hline(img, 7, 10, 15, cw[5])
    hline(img, 11, 33, 15, cw[5])
    hline(img, 4, 33, 16, st[3])
    hline(img, 8, 33, 17, st[1])

    # Crisp White Dress Shirt Draped Across the Ironing Board (x=10..23, y=10..18)
    rect(img, 11, 11, 21, 15, wh[6])
    hline(img, 12, 20, 10, wh[5])
    # Shirt sleeve hanging slightly over front edge of board!
    rect(img, 14, 15, 18, 18, wh[5])
    vline(img, 14, 15, 18, cw[3])
    vline(img, 18, 15, 18, cw[2])
    hline(img, 14, 18, 19, cw[1])
    # Subtle steam puffs rising near the iron!
    px(img, 21, 8, wh[6])
    px(img, 19, 9, cw[5])
    px(img, 22, 6, cw[4])

    # Silicone Orange Iron-Rest Pad + Heavy Chrome & Cork-Handle Industrial Steam Iron (x=24..32)
    rect(img, 27, 10, 33, 14, og[3])
    hline(img, 27, 33, 10, og[4])
    # Heavy chrome iron sitting at x=23..29, y=9..13
    rect(img, 24, 11, 29, 13, st[5])
    px(img, 23, 12, wh[6])           # pointed chrome iron nose
    hline(img, 24, 29, 13, st[2])    # thick soleplate
    hline(img, 25, 28, 9, wd[4])     # warm cork grip handle!
    px(img, 25, 10, st[4])
    px(img, 28, 10, st[3])

    # ---- RIGHT: CYLINDRICAL STAINLESS STEAM BOILER TANK (x=35..45, y=9..28) ----
    # Copper/steel steam feed pipe linking boiler to table/mast
    hline(img, 33, 35, 13, og[3])
    hline(img, 33, 35, 21, st[2])
    # Cylinder body (x=35..45, y=11..27) with proper 3/4 ELLIPSE TOP CAP (y=9..13)!
    rect(img, 35, 11, 45, 27, st[4])
    vline(img, 35, 11, 27, st[1])
    vline(img, 45, 11, 27, st[1])
    vline(img, 36, 12, 26, cw[5])
    vline(img, 37, 12, 26, wh[5])    # bright cylindrical specular highlight!
    vline(img, 43, 12, 26, st[3])
    vline(img, 44, 12, 26, st[2])
    # Bottom curved rim & legs
    hline(img, 36, 44, 27, st[2])
    hline(img, 36, 44, 28, ku[0])
    # 3/4 Ellipse Top Cap (4px tall: y=9..12)
    ellipse_fill(img, 40.0, 10.8, 5.2, 2.2, st[1])
    ellipse_fill(img, 40.0, 10.8, 4.3, 1.5, cw[5])
    px(img, 39, 10, wh[6])
    # Brass safety valve & round white pressure gauge dial on top/front of boiler!
    px(img, 40, 8, yl[4])
    px(img, 40, 9, yl[3])
    rect(img, 38, 6, 40, 7, wh[6])   # pressure gauge face
    px(img, 39, 6, rd[4])            # red needle!
    frame(img, 37, 5, 41, 8, st[1])
    # Red main steam valve wheel & water-level sight glass on boiler front
    rect(img, 38, 15, 40, 17, rd[4])
    px(img, 39, 16, rd[5])
    vline(img, 42, 15, 23, gl[2])    # water level sight glass tube
    vline(img, 42, 19, 23, gl[5])
    # Boiler power switch & amber heating lamp
    px(img, 39, 21, og[5])
    px(img, 39, 23, gn[4] if "gn" in locals() else R["green"][4])

    return img


# ---------------------------------------------------------------------------
# 7. mo2k-c17-tailor-sewing (3x2 = 48x32, Form-Class A)
#    수선실·양복점 공업용 본봉 재봉틀 테이블
# ---------------------------------------------------------------------------
def gen_tailor_sewing() -> Image.Image:
    img = new_canvas(3, 2)  # 48x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    cr = R["cream"]
    wd = R["wood"]
    nv = R["navy"]
    rd = R["red"]
    yl = R["yellow"]
    gn = R["green"]
    ku = R["kuro"]
    bl = R["blue"]

    # Ground contact shadow
    rect(img, 5, 27, 45, 29, R["pavement"][0])

    # ---- UNDER-TABLE STEEL H-FRAME LEGS, SERVO MOTOR & WIDE FOOT TREADLE (y=18..29) ----
    # Rear steel legs & stretcher bar (darker & higher for 3/4 depth)
    rect(img, 8, 18, 9, 25, st[2])
    rect(img, 38, 18, 39, 25, st[2])
    hline(img, 8, 39, 24, st[2])

    # Under-table compact industrial servo motor box & black knee-lifter pad!
    rect(img, 26, 18, 33, 22, ku[2])
    hline(img, 26, 33, 22, ku[0])
    px(img, 28, 20, rd[4])  # power switch on motor switchbox
    # Knee-press presser-foot lifter pad hanging under center-right (x=23..24, y=19..23)
    rect(img, 23, 19, 24, 23, ku[1])
    vline(img, 25, 18, 21, st[4])

    # Small wooden bobbin/needle drawer suspended under left side of table (x=9..15, y=18..21)
    frame(img, 9, 18, 15, 21, wd[1])
    rect(img, 10, 19, 14, 20, wd[4])
    px(img, 12, 19, yl[4])  # brass drawer knob

    # Pitman rod linking motor down to wide ribbed metal foot treadle pedal (x=18..29, y=24..28)
    vline(img, 29, 22, 26, st[4])
    frame(img, 18, 24, 29, 28, ku[0])
    rect(img, 19, 25, 28, 27, st[3])
    for rx in range(20, 28, 2):
        vline(img, rx, 25, 27, st[5])  # anti-slip ribbed metal pedal treads!

    # Front heavy grey steel I-legs (x=5..7 and x=40..42, y=18..28)
    for lx in (5, 40):
        rect(img, lx, 18, lx + 2, 28, st[4])
        vline(img, lx, 18, 28, st[1])
        vline(img, lx + 1, 18, 27, cw[4])
        rect(img, lx - 1, 27, lx + 3, 28, ku[1])

    # ---- CLASS A LAMINATED TAILOR WORKTABLE TOP (x=3..44, y=10..17, 6px top plane!) ----
    frame(img, 3, 10, 44, 17, wd[1])
    # Clean warm ivory/cream Formica tabletop (y=11..15)
    rect(img, 4, 11, 43, 15, cr[5])
    hline(img, 4, 43, 11, cr[6])
    # Crisp front highlight + brown hardwood T-molding edge (y=16..17) + green metric ruler strip!
    hline(img, 4, 43, 15, wh[6])
    hline(img, 10, 32, 15, gn[4])  # green tailor's cm ruler printed along front edge!
    for tx in range(11, 32, 3):
        px(img, tx, 15, wh[6])
    hline(img, 4, 43, 16, wd[4])
    hline(img, 4, 43, 17, wd[2])

    # ---- NAVY SUITING CLOTH BEING STITCHED ON LEFT OF TABLE (x=6..19, y=11..19) ----
    rect(img, 7, 11, 18, 15, nv[3])
    hline(img, 8, 17, 12, nv[4])
    # Cloth draping softly over the front left edge of the sewing table!
    rect(img, 6, 15, 13, 19, nv[2])
    vline(img, 6, 15, 19, nv[0])
    vline(img, 7, 15, 18, nv[4])
    hline(img, 7, 12, 19, nv[0])
    # Red tomato pincushion & small thread snips on far-left corner
    rect(img, 5, 9, 7, 10, rd[4])
    px(img, 6, 8, wh[6])  # pins!
    px(img, 5, 8, yl[5])

    # ---- INSET JUKI-STYLE WHITE INDUSTRIAL LOCKSTITCH SEWING HEAD (x=15..33, y=3..14) ----
    # Recessed grey cast-iron bed plate flush in tabletop (x=15..32, y=12..14)
    rect(img, 15, 12, 32, 14, st[3])
    hline(img, 15, 32, 14, st[1])
    rect(img, 16, 12, 19, 13, st[5])  # shiny chrome needle throat plate!

    # Vertical right pillar of Juki head (x=27..31, y=4..13)
    rect(img, 27, 4, 31, 13, wh[5])
    vline(img, 31, 4, 13, cw[2])
    # Horizontal top overarm (x=16..31, y=3..7) with 3/4 top bevel!
    hline(img, 16, 31, 3, cw[1])
    hline(img, 16, 30, 4, wh[6])
    rect(img, 16, 5, 30, 7, wh[5])
    hline(img, 19, 27, 8, cw[2])  # underside shadow of sewing arm!
    # Left sewing head nose & needle bar / presser foot (x=16..19, y=4..12)
    rect(img, 16, 4, 19, 9, wh[5])
    vline(img, 15, 4, 9, cw[1])
    vline(img, 16, 4, 9, wh[6])
    hline(img, 16, 19, 9, cw[2])
    # Chrome needle bar & presser foot pressing onto the navy fabric!
    vline(img, 17, 10, 12, st[5])
    px(img, 16, 12, st[2])
    px(img, 18, 12, st[4])

    # Industrial details on Juki machine face: blue JUKI badge, thread tension discs, stitch dial & handwheel!
    px(img, 22, 6, bl[4])
    px(img, 23, 6, bl[3])
    px(img, 18, 6, st[3])             # thread tension dial
    px(img, 18, 7, st[5])
    rect(img, 28, 8, 29, 9, st[3])    # stitch-length regulator dial
    px(img, 29, 11, bl[3])            # reverse feed lever
    # Pulley belt & white handwheel on right end (x=32..33, y=5..12)
    rect(img, 32, 5, 33, 8, cw[4])
    vline(img, 33, 5, 8, st[2])
    vline(img, 31, 9, 13, ku[2])      # V-belt diving through table slot!

    # ---- TALL TWIN-CONE INDUSTRIAL THREAD STAND ON RIGHT BACK (x=35..42, y=1..13) ----
    # Tall chrome mast + top thread-guide crossbar (y=1..13)
    vline(img, 38, 1, 12, st[5])
    hline(img, 35, 41, 1, st[4])
    px(img, 36, 1, wh[6])
    px(img, 40, 1, wh[6])
    # Spool holder tray at y=11..12
    hline(img, 35, 42, 12, st[2])
    # Cone 1 (left: crisp white polyester cone x=35..37, y=7..11)
    rect(img, 35, 8, 37, 11, wh[5])
    px(img, 36, 7, wh[6])
    vline(img, 35, 8, 11, wh[6])
    vline(img, 37, 8, 11, cw[3])
    # Cone 2 (right: navy/crimson tailoring thread cone x=40..42, y=7..11)
    rect(img, 40, 8, 42, 11, rd[4])
    px(img, 41, 7, rd[5])
    vline(img, 42, 8, 11, rd[2])
    # Fine thread line feeding from white cone -> top guide -> sewing machine!
    line_px(img, 36, 6, 36, 2, cw[5])
    line_px(img, 35, 2, 24, 3, cw[5])

    return img


# ---------------------------------------------------------------------------
# 8. mo2k-c17-tailor-cutting (4x2 = 64x32, Form-Class A)
#    맞춤양복점 원단 재단 테이블 & 재단가위·패턴
# ---------------------------------------------------------------------------
def gen_tailor_cutting() -> Image.Image:
    img = new_canvas(4, 2)  # 64x32
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    nv = R["navy"]
    kw = R["kawara"]
    cr = R["cream"]
    yl = R["yellow"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    mp = R["maple"]
    md = R["midori"]
    ku = R["kuro"]
    rd = R["red"]

    # Ground contact shadow under wide bespoke walnut cutting table
    rect(img, 4, 27, 62, 29, R["pavement"][0])

    # ---- UNDER-TABLE BOLT STORAGE SHELF, TURNED WALNUT LEGS & DRAWER APRON (y=17..28) ----
    # Rear table legs (darker, inset)
    for rlx in (6, 31, 56):
        rect(img, rlx, 19, rlx + 1, 25, dw[2])

    # Open lower slatted hardwood shelf stacked with colorful rolled suiting fabric bolts (y=23..26)
    rect(img, 5, 24, 58, 26, dw[3])
    hline(img, 5, 58, 26, dw[1])
    # Rolled suiting wool bolts stored underneath (spiral ends facing viewer!)
    bolt_specs = [
        (8, 15, ku[3], ku[5]),     # charcoal flannel bolt
        (16, 23, cd[3], cd[5]),    # camel cashmere bolt
        (24, 30, mp[3], mp[5]),    # burgundy lining silk
        (34, 41, md[3], md[5]),    # British racing-green tweed
        (42, 49, kw[3], kw[5]),    # slate herringbone wool
        (50, 56, nv[2], nv[4]),    # midnight navy worsted
    ]
    for bx0, bx1, c_lo, c_hi in bolt_specs:
        rect(img, bx0, 22, bx1, 25, c_lo)
        hline(img, bx0, bx1, 22, c_hi)
        # Spiral fabric roll core on left end of each bolt
        px(img, bx0 + 1, 23, cr[5])
        px(img, bx0 + 1, 24, wd[2])
        vline(img, bx1, 22, 25, dw[1])

    # Front walnut drawer apron (y=17..20) with 3 bespoke tailor drawers & brass cup pulls
    rect(img, 3, 17, 60, 20, wd[2])
    hline(img, 3, 60, 20, dw[1])
    for dx0, dx1 in ((7, 21), (25, 39), (43, 56)):
        rect(img, dx0, 18, dx1, 19, wd[3])
        hline(img, dx0 + 5, dx0 + 9, 18, yl[4])  # gleaming brass pull!
        px(img, dx0 + 7, 19, dw[1])

    # Sturdy front walnut legs with brass ferrules at bottom (x=3..5, x=30..32, x=58..60)
    for lx in (3, 30, 58):
        rect(img, lx, 17, lx + 2, 28, wd[3])
        vline(img, lx, 17, 28, dw[0])
        vline(img, lx + 1, 17, 26, wd[5])
        hline(img, lx + 1, lx + 2, 27, yl[3])  # brass foot ferrule
        hline(img, lx, lx + 2, 28, dw[0])

    # ---- CLASS A WIDE BESPOKE WALNUT CUTTING TABLETOP (x=2..61, y=4..16 = 12px deep 3/4 plane!) ----
    frame(img, 2, 4, 61, 16, dw[1])
    rect(img, 3, 5, 60, 14, wd[5])
    hline(img, 3, 60, 5, cd[5])
    # Warm polished walnut plank grain across exposed right side of table
    for gy, gx0, gx1 in ((7, 40, 58), (10, 43, 59), (12, 38, 56)):
        hline(img, gx0, gx1, gy, wd[4])
    # Brass corner inlay brackets & crisp 2px front slab edge (y=15..16)
    hline(img, 3, 60, 14, cd[6])
    hline(img, 3, 60, 15, wd[3])
    hline(img, 3, 60, 16, dw[2])
    for cx_b in (3, 4, 59, 60):
        px(img, cx_b, 14, yl[4])
        px(img, cx_b, 15, yl[3])
    # Brass yardstick embedded along front rim
    for mx in range(10, 54, 4):
        px(img, mx, 15, yl[4])

    # ---- UNROLLED NAVY TWEED SUITING WOOL BOLT ACROSS TABLE (x=5..41, y=4..14) ----
    # Thick cylindrical fabric roll on the left (x=5..10, y=3..14)
    frame(img, 5, 3, 10, 14, nv[0])
    rect(img, 6, 4, 9, 13, nv[3])
    vline(img, 7, 4, 13, nv[4])
    # Visible spiral end of fabric bolt + cardboard tube core at bottom front (y=12..14)!
    rect(img, 6, 12, 9, 13, nv[2])
    px(img, 7, 13, cr[5])
    px(img, 8, 13, wd[4])

    # Flat unrolled navy tweed sheet (x=10..41, y=5..13)
    rect(img, 10, 5, 41, 13, nv[2])
    hline(img, 10, 41, 5, nv[3])
    hline(img, 10, 41, 14, wd[3])  # subtle drop shadow on wood
    # Subtle woven tweed/herringbone fleck texture
    for ty in range(6, 13, 2):
        for tx in range(12, 40, 4):
            px(img, tx + (ty % 3), ty, nv[3])
            px(img, tx + 2, ty + 1, kw[2])

    # White tailor's chalk cutting outlines & Kraft Paper Jacket Pattern Pieces pinned on wool!
    # Jacket bodice pattern piece (x=13..24, y=6..12)
    rect(img, 13, 7, 23, 12, cr[4])
    hline(img, 13, 22, 7, cr[6])
    px(img, 23, 7, nv[2])  # curved armhole cutout!
    px(img, 23, 8, nv[2])
    px(img, 15, 9, st[5])  # round steel pattern weight
    px(img, 20, 10, st[5])
    # Sleeve pattern piece (x=26..35, y=6..10)
    rect(img, 26, 6, 35, 10, cr[5])
    hline(img, 27, 34, 6, cr[6])
    px(img, 30, 8, st[5])  # pattern weight
    # Dashed white chalk dart & lapel marks directly on navy wool (x=26..39, y=11..12)
    for cx_m in (27, 29, 31, 34, 36, 38):
        px(img, cx_m, 12, cw[5])
    px(img, 38, 8, cw[5])
    px(img, 38, 10, cw[5])

    # ---- GLEAMING BRASS TAILOR'S SHEARS, TAILOR'S CHALK, PINCUSHION & DRAPED YELLOW TAPE ----
    # Heavy brass-handled tailor's shears on right walnut surface (x=43..51, y=8..12)
    # Golden oval finger loops
    rect(img, 43, 8, 45, 9, yl[4])
    px(img, 44, 8, wd[4])
    rect(img, 43, 11, 45, 12, yl[4])
    px(img, 44, 12, wd[4])
    px(img, 46, 10, yl[5])  # brass pivot screw
    # Long steel cutting blades slightly open
    line_px(img, 47, 10, 51, 9, st[6])
    line_px(img, 47, 10, 51, 11, cw[4])

    # Triangular white & blue tailor's wax chalk pieces (x=45..48, y=5..7)
    rect(img, 45, 6, 46, 7, wh[6])
    rect(img, 48, 6, 49, 7, R["blue"][5])
    # Classic red tomato pincushion (x=57..59, y=6..8)
    rect(img, 57, 6, 59, 8, rd[4])
    px(img, 58, 6, rd[5])
    px(img, 58, 5, wh[6])

    # Bright Yellow Measuring Tape curving across right tabletop & draping 4px down the front apron!
    line_px(img, 51, 6, 55, 9, yl[5])
    line_px(img, 55, 9, 54, 14, yl[4])
    # Hanging vertical strip down front of walnut apron (x=54, y=14..19)
    vline(img, 54, 14, 19, yl[5])
    px(img, 54, 16, wd[2])  # tick mark
    px(img, 54, 18, wd[2])
    px(img, 54, 20, st[5])  # metal tape tip!
    vline(img, 55, 15, 19, dw[1])  # tiny shadow of hanging tape

    return img


# ---------------------------------------------------------------------------
# 9. mo2k-c17-tailor-mannequin (2x3 = 32x48, Form-Class C)
#    양복점 린넨 재단 마네킹 & 원단 샘플북 선반
# ---------------------------------------------------------------------------
def gen_tailor_mannequin() -> Image.Image:
    img = new_canvas(2, 3)  # 32x48
    cr = R["cream"]
    kn = R["kinari"]
    nv = R["navy"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    wh = R["white"]
    st = R["steel"]
    mp = R["maple"]
    md = R["midori"]
    kw = R["kawara"]
    bl = R["blue"]

    # Ground contact shadows for tripod mannequin (left x=3..15) and walnut shelf (right x=17..30)
    rect(img, 4, 43, 15, 45, R["pavement"][0])
    rect(img, 18, 43, 30, 45, R["pavement"][0])

    # ---- RIGHT: BESPOKE WALNUT FABRIC-BOLT & SWATCH-BOOK SHELF (x=17..29, y=7..44) ----
    frame(img, 17, 7, 29, 44, dw[0])
    # 4px 3/4 walnut top shelf surface (y=8..11)
    rect(img, 18, 8, 28, 10, wd[5])
    hline(img, 18, 28, 8, cd[5])
    hline(img, 18, 28, 11, wd[3])
    hline(img, 18, 28, 12, dw[1])

    # Stack of bespoke leather & linen Fabric Swatch Books resting on top shelf (x=19..27, y=4..9)
    # Standing swatch binder + lying sample book
    rect(img, 19, 6, 24, 9, mp[3])
    hline(img, 19, 24, 6, mp[5])
    hline(img, 20, 23, 8, cr[5])  # page edges
    rect(img, 25, 4, 27, 9, nv[2])
    vline(img, 25, 4, 9, nv[4])
    px(img, 26, 6, yl[4])         # gold crest on swatch binder

    # Dark walnut shelf interior & 3 horizontal dividers (y=13..43)
    rect(img, 18, 13, 28, 43, dw[2])
    vline(img, 18, 13, 43, wd[3])
    vline(img, 28, 13, 43, dw[3])
    for sy in (22, 32, 42):
        hline(img, 18, 28, sy, wd[4])
        hline(img, 18, 28, sy + 1, dw[1])

    # Tier 1 (y=14..21): Upright swatch books + rolled camel & sky-blue wool bolts
    rect(img, 19, 15, 20, 21, mp[4])
    px(img, 19, 17, yl[4])
    rect(img, 21, 14, 22, 21, md[4])
    px(img, 21, 16, cr[5])
    # Rolled fabric bolts angled toward viewer (showing spiral ends!)
    rect(img, 23, 15, 25, 21, cd[4])
    px(img, 24, 16, cr[5])
    rect(img, 26, 16, 27, 21, bl[4])
    px(img, 26, 17, wh[5])

    # Tier 2 (y=24..31): Stacked horizontal rolled wool suiting bolts (3x2 pyramid)
    tier2_bolts = [
        (19, 28, kw[4], kw[5]),
        (23, 28, nv[3], nv[4]),
        (26, 28, mp[3], mp[5]),
        (20, 25, cd[4], cd[6]),
        (24, 25, md[3], md[5]),
    ]
    for bx, by, c1, c2 in tier2_bolts:
        rect(img, bx, by, bx + 2, by + 2, c1)
        px(img, bx, by, c2)
        px(img, bx + 1, by + 1, cr[5])  # spiral core

    # Tier 3 (y=34..41): Heavy winter overcoat tweed & charcoal flannel bolts
    tier3_bolts = [
        (19, 38, R["kuro"][3], R["kuro"][5]),
        (23, 38, wd[4], cd[5]),
        (26, 38, nv[2], nv[4]),
        (20, 35, R["aka"][3], R["aka"][5]),
        (24, 35, kw[3], kw[5]),
    ]
    for bx, by, c1, c2 in tier3_bolts:
        rect(img, bx, by, bx + 2, by + 2, c1)
        px(img, bx, by, c2)
        px(img, bx + 1, by + 1, cr[4])

    # ---- LEFT: CLASS C BEIGE LINEN DRESSMAKER'S TORSO MANNEQUIN (x=2..15, y=3..45) ----
    # Turned dark-walnut tripod base & brass center pole (y=28..45)
    # Rear tripod leg (higher & darker for crisp Class C 3/4 depth)
    line_px(img, 9, 37, 11, 42, dw[1])
    # Center brass/steel height-adjusting pole (x=8..9, y=28..39)
    vline(img, 8, 28, 39, st[2])
    vline(img, 9, 28, 39, st[5])
    rect(img, 8, 32, 9, 33, yl[4])  # brass height-lock collar screw!
    # Turned dark-walnut central hub (x=8..9, y=36..40)
    rect(img, 8, 36, 9, 40, wd[3])
    # Front-left & front-right curved walnut tripod legs spreading to y=44!
    line_px(img, 8, 38, 4, 44, wd[4])
    line_px(img, 8, 39, 5, 44, dw[1])
    px(img, 3, 44, dw[0])
    line_px(img, 9, 38, 13, 44, wd[3])
    line_px(img, 9, 39, 12, 44, dw[0])
    px(img, 14, 44, dw[0])

    # Turned dark-walnut neck finial cap at top (x=7..10, y=3..7)
    rect(img, 8, 3, 9, 4, wd[4])
    rect(img, 7, 5, 10, 7, wd[3])
    hline(img, 7, 10, 5, wd[5])
    vline(img, 7, 5, 7, dw[0])
    vline(img, 10, 5, 7, dw[1])

    # Sculpted Dressmaker's Torso Form (y=8..28, natural sloped shoulders x=3..14, waist x=5..12, hips x=4..13)
    # Neck/collarbone (y=8..9)
    rect(img, 6, 8, 11, 9, cr[4])
    # Natural sloped tailored shoulders (y=9: x=5..12, y=10..15: x=3..14)
    rect(img, 5, 9, 12, 9, cr[5])
    rect(img, 3, 10, 14, 15, cr[4])
    # Tapered waist (y=16..21, x=5..12)
    rect(img, 5, 16, 12, 21, cr[3])
    # Tailored hip flare & wooden bottom cap (y=22..27, x=4..13)
    rect(img, 4, 22, 13, 26, cr[4])
    hline(img, 5, 12, 27, wd[3])
    hline(img, 6, 11, 28, dw[1])

    # Linen torso contours & seam lines on the exposed right side (x=9..14)
    px(img, 13, 9, cr[1])
    vline(img, 14, 10, 15, cr[0])
    vline(img, 13, 16, 21, cr[0])
    vline(img, 14, 22, 26, cr[0])
    vline(img, 12, 10, 25, kn[3])
    vline(img, 10, 10, 26, cr[5])  # princess seam line on beige linen!

    # HALF-BASTED BESPOKE NAVY SINGLE-BREASTED JACKET PINNED ON TORSO (left half + lapel, x=3..10, y=9..26)!
    # Classic bespoke tailoring detail: structured navy wool half-canvas jacket under construction!
    rect(img, 5, 9, 8, 9, nv[4])
    px(img, 4, 9, nv[1])
    rect(img, 3, 10, 9, 15, nv[3])
    rect(img, 4, 16, 9, 21, nv[2])
    rect(img, 4, 22, 9, 26, nv[3])
    # Left outer contour & sunlit shoulder highlight
    vline(img, 2, 10, 15, nv[0])
    vline(img, 3, 16, 26, nv[0])
    vline(img, 4, 10, 15, nv[4])
    hline(img, 4, 9, 26, nv[1])
    # Rolled notched lapel diagonal & white canvas chest piece peek!
    line_px(img, 8, 9, 9, 16, nv[4])
    px(img, 7, 10, cr[5])  # horsehair chest canvas basted onto lapel
    # CRISP WHITE HAND-BASTING STITCHES (dashed white cotton tacking marks!) & pearl pinheads
    for by in (10, 12, 14, 17, 19, 22, 24):
        px(img, 8, by, wh[6])
    for bx in (4, 6):
        px(img, bx, 12, wh[6])  # horizontal shoulder/chest basting line!
        px(img, bx, 25, wh[5])  # hem basting line!
    px(img, 11, 13, R["red"][4])  # red glass pinhead stuck into linen shoulder!
    px(img, 11, 18, wh[6])        # pearl pinhead at waist

    # Yellow Tailor's Measuring Tape draped casually over the mannequin's right neck/shoulder!
    vline(img, 11, 8, 19, yl[5])
    px(img, 10, 8, yl[4])
    px(img, 11, 12, wd[2])
    px(img, 11, 16, wd[2])
    px(img, 11, 20, st[5])

    return img


# ---------------------------------------------------------------------------
# 10. mo2k-c17-shoe-repair-bnch (3x2 = 48x32, Form-Class A)
#     구두수선방 굽갈이 그라인더 & 가죽 수선대
# ---------------------------------------------------------------------------
def gen_shoe_repair_bnch() -> Image.Image:
    img = new_canvas(3, 2)  # 48x32
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    md = R["midori"]
    tl = R["teal"]
    ku = R["kuro"]
    mp = R["maple"]
    yl = R["yellow"]
    rd = R["red"]
    ch = R["cha"]
    sw = R["straw"]

    # Ground contact shadow
    rect(img, 4, 27, 46, 29, R["pavement"][0])

    # ---- UNDER-BENCH REPAIRED SHOE CUBBY SHELF & HEAVY TIMBER LEGS (y=17..28) ----
    # Dark workshop interior & lower cubby shelf (x=4..43, y=20..27)
    rect(img, 5, 20, 42, 26, dw[2])
    hline(img, 5, 42, 26, wd[3])
    hline(img, 5, 42, 27, dw[0])
    vline(img, 24, 20, 26, dw[3])  # middle cubby divider

    # Pairs of polished dress shoes & leather boots lined up on lower shelf waiting for customers!
    # Pair 1: Glossy black Oxford shoes (x=7..13, y=23..25)
    rect(img, 7, 24, 9, 25, ku[1])
    px(img, 8, 24, ku[5])
    rect(img, 11, 24, 13, 25, ku[1])
    px(img, 12, 24, ku[5])
    # Pair 2: Tan chelsea ankle boots (x=16..22, y=22..25)
    rect(img, 16, 22, 18, 25, fw[3])
    px(img, 17, 23, fw[5])
    rect(img, 20, 22, 22, 25, fw[3])
    px(img, 21, 23, fw[5])
    # Right cubby: Oxblood loafers & stacked rubber Vibram heel soles (x=26..40)
    rect(img, 26, 24, 29, 25, mp[3])
    px(img, 27, 24, mp[5])
    rect(img, 30, 24, 33, 25, mp[3])
    px(img, 31, 24, mp[5])
    # Stack of black & tan leather replacement soles (x=36..41, y=22..25)
    hline(img, 36, 41, 25, ku[1])
    hline(img, 36, 41, 24, cd[4])
    hline(img, 36, 41, 23, ku[2])
    hline(img, 36, 41, 22, cd[5])

    # Front tool drawer apron (y=17..20)
    rect(img, 3, 17, 44, 20, wd[2])
    hline(img, 3, 44, 20, dw[0])
    rect(img, 6, 18, 21, 19, wd[3])
    hline(img, 12, 15, 18, st[4])
    rect(img, 26, 18, 41, 19, wd[3])
    hline(img, 32, 35, 18, st[4])

    # Heavy cobbler bench timber legs (x=3..4 and x=43..44, y=17..28)
    for lx in (3, 43):
        rect(img, lx, 17, lx + 1, 28, wd[3])
        vline(img, lx, 17, 28, dw[0])
        vline(img, lx + 1, 17, 27, wd[5])
        hline(img, lx, lx + 1, 28, dw[0])

    # ---- CLASS A HARDWOOD COBBLER WORKBENCH TOP (x=2..45, y=8..16 = 8px deep 3/4 top plane!) ----
    frame(img, 2, 8, 45, 16, dw[0])
    rect(img, 3, 9, 44, 14, wd[5])
    hline(img, 3, 44, 9, cd[5])
    # Worn dark rubber/leather anvil work mat in the center of the bench (x=19..30, y=10..14)
    rect(img, 19, 10, 30, 13, ku[2])
    hline(img, 19, 30, 10, ku[3])
    # Crisp 1px front bevel highlight + 2px heavy hardwood slab edge
    hline(img, 3, 44, 14, cd[6])
    hline(img, 3, 44, 15, wd[3])
    hline(img, 3, 44, 16, dw[2])

    # ---- LEFT: INDUSTRIAL SHOE-HEEL BELT & WHEEL FINISHING GRINDER (x=4..17, y=2..13) ----
    # Vintage green-enameled cast-iron cobbler's grinder/polisher housing with twin side wheel hoods!
    # Heavy bolted base plate on bench (x=5..16, y=11..13)
    rect(img, 5, 11, 16, 13, md[1])
    hline(img, 6, 15, 12, md[3])
    # Central motor drum & top dust-collector hood (x=8..13, y=3..11)
    frame(img, 8, 3, 13, 11, md[0])
    rect(img, 9, 4, 12, 10, md[3])
    hline(img, 9, 12, 4, md[5])   # 3/4 top highlight of grinder housing
    hline(img, 9, 12, 5, md[4])
    px(img, 10, 8, rd[4])         # red toggle power switch
    px(img, 11, 8, yl[4])         # indicator lamp

    # Left Protective Hood + Coarse Sanding Belt/Drum Wheel (x=4..8, y=4..11)
    frame(img, 4, 4, 8, 11, md[0])
    rect(img, 5, 4, 7, 5, md[4])  # curved hood top
    # Exposed coarse tan sanding wheel inside left hood (x=5..7, y=6..10)
    rect(img, 5, 6, 7, 10, sw[3])
    vline(img, 6, 6, 10, sw[4])
    px(img, 6, 7, sw[5])

    # Right Protective Hood + Horsehair Wax Buffing Wheel (x=13..17, y=4..11)
    frame(img, 13, 4, 17, 11, md[0])
    rect(img, 14, 4, 16, 5, md[4])
    # Exposed dark-brown bristle buffing wheel + steel spindle nut (x=14..16, y=6..10)
    rect(img, 14, 6, 16, 10, ch[3])
    vline(img, 15, 6, 10, ch[5])
    px(img, 16, 8, st[5])

    # ---- CENTER: CAST-IRON COBBLER'S SHOE LAST ("IRON FOOT") & HAMMER (x=20..30, y=4..13) ----
    # Cast-iron flanged socket bolted to center mat + vertical post (x=22..24, y=7..13)
    rect(img, 21, 12, 25, 13, st[2])
    vline(img, 23, 7, 12, st[3])
    vline(img, 22, 8, 12, st[1])
    # Inverted Oxblood Leather Dress Shoe mounted upside-down on the iron last for heel/sole repair! (x=20..26, y=4..7)
    rect(img, 20, 5, 26, 6, mp[3])
    hline(img, 20, 26, 4, fw[5])   # fresh natural-leather replacement sole facing UP!
    rect(img, 25, 3, 26, 4, ku[1]) # raised rubber heel block at right end!
    px(img, 21, 6, mp[5])
    vline(img, 19, 5, 6, mp[0])

    # Cobbler's curved-peen hammer & tiny brass tacks on dark work mat (x=27..30, y=10..12)
    line_px(img, 27, 12, 29, 10, wd[5])  # wooden handle
    px(img, 29, 10, st[5])               # steel hammer head
    px(img, 30, 11, st[4])
    px(img, 26, 11, yl[5])               # brass tacks!
    px(img, 27, 10, yl[4])

    # ---- RIGHT: SHOE POLISH TINS, SHINE BRUSH & GLEAMING LEATHER LOAFERS (x=31..43, y=7..13) ----
    # Round yellow/gold Kiwi-style wax polish tin & red polish tin (x=31..35, y=8..10)
    rect(img, 31, 8, 33, 9, yl[4])
    px(img, 32, 8, yl[5])
    hline(img, 31, 33, 10, yl[2])
    rect(img, 34, 9, 35, 10, rd[4])
    px(img, 34, 9, rd[5])
    # Wooden horsehair shine brush (x=31..34, y=11..12)
    hline(img, 31, 34, 11, cd[5])
    hline(img, 31, 34, 12, ku[1])

    # Pair of freshly polished Cognac-Brown Leather Penny Loafers on right corner (x=36..43, y=8..13)
    for lx in (36, 40):
        # Rich cognac leather upper + dark welt sole without heavy black box
        rect(img, lx, 9, lx + 2, 12, fw[4])
        hline(img, lx, lx + 2, 8, fw[2])       # rear heel collar
        px(img, lx + 1, 9, ku[1])              # dark foot opening
        hline(img, lx, lx + 2, 10, fw[5])      #penny strap bridge!
        px(img, lx + 1, 11, cd[6])             # polished vamp highlight
        px(img, lx + 1, 12, wh[6])             # mirror-shine wax toe glint!
        hline(img, lx, lx + 2, 13, dw[0])      # Goodyear leather welt sole
        vline(img, lx + 3, 10, 13, wd[2])      # soft drop shadow on benchtop

    return img


# ---------------------------------------------------------------------------
# Catalog manifest & 4x labeled QA sheet builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c17-coin-washer-row", "24h Coin Washer Row (2x)", 3, 3, "A", gen_coin_washer_row),
    ("mo2k-c17-coin-dryer-stack", "Stacked Coin Dryer", 2, 3, "A", gen_coin_dryer_stack),
    ("mo2k-c17-detergent-vend", "Detergent & Coin Vend", 2, 3, "A", gen_detergent_vend),
    ("mo2k-c17-laundry-fold-tbl", "Folding Table & Wire Cart", 3, 2, "A", gen_laundry_fold_tbl),
    ("mo2k-c17-dryclean-convey", "Dry-Clean Conveyor Rack", 4, 3, "C", gen_dryclean_convey),
    ("mo2k-c17-steam-press-iron", "Vacuum Steam Press & Boiler", 3, 2, "C", gen_steam_press_iron),
    ("mo2k-c17-tailor-sewing", "Industrial Juki Sewing Table", 3, 2, "A", gen_tailor_sewing),
    ("mo2k-c17-tailor-cutting", "Bespoke Tailor Cutting Table", 4, 2, "A", gen_tailor_cutting),
    ("mo2k-c17-tailor-mannequin", "Tailor Mannequin & Bolt Shelf", 2, 3, "C", gen_tailor_mannequin),
    ("mo2k-c17-shoe-repair-bnch", "Cobbler Grinder & Bench", 3, 2, "A", gen_shoe_repair_bnch),
]


def verify_in_memory(item_id: str, img: Image.Image, w: int, h: int, allowed: set[tuple[int, int, int]]) -> None:
    assert img.size == (w * 16, h * 16), f"{item_id}: wrong size {img.size}"
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            assert a in (0, 255), f"{item_id}: alpha violation {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black at ({x},{y})"
                assert (r, g, b) in allowed, f"{item_id}: palette violation {(r,g,b)} at ({x},{y})"


def build_preview_4x(rendered: list[tuple[str, str, int, int, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c17_b03 (Laundromat / Dry Cleaner / Tailor / Cobbler) - 4x QA Sheet [fable-city]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, label, wt, ht, fcls, spr) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card background & subtle border
        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(42, 45, 60, 255), outline=(72, 76, 96, 255))

        # Checkerboard stage behind 4x sprite
        spr4 = spr.resize((spr.width * 4, spr.height * 4), Image.Resampling.NEAREST)
        sx = cx0 + (cell_w - spr4.width) // 2
        sy = cy0 + 28 + (184 - spr4.height) // 2

        for ty in range(0, spr4.height, 16):
            for tx in range(0, spr4.width, 16):
                chk = (56, 60, 78, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (48, 52, 68, 255)
                draw.rectangle([sx + tx, sy + ty, sx + min(tx + 15, spr4.width - 1), sy + min(ty + 15, spr4.height - 1)], fill=chk)

        # Subtle 16px tile grid outline (64px at 4x)
        for gx in range(0, spr4.width + 1, 64):
            draw.line([(sx + gx, sy), (sx + gx, sy + spr4.height)], fill=(80, 86, 110, 255), width=1)
        for gy in range(0, spr4.height + 1, 64):
            draw.line([(sx, sy + gy), (sx + spr4.width, sy + gy)], fill=(80, 86, 110, 255), width=1)

        sheet.alpha_composite(spr4, (sx, sy))

        # 1x inset preview in top-right of card
        ix = cx0 + cell_w - spr.width - 14
        iy = cy0 + 12
        draw.rectangle([ix - 2, iy - 2, ix + spr.width + 1, iy + spr.height + 1], fill=(34, 36, 48, 255), outline=(92, 98, 120, 255))
        sheet.alpha_composite(spr, (ix, iy))

        # Labels
        badge_col = (104, 188, 116, 255) if fcls == "A" else (108, 188, 160, 255)
        draw.text((cx0 + 12, cy0 + 10), f"[{fcls}] {wt}x{ht} ({spr.width}x{spr.height}px)", fill=badge_col, font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 38), item_id, fill=(242, 238, 234, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 22), label, fill=(180, 186, 204, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = {(c[0], c[1], c[2]) for cols in R.values() for c in cols}
    rendered = []

    for item_id, label, wt, ht, fcls, fn in ITEMS:
        spr = fn()
        verify_in_memory(item_id, spr, wt, ht, allowed)
        out_path = PIECES_DIR / f"{item_id}.png"
        spr.save(out_path)
        rendered.append((item_id, label, wt, ht, fcls, spr))
        print(f"Generated {out_path.name} ({spr.width}x{spr.height}, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Wrote 4x QA preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
