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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def validate_image(img, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB ({r},{g},{b}) at ({x},{y})")


def draw_hunters_cap_bench():
    """
    48x32 px. Green felt hunting cap with one long barred feather rests on the end of an oak bench,
    whose thick seat projects over two splayed slab legs.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    w = PAL["wood"]       # 7 shades: 0..6
    c = PAL["cedar"]      # 7 shades: 0..6 (for rich oak top highlights)
    dw = PAL["darkwood"]  # 6 shades: 0..5 (shadow & dark crevices)
    m = PAL["midori"]     # 8 shades: 0..7 (green felt cap)
    f = PAL["foliage"]    # 7 shades: 0..6 (vibrant green accents)
    cr = PAL["cream"]     # 7 shades: 0..6 (feather light bars)
    yl = PAL["yellow"]    # 6 shades: 0..5 (brass pin / buckle)
    rd = PAL["maple"]     # 6 shades: 0..5 (hatband)
    ink = PAL["ink"]      # contact shadow

    # 1. Ground contact shadows under splayed slab legs and bench span
    fill_ellipse(img, 12, 29, 7.5, 2.2, ink[0])
    fill_ellipse(img, 36, 29, 7.5, 2.2, ink[0])
    fill_rect(img, 14, 28, 33, 29, ink[1])
    hline(img, 12, 35, 27, ink[1])

    # 2. Under-seat stretcher rail connecting the two splayed legs (depth cue)
    fill_rect(img, 14, 22, 33, 25, w[1])
    hline(img, 14, 33, 22, w[0])
    hline(img, 14, 33, 23, w[2])
    hline(img, 14, 33, 25, w[0])
    # Pegs / tenons protruding slightly outside legs (drawn later or hinted)

    # 3. Left splayed slab leg (angled outward toward bottom-left)
    # Top joins under seat at x=10..17, y=19; bottom foot at x=6..14, y=29
    left_leg_poly = [(10, 19), (17, 19), (14, 29), (6, 29)]
    draw.polygon(left_leg_poly, fill=w[3])
    # Thick 3D side edge of slab leg (inner right side visible)
    draw.polygon([(17, 19), (19, 19), (16, 28), (14, 29)], fill=w[1])
    # Shading & wood grain on left slab leg
    for i, y in enumerate(range(19, 30)):
        shift = (y - 19) * 4 // 10
        lx = 10 - shift
        rx = 17 - (y - 19) * 3 // 10
        sx = rx + 2 if y < 29 else rx + 1
        # Left outline
        put_px(img, lx, y, w[0])
        # Front highlight on left bevel
        if y > 20 and y < 29:
            put_px(img, lx + 1, y, w[5] if y < 25 else w[4])
            put_px(img, lx + 2, y, w[4] if y < 26 else w[3])
        # Cast shadow from overhanging seat onto upper leg
        if y <= 21:
            hline(img, lx + 1, rx - 1, y, w[1] if y == 20 else w[2])
        # Slab grain streaks
        if 22 <= y <= 28:
            put_px(img, lx + 4, y, w[2])
        # Inner seam & outer side outline
        put_px(img, rx, y, w[2] if y > 21 else w[1])
        put_px(img, sx, y, w[0])
    hline(img, 6, 14, 29, w[0])
    put_px(img, 15, 29, w[0])
    # Tenon peg on left leg face
    fill_rect(img, 10, 23, 12, 24, w[1])
    put_px(img, 10, 23, w[4])
    put_px(img, 12, 24, w[0])

    # 4. Right splayed slab leg (angled outward toward bottom-right)
    # Top joins under seat at x=30..37, y=19; bottom foot at x=33..41, y=29
    # Because light is top-left and view is 3/4, give left thickness edge visible at x=28..30
    for y in range(19, 30):
        lx = 30 + (y - 19) * 3 // 10
        rx = 37 + (y - 19) * 4 // 10
        inner_lx = lx - 2
        # Inner left thickness face (lit moderately or shadowed under seat)
        hline(img, inner_lx, lx, y, w[2] if y > 21 else w[1])
        put_px(img, inner_lx, y, w[0])
        # Main front face of right slab leg
        hline(img, lx, rx, y, w[3] if y < 26 else w[2])
        if y <= 21:
            hline(img, inner_lx + 1, rx - 1, y, w[1] if y == 20 else w[2])
        else:
            put_px(img, lx, y, w[4])  # front-left ridge catchlight
            if 22 <= y <= 28:
                put_px(img, lx + 3, y, w[2])
                put_px(img, rx - 1, y, w[1])  # right side shade
        put_px(img, rx, y, w[0])
    hline(img, 32, 41, 29, w[0])
    # Tenon peg on right leg face
    fill_rect(img, 35, 23, 37, 24, w[1])
    put_px(img, 35, 23, w[4])
    put_px(img, 37, 24, w[0])

    # 5. Thick Oak Bench Seat (projecting well beyond both legs: x=2..45)
    # Top plane: y=10..15 (6px tall top plane), Front edge thickness: y=16..19 (4px thick slab!)
    # Slight perspective taper: back edge y=10 spans x=4..43, front edge y=15 spans x=2..45
    for y in range(10, 16):
        t = y - 10  # 0..5
        lx = 4 - (t // 3)
        rx = 43 + (t // 3)
        if y == 10:
            hline(img, lx, rx, y, w[0])
        else:
            # Base oak top color
            base_col = c[4] if y <= 13 else c[3]
            hline(img, lx + 1, rx - 1, y, base_col)
            put_px(img, lx, y, w[0])
            put_px(img, rx, y, w[0])
            # Top-left bright edge highlight
            if y == 11:
                hline(img, lx + 1, rx - 8, y, c[5])
                hline(img, lx + 2, lx + 14, y, c[6])
            put_px(img, lx + 1, y, c[5])
            put_px(img, rx - 1, y, w[4])

    # Wood grain planks / knots on oak bench top plane (y=11..15)
    # Center plank seam / heartwood grain lines
    hline(img, 5, 19, 13, w[5])
    hline(img, 24, 39, 13, w[5])
    put_px(img, 20, 12, w[5])
    put_px(img, 21, 12, w[4])
    put_px(img, 22, 13, w[4])
    put_px(img, 21, 14, c[5])  # oak knot swirl
    hline(img, 7, 15, 12, c[5])
    hline(img, 10, 26, 14, c[4])
    hline(img, 8, 17, 15, c[5])  # front chamfer highlight on left end
    hline(img, 18, 38, 15, c[4])
    hline(img, 39, 44, 15, w[5])

    # Front thickness face of the oak slab seat (y=16..19, x=2..45)
    for y in range(16, 20):
        lx, rx = 2, 45
        if y == 16:
            # Upper bevel / front face top
            hline(img, lx + 1, rx - 1, y, w[5])
            hline(img, lx + 1, 18, y, c[4])
        elif y == 17:
            hline(img, lx + 1, rx - 1, y, w[4])
            # End-grain / live-oak bark texture checks
            for gx in (6, 14, 15, 25, 34, 41):
                put_px(img, gx, y, w[3])
        elif y == 18:
            hline(img, lx + 1, rx - 1, y, w[2])
            for gx in (9, 19, 28, 37):
                put_px(img, gx, y, w[1])
        elif y == 19:
            # Bottom outline of overhanging seat
            hline(img, lx + 1, rx - 1, y, w[0])
        put_px(img, lx, y, w[0])
        put_px(img, rx, y, w[0])
    # Round off outer corners of the thick bench slab slightly
    put_px(img, 2, 19, (0, 0, 0, 0))
    put_px(img, 3, 19, w[0])
    put_px(img, 2, 18, w[0])
    put_px(img, 45, 19, (0, 0, 0, 0))
    put_px(img, 44, 19, w[0])
    put_px(img, 45, 18, w[0])

    # End-grain detail on left and right slab ends
    vline(img, 3, 16, 18, w[4])
    vline(img, 44, 16, 18, w[1])
    vline(img, 43, 16, 18, w[2])

    # Mortise through-tenon markings on bench top above legs (authentic rustic oak craft)
    fill_rect(img, 11, 12, 14, 13, w[4])
    hline(img, 11, 14, 12, w[3])
    put_px(img, 12, 13, c[4])

    # 6. Hunting Cap resting on the RIGHT end of the oak bench (x=25..44, y=2..15)
    # Cast shadow of the cap onto the oak bench top (left/bottom of brim, particularly bottom-right)
    for sx in range(25, 44):
        put_px(img, sx, 14, w[3])
    for sx in range(26, 44):
        put_px(img, sx, 15, w[3])
    put_px(img, 44, 15, w[2])
    hline(img, 24, 27, 13, w[4])

    # Cap Brim (Alpine / Tyrolean felt hunting hat brim: turned down slightly in front-left, curled up at back-right)
    # Brim base span: x=25..44, y=10..14
    brim_rows = [
        (10, 27, 43),
        (11, 25, 44),
        (12, 24, 44),
        (13, 25, 43),
        (14, 27, 40),
    ]
    for y, x0, x1 in brim_rows:
        hline(img, x0, x1, y, m[3])
        put_px(img, x0, y, m[0])
        put_px(img, x1, y, m[0])
    # Brim outlines & shading
    hline(img, 27, 42, 14, m[0])
    put_px(img, 25, 13, m[0])
    put_px(img, 26, 14, m[0])
    put_px(img, 41, 14, m[0])
    put_px(img, 42, 13, m[0])
    put_px(img, 43, 13, m[0])
    # Lit front-left sweep of brim
    hline(img, 25, 32, 12, m[5])
    hline(img, 26, 34, 13, m[4])
    put_px(img, 26, 11, m[5])
    put_px(img, 27, 11, m[5])
    # Upturned back-right brim curl
    hline(img, 39, 43, 11, m[2])
    hline(img, 38, 42, 12, m[2])
    put_px(img, 43, 10, m[0])
    put_px(img, 44, 10, m[0])
    put_px(img, 43, 11, m[3])

    # Cap Crown (Alpine pinched felt crown with side dent / crease)
    # Spans x=28..41, y=4..11
    crown_rows = [
        (4, 32, 37),
        (5, 30, 39),
        (6, 29, 40),
        (7, 29, 40),
        (8, 28, 41),
        (9, 28, 41),
        (10, 28, 41),
    ]
    for y, x0, x1 in crown_rows:
        hline(img, x0, x1, y, m[3])
        put_px(img, x0, y, m[0])
        put_px(img, x1, y, m[0])
    hline(img, 32, 37, 4, m[0])
    put_px(img, 30, 5, m[0])
    put_px(img, 31, 4, m[0])
    put_px(img, 38, 4, m[0])
    put_px(img, 39, 5, m[0])

    # Crown 3/4 top crease & lighting (light from top-left)
    # Left front ridge lit brightly
    hline(img, 31, 34, 5, m[6])
    hline(img, 35, 37, 5, m[4])
    # Characteristic center dark pinch/dent on top of hunting cap
    hline(img, 33, 36, 6, m[2])
    put_px(img, 34, 6, m[1])
    put_px(img, 35, 6, m[1])
    # Front-left ridge below crease catches bright light
    hline(img, 30, 33, 6, m[5])
    hline(img, 30, 34, 7, m[5])
    put_px(img, 31, 7, m[6])
    put_px(img, 32, 7, m[6])
    hline(img, 29, 34, 8, m[4])
    hline(img, 29, 33, 9, m[4])
    # Right side of crown falls into shade
    for y in range(6, 10):
        put_px(img, 38, y, m[2])
        put_px(img, 39, y, m[2] if y < 8 else m[1])
        if y >= 8:
            put_px(img, 40, y, m[1])

    # Braided cord / leather hatband around base of crown (y=10..11, x=28..41)
    hline(img, 29, 40, 10, rd[3])
    hline(img, 29, 33, 10, rd[4])
    hline(img, 37, 40, 10, rd[2])
    hline(img, 30, 39, 11, rd[2])
    hline(img, 30, 34, 11, rd[3])
    put_px(img, 28, 10, rd[0])
    put_px(img, 41, 10, rd[0])

    # 7. Long Barred Pheasant/Hawk Feather tucked into the hatband!
    # Sweeps gracefully from the side clasp at (34, 10) up and LEFT/BACK or RIGHT/BACK?
    # Let's sweep it dramatically from the side clasp at (35, 10) arching up and leftwards over the crown/bench (x=18..36, y=1..10)
    # Wait: sweeping up and to the left (over the open bench space x=17..35, y=2..10) fills the upper-middle canvas cleanly and makes an unmistakable silhouette!
    # Let's trace a crisp, natural curved feather plume from base (36, 10) up-left to tip (19, 2)!
    feather_spine = [
        (36, 10), (35, 9), (34, 8), (32, 7), (30, 6),
        (28, 5), (26, 4), (24, 3), (22, 3), (20, 3), (18, 4)
    ]
    # Draw feather vane (2-3px wide with distinct dark/light barring!)
    # Upper & lower barbs around spine
    feather_pixels = []
    for idx, (fx, fy) in enumerate(feather_spine):
        # Determine bar pattern: alternating light cream/tan and dark brown-black bars every 2 steps
        is_light_bar = (idx % 3 != 1)
        col_top = cr[6] if is_light_bar else dw[2]
        col_mid = cr[4] if is_light_bar else dw[1]
        col_bot = cr[2] if is_light_bar else dw[0]

        if idx == 0:
            # Quill stem tucked under brass pin
            put_px(img, fx, fy, cr[5])
        elif idx < len(feather_spine) - 2:
            # Upper barb (y - 1)
            put_px(img, fx, fy - 1, col_top)
            put_px(img, fx + 1, fy - 1, dw[0] if not is_light_bar else cr[3])
            # Spine center
            put_px(img, fx, fy, cr[5] if is_light_bar else w[5])
            # Lower barb (y + 1)
            if fy + 1 <= 9 or fx < 29:
                put_px(img, fx, fy + 1, col_bot)
            # Dark outline around upper edge of feather for crisp read against transparent sky
            if img.getpixel((fx, fy - 2))[3] == 0:
                put_px(img, fx, fy - 2, w[0])
            if img.getpixel((fx - 1, fy + 1))[3] == 0 and (fy + 1 <= 8):
                put_px(img, fx, fy + 2, w[0])
        else:
            # Tapered feather tip
            put_px(img, fx, fy, col_top)
            put_px(img, fx, fy - 1, w[0])
            put_px(img, fx, fy + 1, w[0])
    # Clean outline at very tip (17, 4) and smooth arc
    put_px(img, 17, 4, w[0])
    put_px(img, 18, 3, cr[5])
    put_px(img, 18, 2, w[0])
    put_px(img, 19, 2, w[0])
    put_px(img, 21, 2, w[0])
    put_px(img, 23, 2, w[0])
    put_px(img, 25, 2, w[0])
    put_px(img, 19, 4, cr[3])
    put_px(img, 19, 5, w[0])
    put_px(img, 21, 5, w[0])
    put_px(img, 23, 5, w[0])
    put_px(img, 25, 6, w[0])
    put_px(img, 27, 7, w[0])

    # Small brass hunting badge / pin holding the feather quill at (36, 10)
    put_px(img, 36, 10, yl[4])
    put_px(img, 37, 10, yl[2])
    put_px(img, 36, 11, yl[3])

    return img


def draw_wooden_hound_statue():
    """
    32x16 px. A reclining hound carved from honey-colored wood extends its forepaws
    over the front edge of a dark rectangular plinth, with chisel facets across its flank.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    hw = PAL["floorwood"]  # honey-colored wood: 0..5 (#3c1e24 .. #dcb070)
    ch = PAL["cha"]        # extra warm honey highlights: 0..7 (#24142a .. #e8c890)
    yl = PAL["yellow"]     # brightest honey glint: 4=#ecd060
    dw = PAL["darkwood"]   # dark rectangular plinth: 0..5 (#140c14 .. #744e3c)
    ink = PAL["ink"]       # contact shadow

    # 1. Contact shadow beneath plinth (y=15, x=2..29)
    hline(img, 3, 28, 15, ink[0])
    put_px(img, 2, 15, ink[1])
    put_px(img, 29, 15, ink[1])

    # 2. Dark Rectangular Plinth in 3/4 top-down view
    # Top plane of plinth: y=9..11 (3px visible top plane), x=3..28
    # Front face of plinth: y=12..14 (3px front depth), x=2..29
    # Top border
    hline(img, 4, 27, 9, dw[0])
    # Top plane surface
    hline(img, 4, 27, 10, dw[4])
    hline(img, 4, 15, 10, dw[5])  # top-left light on plinth top
    put_px(img, 3, 10, dw[0])
    put_px(img, 28, 10, dw[0])

    hline(img, 3, 28, 11, dw[4])
    hline(img, 3, 18, 11, dw[5])  # front chamfer catchlight of plinth top
    put_px(img, 2, 11, dw[0])
    put_px(img, 29, 11, dw[0])

    # Plinth front vertical face (y=12..14)
    hline(img, 3, 28, 12, dw[3])
    hline(img, 3, 12, 12, dw[4])  # subtle left highlight
    hline(img, 23, 28, 12, dw[2])
    put_px(img, 2, 12, dw[0])
    put_px(img, 29, 12, dw[0])

    hline(img, 3, 28, 13, dw[2])
    hline(img, 21, 28, 13, dw[1])
    put_px(img, 2, 13, dw[0])
    put_px(img, 29, 13, dw[0])

    # Plinth bottom outline
    hline(img, 2, 29, 14, dw[0])

    # Hound shadow on plinth top plane
    hline(img, 7, 26, 10, dw[2])
    hline(img, 9, 26, 11, dw[2])

    # 3. Reclining Carved Honey-Wood Hound (facing LEFT, sphinx/couchant pose)
    # Layout across 32x16:
    # - Snout & Head: x=4..11, y=1..6 (alert head raised, long carved muzzle pointing left, folded hound ear)
    # - Neck & Chest: x=9..14, y=4..10
    # - Extending Forepaws: two carved forelegs reaching forward-left & overhanging the front edge of the plinth (y=11..13 at x=4..8 and x=8..12!)
    # - Ribcage / Flank with distinct planar chisel facets: x=13..22, y=5..10
    # - Folded Haunch / Hind leg & tucked tail: x=21..27, y=5..11

    # --- A. Reclining Body, Flank & Hind Haunch (x=11..27, y=4..10) ---
    # Outline back spine & rump
    hline(img, 13, 20, 5, hw[0])   # back outline
    hline(img, 21, 24, 5, hw[0])   # haunch top outline
    put_px(img, 25, 6, hw[0])
    put_px(img, 26, 7, hw[0])
    put_px(img, 27, 8, hw[0])      # curled tail / rear curve
    put_px(img, 27, 9, hw[0])
    put_px(img, 26, 10, hw[0])

    # Fill body mass before carving facets
    for y in range(6, 11):
        x_start = 10
        x_end = 25 if y <= 7 else 26
        if y == 10:
            x_end = 25
        hline(img, x_start, x_end, y, hw[3])

    # Top plane of hound's back & haunch (3/4 top-down lit brightly from top-left)
    hline(img, 13, 19, 6, ch[7])   # bright honey spine facet
    hline(img, 20, 24, 6, hw[5])   # top of rear haunch
    hline(img, 13, 17, 7, hw[5])   # upper-left shoulder/back plane

    # Distinct angular CHISEL FACETS across the flank (x=13..21, y=7..10)
    # Facet 1 (shoulder blade diagonal plane - bright)
    put_px(img, 12, 7, ch[7])
    put_px(img, 13, 7, ch[7])
    put_px(img, 12, 8, hw[5])
    put_px(img, 13, 8, hw[4])
    # Sharp chisel ridge line separating shoulder from mid-ribcage
    put_px(img, 14, 7, hw[3])
    put_px(img, 14, 8, hw[2])
    put_px(img, 15, 9, hw[2])
    # Facet 2 (upper ribcage plane - warm mid-light)
    put_px(img, 15, 7, hw[5])
    put_px(img, 16, 7, hw[5])
    put_px(img, 17, 7, hw[4])
    put_px(img, 15, 8, hw[4])
    put_px(img, 16, 8, hw[4])
    # Chisel facet 3 (angled mid-flank bevel - medium honey)
    put_px(img, 18, 7, hw[3])
    put_px(img, 19, 7, hw[4])
    put_px(img, 17, 8, hw[3])
    put_px(img, 18, 8, hw[4])
    put_px(img, 19, 8, hw[3])
    # Lower belly / underside shadow facet
    hline(img, 13, 20, 9, hw[2])
    put_px(img, 16, 9, hw[3])
    put_px(img, 17, 9, hw[3])
    hline(img, 13, 20, 10, hw[1])

    # Carved Folded Hind Haunch & Paw (x=20..26, y=6..11)
    # Chisel crease defining front of folded thigh
    put_px(img, 20, 7, hw[2])
    put_px(img, 20, 8, hw[1])
    put_px(img, 20, 9, hw[1])
    # Lit upper thigh facet
    hline(img, 21, 24, 7, hw[5])
    put_px(img, 21, 8, hw[4])
    put_px(img, 22, 8, hw[4])
    put_px(img, 23, 8, hw[3])
    put_px(img, 24, 8, hw[2])
    put_px(img, 25, 8, hw[2])
    # Lower folded hock & hind paw resting forward on plinth
    hline(img, 21, 25, 9, hw[2])
    put_px(img, 21, 9, hw[3])
    hline(img, 19, 25, 10, hw[1])
    put_px(img, 19, 10, hw[4])  # hind paw tip catching light
    put_px(img, 20, 10, hw[3])
    hline(img, 19, 25, 11, hw[0])  # bottom outline of haunch on plinth top
    # Curled tail tucked around back right of plinth top (x=26..27, y=8..10)
    put_px(img, 26, 8, hw[3])
    put_px(img, 26, 9, hw[2])
    put_px(img, 27, 10, hw[0])

    # --- B. Alert Hound Head, Snout & Lop Ear (x=4..13, y=1..7) ---
    # Crown & brow top outline
    hline(img, 8, 11, 1, hw[0])
    # Snout / muzzle extending left at y=2..4, x=4..8
    hline(img, 5, 7, 2, hw[0])
    put_px(img, 4, 3, hw[0])
    put_px(img, 4, 4, hw[0])
    hline(img, 5, 7, 5, hw[0])   # jaw underside outline

    # Fill head & muzzle with honey wood facets
    hline(img, 8, 11, 2, ch[7])  # bright top plane of skull
    put_px(img, 12, 2, hw[0])
    hline(img, 5, 7, 3, ch[7])   # top bridge of muzzle (lit!)
    put_px(img, 5, 3, hw[4])     # carved nose tip
    hline(img, 8, 11, 3, hw[5])  # cheek/brow facet
    put_px(img, 8, 3, hw[1])     # carved eye socket indent
    hline(img, 5, 8, 4, hw[3])   # lower muzzle side facet
    put_px(img, 5, 4, hw[2])

    # Hound's carved pendant/lop ear (x=10..12, y=3..6)
    put_px(img, 10, 3, hw[2])    # front crease of ear
    put_px(img, 11, 3, hw[5])    # lit top fold of ear
    put_px(img, 12, 3, hw[0])
    put_px(img, 10, 4, hw[2])
    put_px(img, 11, 4, hw[4])    # ear flap facet
    put_px(img, 12, 4, hw[2])
    put_px(img, 13, 4, hw[0])
    put_px(img, 10, 5, hw[1])
    put_px(img, 11, 5, hw[3])
    put_px(img, 12, 5, hw[1])
    put_px(img, 11, 6, hw[1])    # bottom tip of carved ear

    # Muscular neck & chest front (x=8..12, y=5..9)
    put_px(img, 8, 5, hw[0])
    put_px(img, 9, 5, hw[4])
    put_px(img, 8, 6, hw[0])
    put_px(img, 9, 6, hw[5])
    put_px(img, 10, 6, hw[4])
    put_px(img, 8, 7, hw[0])
    put_px(img, 9, 7, ch[7])     # proud chest ridge catching top-left light
    put_px(img, 10, 7, hw[4])
    put_px(img, 11, 7, hw[3])
    put_px(img, 8, 8, hw[0])
    put_px(img, 9, 8, hw[5])
    put_px(img, 10, 8, hw[4])
    put_px(img, 11, 8, hw[3])
    put_px(img, 9, 9, hw[3])
    put_px(img, 10, 9, hw[3])
    put_px(img, 11, 9, hw[2])

    # --- C. Forepaws Extending OVER the Front Edge of the Plinth! ---
    # Plinth front edge is at y=11 (top corner) and y=12..14 (front vertical face).
    # We draw TWO distinct carved forepaws projecting forward-down over y=11, 12, 13!
    # 1) Far/Left Forepaw (x=5..7, extending from chest x=8..9 at y=9..10, overhanging plinth front at x=5..7, y=10..13)
    put_px(img, 7, 9, hw[0])
    put_px(img, 8, 9, hw[4])
    # Forearm resting across plinth top edge
    put_px(img, 5, 10, hw[0])
    put_px(img, 6, 10, ch[7])
    put_px(img, 7, 10, hw[5])
    put_px(img, 8, 10, hw[3])
    # Paw projecting over front edge (y=11..12, outline at y=13)
    put_px(img, 4, 11, hw[0])
    put_px(img, 5, 11, ch[7])    # bright top of overhanging paw
    put_px(img, 6, 11, hw[5])
    put_px(img, 7, 11, hw[2])
    put_px(img, 4, 12, hw[0])
    put_px(img, 5, 12, hw[4])    # front vertical knuckle facet hanging over plinth face
    put_px(img, 6, 12, hw[3])
    put_px(img, 7, 12, dw[1])    # cast shadow of paw on plinth front face!
    hline(img, 4, 6, 13, hw[0])  # crisp bottom outline of overhanging paw on plinth front
    put_px(img, 7, 13, dw[1])    # cast shadow on plinth front

    # 2) Near/Right Forepaw (x=9..11, extending from shoulder x=11..12 at y=9..10, overhanging plinth front at x=9..11, y=11..13)
    put_px(img, 9, 10, hw[1])    # gap shadow between the two forelegs
    put_px(img, 10, 10, ch[7])   # lit top of near forearm
    put_px(img, 11, 10, hw[5])
    put_px(img, 12, 10, hw[2])
    # Overhanging near paw at y=11..13
    put_px(img, 8, 11, hw[0])
    put_px(img, 9, 11, ch[7])    # bright top of overhanging near paw
    put_px(img, 10, 11, hw[5])
    put_px(img, 11, 11, hw[3])
    put_px(img, 12, 11, hw[0])
    put_px(img, 8, 12, hw[0])
    put_px(img, 9, 12, hw[4])    # front hanging knuckle facet
    put_px(img, 10, 12, hw[3])
    put_px(img, 11, 12, hw[0])
    put_px(img, 12, 12, dw[1])   # cast shadow on plinth front face!
    hline(img, 8, 11, 13, hw[0]) # crisp bottom outline of near overhanging paw
    put_px(img, 12, 13, dw[1])   # cast shadow right of paw

    # Clean bottom seam where belly sits on plinth top (x=13..18, y=11)
    hline(img, 13, 18, 11, hw[0])

    return img


def draw_split_log_peg_table():
    """
    32x32 px. A thick oval pine tabletop rests in the fork of a single inverted root,
    whose three spreading prongs form broad feet beneath the bark-edged top.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pine = PAL["cream"]     # pale warm pine wood top: 0..6 (#5e4f5c .. #faf3dc)
    ced = PAL["cedar"]      # warm pine grain rings & chamfer: 0..6 (#3b2634 .. #e6c898)
    bark = PAL["wood"]      # rugged bark edge & root wood: 0..6 (#1e1420 .. #b88c5c)
    dbark = PAL["darkwood"] # deep bark crevices & shadow: 0..5 (#140c14 .. #744e3c)
    ink = PAL["ink"]        # contact shadow

    # 1. Soft opaque contact shadows under the three spreading root feet & central trunk shadow
    fill_ellipse(img, 7, 28, 4.8, 2.0, ink[0])     # front-left root foot shadow
    fill_ellipse(img, 24, 28, 4.8, 2.0, ink[0])    # front-right root foot shadow
    fill_ellipse(img, 16, 23, 5.5, 2.2, ink[1])    # back-center prong & core shadow
    fill_ellipse(img, 16, 26, 6.5, 2.2, ink[1])    # bridging shadow under arch

    # 2. Inverted Root Pedestal with Three Spreading Prongs forming Broad Feet
    # Prong 1 (Back/Upper-Right-Center spreading foot, visible behind/between front prongs for clear 3-foot read!)
    # Actually, placing the 3 prongs at:
    #   - Left-front broad root foot: sweeps from center (14,19) out-left to broad foot (3..10, 26..29)
    #   - Right-front broad root foot: sweeps from center (18,19) out-right to broad foot (21..28, 26..29)
    #   - Center-front / slightly offset or Back-left/right?
    # Wait: if top covers y=3..17 (x=2..29), everything below y=17 is visible (y=18..30)!
    # If two prongs go out to Left (x=3..9, y=24..27) and Right (x=22..28, y=24..27), and the THIRD prong comes forward-down in the middle-front (x=13..19, y=26..30), ALL THREE broad spreading root feet are 100% unmistakably visible in 3/4 view!
    # Let's check geometry: a tripod root placed with two wide side-back prongs (left x=3..9, y=23..26; right x=22..28, y=23..26) and one central front-projecting prong (x=12..19, y=25..30)!
    # That forms a classic 3/4 perspective tripod circle on the ground:
    #   - Left prong foot centered at (6, 25)
    #   - Right prong foot centered at (25, 25)
    #   - Front-center prong foot centered at (16, 29)
    # Every single one of the 3 spreading prongs and broad feet reads immediately at 1x!

    # Re-adjust contact shadow to match the exact tripod foot positions:
    fill_rect(img, 0, 20, 31, 31, (0, 0, 0, 0))  # clear shadow layer & redraw cleanly
    fill_ellipse(img, 7, 25, 4.8, 1.8, ink[0])   # Left broad root foot shadow
    fill_ellipse(img, 24, 25, 4.8, 1.8, ink[0])  # Right broad root foot shadow
    fill_ellipse(img, 16, 29, 4.8, 1.8, ink[0])  # Front-center broad root foot shadow
    fill_ellipse(img, 16, 25, 7.0, 2.5, ink[1])  # Central under-table ambient shadow

    # --- Central Inverted Root Hub & Fork (x=11..20, y=16..23) ---
    # Upper cradle arms rising up under the tabletop (fork holding the slab at x=10..21, y=16..20)
    draw.polygon([(10, 16), (21, 16), (19, 22), (12, 22)], fill=bark[2])

    # --- Prong A: Left Spreading Root Prong & Broad Foot (sweeps to x=3..10, y=21..26) ---
    left_prong = [
        (13, 19), (10, 20), (6, 22), (3, 23),
        (3, 25), (8, 26), (11, 24), (14, 22)
    ]
    draw.polygon(left_prong, fill=bark[3])
    # Top ridge highlight on left root prong (lit from top-left!)
    hline(img, 4, 7, 23, bark[5])
    hline(img, 7, 10, 22, bark[5])
    hline(img, 9, 12, 21, bark[4])
    # Broad gnarled root toes on left foot
    hline(img, 4, 8, 24, bark[4])
    put_px(img, 4, 24, bark[5])
    put_px(img, 6, 24, bark[2])  # root furrow between toes
    hline(img, 4, 9, 25, bark[2])
    # Outline left prong
    for px_x, px_y in [(10, 20), (8, 21), (9, 21), (6, 22), (7, 22), (4, 22), (5, 22), (3, 23), (2, 24), (3, 25)]:
        put_px(img, px_x, px_y, bark[0])
    hline(img, 3, 8, 26, bark[0])
    put_px(img, 9, 25, bark[0])
    put_px(img, 10, 25, bark[0])
    put_px(img, 11, 24, bark[1])

    # --- Prong B: Right Spreading Root Prong & Broad Foot (sweeps to x=21..28, y=21..26) ---
    right_prong = [
        (18, 19), (21, 20), (25, 22), (28, 23),
        (28, 25), (23, 26), (20, 24), (17, 22)
    ]
    draw.polygon(right_prong, fill=bark[2])
    # Upper ridge of right prong (moderately lit)
    hline(img, 20, 22, 21, bark[4])
    hline(img, 22, 25, 22, bark[4])
    hline(img, 24, 27, 23, bark[3])
    # Broad gnarled root toes on right foot
    hline(img, 23, 27, 24, bark[3])
    put_px(img, 25, 24, bark[1])  # root toe furrow
    hline(img, 22, 27, 25, bark[1])
    # Outline right prong
    for px_x, px_y in [(21, 20), (22, 21), (23, 21), (24, 22), (25, 22), (26, 22), (27, 22), (28, 23), (29, 24), (28, 25)]:
        put_px(img, px_x, px_y, bark[0])
    hline(img, 23, 28, 26, bark[0])
    put_px(img, 22, 25, bark[0])
    put_px(img, 21, 25, bark[0])
    put_px(img, 20, 24, bark[1])

    # --- Central Root Fork Shadow & Gnarled Trunk Texture (y=17..23) ---
    # Deep shadow directly beneath overhanging bark tabletop (y=17..19)
    hline(img, 10, 21, 18, dbark[1])
    hline(img, 11, 20, 19, dbark[2])
    put_px(img, 10, 18, bark[0])
    put_px(img, 21, 18, bark[0])
    put_px(img, 11, 19, bark[0])
    put_px(img, 20, 19, bark[0])
    # Fork crotch detail where left & right arms cradle the slab
    put_px(img, 12, 19, bark[3])
    put_px(img, 13, 20, bark[4])
    put_px(img, 18, 20, bark[2])

    # --- Prong C: Front-Center Spreading Root Prong & Broad Foot (x=12..19, y=20..29) ---
    front_prong = [
        (14, 20), (17, 20), (18, 24), (20, 27),
        (19, 29), (12, 29), (11, 27), (13, 24)
    ]
    draw.polygon(front_prong, fill=bark[3])
    # Shading & organic root ridges on front prong
    for y in range(21, 29):
        if y <= 24:
            lx, rx = 13, 18
        elif y <= 26:
            lx, rx = 12, 19
        else:
            lx, rx = 11, 20
        put_px(img, lx, y, bark[0])
        put_px(img, rx, y, bark[0])
        # Left side of front root catches top-left light
        put_px(img, lx + 1, y, bark[5] if y >= 24 else bark[4])
        put_px(img, lx + 2, y, bark[4])
        # Right side of front root falls into shadow
        put_px(img, rx - 1, y, bark[1])
        put_px(img, rx - 2, y, bark[2])
    # Broad spreading root toes at front foot (y=27..29, x=11..20)
    put_px(img, 14, 27, bark[2])  # furrow 1
    put_px(img, 14, 28, bark[1])
    put_px(img, 17, 27, bark[1])  # furrow 2
    put_px(img, 17, 28, bark[1])
    put_px(img, 15, 27, bark[5])  # middle root toe highlight
    put_px(img, 15, 28, bark[4])
    hline(img, 12, 19, 29, bark[0])
    put_px(img, 11, 28, bark[0])
    put_px(img, 20, 28, bark[0])

    # 3. Thick Oval Pine Tabletop with Rugged Bark-Edged Rim
    # Dimensions: Center cx=15.5, top plane cy=9.0, rx=13.5, ry=6.0 (spans x=2..29, y=3..15)
    # Thick bark-edged front rim extends down 4 pixels below the oval top edge (to y=19 at front center)!
    cx, cy = 15.5, 9.0
    rx, ry = 13.6, 5.8
    thickness = 4

    # Compute oval span per row for the top plane
    top_spans = {}
    for y in range(3, 16):
        xs = []
        for x in range(1, 31):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                xs.append(x)
        if xs:
            top_spans[y] = (min(xs), max(xs))

    # First draw the thick rugged BARK-EDGED RIM (extruded downward by `thickness` rows)
    for y, (x0, x1) in top_spans.items():
        for dy_t in range(1, thickness + 1):
            by = y + dy_t
            for x in range(x0, x1 + 1):
                # Shade bark vertically & horizontally (light from top-left, dark on right & bottom)
                horiz_t = (x - 2) / 27.0
                # Vertical bark fissure texture (deterministic organic pattern)
                fissure = ((x * 7 + by * 3) % 5 == 0) or (x in (7, 12, 17, 22, 26))
                if horiz_t < 0.30:
                    col = bark[3] if not fissure else bark[1]
                    if dy_t == 1 and not fissure:
                        col = bark[4]
                elif horiz_t < 0.68:
                    col = bark[2] if not fissure else bark[1]
                    if dy_t == 1 and not fissure:
                        col = bark[3]
                else:
                    col = bark[1] if not fissure else dbark[1]
                if dy_t == thickness:
                    col = bark[0]
                put_px(img, x, by, col)
            put_px(img, x0, by, bark[0])
            put_px(img, x1, by, bark[0])

    # Ensure outer side outlines and bottom outline of the bark rim are solid dark wood[0]
    for y in range(7, 20):
        row_xs = [x for x in range(32) if y <= 19 and img.getpixel((x, y))[3] == 255 and y >= 8]
        # Only outline the tabletop slab region (above y=19 or outside root prongs)
    # Clean explicit outline around bottom of bark slab:
    for x in range(2, 30):
        # Find lowest y in top_spans covering x
        max_ty = -1
        for ty, (tx0, tx1) in top_spans.items():
            if tx0 <= x <= tx1 and ty > max_ty:
                max_ty = ty
        if max_ty != -1:
            bot_y = max_ty + thickness
            put_px(img, x, bot_y, bark[0])
            # Add rugged bark knots / highlights along upper bark rim
            if max_ty >= 10:
                if x in (5, 6, 9, 10, 14, 15, 19):
                    put_px(img, x, max_ty + 1, bark[4])
                if x in (8, 13, 18, 23):
                    vline(img, x, max_ty + 1, bot_y - 1, dbark[1])

    # Now draw the Thick Oval Pine Tabletop Plane (y=3..15)
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            # Check if pixel is on the outer 1px perimeter of the oval (bark lip / outline)
            is_top_edge = (y - 1 not in top_spans) or (x < top_spans[y - 1][0] or x > top_spans[y - 1][1])
            is_bot_edge = (y + 1 not in top_spans) or (x < top_spans[y + 1][0] or x > top_spans[y + 1][1])
            is_side_edge = (x == x0 or x == x1)

            if is_top_edge or is_side_edge:
                if y <= 8:
                    put_px(img, x, y, bark[0])
                else:
                    put_px(img, x, y, bark[2] if x < 16 else bark[1])
                    if x == x0 or x == x1:
                        put_px(img, x, y, bark[0])
            elif is_bot_edge:
                # Front live-edge bark lip border transitions from pale pine inner sapwood to dark bark
                put_px(img, x, y, bark[3] if x < 18 else bark[2])
            else:
                # Pale golden-cream pine wood surface!
                # Light gradient from top-left (pine[6]/pine[5]) to bottom-right (pine[4]/ced[5])
                dist_tl = ((x - 9) * 0.6 + (y - 6) * 1.1)
                if dist_tl < 3.5:
                    col = pine[6]
                elif dist_tl < 10.5:
                    col = pine[5]
                else:
                    col = pine[4]

                # Concentric oval pine wood growth rings / split-log grain!
                gdx = (x - 15.0) / 11.0
                gdy = (y - 9.0) / 4.4
                r_sq = gdx * gdx + gdy * gdy
                # Ring bands
                if 0.16 <= r_sq <= 0.24 or 0.48 <= r_sq <= 0.58:
                    col = ced[5] if x < 19 else ced[4]

                put_px(img, x, y, col)

    # Split-log peg construction details on the pine tabletop:
    # Subtle lengthwise split-log grain seam & flush wooden pegs holding slab to the root fork!
    hline(img, 6, 24, 9, ced[4])
    put_px(img, 14, 9, ced[3])   # heartwood pith / small radial check
    put_px(img, 15, 9, ced[3])
    # Two rustic wooden dowel pegs driven through the pine top into the root fork forks below
    # Left peg at (11, 8..9)
    fill_rect(img, 10, 8, 11, 9, ced[3])
    put_px(img, 10, 8, ced[5])
    put_px(img, 11, 9, bark[2])
    # Right peg at (20, 8..9)
    fill_rect(img, 20, 8, 21, 9, ced[3])
    put_px(img, 20, 8, ced[5])
    put_px(img, 21, 9, bark[2])

    # Crisp inner highlight along front-left sapwood chamfer just inside the bark rim
    for x in range(5, 19):
        max_ty = max(ty for ty, (tx0, tx1) in top_spans.items() if tx0 <= x <= tx1)
        if max_ty - 1 >= 7:
            put_px(img, x, max_ty - 1, pine[6] if x < 14 else pine[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-hunters-cap-bench": (draw_hunters_cap_bench(), (48, 32)),
        "fa-wooden-hound-statue": (draw_wooden_hound_statue(), (32, 16)),
        "fa-split-log-peg-table": (draw_split_log_peg_table(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()