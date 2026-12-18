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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def pset(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height and rgba is not None:
        img.putpixel((x, y), rgba)


def draw_contact_shadow(img, cx, cy, rx, ry):
    core = PAL["asphalt"][0]
    edge = PAL["pavement"][0]
    for y in range(img.height):
        fy = y + 0.5
        for x in range(img.width):
            fx = x + 0.5
            d2 = ((fx - cx) / rx) ** 2 + ((fy - cy) / ry) ** 2
            if d2 <= 0.48:
                pset(img, x, y, core)
            elif d2 <= 1.0:
                pset(img, x, y, edge)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode or size {img.mode} {img.size}")
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color {(r, g, b)} at ({x},{y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-garden-irises
# ---------------------------------------------------------------------------
def draw_sword_blade(img, p0, pc, p1, w_base, bright=False):
    fol = PAL["foliage"]
    pixels = {}
    steps = 90
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * pc[0] + t * t * p1[0]
        by = mt * mt * p0[1] + 2 * mt * t * pc[1] + t * t * p1[1]
        tx = 2 * mt * (pc[0] - p0[0]) + 2 * t * (p1[0] - pc[0])
        ty = 2 * mt * (pc[1] - p0[1]) + 2 * t * (p1[1] - pc[1])
        tlen = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tlen, tx / tlen
        if nx > 0:
            nx, ny = -nx, -ny
        hw = max(0.35, w_base * (1.0 - (t ** 1.32)))
        span = int(math.ceil(hw + 0.6))
        for k in range(-span * 2, span * 2 + 1):
            off = k * 0.45
            if abs(off) <= hw:
                px = int(round(bx + nx * off))
                py = int(round(by + ny * off))
                if 0 <= px < 32 and 0 <= py < 32:
                    prev = pixels.get((px, py))
                    if prev is None or abs(off) < abs(prev[0]):
                        pixels[(px, py)] = (off, hw, t)

    for (x, y), (off, hw, t) in pixels.items():
        left_out = (x - 1, y) not in pixels or (x, y - 1) not in pixels
        right_out = (x + 1, y) not in pixels or (x, y + 1) not in pixels
        if t > 0.90:
            col = fol[4] if bright else fol[3]
            if (x, y - 1) not in pixels and (x - 1, y) not in pixels and (x + 1, y) not in pixels:
                col = fol[1]
        elif right_out and not left_out:
            col = fol[0]
        elif left_out and hw > 0.75:
            col = fol[1]
        else:
            if off <= 0:
                if bright and t > 0.28 and t < 0.78:
                    col = fol[6] if off < -0.35 * hw else fol[5]
                else:
                    col = fol[5] if bright else fol[4]
            else:
                col = fol[3] if bright else fol[2]
        pset(img, x, y, col)


def draw_iris_bloom(img, cx, ty, variant=0):
    I0 = PAL["ink"][0]
    I1 = PAL["ink"][1]
    V1 = PAL["navy"][2]
    V2 = PAL["navy"][3]
    V3 = PAL["navy"][4]
    V4 = PAL["navy"][5]
    V5 = PAL["coolwhite"][3]
    P1 = PAL["pink"][1]
    G1 = PAL["yellow"][2]
    G2 = PAL["yellow"][3]
    G3 = PAL["yellow"][4]
    G4 = PAL["yellow"][5]

    grid = {
        0: {
            -2: I0, -1: I0, 0: I0, 1: I0, 2: I0,
        },
        1: {
            -3: I0, -2: V4, -1: V5, 0: V4, 1: V3, 2: V1, 3: I0,
        },
        2: {
            -4: I0, -3: V4, -2: V5 if variant == 0 else V4, -1: V3,
            0: V2, 1: V3, 2: V2, 3: V1, 4: I0,
        },
        3: {
            -4: I0, -3: V3, -2: V3, -1: V2, 0: I1, 1: V2, 2: V2, 3: V1, 4: I0,
        },
        4: {
            -5: I0, -4: V4, -3: V3, -2: I1, -1: P1, 0: G4, 1: P1, 2: I1,
            3: V3, 4: V2, 5: I0,
        },
        5: {
            -6: I0, -5: V4, -4: V3, -3: I1, -2: V4, -1: V3, 0: G4,
            1: V3, 2: V2, 3: I1, 4: V3, 5: V2, 6: I0,
        },
        6: {
            -6: I0, -5: V3, -4: V2, -3: I0, -2: V4, -1: V3, 0: G3,
            1: V3, 2: V2, 3: I0, 4: V2, 5: V1, 6: I0,
        },
        7: {
            -5: I0, -4: I0, -3: V4, -2: V3, -1: V3, 0: G3,
            1: V2, 2: V2, 3: V1, 4: I0, 5: I0,
        },
        8: {
            -4: I0, -3: V4, -2: V3, -1: V3, 0: G3,
            1: V2, 2: V2, 3: V1, 4: I0,
        },
        9: {
            -4: I0, -3: V3, -2: V3, -1: V2, 0: G2,
            1: V2, 2: V1, 3: V1, 4: I0,
        },
        10: {
            -4: I0, -3: I0, -2: V3, -1: V2, 0: G2,
            1: V2, 2: V1, 3: I0, 4: I0,
        },
        11: {
            -3: I0, -2: V2, -1: V2, 0: G1, 1: V1, 2: V1, 3: I0,
        },
        12: {
            -2: I0, -1: I0, 0: I0, 1: I0, 2: I0,
        },
    }

    for dy, row in grid.items():
        for dx, col in row.items():
            pset(img, cx + dx, ty + dy, col)


def make_irises():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw_contact_shadow(img, 16.5, 29.2, 8.2, 1.7)

    fol = PAL["foliage"]
    soil = PAL["soil"]

    # Back layer of tight blade-shaped leaf fan
    back_blades = [
        ((13.0, 28.0), (7.5, 22.5), (3.0, 17.0), 1.7),
        ((14.0, 28.0), (9.5, 20.5), (6.0, 15.0), 1.8),
        ((15.0, 28.0), (13.0, 21.0), (12.0, 15.0), 1.7),
        ((16.0, 28.0), (15.5, 19.0), (15.0, 10.0), 1.9),
        ((16.8, 28.0), (17.2, 20.5), (17.0, 13.0), 1.7),
        ((17.8, 28.0), (22.0, 22.5), (26.0, 19.0), 1.8),
        ((18.8, 28.0), (24.5, 24.5), (29.0, 21.0), 1.7),
    ]
    for p0, pc, p1, wb in back_blades:
        draw_sword_blade(img, p0, pc, p1, wb, bright=False)

    # Sturdy flower stalks rising to different heights
    for i in range(16):
        t = i / 15.0
        sx1 = int(round(14.0 * (1 - t) + 10.0 * t))
        sy1 = int(round(27.0 * (1 - t) + 13.0 * t))
        pset(img, sx1 - 1, sy1, fol[1])
        pset(img, sx1, sy1, fol[5])
        pset(img, sx1 + 1, sy1, fol[2])
        pset(img, sx1 + 2, sy1, fol[0])

        sx2 = int(round(17.5 * (1 - t) + 22.0 * t))
        sy2 = int(round(27.0 * (1 - t) + 18.0 * t))
        pset(img, sx2 - 1, sy2, fol[1])
        pset(img, sx2, sy2, fol[4])
        pset(img, sx2 + 1, sy2, fol[2])
        pset(img, sx2 + 2, sy2, fol[0])

    # Front overlapping 3/4 blades for volume and top-plane leaf faces
    front_blades = [
        ((13.8, 28.5), (10.2, 24.0), (7.0, 20.0), 2.0),
        ((18.2, 28.5), (21.2, 24.8), (24.0, 21.0), 1.9),
        ((15.2, 28.8), (13.8, 23.5), (12.0, 18.0), 2.0),
        ((16.8, 28.8), (18.0, 24.0), (19.0, 19.0), 1.9),
        ((16.0, 29.0), (15.8, 24.0), (15.5, 17.0), 2.1),
    ]
    for p0, pc, p1, wb in front_blades:
        draw_sword_blade(img, p0, pc, p1, wb, bright=True)

    # Small earthy root crown clasp at very bottom of fan
    for dx, col in [(-3, soil[0]), (-2, soil[2]), (-1, fol[1]), (0, fol[2]),
                    (1, soil[1]), (2, soil[0])]:
        pset(img, 16 + dx, 29, col)

    # Two violet iris blooms at different heights
    draw_iris_bloom(img, 10, 2, variant=0)
    draw_iris_bloom(img, 22, 7, variant=1)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-garden-plant-pot-stack
# ---------------------------------------------------------------------------
def draw_terracotta_frustum(img, cx, y_top, y_bot, rx_top, rx_bot, ry_bot, shadow_rim=None):
    org = PAL["orange"]
    brk = PAL["brick"]
    inside = set()
    meta = {}

    for y in range(32):
        fy = y + 0.5
        for x in range(32):
            fx = x + 0.5
            ok = False
            rx_cur = rx_bot
            if y_top <= fy <= y_bot:
                t = (fy - y_top) / max(0.01, (y_bot - y_top))
                rx_cur = rx_top * (1.0 - t) + rx_bot * t
                if abs(fx - cx) <= rx_cur:
                    ok = True
            elif fy > y_bot:
                rx_cur = rx_bot
                if ((fx - cx) / rx_bot) ** 2 + ((fy - y_bot) / ry_bot) ** 2 <= 1.0:
                    ok = True
            if ok:
                inside.add((x, y))
                u = (fx - (cx - rx_cur)) / max(0.01, 2.0 * rx_cur)
                meta[(x, y)] = (u, fx, fy)

    for (x, y) in inside:
        u, fx, fy = meta[(x, y)]
        is_border = (
            (x - 1, y) not in inside
            or (x + 1, y) not in inside
            or (x, y + 1) not in inside
        )
        if is_border:
            col = org[0]
        else:
            in_cast = False
            if shadow_rim is not None:
                rcy, rrx, rry = shadow_rim
                q = 1.0 - ((fx - cx) / rrx) ** 2
                y_rim = rcy + rry * math.sqrt(max(0.0, q))
                if fy <= y_rim + 1.35:
                    in_cast = True
            if in_cast:
                col = org[2] if u < 0.45 else org[1]
            else:
                if u < 0.15:
                    col = org[3]
                elif u < 0.43:
                    col = org[4]
                elif u < 0.69:
                    col = org[3]
                elif u < 0.86:
                    col = org[2]
                else:
                    col = org[1]
                if (x, y) in ((12, 26), (17, 25), (14, 27)):
                    col = brk[5] if u < 0.45 else brk[4]
        pset(img, x, y, col)


def draw_pot_collar(img, cx, cy1, cy2, rx, ry, open_mouth=False):
    org = PAL["orange"]
    dw = PAL["darkwood"]
    collar = set()
    in_top = set()

    for y in range(32):
        fy = y + 0.5
        for x in range(32):
            fx = x + 0.5
            top_d = ((fx - cx) / rx) ** 2 + ((fy - cy1) / ry) ** 2
            bot_d = ((fx - cx) / rx) ** 2 + ((fy - cy2) / ry) ** 2
            mid_ok = (cy1 <= fy <= cy2) and (abs(fx - cx) <= rx)
            if top_d <= 1.0:
                in_top.add((x, y))
                collar.add((x, y))
            elif bot_d <= 1.0 or mid_ok:
                collar.add((x, y))

    for (x, y) in collar:
        fx = x + 0.5
        fy = y + 0.5
        u = (fx - (cx - rx)) / (2.0 * rx)
        is_outline = (
            (x - 1, y) not in collar
            or (x + 1, y) not in collar
            or (x, y - 1) not in collar
            or (x, y + 1) not in collar
        )
        if is_outline:
            pset(img, x, y, org[0])
            continue

        if (x, y) in in_top:
            # Top plane of rim
            if fy >= cy1:
                if u < 0.48:
                    col = org[5]
                elif u < 0.74:
                    col = org[4]
                else:
                    col = org[3]
            else:
                col = org[4] if u < 0.55 else org[3]
            pset(img, x, y, col)
        else:
            # Front projecting vertical collar band
            just_under_lip = (x, y - 1) in in_top
            if just_under_lip:
                if u < 0.50:
                    col = org[5]
                elif u < 0.74:
                    col = org[4]
                elif u < 0.88:
                    col = org[3]
                else:
                    col = org[2]
            else:
                if u < 0.14:
                    col = org[3]
                elif u < 0.44:
                    col = org[4]
                elif u < 0.70:
                    col = org[3]
                elif u < 0.86:
                    col = org[2]
                else:
                    col = org[1]
            pset(img, x, y, col)

    if open_mouth:
        rx_m = rx - 2.3
        ry_m = ry - 1.3
        cy_m = cy1 - 0.1
        mouth = set()
        for y in range(32):
            fy = y + 0.5
            for x in range(32):
                fx = x + 0.5
                if ((fx - cx) / rx_m) ** 2 + ((fy - cy_m) / ry_m) ** 2 <= 1.0:
                    mouth.add((x, y))
        for (x, y) in mouth:
            fx = x + 0.5
            fy = y + 0.5
            edge = (
                (x - 1, y) not in mouth
                or (x + 1, y) not in mouth
                or (x, y - 1) not in mouth
                or (x, y + 1) not in mouth
            )
            u_m = (fx - (cx - rx_m)) / (2.0 * rx_m)
            v_m = (fy - (cy_m - ry_m)) / (2.0 * ry_m)
            if edge:
                col = org[0]
            elif u_m > 0.68 and v_m < 0.68:
                col = org[1] if u_m > 0.80 else org[0]
            elif u_m < 0.48 or v_m > 0.65:
                col = dw[0]
            else:
                col = dw[1]
            pset(img, x, y, col)


def make_plant_pot_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx = 16.0
    draw_contact_shadow(img, 16.5, 29.1, 8.2, 1.7)

    # Bottom pot (#1) tapered body + projecting Rim 3
    draw_terracotta_frustum(
        img, cx, y_top=18.0, y_bot=27.5, rx_top=8.8, rx_bot=6.8, ry_bot=1.9,
        shadow_rim=(20.3, 10.0, 2.8)
    )
    draw_pot_collar(img, cx, cy1=17.5, cy2=20.3, rx=10.0, ry=2.8, open_mouth=False)

    # Middle pot (#2) recessed wall nested inside Rim 3 + projecting Rim 2
    draw_terracotta_frustum(
        img, cx, y_top=13.5, y_bot=17.4, rx_top=9.2, rx_bot=8.1, ry_bot=2.1,
        shadow_rim=(15.0, 11.0, 3.1)
    )
    draw_pot_collar(img, cx, cy1=12.2, cy2=15.0, rx=11.0, ry=3.1, open_mouth=False)

    # Top pot (#3) recessed wall nested inside Rim 2 + projecting Rim 1 with open dark mouth
    draw_terracotta_frustum(
        img, cx, y_top=8.5, y_bot=12.1, rx_top=10.2, rx_bot=9.0, ry_bot=2.3,
        shadow_rim=(9.2, 12.0, 4.1)
    )
    draw_pot_collar(img, cx, cy1=6.3, cy2=9.2, rx=12.0, ry=4.1, open_mouth=True)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-garden-strawberry-jar
# ---------------------------------------------------------------------------
def draw_leaf_cluster(img, leaves):
    fol = PAL["foliage"]
    for cx, cy, rx, ry, ang_deg, bright in leaves:
        ang = math.radians(ang_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = {}
        for y in range(max(0, int(cy - 6)), min(32, int(cy + 7))):
            fy = y + 0.5
            for x in range(max(0, int(cx - 6)), min(32, int(cx + 7))):
                fx = x + 0.5
                dx, dy = fx - cx, fy - cy
                lx = dx * ca + dy * sa
                ly = -dx * sa + dy * ca
                d = (lx / rx) ** 2 + (ly / ry) ** 2
                if d <= 1.0:
                    pts[(x, y)] = (lx, ly)
        for (x, y), (lx, ly) in pts.items():
            out_r = (x + 1, y) not in pts or (x, y + 1) not in pts
            out_l = (x - 1, y) not in pts or (x, y - 1) not in pts
            if out_r and not out_l:
                col = fol[0]
            elif out_l:
                col = fol[1]
            else:
                if ly < 0:
                    col = fol[6] if (bright and lx < 0) else (fol[5] if bright else fol[4])
                else:
                    col = fol[4] if bright else fol[3]
            pset(img, x, y, col)


def draw_strawberry(img, bx, by):
    R0, R1, R2, R3, R4, R5 = PAL["red"]
    SD = PAL["yellow"][4]
    F0 = PAL["foliage"][0]
    F2 = PAL["foliage"][2]
    F4 = PAL["foliage"][4]
    F5 = PAL["foliage"][5]

    berry = [
        [None, F2,   F5,   F4,   None],
        [F2,   F5,   R4,   F4,   F0  ],
        [R0,   R5,   R3,   SD,   R0  ],
        [R0,   R4,   R3,   R2,   R0  ],
        [R0,   SD,   R2,   R1,   R0  ],
        [None, R0,   R2,   R0,   None],
        [None, None, R0,   None, None],
    ]
    for dy, row in enumerate(berry):
        for dx, col in enumerate(row):
            if col is not None:
                pset(img, bx + dx, by + dy, col)


def draw_side_pocket(img, side):
    crm = PAL["cream"]
    soil = PAL["soil"]
    is_left = (side == "left")
    cx0 = 5.3 if is_left else 26.7
    cy0 = 16.8
    rx0 = 4.2
    ry0 = 1.8
    y_end = 24.2

    pocket = set()
    in_rim = set()

    for y in range(13, 26):
        fy = y + 0.5
        for x in range(0, 32):
            fx = x + 0.5
            d_top = ((fx - cx0) / rx0) ** 2 + ((fy - cy0) / ry0) ** 2
            if d_top <= 1.0:
                pocket.add((x, y))
                in_rim.add((x, y))
            elif cy0 < fy <= y_end:
                t = (fy - cy0) / (y_end - cy0)
                shift = 2.5 * (t ** 1.1)
                cxt = (cx0 + shift) if is_left else (cx0 - shift)
                rxt = rx0 * (1.0 - 0.58 * t)
                if abs(fx - cxt) <= rxt:
                    pocket.add((x, y))

    for (x, y) in pocket:
        fx = x + 0.5
        fy = y + 0.5
        outer_x = (x - 1, y) not in pocket if is_left else (x + 1, y) not in pocket
        inner_x = (x + 1, y) not in pocket if is_left else (x - 1, y) not in pocket
        top_out = (x, y - 1) not in pocket
        bot_out = (x, y + 1) not in pocket

        if outer_x or bot_out or (top_out and fy < cy0):
            col = crm[0]
        elif inner_x and fy > cy0 + 0.8:
            col = crm[1]
        elif (x, y) in in_rim:
            col = crm[5] if (is_left or fx < cx0) else crm[4]
        else:
            if is_left:
                u = (fx - 1.2) / 7.5
                if (x, y - 1) in in_rim:
                    col = crm[6] if u < 0.55 else crm[5]
                elif u < 0.45:
                    col = crm[5]
                elif u < 0.78:
                    col = crm[4]
                else:
                    col = crm[3]
            else:
                u = (fx - 22.8) / 7.5
                if (x, y - 1) in in_rim:
                    col = crm[5] if u < 0.50 else crm[4]
                elif u < 0.38:
                    col = crm[4]
                elif u < 0.68:
                    col = crm[3]
                elif u < 0.86:
                    col = crm[2]
                else:
                    col = crm[1]
        pset(img, x, y, col)

    # Dark soil inside pocket cup mouth
    for y in range(14, 19):
        fy = y + 0.5
        for x in range(1, 31):
            fx = x + 0.5
            if ((fx - cx0) / 2.8) ** 2 + ((fy - (cy0 - 0.25)) / 1.0) ** 2 <= 1.0:
                pset(img, x, y, soil[0] if fx < cx0 else soil[1])


def make_strawberry_jar():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx = 16.0
    crm = PAL["cream"]
    soil = PAL["soil"]

    draw_contact_shadow(img, 16.5, 29.1, 8.6, 1.8)

    # Squat cream clay main body
    def jar_rx(fy):
        if fy < 11.0:
            return 6.5
        if fy < 15.5:
            t = (fy - 11.0) / 4.5
            return 6.5 + 3.1 * math.sin(t * math.pi * 0.5)
        if fy <= 20.0:
            return 9.6
        t = (fy - 20.0) / 7.5
        return 9.6 - 3.2 * (t ** 1.35)

    body = set()
    for y in range(10, 30):
        fy = y + 0.5
        for x in range(4, 28):
            fx = x + 0.5
            if 10.5 <= fy <= 27.5:
                if abs(fx - cx) <= jar_rx(fy):
                    body.add((x, y))
            elif fy > 27.5:
                if ((fx - cx) / 6.4) ** 2 + ((fy - 27.5) / 1.8) ** 2 <= 1.0:
                    body.add((x, y))

    for (x, y) in body:
        fx = x + 0.5
        fy = y + 0.5
        is_border = (
            (x - 1, y) not in body
            or (x + 1, y) not in body
            or (x, y + 1) not in body
        )
        if is_border:
            pset(img, x, y, crm[0])
            continue

        rx_cur = jar_rx(min(27.5, max(10.5, fy)))
        nx = (fx - cx) / max(1.0, rx_cur)
        ny = (fy - 18.2) / 9.5
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, 0.75 * nx * nx + 0.65 * ny * ny)))
        dot = -0.55 * nx - 0.48 * ny + 0.68 * nz

        if fy < 12.3:
            col = crm[2] if nx < 0 else crm[1]
        elif dot > 0.89:
            col = crm[6]
        elif dot > 0.72:
            col = crm[5]
        elif dot > 0.46:
            col = crm[4]
        elif dot > 0.18:
            col = crm[3]
        elif dot > -0.08:
            col = crm[2]
        else:
            col = crm[1]

        # Subtle wheel-thrown shoulder rib line
        rib_y = 13.8 + 1.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
        if abs(fy - rib_y) < 0.42 and col not in (crm[0], crm[1]):
            col = crm[3] if nx >= 0 else crm[5]

        pset(img, x, y, col)

    # Rolled open neck collar
    collar = set()
    in_neck_top = set()
    cy1, cy2, rx_n, ry_n = 7.6, 9.5, 7.6, 2.5
    for y in range(4, 14):
        fy = y + 0.5
        for x in range(7, 25):
            fx = x + 0.5
            td = ((fx - cx) / rx_n) ** 2 + ((fy - cy1) / ry_n) ** 2
            bd = ((fx - cx) / rx_n) ** 2 + ((fy - cy2) / ry_n) ** 2
            md = (cy1 <= fy <= cy2) and (abs(fx - cx) <= rx_n)
            if td <= 1.0:
                in_neck_top.add((x, y))
                collar.add((x, y))
            elif bd <= 1.0 or md:
                collar.add((x, y))

    for (x, y) in collar:
        fx = x + 0.5
        u = (fx - (cx - rx_n)) / (2.0 * rx_n)
        out = (
            (x - 1, y) not in collar
            or (x + 1, y) not in collar
            or (x, y - 1) not in collar
            or (x, y + 1) not in collar
        )
        if out:
            col = crm[0]
        elif (x, y) in in_neck_top or (x, y - 1) in in_neck_top:
            if u < 0.46:
                col = crm[6]
            elif u < 0.72:
                col = crm[5]
            else:
                col = crm[4]
        else:
            col = crm[5] if u < 0.42 else (crm[4] if u < 0.72 else crm[2])
        pset(img, x, y, col)

    # Dark open mouth inside neck
    for y in range(5, 11):
        fy = y + 0.5
        for x in range(9, 23):
            fx = x + 0.5
            if ((fx - cx) / 5.7) ** 2 + ((fy - 7.5) / 1.7) ** 2 <= 1.0:
                col = soil[0] if fx < 16.5 else (soil[2] if fx > 19.0 else soil[1])
                pset(img, x, y, col)

    # Projecting cup-shaped side pockets
    draw_side_pocket(img, "left")
    draw_side_pocket(img, "right")

    # Small foliage tucks inside each side pocket
    draw_leaf_cluster(img, [
        (6.4, 14.8, 2.5, 1.4, -20, True),
        (25.6, 14.8, 2.5, 1.4, 20, False),
    ])

    # Ripe red strawberries perched at each pocket's lip
    draw_strawberry(img, 2, 14)
    draw_strawberry(img, 25, 14)

    # Lush strawberry leaves spilling out of the open neck (leaving rim & dark mouth glimpsed)
    draw_leaf_cluster(img, [
        (11.5, 4.8, 3.6, 1.9, -28, True),
        (18.5, 4.8, 3.6, 1.9, 25, False),
        (15.2, 4.0, 3.1, 1.8, -5, True),
        (9.0, 7.6, 3.0, 1.6, -38, True),
        (22.5, 7.5, 2.9, 1.6, 36, False),
        (15.2, 9.8, 2.6, 2.9, 82, True),
    ])
    # Cast shadow under the front-spilling leaf tongue onto cream collar/shoulder
    pset(img, 15, 13, crm[1])
    pset(img, 16, 13, crm[1])

    return img


def main():
    random.seed(12345)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-irises": make_irises(),
        "fa-garden-plant-pot-stack": make_plant_pot_stack(),
        "fa-garden-strawberry-jar": make_strawberry_jar(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()