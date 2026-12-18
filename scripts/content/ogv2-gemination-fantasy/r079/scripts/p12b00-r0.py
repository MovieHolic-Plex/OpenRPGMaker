import os
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(px, x, y, color):
    if 0 <= x < 48 and 0 <= y < 32:
        px[x, y] = color


def hspan(px, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(px, x, y, color)


def vspan(px, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        put(px, x, y, color)


def draw_cotton_reel_road_roller():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()

    W = PAL["wood"]      # U-shaped wooden pull handle
    C = PAL["cha"]       # Turned golden-wood spool flanges
    T = PAL["white"]     # Wound white cotton thread
    S = PAL["steel"]     # Metal axle shaft & pivot pins
    A = PAL["asphalt"]   # Soft opaque ground contact shadow

    # 1. Soft opaque contact shadow under the roller (light from top-left)
    hspan(px, 14, 33, 28, A[0])
    hspan(px, 7, 40, 29, A[1])
    hspan(px, 14, 16, 29, A[0])
    hspan(px, 31, 33, 29, A[0])
    put(px, 8, 30, A[2])
    hspan(px, 9, 11, 30, A[0])
    hspan(px, 12, 13, 30, A[1])
    put(px, 14, 30, A[2])
    put(px, 34, 30, A[2])
    put(px, 35, 30, A[1])
    hspan(px, 36, 38, 30, A[0])
    put(px, 39, 30, A[1])
    put(px, 40, 30, A[2])

    # 2. U-shaped wooden pull handle (3/4 top-down: visible top plane + front/side face)
    # Top crossbar (y=2..6, x=6..41) + curved U-bends into side arms
    hspan(px, 6, 41, 2, W[0])

    # y=3: top plane upper row
    hspan(px, 4, 5, 3, W[0])
    hspan(px, 6, 25, 3, W[6])
    hspan(px, 26, 36, 3, W[5])
    hspan(px, 37, 41, 3, W[4])
    hspan(px, 42, 43, 3, W[0])
    # Subtle wood grain flecks on lit top plane
    put(px, 13, 3, W[5])
    put(px, 21, 3, W[5])
    put(px, 32, 3, W[4])

    # y=4: top plane lower row
    put(px, 3, 4, W[0])
    hspan(px, 4, 6, 4, W[6])
    hspan(px, 7, 29, 4, W[5])
    hspan(px, 30, 42, 4, W[4])
    put(px, 43, 4, W[3])
    put(px, 44, 4, W[0])
    put(px, 16, 4, W[6])
    put(px, 27, 4, W[4])

    # y=5: front vertical face of crossbar + U-bend transitions
    put(px, 2, 5, W[0])
    hspan(px, 3, 4, 5, W[6])
    put(px, 5, 5, W[5])
    put(px, 6, 5, W[4])
    hspan(px, 7, 23, 5, W[3])
    hspan(px, 24, 37, 5, W[2])
    hspan(px, 38, 41, 5, W[2])
    put(px, 42, 5, W[4])
    put(px, 43, 5, W[3])
    put(px, 44, 5, W[2])
    put(px, 45, 5, W[0])

    # y=6: bottom outline of crossbar + inner rounded corners
    put(px, 2, 6, W[0])
    put(px, 3, 6, W[6])
    put(px, 4, 6, W[5])
    put(px, 5, 6, W[3])
    hspan(px, 6, 41, 6, W[0])
    put(px, 42, 6, W[4])
    put(px, 43, 6, W[4])
    put(px, 44, 6, W[2])
    put(px, 45, 6, W[0])

    # Left and right side arms sloping down-forward to the axle (y=7..16)
    for y in range(7, 17):
        # Left arm (x=2..5, leaving x=6 as clean 1px gap beside left flange)
        put(px, 2, y, W[0])
        put(px, 3, y, W[6] if y <= 11 else W[5])
        put(px, 4, y, W[4] if y <= 11 else W[3])
        put(px, 5, y, W[0])

        # Right arm (x=42..45, leaving x=41 as clean 1px gap beside right flange)
        put(px, 42, y, W[0])
        put(px, 43, y, W[5] if y <= 11 else W[4])
        put(px, 44, y, W[3] if y <= 11 else W[2])
        put(px, 45, y, W[0])

    # Wood grain detail on side arms
    put(px, 3, 9, W[5])
    put(px, 4, 14, W[2])
    put(px, 43, 10, W[4])
    put(px, 44, 15, W[1])

    # Axle cuffs & steel axle pins/shafts attaching handle to spool axle (y=17..22)
    # Left hub (x=1..5) + left axle shaft (x=6)
    put(px, 2, 17, W[0])
    put(px, 3, 17, W[5])
    put(px, 4, 17, W[4])
    put(px, 5, 17, W[0])

    put(px, 1, 18, W[0])
    put(px, 2, 18, W[5])
    put(px, 3, 18, W[5])
    put(px, 4, 18, W[4])
    put(px, 5, 18, W[3])
    put(px, 6, 18, S[0])

    put(px, 1, 19, W[0])
    put(px, 2, 19, W[4])
    put(px, 3, 19, S[6])
    put(px, 4, 19, S[4])
    put(px, 5, 19, S[0])
    put(px, 6, 19, S[5])

    put(px, 1, 20, W[0])
    put(px, 2, 20, W[3])
    put(px, 3, 20, S[3])
    put(px, 4, 20, S[1])
    put(px, 5, 20, S[0])
    put(px, 6, 20, S[2])

    put(px, 1, 21, W[0])
    put(px, 2, 21, W[2])
    put(px, 3, 21, W[2])
    put(px, 4, 21, W[1])
    put(px, 5, 21, W[1])
    put(px, 6, 21, S[0])

    hspan(px, 2, 5, 22, W[0])

    # Right hub (x=42..46) + right axle shaft (x=41)
    put(px, 42, 17, W[0])
    put(px, 43, 17, W[4])
    put(px, 44, 17, W[3])
    put(px, 45, 17, W[0])

    put(px, 41, 18, S[0])
    put(px, 42, 18, W[4])
    put(px, 43, 18, W[4])
    put(px, 44, 18, W[3])
    put(px, 45, 18, W[2])
    put(px, 46, 18, W[0])

    put(px, 41, 19, S[4])
    put(px, 42, 19, S[0])
    put(px, 43, 19, S[5])
    put(px, 44, 19, S[3])
    put(px, 45, 19, W[2])
    put(px, 46, 19, W[0])

    put(px, 41, 20, S[2])
    put(px, 42, 20, S[0])
    put(px, 43, 20, S[2])
    put(px, 44, 20, S[1])
    put(px, 45, 20, W[1])
    put(px, 46, 20, W[0])

    put(px, 41, 21, S[0])
    put(px, 42, 21, W[2])
    put(px, 43, 21, W[2])
    put(px, 44, 21, W[1])
    put(px, 45, 21, W[1])
    put(px, 46, 21, W[0])

    hspan(px, 42, 45, 22, W[0])

    # 3. Wound white cotton thread drum (x=14..33, y=11..27)
    # Base cylindrical shading by row: bright top plane (y=12..16), shaded front face (y=17..26)
    row_base = {
        12: 5,
        13: 6,
        14: 6,
        15: 5,
        16: 5,
        17: 4,
        18: 4,
        19: 3,
        20: 3,
        21: 2,
        22: 2,
        23: 2,
        24: 1,
        25: 1,
        26: 1,
    }

    for x in range(14, 34):
        # Slightly recessed shoulder columns right against wooden flanges
        if x in (14, 33):
            y_top, y_bot = 12, 26
        else:
            y_top, y_bot = 11, 27

        put(px, x, y_top, T[0])
        put(px, x, y_bot, T[0])

        for y in range(y_top + 1, y_bot):
            s = row_base[y]

            # Top-left lighting falloff toward right side of cotton barrel
            if x >= 29 and s > 1:
                s -= 1
            elif x >= 26 and y in (13, 14, 16, 18, 23) and s > 1:
                s -= 1

            # Soft ambient occlusion cast by the left wooden flange onto x=14..15
            if x == 14 and s > 1:
                s -= 1
            elif x == 15 and y >= 18 and s > 1:
                s -= 1

            # Helical wound cotton thread grooves & strand ridges
            phase = (x + (y - 12) // 4) % 3
            if phase == 0:
                if y in (13, 14):
                    s = max(4, s - 1)
                else:
                    s = max(1, s - 1)
            elif phase == 1 and 15 <= y <= 21 and x <= 28:
                s = min(6, s + 1)

            put(px, x, y, T[s])

    # Cross-wind highlights & a neat diagonal trailing cotton thread end on front face
    put(px, 18, 13, T[6])
    put(px, 21, 13, T[6])
    put(px, 24, 13, T[6])
    put(px, 19, 16, T[6])
    put(px, 25, 15, T[6])

    # Distinct single cotton strand lying diagonally across lower-right front face
    strand_pts = [(21, 18), (22, 19), (23, 20), (24, 21), (25, 22), (26, 24), (27, 25), (27, 26)]
    for sx, sy in strand_pts:
        bright = 5 if sy <= 20 else (4 if sy <= 23 else 3)
        put(px, sx, sy, T[bright])
        if sy + 1 < 27:
            put(px, sx, sy + 1, T[1])

    # 4. Left & right turned wooden spool flanges (x=7..13 and x=34..40, y=9..29)
    # Left flange: outer rim x=7..11 (y=9..29), lathe bevel shoulder x=12..13
    hspan(px, 8, 11, 9, C[0])
    put(px, 12, 10, C[0])
    put(px, 13, 11, C[0])

    hspan(px, 8, 11, 29, C[0])
    put(px, 12, 28, C[0])
    put(px, 13, 27, C[0])

    vspan(px, 7, 10, 28, C[0])

    left_rows = {
        # y: (x8, x9, x10, x11_groove, x12_bevel, x13_seam)
        10: (5, 5, 5, 4, None, None),
        11: (7, 7, 6, 4, 6, None),
        12: (7, 7, 6, 4, 6, 3),
        13: (6, 6, 6, 4, 5, 3),
        14: (6, 6, 5, 4, 5, 3),
        15: (5, 5, 5, 3, 4, 2),
        16: (5, 5, 4, 3, 4, 2),
        17: (4, 4, 4, 2, 3, 2),
        18: (5, 5, 4, 2, 3, 1),
        19: (4, 4, 3, 2, 3, 1),
        20: (3, 3, 3, 2, 2, 1),
        21: (3, 4, 3, 2, 2, 1),
        22: (3, 3, 2, 1, 2, 1),
        23: (2, 2, 2, 1, 1, 1),
        24: (2, 2, 2, 1, 1, 1),
        25: (2, 2, 1, 1, 1, 1),
        26: (1, 1, 1, 1, 1, 0),
        27: (1, 1, 1, 1, 1, None),
        28: (1, 1, 1, 1, None, None),
    }
    for y, cols in left_rows.items():
        for dx, idx in enumerate(cols):
            if idx is not None:
                put(px, 8 + dx, y, C[idx])

    # Right flange: inner bevel shoulder x=34..35 (catches top-left light!), outer rim x=36..40
    hspan(px, 36, 39, 9, C[0])
    put(px, 35, 10, C[0])
    put(px, 34, 11, C[0])

    hspan(px, 36, 39, 29, C[0])
    put(px, 35, 28, C[0])
    put(px, 34, 27, C[0])

    vspan(px, 40, 10, 28, C[0])

    right_rows = {
        # y: (x34_seam, x35_bevel, x36_groove, x37, x38, x39)
        10: (None, None, 4, 5, 5, 4),
        11: (None, 6, 4, 6, 6, 5),
        12: (4, 7, 4, 6, 6, 5),
        13: (4, 6, 4, 6, 5, 4),
        14: (3, 5, 3, 5, 5, 4),
        15: (3, 5, 3, 5, 4, 3),
        16: (3, 4, 3, 4, 4, 3),
        17: (2, 4, 2, 4, 3, 2),
        18: (2, 4, 2, 4, 4, 2),
        19: (2, 3, 2, 3, 3, 2),
        20: (1, 3, 2, 3, 2, 2),
        21: (1, 2, 1, 3, 3, 2),
        22: (1, 2, 1, 2, 2, 1),
        23: (1, 2, 1, 2, 1, 1),
        24: (1, 1, 1, 2, 1, 1),
        25: (1, 1, 1, 1, 1, 1),
        26: (0, 1, 1, 1, 1, 1),
        27: (None, 1, 1, 1, 1, 1),
        28: (None, None, 1, 1, 1, 1),
    }
    for y, cols in right_rows.items():
        for dx, idx in enumerate(cols):
            if idx is not None:
                put(px, 34 + dx, y, C[idx])

    return img


def verify_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_cotton_reel_road_roller()
    verify_sprite(sprite, (48, 32))
    out_path = os.path.join(out_dir, "fa-cotton-reel-road-roller.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()