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
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            put(img, xx, yy, color)


def bresenham(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_cabin_folding_fan_table() -> Image.Image:
    """48x32 px: Half-round fan tabletop of wedge-shaped teak boards, brass strips
    radiating from back corner/hub, above a single broad folding leg."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    brass = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Floor contact shadow (opaque dark ramp pixels)
    fill_rect(img, 14, 29, 34, 29, ink[1])
    fill_rect(img, 16, 29, 32, 30, ink[0])
    put(img, 15, 30, ink[1])
    put(img, 33, 30, ink[1])
    fill_rect(img, 18, 28, 31, 28, ink[1])

    # 2. Under-wing recessed teak wall cleats (support brackets under left/right rear corners)
    for bx0, bx1, shade_main, shade_dark in [(6, 10, cha[2], cha[1]), (37, 41, cha[1], cha[1])]:
        for yy in range(7, 12):
            for xx in range(bx0, bx1 + 1):
                if xx in (bx0, bx1) or yy == 11:
                    put(img, xx, yy, cha[0])
                elif xx == bx0 + 1:
                    put(img, xx, yy, shade_main)
                else:
                    put(img, xx, yy, shade_dark)

    # 3. Single broad folding leg centered underneath (x=15..32, y=16..29)
    # Main leg outline and 3/4 right thickness plane
    fill_rect(img, 16, 16, 31, 27, cha[0])
    # Front panel stiles & rails (x=17..29, y=17..26)
    fill_rect(img, 17, 17, 29, 26, cha[3])
    # Left lit stile
    fill_rect(img, 17, 17, 18, 26, cha[5])
    put(img, 17, 17, cha[3])
    # Right front stile
    fill_rect(img, 28, 17, 29, 26, cha[2])
    # 3/4 right side depth return (x=30)
    fill_rect(img, 30, 17, 30, 26, cha[1])

    # Recessed inner folding panel (x=19..27, y=18..25)
    fill_rect(img, 19, 18, 27, 25, cha[2])
    fill_rect(img, 20, 19, 26, 24, cha[3])
    # Under-apron cast shadow across top of leg
    fill_rect(img, 17, 17, 30, 18, cha[1])
    put(img, 17, 18, cha[2])

    # Diagonal folding gate-brace across the broad leg panel
    for step, (lx, ly) in enumerate(bresenham(19, 25, 27, 19)):
        put(img, lx, ly, cha[4] if step < 5 else cha[3])
        if ly + 1 <= 25:
            put(img, lx, ly + 1, cha[2] if step < 5 else cha[1])

    # Horizontal folding knuckle seam & dual brass folding hinges at y=22
    fill_rect(img, 17, 22, 29, 22, cha[1])
    for hx in (18, 27):
        put(img, hx, 21, brass[4])
        put(img, hx + 1, 21, brass[3])
        put(img, hx, 22, brass[3])
        put(img, hx + 1, 22, brass[1])
        put(img, hx, 23, brass[2])

    # Broad notched trestle foot at bottom of folding leg (x=15..32, y=27..29)
    fill_rect(img, 15, 27, 32, 29, cha[0])
    fill_rect(img, 16, 27, 29, 28, cha[4])
    fill_rect(img, 16, 27, 20, 27, cha[5])
    fill_rect(img, 25, 27, 29, 28, cha[3])
    fill_rect(img, 30, 27, 31, 28, cha[1])
    # Small trestle arch notch at bottom-center (x=22..24, y=29) showing floor shadow
    fill_rect(img, 22, 29, 24, 29, ink[0])
    fill_rect(img, 22, 28, 24, 28, cha[0])

    # 4. Half-round tabletop geometry (cx=23.5, cy=3.5, rx=20.5, ry=10.5)
    cx, cy = 23.5, 3.5
    rx, ry = 20.5, 10.5
    y_front = {}
    for x in range(3, 45):
        u = (x - cx) / rx
        val = max(0.0, 1.0 - u * u)
        y_front[x] = int(round(cy + ry * math.sqrt(val)))

    # Curved front thickness / 3D wooden apron (3 px thick below y_front[x])
    for x in range(3, 45):
        yf = y_front[x]
        if x in (3, 44):
            for yy in range(3, yf + 4):
                put(img, x, yy, cha[0])
            continue
        if x < 12:
            c_top, c_mid = cha[5], cha[4]
        elif x < 22:
            c_top, c_mid = cha[4], cha[3]
        elif x < 33:
            c_top, c_mid = cha[3], cha[2]
        else:
            c_top, c_mid = cha[2], cha[1]
        put(img, x, yf + 1, c_top)
        put(img, x, yf + 2, c_mid)
        put(img, x, yf + 3, cha[0])

    # Connect steep outer curve outline cleanly so no diagonal gaps appear on rim
    for x in range(4, 44):
        yf = y_front[x]
        yf_prev = y_front[x - 1]
        if abs(yf - yf_prev) > 1:
            lo = min(yf, yf_prev) + 3
            hi = max(yf, yf_prev) + 3
            target_x = x - 1 if yf > yf_prev else x
            for yy in range(lo, hi + 1):
                put(img, target_x, yy, cha[0])

    # 5. Half-round tabletop top surface: 6 wedge-shaped teak boards
    # Back straight edge outline at y=2
    fill_rect(img, 4, 2, 43, 2, cha[0])

    # Teak wedge fill (sectors 0..5 from right=0 rad to left=pi rad)
    # Alternating warm teak tones graded with top-left light
    wedge_base = [
        (cha[4], cha[3]),  # sector 0: far right (0..30 deg)
        (cha[5], cha[4]),  # sector 1: front-right (30..60 deg)
        (cha[5], cha[4]),  # sector 2: center-right (60..90 deg)
        (cha[6], cha[5]),  # sector 3: center-left (90..120 deg)
        (cha[5], cha[6]),  # sector 4: front-left (120..150 deg)
        (cha[6], cha[7]),  # sector 5: top-left (150..180 deg)
    ]

    for x in range(4, 44):
        yf = y_front[x]
        for y in range(3, yf + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            theta = math.atan2(max(0.0, ny), nx)  # 0 .. pi
            sec = min(5, max(0, int(theta / (math.pi / 6.0))))
            c_inner, c_outer = wedge_base[sec]
            dist = math.hypot(nx, ny)
            # Subtle radial teak grain modulation
            if dist < 0.52:
                col = c_inner
            else:
                col = c_outer
            if (x + y * 2 + sec) % 9 == 0 and dist > 0.3:
                col = cha[6] if sec >= 3 else cha[3]
            put(img, x, y, col)

        # Crisp front bevel highlight separating top plane from vertical apron
        if x < 18:
            put(img, x, yf, cha[7])
        elif x < 31:
            put(img, x, yf, cha[6])
        else:
            put(img, x, yf, cha[5])

    # Back straight rail bevel at y=3
    for x in range(4, 44):
        put(img, x, 3, cha[6] if x < 20 else (cha[5] if x < 34 else cha[4]))

    # 6. Radiating brass strips from the back hub/corner plate out to the rim
    # Rear brass corner/pivot gusset at back hub (x=21..26, y=2..5)
    fill_rect(img, 21, 2, 26, 2, brass[0])
    fill_rect(img, 21, 3, 26, 4, brass[3])
    fill_rect(img, 22, 3, 25, 4, brass[4])
    fill_rect(img, 22, 5, 25, 5, brass[2])
    put(img, 23, 3, brass[5])
    put(img, 24, 3, brass[5])

    # Small brass corner caps at left & right back corners (x=4..5 and x=42..43)
    for cx0, c_hi, c_mid in [(4, brass[5], brass[4]), (42, brass[4], brass[2])]:
        fill_rect(img, cx0, 2, cx0 + 1, 2, brass[0])
        put(img, cx0, 3, c_hi)
        put(img, cx0 + 1, 3, c_mid)
        put(img, cx0, 4, c_mid)

    # Brass back trim strip running along y=3 between corner caps and center gusset
    for x in range(6, 21):
        put(img, x, 3, brass[4] if x < 14 else brass[3])
    for x in range(27, 42):
        put(img, x, 3, brass[3] if x < 35 else brass[2])

    # 5 interior radial brass strips fanning out across the half-round tabletop
    radial_rays = [
        (22, 4, 6, 8),    # 150 deg (left)
        (22, 5, 13, 13),  # 120 deg (front-left)
        (23, 5, 23, 14),  # 90 deg (center)
        (25, 5, 34, 13),  # 60 deg (front-right)
        (25, 4, 41, 8),   # 30 deg (right)
    ]

    for idx, (sx, sy, ex, ey) in enumerate(radial_rays):
        pts = bresenham(sx, sy, ex, ey)
        last_valid = None
        for step, (lx, ly) in enumerate(pts):
            if 4 <= lx <= 43 and 4 <= ly <= y_front[lx]:
                # Recessed dark teak seam pixel right beside each brass strip
                if lx + 1 <= 43 and ly <= y_front[lx + 1] and idx != 2:
                    put(img, lx + 1, ly, cha[3] if lx < 24 else cha[2])
                elif idx == 2 and ly <= y_front[lx + 1]:
                    put(img, lx + 1, ly, cha[3])

                if step < 3 and idx >= 1 and idx <= 3:
                    bcol = brass[5]
                elif lx < 24:
                    bcol = brass[4]
                elif lx < 35:
                    bcol = brass[3]
                else:
                    bcol = brass[2]
                put(img, lx, ly, bcol)
                last_valid = (lx, ly)

        # Wrap brass strip tip 1px onto the vertical front rim
        if last_valid is not None:
            vx, vy = last_valid
            yf = y_front[vx]
            put(img, vx, yf, brass[4] if vx <= 24 else brass[3])
            put(img, vx, yf + 1, brass[2] if vx <= 28 else brass[1])

    return img


def draw_rum_jug_trolley() -> Image.Image:
    """32x48 px: Oversized square-shouldered green rum bottle upright between two red
    wheels, with a cork above the loop handle and a leather strap across the glass."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    grn = PAL["green"]
    red = PAL["red"]
    leather = PAL["wood"]
    cork = PAL["cedar"]
    steel = PAL["steel"]
    brass = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Ground contact shadow (opaque pixels under wheels & trolley base)
    fill_rect(img, 2, 44, 29, 45, ink[1])
    fill_rect(img, 3, 44, 28, 45, ink[0])
    fill_rect(img, 5, 46, 27, 46, ink[1])
    fill_rect(img, 25, 45, 29, 46, ink[0])

    # 2. Rear steel trolley frame upright peeking behind upper-left shoulder
    fill_rect(img, 8, 9, 10, 11, steel[0])
    put(img, 9, 9, steel[4])
    put(img, 9, 10, steel[3])

    # 3. Oversized square-shouldered green rum bottle (x=7..23, y=5..40)
    # 3a. Square-shouldered 3/4 top plane (y=11..17)
    fill_rect(img, 9, 11, 21, 11, grn[0])
    fill_rect(img, 8, 12, 22, 12, grn[0])
    fill_rect(img, 7, 13, 23, 17, grn[0])

    # Top plane fill of square shoulders (y=12..16)
    fill_rect(img, 9, 12, 21, 12, grn[3])
    fill_rect(img, 8, 13, 22, 16, grn[3])
    # Top-left bright lit shoulder plane
    fill_rect(img, 8, 13, 15, 16, grn[4])
    fill_rect(img, 9, 13, 12, 14, grn[5])
    # Back-right shaded shoulder plane
    fill_rect(img, 18, 12, 21, 14, grn[2])
    fill_rect(img, 20, 13, 22, 16, grn[2])

    # Horizontal front shoulder ridge at y=17 (crisp square-shoulder break)
    for x in range(8, 14):
        put(img, x, 17, grn[5])
    for x in range(14, 19):
        put(img, x, 17, grn[4])
    put(img, 19, 17, grn[3])
    # 3/4 right shoulder bevel ridge
    put(img, 20, 17, grn[3])
    put(img, 21, 16, grn[3])
    put(img, 22, 15, grn[2])

    # 3b. Vertical bottle body (x=7..23, y=18..40)
    fill_rect(img, 7, 18, 23, 40, grn[0])
    # Front glass face (x=8..19) & 3/4 right glass side plane (x=20..22)
    for y in range(18, 40):
        # Subtle internal dark rum liquid level below y=21
        in_rum = y >= 21
        for x in range(8, 23):
            if x == 8:
                col = grn[3] if not in_rum else grn[2]
            elif x in (9, 10):
                # Tall vertical glass specular highlight
                if y in (18, 19, 20, 21, 30, 31, 32) and x == 9:
                    col = grn[5]
                else:
                    col = grn[4]
            elif x <= 14:
                col = grn[3] if not in_rum else grn[2]
            elif x <= 18:
                col = grn[2] if not in_rum else grn[1]
            elif x == 19:
                # Square front-right vertical corner edge highlight
                col = grn[3] if y < 28 else grn[2]
            elif x in (20, 21):
                # 3/4 right side face in shadow
                col = grn[1]
            else:
                col = grn[1] if y < 24 else grn[0]
            put(img, x, y, col)

        # Rum meniscus gleam inside glass at y=21
        if y == 21:
            for mx in range(11, 18):
                put(img, mx, 21, grn[3] if mx < 15 else grn[2])

    # 3c. Bottle neck (x=12..18, y=7..12) & flared glass mouth rim (x=11..19, y=5..6)
    # Neck base collar sitting on top shoulder plane
    fill_rect(img, 12, 12, 18, 13, grn[2])
    put(img, 12, 13, grn[1])
    put(img, 18, 13, grn[1])
    put(img, 13, 13, grn[3])
    put(img, 17, 12, grn[1])

    for y in range(7, 12):
        put(img, 12, y, grn[0])
        put(img, 13, y, grn[4])
        put(img, 14, y, grn[5] if y < 10 else grn[4])
        put(img, 15, y, grn[3])
        put(img, 16, y, grn[2])
        put(img, 17, y, grn[1])
        put(img, 18, y, grn[0])

    # Flared glass mouth lip (x=11..19, y=5..6)
    fill_rect(img, 11, 5, 19, 6, grn[0])
    put(img, 12, 5, grn[5])
    put(img, 13, 5, grn[5])
    put(img, 14, 5, grn[4])
    put(img, 15, 5, grn[3])
    put(img, 16, 5, grn[3])
    put(img, 17, 5, grn[2])
    put(img, 18, 5, grn[1])
    put(img, 12, 6, grn[4])
    put(img, 13, 6, grn[3])
    put(img, 14, 6, grn[3])
    put(img, 15, 6, grn[2])
    put(img, 16, 6, grn[2])
    put(img, 17, 6, grn[1])
    put(img, 18, 6, grn[1])

    # 3d. Green glass loop handle on upper-right neck/shoulder (x=19..24, y=6..12)
    # Positioned clearly BELOW the cork (cork is at y=2..5) with a 2x2 transparent hole
    for px_x, px_y, col in [
        # Outer loop arch outline
        (19, 6, grn[0]), (20, 6, grn[0]), (21, 6, grn[0]), (22, 6, grn[0]), (23, 7, grn[0]),
        (24, 8, grn[0]), (24, 9, grn[0]), (24, 10, grn[0]), (24, 11, grn[0]), (23, 12, grn[0]),
        # Highlighted glass thickness of loop
        (19, 7, grn[3]), (20, 7, grn[5]), (21, 7, grn[4]), (22, 7, grn[3]),
        (23, 8, grn[4]), (23, 9, grn[3]), (23, 10, grn[2]), (23, 11, grn[2]),
        (22, 11, grn[2]), (21, 11, grn[1]), (22, 12, grn[1]),
        # Inner outline framing the 2x2 transparent hole at x=20..21, y=9..10
        (19, 8, grn[0]), (20, 8, grn[1]), (21, 8, grn[0]), (22, 8, grn[0]),
        (19, 9, grn[0]), (22, 9, grn[0]),
        (19, 10, grn[0]), (22, 10, grn[0]),
        (19, 11, grn[0]), (20, 11, grn[0]),
    ]:
        put(img, px_x, px_y, col)
    # Explicitly guarantee 2x2 transparent loop opening
    for hx in (20, 21):
        for hy in (9, 10):
            put(img, hx, hy, (0, 0, 0, 0))

    # 3e. Cork stopper rising above mouth and loop handle (x=12..18, y=2..5)
    fill_rect(img, 13, 2, 17, 2, cork[0])
    fill_rect(img, 12, 3, 18, 4, cork[0])
    # Top 3/4 oval face of cork (y=2..3)
    put(img, 14, 2, cork[6])
    put(img, 15, 2, cork[6])
    put(img, 16, 2, cork[5])
    put(img, 13, 3, cork[6])
    put(img, 14, 3, cork[6])
    put(img, 15, 3, cork[5])
    put(img, 16, 3, cork[5])
    put(img, 17, 3, cork[4])
    # Cylindrical cork sides tapering into bottle neck (y=4..5)
    put(img, 13, 4, cork[5])
    put(img, 14, 4, cork[4])
    put(img, 15, 4, cork[2])  # cork texture speckle
    put(img, 16, 4, cork[3])
    put(img, 17, 4, cork[2])
    put(img, 13, 5, cork[4])
    put(img, 14, 5, cork[3])
    put(img, 15, 5, cork[3])
    put(img, 16, 5, cork[2])
    put(img, 17, 5, cork[1])

    # 4. Trolley vertical steel side brackets & lower base tray (x=6..24, y=23..42)
    # Left upright bracket (x=6, y=23..41)
    fill_rect(img, 6, 23, 7, 41, steel[0])
    for y in range(24, 41):
        put(img, 6, y, steel[0])
        put(img, 7, y, steel[4] if y < 32 else steel[3])
    # Right upright bracket (x=23..24, y=23..41)
    fill_rect(img, 23, 23, 24, 41, steel[0])
    for y in range(24, 41):
        put(img, 23, y, steel[2] if y < 32 else steel[1])
        put(img, 24, y, steel[0])

    # Steel trolley cradle tray under the bottle (x=6..24, y=39..42)
    fill_rect(img, 6, 39, 24, 42, steel[0])
    for x in range(7, 24):
        put(img, x, 39, steel[5] if x < 13 else (steel[4] if x < 19 else steel[3]))
        put(img, x, 40, steel[3] if x < 14 else (steel[2] if x < 20 else steel[1]))
        put(img, x, 41, steel[2] if x < 14 else steel[1])

    # 5. Leather strap across the green glass (x=6..24, y=24..28) with brass buckle
    fill_rect(img, 6, 24, 24, 28, leather[0])
    for x in range(7, 24):
        if x < 13:
            c_hi, c_mid, c_lo = leather[6], leather[5], leather[4]
        elif x < 19:
            c_hi, c_mid, c_lo = leather[5], leather[4], leather[3]
        else:
            c_hi, c_mid, c_lo = leather[3], leather[2], leather[1]
        put(img, x, 25, c_hi)
        put(img, x, 26, c_mid)
        put(img, x, 27, c_lo)

    # Cast shadow directly under the leather strap on the glass at y=29
    for x in range(8, 23):
        put(img, x, 29, grn[0] if x >= 19 else grn[1])

    # Brass buckle centered on front face (x=13..16, y=24..28)
    fill_rect(img, 13, 24, 16, 28, brass[3])
    put(img, 13, 24, brass[5])
    put(img, 14, 24, brass[5])
    put(img, 15, 24, brass[4])
    put(img, 13, 25, brass[4])
    put(img, 13, 26, brass[4])
    put(img, 16, 27, brass[2])
    put(img, 16, 28, brass[1])
    put(img, 15, 28, brass[2])
    fill_rect(img, 14, 25, 15, 27, leather[2])
    put(img, 14, 26, brass[5])  # buckle prong

    # 6. Two oversized red wheels flanking the bottle (left: x=1..6, right: x=24..29, y=29..44)
    # Left red wheel (3/4 angled cylinder)
    for y in range(29, 45):
        x_lo, x_hi = (2, 5) if y in (29, 44) else (1, 6)
        for x in range(x_lo, x_hi + 1):
            if y in (29, 44) or x in (x_lo, x_hi):
                put(img, x, y, red[0])
            elif y <= 31:
                put(img, x, y, red[5] if x <= 3 else red[4])
            elif y <= 35:
                put(img, x, y, red[4] if x <= 3 else red[3])
            elif y <= 40:
                put(img, x, y, red[3] if x <= 3 else red[2])
            else:
                put(img, x, y, red[2] if x == 2 else red[1])

    # Left axle hubcap (x=1..3, y=36..38)
    put(img, 1, 36, steel[0])
    put(img, 1, 37, steel[0])
    put(img, 1, 38, steel[0])
    put(img, 2, 36, steel[5])
    put(img, 3, 36, steel[3])
    put(img, 2, 37, steel[4])
    put(img, 3, 37, steel[2])
    put(img, 2, 38, steel[1])
    put(img, 3, 38, steel[0])

    # Right red wheel (3/4 angled cylinder showing inner tread + outer face + hubcap)
    for y in range(29, 45):
        x_lo, x_hi = (25, 28) if y in (29, 44) else (24, 29)
        for x in range(x_lo, x_hi + 1):
            if y in (29, 44) or x in (x_lo, x_hi):
                put(img, x, y, red[0])
            elif y <= 31:
                put(img, x, y, red[4] if x <= 26 else red[3])
            elif y <= 36:
                put(img, x, y, red[2] if x == 25 else red[3])
            elif y <= 40:
                put(img, x, y, red[1] if x == 25 else red[2])
            else:
                put(img, x, y, red[1])

    # Right protruding axle hubcap (x=27..30, y=36..38)
    put(img, 27, 36, steel[4])
    put(img, 28, 36, steel[5])
    put(img, 29, 36, steel[0])
    put(img, 27, 37, steel[3])
    put(img, 28, 37, steel[3])
    put(img, 29, 37, steel[2])
    put(img, 30, 37, steel[0])
    put(img, 27, 38, steel[1])
    put(img, 28, 38, steel[1])
    put(img, 29, 38, steel[0])

    return img


def draw_deck_shuffle_puck_bin() -> Image.Image:
    """32x32 px: Low navy tub with a deep U-shaped cutout in front exposing a stack
    of broad red and cream wooden playing discs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    navy = PAL["navy"]
    red = PAL["red"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    cx = 15.5
    cy_top = 8.5
    cy_bot = 23.0
    rx_out, ry_out_top, ry_out_bot = 13.5, 5.5, 5.0
    rx_in, ry_in_top = 10.5, 4.0

    # 1. Floor contact shadow (opaque pixels biased slightly bottom-right)
    for y in range(24, 30):
        for x in range(3, 30):
            dx = (x - 16.2) / 13.5
            dy = (y - 25.0) / 4.6
            d2 = dx * dx + dy * dy
            if d2 <= 0.78:
                put(img, x, y, ink[0])
            elif d2 <= 1.0:
                put(img, x, y, ink[1])

    # 2. Back wall & dark interior cavity of the low navy tub
    for y in range(3, 29):
        for x in range(2, 30):
            dx_o = (x - cx) / rx_out
            if abs(dx_o) > 1.0:
                continue
            y_top_back = cy_top - ry_out_top * math.sqrt(max(0.0, 1.0 - dx_o * dx_o))
            y_bot_front = cy_bot + ry_out_bot * math.sqrt(max(0.0, 1.0 - dx_o * dx_o))
            if y_top_back <= y <= y_bot_front:
                # Dark interior cavity shading (right inner wall catches slight top-left light)
                if x < 15:
                    put(img, x, y, navy[0])
                elif x < 22:
                    put(img, x, y, navy[1])
                else:
                    put(img, x, y, navy[2])

    # Back half of the tub's top rim (y <= cy_top + 1)
    for y in range(2, 12):
        for x in range(2, 30):
            d_out = ((x - cx) / rx_out) ** 2 + ((y - cy_top) / ry_out_top) ** 2
            d_in = ((x - cx) / rx_in) ** 2 + ((y - cy_top) / ry_in_top) ** 2
            if d_out <= 1.0 and d_in >= 1.0 and y <= 10:
                # Check if outer boundary pixel
                is_outer = False
                for nx_off, ny_off in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nd = ((x + nx_off - cx) / rx_out) ** 2 + ((y + ny_off - cy_top) / ry_out_top) ** 2
                    if nd > 1.0:
                        is_outer = True
                        break
                is_inner = False
                for nx_off, ny_off in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nd = ((x + nx_off - cx) / rx_in) ** 2 + ((y + ny_off - cy_top) / ry_in_top) ** 2
                    if nd < 1.0:
                        is_inner = True
                        break

                if is_outer:
                    put(img, x, y, navy[0])
                elif is_inner and y >= 5:
                    put(img, x, y, navy[1] if x < 18 else navy[2])
                else:
                    if x < 13:
                        put(img, x, y, navy[5])
                    elif x < 22:
                        put(img, x, y, navy[4])
                    else:
                        put(img, x, y, navy[3])

    # 3. Stack of 5 broad red and cream wooden playing discs inside the tub cavity
    # Drawn from bottom disc (#1) up to top disc (#5) so each disc sits cleanly on the one below
    rx_disc = 9.2
    ry_disc = 3.5
    disc_stack = [
        (21.0, "red"),    # Disc 1 (bottom, peeks at bottom of U-cutout)
        (18.0, "cream"),  # Disc 2
        (15.0, "red"),    # Disc 3
        (12.0, "cream"),  # Disc 4
        (9.0, "red"),     # Disc 5 (top disc, full 3/4 circular top plane visible)
    ]

    for idx, (d_cy, kind) in enumerate(disc_stack):
        ramp = red if kind == "red" else cream
        # Draw 3px cylindrical edge first (from d_cy down to front arc + 3)
        for x in range(6, 26):
            u = (x - cx) / rx_disc
            if abs(u) > 1.0:
                continue
            yf = int(round(d_cy + ry_disc * math.sqrt(max(0.0, 1.0 - u * u))))
            if x in (6, 25):
                for yy in range(int(round(d_cy)), yf + 4):
                    put(img, x, yy, ramp[0])
                continue

            if kind == "red":
                if x < 13:
                    c_hi, c_mid = red[5], red[4]
                elif x < 19:
                    c_hi, c_mid = red[4], red[3]
                else:
                    c_hi, c_mid = red[3], red[2]
                c_seam = red[0]
            else:
                if x < 13:
                    c_hi, c_mid = cream[6], cream[5]
                elif x < 19:
                    c_hi, c_mid = cream[5], cream[4]
                else:
                    c_hi, c_mid = cream[4], cream[2]
                c_seam = cream[0]

            put(img, x, yf + 1, c_hi)
            put(img, x, yf + 2, c_mid)
            put(img, x, yf + 3, c_seam)

        # Draw top oval plane of this disc
        for y in range(int(d_cy - ry_disc) - 1, int(d_cy + ry_disc) + 2):
            for x in range(6, 26):
                dd = ((x - cx) / rx_disc) ** 2 + ((y - d_cy) / ry_disc) ** 2
                if dd <= 1.0:
                    # Check perimeter for crisp material outline
                    edge = False
                    for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        if (((x + ox - cx) / rx_disc) ** 2 + ((y + oy - d_cy) / ry_disc) ** 2) > 1.0:
                            edge = True
                            break
                    if edge:
                        # Front lip of top disc gets bright wood bevel, back/side edge gets outline
                        if idx == len(disc_stack) - 1 and y >= d_cy + 1 and 8 <= x <= 23:
                            put(img, x, y, red[5] if x < 17 else red[4])
                        else:
                            put(img, x, y, ramp[0])
                    else:
                        if kind == "red":
                            put(img, x, y, red[4] if (x + y) < 24 else red[3])
                        else:
                            put(img, x, y, cream[5] if (x + y) < 25 else cream[4])

    # Turned wooden ring & center inlay detail on the exposed top playing disc (#5, d_cy=9.0)
    top_cy = 9.0
    for y in range(6, 13):
        for x in range(8, 24):
            r_ring = math.sqrt(((x - cx) / 5.8) ** 2 + ((y - top_cy) / 2.1) ** 2)
            if 0.80 <= r_ring <= 1.08:
                # Recessed turned groove ring on the wooden puck face
                put(img, x, y, red[2] if (x < 16 and y <= 9) else red[5])
            elif r_ring < 0.34:
                # Cream inlaid wooden center pip
                put(img, x, y, cream[5])

    # 4. Front wall of the low navy tub with a deep U-shaped cutout (x=10..21)
    # U-cutout open bottom profile y_cut(x): open for y <= y_cut(x), tub sill for y > y_cut(x)
    y_cut = {
        10: 21,
        11: 23,
        12: 24,
        13: 25,
        14: 25,
        15: 25,
        16: 25,
        17: 25,
        18: 25,
        19: 24,
        20: 23,
        21: 21,
    }

    for x in range(2, 30):
        dx_o = (x - cx) / rx_out
        if abs(dx_o) > 1.0:
            continue
        y_rim_out = int(round(cy_top + ry_out_top * math.sqrt(max(0.0, 1.0 - dx_o * dx_o))))
        y_base_out = int(round(cy_bot + ry_out_bot * math.sqrt(max(0.0, 1.0 - dx_o * dx_o))))

        dx_i = (x - cx) / rx_in
        if abs(dx_i) <= 1.0:
            y_rim_in = int(round(cy_top + ry_in_top * math.sqrt(max(0.0, 1.0 - dx_i * dx_i))))
        else:
            y_rim_in = int(round(cy_top))

        if x <= 9 or x >= 22:
            # Intact left and right front lobes of the low navy tub
            # Draw front-side top rim thickness
            for y in range(y_rim_in, y_rim_out + 1):
                if x in (2, 29) or y == y_rim_in and (5 <= x <= 9 or 22 <= x <= 26):
                    put(img, x, y, navy[0])
                elif y == y_rim_out:
                    put(img, x, y, navy[5] if x <= 9 else navy[4])
                else:
                    put(img, x, y, navy[5] if x <= 8 else (navy[4] if x <= 25 else navy[3]))

            # Draw vertical front cylinder wall from y_rim_out + 1 down to y_base_out
            for y in range(y_rim_out + 1, y_base_out + 1):
                if x in (2, 29) or y == y_base_out:
                    put(img, x, y, navy[0])
                elif x == 9:
                    # Left vertical edge of the U-cutout
                    put(img, x, y, navy[0] if y <= 22 else navy[3])
                elif x == 22 and y <= 22:
                    # Lit 3D inner thickness of right U-cutout wall facing top-left light
                    put(img, x, y, navy[4] if y < 19 else navy[3])
                else:
                    # Cylindrical shading + two subtle marine hoop bands
                    is_hoop = (y - y_rim_out) in (4, 9)
                    if x == 3:
                        col = navy[3] if not is_hoop else navy[2]
                    elif x <= 6:
                        col = navy[4] if not is_hoop else navy[3]
                        if x == 5 and y == y_rim_out + 2:
                            col = navy[5]
                    elif x <= 8:
                        col = navy[3] if not is_hoop else navy[2]
                    elif x <= 24:
                        col = navy[3] if not is_hoop else navy[2]
                    elif x <= 27:
                        col = navy[2] if not is_hoop else navy[1]
                    else:
                        col = navy[1]
                    put(img, x, y, col)

            # Dark inner outline for right U-cutout inner wall thickness at x=21
            if x == 22:
                for y in range(12, 22):
                    put(img, 21, y, navy[0])

        else:
            # Inside the deep U-shaped cutout column (x=10..21): only draw low bottom lip below y_cut[x]
            yc = y_cut[x]
            for y in range(yc + 1, y_base_out + 1):
                if y == y_base_out:
                    put(img, x, y, navy[0])
                elif y == yc + 1:
                    # Outline separating disc stack from upward-lit U-cutout lip
                    put(img, x, y, navy[0])
                elif y == yc + 2:
                    # Upward-facing bevel of the bottom U-lip catching top-left light
                    put(img, x, y, navy[5] if x <= 16 else navy[4])
                else:
                    put(img, x, y, navy[3] if x <= 16 else navy[2])

    # Reinforce smooth continuous U-cutout outline along left slope (x=9..12) and right slope (x=19..21)
    for ux, uy in [(10, 22), (11, 24), (12, 25), (19, 25), (20, 24), (21, 22)]:
        put(img, ux, uy, navy[0])
    for ux, uy, ucol in [(10, 23, navy[4]), (11, 25, navy[4]), (20, 25, navy[4]), (21, 23, navy[3])]:
        put(img, ux, uy, ucol)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cabin-folding-fan-table", (48, 32), draw_cabin_folding_fan_table()),
        ("fa-rum-jug-trolley", (32, 48), draw_rum_jug_trolley()),
        ("fa-deck-shuffle-puck-bin", (32, 32), draw_deck_shuffle_puck_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()