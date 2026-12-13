import os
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {(r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols}


def set_px(px, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < 48 and 0 <= y < 32:
        px[x, y] = color


def hspan(px, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        set_px(px, x, y, color)


def vspan(px, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        set_px(px, x, y, color)


def fill_rect(px, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            set_px(px, x, y, color)


def draw_stitch_pony() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    fw = RAMPS["floorwood"]   # 0:#3c1e24, 1:#5c3020, 2:#804818, 3:#a4662c, 4:#c48a48, 5:#dcb070
    gr = RAMPS["green"]       # 0:#0e2a2c, 1:#164838, 2:#247048, 3:#3c9858, 4:#68bc74, 5:#a0dca0
    st = RAMPS["steel"]       # 0:#1c1c2c, 1:#30303f, 2:#484a58, 3:#646874, 4:#848a92, 5:#a8aeb0, 6:#cdd2d0
    cr = RAMPS["cream"]       # 5:#f2e8c4
    pv = RAMPS["pavement"]    # 0:#2a2640, 1:#403a56
    asph = RAMPS["asphalt"]   # 0:#1c1a2c

    # 1. Soft opaque contact shadow under the bench and legs
    draw.rectangle([7, 28, 41, 29], fill=pv[0])
    hspan(px, 11, 37, 29, pv[1])
    # Deeper shadow pads under left and right leg pairs
    fill_rect(px, 5, 29, 11, 30, pv[0])
    set_px(px, 4, 29, pv[1])
    set_px(px, 4, 30, pv[1])
    set_px(px, 11, 30, pv[1])
    hspan(px, 5, 9, 29, asph[0])

    fill_rect(px, 37, 29, 43, 30, pv[0])
    set_px(px, 44, 29, pv[1])
    set_px(px, 44, 30, pv[1])
    set_px(px, 37, 30, pv[1])
    hspan(px, 39, 43, 29, asph[0])

    # 2. Recessed back legs (3/4 depth cues behind the side apron)
    fill_rect(px, 9, 27, 11, 28, fw[0])
    set_px(px, 10, 27, fw[1])

    fill_rect(px, 37, 27, 39, 28, fw[0])
    set_px(px, 38, 27, fw[1])

    # 3. Front corner leg posts (left x=5..8, right x=40..43, y=20..29)
    # Left front leg post
    fill_rect(px, 5, 20, 8, 29, fw[0])
    vspan(px, 6, 21, 28, fw[4])
    vspan(px, 7, 21, 28, fw[3])
    set_px(px, 6, 20, fw[2])
    set_px(px, 7, 20, fw[2])
    set_px(px, 7, 28, fw[2])
    vspan(px, 8, 20, 26, fw[1])  # mortise join seam against apron

    # Right front leg post (shaded darker per top-left lighting)
    fill_rect(px, 40, 20, 43, 29, fw[0])
    vspan(px, 41, 21, 28, fw[3])
    vspan(px, 42, 21, 28, fw[2])
    set_px(px, 41, 20, fw[1])
    set_px(px, 42, 20, fw[1])
    set_px(px, 42, 28, fw[1])
    vspan(px, 40, 20, 26, fw[1])  # mortise join seam against apron

    # 4. Side apron front face (x=9..39, y=20..27)
    hspan(px, 9, 39, 20, fw[1])   # deep under-lip shadow below overhanging seat
    fill_rect(px, 9, 21, 34, 26, fw[3])
    fill_rect(px, 35, 21, 39, 26, fw[2])
    hspan(px, 9, 39, 27, fw[0])   # crisp bottom apron outline

    # Subtle wood grain texture on open left/right edges of apron
    hspan(px, 10, 14, 22, fw[4])
    hspan(px, 11, 15, 25, fw[2])
    hspan(px, 36, 38, 24, fw[1])

    # 5. Carved Winged Sycamore Seed (samara bas-relief on side apron, x=16..35, y=21..26)
    # Dark recessed relief channel around the seed pod and flared wing
    carved_groove = [
        (18, 22), (19, 22), (20, 22), (21, 22),
        (17, 23), (17, 24), (16, 25),
        (18, 26), (19, 26), (20, 26), (21, 26),
        (22, 21), (23, 21), (24, 21),
        (33, 21), (34, 21), (35, 22), (35, 23), (34, 24),
        (22, 25), (23, 25), (24, 26), (25, 26), (26, 26),
        (27, 26), (28, 26), (29, 26), (30, 26),
        (31, 25), (32, 25), (33, 24),
    ]
    for gx, gy in carved_groove:
        set_px(px, gx, gy, fw[1])

    # Tiny woody stem
    set_px(px, 17, 25, fw[4])

    # Plump round seed pod (nut) on left of samara (x=18..20, y=23..25)
    set_px(px, 18, 23, fw[5])
    set_px(px, 19, 23, fw[5])
    set_px(px, 20, 23, fw[4])
    set_px(px, 18, 24, fw[5])
    set_px(px, 19, 24, fw[4])
    set_px(px, 20, 24, fw[2])  # seed dimple
    set_px(px, 18, 25, fw[3])
    set_px(px, 19, 25, fw[4])
    set_px(px, 20, 25, fw[3])

    # Narrow waist connecting seed pod to flared wing (x=21..22)
    set_px(px, 21, 23, fw[5])
    set_px(px, 21, 24, fw[4])
    set_px(px, 21, 25, fw[2])
    set_px(px, 22, 22, fw[5])
    set_px(px, 22, 23, fw[4])
    set_px(px, 22, 24, fw[3])

    # Flared wing blade interior (x=23..34, y=21..25)
    set_px(px, 23, 22, fw[5])
    set_px(px, 23, 23, fw[4])
    set_px(px, 23, 24, fw[3])

    set_px(px, 24, 22, fw[5])
    set_px(px, 24, 23, fw[4])
    set_px(px, 24, 24, fw[4])
    set_px(px, 24, 25, fw[3])

    for wx in range(25, 31):
        set_px(px, wx, 21, fw[5])  # sunlit thickened leading dorsal rib
        set_px(px, wx, 22, fw[4])
        set_px(px, wx, 23, fw[4])
        set_px(px, wx, 24, fw[4])
        set_px(px, wx, 25, fw[3])

    set_px(px, 31, 21, fw[5])
    set_px(px, 31, 22, fw[4])
    set_px(px, 31, 23, fw[4])
    set_px(px, 31, 24, fw[3])

    set_px(px, 32, 21, fw[4])
    set_px(px, 32, 22, fw[4])
    set_px(px, 32, 23, fw[4])
    set_px(px, 32, 24, fw[3])

    set_px(px, 33, 22, fw[5])
    set_px(px, 33, 23, fw[4])
    set_px(px, 34, 22, fw[4])
    set_px(px, 34, 23, fw[3])

    # Delicate diagonal branching veins inside the sycamore wing
    for vx, vy, vc in [
        (25, 23, fw[3]), (26, 24, fw[2]),
        (28, 22, fw[3]), (29, 23, fw[2]), (30, 24, fw[2]),
        (31, 22, fw[3]), (32, 23, fw[2]),
    ]:
        set_px(px, vx, vy, vc)

    # 6. Long low honey-wood bench seat plank (3/4 top plane y=13..18 + front lip y=19..20)
    hspan(px, 4, 44, 13, fw[0])      # back top edge outline
    vspan(px, 3, 14, 19, fw[0])      # left overhanging plank end outline
    set_px(px, 4, 20, fw[0])         # bottom of left 1px overhang
    vspan(px, 45, 14, 19, fw[0])     # right overhanging plank end outline
    set_px(px, 44, 20, fw[0])        # bottom of right 1px overhang

    # Seat top plane (y=14..18)
    fill_rect(px, 4, 14, 44, 18, fw[4])
    hspan(px, 4, 28, 14, fw[5])      # top-left lit back bevel
    vspan(px, 4, 14, 18, fw[5])      # sunlit left overhang bevel
    vspan(px, 44, 14, 18, fw[3])     # shaded right overhang end
    hspan(px, 41, 43, 17, fw[3])

    # Subtle hand-planed two-plank longitudinal join seam & grain on seat top
    hspan(px, 20, 43, 16, fw[3])
    set_px(px, 26, 16, fw[4])
    set_px(px, 27, 16, fw[4])
    set_px(px, 36, 16, fw[4])
    hspan(px, 22, 28, 15, fw[5])
    hspan(px, 30, 34, 17, fw[3])

    # Carpenter's wooden mortise dowel pegs on right end of seat
    set_px(px, 40, 15, fw[5])
    set_px(px, 41, 15, fw[2])
    set_px(px, 40, 17, fw[5])
    set_px(px, 41, 17, fw[2])

    # Crisp sunlit front chamfered lip separating top plane from front vertical edge
    hspan(px, 4, 36, 18, fw[5])
    hspan(px, 37, 43, 18, fw[4])

    # Front vertical edge thickness of the seat plank (y=19)
    hspan(px, 4, 33, 19, fw[3])
    hspan(px, 34, 44, 19, fw[2])

    # 7. Clamp Jaw Base & Two Stout Upright Wooden Clamp Jaws (x=7..19, y=7..17)
    # Contact shadow of clamp base onto bench seat top
    set_px(px, 20, 16, fw[2])
    set_px(px, 20, 17, fw[2])

    # Clamp mounting collar anchored on the seat top (x=7..19, y=16..17)
    hspan(px, 7, 19, 17, fw[0])
    set_px(px, 7, 16, fw[0])
    set_px(px, 8, 16, fw[4])
    set_px(px, 9, 16, fw[4])
    set_px(px, 10, 16, fw[3])
    set_px(px, 11, 16, fw[2])
    hspan(px, 12, 14, 16, fw[1])     # recessed slot base between jaws
    set_px(px, 15, 16, fw[3])
    set_px(px, 16, 16, fw[3])
    set_px(px, 17, 16, fw[2])
    set_px(px, 18, 16, fw[2])
    set_px(px, 19, 16, fw[0])

    # Shaded seat visible through open lower gap between the two jaws (x=12..14, y=13..15)
    hspan(px, 12, 14, 13, fw[0])
    fill_rect(px, 12, 14, 14, 15, fw[2])

    # Left Clamp Jaw (x=7..11, y=7..15)
    vspan(px, 7, 9, 15, fw[0])       # outer left jaw outline
    vspan(px, 11, 8, 15, fw[0])      # inner left jaw outline
    vspan(px, 8, 9, 15, fw[4])
    set_px(px, 8, 9, fw[5])
    vspan(px, 9, 9, 13, fw[4])
    vspan(px, 9, 14, 15, fw[3])
    vspan(px, 10, 9, 12, fw[3])
    vspan(px, 10, 13, 15, fw[2])
    # Left Jaw flat 3/4 top bevel (y=7..8)
    set_px(px, 8, 8, fw[0])
    set_px(px, 9, 8, fw[5])
    set_px(px, 10, 8, fw[5])
    set_px(px, 9, 7, fw[0])
    set_px(px, 10, 7, fw[0])

    # Right Clamp Jaw (x=15..19, y=7..15)
    vspan(px, 15, 8, 15, fw[0])      # inner right jaw outline
    vspan(px, 19, 9, 15, fw[0])      # outer right jaw outline
    vspan(px, 16, 9, 12, fw[4])
    vspan(px, 16, 13, 15, fw[3])
    vspan(px, 17, 9, 15, fw[3])
    vspan(px, 18, 9, 15, fw[2])
    # Right Jaw flat 3/4 top bevel (y=7..8)
    set_px(px, 16, 8, fw[4])
    set_px(px, 17, 8, fw[4])
    set_px(px, 18, 8, fw[0])
    set_px(px, 16, 7, fw[0])
    set_px(px, 17, 7, fw[0])

    # 8. Horizontal Steel Clamping Screw & Left T-Wingnut Handle (y=9..14)
    # Threaded steel shaft crossing open jaw gap (x=12..14, y=11..12)
    set_px(px, 12, 11, st[6])
    set_px(px, 13, 11, st[5])
    set_px(px, 14, 11, st[4])
    hspan(px, 12, 14, 12, st[0])

    # Right protruding hex nut cap (x=20..21, y=10..13)
    set_px(px, 20, 10, st[0])
    set_px(px, 20, 11, st[5])
    set_px(px, 20, 12, st[2])
    set_px(px, 20, 13, st[0])
    set_px(px, 21, 11, st[0])
    set_px(px, 21, 12, st[0])

    # Left protruding screw neck & vertical T-wingnut tightening lever (x=3..6, y=9..14)
    set_px(px, 6, 10, st[0])
    set_px(px, 6, 11, st[5])
    set_px(px, 6, 12, st[2])
    set_px(px, 6, 13, st[0])

    set_px(px, 4, 9, st[0])
    set_px(px, 5, 9, st[0])
    vspan(px, 3, 10, 13, st[0])
    set_px(px, 4, 10, st[6])
    set_px(px, 5, 10, st[4])
    set_px(px, 4, 11, st[6])
    set_px(px, 5, 11, st[5])
    set_px(px, 4, 12, st[4])
    set_px(px, 5, 12, st[2])
    set_px(px, 4, 13, st[2])
    set_px(px, 5, 13, st[0])
    set_px(px, 4, 14, st[0])

    # 9. Folded Strip of Green Leather Pinched in the Clamp Jaw (x=9..17, y=1..10)
    # Pinched lower seam squeezed tightly between Left Jaw and Right Jaw (x=12..14, y=7..10)
    hspan(px, 12, 14, 10, gr[0])
    for py in (8, 9):
        set_px(px, 12, py, gr[3])
        set_px(px, 13, py, gr[1])  # inner fold seam between the two pressed layers
        set_px(px, 14, py, gr[2])

    set_px(px, 11, 7, gr[0])
    set_px(px, 12, 7, gr[3])
    set_px(px, 13, 7, gr[1])
    set_px(px, 14, 7, gr[2])
    set_px(px, 15, 7, gr[0])

    # Rectangular folded green leather strip rising above the jaws (x=9..17, y=1..6)
    # Row 1: top outline
    hspan(px, 10, 15, 1, gr[0])

    # Row 2: sunlit top folded ridge
    set_px(px, 9, 2, gr[0])
    hspan(px, 10, 14, 2, gr[4])
    set_px(px, 15, 2, gr[3])
    set_px(px, 16, 2, gr[0])

    # Row 3: stitched upper margin with 3 pale cream saddle-stitches
    set_px(px, 9, 3, gr[0])
    set_px(px, 10, 3, gr[3])
    set_px(px, 11, 3, cr[5])
    set_px(px, 12, 3, gr[3])
    set_px(px, 13, 3, cr[5])
    set_px(px, 14, 3, gr[3])
    set_px(px, 15, 3, cr[5])
    set_px(px, 16, 3, gr[4])
    set_px(px, 17, 3, gr[0])

    # Row 4: emerald leather body + visible 3/4 fold opening at x=15
    set_px(px, 9, 4, gr[0])
    hspan(px, 10, 13, 4, gr[3])
    set_px(px, 14, 4, gr[2])
    set_px(px, 15, 4, gr[1])
    set_px(px, 16, 4, gr[2])
    set_px(px, 17, 4, gr[0])

    # Row 5: lower folded leather flap
    set_px(px, 9, 5, gr[0])
    set_px(px, 10, 5, gr[2])
    set_px(px, 11, 5, gr[3])
    set_px(px, 12, 5, gr[3])
    set_px(px, 13, 5, gr[2])
    set_px(px, 14, 5, gr[2])
    set_px(px, 15, 5, gr[1])
    set_px(px, 16, 5, gr[2])
    set_px(px, 17, 5, gr[0])

    # Row 6: clean transition funneling the folded leather into the jaw pinch
    set_px(px, 10, 6, gr[0])
    set_px(px, 11, 6, gr[2])
    set_px(px, 12, 6, gr[3])
    set_px(px, 13, 6, gr[1])
    set_px(px, 14, 6, gr[2])
    set_px(px, 15, 6, gr[2])
    set_px(px, 16, 6, gr[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color ({r}, {g}, {b}) at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-elven-sycamore-wing-stitch-pony"
    img = draw_stitch_pony()
    validate_sprite(img, (48, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()