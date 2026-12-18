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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    put(img, x, y, color)


def draw_boot_bookends():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ramps
    shd = P["pavement"]
    purp = [P["ink"][0], P["ink"][1], P["pink"][1], P["navy"][3], P["navy"][4], P["navy"][5]]
    gold = P["yellow"]
    grn = P["green"]
    page = P["cream"]
    sole = P["darkwood"]

    # 1. Soft opaque contact shadow on floor
    fill_ellipse(img, 15.5, 28.0, 14.5, 2.6, shd[1])
    fill_ellipse(img, 15.5, 27.6, 12.5, 2.0, shd[0])

    # 2. Central thick green spellbook (standing upright in 3/4 view)
    # Top plane of book (y=3..7, x=11..20): covers wrap pages open toward front/top
    # Back cover top edge (y=3)
    hline(img, 11, 20, 3, grn[0])
    hline(img, 12, 19, 4, grn[4])
    put(img, 11, 4, grn[0])
    put(img, 20, 4, grn[0])

    # Top page block (y=5..6) showing layered cream pages
    for y in (5, 6):
        put(img, 11, y, grn[0])
        put(img, 12, y, grn[3])
        hline(img, 13, 18, y, page[5] if y == 5 else page[4])
        put(img, 15, y, page[3])  # page seam texture
        put(img, 17, y, page[3])
        put(img, 19, y, grn[2])
        put(img, 20, y, grn[0])

    # Front edge of top plane / upper rim of spine & covers (y=7)
    put(img, 11, 7, grn[0])
    hline(img, 12, 13, 7, grn[4])
    hline(img, 14, 17, 7, page[3])
    hline(img, 18, 19, 7, grn[3])
    put(img, 20, 7, grn[0])

    # Vertical front elevation of upright spellbook (y=8..27, x=11..20)
    # Left board (x=11..13), recessed page edges / thick spine face?
    # Let's show spine facing viewer slightly angled, or front cover facing left-front and pages on right!
    # Wait: spine facing front-left (x=12..17 is spine with raised ribs & gold runes, x=18..19 is front board/pages)
    # Actually, a thick book standing upright between two bookends usually has its SPINE facing forward (x=12..19)!
    # If spine faces forward, top plane shows the U-shape of cover+pages+cover opening AWAY (at y=4..5) and curved spine at front (y=6..7)!
    # Let's refine top plane (y=3..8) so spine is at the front (y=7..8) and page block goes back to y=3..6!
    rect(img, 11, 3, 20, 8, (0, 0, 0, 0))
    # Back edge of book top (pages + two cover tips at y=3)
    put(img, 11, 3, grn[0])
    put(img, 12, 3, grn[3])
    hline(img, 13, 18, 3, page[1])
    put(img, 19, 3, grn[2])
    put(img, 20, 3, grn[0])

    for y in (4, 5, 6):
        put(img, 11, y, grn[0])
        put(img, 12, y, grn[4] if y < 6 else grn[3])
        hline(img, 13, 18, y, page[5] if y == 4 else (page[4] if y == 5 else page[3]))
        put(img, 14, y, page[3] if y == 4 else page[2])
        put(img, 16, y, page[3] if y == 4 else page[2])
        put(img, 19, y, grn[3] if y < 6 else grn[2])
        put(img, 20, y, grn[0])

    # Curved spine top rim at y=7..8
    put(img, 11, 7, grn[0])
    hline(img, 12, 16, 7, grn[5])
    hline(img, 17, 19, 7, grn[4])
    put(img, 20, 7, grn[0])

    put(img, 11, 8, grn[0])
    hline(img, 12, 14, 8, grn[4])
    hline(img, 15, 18, 8, grn[3])
    put(img, 19, 8, grn[2])
    put(img, 20, 8, grn[0])

    # Upright Spine Body (y=9..27, x=11..20)
    for y in range(9, 27):
        put(img, 11, y, grn[0])
        put(img, 12, y, grn[4])
        put(img, 13, y, grn[3])
        put(img, 14, y, grn[3])
        put(img, 15, y, grn[3])
        put(img, 16, y, grn[2])
        put(img, 17, y, grn[2])
        put(img, 18, y, grn[1])
        put(img, 19, y, grn[1])
        put(img, 20, y, grn[0])

    # Spine bottom outline
    hline(img, 11, 20, 27, grn[0])

    # Raised horizontal binding ribs & gold arcane trim on spine
    for ry in (11, 16, 21, 25):
        put(img, 12, ry, gold[4])
        hline(img, 13, 16, ry, gold[3])
        hline(img, 17, 18, ry, gold[2])
        put(img, 19, ry, gold[1])
        # Shadow immediately under rib
        if ry + 1 < 27:
            hline(img, 12, 19, ry + 1, grn[1])
            put(img, 12, ry + 1, grn[2])

    # Glowing/gold rune emblem between ribs 11 and 16 (y=13..14)
    put(img, 15, 13, gold[5])
    put(img, 16, 13, gold[4])
    put(img, 14, 14, gold[4])
    put(img, 17, 14, gold[3])
    # Small gem/clasp detail between ribs 16 and 21 (y=18..19)
    put(img, 15, 18, grn[5])
    put(img, 16, 18, grn[4])
    put(img, 15, 19, gold[4])
    put(img, 16, 19, gold[3])

    # 3. Left Purple Boot (pointing left, stiff gold-trimmed cuff pressed flat against x=11)
    # Top opening of left boot cuff (3/4 ellipse y=9..13, x=4..11)
    # Gold rim around cuff top (x=4..11, y=9..13)
    hline(img, 5, 10, 9, gold[0])
    put(img, 4, 10, gold[0])
    hline(img, 5, 10, 10, gold[4])
    put(img, 11, 10, gold[1])

    put(img, 4, 11, gold[0])
    put(img, 5, 11, gold[5])
    hline(img, 6, 9, 11, purp[0])  # dark hollow interior of boot opening
    put(img, 10, 11, gold[3])
    put(img, 11, 11, gold[1])

    put(img, 4, 12, gold[0])
    put(img, 5, 12, gold[4])
    hline(img, 6, 9, 12, purp[1])  # interior depth
    put(img, 10, 12, gold[3])
    put(img, 11, 12, gold[0])

    # Front lip of gold cuff trim (y=13..14)
    put(img, 4, 13, gold[0])
    hline(img, 5, 8, 13, gold[5])
    hline(img, 9, 10, 13, gold[3])
    put(img, 11, 13, gold[1])

    put(img, 4, 14, gold[0])
    hline(img, 5, 7, 14, gold[4])
    hline(img, 8, 10, 14, gold[2])
    put(img, 11, 14, gold[0])

    # Stiff vertical gold seam running down inner side next to book (x=11, y=15..22)
    for y in range(15, 23):
        put(img, 11, y, gold[3] if y % 2 == 1 else gold[2])

    # Boot shaft (y=15..22, x=5..10)
    for y in range(15, 22):
        put(img, 5, y, purp[0])
        put(img, 6, y, purp[4])
        put(img, 7, y, purp[3])
        put(img, 8, y, purp[3] if y < 19 else purp[2])
        put(img, 9, y, purp[2])
        put(img, 10, y, purp[1])

    # Foot / Vamp + Curled Elf/Wizard Toe pointing LEFT (x=1..11, y=20..27)
    # Instep slopes out to the left at y=21..24, then curls UP at x=1..4, y=18..24
    # Top plane of foot vamp (3/4 view lit from top-left!)
    hline(img, 3, 5, 21, purp[0])
    hline(img, 4, 7, 22, purp[5])
    put(img, 8, 22, purp[3])
    put(img, 9, 22, purp[2])
    put(img, 10, 22, purp[1])

    for x in range(3, 11):
        c = purp[4] if x < 7 else (purp[3] if x < 9 else purp[2])
        put(img, x, 23, c)
    for x in range(2, 11):
        c = purp[3] if x < 6 else (purp[2] if x < 9 else purp[1])
        put(img, x, 24, c)
    for x in range(3, 11):
        c = purp[2] if x < 7 else purp[1]
        put(img, x, 25, c)

    # Outward curled toe tip on left (x=1..4, y=18..24)
    # Curl rises up and curves slightly inward at tip (x=2, y=18)
    put(img, 2, 18, purp[0])
    put(img, 3, 18, purp[0])
    put(img, 1, 19, purp[0])
    put(img, 2, 19, purp[5])
    put(img, 3, 19, purp[4])
    put(img, 4, 19, purp[0])

    put(img, 1, 20, purp[0])
    put(img, 2, 20, purp[5])
    put(img, 3, 20, purp[3])
    put(img, 4, 20, purp[0])

    put(img, 1, 21, purp[0])
    put(img, 2, 21, purp[4])
    put(img, 3, 21, purp[4])

    put(img, 1, 22, purp[0])
    put(img, 2, 22, purp[4])
    put(img, 3, 22, purp[4])

    put(img, 1, 23, purp[0])
    put(img, 2, 23, purp[3])
    put(img, 1, 24, purp[0])
    put(img, 2, 25, purp[0])

    # Gold toe cap / buckle accent on left boot
    put(img, 2, 18, gold[0])
    put(img, 2, 19, gold[5])
    put(img, 6, 21, gold[4])
    put(img, 7, 21, gold[3])

    # Left Boot Leather Sole & Heel (y=26..27, x=3..11)
    hline(img, 3, 6, 26, sole[4])
    hline(img, 7, 8, 26, sole[2])  # arch gap shadow
    hline(img, 9, 10, 26, sole[3])  # heel block
    put(img, 11, 26, sole[1])
    hline(img, 3, 11, 27, sole[0])
    put(img, 7, 27, shd[0])  # slight arch notch

    # 4. Right Purple Boot (pointing right, stiff gold-trimmed cuff pressed flat against x=20)
    # Top opening of right boot cuff (y=9..14, x=20..27) - lit from top-left
    hline(img, 21, 26, 9, gold[0])
    put(img, 20, 10, gold[1])
    hline(img, 21, 26, 10, gold[4])
    put(img, 27, 10, gold[0])

    put(img, 20, 11, gold[2])
    put(img, 21, 11, gold[4])
    hline(img, 22, 25, 11, purp[0])  # dark hollow opening
    put(img, 26, 11, gold[2])
    put(img, 27, 11, gold[0])

    put(img, 20, 12, gold[1])
    put(img, 21, 12, gold[4])
    hline(img, 22, 25, 12, purp[1])
    put(img, 26, 12, gold[2])
    put(img, 27, 12, gold[0])

    # Front lip of gold cuff trim (y=13..14)
    put(img, 20, 13, gold[2])
    hline(img, 21, 23, 13, gold[4])
    hline(img, 24, 26, 13, gold[3])
    put(img, 27, 13, gold[0])

    put(img, 20, 14, gold[1])
    hline(img, 21, 23, 14, gold[3])
    hline(img, 24, 26, 14, gold[2])
    put(img, 27, 14, gold[0])

    # Stiff vertical gold seam bracing the book on x=20 (y=15..22)
    for y in range(15, 23):
        put(img, 20, y, gold[3] if y % 2 == 1 else gold[2])

    # Right Boot shaft (y=15..22, x=21..26) - top-left light means left side x=21..22 is lighter, right x=25 is darker
    for y in range(15, 22):
        put(img, 21, y, purp[4])
        put(img, 22, y, purp[3])
        put(img, 23, y, purp[3] if y < 19 else purp[2])
        put(img, 24, y, purp[2])
        put(img, 25, y, purp[1])
        put(img, 26, y, purp[0])

    # Right Boot Foot / Vamp + Curled Toe pointing RIGHT (x=20..30, y=18..27)
    hline(img, 26, 28, 21, purp[0])
    put(img, 21, 22, purp[4])
    put(img, 22, 22, purp[4])
    hline(img, 23, 26, 22, purp[4])
    put(img, 27, 22, purp[3])

    for x in range(21, 29):
        c = purp[3] if x < 26 else purp[2]
        put(img, x, 23, c)
    for x in range(21, 30):
        c = purp[3] if x < 24 else (purp[2] if x < 27 else purp[1])
        put(img, x, 24, c)
    for x in range(21, 29):
        c = purp[2] if x < 24 else purp[1]
        put(img, x, 25, c)

    # Outward curled toe tip on right (x=27..30, y=18..25)
    put(img, 28, 18, purp[0])
    put(img, 29, 18, grad := gold[0])
    put(img, 27, 19, purp[0])
    put(img, 28, 19, purp[4])
    put(img, 29, 19, gold[4])
    put(img, 30, 19, purp[0])

    put(img, 27, 20, purp[0])
    put(img, 28, 20, purp[4])
    put(img, 29, 20, purp[2])
    put(img, 30, 20, purp[0])

    put(img, 28, 21, purp[4])
    put(img, 29, 21, purp[2])
    put(img, 30, 21, purp[0])

    put(img, 28, 22, purp[3])
    put(img, 29, 22, purp[2])
    put(img, 30, 22, purp[0])

    put(img, 29, 23, purp[2])
    put(img, 30, 23, purp[0])
    put(img, 30, 24, purp[0])
    put(img, 29, 25, purp[0])

    # Gold buckle accent on right ankle
    put(img, 24, 21, gold[4])
    put(img, 25, 21, gold[3])

    # Right Boot Leather Sole & Heel (y=26..27, x=20..28)
    put(img, 20, 26, sole[2])
    hline(img, 21, 22, 26, sole[3])  # heel block
    hline(img, 23, 24, 26, sole[1])  # arch recess
    hline(img, 25, 28, 26, sole[3])  # sole forepart
    hline(img, 20, 28, 27, sole[0])
    put(img, 24, 27, shd[0])

    return img


def get_torus_samples(cx, cy, rx, ry, angle_deg, r_tube, n_steps=360):
    """Return sample points along a tilted ellipse in 2D with depth parameter."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for i in range(n_steps):
        th = 2.0 * math.pi * i / n_steps
        ex = rx * math.cos(th)
        ey = ry * math.sin(th)
        px = cx + ex * ca - ey * sa
        py = cy + ex * sa + ey * ca
        pts.append((th, px, py))
    return pts


def draw_ring_arc(img, cx, cy, rx, ry, angle_deg, r_tube, th_start_deg, th_end_deg, ramp):
    """
    Draw an arc of a thick 3D brass hoop (torus cross-section) from th_start_deg to th_end_deg.
    Uses explicit distance-to-arc math so outlines, specular highlights, and 3/4 tube depth are crisp.
    """
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    # Sample centerline densely along requested angular interval
    steps = int(max(80, abs(th_end_deg - th_start_deg) * 2))
    samples = []
    for i in range(steps + 1):
        deg = th_start_deg + (th_end_deg - th_start_deg) * (i / steps)
        th = math.radians(deg)
        ex = rx * math.cos(th)
        ey = ry * math.sin(th)
        px = cx + ex * ca - ey * sa
        py = cy + ex * sa + ey * ca
        samples.append((px, py))

    # Bounding box
    min_x = max(0, int(min(p[0] for p in samples) - r_tube - 2))
    max_x = min(img.width - 1, int(max(p[0] for p in samples) + r_tube + 2))
    min_y = max(0, int(min(p[1] for p in samples) - r_tube - 2))
    max_y = min(img.height - 1, int(max(p[1] for p in samples) + r_tube + 2))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            # Find closest point on centerline arc
            best_d2 = 9999.0
            best_dx = 0.0
            best_dy = 0.0
            for px, py in samples:
                dx = x - px
                dy = y - py
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best_dx = dx
                    best_dy = dy

            dist = math.sqrt(best_d2)
            if dist <= r_tube:
                # Outline on outer boundary of the brass tube
                if dist >= r_tube - 0.92:
                    put(img, x, y, ramp[0])
                else:
                    # 3D tube normal lighting from top-left (-0.7, -0.7, +0.55)
                    nx = best_dx / r_tube
                    ny = best_dy / r_tube
                    nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
                    light = -0.62 * nx - 0.68 * ny + 0.42 * nz
                    # Map light to brass ramp [1..5]
                    if light > 0.52:
                        col = ramp[5]
                    elif light > 0.22:
                        col = ramp[4]
                    elif light > -0.10:
                        col = ramp[3]
                    elif light > -0.38:
                        col = ramp[2]
                    else:
                        col = ramp[1]
                    put(img, x, y, col)


def draw_magicians_linking_rings():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    shd = P["pavement"]
    # Rich polished brass ramp (6 shades, dark outline yellow[0] -> bright specular yellow[5])
    brass = P["yellow"]
    # Slightly warmer/deeper brass accent for cast-shadow junctions
    brass_deep = [P["yellow"][0], P["orange"][1], P["yellow"][2], P["yellow"][3], P["yellow"][4], P["yellow"][5]]

    # 1. Ground contact shadow under the flat base ring & overhanging upper rings
    fill_ellipse(img, 16.0, 26.2, 13.8, 4.8, shd[1])
    fill_ellipse(img, 16.0, 26.0, 11.5, 3.6, shd[0])
    # Hollow center of shadow slightly lighter so base ring hole reads clearly
    fill_ellipse(img, 16.0, 25.0, 5.5, 1.6, shd[1])

    # Geometry of the 3 interlocking thick brass hoops (32x32, 3/4 top-down view):
    # Ring A (Lowest, lying flat on floor):
    #   cx=16.0, cy=23.5, rx=11.2, ry=4.6, angle=0 deg, r_tube=2.35
    #   th in [180..360] is back half (top on screen, y~18.9); th in [0..180] is front half (bottom, y~28.1)
    #
    # Ring B (Upper-left hoop, tilted & propped upright-left through Ring A & linked with Ring C):
    #   cx=11.8, cy=14.8, rx=8.2, ry=6.0, angle=-28 deg, r_tube=2.3
    #
    # Ring C (Upper-right hoop, tilted opposite angle & linked through BOTH Ring B and Ring A):
    #   cx=20.2, cy=14.8, rx=8.2, ry=6.0, angle=28 deg, r_tube=2.3

    # Let's layer segments cleanly for unmistakable true physical interlocking (Borromean / Magician's 3-ring link)!
    # Interlock checks:
    # - Ring B bottom passes UNDER Ring A's back-left rim or OVER back rim and UNDER front rim!
    #   Wait: "with the lowest lying flat and the upper two propped together above its rim"
    #   If Ring B and Ring C link into Ring A:
    #   - Ring B's lower loop hooks THROUGH Ring A (goes behind Ring A's front-left rim, and in front of Ring A's back-left rim, OR rests hooked around Ring A's back/side rim!).
    #   Let's check coordinates:
    #   Ring A back rim is around y=19.0; front rim is around y=28.1.
    #   If Ring B has cy=15.2, ry=6.5 -> lowest centerline point is y ~ 22.0 (tube bottom y ~ 24.3).
    #   That sits right inside Ring A's center hole (y=21..25) and crosses Ring A's back rim (y=19)!
    #   Specifically, Ring B's back/outer leg goes BEHIND Ring A's back-left rim, while Ring B's inner-bottom leg comes IN FRONT OF Ring A's back rim (sitting inside Ring A's bowl, behind Ring A's front rim)! That physically hooks Ring B onto Ring A!
    #   And same for Ring C on the right: Ring C's lower-right leg goes BEHIND Ring A's back-right rim, and its lower-inner leg comes OVER Ring A's back rim into the bowl (behind Ring A's front rim)!
    #   AND at the top/middle (x~16, y~9..19), Ring B and Ring C interlock with each other:
    #   - At upper crossing (y~10, x~16): Ring B passes IN FRONT OF Ring C.
    #   - At lower-middle crossing (y~19, x~16): Ring C passes IN FRONT OF Ring B!

    rA = (16.0, 23.2, 11.2, 4.8, 0.0, 2.35)
    rB = (12.0, 14.5, 8.2, 6.2, 35.0, 2.25)
    rC = (20.0, 14.5, 8.2, 6.2, -35.0, 2.25)

    # Trace angles for rB (cx=12, cy=14.5, rx=8.2, ry=6.2, angle=+35 deg):
    # th=0 -> right-down (x~18.7, y~19.2) [lower-middle crossing with C & over A's back rim]
    # th=90 -> down-left (x~8.5, y~19.6) [crosses A's back-left rim]
    # th=180 -> up-left (x~5.3, y~9.8)
    # th=270 -> up-right (x~15.5, y~9.4) [upper crossing with C]

    # Trace angles for rC (cx=20, cy=14.5, rx=8.2, ry=6.2, angle=-35 deg):
    # th=0 -> right-up (x~26.7, y~9.8)
    # th=90 -> down-right (x~23.5, y~19.6) [crosses A's back-right rim]
    # th=180 -> down-left (x~13.3, y~19.2) [lower-middle crossing with B & over A's back rim]
    # th=270 -> up-left (x~16.5, y~9.4) [upper crossing with B]

    # Layer 1 (furthest back):
    # - Outer-lower back arcs of B (th=55..150) and C (th=30..125) that tuck BEHIND Ring A's back rim
    draw_ring_arc(img, *rB, 55, 165, brass_deep)
    draw_ring_arc(img, *rC, 15, 125, brass_deep)

    # Layer 2:
    # - Ring A's entire back half (th=175..365), passing OVER B's left-lower leg and C's right-lower leg!
    draw_ring_arc(img, *rA, 175, 365, brass)

    # Layer 3:
    # - Ring C's upper arc (th=215..375 -> 215..360 and 0..15), which passes BEHIND Ring B at top (th~270)
    draw_ring_arc(img, *rC, 215, 375, brass)

    # Layer 4:
    # - Ring B's lower-inner & right arc (th=-35..60), which comes OVER Ring A's back rim into Ring A's center,
    #   and passes BEHIND Ring C's lower-inner leg at x~16, y~19!
    draw_ring_arc(img, *rB, -35, 60, brass)

    # Layer 5:
    # - Ring C's lower-inner arc (th=120..220), which comes OVER Ring A's back rim AND passes IN FRONT OF Ring B at lower-middle (x~16, y~19)!
    draw_ring_arc(img, *rC, 120, 220, brass)

    # Layer 6:
    # - Ring B's upper-left & top-front arc (th=160..330), which sweeps high on top-left and passes IN FRONT OF Ring C at upper crossing (x~16, y~9.5)!
    draw_ring_arc(img, *rB, 160, 330, brass)

    # Layer 7 (closest to viewer):
    # - Ring A's front half (th=0..180), lying flat in the foreground, cradling the bottom of the linked upper rings
    draw_ring_arc(img, *rA, -5, 185, brass)

    # Crisp pixel polish: add metallic specular gleam clusters on top-left facing crests of each brass hoop
    # Ring B top-left crest
    put(img, 7, 7, brass[5])
    put(img, 8, 7, brass[5])
    put(img, 6, 8, brass[5])
    # Ring C top-right/upper-left lit rim
    put(img, 20, 7, brass[5])
    put(img, 21, 7, brass[5])
    # Ring A front-left & back-left top rim highlights
    put(img, 6, 22, brass[5])
    put(img, 7, 23, brass[5])
    put(img, 8, 25, brass[5])
    put(img, 9, 25, brass[5])

    return img


def draw_match_wand(img, x0, y0, x1, y1, stick_ramp, head_ramp):
    """
    Draw a giant wooden match wand from base (x0, y0) inside thimble up to bulbous blue head at (x1, y1).
    """
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    # Wooden shaft (square/cylindrical 3-4px wide with dark wood[0] outline)
    for i in range(steps + 1):
        t = i / steps
        cx = round(x0 + (x1 - x0) * t)
        cy = round(y0 + (y1 - y0) * t)
        put(img, cx - 2, cy, stick_ramp[0])
        put(img, cx - 1, cy, stick_ramp[5])
        put(img, cx, cy, stick_ramp[4])
        put(img, cx + 1, cy, stick_ramp[2])
        put(img, cx + 2, cy, stick_ramp[0])

    # Bulbous blue match head centered at (x1, y1) - teardrop/oval ~7x8 px
    hx, hy = x1, y1
    rx, ry = 3.4, 4.0
    for y in range(int(hy - ry - 1), int(hy + ry + 2)):
        for x in range(int(hx - rx - 1), int(hx + rx + 2)):
            nx = (x - hx) / rx
            ny = (y - hy) / ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.68:
                    put(img, x, y, head_ramp[0])
                else:
                    # Top-left lighting + bulbous volume
                    nz = math.sqrt(max(0.0, 1.0 - d))
                    light = -0.55 * nx - 0.60 * ny + 0.55 * nz
                    if light > 0.58:
                        c = head_ramp[5]
                    elif light > 0.28:
                        c = head_ramp[4]
                    elif light > -0.05:
                        c = head_ramp[3]
                    elif light > -0.32:
                        c = head_ramp[2]
                    else:
                        c = head_ramp[1]
                    put(img, x, y, c)

    # Neck collar transition where blue sulfur meets wood stick
    put(img, int(hx - 1), int(hy + 4), head_ramp[0])
    put(img, int(hx), int(hy + 4), head_ramp[1])
    put(img, int(hx + 1), int(hy + 4), head_ramp[0])
    # Extra crisp specular spark on top-left of bulbous blue head
    put(img, int(hx - 1), int(hy - 2), head_ramp[5])
    put(img, int(hx - 2), int(hy - 1), head_ramp[5])


def draw_thimble_of_wands():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    shd = P["pavement"]
    silv = P["steel"]
    stick = P["cedar"]
    blue = P["blue"]

    # 1. Soft opaque contact shadow under upturned thimble base
    fill_ellipse(img, 16.0, 28.5, 9.5, 2.5, shd[1])
    fill_ellipse(img, 16.0, 28.2, 7.8, 1.8, shd[0])

    # 2. Upturned Silver Thimble back rim (3/4 top-down mouth ellipse at y=15, cx=16, rx=8.5, ry=3.0)
    # "An upturned silver thimble" = resting on its closed dome/flat-top crown at the bottom (or wide collared rim at top, closed rounded/dimpled base at bottom like a cup!)
    # Notice description: "holds three giant wooden matches with bulbous blue heads stepped across the top and broad dimples around the base."
    # Yes! An upturned thimble acts like a little silver bucket/cup: open circular rim at y=15, tapering down toward the dimpled rounded base at y=28!

    # Draw back half of silver open rim first (y=12..15)
    for y in range(12, 16):
        for x in range(7, 26):
            nx = (x - 16.0) / 8.8
            ny = (y - 15.0) / 3.0
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.72:
                    put(img, x, y, silv[0])
                elif d >= 0.44:
                    # Upper rolled silver lip
                    put(img, x, y, silv[5] if x < 17 else silv[4])
                else:
                    # Dark hollow interior of upturned thimble (shaded right-to-left inside)
                    put(img, x, y, silv[1] if x < 16 else silv[2])

    # 3. Three giant wooden matches emerging from inside the thimble, bulbous blue heads stepped across the top!
    # Stepped heights across the top:
    # - Left wand: lowest or highest? "stepped across the top" -> e.g. Left (high: y=5), Middle (mid: y=7) or Left (y=9), Mid (y=6), Right (y=4) — ascending staircase step across the top!
    # Let's make a clear staircase step across the top:
    # Left match head at (9, 9), Middle match head at (16, 6), Right match head at (23, 4) — OR Left high (9, 5), Center mid (16, 7), Right low (23, 10)!
    # Left=(9, 5), Center=(16, 7), Right=(23, 10) gives awesome diagonal composition AND puts brightest top-left light on the tallest head!
    # Let's check vertical span: heads from y=1..14, thimble rim at y=12..18, thimble body+dimpled base y=16..29 -> fills almost the entire 32x32 canvas cleanly!

    # Draw back/middle match first, then side matches so overlaps in the cup opening are natural
    draw_match_wand(img, 13, 16, 9, 6, stick, blue)     # Left match (tallest: head center y=6, top y=2)
    draw_match_wand(img, 16, 17, 16, 8, stick, blue)    # Center match (middle step: head center y=8, top y=4)
    draw_match_wand(img, 19, 16, 23, 10, stick, blue)   # Right match (lowest step: head center y=10, top y=6)

    # 4. Upturned Silver Thimble Front Face, Rolled Rim & Broad Dimpled Base (y=15..29)
    # Tapered cup profile: at y=15 half-width is 8.8 (x=7..25); at y=26 half-width is 6.4 (x=10..22); rounded bottom cap y=27..29
    for y in range(16, 29):
        t = (y - 15.0) / 13.0  # 0 at rim, 1 at bottom
        # Smooth cup taper + rounded upturned crown at base
        if y <= 25:
            hw = 8.4 - 1.8 * t
        elif y == 26:
            hw = 6.2
        elif y == 27:
            hw = 5.2
        else:
            hw = 3.5

        x_left = int(round(16.0 - hw))
        x_right = int(round(16.0 + hw))

        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right or y == 28:
                put(img, x, y, silv[0])
            else:
                # Cylindrical silver shading (light from top-left -> bright reflection stripe left of center)
                nx = (x - 16.0) / max(hw, 1.0)
                if nx < -0.65:
                    col = silv[4]
                elif nx < -0.20:
                    col = silv[6]  # bright silver specular band
                elif nx < 0.20:
                    col = silv[5]
                elif nx < 0.58:
                    col = silv[3]
                else:
                    col = silv[2]
                # Slight vertical darkening toward rounded bottom edge
                if y >= 26 and col == silv[6]:
                    col = silv[5]
                if y == 27:
                    col = silv[2] if nx < 0.2 else silv[1]
                put(img, x, y, col)

    # Front half of rolled lip / collar band of thimble (y=15..18)
    for x in range(7, 26):
        nx = (x - 16.0) / 8.8
        # Front ellipse curve y_front = 15.0 + 3.0 * sqrt(1 - nx^2)
        if abs(nx) <= 1.0:
            yf = int(round(15.0 + 2.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            # Outline top/outer edge of lip if at extremes
            if abs(nx) > 0.90:
                put(img, x, yf, silv[0])
                put(img, x, yf + 1, silv[0])
            else:
                # Rolled silver collar (2px thick bright rim + 1px dark groove underneath)
                c_top = silv[6] if nx < 0.1 else (silv[5] if nx < 0.55 else silv[3])
                c_mid = silv[5] if nx < 0.0 else (silv[4] if nx < 0.5 else silv[2])
                put(img, x, yf - 1, silv[2] if abs(nx) < 0.8 else silv[0])  # inner rim edge
                put(img, x, yf, c_top)
                put(img, x, yf + 1, c_mid)
                put(img, x, yf + 2, silv[1])  # groove under rolled collar

    # 5. Broad Dimples around the Base of the upturned silver thimble (y=21..26)
    # Staggered grid of broad 2x2 / 3x2 recessed pits with dark top-left shadow inside pit & bright bottom-right rim catchlight!
    dimple_centers = [
        (11, 21), (15, 22), (19, 22), (22, 21),
        (12, 24), (16, 25), (20, 24),
        (14, 27), (18, 27),
    ]
    for dx, dy in dimple_centers:
        if dy < 27:
            # 2x2 broad dimple: concave lighting is INVERTED relative to convex body!
            # Top-left of pit is shadowed (silv[1]), bottom-right catches top-left light (silv[5] or silv[6])
            put(img, dx, dy, silv[1])
            put(img, dx + 1, dy, silv[2])
            put(img, dx, dy + 1, silv[3])
            put(img, dx + 1, dy + 1, silv[6] if dx < 18 else silv[4])
        else:
            # Lower curve compressed 2x1 broad dimple near rounded base
            put(img, dx, dy, silv[1])
            put(img, dx + 1, dy, silv[4] if dx < 16 else silv[3])

    # Re-enforce clean outer silhouette of thimble so no dimple breaks the outline
    put(img, 7, 15, silv[0])
    put(img, 25, 15, silv[0])
    for y in range(27, 29):
        for x in range(10, 23):
            if img.getpixel((x, y))[3] > 0:
                # If pixel below is shadow/transparent, outline with silv[0]
                if y == 28 or img.getpixel((x, y + 1)) in ((0, 0, 0, 0), shd[0], shd[1]):
                    put(img, x, y, silv[0])

    return img


def verify_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-boot-bookends": draw_boot_bookends(),
        "fa-magicians-linking-rings": draw_magicians_linking_rings(),
        "fa-thimble-of-wands": draw_thimble_of_wands(),
    }

    for sprite_id, img in sprites.items():
        verify_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()