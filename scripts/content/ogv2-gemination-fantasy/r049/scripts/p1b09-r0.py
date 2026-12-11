import sys
import os
import math
import random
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h, alpha=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for cols in PAL.values() for c in cols}

def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)

def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)

def ellipse_fill(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                put(img, x, y, col)

def line_thick(img, x0, y0, x1, y1, r, col):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        for dy in range(int(-r - 1), int(r + 2)):
            for dx in range(int(-r - 1), int(r + 2)):
                if dx * dx + dy * dy <= r * r + 0.25:
                    put(img, int(round(cx + dx)), int(round(cy + dy)), col)

def validate_and_save(img, out_dir, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: Off-palette RGB {(r,g,b)} at ({x},{y})")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


def draw_brass_dolphin_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    brass = PAL["yellow"]
    ash = PAL["asphalt"]

    # Contact shadow under square plinth and projecting snout
    ellipse_fill(img, 16, 28, 12, 3, ash[0])
    rect(img, 6, 27, 26, 29, ash[0])
    ellipse_fill(img, 16, 29, 10, 2, ash[1])

    # Dark square plinth in strict 3/4 top-down view
    # Top plane: y=18..22 (5px high), Front face: y=23..28 (6px high)
    # Stepped base foot: x=6..25, y=26..28
    rect(img, 6, 26, 25, 28, kuro[0])
    rect(img, 7, 26, 24, 27, kuro[2])
    rect(img, 7, 26, 15, 26, kuro[3])
    put(img, 7, 26, kuro[4])

    # Main plinth block: x=7..24, y=18..26
    rect(img, 7, 18, 24, 26, kuro[0])
    # Top plane (y=19..22)
    rect(img, 8, 19, 23, 22, kuro[3])
    rect(img, 8, 19, 22, 19, kuro[4])
    rect(img, 8, 19, 8, 22, kuro[4])
    put(img, 8, 19, kuro[5])
    # Cast shadow on plinth top from dolphin body
    rect(img, 12, 20, 21, 22, kuro[1])
    rect(img, 14, 19, 21, 20, kuro[2])

    # Front border bevel (y=23) & Front vertical face (y=24..25)
    rect(img, 8, 23, 23, 23, kuro[4])
    rect(img, 18, 23, 23, 23, kuro[3])
    rect(img, 8, 24, 23, 25, kuro[2])
    rect(img, 16, 24, 23, 25, kuro[1])
    # Brass plaque on front face of plinth
    rect(img, 12, 24, 19, 25, brass[0])
    rect(img, 13, 24, 18, 25, brass[2])
    put(img, 13, 24, brass[4])
    put(img, 14, 24, brass[3])

    # Brass mounting pedestal / tail anchor at back of plinth top (x=17..22, y=18..20)
    rect(img, 16, 18, 22, 20, brass[0])
    rect(img, 17, 19, 21, 19, brass[2])
    put(img, 17, 18, brass[3])

    # Forked tail flukes fixed to the back of the plinth (high-back x=15..25, y=14..19)
    # Left fluke (sweeping back-left)
    fluke_pts = [
        (15, 15), (16, 15), (14, 16), (15, 16), (16, 16), (17, 16),
        (15, 17), (16, 17), (17, 17), (18, 17),
        # Right fluke (sweeping back-right)
        (22, 14), (23, 14), (24, 14),
        (21, 15), (22, 15), (23, 15), (24, 15), (25, 15),
        (20, 16), (21, 16), (22, 16), (23, 16),
        (19, 17), (20, 17), (21, 17),
        # Tail stock joining plinth
        (17, 18), (18, 18), (19, 18), (20, 18),
        (18, 19), (19, 19)
    ]

    # Curved dolphin body mask: curves upward from tail at back (19,18) -> up-right arch (21,11) -> top crest (16,5) -> diving head (10,11) -> snout projecting over front (7,18..21)
    dolphin_mask = set()
    for (fx, fy) in fluke_pts:
        dolphin_mask.add((fx, fy))

    # Spine curve control samples (x, y, radius)
    spine = [
        (19.0, 18.0, 1.8),
        (20.5, 16.0, 2.0),
        (21.5, 13.5, 2.3),
        (21.5, 10.8, 2.7),
        (20.2,  8.5, 3.1),
        (18.0,  6.8, 3.4),
        (15.5,  6.2, 3.6),
        (13.0,  6.8, 3.6),
        (11.0,  8.5, 3.5),
        ( 9.8, 10.8, 3.3),
        ( 9.5, 13.2, 3.0),
        ( 9.8, 15.2, 2.4),  # melon / forehead projecting forward over front edge
    ]
    for i in range(len(spine) - 1):
        x0, y0, r0 = spine[i]
        x1, y1, r1 = spine[i + 1]
        for s in range(12):
            t = s / 11.0
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            cr = r0 + (r1 - r0) * t
            for py in range(int(cy - cr - 2), int(cy + cr + 3)):
                for px_i in range(int(cx - cr - 2), int(cx + cr + 3)):
                    if (px_i - cx) ** 2 + (py - cy) ** 2 <= cr * cr:
                        dolphin_mask.add((px_i, py))

    # Dorsal fin curving up-back at top arch
    dorsal = [
        (17, 2), (18, 2),
        (16, 3), (17, 3), (18, 3), (19, 3),
        (15, 4), (16, 4), (17, 4), (18, 4),
        (15, 5), (16, 5), (17, 5),
    ]
    for pt in dorsal:
        dolphin_mask.add(pt)

    # Snout / rostrum projecting forward & downward over front edge of plinth (plinth front top is y=22, snout hangs at x=5..10, y=17..22)
    rostrum = [
        (7, 16), (8, 16), (9, 16), (10, 16),
        (6, 17), (7, 17), (8, 17), (9, 17), (10, 17),
        (5, 18), (6, 18), (7, 18), (8, 18), (9, 18),
        (5, 19), (6, 19), (7, 19), (8, 19),
        (6, 20), (7, 20)
    ]
    for pt in rostrum:
        dolphin_mask.add(pt)

    # Pectoral flippers (foreground right-side flipper swept back, and hint of far left flipper)
    flipper_near = [
        (13, 14), (14, 14), (15, 14),
        (14, 15), (15, 15), (16, 15), (17, 15),
        (15, 16), (16, 16), (17, 16), (18, 16),
        (17, 17), (18, 17)
    ]
    flipper_far = [
        (6, 13), (7, 13),
        (5, 14), (6, 14), (7, 14),
        (5, 15), (6, 15)
    ]
    for pt in flipper_near + flipper_far:
        dolphin_mask.add(pt)

    # Support strut connecting belly subtly to center of plinth for sturdy statue look
    strut = [(14, 16), (15, 16), (14, 17), (15, 17), (14, 18), (15, 18), (14, 19), (15, 19)]

    for (sx, sy) in strut:
        put(img, sx, sy, brass[0])
    put(img, 14, 17, brass[1])
    put(img, 14, 18, brass[1])

    # Render dolphin silhouette with outline in brass[0] and rich metallic shading (brass[1..5])
    # First identify boundary vs interior
    interior = set()
    for (x, y) in dolphin_mask:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if all(n in dolphin_mask for n in neighbors):
            interior.add((x, y))

    for (x, y) in dolphin_mask:
        if (x, y) not in interior:
            put(img, x, y, brass[0])
        else:
            # Directional top-left polished metallic brass lighting
            # Compute local normal estimate via distance to top-left boundary vs bottom-right
            tl_open = ((x - 1, y) not in interior) or ((x, y - 1) not in interior)
            br_open = ((x + 1, y) not in interior) or ((x, y + 1) not in interior)
            tl2_open = ((x - 2, y - 1) not in dolphin_mask) or ((x - 1, y - 2) not in dolphin_mask)

            if br_open and not tl_open:
                col = brass[1]
            elif tl_open:
                col = brass[4]
            elif tl2_open:
                col = brass[3]
            else:
                col = brass[2]

            # Specular polished brass gleam along upper arch & forehead
            if 9 <= x <= 17 and 5 <= y <= 10 and (y <= 8 or x <= 12):
                if tl_open or (x + y) % 5 != 0:
                    col = brass[4]
            if (x, y) in [(12, 6), (13, 6), (14, 6), (11, 7), (12, 7), (10, 8), (10, 9), (9, 11), (8, 16), (7, 17)]:
                col = brass[5]
            # Underside belly core shadow & reflected bounce light
            if 12 <= x <= 19 and 10 <= y <= 14 and (x + y >= 24):
                col = brass[1]
            put(img, x, y, col)

    # Crisp details: fluke highlights, pectoral fin crease, eye, mouth line
    put(img, 15, 16, brass[3])
    put(img, 22, 15, brass[4])
    put(img, 23, 15, brass[3])
    put(img, 17, 3, brass[4])
    # Near flipper definition (separated from torso by dark crease above it)
    put(img, 13, 13, brass[1])
    put(img, 14, 13, brass[0])
    put(img, 15, 14, brass[3])
    put(img, 16, 15, brass[4])
    put(img, 17, 16, brass[2])
    # Eye & smiling brass beak crease
    put(img, 9, 14, brass[0])
    put(img, 10, 14, brass[5])  # eye glint
    put(img, 6, 18, brass[4])
    put(img, 7, 18, brass[3])
    put(img, 7, 19, brass[1])
    put(img, 8, 18, brass[0])   # mouth line

    return img


def draw_coconut_shell_maracas():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ash = PAL["asphalt"]
    dwood = PAL["darkwood"]
    coconut = PAL["cha"]
    cream = PAL["cream"]
    red = PAL["red"]
    yellow = PAL["yellow"]

    # Contact shadow under low forked stand and crossed front handles
    ellipse_fill(img, 16, 27, 13, 3, ash[0])
    ellipse_fill(img, 16, 28, 10, 2, ash[1])

    # Low forked wooden stand (back cradle supporting shells + low base rail)
    # Stand base plate in 3/4 view (y=22..27, x=5..26)
    rect(img, 6, 22, 25, 26, dwood[0])
    # Top surface of stand base (y=23..24)
    rect(img, 7, 23, 24, 24, dwood[4])
    rect(img, 7, 23, 16, 23, dwood[5])
    # Shadow inside stand base
    rect(img, 10, 23, 21, 24, dwood[2])
    # Front face of stand base (y=25..26)
    rect(img, 7, 25, 24, 25, dwood[3])
    rect(img, 16, 25, 24, 25, dwood[2])
    rect(img, 7, 26, 24, 26, dwood[0])
    # Little wooden feet at corners
    rect(img, 6, 26, 9, 27, dwood[0])
    put(img, 7, 26, dwood[2])
    rect(img, 22, 26, 25, 27, dwood[0])
    put(img, 23, 26, dwood[1])

    # Back upright posts for shells (left & right cradles at y=16..23)
    for bx in (7, 23):
        rect(img, bx, 16, bx + 2, 23, dwood[0])
        rect(img, bx + 1, 17, bx + 1, 22, dwood[3])
        put(img, bx + 1, 16, dwood[4])

    # Helper to draw a large round striped coconut shell at (cx, cy, r)
    # Shells sit high at the back: Left shell at (9.5, 11.0, r=7.2), Right shell at (22.0, 11.0, r=7.2)
    def draw_coconut(cx, cy, r, tilt_dir):
        mask = set()
        for y in range(int(cy - r - 2), int(cy + r + 3)):
            for x in range(int(cx - r - 2), int(cx + r + 3)):
                # Slightly oblate/egg coconut shape
                dx = (x - cx) / r
                dy = (y - cy) / (r * 0.96)
                if dx * dx + dy * dy <= 1.0:
                    mask.add((x, y))

        interior = set()
        for (x, y) in mask:
            if all((x + ox, y + oy) in mask for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]):
                interior.add((x, y))

        for (x, y) in mask:
            if (x, y) not in interior:
                put(img, x, y, coconut[0])
                continue

            # Spherical normal lighting from top-left (-0.55, -0.65, 0.52)
            nx = (x - cx) / r
            ny = (y - cy) / r
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            dot = -0.55 * nx - 0.65 * ny + 0.55 * nz  # -1..1

            # Equator tilted Decorative Stripes carved/painted around coconut shell!
            # Band coordinate along axis pointing toward handle (down-center-front)
            band_v = (x - cx) * (-0.35 * tilt_dir) + (y - cy) * 0.92
            is_cream_stripe = (-2.3 <= band_v <= -0.9) or (1.1 <= band_v <= 2.4)
            is_red_center_stripe = (-0.8 <= band_v <= 1.0)

            if is_cream_stripe:
                if dot > 0.58:
                    col = cream[5]
                elif dot > 0.25:
                    col = cream[4]
                elif dot > -0.1:
                    col = cream[3]
                else:
                    col = cream[1]
            elif is_red_center_stripe:
                # Zig-zag / dot motif inside festive center band
                zig = ((x + y) % 3 == 0)
                if zig:
                    col = yellow[4] if dot > 0.2 else yellow[2]
                else:
                    if dot > 0.5:
                        col = red[4]
                    elif dot > 0.15:
                        col = red[3]
                    else:
                        col = red[1]
            else:
                # Fibrous polished coconut shell brown
                if dot > 0.72:
                    col = coconut[6]
                elif dot > 0.45:
                    col = coconut[5]
                elif dot > 0.15:
                    col = coconut[4]
                elif dot > -0.15:
                    col = coconut[3]
                else:
                    col = coconut[1]
                # Subtle coconut grain speckle
                if ((x * 7 + y * 13) % 11 == 0) and dot < 0.55:
                    col = coconut[2] if dot > 0 else coconut[1]

            put(img, x, y, col)

    # Draw both large round striped shells high at the back
    draw_coconut(9.5, 10.5, 7.2, -1)   # Left shell (tilted toward bottom-right)
    draw_coconut(22.0, 10.5, 7.2, 1)   # Right shell (tilted toward bottom-left)

    # Brass/gold ferrules (collars) where handles join the front-bottom of each coconut shell
    def draw_collar(cx, cy):
        for dy in range(-1, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    col = yellow[0] if (abs(dx) == 2 or dy == 2) else (yellow[4] if dx <= 0 and dy <= 0 else yellow[2])
                    put(img, cx + dx, cy + dy, col)

    draw_collar(12, 16)
    draw_collar(19, 16)

    # Front low forked rest prongs (cradling the crossed handles at x=9..11 and x=20..22, y=19..25)
    def draw_fork_prong(fx):
        # Left tine and right tine of U-fork
        rect(img, fx - 2, 19, fx + 2, 24, dwood[0])
        rect(img, fx - 1, 19, fx - 1, 21, dwood[4])
        rect(img, fx + 1, 19, fx + 1, 21, dwood[3])
        rect(img, fx - 1, 22, fx + 1, 23, dwood[3])
        put(img, fx - 2, 18, dwood[0])
        put(img, fx - 1, 18, dwood[5])
        put(img, fx + 1, 18, dwood[4])
        put(img, fx + 2, 18, dwood[0])

    # Draw back halves of front fork tines first so handles sit *in* the forks
    for fx in (10, 21):
        rect(img, fx - 1, 20, fx + 1, 24, dwood[0])
        put(img, fx, 21, dwood[2])

    # Thick red handles crossing over the front!
    # Handle 1 (underneath at cross): from right coconut collar (19, 17) down-left across front to (6, 26)
    # Handle 2 (on top at cross): from left coconut collar (12, 17) down-right across front to (25, 26)
    def draw_red_handle(x0, y0, x1, y1):
        h_mask = set()
        steps = 36
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            # Slight bulbous pommel flare toward tip (t > 0.75)
            rad = 2.0 + (0.65 * math.sin((t - 0.7) * math.pi) if t > 0.7 else 0.0)
            for py in range(int(cy - rad - 2), int(cy + rad + 3)):
                for px_i in range(int(cx - rad - 2), int(cx + rad + 3)):
                    if (px_i - cx) ** 2 + (py - cy) ** 2 <= rad * rad:
                        h_mask.add((px_i, py))

        # Vector perpendicular to handle axis for cylindrical shading
        vx = x1 - x0
        vy = y1 - y0
        vlen = math.hypot(vx, vy)
        # Normal pointing top-left-ish across cylinder
        nx_u = -vy / vlen
        ny_u = vx / vlen
        if nx_u + ny_u > 0:
            nx_u, ny_u = -nx_u, -ny_u

        h_int = {p for p in h_mask if all((p[0] + ox, p[1] + oy) in h_mask for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])}
        for (x, y) in h_mask:
            if (x, y) not in h_int:
                put(img, x, y, red[0])
            else:
                # Project point offset from centerline onto top-left cylinder normal
                # Closest t along segment
                t_proj = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / (vlen * vlen)))
                cx = x0 + vx * t_proj
                cy = y0 + vy * t_proj
                off = (x - cx) * nx_u + (y - cy) * ny_u
                if off > 0.7:
                    col = red[5]
                elif off > 0.1:
                    col = red[4]
                elif off > -0.6:
                    col = red[3]
                else:
                    col = red[1]
                # Decorative yellow ring near pommel end
                if 0.76 <= t_proj <= 0.84:
                    col = yellow[4] if off > 0.1 else yellow[2]
                put(img, x, y, col)

    # First handle (right shell -> front-left)
    draw_red_handle(19.0, 16.8, 6.0, 25.5)
    # Second handle crossing cleanly OVER the first handle (left shell -> front-right)
    draw_red_handle(12.5, 16.8, 25.5, 25.5)

    # Foreground outer prongs of the low forked stand wrapping up in front of handles slightly at outer edges
    # Left fork outer tine at x=8..9, y=19..22 (behind handle tip or cradling it)
    for fx, side in [(8, -1), (23, 1)]:
        put(img, fx, 19, dwood[0])
        put(img, fx, 20, dwood[4] if side < 0 else dwood[3])
        put(img, fx, 21, dwood[3] if side < 0 else dwood[2])
        put(img, fx, 22, dwood[0])
        put(img, fx + side, 19, dwood[0])
        put(img, fx + side, 20, dwood[0])

    return img


def draw_galley_pie_safe():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ash = PAL["asphalt"]
    teal = PAL["teal"]
    dwood = PAL["darkwood"]
    wood = PAL["wood"]
    brass = PAL["yellow"]
    crust = PAL["orange"]
    pie_hi = PAL["cream"]
    tin = PAL["steel"]
    glass = PAL["glass"]

    # Contact shadow under cupboard legs and swung-out porthole side
    rect(img, 3, 43, 25, 45, ash[0])
    ellipse_fill(img, 14, 44, 12, 2, ash[0])
    rect(img, 5, 44, 22, 45, ash[1])
    # Slight ambient shadow under open heavy brass porthole on right
    ellipse_fill(img, 26, 44, 3, 1, ash[0])

    # Cupboard dimensions (shifted slightly left x=2..23 so swung-out brass porthole fits cleanly at x=22..30!)
    # Total object height: y=4..44 (41 px).
    # Top plane: y=4..14 (11 px = ~27% of height, strict 3/4 top-down!).
    # Front cabinet body: y=15..39 (25 px).
    # Short legs: y=40..44 (5 px).

    # Back-left & back-right short legs peek slightly or front two sturdy short teal legs:
    # Front-left leg (x=3..6, y=39..44)
    rect(img, 3, 39, 6, 44, teal[0])
    rect(img, 4, 40, 5, 43, teal[2])
    rect(img, 4, 40, 4, 43, teal[3])
    # Brass foot cap
    rect(img, 4, 43, 5, 43, brass[2])

    # Front-right leg (x=19..22, y=39..44)
    rect(img, 19, 39, 22, 44, teal[0])
    rect(img, 20, 40, 21, 43, teal[1])
    rect(img, 20, 40, 20, 42, teal[2])
    rect(img, 20, 43, 21, 43, brass[1])

    # Top plane of teal galley cupboard (x=2..23, y=4..14) with raised galley sea-rail lip!
    rect(img, 2, 4, 23, 14, teal[0])
    # Inner flat top deck (x=3..22, y=5..13)
    rect(img, 3, 5, 22, 13, teal[4])
    # Top plank seams (horizontal galley tongue-and-groove lines)
    for py in (8, 11):
        rect(img, 3, py, 22, py, teal[3])
    # Top-left bright highlight along galley rim and left lip
    rect(img, 3, 5, 21, 5, teal[5])
    rect(img, 3, 5, 3, 13, teal[5])
    # Right side of top deck slightly shaded
    rect(img, 19, 6, 22, 13, teal[3])
    # Front bevel lip of top overhang (x=2..23, y=14..15)
    rect(img, 2, 14, 23, 15, teal[0])
    rect(img, 3, 14, 22, 14, teal[5])
    rect(img, 17, 14, 22, 14, teal[4])
    # Brass corner brackets on galley top corners
    for (bx, by) in [(3, 5), (21, 5), (3, 13), (21, 13)]:
        put(img, bx, by, brass[4] if bx < 10 else brass[2])
        put(img, bx + (1 if bx < 10 else -1), by, brass[3] if bx < 10 else brass[1])

    # Main Front Face of Teal Cupboard (x=3..22, y=15..39)
    rect(img, 3, 15, 22, 39, teal[0])
    # Base teal fill on front face
    rect(img, 4, 16, 21, 38, teal[2])
    # Left stiles brighter (top-left light), right stiles darker
    rect(img, 4, 16, 6, 38, teal[3])
    rect(img, 4, 16, 4, 38, teal[4])
    rect(img, 19, 16, 21, 38, teal[1])
    # Under-top overhang cast shadow at y=16
    rect(img, 4, 16, 21, 16, teal[1])
    # Bottom rail detail & recessed decorative groove
    rect(img, 5, 37, 20, 38, teal[1])
    rect(img, 5, 37, 14, 37, teal[3])
    # Little brass air vents at top corners of cupboard front
    for vx in (5, 6):
        put(img, vx, 18, teal[0])
        put(img, vx, 35, teal[0])

    # Circular Porthole Opening in Front of Cupboard!
    # Center: (12.5, 27.0), Outer brass flange radius = 8.2, Inner dark cabinet opening radius = 6.6
    ocx, ocy = 12.5, 27.0

    # Recessed brass porthole mounting flange (bolted ring fixed to cupboard around opening)
    for y in range(17, 38):
        for x in range(4, 22):
            dist = math.hypot(x - ocx, y - ocy)
            if 6.6 < dist <= 8.3:
                if dist > 7.6 or abs(dist - 6.8) < 0.35:
                    put(img, x, y, brass[0])
                else:
                    # Top-left lit brass bezel ring
                    ang = (x - ocx) + (y - ocy)
                    if ang < -3.0:
                        put(img, x, y, brass[4])
                    elif ang < 2.0:
                        put(img, x, y, brass[3])
                    else:
                        put(img, x, y, brass[1])
            elif dist <= 6.6:
                # Deep dark wooden cabinet interior
                put(img, x, y, dwood[0] if (y < 22 or x < 9) else dwood[1])

    # Back wall vertical wood slats inside cabinet cavity (subtle depth)
    for y in range(20, 34):
        for x in range(6, 19):
            if math.hypot(x - ocx, y - ocy) <= 6.3:
                col = dwood[2] if (x % 3 != 0) else dwood[1]
                # Deeper shadow near top and left under circular rim
                if y <= 22 or x <= 8:
                    col = dwood[0] if (x % 3 == 0) else dwood[1]
                put(img, x, y, col)

    # TWO SEPARATE SHELVES inside the porthole opening with TWO GOLDEN PIES stacked on separate shelves!
    # Upper shelf at y=26, Lower shelf at y=32 (clipped cleanly inside circular aperture dist <= 6.3)
    def clip_put(x, y, col, max_r=6.3):
        if math.hypot(x - ocx, y - ocy) <= max_r:
            put(img, x, y, col)

    # Draw shelves (upper shelf y=26..27, lower shelf y=32..33)
    for sy in (26, 32):
        for x in range(6, 20):
            clip_put(x, sy, wood[4] if x < 14 else wood[3])
            clip_put(x, sy + 1, wood[1])

    # Helper to draw a golden baked pie in a sloped metal pie tin on a shelf
    def draw_golden_pie(pcx, shelf_y):
        # Pie tin base resting on shelf_y (y = shelf_y - 1)
        for dx in range(-4, 5):
            clip_put(pcx + dx, shelf_y - 1, tin[2] if dx > 0 else tin[4])
        # Flared tin rim (y = shelf_y - 2)
        for dx in range(-5, 6):
            clip_put(pcx + dx, shelf_y - 2, tin[1] if dx > 2 else (tin[5] if dx < -1 else tin[3]))

        # Crimped golden pie crust edge & domed lattice/vented golden top (3/4 top-down ellipse!)
        # Rim of crust at y = shelf_y - 3 (x from pcx-5 to pcx+5)
        for dx in range(-5, 6):
            # Scalloped golden crust wave
            c_col = crust[4] if (dx % 2 == 0 and dx <= 1) else (crust[3] if dx <= 2 else crust[2])
            if dx == -5 or dx == 5:
                c_col = crust[1]
            elif dx == -3:
                c_col = crust[5]
            clip_put(pcx + dx, shelf_y - 3, c_col)

        # Domed golden pie top plane (y = shelf_y - 4 and shelf_y - 5)
        for dx in range(-4, 5):
            c_col = crust[4] if dx <= 1 else crust[3]
            if dx in (-2, 0) and True:
                c_col = crust[5]  # flaky golden crust shine
            if dx == 1:
                c_col = crust[1]  # steam vent slit!
            clip_put(pcx + dx, shelf_y - 4, c_col)

        for dx in range(-3, 4):
            c_col = pie_hi[5] if dx == -1 else (crust[5] if dx <= 0 else crust[4])
            if dx == -1:
                c_col = crust[5]
            if dx == 0:
                c_col = crust[1]  # second steam vent / lattice cross
            clip_put(pcx + dx, shelf_y - 5, c_col)
        # Tiny bright golden-cream highlight dot on top-left of dome
        clip_put(pcx - 2, shelf_y - 4, pie_hi[5])

    # Upper Golden Pie (resting on upper shelf y=26 -> occupies y=21..25)
    draw_golden_pie(12, 26)
    # Lower Golden Pie (resting on lower shelf y=32 -> occupies y=27..31)
    draw_golden_pie(13, 32)

    # Re-enforce inner dark brass rim crisp 1px ring at dist ~ 6.5 so pies sit cleanly behind porthole frame
    for y in range(19, 36):
        for x in range(5, 21):
            dist = math.hypot(x - ocx, y - ocy)
            if 6.25 < dist <= 6.75:
                put(img, x, y, brass[0])

    # Rivets around fixed porthole flange on cupboard front
    for rx, ry in [(12, 19), (13, 35), (5, 27), (8, 21), (8, 33), (17, 21), (17, 33)]:
        put(img, rx, ry, brass[5] if rx <= 12 else brass[3])

    # Left brass latch receiver clip (where swung-out door latches when closed)
    rect(img, 3, 26, 5, 28, brass[0])
    put(img, 4, 27, brass[4])

    # Heavy Brass Hinges on Right Edge of Porthole Flange (x=20..23, y=22..24 and y=30..32)
    for hy in (22, 30):
        rect(img, 19, hy, 23, hy + 2, brass[0])
        rect(img, 20, hy + 1, 22, hy + 1, brass[3])
        put(img, 20, hy + 1, brass[5])

    # SWUNG-OUT BRASS PORTHOLE DOOR to the right side!
    # Seen foreshortened in 3/4 view (ellipse centered at x=26.0, y=27.0, rx=4.2, ry=7.8)
    dcx, dcy = 26.2, 27.0
    rx_out, ry_out = 4.3, 7.8
    rx_in, ry_in = 2.4, 5.2

    # Back thickness rim of the open brass door (shifted 1px left for solid cast-brass thickness)
    for y in range(18, 36):
        for x in range(21, 31):
            d_back = ((x - (dcx - 1.0)) / rx_out) ** 2 + ((y - dcy) / ry_out) ** 2
            if d_back <= 1.0:
                put(img, x, y, brass[0])

    # Front face of swung-out brass porthole ring + glazed glass pane
    door_mask = set()
    glass_mask = set()
    for y in range(18, 36):
        for x in range(21, 32):
            d_o = ((x - dcx) / rx_out) ** 2 + ((y - dcy) / ry_out) ** 2
            d_i = ((x - (dcx + 0.2)) / rx_in) ** 2 + ((y - dcy) / ry_in) ** 2
            if d_o <= 1.0:
                if d_i <= 1.0:
                    glass_mask.add((x, y))
                else:
                    door_mask.add((x, y))

    # Shade the brass porthole door ring
    for (x, y) in door_mask:
        # Outline check
        is_edge = any(
            ((x + ox, y + oy) not in door_mask and (x + ox, y + oy) not in glass_mask)
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        is_inner_edge = any((x + ox, y + oy) in glass_mask for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge or is_inner_edge:
            # Keep top-left inner bevel bright, outer edge dark brass[0]
            if is_edge:
                put(img, x, y, brass[0])
            else:
                put(img, x, y, brass[1] if (x < dcx or y < dcy) else brass[4])
        else:
            ang = (x - dcx) * 1.2 + (y - dcy) * 0.7
            if ang < -3.0:
                col = brass[5]
            elif ang < 0.5:
                col = brass[4]
            elif ang < 4.0:
                col = brass[3]
            else:
                col = brass[2]
            put(img, x, y, col)

    # Shade the thick marine porthole glass inside the swung-out frame (with diagonal sky reflection!)
    for (x, y) in glass_mask:
        diag = (x - 26) + (y - 27) * 0.5
        if -1.8 <= diag <= -0.6:
            col = glass[6]  # crisp specular glass gleam
        elif -3.0 <= diag <= 0.8:
            col = glass[5]
        elif y < 27:
            col = glass[4]
        else:
            col = glass[3]
        put(img, x, y, col)

    # Projecting brass dog-latch handle sticking out on far right edge of open porthole (x=30..31, y=26..28)
    rect(img, 29, 26, 31, 28, brass[0])
    put(img, 30, 27, brass[4])
    put(img, 29, 27, brass[5])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    random.seed(42)

    sprites = {
        "fa-brass-dolphin-statue": draw_brass_dolphin_statue(),
        "fa-coconut-shell-maracas": draw_coconut_shell_maracas(),
        "fa-galley-pie-safe": draw_galley_pie_safe(),
    }

    expected_sizes = {
        "fa-brass-dolphin-statue": (32, 32),
        "fa-coconut-shell-maracas": (32, 32),
        "fa-galley-pie-safe": (32, 48),
    }

    for sprite_id, img in sprites.items():
        if img.size != expected_sizes[sprite_id]:
            raise ValueError(f"{sprite_id}: Expected size {expected_sizes[sprite_id]}, got {img.size}")
        validate_and_save(img, out_dir, sprite_id)


if __name__ == "__main__":
    main()