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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
CLEAR = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def dist_to_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> tuple[float, float, float]:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        return math.hypot(wx, wy), 0.0, 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    dx, dy = px - proj_x, py - proj_y
    d = math.hypot(dx, dy)
    # Normal pointing toward top-left vs bottom-right
    length = math.sqrt(l2)
    nx, ny = -vy / length, vx / length
    if nx + ny > 0:
        nx, ny = -nx, -ny
    # Negative perp means closer to top-left light source
    perp = -(dx * nx + dy * ny)
    return d, t, perp


def is_mask_border(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_ale_pump_stump() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), CLEAR)
    rng = random.Random(101)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft two-tone opaque contact shadow beneath spreading roots
    for y in range(43, 47):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.5
            dy = (y - 44.5) / 2.2
            if dx * dx + dy * dy <= 1.0:
                col = ink[0] if dx * dx + dy * dy <= 0.68 else asphalt[0]
                put(img, x, y, col)

    # 2. Main oak stump cylinder & flaring roots (y=20..45)
    stump_mask: set[tuple[int, int]] = set()
    cx = 15.5
    for y in range(20, 46):
        if y <= 37:
            t = (y - 20) / 17.0
            hw = 10.5 + 0.7 * t + 0.3 * math.sin(y * 0.7)
            left = int(round(cx - hw))
            right = int(round(cx + hw - 0.1))
            for x in range(left, right + 1):
                stump_mask.add((x, y))
        else:
            # Spreading gnarled roots at bottom
            ft = (y - 37) / 8.0
            hw = 11.2 + 2.6 * ft
            left = max(2, int(round(cx - hw)))
            right = min(29, int(round(cx + hw)))
            for x in range(left, right + 1):
                # Root toe bottom contour scallops
                u = x - cx
                root_wave = 44.3 + 1.1 * math.cos(u * 0.62)
                if abs(u) > 10.5:
                    root_wave -= (abs(u) - 10.5) * 0.65
                if y <= int(round(root_wave)):
                    stump_mask.add((x, y))

    # Top ellipse mask for 3/4 cross-section plane (centered at y=20.2)
    top_cy = 20.2
    outer_rx, outer_ry = 10.6, 4.8
    top_mask: set[tuple[int, int]] = set()
    for y in range(15, 26):
        for x in range(4, 28):
            ang = math.atan2((y - top_cy) / outer_ry, (x - cx) / outer_rx)
            bump = 1.0 + 0.03 * math.cos(ang * 5.0 + 0.6)
            d = math.hypot((x - cx) / outer_rx, (y - top_cy) / outer_ry)
            if d <= bump:
                top_mask.add((x, y))
                stump_mask.add((x, y))

    # Vertical bark fissures for realistic oak texture
    fissure_xs = [7.8, 10.6, 14.0, 18.2, 21.6, 24.2]
    for x, y in sorted(stump_mask):
        if (x, y) in top_mask:
            continue
        if is_mask_border(stump_mask, x, y):
            put(img, x, y, wood[0])
            continue
        u = (x - cx) / 11.5
        # Cylinder lighting from top-left
        if u < -0.68:
            idx = 3
        elif u < -0.22:
            idx = 5 if (y < 36 and u > -0.52) else 4
        elif u < 0.22:
            idx = 4
        elif u < 0.58:
            idx = 2
        else:
            idx = 1

        # Bark furrow modulation
        for i, fx in enumerate(fissure_xs):
            wobble = fx + 0.65 * math.sin(y * 0.32 + i * 1.7)
            if abs(x - wobble) < 0.52:
                idx = max(1, idx - 2)
                break
            elif 0.52 <= (x - wobble) < 1.25 and u < 0.35:
                idx = min(6, idx + 1)
                break

        if y >= 41 and rng.random() < 0.18:
            idx = max(1, idx - 1)
        put(img, x, y, wood[idx])

    # 3. Render 3/4 Top Plane of Hollow Oak Stump (bark rim, cut sapwood ring, deep hollow)
    sap_rx, sap_ry = 8.9, 3.65
    hol_rx, hol_ry = 6.2, 2.45
    for x, y in sorted(top_mask):
        d_out = math.hypot((x - cx) / outer_rx, (y - top_cy) / outer_ry)
        d_sap = math.hypot((x - cx) / sap_rx, (y - top_cy) / sap_ry)
        d_hol = math.hypot((x - cx) / hol_rx, (y - top_cy) / hol_ry)

        if y <= 20 and is_mask_border(stump_mask, x, y):
            put(img, x, y, wood[0])
        elif d_hol <= 1.0:
            # Deep hollow interior of stump
            if d_hol > 0.80 and y <= 20:
                put(img, x, y, wood[0])
            elif d_hol > 0.84 and y > 20:
                put(img, x, y, cedar[2])
            else:
                # Inner hollow wall lit subtly on back-right, deep dark on left
                if x < 14:
                    put(img, x, y, darkwood[0])
                elif x < 18:
                    put(img, x, y, darkwood[1] if (x + y) % 3 != 0 else darkwood[0])
                else:
                    put(img, x, y, darkwood[2] if x % 2 == 0 else wood[1])
        elif d_sap <= 1.0:
            # Freshly cut sapwood / heartwood ring
            ring_band = 0.68 <= d_sap <= 0.78
            if x < 14 and y <= 21:
                col = cedar[5] if ring_band else cedar[6]
            elif x < 19:
                col = cedar[4] if ring_band else cedar[5]
            else:
                col = cedar[3] if ring_band else cedar[4]
            put(img, x, y, col)
        else:
            # Rough outer bark crown
            if d_out > 0.92 and y > 21:
                put(img, x, y, wood[1] if x > 18 else wood[2])
            else:
                if x < 13:
                    put(img, x, y, wood[5] if y <= 20 else wood[4])
                elif x < 19:
                    put(img, x, y, wood[4] if y <= 20 else wood[3])
                else:
                    put(img, x, y, wood[2])

    # 4. Deep Mug-Shaped Notch carved into the front of the stump (below spout at x~14.5)
    # Main stout tankard cavity x=11..18, y=30..41 + right-side mug handle ear x=19..21, y=33..38
    notch_open: set[tuple[int, int]] = set()
    for y in range(30, 42):
        for x in range(11, 19):
            if y == 30 and x in (11, 18):
                continue
            notch_open.add((x, y))
    # Mug handle ear cutout on right side of tankard notch
    for y in range(33, 39):
        for x in range(19, 22):
            if x == 21 and y in (33, 38):
                continue
            notch_open.add((x, y))

    # Crisp cut-wood rim framing the mug-shaped notch
    for y in range(29, 43):
        for x in range(10, 23):
            if (x, y) not in notch_open and (x, y) in stump_mask:
                touches = any((x + dx, y + dy) in notch_open for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if touches:
                    if y <= 30 or x <= 10:
                        put(img, x, y, wood[0])
                    elif y >= 42:
                        put(img, x, y, cedar[2] if x < 17 else wood[1])
                    else:
                        put(img, x, y, wood[0] if x > 20 else cedar[3])

    # Shade deep interior + 3/4 horizontal bottom shelf of the mug notch
    for x, y in sorted(notch_open):
        if x >= 19:
            # Mug handle side recess showing 3D cut-oak wall thickness catching top-left light
            if x == 19 and y in (35, 36):
                put(img, x, y, cedar[2])
            elif y == 33:
                put(img, x, y, darkwood[1])
            elif y == 38:
                put(img, x, y, cedar[4])
            else:
                put(img, x, y, cedar[3] if x == 20 else darkwood[2])
        elif y >= 39:
            # Horizontal 3/4 floor shelf inside the notch where a mug rests
            if x == 11:
                put(img, x, y, darkwood[1])
            elif y == 39:
                put(img, x, y, cedar[3] if x < 14 else cedar[4])
            elif y == 40:
                put(img, x, y, cedar[4] if x < 14 else cedar[5])
            else:
                put(img, x, y, cedar[3] if x > 16 else cedar[4])
        else:
            # Deep vertical interior cavity of the tankard notch
            if y == 30 or (y == 31 and x in (11, 18)):
                put(img, x, y, darkwood[0])
            elif x <= 12:
                put(img, x, y, darkwood[0])
            elif x <= 14:
                put(img, x, y, darkwood[1])
            elif x <= 16:
                put(img, x, y, darkwood[2] if y > 33 else darkwood[1])
            else:
                # Right inner thickness wall catching top-left light
                put(img, x, y, cedar[3] if x == 18 else wood[2])

    # 5. Brass Pump Cylinder & Pivot Bracket mounted inside the hollow top (x=15..19, y=17..21)
    for y in range(18, 22):
        for x in range(15, 20):
            if y == 18 and x in (15, 19):
                put(img, x, y, yellow[0])
            elif x == 15 or x == 19 or y == 21:
                put(img, x, y, yellow[0])
            elif y == 18:
                put(img, x, y, yellow[5] if x == 16 else yellow[4])
            else:
                put(img, x, y, yellow[3] if x <= 17 else yellow[2])

    # Cast shadow of spout on front cut-wood & bark
    for sy in range(23, 29):
        put(img, 17, sy, wood[1] if sy >= 25 else cedar[2])

    # 6. Curved Brass Gooseneck Spout arching forward over the rim above the mug notch
    spout_pts = [
        (16.5, 20.0),
        (15.2, 19.3),
        (14.5, 21.8),
        (14.5, 25.5),
        (14.5, 28.2),
    ]
    spout_mask: set[tuple[int, int]] = set()
    spout_info: dict[tuple[int, int], tuple[float, int]] = {}
    for y in range(17, 30):
        for x in range(12, 19):
            best_d = 99.0
            best_perp = 0.0
            best_seg = 0
            for si in range(len(spout_pts) - 1):
                ax, ay = spout_pts[si]
                bx, by = spout_pts[si + 1]
                d, t, perp = dist_to_seg(x, y, ax, ay, bx, by)
                rad = 1.48 if not (si == 3 and t > 0.65) else 1.85
                if d <= rad and d < best_d:
                    best_d = d
                    best_perp = perp / rad
                    best_seg = si
            if best_d < 90.0:
                spout_mask.add((x, y))
                spout_info[(x, y)] = (best_perp, best_seg)

    for x, y in sorted(spout_mask):
        if is_mask_border(spout_mask, x, y):
            put(img, x, y, yellow[0])
        else:
            perp, _ = spout_info[(x, y)]
            if perp < -0.22:
                put(img, x, y, yellow[5])
            elif perp < 0.20:
                put(img, x, y, yellow[4])
            elif perp < 0.55:
                put(img, x, y, yellow[3])
            else:
                put(img, x, y, yellow[2])
    # Flared brass tap lip & dark nozzle opening centered at x=14..15, y=28..29
    put(img, 13, 28, yellow[0])
    put(img, 14, 28, yellow[4])
    put(img, 15, 28, yellow[3])
    put(img, 16, 28, yellow[0])
    put(img, 14, 29, yellow[0])
    put(img, 15, 29, yellow[0])

    # 7. Tall Ivory Pump Handle leaning forward-left over the hollow oak stump
    # Lower brass shank & ferrule from pivot (18.2, 18.2) to ferrule top (16.0, 13.5)
    shank_mask: set[tuple[int, int]] = set()
    shank_meta: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(12, 20):
        for x in range(13, 21):
            d, t, perp = dist_to_seg(x, y, 18.2, 18.2, 16.0, 13.5)
            rad = 1.45 if t < 0.72 else 2.05
            if d <= rad:
                shank_mask.add((x, y))
                shank_meta[(x, y)] = (t, perp / rad)

    for x, y in sorted(shank_mask):
        if is_mask_border(shank_mask, x, y):
            put(img, x, y, yellow[0])
        else:
            t, pn = shank_meta[(x, y)]
            if pn < -0.2:
                put(img, x, y, yellow[5] if t >= 0.72 else yellow[4])
            elif pn < 0.3:
                put(img, x, y, yellow[3])
            else:
                put(img, x, y, yellow[1])
    # Steel pivot pin on bracket
    put(img, 18, 18, steel[5])
    put(img, 19, 18, steel[1])

    # Turned ivory grip + ball finial from (15.8, 13.1) leaning up-left to (10.8, 3.2)
    ivory_mask: set[tuple[int, int]] = set()
    ivory_meta: dict[tuple[int, int], tuple[float, float, float]] = {}
    ax, ay = 15.8, 13.1
    bx, by = 10.8, 3.2
    for y in range(1, 15):
        for x in range(7, 19):
            d, t, perp = dist_to_seg(x, y, ax, ay, bx, by)
            if t < 0.74:
                u = t / 0.74
                rad = 2.05 + 0.80 * math.sin(math.pi * u)
            elif t < 0.86:
                rad = 1.85
            else:
                rad = 2.40
            df = math.hypot(x - bx, y - by)
            if df <= 2.45:
                ivory_mask.add((x, y))
                ivory_meta[(x, y)] = (1.0, (x - bx + y - by) / 3.4, df)
            elif d <= rad:
                ivory_mask.add((x, y))
                ivory_meta[(x, y)] = (t, perp / rad, d)

    for x, y in sorted(ivory_mask):
        t, pn, _ = ivory_meta[(x, y)]
        if is_mask_border(ivory_mask, x, y):
            # Seam where ivory meets brass ferrule uses brass dark / ivory dark cleanly
            if t < 0.08 and (x, y + 1) in shank_mask:
                put(img, x, y, yellow[0])
            else:
                put(img, x, y, cream[0])
        else:
            is_neck = 0.74 <= t < 0.86
            if is_neck:
                col = cream[4] if pn < 0.0 else cream[2]
            else:
                if pn < -0.42:
                    col = white[6] if (t > 0.92 or 0.35 <= t <= 0.55) else cream[6]
                elif pn < -0.05:
                    col = cream[6]
                elif pn < 0.28:
                    col = cream[5]
                elif pn < 0.58:
                    col = cream[4]
                else:
                    col = cream[2]
            put(img, x, y, col)

    # Extra crisp 3/4 top glint on the ivory finial ball
    put(img, 10, 2, white[6])
    put(img, 10, 3, cream[6])

    return img


def draw_pasties_in_skillet() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), CLEAR)
    rng = random.Random(202)

    kuro = PAL["kuro"]
    cedar = PAL["cedar"]
    soil = PAL["soil"]
    straw = PAL["straw"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft two-tone contact shadow under cork pad (y=14..15)
    for x in range(4, 24):
        col = ink[0] if 6 <= x <= 21 else asphalt[0]
        put(img, x, 15, col)
    put(img, 3, 14, asphalt[0])
    put(img, 24, 14, asphalt[0])

    # 2. Round speckled cork trivet pad beneath the skillet (x=2..25, y=8..14)
    cork_cx, cork_cy = 13.5, 10.4
    cork_rx, cork_ry = 11.8, 3.8
    cork_mask: set[tuple[int, int]] = set()
    for y in range(7, 15):
        for x in range(2, 26):
            d_top = math.hypot((x - cork_cx) / cork_rx, (y - cork_cy) / cork_ry)
            d_bot = math.hypot((x - cork_cx) / cork_rx, (y - (cork_cy + 1.0)) / cork_ry)
            if d_top <= 1.0 or (y >= 10 and d_bot <= 1.0):
                cork_mask.add((x, y))

    for x, y in sorted(cork_mask):
        if is_mask_border(cork_mask, x, y):
            put(img, x, y, soil[0])
        else:
            u = (x - cork_cx) / cork_rx
            is_front_edge = y >= 13
            if is_front_edge:
                base = cedar[3] if u < 0.1 else soil[3]
            else:
                base = cedar[5] if u < -0.35 else (cedar[4] if u < 0.35 else cedar[3])
            # Cork speckle pores
            r = rng.random()
            if r < 0.22:
                base = soil[2]
            elif r < 0.36 and not is_front_edge:
                base = straw[4]
            put(img, x, y, base)

    # 3. Wide black cast-iron skillet back bowl & right handle
    pan_cx, pan_cy = 13.5, 7.5
    pan_rx, pan_ry = 10.6, 4.1
    pan_mask: set[tuple[int, int]] = set()
    for y in range(3, 14):
        for x in range(3, 25):
            d_rim = math.hypot((x - pan_cx) / pan_rx, (y - pan_cy) / pan_ry)
            d_base = math.hypot((x - pan_cx) / (pan_rx - 0.8), (y - (pan_cy + 1.3)) / (pan_ry - 0.2))
            if d_rim <= 1.0 or (y >= 8 and d_base <= 1.0):
                pan_mask.add((x, y))

    for x, y in sorted(pan_mask):
        if is_mask_border(pan_mask, x, y):
            put(img, x, y, kuro[0])
        else:
            d_in = math.hypot((x - pan_cx) / (pan_rx - 1.3), (y - (pan_cy + 0.3)) / (pan_ry - 1.0))
            if d_in <= 1.0:
                # Dark cast-iron interior floor/wall
                if x < 9 or y < 6:
                    put(img, x, y, kuro[0] if x < 7 else kuro[1])
                elif x > 19:
                    put(img, x, y, kuro[2])
                else:
                    put(img, x, y, kuro[1])
            else:
                # Upper rim & side wall
                put(img, x, y, kuro[3] if x < 14 and y <= 7 else kuro[2])

    # Skillet cast-iron handle extending to the right (x=23..30, y=5..8)
    handle_mask: set[tuple[int, int]] = set()
    for y in range(4, 10):
        for x in range(23, 31):
            d, t, _ = dist_to_seg(x, y, 23.5, 7.2, 29.6, 6.0)
            rad = 1.45 if t < 0.7 else 1.75
            if d <= rad:
                handle_mask.add((x, y))

    for x, y in sorted(handle_mask):
        if (x, y) == (29, 6):
            # Hanging eyelet indentation
            put(img, x, y, kuro[0])
        elif is_mask_border(handle_mask, x, y) and x > 23:
            put(img, x, y, kuro[0])
        else:
            _, _, perp = dist_to_seg(x, y, 23.5, 7.2, 29.6, 6.0)
            if perp < -0.25:
                put(img, x, y, kuro[4])
            elif perp < 0.35:
                put(img, x, y, kuro[3])
            else:
                put(img, x, y, kuro[1])

    # 4. Three overlapping golden half-moon pasties with thick crimped edges
    # Drawn back-to-front (left -> center -> right) so each overlaps cleanly
    pasty_specs = [
        (8.4, 7.9, 4.3, 5.8, -0.24),
        (13.7, 7.6, 4.7, 6.4, -0.10),
        (19.0, 7.9, 4.3, 5.8, 0.08),
    ]

    for pi, (pcx, pcy, prx, pry, tilt) in enumerate(pasty_specs):
        ca, sa = math.cos(tilt), math.sin(tilt)
        pmask: set[tuple[int, int]] = set()
        pcoords: dict[tuple[int, int], tuple[float, float, float, float]] = {}

        for y in range(0, 12):
            for x in range(3, 25):
                dx = x - pcx
                dy = y - pcy
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                un = u / prx
                vn = v / pry
                r = math.hypot(un, vn)
                ang = math.atan2(vn, un)
                # Bumpy rope-crimp scallop along the semicircular half-moon crest (vn < 0.1)
                scallop = 0.07 * math.cos(ang * 7.0 + pi * 1.1) if vn < 0.05 else 0.0
                chord_limit = 0.30 + 0.12 * max(0.0, 1.0 - un * un)
                if r <= 1.0 + scallop and vn <= chord_limit and y <= 10:
                    pmask.add((x, y))
                    pcoords[(x, y)] = (un, vn, r, ang)

        for x, y in sorted(pmask):
            un, vn, r, ang = pcoords[(x, y)]
            if is_mask_border(pmask, x, y):
                put(img, x, y, orange[0])
                continue

            # Thick crimped half-moon arch rising above the pan rim
            is_crimp = (vn < 0.12 and r >= 0.54) or (vn < -0.35)
            is_crease = (vn < 0.16 and 0.43 <= r < 0.54)

            if is_crimp:
                crimp_idx = int(math.floor((ang + math.pi) * 3.8 + pi))
                if crimp_idx % 2 == 0:
                    # Raised golden-cream crimp twist
                    col = yellow[5] if un < 0.25 else yellow[4]
                else:
                    # Toasted amber crimp pinch
                    col = orange[3] if un < 0.15 else orange[2]
                put(img, x, y, col)
            elif is_crease:
                put(img, x, y, orange[2])
            else:
                # Plump glazed golden pastry belly
                light = -0.55 * un - 0.65 * vn
                if light > 0.14:
                    col = yellow[4]
                elif light > -0.05:
                    col = orange[4]
                elif light > -0.22:
                    col = orange[3]
                else:
                    col = orange[2]
                put(img, x, y, col)

        # Signature dark baked steam-vent slit on each pasty dome
        vx = int(round(pcx - 0.3))
        vy = int(round(pcy - 0.6))
        if (vx, vy) in pmask and not is_mask_border(pmask, vx, vy):
            put(img, vx, vy, orange[1])

    # 5. Re-draw the skillet's near front rim & front wall in front of pasty bottoms
    # (y=10..12), while the thick crimped pasty crests soar from y=1..9 above the near rim!
    for x in range(4, 24):
        u = (x - pan_cx) / pan_rx
        if abs(u) >= 0.96:
            continue
        rim_y = int(round(pan_cy + pan_ry * math.sqrt(max(0.0, 1.0 - u * u)) - 0.4))
        rim_y = max(9, min(11, rim_y))
        # Metallic top highlight of near rim
        if u < -0.2:
            rim_col = kuro[5]
        elif u < 0.35:
            rim_col = kuro[4]
        else:
            rim_col = kuro[3]
        put(img, x, rim_y, rim_col)
        # Cast-iron front wall & bottom outline above the cork pad
        if rim_y + 1 <= 12:
            put(img, x, rim_y + 1, kuro[1] if u > -0.3 else kuro[2])
        if rim_y + 2 <= 12:
            put(img, x, rim_y + 2, kuro[0])
        else:
            put(img, x, min(12, rim_y + 1), kuro[0])

    # Ensure clean cast-iron outline on far-left and far-right front curves
    put(img, 4, 9, kuro[3])
    put(img, 4, 10, kuro[0])
    put(img, 23, 9, kuro[2])
    put(img, 23, 10, kuro[0])

    return img


def draw_bagel_back_settle() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), CLEAR)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under settle legs and low apron
    for x in range(3, 45):
        if 3 <= x <= 8 or 39 <= x <= 44:
            put(img, x, 29, ink[0])
            put(img, x, 30, ink[0] if (4 <= x <= 7 or 40 <= x <= 43) else asphalt[0])
        else:
            put(img, x, 29, asphalt[0])

    # 2. Recessed back legs peeking in 3/4 view + under-seat carved oak apron (y=24..28)
    for lx in (7, 8, 9):
        for ly in range(26, 29):
            col = wood[0] if (lx in (7, 9) or ly == 28) else darkwood[2]
            put(img, lx, ly, col)
    for rx in (38, 39, 40):
        for ry in range(26, 29):
            col = wood[0] if (rx in (38, 40) or ry == 28) else darkwood[1]
            put(img, rx, ry, col)

    # Under-seat oak apron with subtle cottage double-arch bottom profile
    apron_mask: set[tuple[int, int]] = set()
    for x in range(6, 42):
        bot_y = 26 if (11 <= x <= 20 or 27 <= x <= 36) else 27
        for y in range(24, bot_y + 1):
            apron_mask.add((x, y))

    for x, y in sorted(apron_mask):
        if y == 27 or (y == 26 and (11 <= x <= 20 or 27 <= x <= 36)):
            put(img, x, y, wood[0])
        elif x in (6, 41):
            put(img, x, y, wood[0])
        elif y == 24:
            put(img, x, y, darkwood[1])
        else:
            put(img, x, y, wood[3] if x < 24 else wood[2])

    # 3. Backrest: Two oversized 3D wooden bread rings (bagels) leaving two clear openings
    # Extruded in 3/4 top-down: back face at cy_back=8.2, front face at cy_front=10.2
    ring_centers = [14.5, 32.5]
    cy_front, cy_back = 10.2, 8.2
    rx_out, ry_out = 9.7, 7.0
    rx_in, ry_in = 4.6, 3.8

    ring_mask: set[tuple[int, int]] = set()
    ring_region: dict[tuple[int, int], tuple[str, int, float, float]] = {}

    for y in range(1, 18):
        for x in range(4, 44):
            # Evaluate against both oversized bread rings
            in_solid = False
            chosen = ("front", 0, 0.0, 0.0)
            for ri, rcx in enumerate(ring_centers):
                df_out = math.hypot((x - rcx) / rx_out, (y - cy_front) / ry_out)
                db_out = math.hypot((x - rcx) / rx_out, (y - cy_back) / ry_out)
                # Connect vertical extrusion between back and front ellipses
                in_mid_out = (cy_back <= y <= cy_front) and (abs(x - rcx) <= rx_out)
                in_outer = (df_out <= 1.0) or (db_out <= 1.0) or in_mid_out

                df_in = math.hypot((x - rcx) / rx_in, (y - cy_front) / ry_in)
                db_in = math.hypot((x - rcx) / rx_in, (y - cy_back) / ry_in)
                # Clear through-opening exists only where ray passes through BOTH front & back holes!
                is_clear_hole = (df_in < 1.0) and (db_in < 1.0)

                if in_outer and not is_clear_hole:
                    in_solid = True
                    if df_in < 1.0 and db_in >= 1.0 and y >= cy_back:
                        # Upward-facing inner bottom wall of the bagel hole!
                        chosen = ("inner_wall", ri, (x - rcx) / rx_in, (y - cy_front) / ry_in)
                    elif df_out > 1.0 and y < cy_front:
                        # Upward-facing 3/4 top thickness bevel of the bread ring!
                        chosen = ("top_bevel", ri, (x - rcx) / rx_out, (y - cy_back) / ry_out)
                    else:
                        # Sculpted plump bagel front torus face
                        chosen = ("front", ri, (x - rcx) / rx_out, (y - cy_front) / ry_out)
                    if df_out <= 1.0:
                        break

            # Joinery splat block at bottom-center (x=21..26, y=13..17) and outer stiles (x=5..7, 40..42)
            # so there are strictly TWO clean bagel-hole clear openings above the seat
            if not in_solid and 13 <= y <= 17:
                if 21 <= x <= 26 or 5 <= x <= 7 or 40 <= x <= 42:
                    in_solid = True
                    chosen = ("splat", 0, (x - 23.5) / 20.0, 0.0)

            if in_solid:
                ring_mask.add((x, y))
                ring_region[(x, y)] = chosen

    # Baker's carved bread-score slashes on the upper curves of both wooden bread rings
    score_grooves: set[tuple[int, int]] = set()
    score_lips: set[tuple[int, int]] = set()
    for rcx in ring_centers:
        cx_i = int(round(rcx))
        for ox, oy in ((-5, -4), (-2, -5), (3, -5)):
            gx, gy = cx_i + ox, 10 + oy
            score_grooves.add((gx, gy))
            score_grooves.add((gx + 1, gy - 1))
            score_lips.add((gx + 1, gy))

    for x, y in sorted(ring_mask):
        if is_mask_border(ring_mask, x, y):
            put(img, x, y, wood[0])
            continue

        kind, ri, un, vn = ring_region[(x, y)]
        # Central vertical join seam where the two bread rings meet
        if x in (23, 24) and 6 <= y <= 13 and kind == "front":
            put(img, x, y, wood[1] if x == 23 else wood[3])
            continue

        if kind == "top_bevel":
            # Sunlit 3/4 top plane of the thick wooden bread rings
            if un < -0.15:
                col = cedar[6] if ri == 0 else cedar[5]
            elif un < 0.35:
                col = cedar[5]
            else:
                col = wood[6] if ri == 0 else wood[5]
            put(img, x, y, col)
        elif kind == "inner_wall":
            # Upward-facing inner thickness inside each bagel hole
            if un < -0.35:
                col = wood[2]
            elif un < 0.25:
                col = wood[5]
            else:
                col = wood[6] if ri == 0 else wood[5]
            put(img, x, y, col)
        elif kind == "splat":
            put(img, x, y, wood[2] if x >= 23 else wood[3])
        else:
            # Plump torus lighting from top-left
            r_rad = math.hypot(un, vn)
            # Torus tube center sits around r_rad ~ 0.73
            tube_pos = (r_rad - 0.73) / 0.27
            tube_pos = max(-1.0, min(1.0, tube_pos))
            ang = math.atan2(vn, un)
            nx = tube_pos * math.cos(ang)
            ny = tube_pos * math.sin(ang)
            nz = math.sqrt(max(0.0, 1.0 - tube_pos * tube_pos))
            light = -0.52 * nx - 0.62 * ny + 0.58 * nz
            if ri == 1:
                light -= 0.06  # Right ring subtly further from top-left light

            if (x, y) in score_grooves:
                col = wood[2]
            elif (x, y) in score_lips:
                col = cedar[6]
            elif light > 0.76:
                col = cedar[5]
            elif light > 0.56:
                col = wood[6]
            elif light > 0.34:
                col = wood[5]
            elif light > 0.10:
                col = wood[4]
            elif light > -0.15:
                col = wood[2]
            else:
                col = wood[1]
            put(img, x, y, col)

    # 4. Honey-Colored Plank Seat (broad 3/4 top plane y=16..22 + front plank lip y=23..24)
    for y in range(16, 25):
        for x in range(5, 43):
            if x in (5, 42) or y in (16, 24):
                put(img, x, y, floorwood[0])
                continue

            under_hole = (11 <= x <= 18) or (29 <= x <= 36)
            if y == 17:
                # Back edge of seat: soft shadow under rings, warm honey glow below the two openings
                col = floorwood[4] if under_hole else floorwood[2]
            elif y in (18, 19):
                # Back honey plank
                if x < 20:
                    col = orange[4] if (y == 19 and x % 5 != 0) else floorwood[5]
                elif x < 34:
                    col = floorwood[5] if (x + y) % 4 != 0 else floorwood[4]
                else:
                    col = floorwood[4]
            elif y == 20:
                # Crisp horizontal plank seam between the two wide timber planks
                col = floorwood[2] if x < 32 else floorwood[1]
            elif y in (21, 22):
                # Sunlit front honey plank
                if x in (8, 39) and y == 21:
                    col = floorwood[2]  # Wooden dowel pegs
                elif x < 18:
                    col = orange[5] if (y == 22 and x % 4 == 1) else orange[4]
                elif x < 31:
                    col = orange[4] if y == 22 else floorwood[5]
                else:
                    col = yellow[3] if y == 22 else floorwood[4]
            else:
                # y == 23: Front bullnose thickness edge of the honey planks
                col = floorwood[4] if x < 25 else floorwood[3]
            put(img, x, y, col)

    # 5. Sturdy Oak Side Armrests & Front Corner Legs (x=2..6 on left, x=41..45 on right)
    # Left armrest top plane (y=12..15) & front post/leg (y=15..29)
    for y in range(12, 16):
        for x in range(2, 7):
            if y in (12, 15) or x in (2, 6):
                put(img, x, y, wood[0])
            else:
                put(img, x, y, cedar[5] if x <= 4 else wood[6])

    for y in range(15, 30):
        for x in range(3, 7):
            if x in (3, 6) or y in (15, 29):
                put(img, x, y, wood[0])
            elif y in (17, 24) and x == 4:
                put(img, x, y, wood[2])  # Joinery peg accent
            else:
                put(img, x, y, wood[5] if x == 4 else wood[3])

    # Right armrest top plane (y=12..15) & front post/leg (y=15..29)
    for y in range(12, 16):
        for x in range(41, 46):
            if y in (12, 15) or x in (41, 45):
                put(img, x, y, wood[0])
            else:
                put(img, x, y, wood[5] if x <= 43 else wood[4])

    for y in range(15, 30):
        for x in range(41, 45):
            if x in (41, 44) or y in (15, 29):
                put(img, x, y, wood[0])
            elif y in (17, 24) and x == 42:
                put(img, x, y, wood[1])  # Joinery peg accent
            else:
                put(img, x, y, wood[4] if x == 42 else wood[2])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is empty")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to confirm availability per PIL standard setup
    _ = ImageDraw

    sprites = [
        ("fa-ale-pump-stump", (32, 48), draw_ale_pump_stump()),
        ("fa-pasties-in-skillet", (32, 16), draw_pasties_in_skillet()),
        ("fa-bagel-back-settle", (48, 32), draw_bagel_back_settle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()