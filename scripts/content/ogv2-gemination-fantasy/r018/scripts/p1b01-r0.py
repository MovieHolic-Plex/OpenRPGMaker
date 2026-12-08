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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.px_access = self.img.load()

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            if color is None:
                self.px_access[x, y] = (0, 0, 0, 0)
            else:
                self.px_access[x, y] = hex_to_rgba(color)

    def rect(self, x0, y0, x1, y1, color):
        rgba = (0, 0, 0, 0) if color is None else hex_to_rgba(color)
        self.draw.rectangle([x0, y0, x1, y1], fill=rgba)

    def hline(self, x0, x1, y, color):
        self.rect(x0, y, x1, y, color)

    def vline(self, x, y0, y1, color):
        self.rect(x, y0, x, y1, color)

    def poly(self, pts, color):
        rgba = (0, 0, 0, 0) if color is None else hex_to_rgba(color)
        self.draw.polygon(pts, fill=rgba)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}, expected {expected_size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Palette violation #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def draw_treadle_hammer():
    """32x48 px: Square steel hammer head sits high between twin black guide rails
    above a broad die, with a copper treadle projecting from the front of the base."""
    c = SpriteCanvas(32, 48)
    ink = PALETTE["ink"]
    pave = PALETTE["pavement"]
    kuro = PALETTE["kuro"]
    steel = PALETTE["steel"]
    cop = PALETTE["orange"]

    # 1. Soft opaque contact shadow under heavy base & projecting treadle
    c.rect(4, 39, 27, 41, ink[1])
    c.rect(5, 40, 26, 41, ink[0])
    c.px(3, 40, ink[1])
    c.px(28, 40, ink[1])
    c.rect(10, 44, 21, 46, ink[1])
    c.rect(11, 44, 20, 45, ink[0])
    c.px(10, 46, None)
    c.px(21, 46, None)

    # 2. Heavy dwarven machinery base (3/4 top plane y:26..33, front face y:34..40)
    c.rect(4, 26, 27, 40, pave[0])
    c.px(4, 26, None)
    c.px(27, 26, None)
    c.px(5, 26, pave[0])
    c.px(26, 26, pave[0])
    # Base 3/4 top plane
    c.rect(5, 27, 26, 32, pave[3])
    c.hline(5, 22, 27, pave[4])
    c.vline(5, 27, 31, pave[4])
    c.rect(20, 28, 26, 32, pave[2])
    c.rect(9, 30, 22, 32, pave[2])
    c.hline(5, 16, 33, pave[4])
    c.hline(17, 26, 33, pave[3])
    # Base front piers & center treadle recess
    c.rect(5, 34, 10, 39, pave[2])
    c.vline(5, 34, 39, pave[3])
    c.rect(6, 34, 9, 35, pave[3])
    c.px(6, 36, pave[4])
    c.px(7, 37, pave[1])
    c.px(9, 36, pave[4])
    c.rect(21, 34, 26, 39, pave[1])
    c.vline(21, 34, 39, pave[2])
    c.hline(21, 25, 34, pave[2])
    c.px(22, 36, pave[3])
    c.px(25, 36, pave[3])
    # Center archway recess for treadle mechanism
    c.rect(11, 34, 20, 39, pave[0])
    c.rect(12, 35, 19, 38, ink[0])
    c.hline(11, 20, 39, None)
    c.hline(11, 20, 40, None)
    c.rect(11, 39, 20, 40, ink[0])

    # 3. Broad steel die sitting centered on top of the base (x:8..23, y:22..31)
    # Bolstered die foot collar
    c.rect(8, 29, 23, 31, steel[0])
    c.hline(9, 16, 30, steel[3])
    c.hline(17, 22, 30, steel[2])
    c.px(9, 30, steel[4])
    c.px(22, 30, steel[1])
    # Broad die block (top plane y:23..26, front face y:27..29)
    c.rect(9, 22, 22, 30, steel[0])
    c.rect(10, 23, 21, 26, steel[5])
    c.hline(10, 19, 23, steel[6])
    c.vline(10, 23, 25, steel[6])
    c.rect(18, 24, 21, 26, steel[4])
    # Polished striking zone & subtle upper ram shadow on die face
    c.rect(12, 24, 18, 25, steel[4])
    c.hline(13, 17, 24, steel[3])
    # Die front face
    c.hline(10, 16, 27, steel[5])
    c.hline(17, 21, 27, steel[4])
    c.rect(10, 28, 13, 29, steel[4])
    c.rect(14, 28, 18, 29, steel[3])
    c.rect(19, 28, 21, 29, steel[2])
    c.vline(21, 27, 29, steel[1])

    # 4. Twin black guide rails (left x:5..9, right x:22..26, y:2..29)
    # Left black rail
    c.rect(5, 2, 9, 29, kuro[0])
    # 3/4 post cap top plane
    c.rect(6, 3, 8, 4, kuro[4])
    c.px(6, 3, kuro[5])
    c.hline(6, 8, 5, kuro[5])
    # Left vertical rail body & inner guide groove
    c.vline(6, 6, 28, kuro[3])
    c.vline(7, 6, 28, kuro[2])
    c.vline(8, 6, 28, kuro[1])
    for ry in (8, 14, 20, 26):
        c.px(6, ry, kuro[5])
        c.px(7, ry, kuro[1])
    # Left rail base flange
    c.rect(4, 28, 9, 29, kuro[0])
    c.hline(5, 7, 28, kuro[3])
    c.px(8, 28, kuro[2])

    # Right black rail
    c.rect(22, 2, 26, 29, kuro[0])
    # 3/4 post cap top plane
    c.rect(23, 3, 25, 4, kuro[3])
    c.px(23, 3, kuro[4])
    c.hline(23, 25, 5, kuro[4])
    # Right vertical rail body & lit inner track
    c.vline(23, 6, 28, kuro[3])
    c.vline(24, 6, 28, kuro[2])
    c.vline(25, 6, 28, kuro[1])
    for ry in (8, 14, 20, 26):
        c.px(24, ry, kuro[4])
        c.px(25, ry, kuro[0])
    # Right rail base flange
    c.rect(22, 28, 27, 29, kuro[0])
    c.hline(23, 25, 28, kuro[2])
    c.px(26, 28, kuro[1])

    # 5. Square steel hammer head sitting high between twin rails (x:10..21, y:5..18)
    # Sliding side shoes engaging the black guide tracks
    c.vline(9, 9, 15, steel[0])
    c.vline(9, 10, 14, steel[3])
    c.vline(22, 9, 15, steel[0])
    c.vline(22, 10, 14, steel[2])

    c.rect(10, 5, 21, 18, steel[0])
    # Top plane of square hammer head (y:6..10 -> ~38% of block height)
    c.rect(11, 6, 20, 10, steel[5])
    c.hline(11, 18, 6, steel[6])
    c.vline(11, 6, 9, steel[6])
    c.rect(18, 8, 20, 10, steel[4])
    # Top lifting shackle / bolt boss
    c.rect(14, 4, 17, 7, steel[0])
    c.rect(15, 5, 16, 6, steel[4])
    c.px(15, 5, steel[6])
    c.hline(14, 17, 8, steel[3])
    # Front face of square hammer head (y:11..17)
    c.hline(11, 16, 11, steel[6])
    c.hline(17, 20, 11, steel[5])
    c.rect(11, 12, 13, 16, steel[4])
    c.rect(14, 12, 17, 16, steel[3])
    c.rect(18, 12, 19, 16, steel[2])
    c.vline(20, 12, 16, steel[1])
    # Stamped dwarven fuller recess on front of ram
    c.rect(13, 13, 18, 15, steel[2])
    c.hline(13, 17, 13, steel[1])
    c.vline(13, 13, 15, steel[1])
    c.hline(14, 18, 15, steel[4])
    # Chamfered lower striking face
    c.hline(11, 15, 17, steel[3])
    c.hline(16, 19, 17, steel[2])
    c.px(20, 17, steel[1])

    # 6. Copper treadle projecting from the front of the base (x:10..21, y:34..44)
    # Hinged lever neck emerging from center arch
    c.rect(13, 34, 18, 38, cop[0])
    c.vline(14, 34, 38, cop[4])
    c.rect(15, 34, 16, 38, cop[3])
    c.vline(17, 34, 38, cop[2])
    c.hline(14, 17, 34, cop[1])
    # Flared copper foot-pedal plate (3/4 top plane y:39..42, front lip y:43)
    c.rect(10, 38, 21, 44, cop[0])
    c.px(10, 38, None)
    c.px(21, 38, None)
    c.px(11, 38, cop[0])
    c.px(20, 38, cop[0])
    c.rect(11, 39, 20, 42, cop[3])
    c.rect(11, 39, 16, 41, cop[4])
    c.hline(11, 15, 39, cop[5])
    c.px(11, 40, cop[5])
    # Tread grip ridges across copper pedal
    for tx in range(12, 20, 2):
        c.px(tx, 40, cop[5] if tx < 16 else cop[4])
        c.px(tx + 1, 40, cop[2])
        c.px(tx, 42, cop[4] if tx < 16 else cop[3])
        c.px(tx + 1, 42, cop[2])
    # Front thickness of copper pedal
    c.hline(11, 15, 43, cop[2])
    c.hline(16, 20, 43, cop[1])

    return c.img


def draw_screw_jack():
    """32x32 px: A thick bronze screw rises from a squat red iron foot to a forked
    lifting saddle, with a short crossbar extending from both sides of the collar."""
    c = SpriteCanvas(32, 32)
    ink = PALETTE["ink"]
    red = PALETTE["red"]
    brz = PALETTE["yellow"]
    kuro = PALETTE["kuro"]
    steel = PALETTE["steel"]

    # 1. Soft opaque contact shadow under the squat red iron foot
    c.rect(5, 28, 26, 30, ink[1])
    c.rect(7, 29, 24, 30, ink[0])
    c.px(4, 28, ink[1])
    c.px(27, 28, ink[1])
    c.px(5, 30, None)
    c.px(6, 30, None)
    c.px(25, 30, None)
    c.px(26, 30, None)

    # 2. Squat red iron foot (x:4..27, y:17..29)
    # Wide bolted base flange
    c.rect(6, 23, 25, 29, red[0])
    c.rect(4, 24, 27, 28, red[0])
    c.hline(4, 5, 28, None)
    c.hline(26, 27, 28, None)
    c.px(6, 29, None)
    c.px(25, 29, None)
    # Flange 3/4 top rim & front thickness
    c.hline(5, 13, 24, red[4])
    c.hline(14, 21, 24, red[3])
    c.hline(22, 26, 24, red[2])
    c.hline(5, 11, 25, red[4])
    c.hline(12, 19, 25, red[3])
    c.hline(20, 26, 25, red[2])
    c.rect(5, 26, 12, 27, red[3])
    c.rect(13, 26, 20, 27, red[2])
    c.rect(21, 26, 26, 27, red[1])
    c.hline(8, 15, 28, red[2])
    c.hline(16, 23, 28, red[1])
    # Left & right anchor bolt lugs on flange
    c.rect(5, 24, 7, 26, red[4])
    c.px(6, 24, red[5])
    c.px(6, 26, red[2])
    c.rect(24, 24, 26, 26, red[2])
    c.px(25, 24, red[4])
    c.px(25, 26, red[1])

    # Squat bell housing & 3/4 elliptical top plane (x:7..24, y:17..25)
    c.rect(9, 17, 22, 22, red[0])
    c.rect(7, 19, 24, 24, red[0])
    c.rect(8, 18, 23, 23, red[0])
    # 3/4 top terrace of the red iron foot
    c.hline(10, 21, 18, red[4])
    c.hline(10, 15, 18, red[5])
    c.rect(9, 19, 22, 21, red[3])
    c.rect(9, 19, 15, 20, red[4])
    c.hline(9, 12, 19, red[5])
    c.rect(18, 19, 22, 21, red[2])
    # Squat cast-iron sloped front skirt with reinforcement ribs
    c.rect(8, 22, 12, 24, red[3])
    c.rect(13, 22, 18, 24, red[2])
    c.rect(19, 22, 23, 24, red[1])
    # Vertical cast ribs
    c.vline(10, 21, 24, red[4])
    c.px(10, 21, red[5])
    c.vline(15, 22, 25, red[3])
    c.vline(16, 22, 25, red[2])
    c.vline(21, 21, 24, red[2])

    # 3. Thick bronze screw rising from socket in red foot (x:11..20, y:11..20)
    # Recessed bronze base seated into red foot top plane
    c.hline(12, 19, 20, brz[0])
    c.hline(11, 20, 19, brz[0])
    c.rect(12, 12, 19, 19, brz[2])
    c.vline(11, 12, 19, brz[0])
    c.vline(20, 12, 19, brz[0])
    # Base cylindrical shading before helical ridges
    for sy in range(12, 20):
        c.px(12, sy, brz[4])
        c.px(13, sy, brz[5])
        c.px(14, sy, brz[4])
        c.px(15, sy, brz[3])
        c.px(16, sy, brz[3])
        c.px(17, sy, brz[2])
        c.px(18, sy, brz[1])
        c.px(19, sy, brz[1])

    # Helical square-cut bronze screw threads sloping down-right
    for crest_y in (13, 16, 19):
        # Notched outer thread teeth on left & right edges
        if crest_y - 1 >= 12:
            c.px(10, crest_y - 1, brz[0])
            c.px(11, crest_y - 1, brz[4])
            c.px(10, crest_y, brz[0])
            c.px(11, crest_y, brz[3])
        if crest_y <= 19:
            c.px(21, crest_y, brz[0])
            c.px(20, crest_y, brz[2])
        for sx in range(12, 20):
            ty = crest_y - 1 + ((sx - 12) // 4)
            if 12 <= ty <= 19:
                if sx <= 14:
                    c.px(sx, ty, brz[5])
                elif sx <= 17:
                    c.px(sx, ty, brz[4])
                else:
                    c.px(sx, ty, brz[3])
            gy = ty + 1
            if 12 <= gy <= 19:
                c.px(sx, gy, brz[1] if sx < 17 else brz[0])

    # 4. Dark forged collar + short steel crossbar extending from both sides (y:8..11)
    # Short crossbar left arm (x:2..9) and right arm (x:22..29)
    c.rect(2, 8, 9, 11, steel[0])
    c.hline(3, 9, 9, steel[5])
    c.hline(3, 6, 9, steel[6])
    c.hline(3, 9, 10, steel[3])
    # Left end stop-knob
    c.rect(2, 7, 3, 11, steel[0])
    c.px(2, 7, None)
    c.px(2, 11, None)
    c.px(3, 8, steel[6])
    c.px(3, 9, steel[5])
    c.px(3, 10, steel[3])

    c.rect(22, 8, 29, 11, steel[0])
    c.hline(22, 28, 9, steel[4])
    c.hline(22, 25, 9, steel[5])
    c.hline(22, 28, 10, steel[2])
    # Right end stop-knob
    c.rect(28, 7, 29, 11, steel[0])
    c.px(29, 7, None)
    c.px(29, 11, None)
    c.px(28, 8, steel[5])
    c.px(28, 9, steel[4])
    c.px(28, 10, steel[2])

    # Cylindrical collar around top of screw (x:9..22, y:8..11)
    c.rect(9, 8, 22, 11, kuro[0])
    c.hline(10, 16, 9, kuro[5])
    c.hline(17, 21, 9, kuro[4])
    c.px(10, 9, kuro[6])
    c.px(11, 9, kuro[6])
    c.hline(10, 13, 10, kuro[4])
    c.hline(14, 18, 10, kuro[3])
    c.hline(19, 21, 10, kuro[2])
    # Central boss / pin hole on collar front
    c.rect(15, 9, 16, 10, kuro[1])
    c.px(15, 9, kuro[5])

    # 5. Forked lifting saddle (x:9..22, y:1..8)
    # Left fork horn (x:9..13, y:1..7)
    c.rect(9, 1, 13, 7, steel[0])
    c.px(9, 1, None)
    c.px(10, 1, steel[0])
    # Top plane of left horn
    c.rect(10, 2, 12, 3, steel[6])
    c.px(12, 3, steel[5])
    # Front face of left horn
    c.rect(10, 4, 12, 6, steel[4])
    c.vline(12, 4, 6, steel[3])

    # Right fork horn (x:18..22, y:1..7)
    c.rect(18, 1, 22, 7, steel[0])
    c.px(22, 1, None)
    c.px(21, 1, steel[0])
    # Top plane of right horn
    c.rect(19, 2, 21, 3, steel[5])
    c.px(21, 3, steel[4])
    # Front face of right horn
    c.rect(19, 4, 21, 6, steel[3])
    c.vline(21, 4, 6, steel[2])

    # Recessed U-saddle cradle bridge between horns (x:12..19, y:4..8)
    c.rect(12, 4, 19, 8, steel[0])
    # Visible 3/4 top plane of U-trough floor (y:5..6)
    c.hline(13, 14, 5, steel[3])
    c.hline(15, 18, 5, steel[5])
    c.hline(13, 15, 6, steel[4])
    c.hline(16, 18, 6, steel[5])
    # Front face of saddle bridge (y:7) & swivel neck (y:8)
    c.hline(10, 14, 7, steel[4])
    c.hline(15, 18, 7, steel[3])
    c.hline(19, 21, 7, steel[2])
    c.px(9, 7, None)
    c.px(22, 7, None)
    c.px(10, 7, steel[0])
    c.px(21, 7, steel[0])
    c.hline(10, 11, 8, steel[0])
    c.hline(20, 21, 8, steel[0])
    c.hline(13, 16, 8, steel[3])
    c.hline(17, 18, 8, steel[2])

    return c.img


def draw_drawplate_bench():
    """48x32 px: A heavy oak bench carries an upright iron plate pierced by three
    large holes, with a copper wire coil lying on top and a deep iron brace across
    the front legs."""
    c = SpriteCanvas(48, 32)
    ink = PALETTE["ink"]
    wood = PALETTE["wood"]
    steel = PALETTE["steel"]
    cop = PALETTE["orange"]

    # 1. Soft opaque ground contact shadow under legs & bench frame
    c.rect(3, 28, 15, 30, ink[1])
    c.rect(4, 29, 13, 30, ink[0])
    c.rect(32, 28, 44, 30, ink[1])
    c.rect(34, 29, 43, 30, ink[0])
    c.rect(15, 28, 32, 29, ink[1])
    c.hline(16, 31, 28, ink[0])

    # 2. Rear heavy oak legs peeking in 3/4 perspective
    c.rect(11, 20, 14, 28, wood[0])
    c.rect(12, 21, 13, 27, wood[1])
    c.rect(33, 20, 36, 28, wood[0])
    c.rect(34, 21, 35, 27, wood[1])

    # 3. Front heavy oak legs (left x:4..10, right x:37..43, y:20..29)
    # Left front leg
    c.rect(4, 20, 10, 29, wood[0])
    c.vline(5, 21, 28, wood[5])
    c.vline(6, 21, 28, wood[4])
    c.vline(7, 21, 28, wood[3])
    c.vline(8, 21, 28, wood[3])
    c.vline(9, 21, 28, wood[2])
    # Right front leg
    c.rect(37, 20, 43, 29, wood[0])
    c.vline(38, 21, 28, wood[4])
    c.vline(39, 21, 28, wood[3])
    c.vline(40, 21, 28, wood[2])
    c.vline(41, 21, 28, wood[2])
    c.vline(42, 21, 28, wood[1])

    # 4. Deep iron brace across the front legs (x:4..43, y:22..27)
    c.rect(4, 22, 43, 27, steel[0])
    # 3/4 top ledge of deep iron brace
    c.hline(5, 26, 23, steel[5])
    c.hline(27, 42, 23, steel[4])
    c.hline(5, 11, 23, steel[6])
    # Deep front web & bolted end brackets over front legs
    c.rect(5, 24, 10, 26, steel[4])
    c.vline(10, 24, 26, steel[2])
    c.px(6, 24, steel[6])
    c.px(6, 25, steel[1])
    c.px(8, 25, steel[6])
    c.px(8, 26, steel[1])

    c.rect(11, 24, 36, 26, steel[3])
    c.hline(11, 36, 24, steel[2])
    c.hline(11, 36, 26, steel[1])
    # Girder stiffener rivets along center span
    for rx in (15, 21, 27, 32):
        c.px(rx, 25, steel[5])
        c.px(rx + 1, 25, steel[1])

    c.rect(37, 24, 42, 26, steel[2])
    c.vline(37, 24, 26, steel[4])
    c.vline(42, 24, 26, steel[1])
    c.px(39, 24, steel[5])
    c.px(39, 25, steel[0])
    c.px(41, 25, steel[5])
    c.px(41, 26, steel[0])

    # 5. Heavy oak bench top slab (x:2..45, y:9..20)
    # 3/4 top plane (y:10..16) + thick front edge (y:17..19)
    c.rect(2, 9, 45, 20, wood[0])
    c.px(2, 9, None)
    c.px(45, 9, None)
    c.px(3, 9, wood[0])
    c.px(44, 9, wood[0])

    # Oak top plane
    c.rect(3, 10, 44, 16, wood[5])
    c.hline(3, 34, 10, wood[6])
    c.vline(3, 10, 15, wood[6])
    c.rect(36, 10, 44, 16, wood[4])
    c.hline(35, 44, 10, wood[5])
    # Plank join & rich oak grain streaks
    c.hline(3, 44, 13, wood[3])
    c.hline(4, 29, 14, wood[6])
    for gx, gy in ((6, 11), (7, 11), (19, 15), (20, 15), (30, 11), (31, 11), (40, 15), (41, 15)):
        c.px(gx, gy, wood[4])
    for gx, gy in ((8, 15), (9, 15), (26, 12)):
        c.px(gx, gy, wood[6])

    # Thick front vertical face of heavy oak slab (y:17..19)
    c.rect(3, 17, 19, 19, wood[3])
    c.rect(20, 17, 36, 19, wood[2])
    c.rect(37, 17, 44, 19, wood[1])
    c.hline(3, 16, 17, wood[4])
    c.hline(17, 34, 17, wood[3])
    c.hline(35, 44, 17, wood[2])
    # Mortise peg details on front apron
    for px_x in (6, 9, 38, 41):
        c.px(px_x, 18, wood[4] if px_x < 20 else wood[3])
        c.px(px_x, 19, wood[1] if px_x < 20 else wood[0])

    # 6. Upright iron drawplate pierced by three large holes (x:5..27, y:1..14)
    # Shadow cast onto oak top plane
    c.hline(6, 27, 14, wood[2])
    c.px(27, 13, wood[2])
    # Bolted base flange anchored to bench top
    c.rect(5, 12, 27, 13, steel[0])
    c.hline(6, 17, 12, steel[4])
    c.hline(18, 26, 12, steel[3])
    c.px(6, 12, steel[6])
    c.px(26, 12, steel[5])

    # Upright thick iron plate body (x:6..26, y:1..12)
    c.rect(6, 1, 26, 12, steel[0])
    c.px(6, 1, None)
    c.px(26, 1, None)
    c.px(7, 1, steel[0])
    c.px(25, 1, steel[0])
    # 3/4 top edge plane of upright iron plate (y:2..3)
    c.rect(7, 2, 17, 3, steel[6])
    c.rect(18, 2, 25, 3, steel[5])
    # Front-top chamfer (y:4) & front plate face (y:5..11)
    c.hline(7, 16, 4, steel[5])
    c.hline(17, 25, 4, steel[4])
    c.rect(7, 5, 11, 11, steel[4])
    c.rect(12, 5, 21, 11, steel[3])
    c.rect(22, 5, 25, 11, steel[2])

    # Three large circular pierced holes (centers at x=10, 16, 22; y=7)
    for cx in (10, 16, 22):
        # Dark circular inner bore outline
        for dx, dy in (
            (0, -2),
            (-1, -1), (1, -1),
            (-2, 0), (2, 0),
            (-1, 1), (1, 1),
            (0, 2),
        ):
            c.px(cx + dx, 7 + dy, steel[0])
        # Catchlight on lower-right bevel of each large hole
        c.px(cx + 1, 9, steel[5])
        c.px(cx, 10, steel[5] if cx < 22 else steel[4])
        # Punch clean transparent circular opening (alpha 0) above bench horizon
        c.px(cx, 6, None)
        c.px(cx - 1, 7, None)
        c.px(cx, 7, None)
        c.px(cx + 1, 7, None)
        c.px(cx, 8, None)

    # 7. Copper wire coil lying flat on right side of oak bench top (x:28..42, y:10..15)
    # Subtle shadow on oak bench under front/right of coil
    c.hline(30, 41, 16, wood[3])
    c.px(42, 15, wood[3])

    # Outer 3/4 oval silhouette of copper coil
    c.hline(31, 39, 10, cop[0])
    c.hline(29, 41, 11, cop[0])
    c.rect(28, 12, 42, 13, cop[0])
    c.hline(29, 41, 14, cop[0])
    c.hline(31, 39, 15, cop[0])

    # Wound copper wire strands around torus
    c.hline(31, 36, 11, cop[5])
    c.hline(37, 40, 11, cop[4])
    c.px(30, 11, cop[4])

    # Left & right wire bundle thickness
    c.rect(29, 12, 31, 13, cop[4])
    c.px(29, 12, cop[5])
    c.px(30, 12, cop[5])
    c.px(31, 13, cop[3])

    c.rect(39, 12, 41, 13, cop[3])
    c.px(40, 12, cop[4])
    c.px(41, 13, cop[1])
    c.px(39, 13, cop[2])

    # Open center of coil showing oak bench surface inside
    c.rect(32, 12, 38, 13, cop[0])
    c.rect(33, 12, 37, 13, wood[4])
    c.hline(33, 37, 12, wood[3])

    # Front strand bundle with diagonal wire twists
    c.hline(30, 40, 14, cop[3])
    for wx in (30, 33, 36):
        c.px(wx, 14, cop[5] if wx < 35 else cop[4])
        c.px(wx + 1, 14, cop[3])
        c.px(wx + 2, 14, cop[2])
    c.px(40, 14, cop[1])

    # Loose copper wire tail feeding across bench top toward drawplate
    c.hline(24, 29, 15, cop[0])
    c.hline(24, 30, 14, cop[4])
    c.px(25, 14, cop[5])
    c.px(28, 14, cop[5])
    c.px(23, 14, cop[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-treadle-hammer", (32, 48), draw_treadle_hammer()),
        ("fa-dwarven-screw-jack", (32, 32), draw_screw_jack()),
        ("fa-dwarven-drawplate-bench", (48, 32), draw_drawplate_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()