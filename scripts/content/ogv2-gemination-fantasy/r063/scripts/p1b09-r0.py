import math
import os
import pathlib
import random
import sys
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def render_grid(rows: list[str], legend: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} has length {len(row)}, expected {w}")
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), legend[ch])
    return img


def draw_strawberry(
    img: Image.Image,
    bx: int,
    by: int,
    cap_side: str = "left",
) -> None:
    r = PAL["red"]
    f = PAL["foliage"]
    seed = PAL["yellow"][5]

    # 6x5 plump berry stamp with dark red outline, top-left specular, seeds, and leafy calyx
    pattern = [
        ".oooo.",
        "o4543o",
        "o4s32o",
        "o33s1o",
        ".oooo.",
    ]
    rmap = {
        "o": r[0],
        "1": r[1],
        "2": r[2],
        "3": r[3],
        "4": r[4],
        "5": r[5],
        "s": seed,
    }
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, bx + dx, by + dy, rmap[ch])

    if cap_side == "left":
        put(img, bx, by, f[0])
        put(img, bx + 1, by, f[5])
        put(img, bx, by + 1, f[6])
        put(img, bx + 1, by + 1, f[4])
        put(img, bx, by + 2, f[3])
        put(img, bx - 1, by + 1, f[0])
    elif cap_side == "top":
        put(img, bx + 1, by - 1, f[0])
        put(img, bx + 2, by - 1, f[5])
        put(img, bx + 3, by - 1, f[4])
        put(img, bx + 4, by - 1, f[0])
        put(img, bx + 2, by, f[6])
        put(img, bx + 3, by, f[3])
    else:
        put(img, bx + 4, by, f[5])
        put(img, bx + 5, by, f[0])
        put(img, bx + 4, by + 1, f[4])
        put(img, bx + 5, by + 1, f[3])
        put(img, bx + 6, by + 1, f[0])


def draw_rhubarb_stalk(
    img: Image.Image,
    x0: int,
    x1: int,
    y_left: float,
    y_right: float,
    with_leaf_stub: bool = False,
) -> None:
    mp = PAL["maple"]
    pk = PAL["pink"]
    rd = PAL["red"]
    cr = PAL["cream"]
    ms = PAL["moss"]
    fl = PAL["foliage"]

    span = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        t = (x - x0) / span
        yc = int(round(y_left + (y_right - y_left) * t))

        if x == x0:
            # Left outline around pale cut stalk face
            put(img, x, yc - 1, mp[0])
            put(img, x, yc, mp[0])
            put(img, x, yc + 1, mp[0])
            put(img, x, yc + 2, mp[0])
        elif x == x0 + 1:
            # D-shaped pale cut end of rhubarb stalk
            put(img, x, yc - 1, mp[0])
            put(img, x, yc, cr[5])
            put(img, x, yc + 1, pk[5])
            put(img, x, yc + 2, mp[0])
        elif x == x0 + 2:
            put(img, x, yc - 1, mp[0])
            put(img, x, yc, pk[5])
            put(img, x, yc + 1, pk[4])
            put(img, x, yc + 2, mp[0])
        else:
            # Broad ridged ruby-pink rhubarb stalk body
            near_leaf = x >= x1 - 2
            top_col = ms[4] if (near_leaf and with_leaf_stub) else (pk[4] if t < 0.65 else rd[4])
            mid_col = fl[3] if (near_leaf and with_leaf_stub) else (rd[3] if (x % 4 != 0) else mp[4])
            bot_col = mp[2] if t < 0.7 else mp[1]

            put(img, x, yc - 1, mp[0])
            put(img, x, yc, top_col)
            put(img, x, yc + 1, mid_col)
            put(img, x, yc + 2, bot_col)
            put(img, x, yc + 3, mp[0])

    if with_leaf_stub:
        yc_end = int(round(y_right))
        # Trimmed crinkled dark-green rhubarb leaf collar at inner stalk end
        leaf_pts = [
            (x1 + 1, yc_end - 2, fl[0]),
            (x1 + 2, yc_end - 2, fl[0]),
            (x1, yc_end - 1, fl[0]),
            (x1 + 1, yc_end - 1, fl[5]),
            (x1 + 2, yc_end - 1, fl[4]),
            (x1 + 3, yc_end - 1, fl[0]),
            (x1 + 1, yc_end, fl[4]),
            (x1 + 2, yc_end, fl[2]),
            (x1 + 3, yc_end, fl[0]),
            (x1 + 1, yc_end + 1, fl[0]),
            (x1 + 2, yc_end + 1, fl[0]),
        ]
        for lx, ly, col in leaf_pts:
            put(img, lx, ly, col)


def make_strawberry_rhubarb_trug() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    red = PAL["red"]

    def y_back(x: int) -> int:
        u = (x - 24.5) / 20.5
        return int(round(9.0 + 4.0 * (u * u)))

    def y_front(x: int) -> int:
        u = (x - 24.5) / 20.5
        return int(round(20.0 - 6.0 * (u * u)))

    def y_bot(x: int) -> int:
        u = (x - 24.5) / 20.5
        return int(round(27.0 - 11.0 * (u * u)))

    # 1. Soft opaque contact shadow under trug belly and base cleats
    draw.rectangle([10, 28, 39, 29], fill=ink[1])
    draw.rectangle([12, 28, 37, 29], fill=ink[0])
    draw.rectangle([12, 30, 37, 30], fill=ink[1])
    draw.rectangle([13, 29, 17, 30], fill=ink[0])
    draw.rectangle([32, 29, 36, 30], fill=ink[0])
    for sx in (8, 9, 40, 41):
        put(img, sx, 27, ink[1])

    # 2. Back handle post rising from back rim
    for y in range(3, 11):
        put(img, 19, y, wood[0])
        put(img, 20, y, cedar[3])
        put(img, 21, y, wood[0])

    # 3. Trug interior dark wood cavity and bent-wood back rim
    for x in range(4, 46):
        yb = y_back(x)
        yf = y_front(x)
        for y in range(yb + 1, yf + 1):
            put(img, x, y, dwood[1] if x > 24 else wood[1])
        put(img, x, yb, cedar[0])
        if 4 < x < 45:
            rim_col = cedar[5] if x < 23 else (cedar[4] if x < 35 else cedar[3])
            put(img, x, yb + 1, rim_col)
            put(img, x, yb + 2, wood[1])
        else:
            put(img, x, yb + 1, cedar[0])

    # 4. Broad red rhubarb stalks laid across the left end of the trug
    draw_rhubarb_stalk(img, 3, 20, 10.0, 9.0, with_leaf_stub=True)
    draw_rhubarb_stalk(img, 1, 21, 12.0, 11.5, with_leaf_stub=False)
    draw_rhubarb_stalk(img, 1, 22, 14.5, 14.5, with_leaf_stub=False)
    draw_rhubarb_stalk(img, 3, 21, 17.0, 17.5, with_leaf_stub=False)

    # 5. Mound of plump strawberries beneath the high central handle and right half
    berries = [
        (21, 8, "left"),
        (26, 7, "top"),
        (31, 8, "left"),
        (36, 9, "top"),
        (18, 11, "left"),
        (23, 11, "top"),
        (29, 11, "left"),
        (34, 12, "right"),
        (39, 12, "top"),
        (19, 15, "left"),
        (24, 15, "left"),
        (30, 15, "top"),
        (35, 15, "right"),
    ]
    for bx, by, cside in berries:
        draw_strawberry(img, bx, by, cap_side=cside)

    # 6. Transverse wooden rocker cleats under the shallow split-wood belly
    for cx in (13, 33):
        for dy in range(25, 29):
            put(img, cx, dy, wood[0])
            put(img, cx + 1, dy, wood[4] if cx < 24 else wood[3])
            put(img, cx + 2, dy, wood[2] if cx < 24 else wood[1])
            put(img, cx + 3, dy, wood[0])
        for dx in range(4):
            put(img, cx + dx, 28, wood[0])

    # 7. Shallow split-wood clinker front hull and front bent-wood rim
    for x in range(4, 46):
        yf = y_front(x)
        ybt = y_bot(x)
        u = (x - 24.5) / 20.5

        if x in (4, 45):
            for y in range(y_back(x), ybt + 1):
                put(img, x, y, wood[0])
            continue

        # Front bent-wood rim band
        put(img, x, yf, cedar[0])
        rim_top = cedar[6] if u < -0.1 else (cedar[5] if u < 0.45 else cedar[4])
        rim_lip = cedar[3] if u < -0.1 else (cedar[2] if u < 0.45 else cedar[1])
        put(img, x, yf + 1, rim_top)
        if yf + 2 < ybt:
            put(img, x, yf + 2, rim_lip)

        # Clinker split-wood overlapping slats
        for y in range(yf + 3, ybt):
            rel = y - (yf + 3)
            if rel in (1, 3):
                # Clinker slat overlap seam
                scol = wood[2] if u < 0.1 else wood[1]
            elif rel in (2, 4):
                # Lit top edge of lower split-wood slat
                scol = wood[6] if u < -0.15 else (wood[5] if u < 0.35 else wood[3])
            else:
                scol = wood[5] if u < -0.15 else (wood[4] if u < 0.35 else wood[2])

            if (x + y) % 7 == 0 and rel not in (1, 3):
                # Subtle natural wood grain streak
                scol = wood[4] if u < 0.0 else wood[2]
            put(img, x, y, scol)

        # Hull bottom dark wood outline
        put(img, x, ybt, wood[0])

    # Small metal tacks along the bent-wood rim
    for tx in (10, 17, 32, 39):
        ty = y_front(tx) + 1
        put(img, tx, ty, steel[5])
        put(img, tx, ty + 1, steel[1])

    # 8. Re-project left overhanging rhubarb ends resting on top of the left trug rim
    draw_rhubarb_stalk(img, 1, 7, 12.0, 11.8, with_leaf_stub=False)
    draw_rhubarb_stalk(img, 1, 8, 14.5, 14.5, with_leaf_stub=False)
    for sx in (4, 5, 6):
        put(img, sx, 18, wood[1])

    # 9. High central handle arch spanning over the strawberry mound + front strap
    # Top arch grip (y=1..3, x=19..27)
    for x in range(20, 26):
        put(img, x, 1, wood[0])
    arch_row2 = [
        (19, wood[0]), (20, cedar[6]), (21, cedar[6]), (22, cedar[6]),
        (23, cedar[5]), (24, cedar[5]), (25, cedar[4]), (26, wood[0]),
    ]
    for ax, col in arch_row2:
        put(img, ax, 2, col)

    arch_row3 = [
        (19, wood[0]), (20, cedar[4]), (21, cedar[3]), (22, wood[0]),
        (23, wood[0]), (24, cedar[5]), (25, cedar[4]), (26, cedar[3]), (27, wood[0]),
    ]
    for ax, col in arch_row3:
        put(img, ax, 3, col)

    # Front handle post descending in front of strawberries and fastening onto front hull
    for y in range(4, 27):
        put(img, 24, y, wood[0])
        if y in (20, 21):
            put(img, 25, y, cedar[6])
            put(img, 26, y, cedar[4])
        elif y < 20:
            put(img, 25, y, cedar[5])
            put(img, 26, y, cedar[3])
        else:
            put(img, 25, y, cedar[4])
            put(img, 26, y, cedar[2])
        put(img, 27, y, wood[0])

        # Cast shadow to right of front handle post
        if 9 <= y <= 19:
            put(img, 28, y, red[0])
        elif 21 <= y <= 26:
            put(img, 28, y, wood[1])

    for ax in range(24, 28):
        put(img, ax, 26, wood[0])

    # Steel rivets fastening handle strap to front rim and lower hull
    put(img, 25, 21, steel[5])
    put(img, 26, 21, steel[2])
    put(img, 25, 24, steel[5])
    put(img, 26, 24, steel[2])

    return img


def make_peach_pit_sapling() -> Image.Image:
    legend = {
        "f": PAL["foliage"][0],
        "g": PAL["foliage"][2],
        "h": PAL["foliage"][3],
        "j": PAL["foliage"][4],
        "k": PAL["foliage"][5],
        "l": PAL["foliage"][6],
        "p": PAL["pink"][0],
        "q": PAL["pink"][1],
        "r": PAL["pink"][2],
        "t": PAL["pink"][3],
        "u": PAL["pink"][4],
        "v": PAL["pink"][5],
        "c": PAL["cha"][0],
        "d": PAL["cha"][1],
        "e": PAL["cha"][2],
        "m": PAL["cha"][3],
        "n": PAL["cha"][4],
        "o": PAL["cha"][5],
        "w": PAL["cha"][6],
        "y": PAL["cream"][3],
        "z": PAL["cream"][5],
        "s": PAL["soil"][0],
        "1": PAL["soil"][1],
        "2": PAL["soil"][2],
        "3": PAL["soil"][3],
        "4": PAL["soil"][4],
        "i": PAL["ink"][0],
    }

    rows = [
        "................",
        ".......pp.......",
        "......pvtp......",
        "...ff.purp......",
        "..flkfpqrp......",
        ".flkljfurpfff...",
        ".fkjlhputfkkjf..",
        "fkjhgfputjklhjf.",
        "fkhgf.purfgjkhgf",
        "ff...pvqp..fghgf",
        ".....purp...ffhf",
        ".....pvqp.....ff",
        ".....pvrp.......",
        "...cccputpccc...",
        "..cwocvutpconc..",
        "..cwndzutydomc..",
        "..cwondzycenmc..",
        "..cowoncdmonmc..",
        "..codwocdnemec..",
        ".scowdocndomecs.",
        "s3conodcmnomec2s",
        "s43codocndmec32s",
        "s343concdmec421s",
        "s234ccnc43cc321s",
        "s23342s33243211s",
        "s12323234221211s",
        ".s122123221211s.",
        ".is1121211211si.",
        "..iss111111ssi..",
        "....issssssi....",
        ".....iiiiii.....",
        "................",
    ]
    return render_grid(rows, legend)


def make_pressed_straw_plant_collar() -> Image.Image:
    legend = {
        "f": PAL["foliage"][0],
        "d": PAL["foliage"][1],
        "g": PAL["foliage"][2],
        "h": PAL["foliage"][3],
        "j": PAL["foliage"][4],
        "k": PAL["foliage"][5],
        "l": PAL["foliage"][6],
        "m": PAL["moss"][5],
        "w": PAL["straw"][0],
        "v": PAL["straw"][1],
        "u": PAL["straw"][2],
        "1": PAL["yellow"][1],
        "2": PAL["yellow"][2],
        "3": PAL["yellow"][3],
        "4": PAL["yellow"][4],
        "5": PAL["yellow"][5],
        "b": PAL["wood"][0],
        "n": PAL["wood"][2],
        "o": PAL["wood"][4],
        "p": PAL["cedar"][5],
        "i": PAL["ink"][0],
    }

    rows = [
        ".........fffff..ffffff..........",
        ".......ffmlkklffmlkkllff........",
        ".....ffmlkjjkhdgjkkjkkjlff......",
        "...wwfmkjhhgklmmlkjhghjkjhfww...",
        "..w45flkjhgjmllkklmjgdjkkljf3w..",
        ".w454fkjhgdhkjhddjklhgdjkkjf32w.",
        ".bpo3fmlkjghkjdghklkhgdjklkfopb.",
        ".w454flkkjhhklmmlkjhghjklkhf32w.",
        ".w3543fghklkjjkllkjhhjkkhgf431w.",
        ".w245p4fffhklmmllklfffff34p321w.",
        "..w23o454pflmkjhjklfw3p432o21w..",
        "..w13n343ofkmlkklmkfw2o3u2n1vw..",
        "...w1b2u3n2fhmmlkgfw21n2u1bvw...",
        "...iwv122b12ffffffw112b1uvvwi...",
        "....iiwwwwwwwwwwwwwwwwwwwwii....",
        ".......iiiiiiiiiiiiiiiiii.......",
    ]
    return render_grid(rows, legend)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1337)
    _ = math.pi  # keep math deterministically available

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-strawberry-rhubarb-trug", (48, 32), make_strawberry_rhubarb_trug()),
        ("fa-peach-pit-sapling", (16, 32), make_peach_pit_sapling()),
        ("fa-pressed-straw-plant-collar", (32, 16), make_pressed_straw_plant_collar()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()