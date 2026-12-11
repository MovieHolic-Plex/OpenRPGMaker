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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def compute_erosion_depth(mask: set[tuple[int, int]]) -> dict[tuple[int, int], int]:
    depths: dict[tuple[int, int], int] = {}
    current = set(mask)
    d = 0
    while current:
        boundary = {
            (x, y)
            for (x, y) in current
            if (x - 1, y) not in current
            or (x + 1, y) not in current
            or (x, y - 1) not in current
            or (x, y + 1) not in current
        }
        for pt in boundary:
            depths[pt] = d
        current -= boundary
        d += 1
    return depths


def draw_caravan_fan_bellows() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col

    # Wide flat teardrop top wooden board centered around y = 13
    y_mid = 13
    r_board = {
        8: 2,
        9: 3,
        10: 4,
        11: 5,
        12: 6,
        13: 7,
        14: 8,
        15: 8,
        16: 9,
        17: 9,
        18: 9,
        19: 9,
        20: 9,
        21: 8,
        22: 8,
        23: 7,
        24: 5,
    }

    # Dark pleated leather perimeter (all around top/sides) + 3/4 lower front pleated wall
    leather_top = {
        8: 10,
        9: 9,
        10: 8,
        11: 7,
        12: 5,
        13: 4,
        14: 3,
        15: 3,
        16: 2,
        17: 2,
        18: 2,
        19: 2,
        20: 2,
        21: 3,
        22: 3,
        23: 4,
        24: 5,
        25: 12,
    }
    leather_bot = {
        8: 17,
        9: 19,
        10: 21,
        11: 23,
        12: 25,
        13: 26,
        14: 27,
        15: 27,
        16: 28,
        17: 28,
        18: 28,
        19: 28,
        20: 28,
        21: 27,
        22: 27,
        23: 26,
        24: 24,
        25: 22,
    }

    leather_mask: set[tuple[int, int]] = set()
    for x in range(8, 26):
        for y in range(leather_top[x], leather_bot[x] + 1):
            leather_mask.add((x, y))
            put(x, y, PAL["darkwood"][0])

    # Upper pleated leather edge texture (inside 2px leather rim)
    for x in range(12, 24):
        y_inner = leather_top[x] + 1
        if x % 3 == 0:
            put(x, y_inner, PAL["darkwood"][1])
        elif x % 3 == 1:
            put(x, y_inner, PAL["floorwood"][2] if x <= 19 else PAL["darkwood"][4])
        else:
            put(x, y_inner, PAL["darkwood"][3])
    put(24, 6, PAL["darkwood"][2])

    # Three ochre pleats along the visible 3/4 lower/front leather gusset
    pleat_ref = {x: y_mid + r_board[x] for x in range(8, 24)}
    pleat_ref[24] = 19
    pleat_ref[25] = 18

    for x in range(9, 25):
        yb_ref = pleat_ref[x]
        y_max = leather_bot[x]
        for y in range(yb_ref + 1, y_max):
            # Keep 1px dark leather outline wherever adjacent to outside
            if (x - 1, y) not in leather_mask and x > 9:
                continue
            if (x + 1, y) not in leather_mask:
                continue
            dy = y - yb_ref
            if dy == 1:
                if x <= 17:
                    col = PAL["floorwood"][3] if x in (13, 17) else PAL["floorwood"][5]
                elif x <= 21:
                    col = PAL["floorwood"][2] if x == 21 else PAL["floorwood"][4]
                else:
                    col = PAL["floorwood"][3]
                put(x, y, col)
            elif dy == 2:
                put(x, y, PAL["darkwood"][2] if x <= 18 else PAL["darkwood"][1])
            elif dy == 3:
                if x <= 17:
                    col = PAL["floorwood"][2] if x in (13, 17) else PAL["floorwood"][4]
                elif x <= 21:
                    col = PAL["darkwood"][4] if x == 21 else PAL["floorwood"][3]
                else:
                    col = PAL["floorwood"][2]
                put(x, y, col)
            elif dy == 4:
                put(x, y, PAL["darkwood"][1] if x <= 17 else PAL["darkwood"][0])
            elif dy == 5:
                if x <= 17:
                    col = PAL["darkwood"][4] if x in (13, 17) else PAL["floorwood"][3]
                elif x <= 21:
                    col = PAL["floorwood"][2]
                else:
                    col = PAL["darkwood"][4]
                put(x, y, col)

    # Bottom wooden board edge hint just above dark outline on lit left-center
    for x in range(13, 21):
        put(x, leather_bot[x], PAL["wood"][0])

    # Top blue/indigo painted wooden teardrop board with stepped bevel
    board_mask: set[tuple[int, int]] = set()
    for x, r in r_board.items():
        for y in range(y_mid - r, y_mid + r + 1):
            board_mask.add((x, y))

    board_depth = compute_erosion_depth(board_mask)
    for (x, y), d in board_depth.items():
        if d == 0:
            if (y - y_mid) + (x - 17) * 0.4 <= 1.0:
                col = PAL["blue"][0]
            else:
                col = PAL["navy"][0]
        elif d == 1:
            if y <= 12 and x <= 20:
                col = PAL["blue"][4] if (y <= 9 or x <= 14) else PAL["blue"][3]
            elif y <= 12:
                col = PAL["blue"][3]
            elif x <= 16:
                col = PAL["blue"][2]
            else:
                col = PAL["blue"][1] if y <= 17 else PAL["navy"][1]
        elif d == 2:
            if y <= 13 and x <= 20:
                col = PAL["navy"][2]
            else:
                col = PAL["navy"][1] if y >= 19 else PAL["blue"][1]
        else:
            # Painted wood surface with subtle horizontal wood-plank grain
            if y <= 10:
                if y == 9 and 14 <= x <= 18:
                    col = PAL["blue"][3]
                else:
                    col = PAL["blue"][2]
            elif y <= 14:
                if y == 11 and 13 <= x <= 17:
                    col = PAL["blue"][3]
                elif x <= 18:
                    col = PAL["blue"][2]
                else:
                    col = PAL["navy"][3]
            elif y <= 17:
                col = PAL["navy"][3] if x <= 19 else PAL["navy"][2]
            else:
                col = PAL["navy"][2]
        put(x, y, col)

    # Painted gold fan-filigree & central diamond medallion on the blue top board
    gold_pixels = [
        # Central wind-stem & throat chevron
        (10, 13, 3),
        (11, 13, 4),
        (12, 13, 4),
        (13, 13, 5),
        (14, 13, 3),
        (11, 12, 4),
        (11, 14, 3),
        # Central openwork gold diamond medallion
        (18, 10, 5),
        (17, 11, 5),
        (16, 12, 4),
        (15, 13, 4),
        (19, 11, 4),
        (20, 12, 3),
        (21, 13, 3),
        (22, 13, 2),
        (16, 14, 3),
        (17, 15, 3),
        (20, 14, 2),
        (19, 15, 2),
        (18, 16, 2),
        # Upper sweeping fan scroll
        (12, 11, 4),
        (13, 10, 4),
        (14, 9, 5),
        (15, 8, 4),
        (16, 7, 4),
        (17, 7, 5),
        (18, 7, 4),
        (19, 7, 3),
        (20, 8, 3),
        (21, 9, 2),
        (20, 9, 3),
        # Lower sweeping fan scroll
        (12, 15, 3),
        (13, 16, 3),
        (14, 17, 3),
        (15, 18, 3),
        (16, 19, 3),
        (17, 19, 4),
        (18, 19, 3),
        (19, 19, 2),
        (20, 18, 2),
        (21, 17, 2),
        (20, 17, 3),
    ]
    for gx, gy, shade in gold_pixels:
        put(gx, gy, PAL["yellow"][shade])

    # Indigo halo + central gold star inside diamond
    for hx, hy in [(18, 11), (17, 12), (18, 12), (19, 12), (16, 13), (17, 13), (19, 13), (20, 13), (17, 14), (18, 14), (19, 14), (18, 15)]:
        put(hx, hy, PAL["navy"][1])
    put(18, 13, PAL["yellow"][5])

    # Two turned wooden handles with brass ferrules at the wide right end (x = 24..30)
    # Upper handle (y = 7..11)
    for x in (24, 25):
        put(x, 7, PAL["yellow"][0])
        put(x, 8, PAL["yellow"][5] if x == 24 else PAL["yellow"][4])
        put(x, 9, PAL["yellow"][3])
        put(x, 10, PAL["yellow"][1])
        put(x, 11, PAL["yellow"][0])
    for x in range(26, 30):
        put(x, 7, PAL["wood"][0])
        put(x, 8, PAL["cedar"][5] if x in (27, 28) else PAL["cedar"][4])
        put(x, 9, PAL["cedar"][4] if x in (27, 28) else PAL["wood"][5])
        put(x, 10, PAL["wood"][3] if x in (27, 28) else PAL["wood"][2])
        put(x, 11, PAL["wood"][0])
    for y in (8, 9, 10):
        put(30, y, PAL["wood"][0])

    # Lower handle (y = 15..20, showing 1px 3/4 underside depth)
    for x in (24, 25):
        put(x, 15, PAL["yellow"][0])
        put(x, 16, PAL["yellow"][4] if x == 24 else PAL["yellow"][3])
        put(x, 17, PAL["yellow"][3] if x == 24 else PAL["yellow"][2])
        put(x, 18, PAL["yellow"][1])
        put(x, 19, PAL["yellow"][0])
    for x in range(26, 30):
        put(x, 15, PAL["wood"][0])
        put(x, 16, PAL["cedar"][4] if x in (27, 28) else PAL["cedar"][3])
        put(x, 17, PAL["wood"][5] if x in (27, 28) else PAL["wood"][4])
        put(x, 18, PAL["wood"][3] if x in (27, 28) else PAL["wood"][2])
        put(x, 19, PAL["wood"][1])
        put(x, 20, PAL["wood"][0])
    for y in range(16, 20):
        put(30, y, PAL["wood"][0])

    # Blunt brass nozzle projecting left at the narrow end (x = 1..7)
    # Stepped brass collar at x = 6..7
    put(7, 10, PAL["yellow"][0])
    put(7, 11, PAL["yellow"][4])
    put(7, 12, PAL["yellow"][5])
    put(7, 13, PAL["yellow"][3])
    put(7, 14, PAL["yellow"][2])
    put(7, 15, PAL["yellow"][1])
    put(7, 16, PAL["yellow"][1])
    put(7, 17, PAL["yellow"][0])

    put(6, 10, PAL["yellow"][0])
    put(6, 11, PAL["yellow"][3])
    put(6, 12, PAL["yellow"][4])
    put(6, 13, PAL["yellow"][2])
    put(6, 14, PAL["yellow"][2])
    put(6, 15, PAL["yellow"][1])
    put(6, 16, PAL["yellow"][0])

    # Sturdy blunt brass barrel at x = 3..5
    for x in (3, 4, 5):
        put(x, 11, PAL["yellow"][0])
        put(x, 12, PAL["yellow"][5] if x in (3, 4) else PAL["yellow"][4])
        put(x, 13, PAL["yellow"][3])
        put(x, 14, PAL["yellow"][2])
        put(x, 15, PAL["yellow"][1])
        put(x, 16, PAL["yellow"][0])

    # Blunt tapered tip at x = 1..2
    put(2, 11, PAL["yellow"][0])
    put(2, 12, PAL["yellow"][4])
    put(2, 13, PAL["yellow"][3])
    put(2, 14, PAL["yellow"][1])
    put(2, 15, PAL["yellow"][0])

    put(1, 12, PAL["yellow"][0])
    put(1, 13, PAL["ink"][0])
    put(1, 14, PAL["yellow"][0])

    # Soft opaque ground contact shadow along bottom-right edges (top-left light)
    bottom_y_per_col: dict[int, int] = {}
    for x in range(32):
        ys = [y for y in range(32) if px[x, y][3] == 255]
        if ys:
            bottom_y_per_col[x] = max(ys)

    for x, by in bottom_y_per_col.items():
        sx = x + 1
        sy = by + 1
        if 0 <= sx < 32 and 0 <= sy < 32 and px[sx, sy][3] == 0:
            if sx in (2, 3, 9, 25, 29, 30, 31):
                px[sx, sy] = PAL["pavement"][0]
            else:
                px[sx, sy] = PAL["asphalt"][0]

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-caravan-fan-bellows": (draw_caravan_fan_bellows(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()