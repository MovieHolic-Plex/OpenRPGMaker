import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


VALID_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, c):
        if not (0 <= x < self.w and 0 <= y < self.h):
            raise IndexError(f"Pixel ({x}, {y}) out of bounds for {self.w}x{self.h}")
        self.img.putpixel((x, y), c)

    def hline(self, x1, x2, y, c):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x, y1, y2, c):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def rect(self, x1, y1, x2, y2, c):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        self.draw.rectangle([x1, y1, x2, y2], fill=c)

    def row_str(self, x_start, y, pattern, mapping):
        for i, ch in enumerate(pattern):
            if ch != ".":
                self.px(x_start + i, y, mapping[ch])


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_royal_bath_slipper_chair():
    """
    fa-royal-bath-slipper-chair (32x32):
    A low rosewood bath chair takes the shape of a court slipper, with a high curled toe
    at the back, a scooped seat and a thick gold rim along the front.
    """
    c = SpriteCanvas(32, 32)

    # Rosewood ramp (aka)
    R = [col("aka", i) for i in range(7)]
    # Gold ramp (yellow)
    G = [col("yellow", i) for i in range(6)]
    # Contact shadows
    S0 = col("ink", 0)
    S1 = col("asphalt", 0)
    S2 = col("pavement", 0)

    # 1. Soft opaque contact shadow under the low slipper base
    c.hline(7, 24, 30, S1)
    c.px(7, 30, S2)
    c.px(24, 30, S2)
    c.hline(5, 26, 29, S0)
    c.px(5, 29, S1)
    c.px(26, 29, S1)

    # 2. High curled court-slipper toe at the back (y=1..12)
    m_back = {
        "0": R[0],
        "1": R[1],
        "2": R[2],
        "3": R[3],
        "4": R[4],
        "5": R[5],
        "6": R[6],
    }
    back_rows = [
        (13, 1, "000000"),
        (11, 2, "046666550"),
        (10, 3, "05555445540"),
        (9,  4, "0544432156630"),
        (9,  5, "04333210453520"),
        (9,  6, "0433321013310"),
        (8,  7, "045332120000"),
        (8,  8, "0543332210"),
        (7,  9, "054433322110"),
        (7, 10, "05422333322110"),
        (6, 11, "0541122333443210"),
        (5, 12, "054211122334443220"),
    ]
    for xs, y, pat in back_rows:
        c.row_str(xs, y, pat, m_back)

    # 3. Main slipper body, side walls, and concave scooped seat (y=13..28)
    for y in range(13, 29):
        if y == 13:
            xl, xr = 4, 26
        elif y <= 24:
            xl, xr = 4, 27
        elif y == 25:
            xl, xr = 4, 27
        elif y == 26:
            xl, xr = 5, 26
        elif y == 27:
            xl, xr = 5, 26
        else:
            xl, xr = 6, 25

        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c.px(x, y, R[0])
            else:
                # Convex exterior rosewood body shading (top-left light)
                nx = (x - 15.5) / 11.5
                if nx < -0.45:
                    shade = R[5] if y < 22 else R[4]
                elif nx < 0.05:
                    shade = R[4] if y < 24 else R[3]
                elif nx < 0.50:
                    shade = R[3] if y < 23 else R[2]
                else:
                    shade = R[1]
                c.px(x, y, shade)

    # Carve & shade the deep concave scooped seat bowl (y=13..20, x=7..24)
    for y in range(13, 21):
        if y == 13:
            sx1, sx2 = 7, 23
        elif y <= 18:
            sx1, sx2 = 7, 24
        elif y == 19:
            sx1, sx2 = 8, 23
        else:
            sx1, sx2 = 10, 21

        for x in range(sx1, sx2 + 1):
            # Concave bowl normal faces inward: inner left/top-left is shaded,
            # inner right/bottom-right catches top-left light directly.
            dx = (x - 15.5) / 9.0
            dy = (y - 16.0) / 4.5
            illum = dx * 0.72 + dy * 0.35
            if illum < -0.38:
                sc = R[1]
            elif illum < -0.05:
                sc = R[2]
            elif illum < 0.28:
                sc = R[3]
            elif illum < 0.58:
                sc = R[4]
            else:
                sc = R[5]
            c.px(x, y, sc)

    # Specular woodgrain sheen arc inside the scooped rosewood bowl
    for x, y in [(19, 15), (20, 15), (21, 16), (22, 17), (21, 18), (20, 18)]:
        c.px(x, y, R[6])
    # Subtle dark grain contour inside left hollow of scoop
    for x, y in [(8, 15), (8, 16), (9, 17), (10, 18), (11, 19)]:
        c.px(x, y, R[1])
    # Inner back shadow crease beneath backrest transition
    c.hline(9, 14, 12, R[1])

    # 4. Thick gold rim sweeping along the front & front-flanks (y=15..24)
    for x in range(4, 28):
        u = abs(x - 15.5) / 11.5
        y_top = int(round(20.2 - 5.2 * (u ** 2.1)))
        thickness = 4 if 7 <= x <= 24 else 3
        y_bot = y_top + thickness - 1

        # Outer left/right gold border outline
        if x in (4, 27):
            for yy in range(y_top, y_bot + 2):
                c.px(x, yy, G[0])
            c.px(x, y_top + 1, G[3] if x == 4 else G[1])
            continue

        # Inner seam separating scooped seat from raised thick gold rim
        if 7 <= x <= 24:
            c.px(x, y_top - 1, R[0] if x < 16 else G[0])

        # Top plane of thick gold rim
        if x < 9:
            top_c = G[4]
        elif x <= 16:
            top_c = G[5] if x % 2 == 0 else G[4]
        elif x <= 21:
            top_c = G[4]
        else:
            top_c = G[3]
        c.px(x, y_top, top_c)

        # Upper-front rounded gold molding
        if x <= 14:
            mid1_c = G[4]
        elif x <= 20:
            mid1_c = G[3]
        else:
            mid1_c = G[2]
        c.px(x, y_top + 1, mid1_c)

        # Lower-front gold face & embossed beading
        if thickness == 4:
            if x % 3 == 1 and 8 <= x <= 23:
                bead_c = G[5] if x < 15 else G[3]
            else:
                bead_c = G[3] if x < 13 else (G[2] if x < 20 else G[1])
            c.px(x, y_top + 2, bead_c)
            c.px(x, y_bot, G[2] if x < 14 else G[1])
        else:
            c.px(x, y_bot, G[2] if x < 15 else G[1])

        # Dark gold bottom outline of the thick rim
        c.px(x, y_bot + 1, G[0])

    # 5. Low rosewood slipper front molding, sole arch, and low bracket feet (y=25..29)
    # Rosewood sole welt highlight on lit front-left cheek
    c.hline(7, 12, 26, R[5])
    c.hline(13, 18, 26, R[3])
    c.hline(19, 24, 26, R[2])

    # Bottom outline & low sculpted slipper feet pads
    # Left foot pad (x=6..11, y=28..29)
    c.hline(6, 11, 28, R[3])
    c.px(6, 28, R[0])
    c.px(7, 28, R[4])
    c.px(11, 28, R[0])
    c.hline(6, 11, 29, R[0])

    # Recessed central sole arch (x=12..19, y=28)
    c.hline(12, 19, 27, R[2])
    c.hline(12, 19, 28, R[0])

    # Right foot pad (x=20..25, y=28..29)
    c.hline(20, 25, 28, R[1])
    c.px(20, 28, R[0])
    c.px(21, 28, R[2])
    c.px(25, 28, R[0])
    c.hline(20, 25, 29, R[0])

    return c.img


def draw_diplomats_writing_trunk():
    """
    fa-diplomats-writing-trunk (32x32):
    An upright blue traveling trunk unfolds into a sloped writing desk, with a broad cream
    blotter on the open flap and two brass-bound feet planted beneath it.
    """
    c = SpriteCanvas(32, 32)

    B = [col("blue", i) for i in range(6)]
    G = [col("yellow", i) for i in range(6)]
    CR = [col("cream", i) for i in range(7)]
    W = [col("wood", i) for i in range(6)]
    GL = [col("glass", i) for i in range(7)]
    RD = col("red", 3)
    TL = col("teal", 3)
    MP = col("maple", 3)

    S0 = col("ink", 0)
    S1 = col("asphalt", 0)
    S2 = col("pavement", 0)

    # 1. Ground contact shadow under the two planted feet (keeping daylight gap at y=28..29)
    c.hline(4, 11, 30, S0)
    c.px(4, 30, S1)
    c.px(11, 30, S1)
    c.hline(12, 19, 30, S2)
    c.hline(20, 27, 30, S0)
    c.px(20, 30, S1)
    c.px(27, 30, S1)

    # 2. Top plane of upright blue traveling trunk (x=5..26, y=1..7)
    c.rect(5, 1, 26, 7, B[4])
    c.hline(6, 25, 1, B[0])
    c.hline(6, 21, 2, B[5])
    c.vline(5, 2, 6, B[0])
    c.vline(26, 2, 6, B[0])
    c.vline(6, 2, 6, B[5])
    c.rect(22, 2, 25, 6, B[3])
    c.hline(6, 25, 7, B[0])

    # Brass corner brackets on top plane
    for bx1, bx2, light_side in [(5, 7, True), (24, 26, False)]:
        # Back corners (y=1..3)
        c.rect(bx1, 1, bx2, 3, G[4] if light_side else G[3])
        c.hline(bx1, bx2, 1, G[0])
        c.vline(bx1 if light_side else bx2, 1, 3, G[0])
        if light_side:
            c.px(bx1 + 1, 2, G[5])
        # Front-top corners (y=5..7)
        c.rect(bx1, 5, bx2, 7, G[4] if light_side else G[2])
        c.hline(bx1, bx2, 7, G[0])
        c.vline(bx1 if light_side else bx2, 5, 7, G[0])

    # Vertical brass straps across top plane (x=10..11 and x=20..21)
    for sx, hi, mid in [(10, G[5], G[4]), (20, G[4], G[3])]:
        c.px(sx, 1, G[0])
        c.px(sx + 1, 1, G[0])
        for yy in range(2, 7):
            c.px(sx, yy, hi)
            c.px(sx + 1, yy, mid)
        c.px(sx, 7, G[1])
        c.px(sx + 1, 7, G[0])

    # Recessed brass carrying handle / diplomat crest plate on top (x=14..17, y=3..5)
    c.rect(14, 3, 17, 5, G[1])
    c.hline(14, 17, 3, G[4])
    c.px(14, 4, G[3])
    c.px(17, 4, G[2])
    c.hline(15, 16, 4, B[2])

    # 3. Open interior desk compartment / pigeonholes (x=5..26, y=8..11)
    # Blue trunk side walls
    for yy in range(8, 12):
        c.px(5, yy, B[0])
        c.px(6, yy, B[3])
        c.px(25, yy, B[1])
        c.px(26, yy, B[0])

    # Mahogany interior organizer cubbies (x=7..24, y=8..11)
    c.rect(7, 8, 24, 11, W[1])
    c.hline(7, 24, 8, W[0])
    c.vline(7, 8, 11, W[0])
    c.vline(24, 8, 11, W[0])
    # Cubby vertical dividers
    c.vline(12, 9, 11, W[4])
    c.vline(19, 9, 11, W[3])

    # Left cubby (x=8..11): cream diplomatic letters + tiny red wax seal
    c.rect(8, 9, 11, 11, CR[5])
    c.hline(8, 11, 9, CR[6])
    c.px(10, 10, RD)
    c.px(11, 11, CR[3])

    # Center cubby (x=13..18): small valet drawer with brass knob
    c.rect(13, 9, 18, 11, W[3])
    c.hline(13, 18, 9, W[4])
    c.hline(13, 18, 11, W[1])
    c.px(15, 10, G[5])
    c.px(16, 10, G[3])

    # Right cubby (x=20..23): miniature ledger spines & glass inkwell
    c.vline(20, 9, 11, MP)
    c.vline(21, 9, 11, TL)
    c.px(22, 9, G[4])
    c.px(23, 9, G[2])
    c.px(22, 10, GL[5])
    c.px(23, 10, GL[3])
    c.px(22, 11, GL[2])
    c.px(23, 11, GL[1])

    # Diagonal brass folding stays at outer hinges (y=10..12)
    c.px(4, 11, G[0])
    c.px(5, 10, G[4])
    c.px(5, 11, G[3])
    c.px(26, 10, G[3])
    c.px(26, 11, G[2])
    c.px(27, 11, G[0])

    # 4. Unfolded sloped writing desk flap (y=12..21, flaring x=4..27 out to x=3..28)
    # Hinge line at y=12
    c.hline(4, 27, 12, B[0])
    # Brass hinges
    c.hline(8, 9, 12, G[4])
    c.hline(22, 23, 12, G[3])

    for y in range(13, 20):
        xl, xr = (4, 27) if y <= 14 else (3, 28)
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c.px(x, y, B[0])
            elif x < 16:
                c.px(x, y, B[4] if x <= xl + 2 else B[3])
            else:
                c.px(x, y, B[3] if x < xr - 2 else B[2])

    # Brass corner mounts on front of open desk flap (y=17..19)
    for bx1, bx2, hi, mid in [(3, 5, G[5], G[4]), (26, 28, G[3], G[2])]:
        c.rect(bx1, 17, bx2, 19, mid)
        c.vline(bx1 if bx1 == 3 else bx2, 17, 19, G[0])
        if bx1 == 3:
            c.px(4, 17, hi)
            c.px(4, 18, hi)

    # Broad cream blotter on the open sloped flap (x=6..25, y=13..18)
    c.rect(6, 13, 25, 18, CR[5])
    # Smooth top-left to bottom-right illumination across the blotter
    c.hline(6, 22, 13, CR[6])
    c.vline(6, 13, 16, CR[6])
    c.hline(7, 16, 14, CR[6])
    c.rect(18, 16, 25, 18, CR[4])
    c.hline(7, 24, 18, CR[4])
    c.hline(19, 25, 18, CR[3])
    c.vline(25, 14, 18, CR[3])

    # Crisp blue leather/brass corner pockets holding the cream blotter
    for cx, cy in [(6, 13), (25, 13), (6, 18), (25, 18)]:
        c.px(cx, cy, G[3] if cx == 25 else G[4])
    c.px(7, 13, B[3])
    c.px(6, 14, B[3])
    c.px(24, 13, B[2])
    c.px(25, 14, B[2])
    c.px(7, 18, B[2])
    c.px(6, 17, B[3])
    c.px(24, 18, B[1])
    c.px(25, 17, B[2])

    # Front thickness edge of the projecting desk flap (y=20..21, x=3..28)
    c.hline(3, 15, 20, B[2])
    c.hline(16, 28, 20, B[1])
    c.px(3, 20, G[0])
    c.hline(4, 5, 20, G[3])
    c.hline(26, 27, 20, G[2])
    c.px(28, 20, G[0])
    # Central recessed brass lock latch plate on front lip
    c.hline(14, 17, 20, G[4])
    c.px(15, 20, G[1])
    c.px(16, 20, G[5])

    # Overhanging flap bottom outline (y=21)
    c.hline(3, 28, 21, B[0])
    c.hline(3, 5, 21, G[0])
    c.hline(14, 17, 21, G[0])
    c.hline(26, 28, 21, G[0])

    # 5. Lower upright blue trunk body beneath overhanging flap (x=5..26, y=22..26)
    # Overhang cast shadow row at y=22
    c.hline(5, 26, 22, B[0])
    c.hline(6, 14, 22, B[1])
    c.hline(10, 11, 22, G[1])
    c.hline(20, 21, 22, G[1])

    for y in range(23, 26):
        c.px(5, y, B[0])
        c.px(6, y, G[3] if y == 25 else B[3])
        c.hline(7, 15, y, B[3])
        c.hline(16, 24, y, B[2] if y < 25 else B[1])
        c.px(25, y, G[2] if y == 25 else B[1])
        c.px(26, y, B[0])
        # Continuation of vertical brass trunk straps
        c.px(10, y, G[4])
        c.px(11, y, G[3])
        c.px(20, y, G[3])
        c.px(21, y, G[2])

    # Lower drawer brass keyhole escutcheon
    c.px(15, 24, G[4])
    c.px(16, 24, G[2])

    # Bottom trunk rail at y=26
    c.hline(5, 26, 26, B[0])
    c.hline(10, 11, 26, G[1])
    c.hline(20, 21, 26, G[1])

    # 6. Two sturdy brass-bound feet planted beneath the trunk (y=26..29)
    # Left planted foot (x=5..10, y=26..29)
    c.rect(5, 26, 10, 29, G[0])
    # Brass top & side bindings clasping wooden foot block
    c.hline(6, 9, 26, G[4])
    c.px(6, 26, G[5])
    c.px(6, 27, G[5])
    c.px(6, 28, G[4])
    c.px(9, 27, G[3])
    c.px(9, 28, G[2])
    # Wood core inside brass bindings
    c.px(7, 27, W[4])
    c.px(8, 27, W[3])
    # Thick bottom brass shoe / ferrule
    c.hline(6, 9, 28, G[3])
    c.px(6, 28, G[5])
    c.px(7, 28, G[4])

    # Right planted foot (x=21..26, y=26..29)
    c.rect(21, 26, 26, 29, G[0])
    c.hline(22, 25, 26, G[3])
    c.px(22, 26, G[4])
    c.px(22, 27, G[4])
    c.px(22, 28, G[3])
    c.px(25, 27, G[2])
    c.px(25, 28, G[1])
    # Wood core inside brass bindings
    c.px(23, 27, W[3])
    c.px(24, 27, W[2])
    # Thick bottom brass shoe / ferrule
    c.hline(22, 25, 28, G[2])
    c.px(22, 28, G[4])
    c.px(23, 28, G[3])

    # Under-apron depth shadow at y=27 between the two planted feet (y=28..29 stays transparent air)
    c.hline(11, 20, 27, S0)

    return c.img


def draw_royal_bedside_stepstool():
    """
    fa-royal-bedside-stepstool (32x16):
    A single broad bedside footstool has a plum velvet top and two thick gold tassels
    dropping between its short outward-curved walnut feet.
    """
    c = SpriteCanvas(32, 16)

    # Plum velvet ramp combining pink[0..4] and rooftile[0..1]
    V0 = col("rooftile", 0)  # deepest plum-purple outline
    V1 = col("pink", 0)      # dark plum velvet outline
    V2 = col("rooftile", 1)  # deep plum velvet shadow
    V3 = col("pink", 1)      # mid-dark plum velvet
    V4 = col("pink", 2)      # lit royal plum velvet
    V5 = col("pink", 3)      # velvet plush highlight
    V6 = col("pink", 4)      # soft velvet luster glint

    # Walnut wood ramp
    W = [col("wood", i) for i in range(6)]
    # Gold tassels & piping ramp
    G = [col("yellow", i) for i in range(6)]

    # Contact shadows
    S0 = col("ink", 0)
    S1 = col("asphalt", 0)
    S2 = col("pavement", 0)

    # 1. Floor contact shadow (y=14..15), keeping air gap around dropping tassels at y=14
    c.hline(1, 6, 15, S1)
    c.px(1, 15, S2)
    c.hline(7, 24, 15, S2)
    c.hline(9, 13, 15, S1)
    c.hline(18, 22, 15, S1)
    c.hline(25, 30, 15, S1)
    c.px(30, 15, S2)

    c.hline(5, 7, 14, S1)
    c.hline(24, 26, 14, S1)

    # 2. Broad plum velvet cushion top plane (y=1..6, ~43% of stool height)
    c.hline(5, 22, 1, V1)
    c.hline(23, 26, 1, V0)

    # y=2: upper plush swell
    c.px(4, 2, V1)
    c.hline(5, 11, 2, V5)
    c.hline(7, 10, 2, V6)
    c.hline(12, 21, 2, V4)
    c.hline(22, 26, 2, V3)
    c.px(27, 2, V0)

    # y=3..5: broad velvet top plane
    for y in range(3, 6):
        c.px(3, y, V1)
        for x in range(4, 28):
            if x < 9:
                vc = V5 if y < 5 else V4
            elif x < 19:
                vc = V4
            elif x < 24:
                vc = V3
            else:
                vc = V2
            c.px(x, y, vc)
        c.px(28, y, V0)

    # Three plush diamond button-tufts across the plum velvet top
    for tx in (9, 16, 22):
        c.px(tx, 4, V2)
        c.px(tx - 1, 3, V6 if tx < 18 else V5)
        c.px(tx + 1, 4, V3 if tx < 22 else V1)
        c.px(tx, 3, V3)

    # y=6: rounded front top roll of plum velvet cushion
    c.px(3, 6, V1)
    c.hline(4, 14, 6, V5)
    c.hline(15, 22, 6, V4)
    c.hline(23, 27, 6, V3)
    c.px(28, 6, V0)

    # 3. Front vertical cushion face & braided gold welt trim (y=7..8)
    c.px(3, 7, V1)
    c.hline(4, 14, 7, V3)
    c.hline(15, 23, 7, V2)
    c.hline(24, 27, 7, V1)
    c.px(28, 7, V0)
    # Tuft pleats on front cushion face
    for tx in (9, 16, 22):
        c.px(tx, 7, V1)

    # Braided gold cord piping along y=8
    c.px(3, 8, G[0])
    for x in range(4, 28):
        if x < 15:
            c.px(x, 8, G[4] if x % 2 == 0 else G[3])
        elif x < 23:
            c.px(x, 8, G[3] if x % 2 == 0 else G[2])
        else:
            c.px(x, 8, G[2] if x % 2 == 0 else G[1])
    c.px(28, 8, G[0])

    # 4. Carved walnut frame rail (y=9..10)
    c.px(3, 9, W[0])
    c.hline(4, 12, 9, W[4])
    c.hline(5, 8, 9, W[5])
    c.hline(13, 21, 9, W[3])
    c.hline(22, 27, 9, W[2])
    c.px(28, 9, W[0])

    # Lower scalloped walnut rail edge at y=10 (recessed arch between feet)
    c.hline(7, 24, 10, W[0])
    c.hline(14, 17, 10, W[1])

    # Back walnut feet peeking behind for 3/4 perspective depth (y=10..12)
    c.rect(6, 10, 8, 12, W[1])
    c.vline(6, 10, 12, W[0])
    c.vline(8, 10, 12, W[0])
    c.hline(6, 8, 12, W[0])

    c.rect(23, 10, 25, 12, W[1])
    c.vline(23, 10, 12, W[0])
    c.vline(25, 10, 12, W[0])
    c.hline(23, 25, 12, W[0])

    # 5. Short outward-curved walnut front feet (y=9..14, flaring out to x=1 and x=30)
    m_wood = {
        "0": W[0],
        "1": W[1],
        "2": W[2],
        "3": W[3],
        "4": W[4],
        "5": W[5],
    }
    left_foot = [
        (3,  9, "0543"),
        (2, 10, "05431"),
        (2, 11, "04320"),
        (1, 12, "05420"),
        (1, 13, "04310"),
        (1, 14, "0000"),
    ]
    for xs, y, pat in left_foot:
        c.row_str(xs, y, pat, m_wood)

    right_foot = [
        (25,  9, "2320"),
        (25, 10, "13210"),
        (25, 11, "02310"),
        (26, 12, "02310"),
        (26, 13, "01210"),
        (27, 14, "0000"),
    ]
    for xs, y, pat in right_foot:
        c.row_str(xs, y, pat, m_wood)

    # 6. Two thick gold tassels dropping between the outward-curved walnut feet (y=8..13)
    m_gold = {
        "0": G[0],
        "1": G[1],
        "2": G[2],
        "3": G[3],
        "4": G[4],
        "5": G[5],
    }
    # Left thick gold tassel (x=9..13, 5px wide flared fringe skirt)
    left_tassel = [
        (10,  8, "153"),
        (10,  9, "042"),
        (9,  10, "05430"),
        (9,  11, "05420"),
        (9,  12, "04130"),
        (9,  13, "03020"),
    ]
    for xs, y, pat in left_tassel:
        c.row_str(xs, y, pat, m_gold)

    # Right thick gold tassel (x=18..22, 5px wide flared fringe skirt)
    right_tassel = [
        (19,  8, "153"),
        (19,  9, "041"),
        (18, 10, "05420"),
        (18, 11, "04320"),
        (18, 12, "03120"),
        (18, 13, "02010"),
    ]
    for xs, y, pat in right_tassel:
        c.row_str(xs, y, pat, m_gold)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-royal-bath-slipper-chair", 32, 32, draw_royal_bath_slipper_chair),
        ("fa-diplomats-writing-trunk", 32, 32, draw_diplomats_writing_trunk),
        ("fa-royal-bedside-stepstool", 32, 16, draw_royal_bedside_stepstool),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()