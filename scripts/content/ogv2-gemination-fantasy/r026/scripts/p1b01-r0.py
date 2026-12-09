import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_RAW = {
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}

def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)

def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    put(img, x, y, col)

def validate_sprite(img, name):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: Invalid mode or size {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Color {(r,g,b)} not in palette at ({x},{y})")


def draw_casting_flask_weights():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = P["kuro"]
    steel = P["steel"]
    rust = P["cha"]
    org = P["orange"]
    shd = P["ink"][0]

    # Soft opaque contact shadows under both side-by-side iron weights
    fill_ellipse(img, 9, 27, 7, 3, shd)
    fill_ellipse(img, 22, 28, 7, 3, shd)

    def draw_iron_weight(bx, by, w, top_h, front_h, seed_offset):
        rng = random.Random(101 + seed_offset)
        x0, x1 = bx, bx + w - 1
        yt0, yt1 = by, by + top_h - 1
        yf0, yf1 = yt1 + 1, yt1 + front_h

        # Outer dark silhouette (kuro[0]) with chamfered top corners for cast-block look
        fill_rect(img, x0 + 1, yt0, x1 - 1, yt0, kuro[0])
        fill_rect(img, x0, yt0 + 1, x1, yf1 - 1, kuro[0])
        fill_rect(img, x0 + 1, yf1, x1 - 1, yf1, kuro[0])

        # Top plane (3/4 top-down visible flat surface, ~35% of block height)
        fill_rect(img, x0 + 1, yt0 + 1, x1 - 1, yt1, kuro[3])
        # Top-left lighting gradient across top plane
        fill_rect(img, x0 + 1, yt0 + 1, x1 - 2, yt0 + 2, kuro[4])
        put(img, x0 + 1, yt0 + 1, kuro[5])
        put(img, x0 + 2, yt0 + 1, kuro[5])
        # Right-side shade on top plane
        fill_rect(img, x1 - 2, yt0 + 2, x1 - 1, yt1, kuro[2])

        # Cast recess / mold mark around handle base on top plane
        hx0 = bx + 3
        hx1 = bx + w - 4
        fill_rect(img, hx0, yt0 + 3, hx1, yt0 + 5, kuro[2])

        # Front bevel edge (bright metal + rusty bevels across front corners)
        for x in range(x0 + 1, x1):
            put(img, x, yt1, kuro[5] if x < (x0 + x1) // 2 else kuro[4])

        # Front vertical face (depth & heavy cast iron texture)
        fill_rect(img, x0 + 1, yf0, x1 - 1, yf1 - 1, kuro[2])
        # Left lit column on front face
        fill_rect(img, x0 + 1, yf0, x0 + 3, yf1 - 2, kuro[3])
        # Right/bottom deep shadow on front face
        fill_rect(img, x1 - 3, yf0, x1 - 1, yf1 - 1, kuro[1])
        fill_rect(img, x0 + 2, yf1 - 2, x1 - 1, yf1 - 1, kuro[1])

        # Stamped weight indentation / foundry groove on front face
        gx0, gx1 = bx + 4, bx + w - 5
        gy0, gy1 = yf0 + 2, yf1 - 3
        fill_rect(img, gx0, gy0, gx1, gy1, kuro[1])
        fill_rect(img, gx0 + 1, gy0 + 1, gx1, gy1, kuro[2])
        for x in range(gx0 + 1, gx1):
            put(img, x, gy1, kuro[3])

        # Pitted cast-iron texture speckles
        for _ in range(7):
            px = rng.randint(x0 + 2, x1 - 3)
            py = rng.randint(yf0 + 1, yf1 - 2)
            put(img, px, py, kuro[1] if px > (x0 + x1) // 2 else kuro[4])

        # Rusty bevels across front corners (left & right corner bevels + oxidation spots)
        # Left front corner bevel (lit warm rust)
        put(img, x0 + 1, yt1 - 1, rust[4])
        put(img, x0 + 1, yt1, org[3])
        put(img, x0 + 2, yt1, org[4])
        put(img, x0 + 3, yt1, rust[4])
        put(img, x0 + 1, yf0, org[3])
        put(img, x0 + 2, yf0, rust[4])
        put(img, x0 + 1, yf0 + 1, rust[3])
        put(img, x0 + 1, yf0 + 2, rust[2])

        # Right front corner bevel (shaded deeper rust)
        put(img, x1 - 1, yt1 - 1, rust[2])
        put(img, x1 - 2, yt1, rust[4])
        put(img, x1 - 1, yt1, rust[3])
        put(img, x1 - 3, yt1, rust[3])
        put(img, x1 - 1, yf0, rust[3])
        put(img, x1 - 2, yf0, rust[2])
        put(img, x1 - 1, yf0 + 1, rust[2])
        put(img, x1 - 1, yf0 + 2, rust[1])

        # Bottom corner rust wear
        put(img, x0 + 1, yf1 - 1, rust[2])
        put(img, x0 + 2, yf1 - 1, rust[3])
        put(img, x1 - 2, yf1 - 1, rust[1])

        # Thick rectangular lifting loop on top (3D block arch sitting in top plane)
        lx0, lx1 = bx + 3, bx + w - 4
        ly_base = yt0 + 4
        ly_top = yt0 - 4

        # Contact shadow of loop cast rightwards onto top plane
        fill_rect(img, lx1 + 1, ly_base - 1, min(x1 - 1, lx1 + 2), ly_base + 1, kuro[1])

        # Outer outline of thick rectangular loop (steel[0])
        fill_rect(img, lx0, ly_top, lx1, ly_base, steel[0])
        # Carve inner window hole of loop so top plane shows through
        hole_x0, hole_x1 = lx0 + 2, lx1 - 2
        hole_y0, hole_y1 = ly_top + 3, ly_base - 1
        fill_rect(img, hole_x0, hole_y0, hole_x1, hole_y1, kuro[3])
        # Inner outline of loop hole
        for x in range(hole_x0, hole_x1 + 1):
            put(img, x, hole_y0, steel[0])
        for y in range(hole_y0, hole_y1 + 1):
            put(img, hole_x0, y, steel[0])
            put(img, hole_x1, y, steel[0])
        # Actual visible top-plane inside the loop hole (darkened by shadow)
        if hole_x1 - hole_x0 >= 2:
            fill_rect(img, hole_x0 + 1, hole_y0 + 1, hole_x1 - 1, hole_y1, kuro[2])

        # Shade the thick rectangular bar: top face + front face of crossbar + two thick posts
        # Top surface of crossbar
        for x in range(lx0 + 1, lx1):
            put(img, x, ly_top + 1, steel[5] if x < (lx0 + lx1) // 2 else steel[4])
        # Front face of crossbar
        for x in range(lx0 + 1, lx1):
            put(img, x, ly_top + 2, steel[3] if x < (lx0 + lx1) // 2 else steel[2])
        # Specular highlight on top-left corner of loop
        put(img, lx0 + 1, ly_top + 1, steel[6])

        # Left vertical post
        for y in range(ly_top + 2, ly_base):
            put(img, lx0 + 1, y, steel[4] if y < ly_top + 5 else steel[3])
        # Right vertical post (shaded)
        for y in range(ly_top + 2, ly_base):
            put(img, lx1 - 1, y, steel[2] if y < ly_top + 5 else steel[1])

        # Rust fleck on handle weld base
        put(img, lx0 + 1, ly_base, rust[3])
        put(img, lx1 - 1, ly_base, rust[2])

    # Left weight (slightly higher/back by 1px for natural side-by-side placement)
    draw_iron_weight(2, 11, 13, 6, 9, 0)
    # Right weight
    draw_iron_weight(16, 12, 14, 6, 9, 17)

    return img


def draw_copper_kettle_blanks():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    org = P["orange"]     # Deep hammered copper ramp: [0]#4a2028 .. [5]#f6cc7c
    brick = P["brick"]    # Rich reddish-copper darks & oxidized tones
    cha = P["cha"]        # Warm bronze/brown shadows
    shd = P["ink"][0]

    # Contact shadow beneath nested kettles
    fill_ellipse(img, 16, 28, 12, 3, shd)
    fill_ellipse(img, 10, 25, 7, 3, shd)

    # =========================================================
    # 1. LOWER / BACK KETTLE BLANK (tilted leftwards, nested underneath)
    # =========================================================
    # Bulbous hammered copper base blank sitting at (3..17, 9..25)
    b_cx, b_cy = 10.5, 17.5
    b_rx, b_ry = 7.5, 7.5
    for y in range(9, 26):
        for x in range(2, 19):
            nx = (x - b_cx) / b_rx
            ny = (y - b_cy) / b_ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.77:
                    put(img, x, y, org[0])
                else:
                    # Top-left lighting + hammered facet pattern
                    lit = -0.6 * nx - 0.7 * ny
                    facet = ((x // 2 + y // 2) % 2) * 0.12
                    v = lit + facet
                    if v > 0.48:
                        col = org[5]
                    elif v > 0.18:
                        col = org[4]
                    elif v > -0.15:
                        col = org[3]
                    elif v > -0.45:
                        col = org[2]
                    else:
                        col = org[1]
                    put(img, x, y, col)

    # Flared raw collar/rim of the back kettle peeking out at top-left (tilted)
    for y in range(7, 15):
        for x in range(3, 14):
            # Tilted ellipse plane
            dx = (x - 8.2) * 0.85 + (y - 10.5) * 0.52
            dy = -(x - 8.2) * 0.52 + (y - 10.5) * 0.85
            d2 = (dx / 5.2) ** 2 + (dy / 2.6) ** 2
            if d2 <= 1.0:
                if d2 > 0.68:
                    put(img, x, y, org[0] if dy > 0 else org[4])
                else:
                    # Inner shadow of back kettle opening (mostly occluded by upper kettle)
                    put(img, x, y, brick[1] if dx < 0 else org[1])
    # Crisp dark outline around back collar outer edge
    for x in range(4, 12):
        if img.getpixel((x, 7))[3] == 255:
            put(img, x, 7, org[0])
    put(img, 3, 9, org[0])
    put(img, 3, 10, org[0])

    # =========================================================
    # 2. UPPER / FOREGROUND KETTLE BLANK (nested at a tilt, bulbous hammered belly)
    # =========================================================
    # Cast shadow from upper kettle onto lower kettle
    for y in range(12, 25):
        for x in range(7, 15):
            nx = (x - 16.5) / 10.2
            ny = (y - 19.0) / 9.2
            if nx * nx + ny * ny <= 1.18 and img.getpixel((x, y))[3] == 255:
                put(img, x, y, org[0] if nx * nx + ny * ny <= 1.06 else brick[1])

    # Unfinished tubular copper spout blank jutting from right-front shoulder (x: 23..30, y: 12..19)
    spout_pts = [
        (23, 16), (24, 15), (25, 14), (26, 13), (27, 12), (28, 12),
        (24, 17), (25, 16), (26, 15), (27, 14), (28, 13), (29, 13),
        (24, 18), (25, 17), (26, 16), (27, 15), (28, 14), (29, 14),
        (24, 19), (25, 18), (26, 17), (27, 16), (28, 15)
    ]
    # Outline spout first
    for sx, sy in spout_pts:
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                put(img, sx + ox, sy + oy, org[0])
    # Shade cylindrical unfinished spout + raw open tip
    for sx, sy in spout_pts:
        diag = (sy - sx)
        if diag <= -14:
            put(img, sx, sy, org[4])
        elif diag == -13:
            put(img, sx, sy, org[3])
        else:
            put(img, sx, sy, org[2])
    # Raw dark open bore at unfinished spout tip (top-right end)
    put(img, 28, 12, org[4])
    put(img, 29, 12, org[0])
    put(img, 29, 13, brick[0])
    put(img, 28, 13, brick[1])
    put(img, 30, 13, org[0])
    put(img, 29, 14, org[3])

    # Main bulbous hammered belly (squat wide sphere/ellipsoid, cx=17.0, cy=19.2, rx=9.6, ry=8.6)
    f_cx, f_cy = 17.0, 19.2
    f_rx, f_ry = 9.6, 8.6
    for y in range(10, 29):
        for x in range(7, 28):
            nx = (x - f_cx) / f_rx
            ny = (y - f_cy) / f_ry
            # Slightly wider squat belly toward bottom-middle
            belly_scale = 1.0 + 0.08 * ny
            nx_b = nx / belly_scale
            d2 = nx_b * nx_b + ny * ny
            if d2 <= 1.0:
                if d2 > 0.82:
                    put(img, x, y, org[0])
                else:
                    # 3D spherical normal lighting from top-left
                    nz = math.sqrt(max(0.0, 1.0 - d2))
                    light = -0.52 * nx_b - 0.55 * ny + 0.65 * nz

                    # Distinct hammered dimple facets (2x2 staggered planar facets)
                    cell_x = (x + (y // 2) % 2) // 2
                    cell_y = y // 2
                    hammer_shift = (((cell_x * 7 + cell_y * 13) % 5) - 2) * 0.075
                    val = light + hammer_shift

                    if val > 0.72:
                        col = org[5]
                    elif val > 0.46:
                        col = org[4]
                    elif val > 0.16:
                        col = org[3]
                    elif val > -0.14:
                        col = org[2]
                    elif val > -0.36:
                        col = brick[2]
                    else:
                        col = org[1]
                    put(img, x, y, col)

    # Hammered specular glints along upper-left shoulder of belly
    for gx, gy in [(11, 16), (13, 17), (10, 18), (12, 20), (15, 18)]:
        put(img, gx, gy, org[5])
    # Warm reflected bounce light near bottom rim
    for gx, gy in [(15, 26), (16, 26), (17, 26), (18, 26)]:
        put(img, gx, gy, org[2])

    # Unfinished hammered seam / Flange weld ring around spout base
    for sy_off in range(15, 20):
        put(img, 24, sy_off, brick[2] if sy_off > 17 else org[3])
    put(img, 23, 17, org[1])
    put(img, 23, 18, org[1])

    # =========================================================
    # 3. DEEP ORANGE OPENING (tilted wide top plane exposing hollow copper interior)
    # =========================================================
    # Tilted slightly right-upwards (~15 deg) wide oval mouth at top of bulbous belly
    m_cx, m_cy = 16.8, 12.2
    m_rx, m_ry = 7.4, 4.1
    ang = 0.22  # tilt angle in radians
    ca, sa = math.cos(ang), math.sin(ang)

    for y in range(6, 18):
        for x in range(8, 26):
            dx = x - m_cx
            dy = y - m_cy
            rx_p = dx * ca + dy * sa
            ry_p = -dx * sa + dy * ca
            d2 = (rx_p / m_rx) ** 2 + (ry_p / m_ry) ** 2

            if d2 <= 1.0:
                if d2 > 0.76:
                    # Outer dark rim outline
                    put(img, x, y, org[0])
                elif d2 > 0.53:
                    # Thick raw beaten copper lip (bright top-left & front rim highlight)
                    if ry_p > 0.4:
                        put(img, x, y, org[5] if rx_p < 1.5 else org[4])
                    elif rx_p < -1.0:
                        put(img, x, y, org[4])
                    else:
                        put(img, x, y, org[3])
                else:
                    # Deep orange hollow interior!
                    # Light from top-left hits the inner back-right copper wall,
                    # while inner front-left wall sits in deep warm orange-red shadow.
                    inner_grad = 0.45 * (rx_p / m_rx) - 0.55 * (ry_p / m_ry)
                    if inner_grad > 0.18:
                        col = org[4]   # bright glowing copper inner wall catching top-left light
                    elif inner_grad > 0.0:
                        col = org[3]   # vivid deep orange copper interior
                    elif inner_grad > -0.18:
                        col = org[2]   # rich burnt orange depth
                    elif inner_grad > -0.34:
                        col = org[1]   # dark copper-orange cavity
                    else:
                        col = brick[1] # deepest inner shadow under front-left lip
                    put(img, x, y, col)

    # Crisp inner lip shadow line under the back rim to separate lip thickness from deep interior
    for x in range(12, 22):
        dx = x - m_cx
        # Back curve y approximation
        y_lip = int(round(m_cy - dx * math.tan(ang) - 1.9))
        if 8 <= y_lip <= 13:
            put(img, x, y_lip, org[0])

    # Unfinished rivet tabs (blank handle ears without bail wire yet) on left and right rim
    # Left ear tab
    fill_rect(img, 9, 12, 10, 14, org[0])
    put(img, 10, 13, org[4])
    # Right ear tab
    fill_rect(img, 23, 9, 24, 11, org[0])
    put(img, 23, 10, org[3])

    return img


def draw_fireback_casting():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = P["kuro"]      # Cast iron & soot shades [0]#14121f .. [7]#b9bdbc
    asph = P["asphalt"]   # Sooty dark iron midtones
    org = P["orange"]     # Bright copper highlights on relief
    cha = P["cha"]        # Warm antique copper-bronze tones
    wood = P["wood"]      # Oak chocks [0]#1e1420 .. [6]#b88c5c
    cedar = P["cedar"]    # Oak highlights
    shd = P["ink"][0]

    # Ground contact shadow under broad fireback & two oak chocks
    fill_rect(img, 3, 27, 28, 29, shd)
    fill_rect(img, 5, 30, 11, 30, shd)
    fill_rect(img, 20, 30, 26, 30, shd)
    put(img, 2, 28, shd)
    put(img, 29, 28, shd)

    # =========================================================
    # 1. BROAD CAST-IRON FIREBACK (3/4 top-down, leaning slightly back on chocks)
    # =========================================================
    # Width x: 3..28 (26px broad).
    # Semicircular arched crest centered at x=15.5, spanning x=6..25, rising to y=2.
    # Side shoulders at y=10..11, bottom iron edge resting in chocks at y=26.
    # Thick 3/4 top plane (thickness ~4px visible across crest & shoulders!)

    cx = 15.5
    crest_rx = 9.8
    crest_ry = 7.2
    shoulder_y_back = 9
    shoulder_y_front = 12
    bottom_y = 26

    def front_top_y(x):
        # Front edge of the top thickness plane (where front face begins)
        if 6 <= x <= 25:
            nx = (x - cx) / crest_rx
            if abs(nx) <= 1.0:
                arch = crest_ry * math.sqrt(1.0 - nx * nx)
                return int(round(shoulder_y_front - arch))
        return shoulder_y_front

    def back_top_y(x):
        # Rear edge of the thick cast-iron top plane (3-4px higher than front_top_y for 3/4 top view)
        return front_top_y(x) - 3

    # Fill thick 3/4 TOP PLANE of the heavy cast-iron slab (clearly visible top rim & thickness)
    for x in range(3, 29):
        yb = back_top_y(x)
        yf = front_top_y(x)
        for y in range(yb, yf + 1):
            if x == 3 or x == 28 or y == yb:
                put(img, x, y, kuro[0])
            else:
                # Top-left lit cast iron top thickness plane
                if x < 14:
                    col = kuro[5] if y == yb + 1 else kuro[4]
                elif x < 21:
                    col = kuro[4] if y == yb + 1 else kuro[3]
                else:
                    col = kuro[3] if y == yb + 1 else kuro[2]
                put(img, x, y, col)

    # Crisp front ridge bevel separating top plane from leaning front face
    for x in range(4, 28):
        yf = front_top_y(x)
        if x < 16:
            put(img, x, yf, kuro[6] if x < 11 else kuro[5])
        else:
            put(img, x, yf, kuro[4] if x < 22 else kuro[3])

    # Fill BROAD FRONT FACE (y from front_top_y(x)+1 down to bottom_y)
    for x in range(3, 29):
        yf = front_top_y(x)
        for y in range(yf + 1, bottom_y + 1):
            if x == 3 or x == 28 or y == bottom_y:
                put(img, x, y, kuro[0])
            else:
                # Base cast iron with heavy dark soot accumulation toward bottom-center
                dist_soot = math.hypot((x - 15.5) * 0.75, (y - 24.5) * 1.1)
                if dist_soot < 6.2:
                    col = kuro[0] if dist_soot < 3.5 else kuro[1]
                elif dist_soot < 9.5:
                    col = asph[1] if x > 15 else kuro[2]
                else:
                    # Top-left lighting across upper iron plate
                    col = kuro[3] if (x + y < 30) else kuro[2]
                put(img, x, y, col)

    # Raised Outer Cast Molding Frame inside front face (follows arched crest & side borders)
    for x in range(5, 27):
        yf = front_top_y(x) + 2
        # Arched molding rim
        put(img, x, yf, cha[5] if x < 15 else kuro[4])
        put(img, x, yf + 1, kuro[1])
    # Left & right vertical raised molding borders
    for y in range(shoulder_y_front + 2, bottom_y - 1):
        # Left inner border (lit edge on left, shadow on right)
        put(img, 5, y, cha[4] if y < 20 else kuro[3])
        put(img, 6, y, kuro[1])
        # Right inner border
        put(img, 25, y, kuro[3] if y < 19 else kuro[2])
        put(img, 26, y, kuro[1])

    # =========================================================
    # 2. RAISED SUNBURST / SUNBEAMS MOTIF CATCHING COPPER HIGHLIGHTS
    # =========================================================
    # Radiant half-sun boss centered at (15.5, 20.5) sending raised sunbeams up into the semicircular crest
    sun_cx, sun_cy = 15.5, 20.5

    # Draw 7 distinct raised sunbeams fanning across the arched plate
    beam_angles_deg = [-162, -138, -114, -90, -66, -42, -18]
    for deg in beam_angles_deg:
        rad = math.radians(deg)
        dx = math.cos(rad)
        dy = math.sin(rad)
        # Perpendicular vector for beam thickness & top-left highlight offset
        px_v = -dy
        py_v = dx

        for step in range(4, 13):
            bx = sun_cx + dx * step
            by = sun_cy + dy * step
            ix, iy = int(round(bx)), int(round(by))

            # Stay inside the inner molded panel
            if 6 < ix < 25 and (front_top_y(ix) + 2) < iy < (bottom_y - 1):
                # Soot attenuates lower segments slightly while upper crests catch bright copper!
                soot_factor = iy > 21
                # Lit top-left edge of the raised ray catches bright copper highlight
                lx = int(round(bx - 0.55))
                ly = int(round(by - 0.45))
                if 6 < lx < 25 and (front_top_y(lx) + 2) < ly < (bottom_y - 1):
                    put(img, lx, ly, cha[4] if soot_factor else org[4])

                # Core crest of the raised sunbeam
                if step < 11:
                    put(img, ix, iy, cha[5] if not soot_factor else cha[3])
                    if step in (6, 7, 8) and not soot_factor and ix <= 17:
                        put(img, ix, iy, org[5])  # hot specular copper glint!
                else:
                    put(img, ix, iy, org[3] if not soot_factor else cha[2])

                # Cast shadow on bottom-right side of each raised relief ray
                sx = int(round(bx + 0.75))
                sy = int(round(by + 0.65))
                if 6 < sx < 25 and (front_top_y(sx) + 2) < sy < (bottom_y - 1):
                    if img.getpixel((sx, sy)) not in (org[4], org[5], cha[5]):
                        put(img, sx, sy, kuro[0])

    # Central raised Solar Disk / Sun Boss at (15.5, 20.5) rising out of the sooty hearth zone
    for y in range(17, 25):
        for x in range(11, 21):
            nx = (x - sun_cx) / 4.2
            ny = (y - sun_cy) / 3.4
            d2 = nx * nx + ny * ny
            if d2 <= 1.0 and y < bottom_y:
                if d2 > 0.74:
                    # Relief step shadow on bottom-right, copper rim on top-left
                    if nx + ny < -0.2:
                        put(img, x, y, org[4])
                    elif nx + ny < 0.3:
                        put(img, x, y, cha[3])
                    else:
                        put(img, x, y, kuro[0])
                else:
                    # Domed cast-iron sun face rubbed with warm copper highlights on top-left
                    lit = -0.6 * nx - 0.7 * ny
                    if lit > 0.38:
                        put(img, x, y, org[5])
                    elif lit > 0.08:
                        put(img, x, y, org[3])
                    elif lit > -0.22:
                        put(img, x, y, cha[3])
                    else:
                        put(img, x, y, kuro[1])

    # Subtle copper highlights along the semicircular crest arch molding itself
    for x in range(8, 21):
        yf = front_top_y(x)
        if x < 16:
            put(img, x, yf, org[4] if x < 13 else cha[5])
        else:
            put(img, x, yf + 2, cha[4])

    # =========================================================
    # 3. TWO HEAVY OAK CHOCKS (3/4 top-down wooden wedge blocks holding the fireback)
    # =========================================================
    # Left chock around x=5..11, Right chock around x=20..26, protruding forward (y=23..30)
    # Each chock has a rear notch clamping the iron plate and a stepped/sloped oak front block.
    def draw_oak_chock(cx0):
        # cx0 is left X of 7px-wide oak chock (cx0 .. cx0+6)
        cx1 = cx0 + 6
        # Rear clamping lip rising slightly in front of iron plate (y=23..25)
        # Main forward oak block top plane (y=25..27) + front end-grain face (y=28..30)

        # Shadow cast by chock onto iron plate right beside it
        for y in range(23, 27):
            if cx1 + 1 < 28:
                put(img, cx1 + 1, y, kuro[0])

        # Outline entire oak chock in wood[0]
        fill_rect(img, cx0, 23, cx1, 30, wood[0])
        # Cut notch profile at top corners so it reads as a shaped wedge chock
        put(img, cx0, 23, kuro[1])
        put(img, cx1, 23, kuro[0])

        # Upper wedge lip leaning against iron front (y=24)
        for x in range(cx0 + 1, cx1):
            put(img, x, 24, cedar[5] if x < cx0 + 4 else wood[5])

        # 3/4 Top plane of oak chock protruding forward (y=25..27)
        for y in range(25, 28):
            for x in range(cx0 + 1, cx1):
                if x == cx0 + 1:
                    col = cedar[5] if y < 27 else wood[6]
                elif x < cx0 + 4:
                    col = wood[6] if y == 25 else wood[5]
                else:
                    col = wood[5] if y == 25 else wood[4]
                put(img, x, y, col)
        # Wood grain streak along top plane
        put(img, cx0 + 2, 26, wood[4])
        put(img, cx0 + 4, 25, wood[4])

        # Front vertical end-grain face of oak chock (y=28..29)
        for x in range(cx0 + 1, cx1):
            put(img, x, 28, wood[4] if x < cx0 + 4 else wood[3])
            put(img, x, 29, wood[3] if x < cx0 + 3 else wood[2])
        # End-grain ring detail
        put(img, cx0 + 3, 29, wood[1])
        put(img, cx0 + 1, 28, wood[5])

    draw_oak_chock(5)
    draw_oak_chock(20)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-casting-flask-weights": draw_casting_flask_weights(),
        "fa-copper-kettle-blanks": draw_copper_kettle_blanks(),
        "fa-fireback-casting": draw_fireback_casting(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()