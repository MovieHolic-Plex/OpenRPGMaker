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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)

def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put(img, x, y, col)

def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        put(img, x, y, col)

def validate_image(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: Image mode is {img.mode}, expected RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_shuffleboard():
    """
    fa-tavern-shuffleboard: 48x32 px.
    A long narrow maple board rests on two red trestles, with raised side rails
    and three thick black pucks clustered against the far lip.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ced = PAL["cedar"]      # golden maple wood ramp
    flw = PAL["floorwood"]  # warm amber wood accents
    red = PAL["red"]        # red painted trestles
    kur = PAL["kuro"]       # thick black pucks
    ink = PAL["ink"]        # contact shadow
    pav = PAL["pavement"]

    # 1. Contact shadows under left & right trestles + soft under-table shadow
    fill_rect(img, 6, 28, 17, 29, pav[0])
    fill_rect(img, 30, 28, 41, 29, pav[0])
    hline(img, 7, 16, 28, ink[0])
    hline(img, 31, 40, 28, ink[0])
    hline(img, 18, 29, 28, pav[1])

    # 2. Back trestle legs (visible slightly behind/inner of front trestle legs)
    def draw_trestle(cx):
        # Back legs (darker red, slightly offset up/inward for 3/4 depth)
        for dy in range(9):
            y = 18 + dy
            bx_l = cx - 2 - (dy // 3)
            bx_r = cx + 2 + (dy // 3)
            put(img, bx_l - 1, y, red[0])
            put(img, bx_l, y, red[1])
            put(img, bx_l + 1, y, red[0])
            put(img, bx_r - 1, y, red[0])
            put(img, bx_r, y, red[1])
            put(img, bx_r + 1, y, red[0])

        # Under-board trestle top saddle beam
        fill_rect(img, cx - 4, 18, cx + 4, 19, red[1])
        hline(img, cx - 4, cx + 4, 20, red[0])

        # Front A-frame legs (bright red on left-facing planes, shaded right)
        for dy in range(10):
            y = 19 + dy
            lx = cx - 2 - (dy // 2)
            rx = cx + 2 + (dy // 2)

            # Left leg (3px wide + outlines)
            put(img, lx - 1, y, red[0])
            put(img, lx, y, red[4] if dy < 6 else red[3])
            put(img, lx + 1, y, red[3] if dy < 7 else red[2])
            put(img, lx + 2, y, red[0])

            # Right leg (3px wide + outlines, slightly shaded on right)
            put(img, rx - 2, y, red[0])
            put(img, rx - 1, y, red[3] if dy < 5 else red[2])
            put(img, rx, y, red[2] if dy < 7 else red[1])
            put(img, rx + 1, y, red[0])

        # Feet caps
        hline(img, cx - 7, cx - 4, 28, red[0])
        hline(img, cx + 4, cx + 7, 28, red[0])

        # Horizontal cross-brace bar across front A-frame
        hline(img, cx - 4, cx + 4, 23, red[0])
        hline(img, cx - 4, cx + 4, 24, red[4])
        put(img, cx + 3, 24, red[3])
        put(img, cx + 4, 24, red[2])
        hline(img, cx - 4, cx + 4, 25, red[0])
        # Little iron/dark pin bolts on brace
        put(img, cx - 3, 24, kur[1])
        put(img, cx + 3, 24, kur[1])

    draw_trestle(12)
    draw_trestle(35)

    # Central longitudinal stretcher bar connecting the two red trestles
    hline(img, 15, 32, 22, red[0])
    hline(img, 15, 32, 23, red[2])
    hline(img, 15, 23, 23, red[3])
    hline(img, 15, 32, 24, red[0])

    # 3. Shuffleboard Table Cradle / Box (x: 1..46, top plane y: 4..13, front face y: 14..19)
    # Outer wood outline of the whole board box
    fill_rect(img, 1, 4, 46, 18, ced[0])
    # Drop corners 1px for crisp crafted corners
    put(img, 1, 4, (0, 0, 0, 0))
    put(img, 46, 4, (0, 0, 0, 0))
    put(img, 2, 4, ced[0])
    put(img, 45, 4, ced[0])

    # Top plane: Back Raised Rail (y: 4..5)
    hline(img, 2, 45, 4, ced[0])
    hline(img, 2, 44, 5, ced[5])  # top-lit rail cap
    hline(img, 36, 45, 5, ced[4])
    hline(img, 3, 44, 6, ced[2])  # inner vertical shadow face of back rail

    # Left Raised End Lip (x: 1..3, y: 5..13)
    vline(img, 1, 5, 18, ced[0])
    vline(img, 2, 5, 13, ced[5])
    put(img, 2, 5, ced[6])  # top-left bright corner highlight
    vline(img, 3, 6, 12, ced[3])  # inner step down into gutter

    # Right Raised End Lip ("far lip" where pucks cluster! x: 44..46, y: 5..13)
    vline(img, 46, 5, 18, ced[0])
    vline(img, 45, 5, 13, ced[4])
    vline(img, 44, 6, 12, ced[1])  # inner shadow face facing left against pucks

    # Gutter / climatic moat around maple playing surface (dark recessed channel)
    hline(img, 3, 44, 6, ced[1])
    hline(img, 3, 44, 12, ced[1])
    vline(img, 4, 6, 12, ced[1])
    vline(img, 43, 6, 12, ced[0])

    # Smooth waxed Maple Playing Deck (x: 5..42, y: 7..11) -> 5px tall smooth maple strip
    for y in range(7, 12):
        base = ced[5] if y in (7, 8) else (ced[4] if y in (9, 10) else ced[3])
        for x in range(5, 43):
            col = base
            # Subtle maple plank longitudinal grain & top-left sheen
            if y == 7 and x < 34:
                col = ced[6]
            elif y == 8 and (x % 11 in (2, 3, 4)) and x < 36:
                col = ced[6]
            elif y == 10 and (x % 9 in (5, 6)):
                col = flw[4]
            elif x > 39 and y >= 9:
                col = ced[3]
            put(img, x, y, col)

    # Shuffleboard foul & scoring lines across the maple deck
    for sy in range(7, 12):
        put(img, 11, sy, ced[2])   # near lag line
        put(img, 29, sy, ced[2])   # far scoring zone 1
        put(img, 35, sy, ced[2])   # far scoring zone 2
        put(img, 40, sy, ced[2])   # 3-point line near far lip

    # Tiny scoring numerals/marks hinted in dark wood
    put(img, 32, 9, ced[3])
    put(img, 37, 9, ced[3])

    # Front Raised Side Rail Top (y: 13)
    hline(img, 2, 45, 13, ced[5])
    hline(img, 2, 22, 13, ced[6])  # bright top-left highlight along front rail edge
    hline(img, 38, 45, 13, ced[4])

    # Front Side Rail & Apron Vertical Face (3/4 front elevation y: 14..18)
    # y=14: upper rail molding bevel
    hline(img, 2, 45, 14, ced[4])
    hline(img, 2, 18, 14, ced[5])
    hline(img, 38, 45, 14, ced[3])

    # y=15..17: solid maple cabinet front face with recessed side-panel detail
    for y in range(15, 18):
        shade = ced[3] if y == 15 else (ced[2] if y == 16 else ced[1])
        hline(img, 2, 45, y, shade)

    # Recessed decorative panels on front apron
    fill_rect(img, 5, 15, 22, 16, ced[2])
    hline(img, 5, 22, 15, ced[1])
    hline(img, 5, 22, 17, ced[3])

    fill_rect(img, 25, 15, 42, 16, ced[2])
    hline(img, 25, 42, 15, ced[1])
    hline(img, 35, 42, 16, ced[1])
    hline(img, 25, 36, 17, ced[3])

    # Brass/dark rivets or corner brackets on cabinet corners
    fill_rect(img, 2, 14, 3, 17, ced[1])
    put(img, 2, 15, flw[4])
    fill_rect(img, 44, 14, 45, 17, ced[1])
    put(img, 45, 15, ced[2])

    # Bottom outline of board box
    hline(img, 1, 46, 18, ced[0])

    # 4. Three Thick Black Pucks clustered against the far (right) lip (around x: 35..43, y: 6..11)
    def draw_puck(px, py):
        """
        Draws a 4x4 thick 3D black puck at top-left (px, py):
        Top cap (2px high) + thick dark cylinder front rim (2px high)
        """
        # Contact drop shadow on maple board to right/bottom
        put(img, px + 4, py + 2, ced[2])
        put(img, px + 4, py + 3, ced[1])
        # Puck body (4w x 3h + outline/thickness = 4x4)
        # Row 0: top edge
        put(img, px + 1, py, kur[0])
        put(img, px + 2, py, kur[0])
        # Row 1: shiny black/charcoal top cap with top-left specular dot
        put(img, px, py + 1, kur[0])
        put(img, px + 1, py + 1, kur[5])  # specular glint
        put(img, px + 2, py + 1, kur[3])  # dark iron top
        put(img, px + 3, py + 1, kur[0])
        # Row 2: thick side wall of puck
        put(img, px, py + 2, kur[0])
        put(img, px + 1, py + 2, kur[2])
        put(img, px + 2, py + 2, kur[1])
        put(img, px + 3, py + 2, kur[0])
        # Row 3: bottom rim outline sitting on board
        put(img, px + 1, py + 3, kur[0])
        put(img, px + 2, py + 3, kur[0])

    # Back-most puck tucked near upper-right corner of far lip
    draw_puck(38, 6)
    # Middle-left puck slightly behind/left in cluster
    draw_puck(34, 8)
    # Front-most puck right up against the far lip edge (overlaps slightly in front)
    draw_puck(39, 9)

    return img


def draw_boot_scraper():
    """
    fa-saloon-boot-scraper: 16x16 px.
    A squat cast-iron boar stands on four short feet, with a broad rust-red brush
    along its back and two blunt ivory tusks framing its snout.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    kur = PAL["kuro"]     # dark cast-iron ramp
    brx = PAL["brick"]    # rust-red stiff bristle brush
    red = PAL["red"]      # bright rust bristle tips
    crm = PAL["cream"]    # blunt ivory tusks
    pav = PAL["pavement"] # soft ground shadow

    # 1. Ground contact shadow (y: 13..15)
    hline(img, 2, 13, 14, pav[0])
    hline(img, 3, 12, 15, pav[1])
    put(img, 1, 14, pav[1])
    put(img, 14, 14, pav[1])

    # 2. Far-side short cast-iron feet peeking behind (3/4 perspective depth)
    # Far-left (front-right of boar) foot at x=2, y=12..13
    put(img, 2, 12, kur[1])
    put(img, 2, 13, kur[0])
    # Far-right (hind-right of boar) foot at x=9, y=12..13
    put(img, 9, 12, kur[1])
    put(img, 9, 13, kur[0])

    # 3. Squat Cast-Iron Boar Body + Head facing Left (3/4 front-left view)
    # Boar occupies x: 1..14, y: 4..14
    # Cast-iron ears & brow top (x: 3..5, y: 4..5)
    put(img, 3, 4, kur[0])
    put(img, 5, 4, kur[0])
    put(img, 3, 5, kur[3])  # left ear top-lit
    put(img, 4, 5, kur[2])  # head crown
    put(img, 5, 5, kur[1])  # right ear shaded

    # Broad Rust-Red Brush inset along the boar's wide flat back (x: 6..12, y: 3..7)
    # Top plane of bristle pad clearly visible (y: 3..5) + front bristle wall (y: 6..7)
    hline(img, 6, 12, 3, brx[0])  # dark rust top outline
    # Top surface of brush bristles (checker/textured bristle tufts, top-left lit)
    put(img, 6, 4, brx[0])
    put(img, 7, 4, red[4])
    put(img, 8, 4, brx[5])
    put(img, 9, 4, red[4])
    put(img, 10, 4, brx[4])
    put(img, 11, 4, red[3])
    put(img, 12, 4, brx[3])
    put(img, 13, 4, brx[0])

    put(img, 6, 5, brx[5])
    put(img, 7, 5, brx[4])
    put(img, 8, 5, red[3])
    put(img, 9, 5, brx[3])
    put(img, 10, 5, red[3])
    put(img, 11, 5, brx[3])
    put(img, 12, 5, brx[2])
    put(img, 13, 5, brx[0])

    # Front vertical face of thick brush bristles above iron saddle rim (y: 6..7)
    put(img, 6, 6, brx[4])
    put(img, 7, 6, brx[2])
    put(img, 8, 6, brx[3])
    put(img, 9, 6, brx[2])
    put(img, 10, 6, brx[3])
    put(img, 11, 6, brx[1])
    put(img, 12, 6, brx[2])
    put(img, 13, 6, brx[0])

    hline(img, 6, 12, 7, brx[1])  # brush base tucked into iron tray
    put(img, 7, 7, brx[2])
    put(img, 9, 7, brx[2])

    # Cast-iron Boar Head, Snout, Shoulder & Squat Rump (y: 6..12)
    # Head & heavy brow (x: 2..5, y: 6..10)
    put(img, 2, 6, kur[0])
    put(img, 3, 6, kur[4])  # top-left brow highlight
    put(img, 4, 6, kur[3])
    put(img, 5, 6, kur[2])

    # Snout protruding left (x: 1..5, y: 7..10)
    put(img, 1, 7, kur[0])
    put(img, 2, 7, kur[4])  # top plane of blunt snout
    put(img, 3, 7, kur[3])
    put(img, 4, 7, kur[1])  # small fierce recessed eye socket
    put(img, 5, 7, kur[3])

    put(img, 1, 8, kur[3])  # snout tip highlight
    put(img, 2, 8, kur[2])  # snout bridge
    put(img, 3, 8, kur[2])
    put(img, 4, 8, kur[3])  # cheek ridge
    put(img, 5, 8, kur[2])

    # Cast-iron scraper saddle rim & heavy squat barrel torso (x: 6..14, y: 8..11)
    # y=8: raised cast-iron tray lip holding the rust brush + curled iron tail stub at x=14
    hline(img, 6, 13, 8, kur[3])
    put(img, 6, 8, kur[4])   # bright iron lip catchlight
    put(img, 7, 8, kur[4])
    put(img, 12, 8, kur[2])
    put(img, 13, 8, kur[1])
    put(img, 14, 7, kur[0])  # curly iron tail stub
    put(img, 14, 8, kur[2])
    put(img, 14, 9, kur[0])

    # y=9: thick cast-iron barrel flank & lower jaw
    put(img, 1, 9, kur[0])
    put(img, 2, 9, kur[1])
    put(img, 3, 9, kur[1])
    put(img, 4, 9, kur[2])
    put(img, 5, 9, kur[3])   # shoulder muscle highlight
    put(img, 6, 9, kur[3])
    put(img, 7, 9, kur[2])
    put(img, 8, 9, kur[2])
    put(img, 9, 9, kur[2])
    put(img, 10, 9, kur[1])
    put(img, 11, 9, kur[2])  # hindquarter curve
    put(img, 12, 9, kur[1])
    put(img, 13, 9, kur[0])

    # y=10: heavy iron belly & scraper bar underside
    hline(img, 2, 13, 10, kur[1])
    put(img, 2, 10, kur[0])
    put(img, 5, 10, kur[2])
    put(img, 6, 10, kur[2])
    put(img, 13, 10, kur[0])

    # y=11: belly underside outline + transition into four short sturdy feet
    hline(img, 3, 12, 11, kur[0])

    # 4. Near-side short thick cast-iron feet (planted firmly on y: 12..14)
    # Near front foot (x: 4..5, y: 11..14)
    fill_rect(img, 4, 11, 5, 13, kur[2])
    put(img, 4, 12, kur[3])  # top-left lit leg edge
    put(img, 5, 13, kur[1])
    vline(img, 3, 12, 13, kur[0])
    vline(img, 6, 12, 13, kur[0])
    hline(img, 4, 5, 14, kur[0])

    # Near hind foot (x: 11..12, y: 11..14)
    fill_rect(img, 11, 11, 12, 13, kur[1])
    put(img, 11, 12, kur[2])
    vline(img, 10, 12, 13, kur[0])
    vline(img, 13, 12, 13, kur[0])
    hline(img, 11, 12, 14, kur[0])

    # Enhance far-left foot so all 4 short feet read distinctly at 1x
    put(img, 1, 12, kur[0])
    put(img, 2, 11, kur[2])
    put(img, 2, 12, kur[1])
    put(img, 2, 13, kur[0])

    # Enhance far-right hind foot (x: 8..9)
    put(img, 8, 12, kur[0])
    put(img, 9, 11, kur[1])
    put(img, 9, 12, kur[1])
    put(img, 9, 13, kur[0])

    # 5. Two Blunt Ivory Tusks framing its snout (high-contrast cream ramp!)
    # Far/left tusk curving up around left edge of snout (x: 0..1, y: 8..9)
    put(img, 0, 8, crm[5])   # blunt ivory tip
    put(img, 0, 9, crm[3])   # ivory base curve
    put(img, 1, 9, crm[1])   # socket shadow

    # Near/right tusk curving up on near cheek framing the snout (x: 3..4, y: 9..10)
    put(img, 3, 8, crm[6])   # bright ivory tip catching top-left light
    put(img, 3, 9, crm[4])   # thick blunt tusk body
    put(img, 4, 9, crm[2])   # shaded underside of tusk

    return img


def draw_onion_basket():
    """
    fa-onion-braid-basket: 16x32 px.
    A bulging floor sack of open brown netting holds large copper onions,
    with pale shoots jutting from its mouth and one bulb pushing through the front mesh.
    """
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    cha = PAL["cha"]          # warm brown cord / netting sack
    wd = PAL["wood"]          # dark rope knots & outlines
    org = PAL["orange"]       # rich copper onion skins
    flw = PAL["floorwood"]    # burnished copper midtones
    crm = PAL["cream"]        # papery onion roots / pale shoots tips
    mos = PAL["moss"]         # pale greenish-ivory shoots
    mid = PAL["midori"]       # pale sage shoot highlights
    pav = PAL["pavement"]     # soft floor contact shadow
    ink = PAL["ink"]

    # 1. Soft floor contact shadow at bottom (y: 28..30)
    hline(img, 3, 12, 30, pav[0])
    hline(img, 2, 13, 29, ink[0])
    put(img, 1, 29, pav[1])
    put(img, 14, 29, pav[1])

    # 2. Helper to draw a plump copper onion bulb with specular highlight & longitudinal ribs
    def draw_onion(cx, cy, rx, ry, bright_boost=0):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx = (x - cx) / max(1.0, rx + 0.35)
                dy = (y - cy) / max(1.0, ry + 0.35)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Outermost dark copper skin edge
                    if d2 > 0.74:
                        col = org[0] if (dx > 0.1 or dy > 0.2) else org[1]
                    else:
                        # Top-left lighting calculation
                        light = -dx * 0.65 - dy * 0.55
                        idx = 3 + bright_boost
                        if light > 0.42:
                            idx = 5
                        elif light > 0.12:
                            idx = 4
                        elif light > -0.22:
                            idx = 3
                        elif light > -0.52:
                            idx = 2
                        else:
                            idx = 1
                        idx = max(1, min(5, idx))
                        col = org[idx]
                        # Subtle onion skin ribbing
                        if idx in (3, 4) and ((x - cx) % 2 == 0) and abs(dy) < 0.5:
                            col = flw[min(5, idx)]
                    put(img, x, y, col)

    # 3. Sack Interior Back Rim (3/4 top-down open mouth ellipse at y: 7..13)
    # Back inner shadow of open brown sack mouth
    for y in range(7, 13):
        for x in range(3, 13):
            dx = (x - 7.5) / 5.2
            dy = (y - 9.8) / 3.0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, wd[0] if y > 9 else cha[1])

    # Back rim cord of the open sack mouth (y: 6..9)
    hline(img, 4, 11, 6, wd[0])
    hline(img, 4, 10, 7, cha[5])
    put(img, 11, 7, cha[3])
    put(img, 3, 7, wd[0])
    put(img, 12, 7, wd[0])
    put(img, 2, 8, wd[0])
    put(img, 3, 8, cha[5])
    put(img, 12, 8, cha[3])
    put(img, 13, 8, wd[0])

    # 4. Pale Shoots jutting from the open mouth (y: 1..9)
    # Left shoot curving up-left (x: 4..6, y: 1..8)
    shoot_pixels_left = [
        (4, 1, crm[5]), (3, 1, mos[2]),
        (4, 2, mos[5]), (5, 2, crm[6]), (3, 2, mos[1]),
        (5, 3, mos[5]), (6, 3, mos[4]), (4, 3, mos[1]),
        (5, 4, mos[4]), (6, 4, mos[3]),
        (6, 5, mos[4]), (7, 5, mos[2]),
        (6, 6, mos[3]), (7, 6, mos[2]),
    ]
    # Center tall shoot reaching y=0..7 (x: 7..9)
    shoot_pixels_mid = [
        (8, 0, mos[2]),
        (8, 1, crm[6]), (9, 1, mos[3]), (7, 1, mos[1]),
        (8, 2, mos[5]), (9, 2, mos[4]), (7, 2, mos[1]),
        (8, 3, mos[5]), (9, 3, mos[3]),
        (8, 4, mos[4]), (9, 4, mos[2]),
        (8, 5, mos[3]), (9, 5, mos[2]),
    ]
    # Right shoot curving up-right (x: 10..13, y: 2..8)
    shoot_pixels_right = [
        (12, 2, mos[2]), (13, 2, crm[5]),
        (11, 3, mos[4]), (12, 3, crm[5]), (13, 3, mos[2]),
        (10, 4, mos[4]), (11, 4, mos[3]), (12, 4, mos[1]),
        (10, 5, mos[3]), (11, 5, mos[2]),
        (10, 6, mos[2]), (11, 6, mos[1]),
    ]
    for sx, sy, scol in shoot_pixels_left + shoot_pixels_mid + shoot_pixels_right:
        put(img, sx, sy, scol)

    # 5. Large Copper Onions piled inside the sack (both at top mouth & visible through open front mesh!)
    # First fill bulging sack silhouette background (dark interior cavities between onions: wd[0] / org[0])
    sack_bounds = {}
    for y in range(9, 29):
        if y <= 12:
            lx, rx = 2, 13
        elif y <= 15:
            lx, rx = 2, 13
        elif y <= 24:
            lx, rx = 1, 14   # wide bulging belly of floor sack
        elif y <= 26:
            lx, rx = 2, 13
        elif y == 27:
            lx, rx = 3, 12
        else:
            lx, rx = 4, 11
        sack_bounds[y] = (lx, rx)
        for x in range(lx, rx + 1):
            put(img, x, y, wd[0])

    # Interior stacked copper onions inside the bulging sack (bottom to top)
    draw_onion(5, 25, 3, 3)            # bottom-left onion inside mesh
    draw_onion(11, 25, 3, 3)           # bottom-right onion inside mesh
    draw_onion(11, 19, 3, 3)           # mid-right onion inside mesh
    draw_onion(4, 17, 3, 3)            # mid-left onion inside mesh

    # Top-plane onions mounded visibly in the open 3/4 sack mouth (y: 7..14)
    draw_onion(5, 9, 3, 3, 1)          # top-left mouth onion catching bright light
    draw_onion(10, 9, 3, 3, 0)         # top-right mouth onion
    draw_onion(8, 11, 3, 3, 1)         # front-center mouth onion resting against front collar
    # Little papery crown necks connecting top onions to pale shoots
    put(img, 5, 6, crm[4])
    put(img, 6, 6, org[4])
    put(img, 8, 7, crm[4])
    put(img, 10, 6, crm[3])

    # 6. Open Brown Netting Mesh across the bulging floor sack body (y: 13..28)
    # Drawn BEFORE the escaping front bulb so that one bulb clearly pushes *through* the front mesh!
    for y in range(13, 29):
        lx, rx = sack_bounds[y]
        for x in range(lx, rx + 1):
            # Outer silhouette outline of the bulging brown cord sack
            if x == lx or x == rx or y == 28:
                if x == lx and y < 25:
                    put(img, x, y, cha[1])  # dark brown cord outline on lit left side
                else:
                    put(img, x, y, wd[0])   # darkest outline on shaded right/bottom
                continue
            if (y == 27 and (x == lx + 1 or x == rx - 1)):
                put(img, x, y, wd[0])
                continue

            # Open diamond brown cord mesh (spacing every 4px so large copper onions shine clearly through holes!)
            on_diag_1 = ((x + y) % 4 == 0)
            on_diag_2 = ((x - y) % 4 == 0)
            if on_diag_1 or on_diag_2:
                # Shade cord ramp from top-left (cha[6]/cha[5]) to bottom-right (cha[2]/cha[1])
                norm_x = (x - lx) / max(1, (rx - lx))
                norm_y = (y - 13) / 15.0
                shade_val = 1.0 - (norm_x * 0.58 + norm_y * 0.42)
                if on_diag_1 and on_diag_2:
                    # Thick knotted cord intersection!
                    if shade_val > 0.62:
                        col = cha[6]
                    elif shade_val > 0.35:
                        col = cha[5]
                    else:
                        col = cha[3]
                else:
                    if shade_val > 0.68:
                        col = cha[5]
                    elif shade_val > 0.42:
                        col = cha[4]
                    elif shade_val > 0.22:
                        col = cha[3]
                    else:
                        col = cha[2]
                put(img, x, y, col)

    # 7. Front Rolled Cord Collar / Drawstring Rim of the Open Sack Mouth (y: 11..14)
    # Clearly separates the 3/4 open top plane (y: 6..12) from the bulging netted front face (y: 14..28)
    rim_y_by_x = {
        2: 10, 3: 11, 4: 12, 5: 12, 6: 13, 7: 13, 8: 13, 9: 13, 10: 12, 11: 12, 12: 11, 13: 10
    }
    for x, ry in rim_y_by_x.items():
        top_col = cha[6] if x < 8 else (cha[5] if x < 11 else cha[4])
        bot_col = cha[4] if x < 8 else (cha[3] if x < 11 else cha[2])
        # Alternating rope twist texture
        if x % 2 == 0:
            top_col = cha[5] if x < 9 else cha[3]
        put(img, x, ry - 1, wd[0])   # crisp inner shadow line under onions
        put(img, x, ry, top_col)     # thick rope collar upper highlight
        put(img, x, ry + 1, bot_col) # thick rope collar lower curve
        put(img, x, ry + 2, wd[0])   # shadow under rolled collar

    # Drawstring knot & hanging cord tail on front-left of collar (x: 3..4, y: 12..16)
    put(img, 3, 12, cha[6])
    put(img, 4, 13, cha[5])
    put(img, 3, 14, cha[4])
    put(img, 3, 15, cha[3])

    # 8. ONE Prominent Copper Bulb Pushing Out Through a Stretched Hole in the Front Mesh!
    # Centered around (7, 21), protruding forward & slightly left with papery root tuft jutting out!
    # First draw stretched brown mesh cords bowing tightly around the protruding bulb (radius ~4)
    stretched_ring = [
        (4, 18, cha[5]), (5, 17, cha[6]), (6, 17, cha[6]), (7, 17, cha[5]), (8, 17, cha[5]), (9, 18, cha[4]),
        (3, 19, cha[5]), (10, 19, cha[3]),
        (3, 22, cha[4]), (10, 22, cha[2]),
        (4, 24, cha[3]), (5, 25, cha[3]), (8, 25, cha[2]), (9, 24, cha[2])
    ]
    for rx, ry, rcol in stretched_ring:
        put(img, rx, ry, rcol)

    # Cast shadow of the protruding onion bulb onto the lower-right mesh (x: 8..11, y: 22..25)
    for sx, sy in [(10, 21), (10, 22), (10, 23), (9, 24), (8, 24), (7, 25)]:
        put(img, sx, sy, wd[0])

    # Draw the hero protruding copper bulb ON TOP of the mesh (x: 4..9, y: 18..24)
    # 6x6 plump glossy copper sphere bursting out toward the viewer
    bulb_rows = {
        18: [(5, org[1]), (6, org[4]), (7, org[3]), (8, org[1])],
        19: [(4, org[1]), (5, org[5]), (6, org[5]), (7, org[4]), (8, org[3]), (9, org[0])],
        20: [(3, org[1]), (4, org[5]), (5, PAL["yellow"][5]), (6, org[5]), (7, org[4]), (8, org[3]), (9, org[0])],
        21: [(3, org[1]), (4, org[4]), (5, org[5]), (6, org[4]), (7, org[3]), (8, org[2]), (9, org[0])],
        22: [(4, org[1]), (5, org[4]), (6, org[3]), (7, org[2]), (8, org[1]), (9, org[0])],
        23: [(5, org[0]), (6, org[2]), (7, org[1]), (8, org[0])],
    }
    for by, row_pts in bulb_rows.items():
        for bx, bcol in row_pts:
            put(img, bx, by, bcol)

    # Papery cream root-end tuft poking right out of the protruding front onion bulb (x: 4..5, y: 22..24)
    put(img, 4, 22, crm[5])
    put(img, 3, 23, crm[6])  # bright dry papery root whisker
    put(img, 4, 23, crm[4])
    put(img, 5, 24, crm[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-tavern-shuffleboard": (draw_shuffleboard(), (48, 32)),
        "fa-saloon-boot-scraper": (draw_boot_scraper(), (16, 16)),
        "fa-onion-braid-basket": (draw_onion_basket(), (16, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()