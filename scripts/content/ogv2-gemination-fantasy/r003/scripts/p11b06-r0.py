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
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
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


ALLOWED_COLORS = set()
for ramp in PALETTE.values():
    for c in ramp:
        ALLOWED_COLORS.add(hex_to_rgba(c)[:3])


def draw_stonecutters_square():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    S = [hex_to_rgba(c) for c in PALETTE["steel"]]
    B = [hex_to_rgba(c) for c in PALETTE["yellow"]]
    A = [hex_to_rgba(c) for c in PALETTE["asphalt"]]

    # Broad L-shaped steel square lying flat on the ground in 3/4 top-down view:
    # - Receding left arm (foreshortened depth): x=1..6, y=2..9
    # - Horizontal front arm (foreshortened height): x=1..14, y=9..14
    # - Small dark triangular cutout at the inner elbow: (6,8), (6,9), (7,9)
    # - Thick brass fence mounted along the front arm (raised 3/4 top + front face): x=4..13, y=10..13
    # - Tick marks etched along the outer edges of both steel arms
    # - Soft contact shadow underneath/right using dark asphalt ramp shades

    grid = [
        # 0123456789ABCDEF
        "................",  # 0
        "................",  # 1
        ".SSSSSS.........",  # 2: Top edge outline of receding arm
        ".S6465Sa........",  # 3: Receding arm top plane with tick mark at x=3
        ".S5554Sa........",  # 4: Receding arm top plane
        ".S6455Sa........",  # 5: Receding arm top plane with tick mark at x=3
        ".S5554Sa........",  # 6: Receding arm top plane
        ".S6454Sa........",  # 7: Receding arm top plane with tick mark at x=3
        ".S55400SSSSSSSS.",  # 8: Elbow notch top (x=5..6) + front arm back outline (x=7..14)
        ".S544000545454S.",  # 9: Elbow triangular cutout (x=5..7) + front arm top face with ticks
        ".S45B45454544BSa",  # 10: Brass fence top border & bright top plane (y=10..11)
        ".S44B54545433BSa",  # 11: Brass fence top plane with rivet highlights
        ".S33B22322211BSa",  # 12: Brass fence front vertical face (3/4 depth)
        ".S22BBBBBBBBBB2a",  # 13: Brass fence bottom outline + steel plate front edge
        ".SSSSSSSSSSSSSSa",  # 14: Front steel arm bottom outline (1px thickness)
        "..aaaaaaaaaaaaaa",  # 15: Soft contact shadow along ground
    ]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            elif ch == "S":
                px[x, y] = S[0]
            elif ch == "0":
                px[x, y] = S[0]
            elif ch == "2":
                px[x, y] = S[2]
            elif ch == "3":
                px[x, y] = S[3]
            elif ch == "4":
                px[x, y] = S[4]
            elif ch == "5":
                px[x, y] = S[5]
            elif ch == "6":
                px[x, y] = S[6]
            elif ch == "B":
                px[x, y] = B[0]
            elif ch == "a":
                px[x, y] = A[0] if (x < 14 and y == 15) else A[1]

    # Refine brass fence interior pixels explicitly with brass ramp (B)
    # Row 10: top edge/back bevel of brass fence
    for x in range(5, 13):
        px[x, 10] = B[4] if x % 2 == 1 else B[3]
    # Row 11: top flat surface of brass fence with bright specular highlights
    for x in range(5, 13):
        px[x, 11] = B[5] if x in (6, 11) else B[4]
    # Row 12: front vertical face of the thick brass fence (darker for 3/4 depth)
    for x in range(5, 13):
        px[x, 12] = B[2] if x < 10 else B[1]

    # Refine triangular cutout at the inner elbow so it reads as an unmistakable right-triangle notch
    px[6, 7] = S[0]  # Triangle apex at inner elbow
    px[5, 8] = S[1]  # Inner bevel of triangle
    px[6, 8] = A[0]  # Deep dark cutout hole showing ground shadow
    px[5, 9] = S[1]  # Inner bevel of triangle base
    px[6, 9] = A[0]  # Deep dark cutout hole
    px[7, 9] = S[0]  # Triangle right base corner

    return img


def verify_image(img, sprite_id):
    w, h = img.size
    if (w, h) != (16, 16):
        raise ValueError(f"{sprite_id}: expected 16x16, got {w}x{h}")
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: invalid alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_COLORS:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-stonecutters-square": draw_stonecutters_square(),
    }

    for sprite_id, img in sprites.items():
        verify_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()