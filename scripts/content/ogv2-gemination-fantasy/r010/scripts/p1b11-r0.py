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

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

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
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(img, x, y, col)

def draw_line_thick(img, x0, y0, x1, y1, r, col):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        for dy in range(int(-r - 1), int(r + 2)):
            for dx in range(int(-r - 1), int(r + 2)):
                if dx * dx + dy * dy <= r * r:
                    put(img, int(round(cx + dx)), int(round(cy + dy)), col)

def validate_sprite(img, name):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: invalid mode or size {img.mode} {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: forbidden RGB {(r,g,b)} at ({x},{y})")


def draw_moon_phase_abacus():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    nv = PAL["navy"]
    yw = PAL["yellow"]
    cr = PAL["cream"]
    kr = PAL["kuro"]
    asph = PAL["asphalt"]

    # Contact shadow on floor (3/4 footprint under feet and lower bar)
    fill_ellipse(img, 16, 29, 13, 2.2, asph[0])
    fill_ellipse(img, 7, 29, 4.5, 1.8, kr[0])
    fill_ellipse(img, 25, 29, 4.5, 1.8, kr[0])

    # Splayed feet (3/4 view: front-facing and back-extending depth blocks)
    for side, cx in [(-1, 6), (1, 25)]:
        # Back portion of foot (top plane visible)
        fill_rect(img, cx - 2, 23, cx + 2, 25, nv[3])
        fill_rect(img, cx - 3, 25, cx + 3, 27, nv[4])  # top bevel of splayed foot
        fill_rect(img, cx - 3, 27, cx + 3, 29, nv[2])  # front face of foot
        fill_rect(img, cx - 2, 26, cx + 1, 26, nv[5])  # top-left highlight
        # Outline foot in navy[0]
        for x in range(cx - 3, cx + 4):
            put(img, x, 24, nv[0])
            put(img, x, 29, nv[0])
        for y in range(25, 30):
            put(img, cx - 4 if side == -1 else cx - 3, y, nv[0])
            put(img, cx + 3 if side == -1 else cx + 4, y, nv[0])
        # Tweak splayed outer toe
        if side == -1:
            fill_rect(img, 2, 26, 4, 28, nv[3])
            put(img, 2, 26, nv[5])
            for x in range(2, 5):
                put(img, x, 25, nv[0])
                put(img, x, 29, nv[0])
            for y in range(26, 29):
                put(img, 1, y, nv[0])
        else:
            fill_rect(img, 27, 26, 29, 28, nv[2])
            put(img, 27, 26, nv[4])
            for x in range(27, 30):
                put(img, x, 25, nv[0])
                put(img, x, 29, nv[0])
            for y in range(26, 29):
                put(img, 30, y, nv[0])

    # Lower horizontal cross-beam (3/4 top plane + front face)
    # Outline
    fill_rect(img, 4, 21, 27, 26, nv[0])
    # Top plane (y=22..23)
    fill_rect(img, 5, 22, 26, 23, nv[4])
    fill_rect(img, 5, 22, 20, 22, nv[5])  # top-left highlight
    # Front face (y=24..25)
    fill_rect(img, 5, 24, 26, 25, nv[2])
    fill_rect(img, 5, 24, 18, 24, nv[3])

    # Left and Right vertical posts (thick 3D posts with top/side depth)
    for px0, is_left in [(3, True), (25, False)]:
        fill_rect(img, px0, 4, px0 + 3, 26, nv[0])
        # Front face & inner/outer bevel
        fill_rect(img, px0 + 1, 5, px0 + 2, 25, nv[3] if is_left else nv[2])
        for y in range(6, 25):
            put(img, px0 + 1, y, nv[4] if is_left else nv[3])
            put(img, px0 + 2, y, nv[2] if is_left else nv[1])

    # Brass rod running horizontally through posts and moons (y=13..15)
    fill_rect(img, 2, 13, 29, 16, yw[0])
    fill_rect(img, 2, 14, 29, 14, yw[4])  # top highlight
    fill_rect(img, 2, 15, 29, 15, yw[2])  # lower brass shade
    # Brass end caps protruding outside posts
    for ex in [1, 30]:
        put(img, ex, 13, yw[0])
        put(img, ex, 14, yw[5] if ex == 1 else yw[3])
        put(img, ex, 15, yw[2] if ex == 1 else yw[1])
        put(img, ex, 16, yw[0])

    # Upper horizontal header beam (3/4 top plane clearly visible: y=2..6 top, y=7..9 front)
    fill_rect(img, 2, 2, 29, 9, nv[0])
    # Top plane (4px tall: y=3..5)
    fill_rect(img, 3, 3, 28, 5, nv[4])
    fill_rect(img, 3, 3, 25, 3, nv[5])
    fill_rect(img, 3, 4, 16, 4, nv[5])
    # Edge ridge between top plane and front face
    fill_rect(img, 3, 6, 28, 6, nv[3])
    # Front face (y=7..8)
    fill_rect(img, 3, 7, 28, 8, nv[2])
    fill_rect(img, 18, 8, 28, 8, nv[1])
    # Brass corner rivets on header front
    put(img, 5, 7, yw[4])
    put(img, 26, 7, yw[3])

    # Three thick ivory moon beads on the brass rod!
    # In 3/4 view, each bead is a thick vertical disc/cylinder showing its top thickness rim (y=10..12)
    # and its circular front face (y=12..19), width ~6px each.
    # Centers at x = 10, 16, 22
    bead_centers = [(10, "crescent"), (16, "half"), (22, "full")]
    for bx, phase in bead_centers:
        # Outer silhouette of thick 3D moon disc (x from bx-3 to bx+2 -> 6px wide, y from 10 to 20 -> 11px tall)
        # Draw outline depending on material (cream[0] for ivory, kuro[0] for black shadow face)
        for dy in range(-5, 6):
            for dx in range(-3, 3):
                # rounded rect / thick coin shape
                dist = (dx + 0.5) ** 2 / (3.2 ** 2) + (dy) ** 2 / (5.4 ** 2)
                if dist <= 1.0:
                    put(img, bx + dx, 15 + dy, cr[0])

        # Interior fill: top thickness plane (dy = -4..-2) + front face (dy = -1..4)
        for dy in range(-4, 5):
            for dx in range(-2, 2):
                dist = (dx + 0.5) ** 2 / (2.5 ** 2) + (dy) ** 2 / (4.5 ** 2)
                if dist <= 1.05:
                    px_x = bx + dx
                    px_y = 15 + dy
                    # Determine whether this pixel is ivory or dark moon-shadow face
                    is_ivory = True
                    if phase == "crescent":
                        # Left thin crescent is ivory (dx == -2, or top/bottom tip at dx == -1), right side is black face
                        if dy >= -2:
                            if dx >= 0:
                                is_ivory = False
                            elif dx == -1 and -2 <= dy <= 3:
                                is_ivory = False
                        else:
                            # Top thickness plane also split!
                            if dx >= 0:
                                is_ivory = False
                    elif phase == "half":
                        # Left half (dx < 0) ivory, right half (dx >= 0) black face
                        if dx >= 0:
                            is_ivory = False
                    elif phase == "full":
                        # Full ivory moon!
                        is_ivory = True

                    if is_ivory:
                        if dy <= -2:
                            # Top 3/4 rim of ivory moon
                            col = cr[6] if dx <= -1 else cr[5]
                        elif dy <= 1:
                            col = cr[5] if dx <= -1 else cr[4]
                        else:
                            col = cr[4] if dx <= -1 else cr[3]
                        put(img, px_x, px_y, col)
                    else:
                        # Black turned face of moon bead (using kuro ramp)
                        if dy <= -2:
                            col = kr[3] if dx <= 0 else kr[2]
                        elif dy <= 1:
                            col = kr[2] if dx <= 0 else kr[1]
                        else:
                            col = kr[1]
                        put(img, px_x, px_y, col)

        # Fix outline on the black-face side so dark material uses kuro[0] outline instead of cream[0]
        if phase in ("crescent", "half"):
            for dy in range(-5, 6):
                for dx in range(0, 3):
                    px_x, px_y = bx + dx, 15 + dy
                    if img.getpixel((px_x, px_y)) == cr[0]:
                        put(img, px_x, px_y, kr[0])
            if phase == "crescent":
                put(img, bx - 1, 10, cr[0])
                put(img, bx - 1, 20, cr[0])

    return img


def draw_stargazer_telescope():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    yw = PAL["yellow"]
    orng = PAL["orange"]
    pk = PAL["pink"]
    ink = PAL["ink"]
    nv = PAL["navy"]
    wh = PAL["white"]
    asph = PAL["asphalt"]
    kr = PAL["kuro"]

    # Soft contact shadow under tripod on ground
    fill_ellipse(img, 16, 29, 11, 2.3, asph[0])
    fill_ellipse(img, 16, 29, 7, 1.5, kr[0])

    # Squat three-legged oak stand (center hub around (16, 21), pointing legs to back-right, front-left, front-right)
    # Back-left/back leg (extending slightly up-left for 3/4 depth: (15,21) -> (10,27))
    draw_line_thick(img, 15, 21, 9, 27, 1.6, wd[0])
    draw_line_thick(img, 15, 21, 9, 27, 0.8, wd[4])

    # Front-left oak leg ((15,21) -> (6,29))
    draw_line_thick(img, 15, 21, 6, 29, 2.0, wd[0])
    draw_line_thick(img, 15, 21, 6, 29, 1.1, wd[5])
    draw_line_thick(img, 15, 22, 7, 29, 0.6, wd[6])  # top-left highlight
    # Brass foot cap front-left
    fill_rect(img, 5, 28, 7, 30, yw[0])
    put(img, 5, 29, yw[4])
    put(img, 6, 29, yw[3])

    # Front-right oak leg ((17,21) -> (25,29))
    draw_line_thick(img, 17, 21, 25, 29, 2.0, wd[0])
    draw_line_thick(img, 17, 21, 25, 29, 1.1, wd[3])
    draw_line_thick(img, 17, 21, 24, 28, 0.6, wd[4])
    # Brass foot cap front-right
    fill_rect(img, 24, 28, 26, 30, yw[0])
    put(img, 24, 29, yw[3])
    put(img, 25, 29, yw[2])

    # Center front-back third leg (squat front-center-right or back-right leg: (17,21) -> (18,30))
    draw_line_thick(img, 16, 22, 17, 30, 1.9, wd[0])
    draw_line_thick(img, 16, 22, 17, 30, 1.0, wd[4])
    put(img, 16, 25, wd[5])
    put(img, 16, 27, wd[5])
    fill_rect(img, 16, 29, 18, 30, yw[0])
    put(img, 17, 29, yw[3])

    # Squat oak hub block (3/4 cylinder top at y=19..20, front at y=21..23)
    fill_rect(img, 12, 19, 20, 23, wd[0])
    fill_rect(img, 13, 20, 19, 20, wd[6])  # top plane of oak mount
    fill_rect(img, 13, 21, 19, 22, wd[4])  # front face
    fill_rect(img, 17, 21, 19, 22, wd[3])  # shaded right

    # Crescent counterweight below the tube!
    # Tube pivot is around (15, 16). Counterweight hangs down-left/below pivot around (11, 21..25) or (20, 21..25)
    # Wait: Telescope points UPWARD from left-low (eyepiece at bottom-left x=5,y=19) to high-right (violet lens at x=24,y=7)!
    # Let's place counterweight rod extending down-right from mount (16,18) to (22,23) with a clear brass crescent counterweight!
    draw_line_thick(img, 16, 17, 21, 22, 1.1, yw[0])
    put(img, 18, 19, yw[3])
    put(img, 19, 20, yw[3])
    put(img, 20, 21, yw[2])
    # Crescent counterweight centered at (22, 23), curving downward/outward
    for dy in range(-3, 5):
        for dx in range(-3, 5):
            rx, ry = 22 + dx, 22 + dy
            outer = dx * dx + dy * dy <= 13
            inner_cut = (dx - 1.5) ** 2 + (dy - 1.5) ** 2 <= 5.2
            if outer and not inner_cut:
                put(img, rx, ry, yw[0])
    for dy in range(-2, 4):
        for dx in range(-2, 4):
            rx, ry = 22 + dx, 22 + dy
            outer = dx * dx + dy * dy <= 8.5
            inner_cut = (dx - 1.4) ** 2 + (dy - 1.4) ** 2 <= 5.8
            if outer and not inner_cut:
                col = yw[4] if (dx + dy) <= 0 else yw[2]
                if dx <= -1 and dy <= 0:
                    col = yw[5]
                put(img, rx, ry, col)

    # Thick stepped brass telescope tube pointing upward from low-left (6, 18) to high-right (24, 7)
    # Direction vector u = (18, -11) -> length ~21.1 px.
    # Unit vector along tube: ux = 0.853, uy = -0.521
    # Perpendicular vector (down-right): vx = 0.521, vy = 0.853 (top-left is -v, bottom-right is +v!)
    ux, uy = 0.853, -0.521
    vx, vy = 0.521, 0.853
    ox, oy = 5.5, 18.5  # Eyepiece base center

    # 3 stepped brass cylinders (narrower at eyepiece, medium in middle, thick broad barrel at high end)
    # Step 1 (eyepiece tube): s in [0, 5.5], radius = 2.6
    # Step 2 (mid barrel):    s in [5.0, 12.5], radius = 3.8
    # Step 3 (main objective barrel): s in [12.0, 20.5], radius = 5.2
    def tube_radius(s):
        if s < 0.0 or s > 21.0:
            return -1.0
        if s < 5.2:
            return 2.7
        elif s < 12.0:
            return 3.9
        else:
            return 5.3

    # First pass: dark brass outline (yellow[0])
    for y in range(1, 26):
        for x in range(1, 31):
            dx, dy = x - ox, y - oy
            s = dx * ux + dy * uy
            t = dx * vx + dy * vy
            r = tube_radius(s)
            if r > 0 and abs(t) <= r + 1.05:
                put(img, x, y, yw[0])
            # Eyepiece small tip s in [-2.0, 0.2], r = 1.6
            if -2.0 <= s <= 0.5 and abs(t) <= 2.3:
                put(img, x, y, yw[0])

    # Second pass: shaded cylindrical brass body showing 3/4 top surface (-r <= t <= 0) bright, lower face (0 < t <= r) shaded
    for y in range(1, 26):
        for x in range(1, 31):
            dx, dy = x - ox, y - oy
            s = dx * ux + dy * uy
            t = dx * vx + dy * vy
            if -1.3 <= s < 0.2 and abs(t) <= 1.3:
                put(img, x, y, yw[4] if t < 0 else yw[2])
                continue
            r = tube_radius(s)
            if r > 0 and 0.4 <= s <= 20.2 and abs(t) <= r:
                nt = t / r  # -1.0 (top-left edge) to +1.0 (bottom-right edge)
                # Step transition collars (bright decorative brass rings at s~5.5, s~12.3, s~19.5)
                is_ring = (5.2 <= s <= 6.2) or (12.0 <= s <= 13.1) or (19.0 <= s <= 20.2)
                if nt < -0.55:
                    col = yw[4] if not is_ring else yw[5]
                elif nt < -0.15:
                    col = yw[5]  # specular top-plane highlight
                elif nt < 0.30:
                    col = yw[3] if not is_ring else yw[4]
                elif nt < 0.70:
                    col = yw[2] if not is_ring else orng[3]
                else:
                    col = yw[1]
                put(img, x, y, col)

    # Outline step vertical seam lines for crispness
    for s_step, r_inner in [(5.2, 2.7), (12.0, 3.9)]:
        for y in range(1, 26):
            for x in range(1, 31):
                dx, dy = x - ox, y - oy
                s = dx * ux + dy * uy
                t = dx * vx + dy * vy
                if abs(s - s_step) <= 0.48 and abs(t) <= r_inner + 1.2:
                    put(img, x, y, yw[0])

    # Broad violet lens at the high end!
    # Centered around s = 20.3 -> cx = ox + 20.3*ux = 22.8, cy = oy + 20.3*uy = 7.9
    # Viewed in 3/4 tilted elliptical bevel (major axis along v, minor axis along u)
    lcx, lcy = 23.2, 8.0
    # Outer brass bezel ring around the elliptical lens face
    for y in range(1, 17):
        for x in range(16, 31):
            dx, dy = x - lcx, y - lcy
            du = dx * ux + dy * uy
            dv = dx * vx + dy * vy
            ell = (du / 3.0) ** 2 + (dv / 5.6) ** 2
            if ell <= 1.0:
                put(img, x, y, yw[0])
            if ell <= 0.78:
                # Brass inner rim
                put(img, x, y, yw[4] if dv < 0 else yw[2])
            if ell <= 0.56:
                # Violet glass lens interior! Using ink, pink, navy, and white specular glint
                if ell > 0.42:
                    put(img, x, y, ink[0])
                else:
                    if dv < -1.0:
                        col = pk[3]  # rich violet-magenta upper glow
                    elif dv < 1.2:
                        col = nv[4]  # deep violet-indigo mid
                    else:
                        col = ink[2]  # deep lower violet reflection
                    put(img, x, y, col)

    # Crisp lens highlights (white & bright violet-pink glints)
    put(img, 22, 5, wh[6])
    put(img, 23, 5, pk[4])
    put(img, 22, 6, pk[4])
    put(img, 25, 10, nv[5])

    # Brass yoke clamp wrapping around mid-barrel connecting to oak stand (around x=14..17, y=13..19)
    fill_rect(img, 14, 17, 17, 19, yw[0])
    fill_rect(img, 15, 17, 16, 18, yw[3])
    put(img, 15, 15, yw[5])  # central brass trunnion bolt
    put(img, 16, 15, yw[2])
    put(img, 15, 16, yw[0])
    put(img, 16, 16, yw[0])

    return img


def draw_wishbone_shrine():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cr = PAL["cream"]
    rd = PAL["red"]
    ink = PAL["ink"]
    pv = PAL["pavement"]
    cc = PAL["concrete"]
    pk = PAL["pink"]
    asph = PAL["asphalt"]
    kr = PAL["kuro"]

    # Contact shadow under low clay block
    fill_ellipse(img, 16, 29, 13.5, 2.5, asph[0])
    fill_ellipse(img, 16, 29, 10.5, 1.8, kr[0])

    # Low violet clay block in strict 3/4 top-down view:
    # Top plane: y = 20..24 (5px tall), x = 5..26 (tapered corners for block feel)
    # Front face: y = 25..29 (5px tall), x = 4..27
    # Outline in ink[0] (#1a1226)
    fill_rect(img, 5, 19, 26, 29, ink[0])
    fill_rect(img, 4, 20, 27, 29, ink[0])
    fill_rect(img, 5, 30, 26, 30, ink[0])

    # Top plane of violet clay block (y = 20..24)
    fill_rect(img, 5, 20, 26, 24, pv[3])
    fill_rect(img, 6, 20, 25, 20, pv[4])  # top-back bevel highlight
    fill_rect(img, 5, 21, 20, 23, pv[3])
    fill_rect(img, 5, 24, 26, 24, pv[4])  # front-top rim highlight!
    fill_rect(img, 5, 24, 18, 24, cc[3])  # brightest top-left edge catchlight

    # Subtle clay cracks / ceremonial impressions on top plane
    put(img, 14, 22, pv[2])
    put(img, 15, 22, pv[2])
    put(img, 16, 21, pv[2])
    put(img, 22, 22, pv[2])

    # Front face of violet clay block (y = 25..29)
    fill_rect(img, 5, 25, 26, 29, pv[1])
    fill_rect(img, 5, 25, 19, 27, pv[2])  # lit left side of front face
    fill_rect(img, 20, 27, 26, 29, ink[2])  # shaded bottom-right of front face
    # Carved horizontal clay groove on front face
    fill_rect(img, 7, 27, 24, 27, ink[1])
    fill_rect(img, 7, 28, 17, 28, pv[2])

    # Dark sockets on top plane where the two ivory wishbone tips are planted!
    # Left tip planted at (9, 22), Right tip planted at (22, 22)
    fill_ellipse(img, 9.5, 22.5, 3.2, 1.5, ink[0])
    fill_ellipse(img, 22.5, 22.5, 3.2, 1.5, ink[0])
    # Pushed-up clay lip around sockets
    for sx in [8, 9, 10, 11]:
        put(img, sx, 24, pv[4])
    for sx in [21, 22, 23, 24]:
        put(img, sx, 24, pv[3])

    # Giant ivory wishbone arch standing upright from planted tips (9.5, 22) and (22.5, 22) up to crown (16, 5)
    # Plus upper central wishbone crest knob rising at crown (16, 2..5)!
    # Let's define smooth wishbone centerline curves for left and right prongs:
    left_pts = []
    right_pts = []
    for i in range(31):
        t = i / 30.0  # 0 at bottom planted tip (y=22), 1 at crown arch (y=6)
        y = 22.0 - 16.0 * (t ** 0.82)
        # Bowed outward wishbone curve! Starts at dx=6.5, bows out to dx=8.2 around t=0.45, meets at dx=0 at t=1
        bow = math.sin(t * math.pi) * 2.3
        dx = 6.5 * (1.0 - t ** 1.35) + bow * (1.0 - t * 0.4)
        rad = 2.0 + 0.55 * math.sin(t * math.pi)
        left_pts.append((15.8 - dx, y, rad))
        right_pts.append((16.2 + dx, y, rad))

    # Wishbone flat top-crest flange (the classic furcula paddle at the very top center, y=2..6, x=14..18)
    # Pass 1: Ivory outline (cream[0])
    for pts in (left_pts, right_pts):
        for cx, cy, r in pts:
            fill_ellipse(img, cx, cy, r + 0.95, r + 0.85, cr[0])
    # Top crown crest outline
    fill_ellipse(img, 16.0, 4.0, 3.2, 2.6, cr[0])

    # Re-clean bottom of sockets so tips cleanly sink into the clay top plane (don't spill over y>=24)
    for x in range(6, 14):
        put(img, x, 23, ink[0] if 7 <= x <= 11 else pv[3])
        put(img, x, 24, cc[3])
    for x in range(19, 26):
        put(img, x, 23, ink[0] if 20 <= x <= 24 else pv[3])
        put(img, x, 24, pv[4])

    # Pass 2: Shaded 3D ivory bone volume (cream[2]..cream[6])
    # Top-left lighting + 3/4 top thickness visible along top edges of arch and crown paddle
    for is_left, pts in [(True, left_pts), (False, right_pts)]:
        for idx, (cx, cy, r) in enumerate(pts):
            for dy in range(int(-r - 1), int(r + 2)):
                for dx in range(int(-r - 1), int(r + 2)):
                    if (dx * dx + dy * dy) <= r * r:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        if py >= 23:
                            continue
                        # Shading across bone cross-section (top-left bright, bottom-right shaded)
                        light_val = -dx * 0.65 - dy * 0.75
                        if light_val > 0.85:
                            col = cr[6]
                        elif light_val > 0.15:
                            col = cr[5]
                        elif light_val > -0.55:
                            col = cr[4]
                        else:
                            col = cr[3] if is_left else cr[2]
                        put(img, px, py, col)

    # Crown furcula crest shading (showing distinct 3/4 top plane at y=2..3, front face y=4..6)
    for y in range(2, 7):
        for x in range(14, 19):
            if ((x - 16.0) / 2.3) ** 2 + ((y - 4.2) / 2.0) ** 2 <= 1.0:
                if y <= 3:
                    col = cr[6] if x <= 16 else cr[5]
                elif y == 4:
                    col = cr[5] if x <= 16 else cr[4]
                else:
                    col = cr[4] if x <= 16 else cr[3]
                put(img, x, y, col)

    # Wide red ribbon knotted around its rounded crown!
    # Rounded crown sits around (16, 6..10).
    # Ribbon wraps over the crown (x=12..20, y=5..9), with a plump central knot at (16, 7..9),
    # wide bow loops flaring left (x=9..13, y=6..10) and right (x=19..23, y=6..10),
    # and two wide red ribbon tails draping downward inside/over the wishbone arch (y=10..17)!

    # 1. Hanging ribbon tails (drawn behind the knot, draping down into center space x=13..19, y=9..17)
    # Left ribbon tail: (14, 9) -> (12, 16)
    for step in range(8):
        ty = 9 + step
        tx = 14 - (step // 3)
        fill_rect(img, tx - 1, ty, tx + 2, ty, rd[0])
        put(img, tx, ty, rd[4] if step < 5 else rd[3])
        put(img, tx + 1, ty, rd[3] if step < 5 else rd[2])
    # Forked swallowtail bottom on left ribbon (y=16..17)
    put(img, 12, 17, rd[0])
    put(img, 14, 17, rd[0])
    put(img, 13, 16, cr[0] if img.getpixel((13, 16))[3] == 255 else (0, 0, 0, 0))
    put(img, 13, 16, (0, 0, 0, 0))  # clean notch inside arch opening

    # Right ribbon tail: (17, 9) -> (19, 17)
    for step in range(9):
        ty = 9 + step
        tx = 17 + (step // 4)
        fill_rect(img, tx - 1, ty, tx + 2, ty, rd[0])
        put(img, tx, ty, rd[3] if step < 6 else rd[2])
        put(img, tx + 1, ty, rd[2] if step < 6 else rd[1])
    put(img, 19, 17, (0, 0, 0, 0))  # notch

    # 2. Wide ribbon band wrapped tightly around the rounded crown (x=11..21, y=5..9)
    fill_ellipse(img, 16.0, 7.2, 5.2, 2.6, rd[0])
    # Left & Right flared bow loops
    fill_ellipse(img, 10.8, 7.5, 3.0, 2.5, rd[0])
    fill_ellipse(img, 21.2, 7.5, 3.0, 2.5, rd[0])

    # Fill left bow loop (top plane bright red[5]/red[4], front fold red[3], inner crease red[1])
    for y in range(6, 10):
        for x in range(9, 14):
            if ((x - 10.8) / 2.2) ** 2 + ((y - 7.5) / 1.8) ** 2 <= 1.05:
                if y == 6:
                    col = rd[5]
                elif y == 7:
                    col = rd[1] if x in (11, 12) else rd[4]
                else:
                    col = rd[3] if x <= 10 else rd[2]
                put(img, x, y, col)

    # Fill right bow loop
    for y in range(6, 10):
        for x in range(19, 24):
            if ((x - 21.2) / 2.2) ** 2 + ((y - 7.5) / 1.8) ** 2 <= 1.05:
                if y == 6:
                    col = rd[4]
                elif y == 7:
                    col = rd[1] if x in (20, 21) else rd[3]
                else:
                    col = rd[2] if x <= 21 else rd[1]
                put(img, x, y, col)

    # Fill wide crown wrap & central plump knot (x=13..19, y=5..9)
    fill_rect(img, 13, 5, 19, 9, rd[0])
    # Wrap bands flanking the knot
    for y in range(6, 9):
        put(img, 13, y, rd[4] if y == 6 else rd[3])
        put(img, 19, y, rd[3] if y == 6 else rd[2])
    # Central knot box (x=14..18, y=5..9) with top 3/4 plane at y=5..6 and front face y=7..8
    fill_rect(img, 14, 5, 18, 9, rd[0])
    fill_rect(img, 15, 5, 17, 5, rd[0])
    # Knot interior shading
    fill_rect(img, 15, 6, 17, 6, rd[5])  # top plane of knot!
    put(img, 17, 6, rd[4])
    fill_rect(img, 15, 7, 17, 8, rd[3])  # front of knot
    put(img, 15, 7, rd[4])
    put(img, 17, 8, rd[2])

    # Ensure top ivory tip of crown peeks cleanly above the ribbon at y=2..4!
    for x in range(15, 18):
        put(img, x, 2, cr[0])
        put(img, x, 3, cr[6] if x <= 16 else cr[5])
        put(img, x, 4, cr[5] if x <= 16 else cr[4])
    put(img, 14, 3, cr[0])
    put(img, 18, 3, cr[0])
    put(img, 14, 4, cr[0])
    put(img, 18, 4, cr[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-moon-phase-abacus": draw_moon_phase_abacus(),
        "fa-stargazer-telescope": draw_stargazer_telescope(),
        "fa-wishbone-shrine": draw_wishbone_shrine(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()