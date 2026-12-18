import os
import sys
from PIL import Image

PALETTE = {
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


ALLOWED_RGB = {
    hex_to_rgba(c)[:3] for shades in PALETTE.values() for c in shades
}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def make_sailmakers_palm():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    # Contact shadows (ink, opaque)
    SH = c("ink", 0)
    # leather & thumb loop shadow
    for x in range(2, 11):
        px[x, 14] = SH
    px[11, 13] = SH

    # Chestnut leather strap & thumb loop (cha ramp)
    L0 = c("cha", 0)  # darkest outline
    L1 = c("cha", 1)  # deep shadow / inside loop depth
    L2 = c("cha", 2)  # front face / underside shade
    L3 = c("cha", 3)  # mid dark leather
    L4 = c("cha", 4)  # main leather body
    L5 = c("cha", 5)  # upper plane highlight
    L6 = c("cha", 6)  # top-left bright rim & stitching

    # Main leather hand strap (rows 2..10, cols 1..11)
    # Row 2: top outline of wide palm guard
    for x in range(3, 10):
        px[x, 2] = L0

    # Row 3: top-left bevel highlight & upper surface
    px[2, 3] = L0
    px[3, 3] = L6
    px[4, 3] = L5
    px[5, 3] = L5
    px[6, 3] = L5
    px[7, 3] = L4
    px[8, 3] = L4
    px[9, 3] = L3
    px[10, 3] = L0

    # Row 4: broad palm pad area
    px[1, 4] = L0
    px[2, 4] = L6
    px[3, 4] = L5
    px[4, 4] = L5
    px[9, 4] = L4
    px[10, 4] = L3
    px[11, 4] = L0

    # Row 5
    px[1, 5] = L0
    px[2, 5] = L5
    px[3, 5] = L4
    px[10, 5] = L3
    px[11, 5] = L0

    # Row 6
    px[1, 6] = L0
    px[2, 6] = L5
    px[3, 6] = L4
    px[10, 6] = L2
    px[11, 6] = L0

    # Row 7
    px[1, 7] = L0
    px[2, 7] = L4
    px[3, 7] = L3
    px[10, 7] = L2
    px[11, 7] = L0

    # Row 8: lower palm guard meeting thumb loop
    px[1, 8] = L0
    px[2, 8] = L3
    px[3, 8] = L4
    px[4, 8] = L3
    px[9, 8] = L2
    px[10, 8] = L1
    px[11, 8] = L0

    # Row 9: 3/4 front face thickness of main strap + left/right walls of thumb loop
    px[2, 9] = L0
    px[3, 9] = L5  # left side of thumb loop curling forward
    px[4, 9] = L3
    px[5, 9] = L0  # top inner rim of thumb hole
    px[6, 9] = L0
    px[7, 9] = L0
    px[8, 9] = L3  # right side of thumb loop
    px[9, 9] = L2
    px[10, 9] = L0

    # Row 10: Clear open thumb loop (cols 5,6,7 are transparent hole / inner wall)
    px[2, 10] = L0
    px[3, 10] = L5
    px[4, 10] = L0  # inner left outline of thumb hole
    # (5, 10), (6, 10), (7, 10) left transparent for unmistakable open loop!
    px[8, 10] = L0  # inner right outline of thumb hole
    px[9, 10] = L3
    px[10, 10] = L0

    # Row 11: open thumb loop continues
    px[2, 11] = L0
    px[3, 11] = L4
    px[4, 11] = L0
    # (5, 11), (6, 11), (7, 11) transparent hole
    px[8, 11] = L0
    px[9, 11] = L2
    px[10, 11] = L0

    # Row 12: bottom arch of thumb loop closing over near edge (top plane of lower band)
    px[2, 12] = L0
    px[3, 12] = L4
    px[4, 12] = L5
    px[5, 12] = L5
    px[6, 12] = L4
    px[7, 12] = L4
    px[8, 12] = L3
    px[9, 12] = L2
    px[10, 12] = L0

    # Row 13: front 3/4 vertical face of the thumb loop band & bottom outline
    px[3, 13] = L0
    px[4, 13] = L2
    px[5, 13] = L2
    px[6, 13] = L1
    px[7, 13] = L1
    px[8, 13] = L1
    px[9, 13] = L0

    # Round dark iron pushing pad ("thimble" disc) mounted on the palm (cols 4..9, rows 4..8)
    # Uses steel / kuro ramp for dark dimpled iron disc with specular top-left rim
    I0 = c("steel", 0)  # dark iron outline & dimple pits
    I1 = c("steel", 1)  # dark iron base
    I2 = c("steel", 2)  # mid iron body
    I3 = c("steel", 3)  # lit iron
    I4 = c("steel", 5)  # metallic highlight

    # Row 4: top edge of round iron disc
    px[5, 4] = I0
    px[6, 4] = I0
    px[7, 4] = I0
    px[8, 4] = I0

    # Row 5: upper disc with bright top-left highlight & textured dimple
    px[4, 5] = I0
    px[5, 5] = I4
    px[6, 5] = I3
    px[7, 5] = I1  # dimple pit
    px[8, 5] = I2
    px[9, 5] = I0

    # Row 6: center of iron pushing pad (waffle dimple pattern)
    px[4, 6] = I0
    px[5, 6] = I3
    px[6, 6] = I0  # center deep dimple for needle butt
    px[7, 6] = I2
    px[8, 6] = I1
    px[9, 6] = I0

    # Row 7: lower disc with 3/4 shading
    px[4, 7] = I0
    px[5, 7] = I2
    px[6, 7] = I1
    px[7, 7] = I0  # dimple pit
    px[8, 7] = I1
    px[9, 7] = I0

    # Row 8: bottom outline of iron disc
    px[5, 8] = I0
    px[6, 8] = I0
    px[7, 8] = I0
    px[8, 8] = I0

    # Heavy sailmaker's needle lying beside the palm on the right (cols 12..15, rows 2..13)
    S0 = c("steel", 0)  # steel outline
    S2 = c("steel", 2)  # dark steel
    S4 = c("steel", 4)  # mid steel shaft
    S5 = c("steel", 5)  # bright steel
    S6 = c("steel", 6)  # specular needle gleam

    # Needle eye at top (rows 2..4, cols 13..14)
    px[13, 2] = S0
    px[14, 2] = S0
    px[12, 3] = S0
    px[13, 3] = S6  # bright eye rim
    px[14, 3] = S0  # eye opening dark
    px[15, 3] = S0
    px[12, 4] = S0
    px[13, 4] = S5
    px[14, 4] = S4
    px[15, 4] = S0

    # Triangular sail needle shaft tapering down (rows 5..12)
    for y in range(5, 11):
        px[12, y] = S0
        px[13, y] = S6 if y < 8 else S5
        px[14, y] = S2 if y > 6 else S4
        px[15, y] = S0

    # Tapered needle point (rows 11..13)
    px[12, 11] = S0
    px[13, 11] = S5
    px[14, 11] = S0

    px[12, 12] = S0
    px[13, 12] = S6
    px[14, 12] = S0

    px[13, 13] = S0  # sharp tip + shadow

    return img


def verify_and_save(img, out_path):
    if img.size != (16, 16):
        raise ValueError(f"Expected 16x16, got {img.size}")
    px = img.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color {(r,g,b)} at ({x},{y}) not in locked palette"
                )
    img.save(out_path, "PNG")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    img = make_sailmakers_palm()
    verify_and_save(img, os.path.join(out_dir, "fa-sailmakers-palm.png"))


if __name__ == "__main__":
    main()