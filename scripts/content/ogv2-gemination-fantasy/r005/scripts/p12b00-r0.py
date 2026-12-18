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


R = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def set_px(px, x, y, col):
    if 0 <= x < 48 and 0 <= y < 32:
        px[x, y] = col


def fill_rect(px, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(px, x, y, col)


def draw_sled_foot(px, x0, x1):
    w = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    asph = R["asphalt"]

    # Ground contact shadow underneath the sled foot (leaves gap in center between feet)
    fill_rect(px, x0 - 1, 29, x1 + 1, 30, asph[0])
    fill_rect(px, x0, 30, x1, 30, asph[1])
    set_px(px, x0 - 1, 29, (0, 0, 0, 0))
    set_px(px, x1 + 1, 29, (0, 0, 0, 0))

    # Sled runner base (y=24..29)
    fill_rect(px, x0, 24, x1, 29, w[0])
    set_px(px, x0, 24, (0, 0, 0, 0))
    set_px(px, x1, 24, (0, 0, 0, 0))

    # Top plane of sled runner (y=25..26)
    fill_rect(px, x0 + 1, 25, x1 - 1, 25, w[5])
    fill_rect(px, x0 + 1, 26, x1 - 1, 26, w[4])
    set_px(px, x0 + 2, 25, w[6])
    set_px(px, x1 - 2, 26, w[3])

    # Front face of sled runner (y=27..28)
    fill_rect(px, x0 + 1, 27, x1 - 1, 27, w[3])
    fill_rect(px, x0 + 1, 28, x1 - 1, 28, w[2])
    set_px(px, x0 + 1, 27, w[4])
    set_px(px, x1 - 1, 28, w[1])

    # Heavy iron floor brackets on sled
    fill_rect(px, x0 + 1, 26, x0 + 2, 28, st[1])
    set_px(px, x0 + 1, 26, st[4])
    fill_rect(px, x1 - 2, 26, x1 - 1, 28, st[1])
    set_px(px, x1 - 2, 26, st[3])


def draw_upright_post(px, x0, x1, is_left):
    w = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]

    # Squat oak upright column (y=2..26)
    fill_rect(px, x0, 2, x1, 26, w[0])

    # Top face of post (3/4 view top plane: y=3..5, 3 rows)
    fill_rect(px, x0 + 1, 3, x1 - 1, 3, w[6])
    fill_rect(px, x0 + 1, 4, x1 - 1, 4, w[5])
    fill_rect(px, x0 + 1, 5, x1 - 1, 5, w[4])
    set_px(px, x1 - 1, 3, w[5])
    set_px(px, x1 - 1, 4, w[4])
    set_px(px, x1 - 1, 5, w[3])
    # Side bevel ridge separating top plane and front face
    fill_rect(px, x0 + 1, 6, x1 - 1, 6, w[2])

    # Front face of upright post (y=7..25)
    for y in range(7, 26):
        set_px(px, x0 + 1, y, w[5] if y < 16 else w[4])
        set_px(px, x0 + 2, y, w[4] if y < 18 else w[3])
        set_px(px, x0 + 3, y, w[3] if y < 20 else w[2])
        set_px(px, x0 + 4, y, w[3] if (y % 5 != 0) else w[2])
        set_px(px, x0 + 5, y, w[2])
        set_px(px, x0 + 6, y, w[1])

    # Vertical wood grain cracks on post
    for y in range(8, 23, 4):
        set_px(px, x0 + 3, y, w[2])
        set_px(px, x0 + 3, y + 1, w[2])

    # Guide slot channel cut into inner edge for the jaws (y=6..18)
    slot_x = x1 - 1 if is_left else x0 + 1
    for y in range(6, 19):
        set_px(px, slot_x, y, dw[1])

    # Top iron locking pin / wing-bolt securing the top jaw
    bx = x0 + 3
    fill_rect(px, bx, 4, bx + 1, 5, st[0])
    set_px(px, bx, 4, st[5])
    set_px(px, bx + 1, 4, st[3])

    # Base mortise joint collar (y=24..25)
    fill_rect(px, x0 + 1, 24, x1 - 1, 24, st[2])
    fill_rect(px, x0 + 1, 25, x1 - 1, 25, st[0])
    set_px(px, x0 + 2, 24, st[5])
    set_px(px, x0 + 5, 24, st[4])


def build_prison_stocks():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()

    w = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    asph = R["asphalt"]

    # 1. Two separate low sled feet on left and right (leaving central gap x=13..34 completely open!)
    draw_sled_foot(px, 2, 13)
    draw_sled_foot(px, 34, 45)

    # Subtle ambient shadow dots right under the posts only, keeping center y=20..31 100% transparent
    set_px(px, 14, 28, asph[0])
    set_px(px, 33, 28, asph[0])

    # 2. Two squat oak uprights on the sled feet
    draw_upright_post(px, 4, 11, is_left=True)
    draw_upright_post(px, 36, 43, is_left=False)

    # 3. Two thin horizontal jaw planks spanning between the posts (x=10..37)
    # Below y=19 is completely empty transparent air between the two posts (y=20..31, x=14..33)
    # Above y=6 is empty transparent air between the tops of the posts (y=0..5, x=12..35)

    # Hole X centers: Left wrist x=15 (w=4: 14..17), Center neck x=23.5 (w=6: 21..26), Right wrist x=32 (w=4: 30..33)
    wrist_l = set(range(14, 18))
    neck_c = set(range(21, 27))
    wrist_r = set(range(30, 34))
    all_holes = wrist_l | neck_c | wrist_r

    # --- LOWER JAW PLANK (y=13..19) ---
    # Top face of lower plank (visible at seam and inside holes): y=13..14 (2 rows)
    # Front face of lower plank: y=15..18, bottom outline: y=19
    for x in range(10, 38):
        # Bottom outline of lower plank
        set_px(px, x, 19, w[0])

        if x in neck_c:
            # Large neck cutout dip in lower plank: semi-circle goes down to y=16
            if x in (21, 26):
                # Inner curving walls of neck hole
                set_px(px, x, 13, w[0])
                set_px(px, x, 14, w[4])
                set_px(px, x, 15, w[3])
                set_px(px, x, 16, w[2])
                set_px(px, x, 17, w[3])
                set_px(px, x, 18, w[2])
            else:
                # Deepest center of neck hole (y=13..14 are open hole! y=15..16 are curved inner wood top plane)
                set_px(px, x, 15, w[0])
                set_px(px, x, 16, w[4] if x < 24 else w[3])
                set_px(px, x, 17, w[3])
                set_px(px, x, 18, w[2])
        elif x in wrist_l or x in wrist_r:
            # Smaller wrist cutout dips in lower plank
            is_edge = x in (14, 17, 30, 33)
            if is_edge:
                set_px(px, x, 13, w[0])
                set_px(px, x, 14, w[4])
                set_px(px, x, 15, w[3])
                set_px(px, x, 16, w[3])
                set_px(px, x, 17, w[2])
                set_px(px, x, 18, w[2])
            else:
                # Center of wrist hole (y=13 is open hole! y=14..15 is curved inner wood saddle)
                set_px(px, x, 14, w[0])
                set_px(px, x, 15, w[4])
                set_px(px, x, 16, w[3])
                set_px(px, x, 17, w[3])
                set_px(px, x, 18, w[2])
        else:
            # Solid sections of lower jaw plank meeting the upper jaw at seam y=13
            set_px(px, x, 13, w[0])  # Dark seam gap between upper and lower jaws
            set_px(px, x, 14, w[4])  # Slight top-edge highlight of lower jaw
            set_px(px, x, 15, w[4] if x < 24 else w[3])
            set_px(px, x, 16, w[3])
            set_px(px, x, 17, w[3] if (x + 1) % 5 != 0 else w[2])
            set_px(px, x, 18, w[2] if x < 30 else w[1])

    # --- UPPER JAW PLANK (y=6..12) ---
    # Top outline: y=6
    # 3/4 Top plane: y=7..9 (3 rows of bright oak top surface!)
    # Front face: y=10..12
    for x in range(10, 38):
        # Continuous top outline & 3-row top face of upper jaw beam
        set_px(px, x, 6, w[0])
        set_px(px, x, 7, w[6] if 12 <= x <= 32 else w[5])
        set_px(px, x, 8, w[5])
        set_px(px, x, 9, w[4])

        # Wood grain texture along top face
        if x in (13, 19, 20, 28, 29, 34):
            set_px(px, x, 7, w[5])
            set_px(px, x, 8, w[4])

        if x in neck_c:
            # Upper arch of the large central neck hole
            if x in (21, 26):
                set_px(px, x, 10, w[3])
                set_px(px, x, 11, w[1])
                set_px(px, x, 12, w[0])
            else:
                set_px(px, x, 10, w[2])
                set_px(px, x, 11, w[0])
                # y=12 is open transparent hole!
        elif x in wrist_l or x in wrist_r:
            # Upper arch of the two smaller wrist holes
            is_edge = x in (14, 17, 30, 33)
            if is_edge:
                set_px(px, x, 10, w[3])
                set_px(px, x, 11, w[2])
                set_px(px, x, 12, w[0])
            else:
                set_px(px, x, 10, w[3])
                set_px(px, x, 11, w[0])
                # y=12 is open transparent hole!
        else:
            # Solid front face of upper jaw plank
            set_px(px, x, 10, w[4] if x < 28 else w[3])
            set_px(px, x, 11, w[3])
            set_px(px, x, 12, w[2])

    # Shadow cast by the planks onto the inner upright posts
    for y in range(7, 20):
        set_px(px, 10, y, w[0])
        set_px(px, 37, y, w[0])
    for y in range(13, 19):
        set_px(px, 11, y, w[2])
        set_px(px, 36, y, w[1])

    # 4. Iron hinge & clasp hardware on the front of the jaws
    # Left outer iron hinge strapping the upper and lower jaws at x=11..12, y=8..17
    fill_rect(px, 11, 8, 12, 17, st[0])
    set_px(px, 11, 8, st[5])
    set_px(px, 12, 8, st[4])
    set_px(px, 11, 9, st[4])
    set_px(px, 11, 10, st[3])
    set_px(px, 12, 10, st[2])
    set_px(px, 11, 11, st[4])  # rivet
    # Hinge knuckle on the seam (y=12..13)
    fill_rect(px, 11, 12, 12, 13, st[1])
    set_px(px, 11, 12, st[5])
    set_px(px, 12, 13, st[3])
    # Lower strap of left hinge
    set_px(px, 11, 14, st[3])
    set_px(px, 12, 14, st[2])
    set_px(px, 11, 15, st[4])  # rivet
    set_px(px, 12, 15, st[1])
    set_px(px, 11, 16, st[2])

    # Right outer iron locking hasp/hinge at x=35..36, y=8..18
    fill_rect(px, 35, 8, 36, 18, st[0])
    set_px(px, 35, 8, st[4])
    set_px(px, 36, 8, st[3])
    set_px(px, 35, 9, st[3])
    set_px(px, 35, 10, st[2])
    set_px(px, 35, 11, st[4])  # rivet
    # Hasp knuckle and staple loop over seam
    fill_rect(px, 35, 12, 36, 14, st[1])
    set_px(px, 35, 12, st[4])
    set_px(px, 35, 15, st[5])  # padlock pin / staple highlight
    set_px(px, 36, 15, st[2])
    set_px(px, 35, 16, st[3])
    set_px(px, 36, 16, st[1])
    set_px(px, 35, 17, st[2])

    # Central iron reinforcement clamp brackets flanking the neck hole (x=19 and x=28)
    for cx in (19, 28):
        fill_rect(px, cx, 9, cx, 17, st[0])
        set_px(px, cx, 9, st[4])
        set_px(px, cx, 10, st[3])
        set_px(px, cx, 11, st[5])  # top bolt
        set_px(px, cx, 12, st[2])
        set_px(px, cx, 13, st[1])  # seam joint
        set_px(px, cx, 14, st[3])
        set_px(px, cx, 15, st[5])  # bottom bolt
        set_px(px, cx, 16, st[2])

    return img


def verify_sprite(img, name):
    if img.size != (48, 32):
        raise ValueError(f"{name}: wrong size {img.size}, expected (48, 32)")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{name}: color {(r,g,b)} at ({x},{y}) not in palette"
                )


def main():
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    sprite = build_prison_stocks()
    verify_sprite(sprite, "fa-prison-stocks")
    sprite.save(os.path.join(out_dir, "fa-prison-stocks.png"))


if __name__ == "__main__":
    main()