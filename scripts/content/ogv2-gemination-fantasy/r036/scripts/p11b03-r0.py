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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_shield_boss_nest() -> Image.Image:
    """32x16 pile of three overlapping domed steel shield bosses with riveted brims."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = RAMP["steel"]
    asp = RAMP["asphalt"]
    pav = RAMP["pavement"]

    # 15x11 template for rear shield bosses:
    # Wide flat riveted flange + dark circular collar groove + broad iron half-dome + apex finial knob
    boss_15 = [
        "......000......",
        ".....06520.....",
        "....0565420....",
        "...056654210...",
        ".0415543212020.",
        "063144332120250",
        "014311000012210",
        "036143332225120",
        ".0234613251210.",
        "..02222111110..",
        "...000000000...",
    ]

    # 17x11 template for foreground centerpiece shield boss:
    boss_17 = [
        ".......000.......",
        "......06520......",
        ".....0566530.....",
        "....056654310....",
        ".043156543120220.",
        "06431454321202250",
        "01443110000122210",
        "03614433322225120",
        ".023461332512210.",
        "..0222221111110..",
        "...00000000000...",
    ]

    def stamp_template(grid: list[str], x0: int, y0: int, tilt_right: bool = False) -> None:
        for dy, row in enumerate(grid):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                yy = y0 + dy + (1 if (tilt_right and dx >= 9) else 0)
                put_px(img, x0 + dx, yy, st[int(ch)])

    def cast_overlap_shadow(cx: int, cy: int, rx: float, ry: float) -> None:
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = img.getpixel((x, y))
                if a == 0:
                    continue
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    cur = (r, g, b, a)
                    if cur in (st[5], st[6]):
                        put_px(img, x, y, st[2])
                    elif cur in (st[3], st[4]):
                        put_px(img, x, y, st[1])
                    elif cur == st[2]:
                        put_px(img, x, y, st[0])

    # Ground contact shadow pads under the three overlapping bosses (opaque dark shades only)
    for x in range(3, 14):
        put_px(img, x, 13, asp[0] if 4 <= x <= 12 else pav[0])
    put_px(img, 2, 12, asp[0])
    for x in range(18, 29):
        put_px(img, x, 13, asp[0] if 19 <= x <= 27 else pav[0])
    put_px(img, 28, 12, asp[0])
    for x in range(8, 23):
        put_px(img, x, 14, asp[0])
    for x in range(9, 22):
        put_px(img, x, 15, asp[0] if 10 <= x <= 20 else asp[1])

    # 1. Back-left shield boss (x=1..15, y=2..12)
    stamp_template(boss_15, 1, 2, tilt_right=False)

    # Subtle overlap shadow before placing back-right boss overlapping x=15
    cast_overlap_shadow(19.0, 7.5, 5.2, 3.6)

    # 2. Back-right shield boss, tilted slightly down-right on the ground (x=15..29, y=1..12)
    stamp_template(boss_15, 15, 1, tilt_right=True)

    # Overlap cast shadow on both rear bosses from the foreground boss
    cast_overlap_shadow(15.0, 10.2, 9.2, 4.3)

    # 3. Front-center hero shield boss overlapping both rear brims (x=7..23, y=4..14)
    stamp_template(boss_17, 7, 4, tilt_right=False)

    return img


def draw_steel_ploughshare_stack() -> Image.Image:
    """32x32 stack of three curved pointed triangular steel ploughshares with bolt holes on a wooden pallet."""
    random.seed(104)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wd = RAMP["wood"]
    cd = RAMP["cedar"]
    dw = RAMP["darkwood"]
    st = RAMP["steel"]
    asp = RAMP["asphalt"]

    wood_set = set(wd + cd + dw)
    steel_set = set(st)

    # 1. Ground contact shadow under pallet (y=29..30, x=3..29)
    for x in range(3, 30):
        put_px(img, x, 30, asp[0] if 4 <= x <= 28 else asp[1])
    for y in range(26, 30):
        put_px(img, 30, y, asp[0] if y >= 28 else asp[1])

    # 2. 3/4 Top-Down Wooden Pallet (x=2..29, top deck y=5..25, front face y=26..29)
    stringer_cols = [(4, 6), (14, 17), (25, 27)]

    # Underlying stringers visible inside slat gaps (y=8, 12, 17, 21)
    gap_rows = [8, 12, 17, 21]
    for gy in gap_rows:
        draw.line([(3, gy), (28, gy)], fill=dw[0])
        for sx0, sx1 in stringer_cols:
            for sx in range(sx0, sx1 + 1):
                put_px(img, sx, gy, wd[1] if sx == sx1 else wd[2])
        put_px(img, 3, gy, wd[0])
        put_px(img, 28, gy, wd[0])

    # Five horizontal wooden deck planks
    planks = [
        (5, 7),
        (9, 11),
        (13, 16),
        (18, 20),
        (22, 25),
    ]

    for idx, (py0, py1) in enumerate(planks):
        for y in range(py0, py1 + 1):
            for x in range(2, 30):
                if x == 2 or x == 29:
                    put_px(img, x, y, wd[0])
                    continue
                if idx == 0 and y == py0:
                    put_px(img, x, y, wd[0])
                    continue
                if idx == len(planks) - 1 and y == py1:
                    put_px(img, x, y, wd[0] if x >= 22 else wd[1])
                    continue

                # Top-left lit plank shading + subtle wood grain
                top_lip = (y == py0 + 1) if idx == 0 else (y == py0)
                bot_lip = (y == py1)
                if top_lip:
                    if x < 11:
                        col = cd[5] if (x + idx) % 4 != 0 else wd[6]
                    elif x < 21:
                        col = wd[6] if (x + idx) % 3 != 0 else wd[5]
                    else:
                        col = wd[5]
                elif bot_lip:
                    col = wd[3] if x < 16 else wd[2]
                else:
                    grain = (x * 3 + y * 5 + idx) % 7
                    if x < 12:
                        col = wd[5] if grain != 0 else wd[6]
                    elif x < 22:
                        col = wd[4] if grain not in (1, 4) else wd[5]
                    else:
                        col = wd[3] if grain != 2 else wd[4]
                put_px(img, x, y, col)

        # Nail heads aligned along the three pallet stringers
        nail_y = py0 + 1 if (py1 - py0) >= 2 else py0
        if idx == 0:
            nail_y = 6
        for nx in (5, 15, 26):
            put_px(img, nx, nail_y, wd[1])

    # Front vertical face of pallet (y=26..29): front plank edge, 3 stringer blocks & 2 fork pockets
    put_px(img, 2, 26, wd[0])
    put_px(img, 29, 26, wd[0])
    for x in range(3, 29):
        if x < 11:
            put_px(img, x, 26, wd[4])
        elif x < 21:
            put_px(img, x, 26, wd[3])
        else:
            put_px(img, x, 26, wd[2])

    # Forklift openings (x=8..13 and x=18..23, y=27..29)
    for fx0, fx1 in [(8, 13), (18, 23)]:
        for x in range(fx0, fx1 + 1):
            put_px(img, x, 27, dw[0])
            put_px(img, x, 28, wd[1])
            put_px(img, x, 29, wd[0])

    # Three sturdy front runner blocks (x=3..7, x=14..17, x=24..28)
    blocks = [(3, 7, wd[4], wd[3], wd[2]), (14, 17, wd[3], wd[2], wd[1]), (24, 28, wd[2], wd[2], wd[1])]
    for bx0, bx1, c_hi, c_mid, c_lo in blocks:
        for y in range(27, 30):
            for x in range(bx0, bx1 + 1):
                if y == 29 or x == bx0 or x == bx1:
                    put_px(img, x, y, wd[0])
                elif y == 27 and x == bx0 + 1:
                    put_px(img, x, y, c_hi)
                elif y == 27:
                    put_px(img, x, y, c_mid)
                else:
                    put_px(img, x, y, c_lo)

    # 3. Helper to draw one curved pointed triangular steel ploughshare with bolt hole & cast shadow
    def darken_under(x: int, y: int) -> None:
        if not (0 <= x < img.width and 0 <= y < img.height):
            return
        cur = img.getpixel((x, y))
        if cur[3] == 0:
            return
        if cur in wood_set:
            if cur in (dw[0], wd[0]):
                put_px(img, x, y, dw[0])
            elif cur in (wd[1], wd[2]):
                put_px(img, x, y, wd[0])
            else:
                put_px(img, x, y, wd[1])
        elif cur in steel_set:
            if cur != st[0]:
                put_px(img, x, y, st[1] if cur in (st[4], st[5], st[6]) else st[0])

    def draw_ploughshare(nx: int, ny: int, width: int, hole_dx: int) -> None:
        # Monotonic curved back profile (run lengths 1,1,1,1,2,2,3,3,3/4) + taut sharpened front edge (runs of 5)
        y_top_map: dict[int, int] = {}
        y_bot_map: dict[int, int] = {}

        for dx in range(width + 1):
            # Front cutting edge outline (steps cleanly up 3px from sharp nose on left to wing corner on right)
            if dx <= 5:
                yb = ny
            elif dx <= 10:
                yb = ny - 1
            elif dx <= 15:
                yb = ny - 2
            else:
                yb = ny - 3
            y_bot_map[dx] = yb

            # Curved forged back + sheared right wing heel
            if dx == 0:
                yt = ny
            elif dx == 1:
                yt = ny - 2
            elif dx == 2:
                yt = ny - 3
            elif dx == 3:
                yt = ny - 4
            elif dx == 4:
                yt = ny - 5
            elif dx <= 6:
                yt = ny - 6
            elif dx <= 8:
                yt = ny - 7
            elif dx <= 11:
                yt = ny - 8
            elif dx <= 14:
                yt = ny - 9
            elif dx <= width - 2:
                yt = ny - 10
            elif dx == width - 1:
                yt = ny - 8
            else:
                yt = ny - 5
            y_top_map[dx] = yt

        # Cast drop shadow onto underlying pallet / lower blades
        for dx in range(1, width + 1):
            x = nx + dx
            yb = y_bot_map[dx]
            darken_under(x, yb + 1)
            if dx >= width - 3:
                darken_under(x + 1, yb)
        for sy in range(y_top_map[width - 1] + 1, y_bot_map[width] + 2):
            darken_under(nx + width + 1, sy)

        # Render the steel blade column by column
        for dx in range(width + 1):
            x = nx + dx
            yt = y_top_map[dx]
            yb = y_bot_map[dx]

            if dx == 0:
                # Razor-sharp 1px piercing point outline
                put_px(img, x, ny, st[0])
                continue

            for y in range(yt, yb + 1):
                if y == yt or y == yb:
                    put_px(img, x, y, st[0])
                elif dx == width:
                    # Front-right wing corner thickness
                    put_px(img, x, y, st[2] if y == yt + 1 else st[1])
                elif dx == width - 1 and y <= yt + 2:
                    # Sheared right heel edge
                    put_px(img, x, y, st[2])
                elif y == yb - 1:
                    # Bright sharpened front cutting edge across the entire front
                    put_px(img, x, y, st[6] if dx <= width - 4 else st[5])
                elif y == yt + 1:
                    # Dark curved forged back spine
                    put_px(img, x, y, st[2] if (4 <= dx <= 11) else st[1])
                elif y == yt + 2 and dx >= 6:
                    # Lower step of dark curved back collar
                    put_px(img, x, y, st[2] if dx >= 11 else st[3])
                elif y == yb - 2 and dx >= 4:
                    # Sharpened front bevel plane
                    put_px(img, x, y, st[5] if dx <= 13 else st[4])
                else:
                    # Broad forged triangular blade flat with diagonal top-left metallic sheen
                    sheen = dx + (y - (ny - 10)) * 2
                    if 13 <= sheen <= 18:
                        put_px(img, x, y, st[5])
                    elif dx <= 14:
                        put_px(img, x, y, st[4])
                    else:
                        put_px(img, x, y, st[3])

            # Add 1px vertical steel plate thickness at right wing corner
            if dx >= width - 2:
                put_px(img, x, yb + 1, st[0])
                if dx == width - 1:
                    put_px(img, x, yb, st[1])

        # Punched 2x2 countersunk plough-bolt hole right through the flat of the blade
        hx0 = nx + hole_dx
        hy0 = ny - 6
        put_px(img, hx0, hy0, dw[0])
        put_px(img, hx0 + 1, hy0, st[0])
        put_px(img, hx0, hy0 + 1, st[0])
        put_px(img, hx0 + 1, hy0 + 1, st[1])
        # Top-left inner shadow & bottom-right countersunk bevel highlight
        put_px(img, hx0 - 1, hy0, st[2])
        put_px(img, hx0 + 2, hy0 + 1, st[5])
        put_px(img, hx0 + 1, hy0 + 2, st[6])

    # Stack three offset triangular curved-back steel ploughshares flat on the pallet:
    # Bottom blade (shifted right & forward on pallet)
    draw_ploughshare(nx=8, ny=24, width=20, hole_dx=15)
    # Middle blade (offset left & mid, exposing bottom blade's point, cutting edge & bolt hole)
    draw_ploughshare(nx=3, ny=19, width=19, hole_dx=14)
    # Top blade (offset center-right & top, exposing middle blade's point, cutting edge & bolt hole)
    draw_ploughshare(nx=6, ny=12, width=20, hole_dx=14)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-shield-boss-nest", (32, 16), draw_shield_boss_nest()),
        ("fa-steel-ploughshare-stack", (32, 32), draw_steel_ploughshare_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()