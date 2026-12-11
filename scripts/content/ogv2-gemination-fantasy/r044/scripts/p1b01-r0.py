import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for cols in RAMP.values() for rgba in cols
}


def pset(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def blit_template(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                pset(img, x0 + dx, y0 + dy, cmap[ch])


def apply_layer_with_outline(
    img: Image.Image,
    layer_pixels: dict[tuple[int, int], tuple[int, int, int, int]],
    outline_rgba: tuple[int, int, int, int],
) -> None:
    mask = set(layer_pixels.keys())
    for (x, y), col in layer_pixels.items():
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_border = True
                break
        pset(img, x, y, outline_rgba if is_border else col)


def draw_contact_shadow(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float
) -> None:
    core = RAMP["ink"][0]
    soft = RAMP["pavement"][0]
    for y in range(img.height):
        for x in range(img.width):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.60:
                pset(img, x, y, core)
            elif d <= 1.0:
                pset(img, x, y, soft)


def draw_pomegranate_juice_cistern() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under cradle feet and belly
    draw_contact_shadow(img, 15.5, 29.1, 12.2, 2.0)

    wood = RAMP["wood"]
    red = RAMP["red"]
    cedar = RAMP["cedar"]
    yellow = RAMP["yellow"]
    pink = RAMP["pink"]

    # 2. Rear wooden cradle cheek tips peeking out in 3/4 depth
    back_cradle: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(19, 24):
        for x in range(3, 7):
            back_cradle[(x, y)] = wood[4] if y == 20 else wood[2]
        for x in range(25, 29):
            back_cradle[(x, y)] = wood[3] if y == 20 else wood[1]
    apply_layer_with_outline(img, back_cradle, wood[0])

    # 3. Plump ribbed crimson ceramic pomegranate barrel body
    row_spans = {
        6: (11, 20),
        7: (9, 22),
        8: (7, 24),
        9: (6, 25),
        10: (5, 26),
        11: (5, 26),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (6, 25),
        22: (7, 24),
        23: (8, 23),
        24: (9, 22),
        25: (11, 20),
    }
    pom_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            nx = (x - 15.5) / 12.0
            ny = (y - 15.0) / 10.5
            nz_sq = max(0.05, 1.0 - min(0.95, nx * nx * 0.85 + ny * ny * 0.85))
            nz = math.sqrt(nz_sq)
            # Subtle 5-lobed pomegranate rib undulation
            lobe = 0.085 * math.cos(nx * math.pi * 3.2)
            # Top-left 3/4 lighting
            lit = (-0.52 * nx - 0.62 * ny + 0.58 * nz) + lobe
            if y <= 12:
                lit += 0.10  # clearly lit 3/4 upper shoulder plane
            if lit > 0.64:
                col = red[4]
            elif lit > 0.34:
                col = red[3]
            elif lit > 0.02:
                col = red[2]
            else:
                col = red[1]
            pom_pixels[(x, y)] = col

    apply_layer_with_outline(img, pom_pixels, red[0])

    # Glazed ceramic highlights on upper-left pomegranate shoulder
    glaze_r5 = [
        (8, 9), (9, 9), (10, 9),
        (7, 10), (8, 10), (9, 10),
        (7, 11), (8, 11),
        (6, 12), (7, 12),
        (6, 13),
        (12, 10), (13, 10),
    ]
    for gx, gy in glaze_r5:
        pset(img, gx, gy, red[5])
    pset(img, 8, 10, pink[5])
    pset(img, 9, 10, pink[5])

    # 4. Crown-shaped stopper plugged via cork ring into 3/4 ceramic collar
    crown_cmap = {
        "0": red[0],
        "1": red[1],
        "2": red[2],
        "3": red[3],
        "4": red[4],
        "5": red[5],
        "c": cedar[0],
        "C": cedar[2],
        "d": cedar[3],
        "D": cedar[4],
        "e": cedar[5],
    }
    crown_rows = [
        "..0..00..0..",
        "0.00054000.0",
        "050115411020",
        "054055430320",
        ".0554433220.",
        ".0000000000.",
        "..cedDDCCc..",
        ".0554433210.",
        "..00111100..",
    ]
    blit_template(img, 10, 1, crown_rows, crown_cmap)

    # 5. Low wooden cradle wrapping lower belly with cheek-posts, arched rail, and feet
    cradle_cmap = {
        "0": wood[0],
        "1": wood[1],
        "2": wood[2],
        "3": wood[3],
        "4": wood[4],
        "5": wood[5],
        "6": wood[6],
    }
    cradle_rows = [
        "00000..............00000",  # y=20: top outline of left & right cradle posts
        "06650..............05440",  # y=21: visible 3/4 top planes of side posts
        "054450............043320",  # y=22: curved saddle cheeks hugging barrel
        "043450000000000000033210",  # y=23: back seam of low front cross-beam
        "043455554421124444333210",  # y=24: 3/4 top ledge of beam (shadow under tap)
        "046444344333333233226210",  # y=25: front grained face + joinery dowels
        "033323222221222112112110",  # y=26: lower shaded edge of wooden rail
        "033220000000000000022110",  # y=27: arched clearance under center rail
        "03220..............02110",  # y=28: sturdy left & right cradle feet
        "00000..............00000",  # y=29: grounded foot outlines
    ]
    blit_template(img, 4, 20, cradle_rows, cradle_cmap)

    # 6. Chunky brass tap with T-handle projecting from front belly
    tap_cmap = {
        "0": yellow[0],
        "1": yellow[1],
        "2": yellow[2],
        "3": yellow[3],
        "4": yellow[4],
        "5": yellow[5],
        "s": red[1],
    }
    tap_rows = [
        ".000000.",  # y=14: T-handle top outline
        "05544320",  # y=15: gleaming brass T-bar handle
        "00043000",  # y=16: T-bar underside & stem
        "..0430..",  # y=17: valve stem
        ".045420s",  # y=18: front escutcheon flange & barrel top
        ".055430s",  # y=19: chunky projecting brass spigot barrel
        ".044320s",  # y=20: lower barrel & cast shadow on ceramic
        "..0530ss",  # y=21: downward spout curve
        "..0420..",  # y=22: chunky spout nozzle
        "..0110..",  # y=23: spout tip & dark bore opening above rail
    ]
    blit_template(img, 12, 14, tap_rows, tap_cmap)

    # Tiny ceramic specular accent beside tap flange for extra material pop
    draw.point([(11, 17)], fill=red[4])

    return img


def draw_caravan_bread_sling() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Grounded contact shadow beneath wide buckled base
    draw_contact_shadow(img, 15.5, 29.2, 13.0, 2.0)

    yellow = RAMP["yellow"]  # rich ochre leather ramp
    cha = RAMP["cha"]        # roasted crusty bread ramp
    cream = RAMP["cream"]    # flour-scored pale bread crumb
    steel = RAMP["steel"]    # metal base buckles

    # 2. One thick ochre leather carrying loop rising behind the loaves
    loop_cmap = {str(i): yellow[i] for i in range(6)}
    loop_rows = [
        "...000000...",  # y=1
        "..05554430..",  # y=2: 3/4 top arch highlight
        ".0554443320.",  # y=3: thick strap arch
        "054400003320",  # y=4: inner top arch outline
        "0540....0320",  # y=5: clear open loop hole
        "0540....0320",  # y=6: clear open loop hole
        "0430....0320",  # y=7: thick upright loop pillars
        "0430....0210",  # y=8
        "0320....0210",  # y=9
        "0210....0110",  # y=10: joins back rim of sling
    ]
    blit_template(img, 10, 1, loop_rows, loop_cmap)

    # 3. Back interior leather wall of the wide open sling
    back_sling: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(10, 19):
        xl = 4 if y == 10 else 3
        xr = 27 if y == 10 else 28
        for x in range(xl, xr + 1):
            back_sling[(x, y)] = yellow[2] if x <= 7 else yellow[1]
    apply_layer_with_outline(img, back_sling, yellow[0])

    # 4. Three oval loaves standing upright side-by-side inside the sling
    def draw_upright_loaf(x0: int, x1: int, y0: int, y1: int, slashes: list[tuple[int, int, int]]) -> None:
        loaf_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        cx = 0.5 * (x0 + x1)
        cy = 0.5 * (y0 + y1)
        rx = 0.5 * (x1 - x0) + 0.45
        ry = 0.5 * (y1 - y0) + 0.45
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                # Rounded upright oval shape
                if (nx * nx * 0.92 + ny * ny) <= 1.0:
                    nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.8 + ny * ny * 0.8)))
                    lit = -0.48 * nx - 0.58 * ny + 0.62 * nz
                    if y <= y0 + 4:
                        lit += 0.14  # clearly visible 3/4 rounded top dome
                    if lit > 0.72:
                        c = cha[7]
                    elif lit > 0.50:
                        c = cha[6]
                    elif lit > 0.25:
                        c = cha[5]
                    elif lit > 0.0:
                        c = cha[4]
                    elif lit > -0.24:
                        c = cha[3]
                    else:
                        c = cha[2]
                    loaf_px[(x, y)] = c
        apply_layer_with_outline(img, loaf_px, cha[0])
        for sx, sy, cidx in slashes:
            pset(img, sx, sy, cream[cidx])
            pset(img, sx, sy + 1, cha[6])

    # Left and right upright oval loaves
    draw_upright_loaf(
        5, 11, 8, 20,
        [(7, 11, 6), (8, 11, 5), (9, 12, 5), (7, 15, 5), (8, 15, 4), (9, 16, 4)],
    )
    draw_upright_loaf(
        20, 26, 8, 20,
        [(22, 11, 5), (23, 11, 5), (24, 12, 4), (22, 15, 5), (23, 15, 4), (24, 16, 3)],
    )
    # Center upright oval loaf standing 1px proud in front/center
    draw_upright_loaf(
        12, 19, 7, 20,
        [
            (14, 10, 6), (15, 10, 6), (16, 11, 5), (17, 11, 5),
            (14, 14, 5), (15, 14, 5), (16, 15, 4), (17, 15, 4),
        ],
    )

    # 5. Wide ochre leather sling body (curled side wings + stitched front cradle)
    def front_top_y(x: int) -> int:
        d = min(x - 2, 29 - x)
        if d == 0:
            return 13
        if d in (1, 2):
            return 11
        if d == 3:
            return 14
        if d == 4:
            return 16
        if d == 5:
            return 17
        return 18

    sling_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for x in range(2, 30):
        yt = front_top_y(x)
        d_edge = min(x - 2, 29 - x)
        yb = 22 if d_edge == 0 else (24 if d_edge == 1 else 25)
        for y in range(yt, yb + 1):
            nx = (x - 15.5) / 14.0
            dy_lip = y - yt
            if dy_lip == 1:
                # Bright 3/4 rolled upper rim of the leather sling
                c = yellow[5] if x < 14 else (yellow[4] if x < 23 else yellow[3])
            elif dy_lip == 2 and 6 <= x <= 25 and x % 2 == 0:
                # Saddle-stitching line along front apron
                c = yellow[5] if x < 19 else yellow[4]
            else:
                lit = -0.45 * nx - 0.25 * ((y - 19.0) / 6.0) + 0.35
                if lit > 0.52:
                    c = yellow[4]
                elif lit > 0.22:
                    c = yellow[3]
                elif lit > -0.05:
                    c = yellow[2]
                else:
                    c = yellow[1]
            sling_px[(x, y)] = c
    apply_layer_with_outline(img, sling_px, yellow[0])

    # 6. Wide buckled leather base platform + two chunky steel buckles
    base_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(25, 29):
        xl = 5 if y == 28 else 4
        xr = 26 if y == 28 else 27
        for x in range(xl, xr + 1):
            if y == 26:
                c = yellow[4] if x < 12 else (yellow[3] if x < 21 else yellow[2])
            elif y == 27:
                c = yellow[3] if x < 11 else (yellow[2] if x < 20 else yellow[1])
            else:
                c = yellow[1]
            base_px[(x, y)] = c
    apply_layer_with_outline(img, base_px, yellow[0])

    # Vertical cinch straps feeding into the base buckles
    for bx in (7, 20):
        for y in range(21, 29):
            pset(img, bx + 1, y, yellow[0])
            pset(img, bx + 2, y, yellow[2] if bx == 7 else yellow[1])
            pset(img, bx + 3, y, yellow[0])

    buckle_cmap = {
        "0": steel[0],
        "2": steel[2],
        "3": steel[3],
        "4": steel[4],
        "5": steel[5],
        "6": steel[6],
        "L": yellow[1],
    }
    buckle_rows = [
        "00000",
        "06650",
        "066L0",
        "05430",
        "00000",
    ]
    blit_template(img, 7, 23, buckle_rows, buckle_cmap)
    blit_template(img, 20, 23, buckle_rows, buckle_cmap)

    return img


def draw_disc_slab(
    img: Image.Image,
    cx: float,
    cy_top: float,
    cy_bot: float,
    rx: float,
    ry: float,
    ramp: list[tuple[int, int, int, int]],
    is_cushion: bool = False,
) -> None:
    px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    hi = len(ramp) - 1
    for y in range(img.height):
        for x in range(img.width):
            dx = (x - cx) / rx
            in_top = (dx * dx + ((y - cy_top) / ry) ** 2) <= 1.0
            in_bot = (dx * dx + ((y - cy_bot) / ry) ** 2) <= 1.0
            in_side = (abs(x - cx) <= rx) and (cy_top <= y <= cy_bot)
            if not (in_top or in_bot or in_side):
                continue

            if in_top:
                dy = (y - cy_top) / ry
                # Broad flat 3/4 top surface shaded from top-left
                lit = -0.45 * dx - 0.45 * dy + 0.62
                if is_cushion:
                    idx = hi if lit > 0.72 else (hi - 1 if lit > 0.48 else hi - 2)
                else:
                    # Subtle concentric wood-grain ring modulation
                    ring = math.sqrt(dx * dx + dy * dy)
                    grain = -0.08 if 0.52 < ring < 0.66 else 0.0
                    v = lit + grain
                    if v > 0.76:
                        idx = hi
                    elif v > 0.50:
                        idx = hi - 1
                    elif v > 0.25:
                        idx = hi - 2
                    else:
                        idx = max(1, hi - 3)
                    # Top-front bevel gleam along rim
                    if dy > 0.68 and dx < 0.35:
                        idx = min(hi, idx + 1)
                px[(x, y)] = ramp[idx]
            else:
                # Cylindrical front edge of disc or padded cushion
                cyl = -math.sin(dx * 1.35 - 0.45)  # peak highlight on front-left
                if is_cushion:
                    idx = max(1, min(hi - 2, int(round(2.2 + 1.3 * cyl))))
                else:
                    idx = max(1, min(hi - 1, int(round(2.5 + 1.6 * cyl))))
                    if (x + y) % 5 == 0 and idx > 1:
                        idx -= 1  # subtle wood grain streak
                px[(x, y)] = ramp[idx]

    apply_layer_with_outline(img, px, ramp[0])


def draw_sand_filled_hourglass_stool() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow beneath lower indigo wooden disc
    draw_contact_shadow(img, 15.5, 29.2, 12.0, 2.0)

    navy = RAMP["navy"]
    glass = RAMP["glass"]
    orange = RAMP["orange"]
    cream = RAMP["cream"]

    # 2. Lower wide indigo wooden disc (24px wide, visible 3/4 top plane & thick front edge)
    draw_disc_slab(img, 15.5, 24.2, 26.5, 11.6, 3.2, navy, is_cushion=False)
    # Cast shadow ring on upper surface of bottom disc around hourglass seat
    for x in range(18, 26):
        for y in range(23, 26):
            if ((x - 15.5) / 10.2) ** 2 + ((y - 24.2) / 2.5) ** 2 <= 1.0:
                pset(img, x, y, navy[1])

    # 3. Squat hourglass with visibly pinched glass waist & vibrant orange sand
    hg_spans = {
        11: (7, 24),
        12: (7, 24),
        13: (7, 24),
        14: (8, 23),
        15: (9, 22),
        16: (11, 20),
        17: (13, 18),  # visibly pinched waist (6px wide vs 24px wide discs)
        18: (13, 18),  # visibly pinched waist
        19: (11, 20),
        20: (9, 22),
        21: (8, 23),
        22: (7, 24),
        23: (7, 24),
        24: (8, 23),
        25: (11, 20),
    }

    hg_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y, (xl, xr) in hg_spans.items():
        for x in range(xl, xr + 1):
            # Glass wall thickness just inside the 1px glass[0] silhouette border
            if x == xl + 1:
                if y in (13, 14, 15, 20, 21, 22):
                    hg_px[(x, y)] = glass[6]
                else:
                    hg_px[(x, y)] = glass[5]
                continue
            if x == xr - 1:
                hg_px[(x, y)] = glass[2] if y >= 14 else glass[1]
                continue
            if y == 24 and (x <= xl + 2 or x >= xr - 2):
                hg_px[(x, y)] = glass[4] if x < 16 else glass[2]
                continue

            # Interior of upper bulb, pinched waist, and lower bulb
            nx = (x - 15.5) / max(1.0, (xr - xl) * 0.5)
            if y <= 13:
                # Empty upper glass chamber shaded under overhanging top disc
                if y <= 12:
                    c = glass[1]
                else:
                    c = glass[4] if x == 10 else (glass[3] if nx < 0 else glass[2])
                hg_px[(x, y)] = c
            elif y == 14:
                # 3/4 elliptical top surface of draining orange sand with central vortex dip
                if 14 <= x <= 17:
                    c = orange[2]
                elif x < 14:
                    c = orange[5]
                else:
                    c = orange[3]
                hg_px[(x, y)] = c
            elif y in (15, 16):
                # Remaining orange sand cone in upper bulb funneling to waist
                if nx < -0.35:
                    c = orange[5]
                elif nx < 0.05:
                    c = orange[4]
                elif nx < 0.42:
                    c = orange[3]
                else:
                    c = orange[2] if y == 15 else orange[1]
                hg_px[(x, y)] = c
            elif y in (17, 18):
                # Falling stream of bright orange sand inside the narrow glass waist
                hg_px[(x, y)] = orange[5] if x == 15 else orange[3]
            elif y == 19:
                # Stream dropping through upper air of lower bulb
                if x in (15, 16):
                    hg_px[(x, y)] = orange[5] if x == 15 else orange[3]
                else:
                    hg_px[(x, y)] = glass[3] if x < 15 else glass[2]
            elif y == 20:
                # Apex of conical orange sand mound in lower bulb
                if 13 <= x <= 18:
                    hg_px[(x, y)] = orange[5] if x <= 14 else (orange[3] if x <= 16 else orange[2])
                else:
                    hg_px[(x, y)] = glass[4] if x == 11 else (glass[3] if x < 15 else glass[2])
            elif y == 21:
                if 11 <= x <= 20:
                    if x <= 13:
                        c = orange[5]
                    elif x <= 15:
                        c = orange[4]
                    elif x <= 18:
                        c = orange[3]
                    else:
                        c = orange[2]
                    hg_px[(x, y)] = c
                else:
                    hg_px[(x, y)] = glass[3] if x < 15 else glass[2]
            else:
                # Full conical heap of orange sand filling lower squat glass bulb
                if nx < -0.42:
                    c = orange[5]
                elif nx < -0.05:
                    c = orange[4]
                elif nx < 0.35:
                    c = orange[3]
                elif nx < 0.65:
                    c = orange[2]
                else:
                    c = orange[1]
                # Subtle sand grain sparkle/texture
                if (x, y) in ((13, 22), (15, 23)):
                    c = orange[4]
                elif (x, y) in ((17, 22), (19, 23)):
                    c = orange[2]
                hg_px[(x, y)] = c

    apply_layer_with_outline(img, hg_px, glass[0])

    # Crisp glass specular highlights over upper & lower bulbs
    pset(img, 10, 13, glass[6])
    pset(img, 11, 20, glass[6])

    # 4. Upper wide indigo wooden disc capping the squat hourglass
    draw_disc_slab(img, 15.5, 7.2, 9.5, 11.6, 3.2, navy, is_cushion=False)

    # 5. Flat padded seat cushion mounted concentrically atop the upper indigo disc
    draw_disc_slab(img, 15.5, 5.1, 6.5, 9.4, 2.6, cream, is_cushion=True)

    # Tufted upholstery dimples & soft highlight puffs on flat seat top plane
    for tx, ty in ((11, 5), (15, 5), (20, 5)):
        pset(img, tx, ty, cream[2])
        pset(img, tx - 1, ty, cream[6])

    return img


def validate_sprite(name: str, img: Image.Image) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{name}: expected (32, 32), got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{name}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite contains no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-pomegranate-juice-cistern": draw_pomegranate_juice_cistern(),
        "fa-caravan-bread-sling": draw_caravan_bread_sling(),
        "fa-sand-filled-hourglass-stool": draw_sand_filled_hourglass_stool(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()