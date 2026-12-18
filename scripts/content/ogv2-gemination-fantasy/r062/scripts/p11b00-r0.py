import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_accordion_camp_mattress() -> Image.Image:
    """32x16 px russet felt camp mattress folded in an accordion zigzag with a central strap."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    aka = PAL["aka"]
    brick = PAL["brick"]
    straw = PAL["straw"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # Ground contact shadow (opaque dark ramp pixels)
    hline(img, 3, 28, 14, asphalt[0])
    hline(img, 6, 25, 14, ink[0])
    put(img, 2, 14, asphalt[1])
    put(img, 29, 14, asphalt[1])
    put(img, 29, 13, asphalt[1])

    # --- Top Plane (y = 1..4, ~31% of object height in 3/4 top-down perspective) ---
    # y = 1: receding back edge outline
    hline(img, 5, 26, 1, aka[0])

    # y = 2: back interior of top russet felt pad
    put(img, 3, 2, aka[0])
    put(img, 4, 2, aka[0])
    hline(img, 5, 12, 2, aka[5])
    hline(img, 6, 10, 2, aka[6])
    hline(img, 18, 26, 2, aka[4])
    hline(img, 18, 21, 2, aka[5])
    put(img, 27, 2, aka[0])
    put(img, 28, 2, aka[0])

    # y = 3: mid top plane with quilted felt padding dimples
    put(img, 2, 3, aka[0])
    hline(img, 3, 12, 3, aka[6])
    hline(img, 18, 25, 3, aka[5])
    hline(img, 26, 28, 3, aka[4])
    for qx in (6, 10, 20, 24):
        put(img, qx, 3, brick[4])
    put(img, 12, 3, aka[4])  # slight strap compression
    put(img, 18, 3, aka[4])
    put(img, 29, 3, aka[0])

    # y = 4: front interior of top plane
    put(img, 1, 4, aka[0])
    hline(img, 2, 12, 4, aka[6])
    hline(img, 4, 9, 4, aka[7])
    hline(img, 18, 26, 4, aka[5])
    hline(img, 27, 29, 4, aka[4])
    for qx in (5, 8, 11, 19, 22, 26):
        put(img, qx, 4, brick[5])
    put(img, 12, 4, aka[5])
    put(img, 30, 4, aka[0])

    # --- Front Face: Serpentine 3-Slab Accordion Zigzag (y = 5..13) ---
    # Slab 1 (top slab, y = 5..6, cut end at left x=2, turns down into right U-bend at x=27..29)
    put(img, 1, 5, aka[0])
    hline(img, 2, 12, 5, aka[6])
    hline(img, 3, 9, 5, aka[7])
    hline(img, 18, 24, 5, aka[6])
    hline(img, 25, 29, 5, aka[5])
    put(img, 12, 5, aka[5])
    put(img, 18, 5, aka[4])
    put(img, 30, 5, aka[0])

    put(img, 1, 6, aka[0])
    hline(img, 2, 11, 6, aka[4])
    put(img, 5, 6, brick[4])
    put(img, 9, 6, brick[4])
    put(img, 12, 6, aka[3])
    put(img, 18, 6, aka[3])
    hline(img, 19, 24, 6, aka[4])
    put(img, 22, 6, brick[4])
    hline(img, 25, 26, 6, aka[3])
    hline(img, 27, 28, 6, aka[5])  # upper right U-bend
    put(img, 29, 6, aka[4])
    put(img, 30, 6, aka[0])

    # Fold Gap 1 (y = 7): open notch on left (x=0..1 transparent), deep crease, Right U-Bend at x=27..29
    put(img, 2, 7, aka[0])
    put(img, 3, 7, aka[0])
    hline(img, 4, 8, 7, aka[0])
    hline(img, 9, 12, 7, aka[1])
    hline(img, 18, 21, 7, aka[1])
    hline(img, 22, 25, 7, aka[0])
    put(img, 26, 7, aka[1])  # inner pinch of right U-bend
    hline(img, 27, 28, 7, aka[4])
    put(img, 29, 7, aka[3])
    put(img, 30, 7, aka[0])

    # Slab 2 (middle slab, y = 8..9, connects Right U-Bend over to Left U-Bend)
    put(img, 1, 8, aka[0])
    hline(img, 2, 3, 8, aka[6])  # top-left of Left U-Bend catching light
    hline(img, 4, 11, 8, aka[5])
    put(img, 12, 8, aka[4])
    put(img, 18, 8, aka[3])
    hline(img, 19, 25, 8, aka[4])
    put(img, 26, 8, aka[3])
    put(img, 27, 8, aka[4])
    hline(img, 28, 29, 8, aka[3])
    put(img, 30, 8, aka[0])

    put(img, 1, 9, aka[0])
    hline(img, 2, 3, 9, aka[5])
    put(img, 4, 9, aka[4])
    hline(img, 5, 10, 9, aka[4])
    put(img, 7, 9, brick[4])
    hline(img, 11, 12, 9, aka[3])
    put(img, 18, 9, aka[2])
    hline(img, 19, 26, 9, aka[3])
    put(img, 23, 9, brick[3])
    hline(img, 27, 28, 9, aka[2])
    put(img, 29, 9, aka[0])

    # Fold Gap 2 (y = 10): Left U-Bend at x=2..4, deep crease, open notch on right (x=29..31 transparent)
    put(img, 1, 10, aka[0])
    put(img, 2, 10, aka[5])
    hline(img, 3, 4, 10, aka[4])
    put(img, 5, 10, aka[1])  # inner pinch of left U-bend
    hline(img, 6, 9, 10, aka[0])
    hline(img, 10, 12, 10, aka[1])
    hline(img, 18, 21, 10, aka[1])
    hline(img, 22, 26, 10, aka[0])
    hline(img, 27, 28, 10, aka[0])

    # Slab 3 (bottom slab, y = 11..12, emerges from Left U-Bend and runs to right cut end x=28)
    put(img, 1, 11, aka[0])
    hline(img, 2, 4, 11, aka[4])
    hline(img, 5, 9, 11, aka[5])
    hline(img, 10, 12, 11, aka[4])
    put(img, 18, 11, aka[3])
    hline(img, 19, 25, 11, aka[4])
    hline(img, 26, 28, 11, aka[3])
    put(img, 29, 11, aka[0])

    put(img, 1, 12, aka[0])
    hline(img, 2, 8, 12, aka[3])
    put(img, 5, 12, brick[3])
    hline(img, 9, 12, 12, aka[2])
    hline(img, 18, 25, 12, aka[2])
    hline(img, 26, 28, 12, aka[1])
    put(img, 29, 12, aka[0])

    # Bottom outline of russet felt mattress
    hline(img, 2, 28, 13, aka[0])

    # --- Central Webbing Strap & Metal Buckle (x = 13..17, y = 1..13) ---
    # Top plane strap segment
    hline(img, 14, 17, 1, straw[0])
    for sy, c_left, c_mid, c_right in (
        (2, straw[4], straw[3], straw[2]),
        (3, straw[5], straw[4], straw[3]),
        (4, straw[5], straw[4], straw[3]),
    ):
        put(img, 13, sy, straw[0])
        put(img, 14, sy, c_left)
        put(img, 15, sy, c_mid)
        put(img, 16, sy, c_right)
        put(img, 17, sy, straw[0])

    # Steel slide/prong buckle at upper front (y = 5..8)
    for by in range(5, 9):
        put(img, 13, by, steel[0])
        put(img, 17, by, steel[0])
    put(img, 14, 5, steel[6])
    put(img, 15, 5, steel[5])
    put(img, 16, 5, steel[4])

    put(img, 14, 6, steel[5])
    put(img, 15, 6, straw[2])  # strap visible inside buckle frame
    put(img, 16, 6, steel[3])

    put(img, 14, 7, steel[4])
    put(img, 15, 7, steel[6])  # buckle prong glint
    put(img, 16, 7, steel[2])

    put(img, 14, 8, steel[3])
    put(img, 15, 8, steel[3])
    put(img, 16, 8, steel[2])

    # Lower strap below buckle (y = 9..13)
    put(img, 13, 9, straw[0])
    hline(img, 14, 16, 9, straw[1])  # shadow under buckle
    put(img, 17, 9, straw[0])

    for sy in (10, 11, 12):
        put(img, 13, sy, straw[0])
        put(img, 14, sy, straw[4] if sy < 12 else straw[3])
        put(img, 15, sy, straw[3] if sy != 10 else straw[4])
        put(img, 16, sy, straw[2] if sy < 12 else straw[1])
        put(img, 17, sy, straw[0])
    hline(img, 13, 17, 13, straw[0])

    return img


def draw_cradle_water_cask() -> Image.Image:
    """48x32 px pale wooden water barrel on a curved rocking cradle stand with iron hoops & brass tap."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # --- 1. Ground Contact Shadow under the curved rocking runners ---
    hline(img, 8, 35, 29, asphalt[0])
    hline(img, 13, 30, 29, ink[0])
    hline(img, 11, 32, 30, asphalt[0])
    hline(img, 16, 27, 30, ink[0])
    put(img, 6, 28, asphalt[1])
    put(img, 7, 28, asphalt[1])
    put(img, 7, 29, asphalt[1])
    put(img, 36, 29, asphalt[1])
    put(img, 36, 28, asphalt[1])
    put(img, 37, 28, asphalt[1])

    # --- 2. Back Curved Wooden Runner & Cross-Braces (3/4 depth behind cask) ---
    for x in range(5, 40):
        t = (x - 22.0) / 17.0
        yb = int(round(21.8 - 3.3 * t * t))
        put(img, x, yb, wood[0])
        put(img, x, yb + 1, wood[3] if x < 22 else wood[2])
        put(img, x, yb + 2, wood[2] if x < 22 else wood[1])
        put(img, x, yb + 3, wood[0])
    vline(img, 4, 19, 21, wood[0])
    vline(img, 40, 19, 21, wood[0])

    # Left 3/4 cross-stretcher linking back runner toe to front runner toe
    for step, (cx, cy) in enumerate(((6, 20), (5, 21), (5, 22), (4, 23))):
        put(img, cx - 1, cy, wood[0])
        put(img, cx, cy, wood[4] if step < 2 else wood[3])
        put(img, cx + 1, cy, wood[2])
        put(img, cx + 2, cy, wood[0])

    # Right 3/4 cross-stretcher linking back runner toe to front runner toe
    for step, (cx, cy) in enumerate(((37, 20), (37, 21), (36, 22), (36, 23))):
        put(img, cx - 1, cy, wood[0])
        put(img, cx, cy, wood[3])
        put(img, cx + 1, cy, wood[1])
        put(img, cx + 2, cy, wood[0])

    # --- 3. Horizontal Coopered Water Barrel (Swept 3D Bilged Cylinder) ---
    w, h = img.size
    x_left, x_right = 10.0, 35.0
    rx = 3.8
    mask = [[False] * w for _ in range(h)]

    def barrel_section(u: float) -> tuple[float, float, float]:
        s = math.sin(math.pi * u)
        xc = x_left + (x_right - x_left) * u
        yc = 12.3 - 0.3 * s
        ry = 8.0 + 1.5 * s
        return xc, yc, ry

    samples = [barrel_section(i / 80.0) for i in range(81)]
    for y in range(h):
        for x in range(w):
            for xc, yc, ry in samples:
                dx = (x - xc) / rx
                dy = (y - yc) / ry
                if dx * dx + dy * dy <= 1.0:
                    mask[y][x] = True
                    break

    # Right round end ellipse center & radii (u = 1.0)
    rc_x, rc_y, rc_ry = barrel_section(1.0)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            # 1px material outline in cedar[0]
            is_outline = (
                x == 0
                or x == w - 1
                or y == 0
                or y == h - 1
                or not mask[y][x - 1]
                or not mask[y][x + 1]
                or not mask[y - 1][x]
                or not mask[y + 1][x]
            )
            if is_outline:
                put(img, x, y, cedar[0])
                continue

            # Check if inside the right elliptical end assembly
            end_d2 = ((x - rc_x) / rx) ** 2 + ((y - rc_y) / rc_ry) ** 2
            if end_d2 <= 1.02 and x >= 31:
                if end_d2 >= 0.50:
                    # Outer wooden chime rim framing the round head
                    if end_d2 >= 0.78 and x <= 34:
                        # Crisp inner separation edge between side staves and front chime
                        col = cedar[2] if y < 13 else cedar[1]
                    elif x <= 35:
                        if y <= 9:
                            col = cedar[6]
                        elif y <= 14:
                            col = cedar[5]
                        else:
                            col = cedar[3]
                    else:
                        if y <= 9:
                            col = cedar[5]
                        elif y <= 15:
                            col = cedar[4]
                        else:
                            col = cedar[2]
                else:
                    # Recessed flat round wooden head (NO extra marks or bungs)
                    rec_shift = ((x - (rc_x + 0.7)) / 2.4) ** 2 + ((y - (rc_y + 0.8)) / 5.4) ** 2
                    if rec_shift > 0.92 or x <= 33 or y <= 7:
                        col = cedar[1] if (x <= 33 and y <= 12) else cedar[2]
                    else:
                        col = cedar[4] if (y <= 14 and x >= 35) else cedar[3]
                    # Subtle horizontal plank seams on the flat head
                    if y in (10, 15) and col in (cedar[3], cedar[4]):
                        col = cedar[2]
                put(img, x, y, col)
            else:
                # Barrel side staves in 3/4 top-down lighting
                u_est = max(0.0, min(1.0, (x + 2.1 - x_left) / (x_right - x_left)))
                _, yc_loc, ry_loc = barrel_section(u_est)
                v = (y - yc_loc) / ry_loc  # -1 top .. +1 bottom

                # Base cylindrical shading (top plane occupies v in [-1.0, -0.20])
                if v < -0.70:
                    idx = 5 if x < 24 else 4
                elif v < -0.22:
                    idx = 6 if x < 25 else 5
                elif v < 0.16:
                    idx = 5 if x < 14 else 4
                elif v < 0.52:
                    idx = 4 if x < 13 else (3 if x < 27 else 2)
                else:
                    idx = 2 if v < 0.74 else 1

                # Subtle warm woodgrain variation along staves
                if ((x * 3 + y * 7) % 11 == 0) and 2 <= idx <= 5 and x not in (11, 12, 20, 21, 29, 30):
                    idx = max(1, idx - 1) if v > 0 else min(6, idx + 1)

                # Coopered lengthwise stave seams following the bilge curve
                for v_seam in (-0.58, -0.20, 0.18, 0.54):
                    y_seam = yc_loc + v_seam * ry_loc
                    if abs(y - y_seam) < 0.46:
                        idx = max(1, idx - (1 if v < -0.1 else 2))
                        break

                put(img, x, y, cedar[idx])

    # --- 4. Three Curved Iron Hoops wrapping around the staves ---
    for x_hoop in (11.6, 21.0, 29.6):
        uh = (x_hoop - x_left) / (x_right - x_left)
        _, ych, ryh = barrel_section(uh)
        ry_hoop = ryh + 0.45
        y_min = int(math.ceil(ych - ry_hoop))
        y_max = int(math.floor(ych + ry_hoop))
        for y in range(y_min, y_max + 1):
            dy = y - ych
            v = dy / ry_hoop
            arc = math.sqrt(max(0.0, 1.0 - v * v))
            xh = int(round(x_hoop - 3.55 * arc))

            if y == y_min or y == y_max:
                put(img, xh, y, steel[0])
                put(img, xh + 1, y, steel[0])
                continue

            if v < -0.62:
                c0, c1 = steel[4], steel[3]
            elif v < -0.24:
                c0, c1 = steel[6] if v > -0.52 else steel[5], steel[4]
            elif v < 0.18:
                c0, c1 = steel[4], steel[3]
            elif v < 0.58:
                c0, c1 = steel[2], steel[1]
            else:
                c0, c1 = steel[1], steel[0]

            # Small iron rivet glint on upper-front stave
            if abs(v + 0.04) < 0.09:
                c0 = steel[6]

            put(img, xh, y, c0)
            put(img, xh + 1, y, c1)

            # 1px drop shadow on wooden stave immediately right of hoop
            sx = xh + 2
            if 0 <= sx < 31 and mask[y][sx]:
                cur = img.getpixel((sx, y))
                if cur in cedar[2:]:
                    c_idx = cedar.index(cur)
                    put(img, sx, y, cedar[max(1, c_idx - 1)])

    # --- 5. Front Saddle Uprights & Curved Rocking Runner ---
    # Saddle posts cradling the barrel at left (x=12..15) and right (x=27..30)
    for px0, c_hi, c_sh in ((12, wood[5], wood[3]), (27, wood[4], wood[2])):
        hline(img, px0, px0 + 3, 18, wood[0])
        for py in range(19, 26):
            put(img, px0, py, wood[0])
            put(img, px0 + 1, py, c_hi)
            put(img, px0 + 2, py, c_sh)
            put(img, px0 + 3, py, wood[0])
        put(img, px0 + 1, 19, wood[6] if px0 == 12 else wood[5])

    # Front curved rocking runner (parabolic rocker lifted at both ends)
    for x in range(3, 39):
        t = (x - 20.5) / 17.5
        yf = int(round(25.2 - 3.4 * t * t))
        in_post = (13 <= x <= 14) or (28 <= x <= 29)
        if not in_post:
            put(img, x, yf, wood[0])
        bevel = wood[6] if x < 12 else (wood[5] if x < 26 else wood[4])
        face = wood[4] if x < 14 else (wood[3] if x < 28 else wood[2])
        put(img, x, yf + 1, bevel)
        put(img, x, yf + 2, face)
        put(img, x, yf + 3, wood[0])

    # Left & right rounded rocker scroll end outlines + carpentry dowel pins
    vline(img, 2, 22, 24, wood[0])
    vline(img, 39, 22, 24, wood[0])
    put(img, 14, 26, wood[1])  # wooden joinery pin
    put(img, 29, 26, wood[1])

    # --- 6. One Brass Tap on the Round End (x = 35..45, y = 10..19) ---
    # Subtle shadow cast by tap collar onto lower right wooden head
    put(img, 35, 17, cedar[1])
    put(img, 36, 18, cedar[1])

    # Brass mounting collar on the round wooden end
    vline(img, 35, 14, 16, yellow[0])
    put(img, 36, 13, yellow[0])
    put(img, 37, 13, yellow[0])
    put(img, 36, 14, yellow[5])
    put(img, 36, 15, yellow[4])
    put(img, 36, 16, yellow[2])
    put(img, 36, 17, yellow[0])
    put(img, 37, 17, yellow[0])

    # Horizontal spigot barrel
    put(img, 38, 13, yellow[0])
    put(img, 41, 13, yellow[0])
    put(img, 42, 13, yellow[0])
    for tx in range(37, 43):
        put(img, tx, 14, yellow[4] if tx != 40 else yellow[5])
        put(img, tx, 15, yellow[3] if tx < 41 else yellow[2])
    hline(img, 37, 41, 16, yellow[0])

    # T-handle valve key on top of tap
    hline(img, 38, 41, 10, yellow[0])
    put(img, 37, 11, yellow[0])
    put(img, 38, 11, yellow[5])
    put(img, 39, 11, yellow[4])
    put(img, 40, 11, yellow[4])
    put(img, 41, 11, yellow[3])
    put(img, 42, 11, yellow[0])

    for vy in (12, 13):
        put(img, 38, vy, yellow[0])
        put(img, 39, vy, yellow[4])
        put(img, 40, vy, yellow[2] if vy == 12 else yellow[3])
        put(img, 41, vy, yellow[0])

    # Downward-curved brass spout nozzle
    put(img, 43, 13, yellow[0])
    put(img, 43, 14, yellow[4])
    put(img, 44, 14, yellow[0])

    put(img, 43, 15, yellow[4])
    put(img, 44, 15, yellow[3])
    put(img, 45, 15, yellow[0])

    put(img, 42, 16, yellow[0])
    put(img, 43, 16, yellow[4])
    put(img, 44, 16, yellow[2])
    put(img, 45, 16, yellow[0])

    put(img, 42, 17, yellow[0])
    put(img, 43, 17, yellow[3])
    put(img, 44, 17, yellow[2])
    put(img, 45, 17, yellow[0])

    put(img, 42, 18, yellow[0])
    put(img, 43, 18, yellow[2])
    put(img, 44, 18, yellow[1])
    put(img, 45, 18, yellow[0])

    hline(img, 42, 44, 19, yellow[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-accordion-camp-mattress", (32, 16), draw_accordion_camp_mattress()),
        ("fa-cradle-water-cask", (48, 32), draw_cradle_water_cask()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()