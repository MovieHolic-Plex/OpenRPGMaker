import os
import sys
from PIL import Image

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


def hex_to_rgba(hex_str: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for cols in RAMPS.values() for rgba in cols
}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def blit_grid(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                put_px(img, x0 + dx, y0 + dy, cmap[ch])


def draw_shell_diving_sled() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wood = RAMPS["wood"]
    steel = RAMPS["steel"]
    straw = RAMPS["straw"]
    cedar = RAMPS["cedar"]
    cream = RAMPS["cream"]
    brick = RAMPS["brick"]
    red = RAMPS["red"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    teal = RAMPS["teal"]
    blue = RAMPS["blue"]
    pink = RAMPS["pink"]
    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]

    # 0. Ground contact shadows (strictly opaque palette shades)
    for x in range(10, 45):
        shade = asphalt[0] if 12 <= x <= 42 else pavement[0]
        put_px(img, x, 29, shade)
    put_px(img, 45, 28, pavement[0])
    for x in range(2, 8):
        put_px(img, x, 29, pavement[0])

    # 1. Back wooden runner (curled scroll tip at front + upturned heel at rear)
    wood_map = {str(i): wood[i] for i in range(len(wood))}
    back_curl = [
        ".0000.",
        "055430",
        "050030",
        "040230",
        "04000.",
        "0440..",
        ".033..",
    ]
    blit_grid(img, 11, 10, back_curl, wood_map)

    back_tail = [
        ".00",
        "030",
        "320",
        ".0.",
    ]
    blit_grid(img, 44, 17, back_tail, wood_map)

    # 2. Low wooden sled platform / slatted deck (top plane + front apron)
    fill_rect(img, 13, 15, 44, 15, wood[0])
    for y in range(15, 24):
        put_px(img, 13, y, wood[0])
    for y in range(16, 24):
        put_px(img, 45, y, wood[0])
    fill_rect(img, 13, 23, 45, 23, wood[0])

    # Top plane lengthwise planks (visible around the basket on left and right)
    for y in (16, 18, 20):
        for x in range(14, 45):
            if x <= 21:
                c = wood[5]
            elif x <= 38:
                c = wood[4]
            else:
                c = wood[3]
            put_px(img, x, y, c)
    for y in (17, 19):
        for x in range(14, 45):
            put_px(img, x, y, wood[2] if x > 14 else wood[3])

    # Top-front plank bevel highlight (y=21) and vertical front apron face (y=22)
    for x in range(14, 45):
        if x <= 23:
            bevel, face = wood[6], wood[4]
        elif x <= 37:
            bevel, face = wood[5], wood[3]
        else:
            bevel, face = wood[4], wood[2]
        put_px(img, x, 21, bevel)
        put_px(img, x, 22, face)

    # Crossbeam cleat joints and steel bolt heads along sled apron
    for bx in (17, 29, 41):
        put_px(img, bx - 1, 22, wood[1])
        put_px(img, bx, 21, wood[3])
        put_px(img, bx, 22, steel[4])
        put_px(img, bx + 1, 22, wood[1])

    # Low wooden retaining cleats cradling the wicker basket corners
    for y in range(18, 21):
        put_px(img, 14, y, wood[5])
        put_px(img, 15, y, wood[1])
        put_px(img, 43, y, wood[1])
        put_px(img, 44, y, wood[3])

    # 3. Wicker basket dark interior cavity & back rim shoulders
    fill_rect(img, 20, 6, 39, 6, straw[0])
    fill_rect(img, 18, 7, 41, 7, straw[0])
    fill_rect(img, 17, 8, 42, 14, straw[0])

    # Back rim peeking behind left/right sides of the shell pile
    put_px(img, 16, 8, straw[0])
    put_px(img, 16, 9, straw[0])
    put_px(img, 17, 8, straw[4])
    put_px(img, 17, 9, straw[3])
    put_px(img, 42, 8, straw[2])
    put_px(img, 42, 9, straw[1])
    put_px(img, 43, 8, straw[0])
    put_px(img, 43, 9, straw[0])

    # 4. Colorful scallop and spiral shells heaped inside the basket
    # Back-right pocket accent: coral-red ribbed shell
    red_map = {str(i): red[i] for i in range(len(red))}
    shell_coral = [
        ".0000.",
        "054240",
        "053230",
        "043220",
        ".0320.",
        "..00..",
    ]
    blit_grid(img, 33, 2, shell_coral, red_map)

    # Shell 1 (Back-Left): wide sunset-orange fan scallop with radiating ribs & hinge ears
    orange_map = {str(i): orange[i] for i in range(len(orange))}
    shell_orange_scallop = [
        "..00000...",
        ".05525500.",
        "0554245440",
        "0443244230",
        ".03423320.",
        "..043320..",
        ".04332340.",
        ".00000000.",
    ]
    blit_grid(img, 17, 2, shell_orange_scallop, orange_map)

    # Shell 3 (Back-Right): cream & terracotta banded pointed spiral conch spire
    conch_map = {str(i): cream[i] for i in range(len(cream))}
    conch_map["B"] = brick[3]
    conch_map["b"] = brick[5]
    shell_cream_conch = [
        "......00.",
        ".....0640",
        "....0B530",
        "...065b20",
        "..0B5430.",
        ".0665b30.",
        "05654230.",
        "0453B20..",
        ".00000...",
    ]
    blit_grid(img, 34, 2, shell_cream_conch, conch_map)

    # Shell 2 (Back-Center): turquoise/teal coiled nautilus spiral shell
    teal_map = {str(i): teal[i] for i in range(len(teal))}
    shell_teal_spiral = [
        "..00000..",
        ".0555430.",
        "054111320",
        "051554120",
        "041514120",
        "042113230",
        ".0344330.",
        "..00000..",
    ]
    blit_grid(img, 26, 1, shell_teal_spiral, teal_map)

    # Shell 4 (Front-Left): rosy coral-pink ribbed fan scallop
    pink_map = {str(i): pink[i] for i in range(len(pink))}
    shell_pink_scallop = [
        "..00000..",
        ".0542540.",
        "055324530",
        "045324320",
        ".0432330.",
        ".0043200.",
        "..00000..",
    ]
    blit_grid(img, 17, 7, shell_pink_scallop, pink_map)

    # Shell 6 (Front-Right): sky-blue ribbed fan scallop tilted outward
    blue_map = {str(i): blue[i] for i in range(len(blue))}
    shell_blue_scallop = [
        "...00000..",
        "..0552540.",
        ".054324530",
        "0443243230",
        "043323320.",
        ".03323200.",
        "..00000...",
    ]
    blit_grid(img, 33, 7, shell_blue_scallop, blue_map)

    # Shell 5 (Front-Center): golden-amber coiled turban spiral shell
    yellow_map = {str(i): yellow[i] for i in range(len(yellow))}
    shell_gold_spiral = [
        "..00000..",
        ".0555430.",
        "054111320",
        "051554120",
        "041514120",
        "044311220",
        ".0343320.",
        "..00000..",
    ]
    blit_grid(img, 25, 6, shell_gold_spiral, yellow_map)

    # 5. Wicker basket handles, braided front collar, and woven body
    straw_map = {str(i): straw[i] for i in range(len(straw))}
    left_handle = [
        ".00",
        "054",
        "040",
        ".00",
    ]
    right_handle = [
        "00.",
        "230",
        "020",
        "00.",
    ]
    blit_grid(img, 14, 10, left_handle, straw_map)
    blit_grid(img, 43, 10, right_handle, straw_map)

    # Curved rim shoulders meeting handles
    put_px(img, 16, 11, straw[0])
    put_px(img, 17, 11, straw[0])
    put_px(img, 16, 12, straw[5])
    put_px(img, 17, 12, straw[4])
    put_px(img, 18, 12, straw[0])
    put_px(img, 16, 13, straw[0])
    put_px(img, 17, 13, straw[5])
    put_px(img, 18, 13, straw[4])

    put_px(img, 42, 11, straw[0])
    put_px(img, 43, 11, straw[0])
    put_px(img, 41, 12, straw[0])
    put_px(img, 42, 12, straw[3])
    put_px(img, 43, 12, straw[2])
    put_px(img, 41, 13, straw[3])
    put_px(img, 42, 13, straw[2])
    put_px(img, 43, 13, straw[0])

    # Front rim top outline (y=13)
    fill_rect(img, 19, 13, 40, 13, straw[0])

    # 2px thick diagonal braided rim collar (y=14..15)
    for y in (14, 15):
        put_px(img, 16, y, straw[0])
        put_px(img, 43, y, straw[0])
        for x in range(17, 43):
            phase = (x + (y - 14)) % 3
            if x <= 25:
                hi, mid, lo = straw[5], straw[4], straw[2]
            elif x <= 35:
                hi, mid, lo = straw[4], straw[3], straw[1]
            else:
                hi, mid, lo = straw[3], straw[2], straw[1]
            if y == 15:
                hi, mid = mid, (straw[3] if x <= 25 else straw[2])
            c = hi if phase == 0 else (mid if phase == 1 else lo)
            put_px(img, x, y, c)

    # Under-rim overhang crease (y=16)
    put_px(img, 16, 16, straw[0])
    put_px(img, 43, 16, straw[0])
    for x in range(17, 43):
        put_px(img, x, 16, straw[1] if x % 2 == 0 else cedar[2])

    # Woven wicker front face (y=17..20) + bottom outline (y=21)
    row_spans = {
        17: (16, 43),
        18: (16, 43),
        19: (17, 42),
        20: (18, 41),
    }
    for y, (lx, rx) in row_spans.items():
        put_px(img, lx, y, straw[0])
        put_px(img, rx, y, straw[0])
        for x in range(lx + 1, rx):
            p = (x + (y % 2) * 2) % 4
            if x <= 25:
                c_hi, c_mid, c_lo = straw[5], straw[4], straw[1]
            elif x <= 35:
                c_hi, c_mid, c_lo = straw[4], straw[3], straw[1]
            else:
                c_hi, c_mid, c_lo = straw[3], straw[2], straw[0]
            if y == 20:
                c_hi, c_mid = c_mid, (straw[2] if x <= 35 else straw[1])
            c = c_hi if p == 1 else (c_mid if p in (0, 2) else c_lo)
            put_px(img, x, y, c)

    fill_rect(img, 19, 21, 40, 21, straw[0])
    put_px(img, 18, 21, wood[1])
    put_px(img, 41, 21, wood[1])

    # 6. Front wooden sled runner, stanchion posts, open windows & curled front tip
    for sx, shade in ((17, wood[4]), (29, wood[4]), (41, wood[3])):
        for y in (24, 25):
            put_px(img, sx - 1, y, wood[0])
            put_px(img, sx, y, shade)
            put_px(img, sx + 1, y, wood[0])

    # Horizontal runner blade (y=26..28)
    for x in range(13, 45):
        put_px(img, x, 26, wood[0])
        if x <= 24:
            core = wood[5]
        elif x <= 37:
            core = wood[4]
        else:
            core = wood[3]
        put_px(img, x, 27, core)
        put_px(img, x, 28, wood[0])

    # Smooth stanchion-to-runner mortise joints
    put_px(img, 17, 26, wood[3])
    put_px(img, 29, 26, wood[3])
    put_px(img, 41, 26, wood[2])

    # Rear upturned heel of front runner
    put_px(img, 45, 25, wood[0])
    put_px(img, 45, 26, wood[3])
    put_px(img, 45, 27, wood[0])
    for y in range(24, 27):
        put_px(img, 46, y, wood[0])

    # Prominent curled scroll tip on front runner (x=8..13, y=15..28)
    front_curl = [
        ".0000.",
        "066540",
        "060040",
        "060340",
        "06000.",
        "060...",
        "060...",
        "060...",
        "060...",
        "0540..",
        "05500.",
        ".05540",
        "..0555",
        "...000",
    ]
    blit_grid(img, 8, 15, front_curl, wood_map)

    # 7. Twisted hemp tow rope at the front (V-bridle attached to runners + ground loop)
    cream_map = {str(i): cream[i] for i in range(len(cream))}
    cream_map["s"] = pavement[0]

    # Upper bridle strand tied to back runner neck (x=11..12, y=14) down to knot (x=6, y=22)
    put_px(img, 11, 14, cream[4])
    put_px(img, 12, 14, cream[3])
    upper_bridle = [
        "..0430",
        ".0530.",
        "0420..",
        "050...",
        "030...",
        "050...",
        "030...",
    ]
    blit_grid(img, 5, 15, upper_bridle, cream_map)

    # Lower lashing around front runner stem + resting pull-loop coil on the ground
    ground_rope = [
        "....054452",
        "...0430...",
        "..00500...",
        ".05430....",
        "0500040...",
        "04534320..",
        ".0000000..",
        ".ssssss...",
    ]
    blit_grid(img, 1, 22, ground_rope, cream_map)

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_shell_diving_sled()
    verify_sprite(sprite, (48, 32))

    out_path = os.path.join(out_dir, "fa-shell-diving-sled.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()