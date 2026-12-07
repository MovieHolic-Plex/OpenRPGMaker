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


ALLOWED_COLORS = set()
R = {}
for name, shades in PALETTE.items():
    R[name] = [hex_to_rgba(c) for c in shades]
    for c in R[name]:
        ALLOWED_COLORS.add(c[:3])


def draw_boot(px, ox, oy):
    """Draws a brown leather boot lying on its side in an L-shape:

    tall shaft (7px wide, 13px tall) + foot pointing right (total width 13px),
    with a distinct dark hobnailed sole line along the left edge and brass
    buckle.
    """
    w = R["wood"]
    k = R["kuro"]
    s = R["steel"]
    y = R["yellow"]

    # Local 13x13 grid (dx: 0..12, dy: 0..12)
    grid = [[None for _ in range(13)] for _ in range(13)]

    # dy = 0: Top of cuff opening (rounded oval rim)
    for dx, c in [
        (2, w[0]),
        (3, w[0]),
        (4, w[0]),
        (5, w[0]),
        (6, w[0]),
        (7, w[0]),
    ]:
        grid[0][dx] = c

    # dy = 1: Cuff opening interior & bright front rim
    grid[1][1] = w[0]
    grid[1][2] = w[5]
    grid[1][3] = w[1]
    grid[1][4] = w[1]
    grid[1][5] = w[2]
    grid[1][6] = w[6]
    grid[1][7] = w[5]
    grid[1][8] = w[0]

    # dy = 2: Cuff lower folded lip
    grid[2][1] = w[0]
    grid[2][2] = w[4]
    grid[2][3] = w[5]
    grid[2][4] = w[6]
    grid[2][5] = w[5]
    grid[2][6] = w[4]
    grid[2][7] = w[3]
    grid[2][8] = w[0]

    # dy = 3: Cuff seam line
    grid[3][1] = w[0]
    grid[3][2] = w[2]
    grid[3][3] = w[3]
    grid[3][4] = w[4]
    grid[3][5] = w[3]
    grid[3][6] = w[2]
    grid[3][7] = w[1]
    grid[3][8] = w[0]

    # dy = 4: Upper shaft
    grid[4][1] = w[0]
    grid[4][2] = w[3]
    grid[4][3] = w[5]
    grid[4][4] = w[6]
    grid[4][5] = w[4]
    grid[4][6] = w[3]
    grid[4][7] = w[2]
    grid[4][8] = w[0]

    # dy = 5: Upper shaft with top of brass buckle
    grid[5][1] = w[0]
    grid[5][2] = w[3]
    grid[5][3] = w[5]
    grid[5][4] = y[4]
    grid[5][5] = y[3]
    grid[5][6] = w[3]
    grid[5][7] = w[2]
    grid[5][8] = w[0]

    # dy = 6: Leather strap & brass buckle across shaft
    grid[6][1] = w[0]
    grid[6][2] = w[1]
    grid[6][3] = w[2]
    grid[6][4] = y[5]
    grid[6][5] = y[2]
    grid[6][6] = w[1]
    grid[6][7] = w[1]
    grid[6][8] = w[0]

    # dy = 7: Lower shaft with ankle fold
    grid[7][1] = w[0]
    grid[7][2] = w[3]
    grid[7][3] = w[4]
    grid[7][4] = w[5]
    grid[7][5] = w[4]
    grid[7][6] = w[3]
    grid[7][7] = w[2]
    grid[7][8] = w[0]

    # dy = 8: Instep curve & top of dark sole at heel (left edge) + vamp starting right
    grid[8][0] = k[0]
    grid[8][1] = k[2]
    grid[8][2] = w[3]
    grid[8][3] = w[5]
    grid[8][4] = w[6]
    grid[8][5] = w[5]
    grid[8][6] = w[4]
    grid[8][7] = w[3]
    grid[8][8] = w[0]
    grid[8][9] = w[0]
    grid[8][10] = w[0]

    # dy = 9: Heel sole + instep + foot top highlight extending right
    grid[9][0] = k[0]
    grid[9][1] = s[4]  # steel hobnail stud on heel sole
    grid[9][2] = k[1]
    grid[9][3] = w[4]
    grid[9][4] = w[5]
    grid[9][5] = w[6]
    grid[9][6] = w[6]
    grid[9][7] = w[5]
    grid[9][8] = w[5]
    grid[9][9] = w[4]
    grid[9][10] = w[3]
    grid[9][11] = w[0]

    # dy = 10: Arch gap in sole (dx=2 indented) + full foot pointing right to toe cap (dx=12)
    grid[10][0] = k[0]
    grid[10][1] = k[1]
    grid[10][2] = w[2]
    grid[10][3] = w[4]
    grid[10][4] = w[5]
    grid[10][5] = w[5]
    grid[10][6] = w[4]
    grid[10][7] = w[4]
    grid[10][8] = w[4]
    grid[10][9] = w[5]
    grid[10][10] = w[6]
    grid[10][11] = w[4]
    grid[10][12] = w[0]

    # dy = 11: Forefoot sole + lower foot shading + rounded toe right
    grid[11][0] = k[0]
    grid[11][1] = s[4]  # steel hobnail stud on forefoot sole
    grid[11][2] = k[1]
    grid[11][3] = w[3]
    grid[11][4] = w[3]
    grid[11][5] = w[3]
    grid[11][6] = w[2]
    grid[11][7] = w[2]
    grid[11][8] = w[2]
    grid[11][9] = w[3]
    grid[11][10] = w[4]
    grid[11][11] = w[2]
    grid[11][12] = w[0]

    # dy = 12: Bottom outline of sole & foot resting on plank
    grid[12][0] = k[0]
    grid[12][1] = k[0]
    grid[12][2] = w[0]
    grid[12][3] = w[0]
    grid[12][4] = w[0]
    grid[12][5] = w[0]
    grid[12][6] = w[0]
    grid[12][7] = w[0]
    grid[12][8] = w[0]
    grid[12][9] = w[0]
    grid[12][10] = w[0]
    grid[12][11] = w[0]

    for dy in range(13):
        for dx in range(13):
            if grid[dy][dx] is not None:
                px[ox + dx, oy + dy] = grid[dy][dx]


def make_boot_drying_pegs():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    c = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]

    # 1. Soft opaque contact shadow under the low pine plank (y: 23..28, x: 2..30)
    for y in range(24, 29):
        for x in range(2, 31):
            if (x == 2 and y in (24, 28)) or (x == 30 and y in (24, 28)):
                continue
            px[x, y] = dw[0]

    # 2. Low pine plank seen from 3/4 top-down view
    # Top plane: y = 9..22 (14px tall), Front face: y = 23..26 (4px tall) -> Top is ~48% of total height
    # Plank Outline (cedar[0])
    for x in range(2, 30):
        px[x, 9] = c[0]
        px[x, 22] = c[0]
        px[x, 26] = c[0]
    for y in range(10, 26):
        px[1, y] = c[0]
        px[30, y] = c[0]
    px[2, 10] = c[0]
    px[29, 10] = c[0]

    # Plank Top Plane Fill (y = 10..21, x = 2..29)
    for y in range(10, 22):
        for x in range(2, 30):
            if y == 10 and x in (2, 29):
                continue
            # Top-left highlight edge
            if y == 10 or x == 2:
                col = c[6]
            elif y == 21 or x == 29:
                col = c[3]
            else:
                col = c[5] if (y < 16 and x < 20) else c[4]
            px[x, y] = col

    # Pine wood grain lines, plank seam, and iron nail heads on top plane
    for x in range(4, 28):
        if x % 6 != 0:
            px[x, 13] = c[4] if x < 16 else c[3]
            px[x, 19] = c[3]
    for x in range(2, 30):
        px[x, 16] = c[2]  # horizontal join between two pine boards
    # Corner nail studs on plank top
    for nx, ny in [(3, 12), (3, 20), (28, 12), (28, 20)]:
        px[nx, ny] = st[2]

    # Plank Front Face (y = 23..25, x = 2..29) showing depth and wood grain
    for y in range(23, 26):
        for x in range(2, 30):
            if y == 23:
                col = c[3] if x < 18 else c[2]
            elif y == 24:
                col = c[2] if x < 16 else c[1]
            else:
                col = c[1]
            # Vertical wood end-grain ticks
            if x in (7, 15, 22) and y == 24:
                col = c[1]
            px[x, y] = col

    # 3. Cast shadows of the two boots on the pine plank top surface
    for bx in (3, 16):
        # Shadow behind shaft and under sole/foot
        for sy in range(11, 21):
            if px[bx, sy] != c[0]:
                px[bx, sy] = c[2]
        for sx in range(bx + 1, bx + 13):
            px[sx, 20] = c[2]
            px[sx, 21] = c[1]
        # Shadow to the right of the shaft
        for sy in range(11, 16):
            px[bx + 9, sy] = c[2]

    # 4. Two low wooden drying pegs protruding on the plank near each boot heel/instep
    for px_x in (4, 17):
        px[px_x, 20] = c[0]
        px[px_x + 1, 20] = c[6]
        px[px_x + 2, 20] = c[4]
        px[px_x, 21] = c[0]
        px[px_x + 1, 21] = c[3]
        px[px_x + 2, 21] = c[0]

    # 5. Draw the two L-shaped brown leather boots lying on their sides on the plank
    # Boot 1: left side of plank (x: 3..15, y: 7..19)
    draw_boot(px, 3, 7)
    # Boot 2: right side of plank (x: 16..28, y: 7..19)
    draw_boot(px, 16, 7)

    return img


def verify_sprite(img, sprite_id):
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: Expected 32x32, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: Non-binary alpha {a} at ({x},{y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_COLORS:
                raise ValueError(
                    f"{sprite_id}: Color ({r},{g},{b}) at ({x},{y}) not in"
                    " palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-boot-drying-pegs"
    img = make_boot_drying_pegs()
    verify_sprite(img, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()