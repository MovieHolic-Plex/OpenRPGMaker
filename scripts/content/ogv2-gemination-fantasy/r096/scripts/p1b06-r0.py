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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for cols in RAMPS.values()
    for rgba in cols
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([x0, y0, x1, y1], fill=color)

    def poly(self, pts, color):
        self.draw.polygon(pts, fill=color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: non-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
            )


def draw_copper_pot_patch_bench():
    """32x32: Belly-up copper pot filling a square workbench, pale rectangular patch
    crossing the front curve above the bench's two splayed oak feet."""
    c = PixelCanvas(32, 32)
    oak = RAMPS["cedar"]
    cop = RAMPS["orange"]
    pat = RAMPS["coolwhite"]
    shd0 = RAMPS["ink"][0]
    shd1 = RAMPS["pavement"][0]

    # 1. Soft opaque contact shadow on floor under splayed feet and bench frame
    c.hline(3, 28, 29, shd1)
    c.hline(2, 9, 30, shd1)
    c.hline(22, 29, 30, shd1)
    c.hline(3, 8, 30, shd0)
    c.hline(23, 28, 30, shd0)
    c.hline(8, 23, 28, shd1)
    c.hline(8, 10, 27, shd0)
    c.hline(21, 23, 27, shd0)

    # 2. Rear oak leg hints under bench for 3/4 depth
    for rx0, rx1 in ((8, 10), (21, 23)):
        c.rect(rx0, 23, rx1, 26, oak[0])
        c.vline(rx0 + 1, 23, 25, oak[1])

    # 3. Horizontal oak stretcher beam connecting the two splayed front feet
    c.rect(6, 25, 25, 27, oak[0])
    c.hline(7, 15, 25, oak[3])
    c.hline(16, 24, 25, oak[2])
    c.hline(7, 13, 26, oak[2])
    c.hline(14, 24, 26, oak[1])

    # 4. Bench recessed apron beneath tabletop overhang
    c.rect(4, 21, 27, 23, oak[0])
    c.hline(5, 26, 21, oak[1])
    c.hline(5, 13, 22, oak[3])
    c.hline(14, 20, 22, oak[2])
    c.hline(21, 26, 22, oak[1])

    # 5. Two splayed oak feet (angled outward left and right)
    left_foot_rows = {
        22: (6, 10),
        23: (5, 10),
        24: (5, 9),
        25: (4, 9),
        26: (4, 8),
        27: (3, 8),
        28: (3, 7),
        29: (3, 7),
    }
    for y, (x0, x1) in left_foot_rows.items():
        c.hline(x0, x1, y, oak[0])
        if y < 29:
            for x in range(x0 + 1, x1):
                if y == 22:
                    col = oak[2]
                elif x == x0 + 1:
                    col = oak[5] if y < 27 else oak[4]
                elif x == x1 - 1:
                    col = oak[2]
                else:
                    col = oak[4] if y < 26 else oak[3]
                c.px(x, y, col)
        else:
            c.hline(x0, x1, y, oak[0])

    right_foot_rows = {y: (31 - x1, 31 - x0) for y, (x0, x1) in left_foot_rows.items()}
    for y, (x0, x1) in right_foot_rows.items():
        c.hline(x0, x1, y, oak[0])
        if y < 29:
            for x in range(x0 + 1, x1):
                if y == 22:
                    col = oak[1]
                elif x == x0 + 1:
                    col = oak[4] if y < 26 else oak[3]
                elif x == x1 - 1:
                    col = oak[1]
                else:
                    col = oak[3] if y < 26 else oak[2]
                c.px(x, y, col)
        else:
            c.hline(x0, x1, y, oak[0])

    # Wooden dowel pegs at top of splayed feet
    c.px(8, 22, oak[5])
    c.px(23, 22, oak[4])

    # 6. Square workbench tabletop in 3/4 perspective (y=11..21)
    bench_top_spans = {
        11: (4, 27),
        12: (3, 28),
        13: (3, 28),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
    }
    for y, (x0, x1) in bench_top_spans.items():
        c.hline(x0, x1, y, oak[0])
        if y > 11:
            for x in range(x0 + 1, x1):
                if x < 10:
                    col = oak[5]
                elif x < 21:
                    col = oak[4]
                else:
                    col = oak[3]
                # Subtle horizontal oak plank seams
                if y in (14, 16) and (x + y) % 5 != 0:
                    col = oak[3] if x < 18 else oak[2]
                c.px(x, y, col)
    # Top-left oak highlight along bench corner
    c.hline(4, 9, 12, oak[6])
    c.vline(3, 14, 17, oak[6])
    # Front lip bevel at y=18
    c.hline(3, 12, 18, oak[6])
    c.hline(13, 21, 18, oak[5])
    c.hline(22, 28, 18, oak[4])
    # Thick front vertical edge of workbench slab (y=19..21)
    for y in (19, 20):
        c.px(2, y, oak[0])
        c.px(29, y, oak[0])
        for x in range(3, 29):
            if x < 11:
                col = oak[4] if y == 19 else oak[3]
            elif x < 21:
                col = oak[3] if y == 19 else oak[2]
            else:
                col = oak[2] if y == 19 else oak[1]
            if x in (8, 16, 23) and y == 20:
                col = oak[1]
            c.px(x, y, col)
    c.hline(2, 29, 21, oak[0])

    # Cast shadow of the copper pot onto right/front bench surface
    for y in range(14, 18):
        c.hline(24, 28, y, oak[2] if y < 16 else oak[1])
    c.hline(7, 26, 18, oak[3])
    c.hline(18, 27, 18, oak[2])

    # 7. Belly-up (overturned) copper pot filling the square workbench
    # Side forged loop handles near the rim
    for hx0, hx1, is_left in ((1, 4, True), (27, 30, False)):
        c.rect(hx0, 12, hx1, 15, cop[0])
        if is_left:
            c.px(2, 13, cop[4])
            c.px(3, 13, cop[3])
            c.px(2, 14, cop[2])
            c.px(3, 14, oak[4])
        else:
            c.px(28, 13, cop[3])
            c.px(29, 13, cop[2])
            c.px(28, 14, oak[2])
            c.px(29, 14, cop[1])

    # Pot dome + rolled rim silhouette rows (y=2..17)
    pot_spans = {
        2: (11, 20),
        3: (9, 22),
        4: (7, 24),
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (5, 26),
        17: (8, 23),
    }

    pot_mask = set()
    for y, (x0, x1) in pot_spans.items():
        for x in range(x0, x1 + 1):
            pot_mask.add((x, y))

    # Fill copper dome with 3/4 spherical/cylindrical top-left lighting
    for (x, y) in pot_mask:
        is_border = any(
            (x + dx, y + dy) not in pot_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            c.px(x, y, cop[0])
            continue

        # Normalized light distance from top-left highlight center (9.5, 7.5)
        dist = math.hypot((x - 9.5) / 11.5, (y - 7.5) / 8.5)
        if dist < 0.28:
            col = cop[5]
        elif dist < 0.56:
            col = cop[4]
        elif dist < 0.88:
            col = cop[3]
        elif dist < 1.18:
            col = cop[2]
        else:
            col = cop[1]

        # Subtle hammered copper dimples
        if (x * 3 + y * 5) % 11 == 0 and col == cop[3]:
            col = cop[4] if x < 15 else cop[2]
        # Slight rim bounce light on far right curve
        if x == 25 and 9 <= y <= 13:
            col = cop[2]
        c.px(x, y, col)

    # Upturned flat bottom of the pot (distinct 3/4 top plane ellipse at y=2..8)
    for y in range(3, 9):
        for x in range(8, 24):
            nd = ((x - 15.5) / 7.2) ** 2 + ((y - 5.3) / 2.7) ** 2
            if nd <= 1.0:
                if nd >= 0.70:
                    # Raised outer foot-ring of upturned pot bottom
                    col = cop[5] if (x + y) < 20 else (cop[4] if x < 19 else cop[3])
                else:
                    # Slightly recessed flat circular base disc
                    if y == 4 and 11 <= x <= 18:
                        col = cop[2]  # inner top crease
                    elif y == 7 and 12 <= x <= 19:
                        col = cop[4]
                    elif x < 14:
                        col = cop[4]
                    elif x < 19:
                        col = cop[3]
                    else:
                        col = cop[2]
                c.px(x, y, col)
    # Specular gleam on top-left of upturned base ring
    c.hline(10, 14, 3, cop[5])
    c.px(9, 4, cop[5])

    # Rolled rim bead resting flat against workbench top (y=15..17)
    rim_curve = [
        (5, 15), (6, 15), (7, 16), (8, 16),
        (9, 16), (10, 16), (11, 16), (12, 16), (13, 16), (14, 16),
        (15, 16), (16, 16), (17, 16), (18, 16), (19, 16), (20, 16),
        (21, 16), (22, 16), (23, 16), (24, 16), (25, 15), (26, 15),
    ]
    for rx, ry in rim_curve:
        # Crease above rolled rim
        c.px(rx, ry - 1, cop[1] if rx > 15 else cop[2])
        # Lit rolled bead
        c.px(rx, ry, cop[4] if rx < 13 else (cop[3] if rx < 20 else cop[2]))

    # 8. Pale rectangular patch crossing the front curve above the two splayed feet
    # Slight +1px downward curve in middle columns x=12..19 to wrap the pot belly
    for x in range(9, 23):
        y_off = 1 if 12 <= x <= 19 else 0
        yt = 9 + y_off
        yb = 14 + y_off

        # 1px seam shadow under patch on the copper pot
        if (x, yb + 1) in pot_mask and c.get(x, yb + 1) != cop[0]:
            c.px(x, yb + 1, cop[1])

        if x in (9, 22):
            c.vline(x, yt, yb, pat[0])
            continue

        c.px(x, yt, pat[0])
        c.px(x, yb, pat[0])
        # Handle 1px step transitions at x=11/12 and x=19/20 so outline stays closed
        if x in (12, 19):
            c.px(x, yt - 1, pat[0])

        for y in range(yt + 1, yb):
            if x <= 13:
                col = pat[5] if y == yt + 1 else pat[4]
            elif x <= 17:
                col = pat[4] if y <= yt + 2 else pat[3]
            else:
                col = pat[3] if y == yt + 1 else pat[2]
            c.px(x, y, col)

    # Rivet pinheads along the pale rectangular patch corners and mid-edges
    for rx, ry in ((11, 10), (11, 13), (15, 11), (16, 14), (20, 10), (20, 13)):
        c.px(rx, ry, pat[1])

    return c.img


def draw_timber_block(c, x0, x1, y0, timber):
    """Draws a chunky 3/4 top-down sawn timber block of height 7px (y0..y0+6)."""
    # Rear top outline
    c.hline(x0 + 1, x1 - 1, y0, timber[0])
    # Side outlines
    c.vline(x0, y0 + 1, y0 + 5, timber[0])
    c.vline(x1, y0 + 1, y0 + 5, timber[0])
    # Bottom outline
    c.hline(x0 + 1, x1 - 1, y0 + 6, timber[0])

    # 3/4 Top wooden face (3px tall: y0+1 .. y0+3)
    for y in range(y0 + 1, y0 + 4):
        for x in range(x0 + 1, x1 - 2):
            if y == y0 + 1:
                col = timber[7] if x < x0 + 7 else (timber[6] if x < x1 - 8 else timber[5])
            elif y == y0 + 2:
                col = timber[6] if x < x0 + 10 else (timber[5] if x < x1 - 7 else timber[4])
                if (x - x0) in (6, 7, 14, 15, 16):
                    col = timber[4]
            else:
                # Front top bevel lip
                col = timber[6] if x < x0 + 13 else timber[5]
            c.px(x, y, col)

    # Front vertical face (2px tall: y0+4 .. y0+5)
    for y in (y0 + 4, y0 + 5):
        for x in range(x0 + 1, x1 - 2):
            if y == y0 + 4:
                col = timber[4] if x < x0 + 6 else (timber[3] if x < x1 - 8 else timber[2])
                if (x - x0) in (11, 12, 13):
                    col = timber[1]  # dark timber check crack
            else:
                col = timber[2] if x < x0 + 14 else timber[1]
            c.px(x, y, col)

    # Right 3/4 end-grain bevel strip (x1-2 .. x1-1)
    c.vline(x1 - 2, y0 + 1, y0 + 5, timber[2])
    c.vline(x1 - 1, y0 + 1, y0 + 5, timber[1])
    c.px(x1 - 2, y0 + 1, timber[4])


def draw_iron_lifting_tongs():
    """32x32: Wagon-sized pair of black lifting tongs resting open on two timber blocks,
    with a broad oval lifting ring at the rear and two inward-curving jaws in front."""
    c = PixelCanvas(32, 32)
    iron = RAMPS["kuro"]
    tim = RAMPS["cha"]
    shd0 = RAMPS["ink"][0]
    shd1 = RAMPS["pavement"][0]

    # 1. Ground contact shadows under both timber blocks and overhanging front jaws
    c.hline(3, 28, 17, shd0)
    c.px(2, 16, shd1)
    c.px(29, 16, shd1)

    c.hline(2, 29, 26, shd0)
    c.px(1, 25, shd1)
    c.px(30, 25, shd1)

    c.hline(5, 13, 30, shd0)
    c.hline(18, 26, 30, shd0)
    c.px(4, 29, shd1)
    c.px(14, 30, shd1)
    c.px(17, 30, shd1)
    c.px(27, 29, shd1)

    # 2. Two heavy sawn timber blocks in 3/4 view
    # Rear block (y=10..16, x=3..28) and Front block (y=19..25, x=2..29)
    draw_timber_block(c, 3, 28, 10, tim)
    draw_timber_block(c, 2, 29, 19, tim)

    # 3. Build 3/4 top surface mask for the heavy forged black lifting tongs
    top_mask = set()

    # 3a. Broad oval lifting ring at the rear (x=7..24, y=1..8) with open oval center
    ring_outer = {
        1: (11, 20),
        2: (9, 22),
        3: (8, 23),
        4: (7, 24),
        5: (7, 24),
        6: (8, 23),
        7: (9, 22),
        8: (11, 20),
    }
    ring_hole = {
        3: (12, 19),
        4: (11, 20),
        5: (11, 20),
        6: (12, 19),
    }
    for y, (x0, x1) in ring_outer.items():
        hx0, hx1 = ring_hole.get(y, (99, -1))
        for x in range(x0, x1 + 1):
            if not (hx0 <= x <= hx1):
                top_mask.add((x, y))

    # 3b. Shackle collar + scissor toggle links + central pivot + open inward-curving jaws
    left_arm_rows = {
        7: [(13, 15)],
        8: [(11, 15)],
        9: [(9, 13)],
        10: [(7, 11)],
        11: [(7, 12)],
        12: [(9, 14)],
        13: [(11, 15)],
        14: [(11, 15)],
        15: [(9, 14)],
        16: [(7, 12)],
        17: [(6, 10)],
        18: [(5, 9)],
        19: [(4, 8)],
        20: [(3, 7)],
        21: [(3, 7)],
        22: [(3, 7)],
        23: [(3, 8)],
        24: [(4, 9), (12, 13)],  # upturned inward pincer claw tip
        25: [(5, 13)],
        26: [(7, 13)],
        27: [(9, 13)],
    }
    for y, segs in left_arm_rows.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                top_mask.add((x, y))
                top_mask.add((31 - x, y))

    # Extrude 2px downward in Y for heavy wagon-sized vertical iron thickness
    side_mask = set()
    for (x, y) in top_mask:
        for dy in (1, 2):
            if (x, y + dy) not in top_mask:
                side_mask.add((x, y + dy))

    full_tongs = top_mask | side_mask

    # Cast dark shadow of the tongs onto the two timber blocks underneath
    for (x, y) in full_tongs:
        for sx, sy in ((x + 1, y + 1), (x + 2, y + 1)):
            if 11 <= sy <= 15 and 4 <= sx <= 26 and (sx, sy) not in full_tongs:
                c.px(sx, sy, tim[2] if sy <= 13 else tim[1])
            elif 20 <= sy <= 24 and 3 <= sx <= 27 and (sx, sy) not in full_tongs:
                c.px(sx, sy, tim[2] if sy <= 22 else tim[1])

    # Render vertical front/side thickness wall of tongs first
    for (x, y) in side_mask:
        is_outer = any(
            (x + dx, y + dy) not in full_tongs
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            c.px(x, y, iron[0])
        else:
            c.px(x, y, iron[2] if x < 15 else iron[1])

    # Render 3/4 top forged plane of tongs with top-left metallic lighting
    for (x, y) in top_mask:
        is_outer = any(
            (x + dx, y + dy) not in full_tongs
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            c.px(x, y, iron[0])
            continue

        # Step edge right above the front vertical wall gets a crisp bevel
        above_wall = (x, y + 1) in side_mask
        top_left_edge = (x - 1, y) not in top_mask or (x, y - 1) not in top_mask

        if top_left_edge and x < 20:
            col = iron[5]
        elif above_wall:
            col = iron[4] if x < 16 else iron[3]
        else:
            col = iron[4] if (x + y) < 34 else iron[3]

        # Specular forged iron highlights on rear ring crown and left jaw curve
        if (y == 2 and 10 <= x <= 14) or (x == 4 and 20 <= y <= 23) or (y == 25 and 7 <= x <= 10):
            col = iron[6]
        c.px(x, y, col)

    # 4. Crisp overlapping forged hardware details: rear shackle clamp, elbow pins, central pivot boss
    # Rear shackle sleeve clamping front of the broad oval ring
    c.rect(13, 6, 18, 9, iron[0])
    c.hline(14, 17, 7, iron[5])
    c.hline(14, 17, 8, iron[3])
    c.px(14, 7, iron[6])

    # Left and right toggle elbow rivets
    for ex in (8, 22):
        c.rect(ex, 10, ex + 2, 12, iron[0])
        c.px(ex + 1, 11, iron[6] if ex < 16 else iron[5])

    # Massive central scissor pivot boss & domed bolt head (x=12..19, y=12..17)
    pivot_pts = [
        (13, 12), (18, 12),
        (19, 13), (19, 16),
        (18, 17), (13, 17),
        (12, 16), (12, 13),
    ]
    c.poly(pivot_pts, iron[0])
    c.rect(13, 13, 18, 15, iron[4])
    c.hline(13, 17, 13, iron[5])
    c.hline(13, 18, 16, iron[2])
    # Domed central rivet pin
    c.rect(14, 13, 17, 15, iron[5])
    c.px(14, 13, iron[6])
    c.px(15, 13, iron[6])
    c.px(17, 15, iron[2])
    c.px(16, 15, iron[3])

    return c.img


def draw_copper_hopper_bellows():
    """48x32: Two squat red leather bellows side by side on a black base,
    one footboard raised and one pressed flat beneath a shared copper nozzle."""
    c = PixelCanvas(48, 32)
    base = RAMPS["kuro"]
    leath = RAMPS["red"]
    board = RAMPS["wood"]
    cop = RAMPS["orange"]
    shd0 = RAMPS["ink"][0]
    shd1 = RAMPS["pavement"][0]

    # 1. Ground contact shadow under black base plinth (y=28..30)
    c.hline(3, 44, 30, shd0)
    c.px(2, 30, shd1)
    c.px(45, 30, shd1)
    c.vline(1, 28, 29, shd1)
    c.vline(46, 28, 29, shd1)

    # 2. Heavy black base platform in 3/4 view (x=2..45, y=15..29)
    base_top_spans = {
        15: (4, 43),
        16: (3, 44),
        17: (3, 44),
        18: (2, 45),
        19: (2, 45),
        20: (2, 45),
        21: (2, 45),
        22: (2, 45),
        23: (2, 45),
        24: (2, 45),
        25: (2, 45),
    }
    for y, (x0, x1) in base_top_spans.items():
        c.hline(x0, x1, y, base[0])
        if y > 15:
            for x in range(x0 + 1, x1):
                if x < 16:
                    col = base[3]
                elif x < 34:
                    col = base[2]
                else:
                    col = base[2] if y < 21 else base[1]
                c.px(x, y, col)

    # Top-left rim highlight and front deck bevel of black base
    c.hline(4, 18, 16, base[4])
    c.vline(3, 17, 24, base[4])
    c.hline(3, 23, 25, base[4])
    c.hline(24, 44, 25, base[3])
    # Cast shadow in center gap from tall left bellows
    for y in range(17, 26):
        c.hline(21, 24, y, base[1])

    # Front vertical plinth skirt of black base (y=26..29) with arched skid cutouts
    for y in range(26, 29):
        c.px(2, y, base[0])
        c.px(45, y, base[0])
        for x in range(3, 45):
            if y == 26:
                col = base[3] if x < 18 else base[2]
            elif y == 27:
                col = base[2] if x < 16 else base[1]
            else:
                col = base[1]
            c.px(x, y, col)
    c.vline(3, 26, 28, base[3])
    c.hline(2, 45, 29, base[0])
    # Recessed skid arches along bottom of black base showing contact shadow
    c.hline(12, 19, 29, shd0)
    c.hline(28, 35, 29, shd0)
    c.hline(12, 19, 28, base[0])
    c.hline(28, 35, 28, base[0])
    # Corner and center iron rivets on front plinth
    for rx in (5, 21, 26, 42):
        c.px(rx, 27, base[5] if rx < 25 else base[4])

    # 3. LEFT BELLOWS: Squat red leather bellows with FOOTBOARD RAISED (x=4..21, y=5..25)
    # 3a. Expanded 3-pleat red leather accordion body (y=12..25)
    for idx, y_top in enumerate((12, 16, 20)):
        # Each accordion pleat spans 4-5 rows with indented zig-zag crease
        # Row 0: upper inward crease/slope
        c.hline(5, 20, y_top, leath[0])
        for x in range(6, 20):
            c.px(x, y_top, leath[1] if idx == 0 else (leath[2] if x < 13 else leath[1]))
        # Row 1: upper outward slope
        c.px(4, y_top + 1, leath[0])
        c.px(21, y_top + 1, leath[0])
        for x in range(5, 21):
            col = leath[4] if x < 11 else (leath[3] if x < 17 else leath[2])
            c.px(x, y_top + 1, col)
        # Row 2: bright outward pleat ridge
        c.px(4, y_top + 2, leath[0])
        c.px(21, y_top + 2, leath[0])
        for x in range(5, 21):
            col = leath[5] if x < 10 else (leath[4] if x < 17 else leath[3])
            c.px(x, y_top + 2, col)
        # Row 3: shaded lower slope of pleat
        c.px(4, y_top + 3, leath[0])
        c.px(21, y_top + 3, leath[0])
        for x in range(5, 21):
            col = leath[3] if x < 11 else (leath[2] if x < 17 else leath[1])
            c.px(x, y_top + 3, col)
    # Bottom tucked seam resting on black base deck at y=24..25
    c.hline(5, 20, 24, leath[0])

    # 3b. Raised wooden footboard tilted up on left bellows (x=4..21, y=5..12)
    raised_board_spans = {
        5: (6, 19),
        6: (5, 20),
        7: (5, 20),
        8: (5, 20),
        9: (4, 21),
        10: (4, 21),
    }
    for y, (x0, x1) in raised_board_spans.items():
        c.hline(x0, x1, y, board[0])
        if y > 5:
            for x in range(x0 + 1, x1):
                if x < 11:
                    col = board[6] if y <= 7 else board[5]
                elif x < 17:
                    col = board[5] if y <= 7 else board[4]
                else:
                    col = board[4] if y <= 7 else board[3]
                # Horizontal foot-tread grooves
                if y in (7, 9) and x0 + 2 <= x <= x1 - 2:
                    col = board[3] if x < 15 else board[2]
                c.px(x, y, col)
    # Raised footboard front plank edge studded with copper/brass tacks (y=11..12)
    c.px(4, 11, board[0])
    c.px(21, 11, board[0])
    for x in range(5, 21):
        c.px(x, 11, board[4] if x < 12 else (board[3] if x < 18 else board[2]))
    for tx in (6, 9, 12, 15, 18):
        c.px(tx, 11, cop[4])
    c.hline(4, 21, 12, board[0])

    # Foot stirrup strap arching across the raised footboard
    c.rect(9, 7, 16, 9, base[0])
    c.hline(10, 15, 7, base[4])
    c.hline(10, 15, 8, base[3])
    c.px(10, 7, base[5])

    # 4. RIGHT BELLOWS: Squat red leather bellows with FOOTBOARD PRESSED FLAT (x=25..44, y=13..24)
    # 4a. Compressed 2-pleat red leather body bulging slightly wider at sides (x=25..44, y=17..24)
    for y in range(17, 20):
        # Side squished red leather gussets peeking around lowered footboard
        c.px(25, y, leath[0])
        c.px(26, y, leath[4] if y == 18 else leath[3])
        c.px(43, y, leath[2] if y == 18 else leath[1])
        c.px(44, y, leath[0])

    # Upper squished front pleat (y=20..21)
    c.px(25, 20, leath[0])
    c.px(44, 20, leath[0])
    for x in range(26, 44):
        c.px(x, 20, leath[4] if x < 33 else (leath[3] if x < 40 else leath[2]))
    c.hline(26, 43, 21, leath[0])
    for x in range(27, 42):
        c.px(x, 21, leath[1])

    # Lower squished front pleat bulging above black base (y=22..24)
    c.px(25, 22, leath[0])
    c.px(44, 22, leath[0])
    for x in range(26, 44):
        c.px(x, 22, leath[5] if x < 32 else (leath[4] if x < 39 else leath[3]))
    c.px(25, 23, leath[0])
    c.px(44, 23, leath[0])
    for x in range(26, 44):
        c.px(x, 23, leath[3] if x < 32 else (leath[2] if x < 39 else leath[1]))
    c.hline(26, 43, 24, leath[0])

    # 4b. Pressed-flat wooden footboard sitting low on right bellows (x=26..43, y=13..19)
    flat_board_spans = {
        13: (28, 41),
        14: (27, 42),
        15: (27, 42),
        16: (26, 43),
        17: (26, 43),
    }
    for y, (x0, x1) in flat_board_spans.items():
        c.hline(x0, x1, y, board[0])
        if y > 13:
            for x in range(x0 + 1, x1):
                if x < 33:
                    col = board[5]
                elif x < 39:
                    col = board[4]
                else:
                    col = board[3]
                if y in (15, 17) and x0 + 2 <= x <= x1 - 2:
                    col = board[3] if x < 37 else board[2]
                c.px(x, y, col)
    # Pressed footboard front plank edge with matching brass tacks (y=18..19)
    c.px(26, 18, board[0])
    c.px(43, 18, board[0])
    for x in range(27, 43):
        c.px(x, 18, board[4] if x < 34 else (board[3] if x < 40 else board[2]))
    for tx in (28, 31, 34, 37, 40):
        c.px(tx, 18, cop[4])
    c.hline(26, 43, 19, board[0])

    # Matching foot stirrup strap on pressed-flat footboard
    c.rect(31, 15, 38, 17, base[0])
    c.hline(32, 37, 15, base[4])
    c.hline(32, 37, 16, base[2])
    c.px(32, 15, base[5])

    # 5. SHARED COPPER HOPPER / MANIFOLD & TAPERED COPPER NOZZLE (x=11..37, y=1..14)
    # 5a. Right vertical copper riser pipe connecting pressed-flat bellows up to manifold
    c.rect(33, 6, 37, 13, cop[0])
    for y in range(7, 13):
        c.px(34, y, cop[4])
        c.px(35, y, cop[3])
        c.px(36, y, cop[1])
    # Flange collar at base of right riser
    c.rect(32, 12, 38, 13, cop[0])
    c.hline(33, 37, 12, cop[4])
    c.px(37, 12, cop[2])

    # Left short copper riser elbow connecting raised bellows into manifold
    c.rect(11, 5, 15, 6, cop[0])
    c.px(12, 5, cop[4])
    c.px(13, 5, cop[3])
    c.px(14, 5, cop[2])

    # 5b. Shared horizontal copper header pipe bridging both bellows (x=11..37, y=2..6)
    c.rect(11, 2, 37, 6, cop[0])
    c.px(11, 2, (0, 0, 0, 0))
    c.px(37, 2, (0, 0, 0, 0))
    c.px(12, 2, cop[0])
    c.px(36, 2, cop[0])
    for x in range(12, 37):
        c.px(x, 3, cop[5] if x < 24 else cop[4])
        c.px(x, 4, cop[3] if x < 28 else cop[2])
        c.px(x, 5, cop[2] if x < 24 else cop[1])
    # Bolted pipe flanges on left and right manifold arms
    for fx in (16, 31):
        c.vline(fx, 2, 6, cop[0])
        c.vline(fx + 1, 2, 6, cop[0])
        c.px(fx, 3, cop[5])
        c.px(fx, 4, cop[4])
        c.px(fx, 5, cop[2])

    # 5c. Central copper hopper windchest above the gap (x=18..29, y=1..8)
    c.rect(18, 1, 29, 7, cop[0])
    # 3/4 Top plane of copper hopper rim and recessed plate (y=2..4)
    c.hline(19, 28, 2, cop[5])
    c.px(27, 2, cop[4])
    c.px(28, 2, cop[3])
    for x in range(19, 29):
        c.px(x, 3, cop[3] if x < 24 else cop[2])
    c.hline(19, 25, 4, cop[5])
    c.hline(26, 28, 4, cop[4])
    # Hopper front body (y=5..6)
    for y in (5, 6):
        for x in range(19, 29):
            col = cop[4] if x < 22 else (cop[3] if x < 26 else cop[2])
            if y == 6 and x >= 26:
                col = cop[1]
            c.px(x, y, col)

    # 5d. Tapered shared copper blast nozzle projecting forward over center gap (y=7..14)
    nozzle_rows = {
        7: (19, 28),
        8: (20, 27),
        9: (20, 27),
        10: (21, 26),
        11: (21, 26),
        12: (21, 26),
        13: (21, 26),
        14: (22, 25),
    }
    for y, (x0, x1) in nozzle_rows.items():
        c.hline(x0, x1, y, cop[0])
        if y < 14:
            for x in range(x0 + 1, x1):
                if x == x0 + 1:
                    col = cop[5] if y < 12 else cop[4]
                elif x == x0 + 2:
                    col = cop[4]
                elif x == x1 - 1:
                    col = cop[1]
                else:
                    col = cop[3] if x < 25 else cop[2]
                c.px(x, y, col)

    # Flared copper nozzle tip collar & dark circular blast bore (y=11..13)
    c.hline(22, 25, 11, cop[5])
    c.px(25, 11, cop[3])
    c.px(22, 12, cop[4])
    c.px(25, 12, cop[2])
    c.px(22, 13, cop[3])
    c.px(25, 13, cop[2])
    # Dark inner bore opening of the shared copper nozzle
    c.rect(23, 12, 24, 13, cop[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-pot-patch-bench", (32, 32), draw_copper_pot_patch_bench()),
        ("fa-iron-lifting-tongs", (32, 32), draw_iron_lifting_tongs()),
        ("fa-copper-hopper-bellows", (48, 32), draw_copper_hopper_bellows()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()