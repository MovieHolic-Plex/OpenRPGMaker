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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.draw = ImageDraw.Draw(self.img)
        self._px = self.img.load()

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self._px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return CLEAR

    def hline(self, x0, x1, y, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x, y0, y1, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def poly(self, pts, fill, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode: {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is outside locked palette")


def draw_bellringer():
    c = Canvas(32, 48)
    st = P["stone"]
    br = P["cha"]
    yl = P["yellow"]
    md = P["midori"]
    pv = P["pavement"]
    ik = P["ink"]

    # 1. Soft opaque contact shadow under square stone base
    c.hline(3, 25, 45, pv[0])
    c.hline(4, 24, 46, pv[0])
    c.hline(5, 23, 45, ik[0])
    c.px(26, 44, pv[0])
    c.px(25, 44, ik[0])

    # 2. Square stone base in 3/4 top-down view (x=2..25, y=31..44)
    # Top plane (y=31..39) + front vertical plinth face (y=40..44)
    c.rect(2, 31, 25, 44, st[0])
    # Stepped bottom plinth molding
    c.rect(1, 43, 26, 44, st[0])
    c.hline(2, 17, 43, st[4])
    c.hline(18, 25, 43, st[2])

    # Stone top plane surface (9px deep visible 3/4 top plane)
    c.rect(3, 32, 24, 38, st[5])
    c.hline(3, 22, 32, st[6])
    c.vline(3, 32, 38, st[6])
    c.rect(19, 32, 24, 38, st[4])
    c.vline(24, 33, 38, st[3])

    # Top-front bevel catch-light ridge at y=39
    c.hline(3, 16, 39, st[6])
    c.hline(17, 21, 39, st[5])
    c.hline(22, 24, 39, st[4])

    # Statue cast shadow across right side of stone top plane + drop shadow directly under bell
    c.rect(16, 34, 21, 38, st[3])
    c.rect(16, 35, 20, 37, st[2])
    # Suspended bell drop shadow on right corner of stone plinth
    c.rect(22, 33, 24, 35, st[2])
    c.px(23, 34, st[1])

    # Stone front vertical face (y=40..43)
    c.rect(3, 40, 17, 42, st[3])
    c.rect(18, 40, 24, 42, st[2])
    # Recessed carved temple tablet on front face
    c.hline(6, 21, 41, st[1])
    c.hline(6, 17, 42, st[4])
    c.hline(18, 21, 42, st[2])
    c.px(5, 41, st[2])
    c.px(22, 41, st[1])
    # Masonry seam lines
    c.vline(10, 39, 40, st[2])
    c.vline(19, 32, 33, st[3])

    # 3. Heavy bronze robe lower body & pooled hem (x=4..18, y=19..37)
    # Drawn with cha[0] outline and sculpted vertical metallic drapery folds
    robe_rows = {
        19: (6, 15),
        20: (6, 15),
        21: (6, 16),
        22: (5, 16),
        23: (5, 16),
        24: (5, 16),
        25: (5, 17),
        26: (5, 17),
        27: (5, 17),
        28: (5, 17),
        29: (4, 17),
        30: (4, 18),
        31: (4, 18),
        32: (4, 18),
        33: (4, 18),
        34: (4, 18),
        35: (4, 18),
        36: (5, 17),
    }
    for y, (x0, x1) in robe_rows.items():
        c.hline(x0, x1, y, br[0])
        for x in range(x0 + 1, x1):
            if x <= x0 + 2:
                col = br[6] if x == x0 + 1 and y < 34 else br[5]
            elif x == 8:
                col = br[2] if y > 23 else br[3]
            elif x in (9, 10):
                col = br[6] if (x == 9 and y < 31) else br[5]
            elif x == 11:
                col = br[4]
            elif x == 12:
                col = br[2]
            elif x in (13, 14):
                col = br[4] if x == 13 and y < 32 else br[3]
            else:
                col = br[2] if x < x1 - 1 else br[1]
            c.px(x, y, col)

    # Undulating pooled bronze hem resting on stone top plane
    c.hline(6, 16, 37, br[0])
    c.hline(7, 10, 36, br[5])
    c.hline(11, 12, 36, br[2])
    c.hline(13, 15, 36, br[3])
    c.px(5, 35, br[5])
    c.px(16, 35, br[1])

    # Subtle verdigris patina accents in deep bronze crevices
    c.px(8, 33, md[3])
    c.px(8, 34, md[4])
    c.px(12, 34, md[3])
    c.px(15, 35, md[2])

    # Waist sash / knotted cord (y=19..21)
    c.hline(7, 14, 19, br[5])
    c.hline(8, 12, 19, br[6])
    c.hline(7, 14, 20, br[2])
    c.px(10, 20, br[6])
    c.px(10, 21, br[5])
    c.px(11, 21, br[2])

    # 4. Upper torso, draped shoulder mantle, and tucked viewer-left arm (y=9..20)
    torso_rows = {
        10: (6, 16),
        11: (5, 17),
        12: (5, 17),
        13: (4, 17),
        14: (4, 17),
        15: (4, 16),
        16: (4, 16),
        17: (4, 15),
        18: (5, 15),
    }
    for y, (x0, x1) in torso_rows.items():
        c.hline(x0, x1, y, br[0])
        for x in range(x0 + 1, x1):
            if y <= 12:
                # 3/4 top-facing shoulder mantle plane catching strong top-left light
                if x <= 8:
                    col = yl[4] if (x == 7 and y == 11) else br[7]
                elif x <= 12:
                    col = br[6]
                elif x <= 14:
                    col = br[5]
                else:
                    col = br[4]
            else:
                if x <= 7:
                    col = br[6] if y <= 15 else br[4]
                elif x <= 11:
                    col = br[5] if y <= 16 else br[2]
                elif x <= 13:
                    col = br[4]
                else:
                    col = br[3] if x == 14 else br[2]
            c.px(x, y, col)

    # Sculpted tucked left sleeve cuff & clasped hand at chest
    c.hline(6, 11, 14, br[6])
    c.px(6, 13, br[7])
    c.hline(6, 11, 18, br[1])
    c.hline(6, 10, 19, br[0])
    # Clasped left bronze hand at chest (x=11..12, y=15..16)
    c.rect(11, 15, 12, 16, br[6])
    c.px(11, 15, br[7])
    c.px(13, 16, br[2])
    # V-neck mantle collar shadow under hood
    c.px(10, 11, br[3])
    c.px(11, 12, br[2])
    c.px(12, 11, br[3])

    # 5. Monk cowl / hooded head in 3/4 top-down view (x=7..15, y=2..10)
    hood_rows = {
        2: (9, 13),
        3: (8, 14),
        4: (7, 15),
        5: (7, 15),
        6: (7, 15),
        7: (7, 15),
        8: (7, 15),
        9: (8, 14),
        10: (8, 14),
    }
    for y, (x0, x1) in hood_rows.items():
        c.hline(x0, x1, y, br[0])
        if y == 2:
            continue
        for x in range(x0 + 1, x1):
            if y <= 4:
                # Broad top dome of bronze hood
                if x <= 10:
                    col = yl[4] if (x == 9 and y == 3) else br[7]
                elif x <= 12:
                    col = br[6]
                else:
                    col = br[5]
            elif y == 5:
                if x == 8:
                    col = br[6]
                elif x in (9, 13):
                    col = br[4]
                elif x in (10, 11, 12):
                    col = br[2]
                else:
                    col = br[4]
            else:
                # Hood rim framing bowed bronze face
                if x == 8:
                    col = br[6] if y <= 7 else br[5]
                elif x == 14:
                    col = br[3]
                elif x in (9, 13):
                    col = br[1]
                else:
                    # Bowed face (x=10..12, y=6..8)
                    if y == 9:
                        col = br[1]
                    elif y == 6:
                        col = br[5] if x == 10 else (br[6] if x == 11 else br[4])
                    elif y == 7:
                        col = br[2] if x in (10, 12) else br[6]
                    else:
                        col = br[4] if x != 11 else br[5]
            c.px(x, y, col)

    # 6. Extended arm reaching out from viewer-right shoulder (x=16..26, y=9..15)
    # Leaves wide transparent gap below y=14/15 above the heavy robe & square stone base
    c.hline(17, 20, 10, br[0])
    c.hline(21, 26, 9, br[0])
    # Top lit plane of extended sleeve & forearm
    c.hline(16, 20, 11, br[6])
    c.hline(21, 24, 10, br[6])
    c.px(22, 10, br[7])
    # Mid arm & bronze hand gripping bell handle
    c.hline(16, 20, 12, br[4])
    c.hline(21, 24, 11, br[5])
    c.hline(21, 24, 12, br[3])
    # Bronze fist (x=24..26, y=10..12)
    c.rect(24, 10, 26, 12, br[5])
    c.px(24, 10, br[7])
    c.px(25, 10, br[6])
    c.px(26, 12, br[3])
    c.vline(27, 10, 12, br[0])
    # Draped sleeve underside near shoulder, tapering up cleanly to wrist
    c.hline(17, 19, 13, br[2])
    c.hline(17, 18, 14, br[1])
    c.hline(17, 18, 15, br[0])
    c.hline(19, 20, 14, br[0])
    c.hline(21, 26, 13, br[0])

    # 7. Flared bronze handbell held away from shoulder (center x=25, y=7..25)
    # Top handle finial above fist
    c.px(25, 7, br[0])
    c.px(24, 8, br[0])
    c.px(25, 8, yl[4])
    c.px(26, 8, br[0])

    # Neck below fist
    c.px(24, 14, br[0])
    c.px(25, 14, br[6])
    c.px(26, 14, br[0])

    # Bell crown/dome (3/4 top visible, y=15..16, x=23..27)
    for y in (15, 16):
        c.px(23, y, br[0])
        c.px(24, y, yl[5] if y == 15 else yl[4])
        c.px(25, y, br[7] if y == 15 else yl[3])
        c.px(26, y, br[4] if y == 15 else br[3])
        c.px(27, y, br[0])

    # Bell upper waist (y=17..19, x=22..28)
    for y in (17, 18, 19):
        c.px(22, y, br[0])
        c.px(23, y, yl[4])
        c.px(24, y, yl[5] if y == 18 else br[7])
        c.px(25, y, br[6] if y == 19 else yl[3])
        c.px(26, y, br[5] if y == 19 else br[4])
        c.px(27, y, br[2])
        c.px(28, y, br[0])

    # Flaring skirt (y=20..21, x=21..29)
    for y in (20, 21):
        c.px(21, y, br[0])
        c.px(22, y, yl[4])
        c.px(23, y, yl[5])
        c.px(24, y, yl[3])
        c.px(25, y, br[6])
        c.px(26, y, br[4])
        c.px(27, y, br[3])
        c.px(28, y, br[2])
        c.px(29, y, br[0])

    # Wide flared bell mouth & 3/4 rim (y=22..23, x=20..30 — 11px wide flare!)
    c.px(20, 22, br[0])
    c.px(21, 22, yl[5])
    c.px(22, 22, yl[4])
    c.px(23, 22, yl[3])
    c.px(24, 22, br[6])
    c.px(25, 22, br[5])
    c.px(26, 22, br[4])
    c.px(27, 22, br[3])
    c.px(28, 22, br[2])
    c.px(29, 22, br[1])
    c.px(30, 22, br[0])

    # 3/4 curved bottom opening & dark interior cavity
    c.px(20, 23, br[0])
    c.px(21, 23, br[0])
    c.px(22, 23, br[6])
    c.px(23, 23, br[1])
    c.px(24, 23, br[1])
    c.px(25, 23, yl[4])  # clapper upper gleam
    c.px(26, 23, br[1])
    c.px(27, 23, br[1])
    c.px(28, 23, br[3])
    c.px(29, 23, br[0])
    c.px(30, 23, br[0])

    # Lower rim edge & hanging round bronze clapper (y=24..25, leaving y=26..30 totally clear!)
    c.hline(22, 28, 24, br[0])
    c.px(24, 24, br[0])
    c.px(25, 24, yl[5])
    c.px(26, 24, br[5])
    c.hline(24, 26, 25, br[0])

    return c.img


def draw_pomegranate_bowl():
    c = Canvas(32, 32)
    mp = P["maple"]
    rd = P["red"]
    pk = P["pink"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    pv = P["pavement"]
    ik = P["ink"]

    # 1. Soft opaque contact shadow under ceramic foot
    c.hline(9, 23, 28, pv[0])
    c.hline(8, 24, 29, pv[0])
    c.hline(10, 22, 30, pv[0])
    c.hline(10, 22, 29, ik[0])

    # 2. Pointed pomegranate crown (calyx) rising at the back (x=9..22, y=1..8)
    # 5 sculpted crimson spikes flaring from calyx neck
    crown_spikes = [
        (9, 3, 11, 7),   # far-left point
        (12, 1, 13, 7),  # mid-left point
        (15, 1, 16, 7),  # center-back point
        (19, 1, 18, 7),  # mid-right point
        (22, 3, 20, 7),  # far-right point
    ]
    # Fill crown neck base
    c.rect(10, 4, 21, 8, mp[0])
    c.rect(11, 5, 20, 7, rd[2])
    # Draw individual sharp crown points
    # Leftmost point
    c.px(9, 3, mp[0])
    c.hline(9, 10, 4, mp[0])
    c.px(10, 4, rd[4])
    c.px(10, 5, rd[4])
    c.px(10, 6, rd[3])
    c.vline(9, 4, 6, mp[0])
    # Mid-left point
    c.px(12, 1, mp[0])
    c.hline(11, 13, 2, mp[0])
    c.px(12, 2, rd[5])
    c.px(11, 3, mp[0])
    c.px(12, 3, rd[4])
    c.px(13, 3, rd[3])
    # Center point
    c.hline(15, 16, 1, mp[0])
    c.hline(14, 17, 2, mp[0])
    c.px(15, 2, rd[4])
    c.px(16, 2, rd[3])
    c.px(15, 3, rd[3])
    c.px(16, 3, rd[2])
    # Mid-right point
    c.px(19, 1, mp[0])
    c.hline(18, 20, 2, mp[0])
    c.px(19, 2, rd[3])
    c.px(18, 3, rd[2])
    c.px(19, 3, rd[2])
    c.px(20, 3, mp[0])
    # Far-right point
    c.px(22, 3, mp[0])
    c.hline(21, 22, 4, mp[0])
    c.px(21, 4, rd[2])
    c.px(21, 5, mp[2])
    c.px(21, 6, mp[2])
    c.vline(22, 4, 6, mp[0])

    # Dark hollow interior cup of the pomegranate crown (3/4 top view into calyx)
    c.hline(12, 19, 4, rd[1])
    c.hline(13, 18, 5, mp[1])
    c.hline(14, 17, 5, rd[0])
    # Front highlight ridges on crown neck
    c.px(11, 6, rd[4])
    c.px(12, 6, rd[3])
    c.hline(13, 17, 6, rd[2])
    c.hline(18, 20, 6, mp[2])

    # 3. Bowl double-lobed split-pomegranate silhouette & back interior cavity
    def bowl_bounds(y):
        # Returns (x_left, x_right) for y in 7..26
        if y == 7:
            return (10, 21)
        if y == 8:
            return (7, 24)
        if y == 9:
            return (5, 26)
        if y == 10:
            return (4, 27)
        if 11 <= y <= 21:
            return (3, 28)
        if y in (22, 23):
            return (4, 27)
        if y == 24:
            return (5, 26)
        if y == 25:
            return (7, 24)
        if y == 26:
            return (9, 22)
        return None

    # Paint full bowl back & interior cavity first
    for y in range(7, 27):
        x0, x1 = bowl_bounds(y)
        c.hline(x0, x1, y, mp[0])
        for x in range(x0 + 1, x1):
            # Back crimson rim + pale pomegranate pith lining + deep ruby seed interior
            back_y = 7.0 + 0.055 * ((x - 15.5) ** 2)
            if y < back_y + 1.0:
                col = rd[4] if x < 15 else rd[2]
            elif y < back_y + 2.3:
                # Pale ceramic pith lining inside split rim
                col = cr[5] if x < 14 else (cr[4] if x < 20 else kn[3])
            else:
                # Deep glazed ruby interior with subtle aril/seed jewel facets
                if (x + y) % 3 == 0 and (x <= 7 or x >= 24):
                    col = rd[3] if x < 16 else rd[2]
                elif x <= 6 and y <= 15:
                    col = rd[4]
                else:
                    col = rd[1] if x < 16 else mp[1]
            c.px(x, y, col)

    # 4. Three pale round cakes sitting inside bowl, rising high above the low front lip
    def draw_cake(cx, cy, rx, ry):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.05:
                    if d2 >= 0.76:
                        # Material-ramp dark outline (darker on bottom-right, softer on top-left)
                        col = cr[0] if (dx + dy > -0.1) else cr[1]
                    else:
                        # Smooth 3D spherical lighting from top-left
                        light = -0.65 * dx - 0.75 * dy + 0.35 * (1.0 - d2)
                        if light > 0.62:
                            col = wh[6]
                        elif light > 0.38:
                            col = cr[6]
                        elif light > 0.12:
                            col = cr[5]
                        elif light > -0.15:
                            col = cr[4]
                        elif light > -0.38:
                            col = cr[3]
                        else:
                            col = cr[2]
                    c.px(x, y, col)

    # Left and Right pale round cakes (peaking at y=9), then Center-Front cake (peaking at y=10)
    draw_cake(8.8, 13.0, 4.1, 4.0)
    draw_cake(22.2, 13.0, 4.1, 4.0)
    draw_cake(15.5, 14.2, 4.2, 4.1)

    # 5. Low split-pomegranate front lip & double-lobed crimson ceramic front belly
    def front_lip_y(x):
        # Sweeps low in front (y=17..20) with a split pomegranate V-cleft at x=15..16
        if x in (3, 28):
            return 14
        if x in (4, 27):
            return 15
        if x in (5, 26):
            return 16
        if x in (6, 7, 24, 25):
            return 17
        if x in (8, 9, 10, 11, 12, 19, 20, 21, 22, 23):
            return 18
        if x in (13, 14, 17, 18):
            return 19
        return 20  # x in (15, 16): low split cleft notch!

    for x in range(3, 29):
        ylip = front_lip_y(x)
        for y in range(ylip, 27):
            bounds = bowl_bounds(y)
            if bounds is None or x < bounds[0] or x > bounds[1]:
                continue
            x0, x1 = bounds
            if x == x0 or x == x1 or y == 26:
                c.px(x, y, mp[0])
                continue
            # Split lip edge: 1px pale pith inner edge + glossy crimson rolled ceramic rim
            if y == ylip:
                if x in (15, 16):
                    c.px(x, y, mp[0])
                elif x < 15:
                    c.px(x, y, cr[5] if x < 12 else cr[4])
                else:
                    c.px(x, y, cr[4] if x < 21 else kn[3])
                continue
            if y == ylip + 1:
                if x == 15:
                    c.px(x, y, mp[1])
                elif x == 16:
                    c.px(x, y, rd[4])
                elif x < 15:
                    c.px(x, y, rd[5] if 6 <= x <= 12 else rd[4])
                else:
                    c.px(x, y, rd[4] if 17 <= x <= 21 else rd[3])
                continue

            # Double-lobed pomegranate crimson ceramic belly shading
            if x == 15:
                # Central split pomegranate crease shadow
                col = mp[1] if y >= 22 else rd[1]
            elif x == 16:
                # Right lobe catch-light edge next to split crease
                col = rd[3] if y <= 23 else rd[2]
            elif x < 15:
                # Left lobe (top-left lit with glossy ceramic sheen)
                if 6 <= x <= 9 and ylip + 2 <= y <= ylip + 3:
                    col = pk[5] if (x == 7 and y == ylip + 2) else rd[5]
                elif x <= 11 and y <= 22:
                    col = rd[4]
                elif x <= 13 and y <= 24:
                    col = rd[3]
                else:
                    col = rd[2] if y <= 24 else mp[2]
            else:
                # Right lobe (rounded volume shading darker toward bottom-right)
                if 17 <= x <= 20 and y <= 22:
                    col = rd[3]
                elif x <= 23 and y <= 23:
                    col = rd[2]
                elif x <= 25 and y <= 24:
                    col = mp[2]
                else:
                    col = mp[1]
            c.px(x, y, col)

    # Central cleft notch bottom indent at y=26 for unmistakable split-pomegranate contour
    c.px(15, 25, mp[1])
    c.px(16, 25, mp[2])

    # 6. Glazed crimson ceramic foot ring (x=9..22, y=26..28)
    c.hline(9, 22, 26, mp[0])
    c.px(9, 27, mp[0])
    c.hline(10, 13, 27, rd[3])
    c.hline(14, 17, 27, rd[2])
    c.hline(18, 21, 27, mp[1])
    c.px(22, 27, mp[0])
    c.hline(10, 21, 28, mp[0])

    return c.img


def draw_sunflower_kneeler():
    c = Canvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    yl = P["yellow"]
    og = P["orange"]
    pv = P["pavement"]
    ik = P["ink"]

    # 1. Soft opaque contact shadows under splayed feet and projecting kneeling pad
    c.rect(1, 44, 7, 45, pv[0])
    c.hline(2, 7, 45, ik[0])
    c.rect(24, 44, 30, 45, pv[0])
    c.hline(24, 29, 45, ik[0])
    c.rect(7, 45, 24, 46, pv[0])
    c.hline(9, 22, 46, ik[0])
    c.hline(8, 23, 45, ik[0])

    # 2. Broad carved sunflower backrest rising behind handrail (x=3..28, y=1..22)
    cx, cy = 15.5, 12.0
    rx, ry = 12.0, 10.6
    num_petals = 12
    step = (2.0 * math.pi) / num_petals

    # First pass: 3/4 dark-oak carved wooden slab backing shifted (+0.9, -0.6) for 3D depth
    for y in range(1, 23):
        for x in range(3, 29):
            dx = (x - (cx + 0.9)) / rx
            dy = (y - (cy - 0.6)) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            rel = ((theta + math.pi / 2.0 + step / 2.0) % step) - step / 2.0
            u = abs(rel) / (step / 2.0)
            r_p = 1.01 - 0.32 * (u ** 1.25)
            r_s = 0.87 - 0.28 * ((1.0 - u) ** 1.2)
            if r <= max(r_p, r_s):
                c.px(x, y, dw[0])

    # Second pass: rasterize 12 primary carved golden petals + 12 interstitial tips
    petal_mask = {}
    for y in range(1, 23):
        for x in range(3, 29):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            rel = ((theta + math.pi / 2.0 + step / 2.0) % step) - step / 2.0
            u = abs(rel) / (step / 2.0)
            r_p = 1.02 - 0.34 * (u ** 1.25)
            r_s = 0.88 - 0.30 * ((1.0 - u) ** 1.2)
            if r <= r_p:
                petal_mask[(x, y)] = ("primary", r, theta, rel, u, r_p)
            elif r <= r_s:
                petal_mask[(x, y)] = ("secondary", r, theta, rel, u, r_s)

    for (x, y), (kind, r, theta, rel, u, r_lim) in petal_mask.items():
        # 4-neighbor check for crisp 1px material-ramp outline (yellow[0])
        is_edge = any((x + ox, y + oy) not in petal_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.px(x, y, yl[0])
            continue

        if kind == "secondary":
            # Deeper carved interstitial back petal tips
            light_dir = -0.7 * math.cos(theta) - 0.7 * math.sin(theta)
            c.px(x, y, yl[2] if light_dir > 0 else og[1])
            continue

        # Carved primary petal bevels: two angled facets meeting at petal spine (rel == 0)
        if u > 0.84 and r > 0.56:
            c.px(x, y, og[1] if (x + y) > 27 else yl[1])
            continue

        # Compute 3D normal of carved petal facet relative to top-left light (-0.707, -0.707)
        tangent_sign = 1.0 if rel >= 0 else -1.0
        nx = 0.55 * math.cos(theta) - 0.65 * tangent_sign * math.sin(theta)
        ny = 0.55 * math.sin(theta) + 0.65 * tangent_sign * math.cos(theta)
        dot = -0.72 * nx - 0.72 * ny

        if abs(rel) < 0.06 and dot > -0.1:
            # Central carved ridge highlight
            col = yl[5] if dot > 0.25 else yl[4]
        elif dot > 0.48:
            col = yl[5]
        elif dot > 0.16:
            col = yl[4]
        elif dot > -0.15:
            col = yl[3]
        elif dot > -0.42:
            col = og[3] if r < 0.72 else yl[2]
        else:
            col = yl[1]
        c.px(x, y, col)

    # Third pass: Carved central sunflower seed disk (x=10..21, y=7..17)
    for y in range(6, 19):
        for x in range(9, 23):
            dx = (x - 15.5) / 5.7
            dy = (y - 12.0) / 5.1
            d = math.hypot(dx, dy)
            if d <= 1.04:
                if d >= 0.84:
                    # Raised golden corolla ring around seed cushion
                    col = yl[3] if (dx + dy < 0) else og[2]
                elif d >= 0.71:
                    col = dw[0]
                else:
                    # Convex dark-brown cross-hatched sunflower seed head
                    lit = -0.65 * dx - 0.65 * dy
                    pip = (x + y) % 2 == 0
                    if pip:
                        if lit > 0.35:
                            col = wd[6]
                        elif lit > -0.15:
                            col = wd[5]
                        else:
                            col = dw[4]
                    else:
                        if lit > 0.2:
                            col = wd[3]
                        elif lit > -0.2:
                            col = dw[2]
                        else:
                            col = dw[1]
                c.px(x, y, col)

    # 3. Dark oak vertical posts & recessed modesty apron under handrail (y=26..36)
    # Left post (x=4..8), Right post (x=23..27), Recessed oak panel (x=8..23)
    c.rect(4, 26, 27, 35, dw[0])
    # Left post
    c.vline(5, 27, 34, dw[5])
    c.vline(6, 27, 34, dw[4])
    c.vline(7, 27, 34, dw[2])
    # Right post
    c.vline(24, 27, 34, dw[3])
    c.vline(25, 27, 34, dw[2])
    c.vline(26, 27, 34, dw[1])
    # Recessed back panel behind kneeling pad
    c.rect(9, 27, 22, 31, dw[1])
    c.hline(9, 22, 27, dw[0])
    c.rect(10, 29, 14, 31, dw[2])
    c.rect(17, 29, 21, 31, dw[2])
    c.vline(15, 28, 31, dw[3])
    c.vline(16, 28, 31, dw[1])

    # 4. Dark oak handrail in 3/4 top-down view (x=2..29, y=19..26)
    # 5px deep flat top plane (y=19..23) + 3px front carved molding (y=24..26)
    c.rect(2, 19, 29, 26, dw[0])
    c.px(2, 19, CLEAR)
    c.px(29, 19, CLEAR)
    c.px(3, 19, dw[0])
    c.px(28, 19, dw[0])

    # Back junction molding where sunflower rises from behind rail
    c.hline(4, 27, 19, dw[0])
    c.hline(8, 23, 20, dw[2])

    # Handrail 3/4 top plane (y=20..22) with warm dark-oak woodgrain
    for y in (20, 21, 22):
        for x in range(3, 29):
            if y == 20 and 9 <= x <= 22:
                # Subtle contact shadow from sunflower crest mounted at rear edge
                col = dw[2] if x >= 16 else dw[3]
            elif x <= 11:
                col = wd[4] if (y == 21 and x % 4 != 0) else dw[5]
            elif x <= 20:
                col = dw[5] if y != 22 else wd[4]
            else:
                col = dw[4] if y == 21 else dw[3]
            c.px(x, y, col)
    # Woodgrain streaks on top plane
    c.hline(5, 9, 21, wd[5])
    c.hline(13, 17, 21, wd[4])
    c.hline(21, 25, 22, dw[3])

    # Crisp front bevel catch-light along handrail top edge (y=23)
    c.hline(3, 16, 23, wd[5])
    c.hline(17, 23, 23, dw[5])
    c.hline(24, 28, 23, dw[4])

    # Handrail front face & carved molding (y=24..25)
    c.hline(3, 17, 24, dw[3])
    c.hline(18, 28, 24, dw[2])
    c.hline(3, 15, 25, dw[2])
    c.hline(16, 28, 25, dw[1])
    for x in (6, 11, 16, 21, 25):
        c.px(x, 24, dw[4] if x < 18 else dw[3])

    # 5. Two splayed dark oak feet angling outward left and right (y=34..44)
    # Left splayed foot (flaring from x=4..7 at y=34 out to x=1..7 at y=39..44)
    left_foot_rows = {
        34: (3, 7),
        35: (3, 7),
        36: (2, 7),
        37: (2, 7),
        38: (1, 7),
        39: (1, 7),
        40: (1, 7),
    }
    for y, (x0, x1) in left_foot_rows.items():
        c.hline(x0, x1, y, dw[0])
        for x in range(x0 + 1, x1):
            if y == 40:
                col = wd[5] if x <= 4 else dw[5]
            elif x <= x0 + 2:
                col = wd[4]
            else:
                col = dw[5] if y < 38 else dw[4]
            c.px(x, y, col)
    # Left splayed foot front face (y=41..44)
    c.rect(1, 41, 7, 44, dw[0])
    c.rect(2, 41, 5, 43, dw[3])
    c.vline(6, 41, 43, dw[2])

    # Right splayed foot (flaring from x=24..28 at y=34 out to x=24..30 at y=39..44)
    right_foot_rows = {
        34: (24, 28),
        35: (24, 28),
        36: (24, 29),
        37: (24, 29),
        38: (24, 30),
        39: (24, 30),
        40: (24, 30),
    }
    for y, (x0, x1) in right_foot_rows.items():
        c.hline(x0, x1, y, dw[0])
        for x in range(x0 + 1, x1):
            if y == 40:
                col = dw[4] if x <= 27 else dw[3]
            elif x <= 26:
                col = dw[4]
            else:
                col = dw[3]
            c.px(x, y, col)
    # Right splayed foot front face (y=41..44)
    c.rect(24, 41, 30, 44, dw[0])
    c.rect(25, 41, 27, 43, dw[2])
    c.rect(28, 41, 29, 43, dw[1])

    # 6. Low golden kneeling pad projecting toward viewer between the two splayed feet (x=8..23, y=31..45)
    # 3/4 Plush golden cushion top plane (y=31..39, 9px deep visible top!)
    c.rect(8, 31, 23, 42, yl[0])
    c.hline(9, 22, 32, yl[1])  # subtle rear recess shadow against oak frame

    for y in range(33, 39):
        for x in range(9, 23):
            if x <= 14 and y <= 36:
                col = yl[5] if (10 <= x <= 13 and y in (33, 34)) else yl[4]
            elif x <= 18 and y <= 37:
                col = yl[4] if x <= 16 else yl[3]
            elif x <= 20:
                col = yl[3]
            else:
                col = yl[2]
            c.px(x, y, col)

    # Two tailored upholstery button tufts on the golden cushion top plane
    for tx in (12, 19):
        c.px(tx, 35, og[2])
        c.px(tx - 1, 35, yl[2])
        c.px(tx, 34, yl[2])
        c.px(tx + 1, 35, yl[5] if tx == 12 else yl[4])
        c.px(tx, 36, yl[5] if tx == 12 else yl[4])

    # Plush front roll / golden braided piping at y=39
    c.hline(9, 15, 39, yl[5])
    c.hline(16, 19, 39, yl[4])
    c.hline(20, 22, 39, yl[3])

    # Cushion front vertical thickness (y=40..41)
    c.hline(9, 14, 40, yl[3])
    c.hline(15, 19, 40, yl[2])
    c.hline(20, 22, 40, yl[1])
    c.hline(9, 13, 41, yl[2])
    c.hline(14, 18, 41, og[2])
    c.hline(19, 22, 41, yl[1])
    # Braided golden trim stitch accents
    for x in range(10, 22, 2):
        c.px(x, 40, yl[4] if x < 16 else yl[3])

    # Low dark oak platform frame under the projecting golden cushion (x=8..23, y=42..45)
    c.hline(8, 23, 42, yl[0])
    c.rect(8, 43, 23, 45, dw[0])
    c.hline(9, 15, 43, dw[4])
    c.hline(16, 19, 43, dw[3])
    c.hline(20, 22, 43, dw[2])
    c.hline(9, 14, 44, dw[3])
    c.hline(15, 19, 44, dw[2])
    c.hline(20, 22, 44, dw[1])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-robed-bellringer", (32, 48), draw_bellringer()),
        ("fa-temple-pomegranate-bowl", (32, 32), draw_pomegranate_bowl()),
        ("fa-temple-sunflower-kneeler", (32, 48), draw_sunflower_kneeler()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()