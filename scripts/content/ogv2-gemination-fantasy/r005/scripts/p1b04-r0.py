import os
import sys
from PIL import Image

PALETTE_RAW = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()
}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def verify_and_save(img, path):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {path}")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"Color {(r,g,b)} at ({x},{y}) not in palette in {path}"
                )
    img.save(path, "PNG")


def draw_prison_stocks():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    DW = PAL["darkwood"]
    S = PAL["steel"]
    K = PAL["kuro"]

    # Contact shadows under sled feet & center drop shadow
    fill_rect(img, 2, 27, 13, 30, K[0])
    fill_rect(img, 3, 28, 12, 30, DW[0])
    fill_rect(img, 34, 27, 45, 30, K[0])
    fill_rect(img, 35, 28, 44, 30, DW[0])
    fill_rect(img, 12, 27, 35, 29, K[0])

    # Sled Feet (left: x=3..11, right: x=36..44, y=21..29)
    for sx in (3, 36):
        # Outline
        fill_rect(img, sx, 21, sx + 8, 29, W[0])
        # Top plane of sled foot (y=22..24)
        fill_rect(img, sx + 1, 22, sx + 7, 24, W[5])
        fill_rect(img, sx + 1, 22, sx + 6, 22, W[6])  # Top-left bright edge
        fill_rect(img, sx + 7, 22, sx + 7, 24, W[4])
        # Front face of sled foot (y=25..28)
        fill_rect(img, sx + 1, 25, sx + 7, 25, W[4])
        fill_rect(img, sx + 1, 26, sx + 7, 27, W[3])
        fill_rect(img, sx + 1, 28, sx + 7, 28, W[1])
        # Sled bevel corners
        put(img, sx, 21, (0, 0, 0, 0))
        put(img, sx + 8, 21, (0, 0, 0, 0))
        put(img, sx + 1, 21, W[0])
        put(img, sx + 7, 21, W[0])
        # Iron reinforcement brackets at front of sleds
        fill_rect(img, sx + 2, 25, sx + 6, 28, S[0])
        fill_rect(img, sx + 3, 25, sx + 5, 26, S[4])
        fill_rect(img, sx + 3, 27, sx + 5, 27, S[2])
        put(img, sx + 3, 25, S[5])

    # Lower stabilizing stretcher bar between posts (x=11..36, y=22..26)
    fill_rect(img, 11, 22, 36, 26, W[0])
    fill_rect(img, 12, 23, 35, 23, W[4])
    fill_rect(img, 12, 24, 35, 24, W[2])
    fill_rect(img, 12, 25, 35, 25, W[1])

    # Left & Right Squat Oak Uprights (left: x=5..10, right: x=37..42, y=2..25)
    for px in (5, 37):
        fill_rect(img, px, 2, px + 5, 25, W[0])
        # Top plane of post (3/4 view, y=3..5)
        fill_rect(img, px + 1, 3, px + 4, 5, W[5])
        fill_rect(img, px + 1, 3, px + 3, 4, W[6])
        put(img, px + 4, 5, W[4])
        # Front face of post (y=6..24)
        fill_rect(img, px + 1, 6, px + 4, 6, W[0])  # Top rim shadow/outline
        fill_rect(img, px + 1, 7, px + 2, 24, W[4])  # Lit left side of post
        fill_rect(img, px + 3, 7, px + 3, 24, W[3])  # Mid shade
        fill_rect(img, px + 4, 7, px + 4, 24, W[2])  # Shaded right side of post
        # Vertical wood grain & iron post cap/studs
        for gy in range(8, 23, 3):
            put(img, px + 2, gy, W[2])
            put(img, px + 1, gy + 1, W[5])

    # Broad Horizontal Jaws (x=7..40, y=5..21)
    # Upper & Lower Jaws clasped together along seam at y=15
    fill_rect(img, 7, 5, 40, 21, W[0])

    # Top plane of Upper Jaw (y=6..9, ~30% of jaw height)
    fill_rect(img, 8, 6, 39, 9, W[5])
    fill_rect(img, 8, 6, 37, 7, W[6])  # Top-left sunlight
    fill_rect(img, 8, 9, 39, 9, W[4])  # Front bevel highlight
    # Wood plank grain on top plane
    for gx in (12, 19, 27, 34):
        put(img, gx, 7, W[4])
        put(img, gx + 1, 7, W[4])
        put(img, gx + 2, 8, W[3])

    # Front edge boundary between top plane and front face (y=10)
    fill_rect(img, 8, 10, 39, 10, W[2])
    fill_rect(img, 8, 10, 25, 10, W[5])

    # Front face of Upper Jaw (y=11..14)
    fill_rect(img, 8, 11, 39, 12, W[4])
    fill_rect(img, 8, 13, 39, 14, W[3])
    # Right side deeper shading
    fill_rect(img, 34, 11, 39, 14, W[2])
    # Wood grain streaks on upper front face
    fill_rect(img, 10, 11, 14, 11, W[5])
    fill_rect(img, 20, 12, 26, 12, W[2])
    fill_rect(img, 29, 11, 33, 11, W[5])

    # Horizontal Split Seam between Upper and Lower Jaws (y=15)
    fill_rect(img, 7, 15, 40, 15, W[0])

    # Front face of Lower Jaw (y=16..20)
    fill_rect(img, 8, 16, 39, 16, W[4])  # Top lip of lower jaw catching light
    fill_rect(img, 8, 17, 39, 18, W[3])
    fill_rect(img, 8, 19, 39, 19, W[2])
    fill_rect(img, 8, 20, 39, 20, W[1])  # Bottom shadow of lower jaw
    fill_rect(img, 34, 16, 39, 19, W[2])
    # Wood grain streaks on lower front face
    fill_rect(img, 11, 16, 15, 16, W[5])
    fill_rect(img, 21, 18, 27, 18, W[2])
    fill_rect(img, 29, 17, 33, 17, W[4])

    # Carving the 3 Holes straddling y=15:
    # 1) Left Wrist Hole (center x=14, y=15, width=4, height=4 -> x=13..16, y=13..16)
    fill_rect(img, 12, 12, 17, 17, W[0])  # Dark outline ring
    fill_rect(img, 13, 13, 16, 16, DW[0])  # Deep interior shadow
    # 3/4 perspective inner thickness visible on bottom/right of hole
    fill_rect(img, 13, 13, 16, 14, DW[1])  # Upper inner depth
    put(img, 14, 16, W[3])
    put(img, 15, 16, W[4])  # Bottom inner wooden bevel catching light

    # 2) Right Wrist Hole (center x=33, y=15, width=4, height=4 -> x=31..34, y=13..16)
    fill_rect(img, 30, 12, 35, 17, W[0])
    fill_rect(img, 31, 13, 34, 16, DW[0])
    fill_rect(img, 31, 13, 34, 14, DW[1])
    put(img, 32, 16, W[3])
    put(img, 33, 16, W[4])

    # 3) Large Center Neck Hole (center x=23..24, y=15, width=8, height=7 -> x=20..27, y=12..18)
    fill_rect(img, 19, 11, 28, 19, W[0])
    # Round off corners of neck hole outline
    put(img, 19, 11, W[4])
    put(img, 28, 11, W[4])
    put(img, 19, 19, W[2])
    put(img, 28, 19, W[2])
    fill_rect(img, 20, 12, 27, 18, DW[0])  # Interior void
    # Round inner corners
    put(img, 20, 12, W[0])
    put(img, 27, 12, W[0])
    put(img, 20, 18, W[0])
    put(img, 27, 18, W[0])
    # Top plane notches dipping into the holes at y=9..10 for 3/4 depth
    fill_rect(img, 21, 9, 26, 10, W[2])
    fill_rect(img, 22, 10, 25, 10, W[1])
    # Inner bottom rim of neck hole catching top-left light
    fill_rect(img, 21, 17, 26, 17, W[2])
    fill_rect(img, 22, 18, 25, 18, W[4])
    put(img, 26, 16, W[3])
    put(img, 26, 15, W[2])

    # Iron Hinges & Clasp Hardware on Front & Top
    # Left heavy iron hinge strap on front face (x=8..11, y=7..19)
    fill_rect(img, 8, 7, 11, 19, S[0])
    fill_rect(img, 9, 6, 10, 8, S[4])  # Wrap over top edge
    put(img, 9, 6, S[6])
    fill_rect(img, 9, 9, 10, 13, S[3])  # Upper strap leaf
    put(img, 9, 10, S[5])  # Rivet
    fill_rect(img, 8, 14, 11, 15, S[4])  # Hinge knuckle Barrel at seam
    put(img, 9, 14, S[6])
    fill_rect(img, 9, 16, 10, 18, S[2])  # Lower strap leaf
    put(img, 9, 17, S[5])  # Rivet

    # Right heavy iron hasp / locking hinge on front face (x=36..39, y=7..19)
    fill_rect(img, 36, 7, 39, 19, S[0])
    fill_rect(img, 37, 6, 38, 8, S[4])
    put(img, 37, 6, S[5])
    fill_rect(img, 37, 9, 38, 13, S[3])
    put(img, 37, 10, S[5])
    fill_rect(img, 36, 14, 39, 15, S[4])  # Clasp pin barrel
    put(img, 37, 14, S[6])
    fill_rect(img, 37, 16, 38, 18, S[2])
    put(img, 37, 17, S[4])

    return img


def draw_ball_and_chain():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    S = PAL["steel"]
    K = PAL["kuro"]

    # Contact shadow across the floor beneath ball, curving chain, and open cuff
    fill_rect(img, 2, 12, 12, 14, K[0])
    fill_rect(img, 4, 14, 10, 14, K[0])
    fill_rect(img, 11, 11, 17, 14, K[0])
    fill_rect(img, 16, 10, 22, 13, K[0])
    fill_rect(img, 21, 9, 30, 13, K[0])

    # 1. Blunt Iron Ball on Left (x=1..12, y=2..13, 12x12 sphere in 3/4 view)
    cx, cy = 6.5, 7.5
    for y in range(2, 14):
        for x in range(1, 13):
            dx = x - cx
            dy = y - cy
            dist = (dx * dx + dy * dy) ** 0.5
            if dist <= 5.8:
                if dist >= 4.75:
                    put(img, x, y, S[0])  # Darkest steel outline
                else:
                    # Light source at top-left (cx - 2.0, cy - 2.2)
                    ldx = x - (cx - 2.0)
                    ldy = y - (cy - 2.2)
                    ldist = (ldx * ldx + ldy * ldy) ** 0.5
                    if ldist < 1.3:
                        put(img, x, y, S[6])  # Specular glare
                    elif ldist < 2.5:
                        put(img, x, y, S[5])  # Bright top-left plane
                    elif ldist < 3.8:
                        put(img, x, y, S[4])  # Mid-light iron
                    elif ldist < 5.2:
                        put(img, x, y, S[3])  # Core iron body
                    elif ldist < 6.4:
                        put(img, x, y, S[2])  # Lower-right shadow
                    else:
                        put(img, x, y, S[1])  # Deep underside shadow
    # Small blunt flat hammer-marks / iron pit texture
    put(img, 6, 7, S[2])
    put(img, 8, 6, S[3])
    put(img, 4, 9, S[2])

    # Heavy iron staple lug welded on right-top shoulder of ball (x=11..13, y=7..10)
    fill_rect(img, 11, 7, 13, 10, S[0])
    put(img, 11, 8, S[5])
    put(img, 12, 8, S[4])
    put(img, 11, 9, S[3])

    # 2. Three Oversized Oval Links curving across floor from (12,9) -> (17,11) -> (22,9)
    # Link 1: x=11..16, y=8..13
    fill_rect(img, 12, 8, 15, 13, S[0])
    fill_rect(img, 11, 9, 16, 12, S[0])
    # Top rim of Link 1
    put(img, 12, 9, S[5])
    put(img, 13, 9, S[6])
    put(img, 14, 9, S[5])
    put(img, 15, 9, S[4])
    # Sides & inner hole of Link 1
    put(img, 12, 10, S[4])
    put(img, 13, 10, K[0])
    put(img, 14, 10, K[0])
    put(img, 15, 10, S[3])
    # Bottom rim of Link 1
    put(img, 12, 11, S[3])
    put(img, 13, 11, S[4])
    put(img, 14, 11, S[3])
    put(img, 15, 11, S[2])
    put(img, 12, 12, S[1])
    put(img, 13, 12, S[2])
    put(img, 14, 12, S[1])

    # Link 2 (middle, lowest point of curve): x=15..20, y=9..14
    fill_rect(img, 16, 9, 19, 14, S[0])
    fill_rect(img, 15, 10, 20, 13, S[0])
    put(img, 16, 10, S[5])
    put(img, 17, 10, S[6])
    put(img, 18, 10, S[5])
    put(img, 19, 10, S[4])
    put(img, 16, 11, S[4])
    put(img, 17, 11, K[0])
    put(img, 18, 11, K[0])
    put(img, 19, 11, S[3])
    put(img, 16, 12, S[3])
    put(img, 17, 12, S[4])
    put(img, 18, 12, S[3])
    put(img, 19, 12, S[2])
    put(img, 16, 13, S[1])
    put(img, 17, 13, S[2])
    put(img, 18, 13, S[1])

    # Link 3 (curving up into cuff): x=19..24, y=7..12
    fill_rect(img, 20, 7, 23, 12, S[0])
    fill_rect(img, 19, 8, 24, 11, S[0])
    put(img, 20, 8, S[5])
    put(img, 21, 8, S[6])
    put(img, 22, 8, S[5])
    put(img, 23, 8, S[4])
    put(img, 20, 9, S[4])
    put(img, 21, 9, K[0])
    put(img, 22, 9, K[0])
    put(img, 23, 9, S[3])
    put(img, 20, 10, S[3])
    put(img, 21, 10, S[4])
    put(img, 22, 10, S[3])
    put(img, 23, 10, S[2])
    put(img, 20, 11, S[1])
    put(img, 21, 11, S[2])
    put(img, 22, 11, S[1])

    # 3. Open Ankle Cuff on Right (x=23..30, y=3..12)
    # C-shaped open shackle lying on floor with jaws opening toward upper-right
    # Back/left hinge joint of cuff (x=23..25, y=5..10)
    fill_rect(img, 23, 5, 26, 11, S[0])
    # Upper curved jaw of open cuff swinging up-right (x=24..29, y=3..6)
    fill_rect(img, 24, 3, 29, 6, S[0])
    fill_rect(img, 25, 4, 28, 4, S[5])  # Top plane of upper jaw
    put(img, 26, 4, S[6])
    fill_rect(img, 25, 5, 28, 5, S[3])  # Front thickness of upper jaw
    put(img, 29, 4, S[4])  # Open latch eyelet tip
    put(img, 29, 5, S[2])

    # Hinge pivot pin on left side of cuff
    put(img, 24, 6, S[6])
    put(img, 24, 7, S[4])
    put(img, 24, 8, S[3])
    put(img, 24, 9, S[2])

    # Lower curved jaw of open cuff resting forward-right (x=24..30, y=8..12)
    fill_rect(img, 24, 8, 30, 12, S[0])
    # Clear open gap between upper and lower jaws at x=26..30, y=6..8
    fill_rect(img, 26, 6, 30, 7, (0, 0, 0, 0))
    put(img, 25, 7, S[0])
    # Top plane of lower cuff jaw (y=9)
    fill_rect(img, 25, 9, 29, 9, S[5])
    put(img, 26, 9, S[6])
    # Front vertical face of lower cuff jaw (y=10..11)
    fill_rect(img, 25, 10, 29, 10, S[3])
    fill_rect(img, 25, 11, 29, 11, S[1])
    # Raised lock-loop on tip of lower jaw (x=29..30, y=8..10)
    put(img, 29, 8, S[0])
    put(img, 30, 8, S[0])
    put(img, 29, 9, S[6])
    put(img, 30, 9, S[0])
    put(img, 29, 10, S[4])
    put(img, 30, 10, S[0])

    return img


def draw_straw_prison_pallet():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ST = PAL["straw"]
    DW = PAL["darkwood"]
    SO = PAL["soil"]

    # Contact shadow directly on floor under pallet & ragged stalks
    fill_rect(img, 2, 12, 27, 14, DW[0])
    fill_rect(img, 3, 14, 24, 14, ST[0])

    # 1. Main Straw Pallet Body (x=2..26, y=3..13)
    # Outline in darkest straw shade ST[0]
    fill_rect(img, 2, 4, 25, 13, ST[0])

    # Raised Braid Pillow at the Head (Left side: x=2..8, y=2..13)
    fill_rect(img, 2, 2, 8, 13, ST[0])
    put(img, 2, 2, (0, 0, 0, 0))
    put(img, 8, 2, (0, 0, 0, 0))
    put(img, 2, 13, (0, 0, 0, 0))
    # Top plane of raised head braid (y=3..7)
    fill_rect(img, 3, 3, 7, 7, ST[4])
    # Diagonal plaited straw braid pattern on pillow top & front
    # Braid segments alternating bright ST[5], mid ST[4], and shadow groove ST[2]/ST[1]
    for by in range(3, 12, 3):
        # Left twist of braid
        put(img, 3, by, ST[5])
        put(img, 4, by, ST[5])
        put(img, 5, by, ST[3])
        put(img, 3, by + 1, ST[4])
        put(img, 4, by + 1, ST[4])
        put(img, 5, by + 1, ST[2])
        # Right twist of braid
        put(img, 6, by + 1, ST[5])
        put(img, 7, by + 1, ST[4])
        put(img, 6, by + 2, ST[4])
        put(img, 7, by + 2, ST[3])
        # Braid tuck shadow
        put(img, 3, by + 2, ST[2])
        put(img, 4, by + 2, ST[1])
        put(img, 5, by + 2, ST[1])
        put(img, 6, by, ST[2])
        put(img, 7, by, ST[1])
    # Front bottom edge of head braid (y=11..12)
    fill_rect(img, 3, 11, 7, 11, ST[2])
    fill_rect(img, 3, 12, 7, 12, ST[1])
    # Crease behind raised braid (x=8)
    fill_rect(img, 8, 4, 8, 12, ST[1])
    put(img, 8, 4, ST[0])
    put(img, 8, 12, ST[0])

    # Flat Ochre Straw Bed Top Plane (x=9..24, y=5..9)
    fill_rect(img, 9, 5, 24, 9, ST[3])
    # Top-left highlight band along upper edge of mattress
    fill_rect(img, 9, 5, 22, 6, ST[4])
    put(img, 10, 5, ST[5])
    put(img, 11, 5, ST[5])
    put(img, 15, 5, ST[5])
    put(img, 16, 5, ST[5])
    put(img, 20, 5, ST[5])
    # Horizontal woven stalk texture across top plane
    for y in range(6, 10):
        for x in range(9, 24):
            if (x + y * 2) % 5 == 0:
                put(img, x, y, ST[4])
            elif (x + y * 3) % 6 == 0:
                put(img, x, y, ST[2])
    # Slight hollow depression in center where prisoner sleeps (x=13..17, y=7..8)
    fill_rect(img, 13, 7, 17, 8, ST[2])
    put(img, 14, 7, ST[3])
    put(img, 16, 8, ST[1])

    # Front Face of Thin Straw Pallet (x=9..24, y=10..12, showing depth on floor)
    fill_rect(img, 9, 10, 24, 10, ST[3])
    fill_rect(img, 9, 11, 24, 11, ST[2])
    fill_rect(img, 9, 12, 24, 12, ST[1])
    # Individual straw ends visible along front thickness
    for x in range(10, 24, 2):
        put(img, x, 10, ST[4])
        put(img, x + 1, 11, ST[1])

    # 2. Two Dark Bindings strapping the pallet transversely (x=11..12 and x=19..20)
    for bx in (11, 19):
        # Slight pinch indentation in top outline where binding pulls tight
        put(img, bx, 4, (0, 0, 0, 0))
        put(img, bx, 5, DW[0])
        put(img, bx + 1, 4, DW[0])
        # Binding across top plane (y=5..9)
        fill_rect(img, bx, 5, bx + 1, 9, DW[2])
        put(img, bx, 5, DW[4])  # Top highlight on binding cord
        put(img, bx, 6, DW[3])
        put(img, bx + 1, 8, DW[1])
        put(img, bx + 1, 9, DW[1])
        # Binding curving down front face (y=10..12)
        fill_rect(img, bx, 10, bx + 1, 12, DW[1])
        put(img, bx, 10, DW[3])
        put(img, bx + 1, 12, DW[0])
        put(img, bx, 13, DW[0])
        #Straw compression shadow right next to binding
        for sy in range(6, 12):
            put(img, bx - 1, sy, ST[2] if sy < 10 else ST[1])
            put(img, bx + 2, sy, ST[1])

    # 3. Ragged Foot Spilling Stalks at Right (x=21..30, y=3..14)
    # Loose stalks fanning out from beneath the second dark binding (x=19..20)
    stalks = [
        # (y_start, x_start, x_end, shade_top, shade_body)
        (4, 21, 27, ST[4], ST[3]),
        (5, 21, 29, ST[5], ST[4]),
        (6, 21, 26, ST[3], ST[2]),
        (7, 21, 30, ST[5], ST[4]),
        (8, 21, 28, ST[4], ST[3]),
        (9, 21, 30, ST[4], ST[3]),
        (10, 21, 27, ST[3], ST[2]),
        (11, 21, 29, ST[4], ST[2]),
        (12, 21, 26, ST[2], ST[1]),
    ]
    # Clear rectangular block right edge first so stalks look jagged and splayed
    fill_rect(img, 24, 4, 31, 14, (0, 0, 0, 0))

    for sy, xs, xe, c_hi, c_mid in stalks:
        # Outline around stalk
        for x in range(xs, xe + 1):
            for dy in (-1, 0, 1):
                if img.getpixel((x, sy + dy))[3] == 0:
                    put(img, x, sy + dy, ST[0])
        put(img, min(31, xe + 1), sy, ST[0])

    # Paint crisp 1px ochre stalks inside outlines
    for sy, xs, xe, c_hi, c_mid in stalks:
        for x in range(xs, xe + 1):
            col = c_hi if (x % 2 == 0) else c_mid
            if x == xe:
                col = ST[4] if sy < 10 else ST[2]
            put(img, x, sy, col)

    # Extra diagonal stray straw wisps at top-right and bottom-right of foot
    put(img, 27, 3, ST[0])
    put(img, 28, 3, ST[0])
    put(img, 27, 4, ST[4])
    put(img, 28, 4, ST[0])

    put(img, 28, 12, ST[3])
    put(img, 29, 12, ST[4])
    put(img, 30, 12, ST[0])
    put(img, 27, 13, ST[0])
    put(img, 28, 13, ST[0])
    put(img, 29, 13, ST[0])

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-prison-stocks": draw_prison_stocks(),
        "fa-ball-and-chain": draw_ball_and_chain(),
        "fa-straw-prison-pallet": draw_straw_prison_pallet(),
    }

    for name, img in sprites.items():
        out_path = os.path.join(out_dir, f"{name}.png")
        verify_and_save(img, out_path)


if __name__ == "__main__":
    main()