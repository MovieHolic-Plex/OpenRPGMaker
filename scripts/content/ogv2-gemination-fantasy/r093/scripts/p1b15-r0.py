import math
import os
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
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def get_px(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return TRANSPARENT


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def bresenham(x0, y0, x1, y1):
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


def draw_line(img, x0, y0, x1, y1, color):
    for x, y in bresenham(x0, y0, x1, y1):
        px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / max(rx, 0.001)
            ny = (y - cy) / max(ry, 0.001)
            if nx * nx + ny * ny <= 1.0:
                px(img, x, y, color)


def outline_boundary(layer, outline_color):
    w, h = layer.size
    to_outline = []
    for y in range(h):
        for x in range(w):
            if layer.getpixel((x, y))[3] == 255:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < w and 0 <= ny < h) or layer.getpixel((nx, ny))[3] == 0:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        layer.putpixel((x, y), outline_color)


def composite(dst, src):
    w, h = dst.size
    for y in range(h):
        for x in range(w):
            c = src.getpixel((x, y))
            if c[3] == 255:
                dst.putpixel((x, y), c)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-harbor-marlin-statue (32x48)
# ---------------------------------------------------------------------------
def build_marlin_statue():
    w, h = 32, 48
    canvas = Image.new("RGBA", (w, h), TRANSPARENT)
    stone = PAL["stone"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    midori = PAL["midori"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under plinth
    hline(canvas, 5, 28, 46, asphalt[0])
    hline(canvas, 6, 27, 46, ink[0])
    hline(canvas, 4, 29, 45, asphalt[0])
    px(canvas, 29, 44, asphalt[0])
    px(canvas, 29, 43, asphalt[0])

    # 2. Square stone plinth in strict 3/4 top-down view (top plane y=29..34, front y=35..45)
    # Top square horizontal plane (x=5..26, y=29..34)
    rect(canvas, 5, 29, 26, 34, stone[5])
    hline(canvas, 5, 26, 29, stone[0])
    vline(canvas, 5, 29, 34, stone[0])
    vline(canvas, 26, 29, 34, stone[0])
    # Top-left highlight bevel & subtle weathered top texture
    hline(canvas, 6, 23, 30, stone[6])
    vline(canvas, 6, 30, 33, stone[6])
    rect(canvas, 23, 31, 25, 34, stone[4])
    for sx, sy in ((8, 32), (22, 30), (24, 33), (7, 34)):
        px(canvas, sx, sy, stone[4])
    # Shadow ring on top plane directly under sculpted wave base
    rect(canvas, 8, 31, 23, 34, stone[3])
    rect(canvas, 9, 32, 22, 33, stone[2])

    # Upper cornice lip (x=4..27, y=35..36)
    hline(canvas, 5, 19, 35, stone[6])
    hline(canvas, 20, 23, 35, stone[5])
    hline(canvas, 24, 26, 35, stone[4])
    hline(canvas, 5, 20, 36, stone[2])
    hline(canvas, 21, 26, 36, stone[1])
    vline(canvas, 4, 35, 36, stone[0])
    vline(canvas, 27, 35, 36, stone[0])
    px(canvas, 4, 34, stone[0])
    px(canvas, 27, 34, stone[0])

    # Front vertical plinth shaft (x=5..26, y=37..41)
    rect(canvas, 6, 37, 25, 41, stone[3])
    vline(canvas, 5, 37, 41, stone[0])
    vline(canvas, 26, 37, 41, stone[0])
    vline(canvas, 6, 37, 41, stone[5])
    vline(canvas, 7, 37, 41, stone[4])
    vline(canvas, 24, 37, 41, stone[2])
    vline(canvas, 25, 37, 41, stone[1])

    # Recessed front panel (x=8..23, y=37..41)
    hline(canvas, 8, 23, 37, stone[1])
    vline(canvas, 8, 37, 41, stone[1])
    hline(canvas, 9, 22, 41, stone[4])
    rect(canvas, 20, 38, 23, 40, stone[2])
    px(canvas, 15, 38, stone[2])
    px(canvas, 16, 40, stone[4])

    # Small bronze dedication plaque on plinth front (x=11..20, y=38..40)
    rect(canvas, 11, 38, 20, 40, cha[0])
    rect(canvas, 12, 38, 19, 39, cha[5])
    hline(canvas, 12, 16, 38, cha[7])
    px(canvas, 12, 39, yellow[4])
    px(canvas, 19, 39, cha[6])
    hline(canvas, 14, 17, 39, cha[3])

    # Stepped plinth base footer (x=3..28, y=42..45)
    hline(canvas, 4, 19, 42, stone[5])
    hline(canvas, 20, 24, 42, stone[4])
    hline(canvas, 25, 27, 42, stone[3])
    rect(canvas, 4, 43, 9, 44, stone[4])
    rect(canvas, 10, 43, 20, 44, stone[3])
    rect(canvas, 21, 43, 25, 44, stone[2])
    rect(canvas, 26, 43, 27, 44, stone[1])
    vline(canvas, 4, 43, 44, stone[5])
    # Stone masonry block joints
    vline(canvas, 10, 43, 44, stone[1])
    px(canvas, 11, 43, stone[4])
    vline(canvas, 21, 43, 44, stone[1])
    vline(canvas, 3, 42, 45, stone[0])
    vline(canvas, 28, 42, 45, stone[0])
    hline(canvas, 3, 28, 45, stone[0])

    # 3. Solid curl of sculpted patinated-bronze water (x=7..25, y=19..33)
    wave = Image.new("RGBA", (w, h), TRANSPARENT)
    wdraw = ImageDraw.Draw(wave)
    # Main solid wave body resting on top plane of plinth
    wdraw.polygon(
        [
            (8, 31), (7, 28), (8, 25), (12, 24), (15, 25),
            (17, 21), (20, 19), (23, 20), (25, 24), (25, 29),
            (23, 32), (16, 33), (10, 32),
        ],
        fill=midori[3],
    )
    # Curling crest overhanging to the left
    fill_ellipse(wave, 19.5, 22.0, 4.5, 3.0, midori[4])
    fill_ellipse(wave, 16.5, 21.8, 2.2, 1.8, midori[5])
    fill_ellipse(wave, 12.0, 28.0, 4.5, 3.8, midori[3])
    fill_ellipse(wave, 18.0, 29.0, 6.0, 3.5, midori[3])

    # Shade sculpted wave in 3/4 top-down light (top-left bright, curl pocket dark)
    for y in range(18, 34):
        for x in range(6, 27):
            if wave.getpixel((x, y))[3] == 255:
                # Distance to inner curl hollow centered at (18.2, 24.8)
                d_hollow = math.hypot((x - 18.2) / 2.6, (y - 24.8) / 2.2)
                if d_hollow < 1.0:
                    wave.putpixel((x, y), midori[1])
                elif y <= 21:
                    wave.putpixel((x, y), midori[6] if x <= 21 else midori[5])
                elif y <= 24:
                    wave.putpixel((x, y), midori[5] if x <= 19 else midori[4])
                elif y >= 31 or x >= 23:
                    wave.putpixel((x, y), midori[1] if (x >= 23 and y >= 29) else midori[2])
                else:
                    # Sculpted sweeping wave ridges
                    ridge = (x + y * 2) % 5
                    if ridge in (0, 1) and x < 21:
                        wave.putpixel((x, y), midori[4])
                    elif ridge == 2 and x < 17 and y < 29:
                        wave.putpixel((x, y), midori[5])
                    else:
                        wave.putpixel((x, y), midori[3] if x < 21 else midori[2])

    outline_boundary(wave, midori[0])
    # Accentuate inner spiral scroll line & crest highlight inside the outline
    for x, y in ((16, 22), (17, 23), (18, 23), (19, 24), (19, 25), (18, 26)):
        px(wave, x, y, midori[0])
    for x, y in ((18, 20), (19, 20), (20, 20), (21, 20), (16, 21), (17, 21), (10, 26), (11, 26), (13, 27)):
        if get_px(wave, x, y)[3] == 255 and get_px(wave, x, y) != midori[0]:
            px(wave, x, y, midori[6])
    composite(canvas, wave)

    # 4. Tall scalloped bronze dorsal sail (sits cleanly above wave curl, y=2..18)
    sail = Image.new("RGBA", (w, h), TRANSPARENT)
    sdraw = ImageDraw.Draw(sail)
    sail_poly = [
        (19, 9),
        (18, 5), (16, 2),   # Peak 1 (tallest front ray)
        (14, 4), (12, 3),   # Scallop 1 -> Peak 2
        (11, 6), (9, 5),    # Scallop 2 -> Peak 3
        (9, 8), (6, 8),     # Scallop 3 -> Peak 4
        (7, 11), (5, 12),   # Scallop 4 -> Peak 5
        (7, 15), (9, 19),
        (13, 16), (16, 13),
    ]
    sdraw.polygon(sail_poly, fill=cha[4])
    # Shade sail membrane & bright bronze rays radiating to scalloped peaks
    ray_targets = [((18, 10), (16, 2)), ((16, 12), (12, 3)), ((14, 14), (9, 5)), ((12, 16), (6, 8)), ((10, 18), (5, 12))]
    for y in range(2, 20):
        for x in range(4, 21):
            if sail.getpixel((x, y))[3] == 255:
                sail.putpixel((x, y), cha[5] if (x + y < 22) else cha[3])
    for (x0, y0), (x1, y1) in ray_targets:
        for rx, ry in bresenham(x0, y0, x1, y1):
            if get_px(sail, rx, ry)[3] == 255:
                px(sail, rx, ry, cha[6])
                if get_px(sail, rx - 1, ry)[3] == 255:
                    px(sail, rx - 1, ry, cha[4])
    outline_boundary(sail, cha[0])
    # Highlight interior ray cores without breaking outer outline
    for (x0, y0), (x1, y1) in ray_targets:
        pts = bresenham(x0, y0, x1, y1)
        for rx, ry in pts[1:-1]:
            if get_px(sail, rx, ry) != cha[0]:
                px(sail, rx, ry, cha[7] if ry < 9 else cha[6])
    composite(canvas, sail)

    # 5. Bronze marlin body, forked crescent tail & long sharp bill
    marlin = Image.new("RGBA", (w, h), TRANSPARENT)
    spine = [
        (8.0, 24.5, 1.7),
        (9.5, 22.5, 2.1),
        (11.5, 19.8, 2.7),
        (14.0, 17.0, 3.2),
        (16.8, 14.3, 3.4),
        (19.5, 11.8, 3.1),
        (21.6, 10.2, 2.4),
        (23.2, 9.2, 1.6),
    ]
    # Rasterize interpolated arched body with 3/4 dorsal top-plane lighting
    samples = []
    for i in range(len(spine) - 1):
        x0, y0, r0 = spine[i]
        x1, y1, r1 = spine[i + 1]
        for s in range(10):
            t = s / 10.0
            samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
    samples.append(spine[-1])

    for y in range(6, 28):
        for x in range(5, 26):
            best_d = 999.0
            best_nx = 0.0
            best_ny = 0.0
            for sx, sy, sr in samples:
                d = math.hypot(x - sx, y - sy) / sr
                if d < best_d:
                    best_d = d
                    best_nx = (x - sx) / sr
                    best_ny = (y - sy) / sr
            if best_d <= 1.0:
                # Top-left dorsal plane normal check
                lit = (-0.65 * best_nx - 0.75 * best_ny)
                if lit > 0.42:
                    col = cha[7]
                elif lit > 0.12:
                    col = cha[6]
                elif lit > -0.18:
                    col = cha[5]
                elif lit > -0.48:
                    col = cha[4]
                else:
                    col = cha[2]
                marlin.putpixel((x, y), col)

    # Forked crescent tail fin at bottom-left (x=2..9, y=19..29)
    upper_tail = [((8.0, 24.2), 1.6), ((6.0, 22.2), 1.5), ((4.2, 20.5), 1.3), ((2.8, 19.2), 1.0)]
    lower_tail = [((8.2, 25.0), 1.6), ((7.3, 27.2), 1.4), ((6.4, 29.2), 1.1)]
    for lobe, hi_col, lo_col in ((upper_tail, cha[6], cha[4]), (lower_tail, cha[5], cha[3])):
        for i in range(len(lobe) - 1):
            (x0, y0), r0 = lobe[i]
            (x1, y1), r1 = lobe[i + 1]
            for s in range(9):
                t = s / 8.0
                cx = x0 + (x1 - x0) * t
                cy = y0 + (y1 - y0) * t
                rr = r0 + (r1 - r0) * t
                fill_ellipse(marlin, cx, cy, rr, rr, hi_col if t < 0.6 else lo_col)

    outline_boundary(marlin, cha[0])

    # Specular gleam along broad dorsal shoulder & eye/gill detail
    for gx, gy in ((15, 13), (16, 12), (17, 11), (18, 10), (14, 14)):
        if get_px(marlin, gx, gy) != cha[0]:
            px(marlin, gx, gy, yellow[5])
    # Gill crease & gleaming eye
    px(marlin, 19, 12, cha[2])
    px(marlin, 19, 13, cha[1])
    px(marlin, 21, 10, cha[0])
    px(marlin, 21, 9, yellow[5])

    # Crisp diagonal long bill (rostrum) rising up-right from snout (23,9) to (30,2)
    bill_core = [(23, 9), (24, 8), (25, 7), (26, 6), (27, 5), (28, 4), (29, 3)]
    for bx, by in bill_core:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if get_px(marlin, bx + dx, by + dy)[3] == 0:
                px(marlin, bx + dx, by + dy, cha[0])
    px(marlin, 30, 2, cha[0])
    px(marlin, 30, 3, cha[0])
    px(marlin, 29, 2, cha[0])
    for i, (bx, by) in enumerate(bill_core):
        px(marlin, bx, by, cha[7] if i < 5 else cha[6])
    # Lower jaw open slightly beneath bill base
    for jx, jy, jc in ((24, 10, cha[5]), (25, 10, cha[6]), (24, 11, cha[0]), (25, 11, cha[0]), (26, 10, cha[0])):
        px(marlin, jx, jy, jc)

    composite(canvas, marlin)

    # 6. Swept foreground pectoral fin for 3D depth (x=17..24, y=14..18)
    pec = Image.new("RGBA", (w, h), TRANSPARENT)
    pdraw = ImageDraw.Draw(pec)
    pdraw.polygon([(17, 14), (20, 14), (24, 17), (22, 18), (18, 16)], fill=cha[4])
    outline_boundary(pec, cha[0])
    px(pec, 18, 15, cha[6])
    px(pec, 19, 15, cha[6])
    px(pec, 20, 16, cha[5])
    px(pec, 21, 16, cha[4])
    composite(canvas, pec)

    return canvas


# ---------------------------------------------------------------------------
# Sprite 2: fa-harbor-pumpkin-cargo-net (48x32)
# ---------------------------------------------------------------------------
def make_butternut_layer(w, h, bx, by, nx, ny, scale=1.0):
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    moss = PAL["moss"]
    layer = Image.new("RGBA", (w, h), TRANSPARENT)

    # Axis vector from bulbous tail (bx, by) to thick neck head (nx, ny)
    ax = nx - bx
    ay = ny - by
    alen = math.hypot(ax, ay)
    ux, uy = ax / alen, ay / alen
    # Perpendicular vector pointing up-left (toward light)
    px_v, py_v = uy, -ux
    if py_v > 0:
        px_v, py_v = -px_v, -py_v

    # Sample centers & radii along squash profile (bulb -> slight waist -> thick neck)
    centers = []
    steps = 28
    for i in range(steps + 1):
        t = i / float(steps)
        # Slight upward arch in neck
        arch = -1.1 * math.sin(math.pi * t)
        cx = bx + ax * t + px_v * arch * 0.4
        cy = by + ay * t + py_v * arch
        if t < 0.44:
            # Plump round bottom bulb
            u = t / 0.44
            r = (5.6 * math.sin(math.pi * (0.18 + 0.68 * u)) + 0.7) * scale
        elif t < 0.62:
            # Gentle waist
            u = (t - 0.44) / 0.18
            r = (4.1 - 0.3 * math.sin(math.pi * u)) * scale
        else:
            # Thick cylindrical neck rounding off at crown
            u = (t - 0.62) / 0.38
            if u < 0.72:
                r = (3.95 + 0.15 * math.sin(math.pi * u / 0.72)) * scale
            else:
                v = (u - 0.72) / 0.28
                r = 3.95 * math.sqrt(max(0.0, 1.0 - 0.75 * v * v)) * scale
        centers.append((cx, cy, max(r, 1.2), t))

    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_c = None
            for cx, cy, r, t in centers:
                # Slight vertical 3/4 squash foreshortening
                dx = x - cx
                dy = (y - cy) * 1.04
                d = math.hypot(dx, dy) / r
                if d < best_d:
                    best_d = d
                    best_c = (cx, cy, r, t)
            if best_d <= 1.0 and best_c is not None:
                cx, cy, r, t = best_c
                # Compute 3/4 top-down surface normal & longitudinal gourd ribs
                vx = (x - cx) / r
                vy = (y - cy) / r
                vz = math.sqrt(max(0.0, 1.0 - min(1.0, vx * vx + vy * vy)))
                cross = vx * px_v + vy * py_v
                rib = 0.07 * math.cos(cross * 7.5)
                illum = (-0.42 * vx - 0.66 * vy + 0.62 * vz) + rib
                if illum > 0.64:
                    col = cream[5] if best_d < 0.65 else cedar[6]
                elif illum > 0.40:
                    col = cedar[6]
                elif illum > 0.14:
                    col = cedar[5]
                elif illum > -0.12:
                    col = cedar[4]
                elif illum > -0.36:
                    col = cedar[3]
                else:
                    col = cedar[2]
                layer.putpixel((x, y), col)

    outline_boundary(layer, cedar[0])

    # Add woody stem stub at the crown of the thick neck (pointing toward next squash)
    sx = int(round(nx + ux * 2.0))
    sy = int(round(ny + uy * 2.0))
    stem = Image.new("RGBA", (w, h), TRANSPARENT)
    for dx in range(-1, 3):
        for dy in range(-1, 2):
            if abs(dx) + abs(dy) <= 2:
                px(stem, sx + dx, sy + dy, moss[2] if dy <= 0 else moss[1])
    outline_boundary(stem, moss[0])
    px(stem, sx, sy, moss[3])
    if get_px(stem, sx + 1, sy) != moss[0]:
        px(stem, sx + 1, sy, moss[2])
    composite(layer, stem)
    return layer


def build_pumpkin_cargo_net():
    w, h = 48, 32
    canvas = Image.new("RGBA", (w, h), TRANSPARENT)
    wood = PAL["wood"]
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Grounded contact shadow beneath cargo net bundle & front lifting loop
    fill_ellipse(canvas, 24.5, 22.8, 20.5, 3.5, asphalt[0])
    fill_ellipse(canvas, 24.5, 22.5, 19.0, 2.6, ink[0])
    fill_ellipse(canvas, 25.0, 27.2, 8.0, 2.8, asphalt[0])
    fill_ellipse(canvas, 25.0, 27.0, 6.8, 2.0, ink[0])

    # 2. Dark back interior of rope net cradle (stays BELOW y=10 so thick necks break top outline)
    cradle_back = Image.new("RGBA", (w, h), TRANSPARENT)
    cdraw = ImageDraw.Draw(cradle_back)
    cdraw.polygon(
        [
            (4, 13), (8, 11), (40, 11), (44, 13),
            (45, 18), (42, 23), (6, 23), (3, 18),
        ],
        fill=wood[1],
    )
    outline_boundary(cradle_back, wood[0])
    composite(canvas, cradle_back)

    # 3. Three tan butternut squashes lying head-to-tail, thick necks rising to y=2..4
    sq1 = make_butternut_layer(w, h, bx=8.8, by=15.8, nx=17.2, ny=5.8, scale=0.98)
    sq2 = make_butternut_layer(w, h, bx=21.8, by=16.3, nx=29.5, ny=5.0, scale=1.02)
    sq3 = make_butternut_layer(w, h, bx=34.5, by=16.0, nx=41.5, ny=6.0, scale=0.97)

    squash_union = Image.new("RGBA", (w, h), TRANSPARENT)
    composite(squash_union, sq1)
    composite(squash_union, sq2)
    composite(squash_union, sq3)
    composite(canvas, squash_union)

    # 4. Coarse cargo net wrapping around the lower/front bellies & shoulders (below protruding necks)
    def upper_net_rim(x):
        # Undulates slightly across the waists (y=10..12) so necks (y=2..9) break cleanly above it
        wave = 1.1 * math.sin((x - 6) * math.pi / 13.0)
        end_curve = max(0.0, (abs(x - 24.0) - 16.5) * 0.45)
        return int(round(10.8 + abs(wave) + end_curve))

    def lower_net_rim(x):
        end_lift = max(0.0, (abs(x - 24.0) - 15.0) * 0.55)
        return int(round(22.6 - end_lift))

    # Subtle pinch shading on squash skin under net ropes + diamond mesh
    net = Image.new("RGBA", (w, h), TRANSPARENT)
    knots = []
    for x in range(3, 45):
        y_top = upper_net_rim(x)
        y_bot = lower_net_rim(x)
        if y_top > y_bot:
            continue

        # Upper drawstring border rope & bottom cradle border rope
        px(net, x, y_top, wood[4] if x % 2 == 0 else straw[2])
        px(net, x, y_top + 1, wood[0])
        px(net, x, y_bot, wood[3] if x % 2 == 0 else wood[2])
        px(net, x, y_bot + 1, wood[0])

        # Left and right end closure ropes
        if x in (3, 4, 43, 44):
            for yy in range(y_top, y_bot + 1):
                px(net, x, yy, wood[3] if x in (4, 43) else wood[0])

        # Coarse diagonal diamond cargo mesh inside netted band
        for y in range(y_top + 1, y_bot):
            inside_bundle = (
                squash_union.getpixel((x, y))[3] == 255
                or cradle_back.getpixel((x, y))[3] == 255
            )
            if not inside_bundle:
                continue
            d1 = (x + y) % 6
            d2 = (x - y + 60) % 6
            if d1 == 0 and d2 in (0, 1):
                knots.append((x, y))
            elif d1 == 0 or d2 == 0:
                lit_rope = wood[5] if (y < 16 and x < 36) else wood[3]
                px(net, x, y, lit_rope)
                if y + 1 < y_bot:
                    px(net, x, y + 1, wood[0])
                # Slight cinch shadow on adjacent tan squash pixel
                if get_px(canvas, x + 1, y) in (cedar[5], cedar[6]):
                    px(canvas, x + 1, y, cedar[4])

    # Chunky 2x2 knots at mesh intersections
    for kx, ky in knots:
        px(net, kx, ky, straw[3])
        px(net, kx + 1, ky, wood[4])
        px(net, kx, ky + 1, wood[2])
        px(net, kx + 1, ky + 1, wood[0])

    composite(canvas, net)

    # 5. Gathered draw-ropes & knotted lifting loop resting flat in front (x=17..33, y=21..29)
    loop_layer = Image.new("RGBA", (w, h), TRANSPARENT)
    # Converging draw leads from net bottom rim into center knot
    for lx, ly in bresenham(16, 22, 22, 23):
        px(loop_layer, lx, ly, wood[4])
        px(loop_layer, lx, ly + 1, wood[0])
    for lx, ly in bresenham(33, 22, 26, 23):
        px(loop_layer, lx, ly, wood[3])
        px(loop_layer, lx, ly + 1, wood[0])

    # Foreshortened 3/4 oval thick rope lifting loop resting on ground in front
    for y in range(23, 30):
        for x in range(18, 33):
            nx = (x - 25.0) / 6.6
            ny = (y - 26.2) / 2.9
            r2 = nx * nx + ny * ny
            if 0.30 <= r2 <= 1.05:
                if y <= 25:
                    col = straw[3] if x < 26 else wood[4]
                elif y == 26:
                    col = wood[4] if x < 25 else wood[3]
                else:
                    col = wood[3] if x < 24 else wood[2]
                px(loop_layer, x, y, col)

    outline_boundary(loop_layer, wood[0])
    # Highlight top ridge of resting rope loop
    for rx, ry in ((20, 25), (21, 24), (27, 24), (28, 24), (29, 25), (22, 28), (23, 28), (24, 28), (25, 28)):
        if get_px(loop_layer, rx, ry) != wood[0]:
            px(loop_layer, rx, ry, straw[3] if ry <= 25 else wood[4])

    # Heavy spliced monkey-fist gathering knot at (x=22..26, y=21..25)
    knot = Image.new("RGBA", (w, h), TRANSPARENT)
    rect(knot, 22, 21, 26, 24, wood[3])
    px(knot, 21, 22, wood[3])
    px(knot, 21, 23, wood[2])
    px(knot, 27, 22, wood[2])
    px(knot, 27, 23, wood[2])
    outline_boundary(knot, wood[0])
    # Braided knot strands inside outline
    px(knot, 23, 22, straw[4])
    px(knot, 24, 22, straw[3])
    px(knot, 25, 22, wood[5])
    px(knot, 22, 23, wood[5])
    px(knot, 23, 23, wood[3])
    px(knot, 24, 23, straw[3])
    px(knot, 25, 23, wood[2])

    composite(canvas, loop_layer)
    composite(canvas, knot)

    return canvas


# ---------------------------------------------------------------------------
# Sprite 3: fa-harbor-sailcloth-pannier (32x32)
# ---------------------------------------------------------------------------
def build_sailcloth_pannier():
    w, h = 32, 32
    canvas = Image.new("RGBA", (w, h), TRANSPARENT)
    blue = PAL["blue"]
    navy = PAL["navy"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    white = PAL["white"]
    red = PAL["red"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Grounded contact shadow under both square panniers & bridge gap
    rect(canvas, 3, 28, 15, 30, asphalt[0])
    rect(canvas, 4, 28, 14, 29, ink[0])
    rect(canvas, 18, 28, 30, 30, asphalt[0])
    rect(canvas, 19, 28, 29, 29, ink[0])
    rect(canvas, 15, 28, 17, 29, asphalt[0])

    # 2. Left Pannier (x=2..14, y=7..28) — Folded Shut
    # Outer blue[0] silhouette with 1px chamfered corners
    hline(canvas, 3, 13, 7, blue[0])
    hline(canvas, 3, 13, 28, blue[0])
    vline(canvas, 2, 8, 27, blue[0])
    vline(canvas, 14, 8, 27, blue[0])

    # Top plane of folded-over canvas lid (y=8..13, 3/4 top-down view)
    rect(canvas, 3, 8, 13, 12, blue[4])
    hline(canvas, 3, 10, 8, blue[5])
    vline(canvas, 3, 8, 12, blue[5])
    rect(canvas, 12, 9, 13, 12, blue[3])
    # Sailcloth top stitch lines
    for sy in (9, 11):
        px(canvas, 4, sy, blue[3])
        px(canvas, 11, sy, blue[3])

    # Front crease highlight & vertical folded front flap (y=13..20)
    hline(canvas, 3, 10, 13, blue[5])
    hline(canvas, 11, 13, 13, blue[4])
    rect(canvas, 3, 14, 11, 19, blue[3])
    vline(canvas, 3, 14, 18, blue[4])
    rect(canvas, 12, 14, 13, 19, blue[2])
    # Canvas weave accents on flap
    for wx, wy in ((5, 15), (9, 16), (4, 18), (10, 14)):
        px(canvas, wx, wy, blue[4])
    # Bottom rim of folded flap & cast shadow onto lower square bag face
    hline(canvas, 3, 13, 20, blue[0])
    hline(canvas, 3, 13, 21, blue[1])

    # Lower square bag front & right depth gusset (y=22..27)
    rect(canvas, 3, 22, 11, 27, blue[2])
    rect(canvas, 3, 22, 6, 25, blue[3])
    hline(canvas, 3, 11, 27, blue[1])
    vline(canvas, 11, 22, 27, blue[1])
    rect(canvas, 12, 22, 13, 27, blue[1])

    # Leather vertical strap & brass buckle fastening the left folded flap
    for sy in range(11, 26):
        px(canvas, 7, sy, wood[5] if sy < 19 else wood[4])
        px(canvas, 8, sy, wood[4] if sy < 19 else wood[3])
        px(canvas, 9, sy, wood[0])
    hline(canvas, 7, 8, 10, wood[0])
    hline(canvas, 7, 9, 26, wood[0])
    # Brass buckle (x=6..9, y=19..22)
    rect(canvas, 6, 19, 9, 22, yellow[2])
    hline(canvas, 6, 8, 19, yellow[5])
    vline(canvas, 6, 19, 21, yellow[4])
    px(canvas, 7, 20, wood[2])
    px(canvas, 8, 20, yellow[4])
    px(canvas, 7, 21, wood[1])
    px(canvas, 8, 21, wood[3])
    px(canvas, 9, 22, yellow[0])

    # 3. Right Pannier (x=17..29, y=7..28) — Open with Thick White Document Roll
    # Back open rim & side walls
    hline(canvas, 18, 28, 7, blue[0])
    hline(canvas, 18, 28, 8, blue[4])
    px(canvas, 27, 8, blue[3])
    px(canvas, 28, 8, blue[3])
    hline(canvas, 18, 28, 28, blue[0])
    vline(canvas, 17, 8, 27, blue[0])
    vline(canvas, 29, 8, 27, blue[0])
    # Left & right open mouth rim thickness (y=9..14)
    vline(canvas, 18, 9, 14, blue[4])
    vline(canvas, 28, 9, 14, blue[3])
    # Deep dark open canvas cavity (x=19..27, y=9..13)
    rect(canvas, 19, 9, 27, 13, navy[0])
    hline(canvas, 19, 27, 9, blue[0])
    vline(canvas, 19, 9, 13, blue[0])

    # Thick White Document Roll rising out of the open interior (x=20..26, y=1..13)
    hline(canvas, 21, 25, 1, white[0])
    vline(canvas, 20, 2, 13, white[0])
    vline(canvas, 26, 2, 13, white[0])

    # Coiled spiral 3/4 top cross-section of document roll (y=2..4)
    row_top = [
        (2, [white[6], white[6], white[5], white[5], white[4]]),
        (3, [white[6], white[1], white[0], white[5], white[3]]),
        (4, [white[5], white[5], white[6], white[2], white[3]]),
    ]
    for ry, cols in row_top:
        for idx, c in enumerate(cols):
            px(canvas, 21 + idx, ry, c)
    # Subtle front top bevel of scroll cylinder at y=5
    for idx, c in enumerate([white[4], white[5], white[4], white[3], white[2]]):
        px(canvas, 21 + idx, 5, c)

    # Cylindrical white parchment body (y=6..13)
    for ry in range(6, 14):
        px(canvas, 21, ry, white[5])
        px(canvas, 22, ry, white[6])
        px(canvas, 23, ry, white[5] if ry < 12 else white[4])
        px(canvas, 24, ry, white[3] if ry % 2 == 0 else white[2])
        px(canvas, 25, ry, white[2] if ry < 11 else white[1])

    # Red twine/ribbon tie & wax seal around middle of document roll (y=8..10)
    px(canvas, 20, 8, red[0])
    px(canvas, 21, 8, red[3])
    px(canvas, 22, 8, red[4])
    px(canvas, 23, 8, red[3])
    px(canvas, 24, 8, red[2])
    px(canvas, 25, 8, red[1])
    px(canvas, 26, 8, red[0])
    px(canvas, 23, 9, red[3])
    px(canvas, 24, 9, red[1])
    px(canvas, 23, 10, red[1])

    # Front canvas rim of open right pannier occluding scroll base (y=14..15)
    hline(canvas, 19, 27, 14, blue[0])
    px(canvas, 18, 14, blue[4])
    px(canvas, 28, 14, blue[3])
    hline(canvas, 18, 24, 15, blue[5])
    hline(canvas, 25, 27, 15, blue[4])
    px(canvas, 28, 15, blue[3])

    # Front square canvas body of right pannier (y=16..27)
    rect(canvas, 18, 16, 26, 27, blue[3])
    vline(canvas, 18, 16, 25, blue[4])
    rect(canvas, 24, 17, 26, 27, blue[2])
    hline(canvas, 18, 26, 27, blue[1])
    # Right side depth gusset
    vline(canvas, 26, 16, 27, blue[2])
    rect(canvas, 27, 16, 28, 27, blue[1])
    # Stitched front pocket & unbuckled brass loop on open right pannier
    hline(canvas, 19, 25, 19, blue[2])
    vline(canvas, 19, 19, 26, blue[2])
    vline(canvas, 25, 19, 26, blue[1])
    for wx, wy in ((20, 17), (21, 25), (20, 22)):
        px(canvas, wx, wy, blue[4] if wy < 20 else blue[2])
    # Open buckle tab patch on front pocket (x=21..23, y=20..23)
    rect(canvas, 21, 20, 23, 21, wood[4])
    px(canvas, 23, 20, wood[0])
    px(canvas, 23, 21, wood[0])
    px(canvas, 21, 22, yellow[5])
    px(canvas, 22, 22, yellow[3])
    px(canvas, 23, 22, yellow[1])
    hline(canvas, 21, 23, 23, wood[0])

    # 4. Broad Leather Saddle Strap Joining Both Panniers (x=11..19, y=9..16)
    # Lower leather stabilizer cross-tie deep in gap between bags (x=15..16, y=20..23)
    rect(canvas, 15, 20, 16, 20, wood[0])
    rect(canvas, 15, 21, 16, 22, wood[2])
    rect(canvas, 15, 23, 16, 23, wood[0])

    # Broad top saddle strap bridging left shoulder (x=11..14), gap (x=15..16), right shoulder (x=17..19)
    hline(canvas, 11, 19, 9, wood[0])
    vline(canvas, 11, 9, 15, wood[0])
    vline(canvas, 19, 9, 15, wood[0])
    hline(canvas, 12, 18, 10, wood[6])
    rect(canvas, 12, 11, 18, 12, wood[5])
    # Subtle saddle tension dip in center gap
    rect(canvas, 15, 11, 16, 13, wood[4])
    px(canvas, 15, 10, wood[5])
    px(canvas, 16, 10, wood[5])
    hline(canvas, 12, 14, 13, wood[4])
    hline(canvas, 17, 18, 13, wood[4])
    # Thick front leather edge & bottom outline
    hline(canvas, 12, 18, 14, wood[3])
    px(canvas, 15, 14, wood[2])
    px(canvas, 16, 14, wood[2])
    hline(canvas, 11, 19, 15, wood[0])
    # Cast shadow under broad saddle strap onto inner bag walls & center bridge
    hline(canvas, 12, 13, 16, blue[1])
    rect(canvas, 15, 16, 16, 17, ink[0])
    px(canvas, 18, 16, blue[2])

    # Brass saddle rivets anchoring both ends of broad strap
    for rx, ry in ((12, 11), (12, 13), (18, 11), (18, 13)):
        px(canvas, rx, ry, yellow[5] if ry == 11 else yellow[4])

    return canvas


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-marlin-statue", 32, 48, build_marlin_statue()),
        ("fa-harbor-pumpkin-cargo-net", 48, 32, build_pumpkin_cargo_net()),
        ("fa-harbor-sailcloth-pannier", 32, 32, build_sailcloth_pannier()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()