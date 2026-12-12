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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def set_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, col)


def in_barrel(x: int, y: int) -> bool:
    dx = abs(x - 13)
    if dx <= 5:
        return 5 <= y <= 23
    if dx <= 8:
        return 6 <= y <= 22
    if dx == 9:
        return 7 <= y <= 21
    if dx == 10:
        return 9 <= y <= 19
    return False


def draw_ballot_drum() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    darkwood = RAMP["darkwood"]
    steel = RAMP["steel"]
    copper = RAMP["orange"]
    asphalt = RAMP["asphalt"]
    ink = RAMP["ink"]

    # 1. Ground contact shadow (opaque dark ramp shades under stand feet and suspended barrel)
    # Shadow under left squat foot
    set_px(img, 0, 27, asphalt[1])
    set_px(img, 8, 27, asphalt[0])
    set_px(img, 1, 28, asphalt[1])
    fill_rect(img, 2, 28, 7, 28, asphalt[0])
    set_px(img, 8, 28, asphalt[1])

    # Shadow under right squat foot
    set_px(img, 18, 27, asphalt[0])
    set_px(img, 26, 27, asphalt[1])
    set_px(img, 18, 28, asphalt[1])
    fill_rect(img, 19, 28, 24, 28, asphalt[0])
    set_px(img, 25, 28, asphalt[1])

    # Soft shadow cast beneath the raised barrel belly between the two legs
    fill_rect(img, 7, 24, 19, 25, asphalt[0])
    fill_rect(img, 8, 26, 18, 26, asphalt[1])

    # 2. Round horizontal wooden barrel body (3/4 top-down view, plain horizontal staves)
    for y in range(5, 24):
        for x in range(3, 24):
            if not in_barrel(x, y):
                continue

            is_outline = (
                not in_barrel(x - 1, y)
                or not in_barrel(x + 1, y)
                or not in_barrel(x, y - 1)
                or not in_barrel(x, y + 1)
            )
            if is_outline:
                set_px(img, x, y, wood[0])
                continue

            dx = abs(x - 13)
            curve = 1 if dx >= 6 else 0

            # Cylindrical top-left lighting across horizontal barrel staves
            # Top plane occupies roughly y = 6..11 (~35% of barrel height), front curves down y = 12..22
            if y <= 6 + curve:
                # Far back-top curving stave
                shade = 5 if x <= 15 else 4
                col = wood[shade]
            elif y == 7 + curve:
                # Upper top-plane stave seam (subtle warm groove)
                shade = 4 if x <= 15 else 3
                col = wood[shade]
            elif y <= 11:
                # Main upward-facing top crown stave catching top-left light
                if x <= 13 and y <= 10:
                    col = cedar[5]
                elif x <= 17:
                    col = wood[6]
                else:
                    col = wood[5]
            elif y == 12:
                # Equatorial stave seam dividing top plane from curved front face
                shade = 3 if x <= 14 else 2
                col = wood[shade]
            elif y == 13:
                # Upper lip of front stave catching downward highlight
                if x <= 13:
                    col = wood[5]
                elif x <= 18:
                    col = wood[4]
                else:
                    col = wood[3]
            elif y <= 16 - curve:
                # Smooth mid-front wooden stave (completely plain, zero openings)
                if x <= 12:
                    col = wood[4]
                elif x <= 17:
                    col = wood[3]
                else:
                    col = wood[2]
                # Subtle horizontal wood grain highlight on top-left front stave
                if y == 14 and 9 <= x <= 11:
                    col = wood[5]
            elif y == 17 - curve:
                # Lower front stave seam bowing downward with barrel bulge
                shade = 2 if x <= 13 else 1
                col = wood[shade]
            elif y <= 19:
                # Lower curving stave rolling into shadow
                if y == 18 and 8 <= x <= 11:
                    col = wood[3]
                elif x <= 13:
                    col = wood[2]
                else:
                    col = wood[1]
            else:
                # Deep underside belly stave
                col = wood[1] if x <= 16 else wood[0]

            set_px(img, x, y, col)

    # 3. Two curved vertical steel barrel hoops near left and right ends
    for y in range(5, 24):
        # Left hoop bows slightly left around the rounded mid-section
        lh_x0, lh_x1 = (6, 7) if 10 <= y <= 18 else (7, 8)
        for idx, hx in enumerate((lh_x0, lh_x1)):
            if not in_barrel(hx, y):
                continue
            is_edge = not in_barrel(hx, y - 1) or not in_barrel(hx, y + 1)
            if is_edge:
                set_px(img, hx, y, steel[0])
            else:
                if y <= 7:
                    s = 5 - idx
                elif y <= 10:
                    s = 6 - idx
                elif y <= 13:
                    s = 4 - idx
                elif y <= 17:
                    s = 3 - idx
                elif y <= 20:
                    s = 2 - idx
                else:
                    s = 1 - idx
                set_px(img, hx, y, steel[max(0, s)])

        # Subtle ambient occlusion shadow on wood immediately right of left hoop
        ao_lx = lh_x1 + 1
        if in_barrel(ao_lx, y) and in_barrel(ao_lx, y - 1) and in_barrel(ao_lx, y + 1):
            cur = img.getpixel((ao_lx, y))
            if cur in wood:
                wi = wood.index(cur)
                set_px(img, ao_lx, y, wood[max(1, wi - 1)])
            elif cur == cedar[5]:
                set_px(img, ao_lx, y, wood[5])

        # Right hoop bows slightly right around the rounded mid-section
        rh_x0, rh_x1 = (19, 20) if 10 <= y <= 18 else (18, 19)
        for idx, hx in enumerate((rh_x0, rh_x1)):
            if not in_barrel(hx, y):
                continue
            is_edge = not in_barrel(hx, y - 1) or not in_barrel(hx, y + 1)
            if is_edge:
                set_px(img, hx, y, steel[0])
            else:
                if y <= 7:
                    s = 4 - idx
                elif y <= 10:
                    s = 5 - idx
                elif y <= 13:
                    s = 3 - idx
                elif y <= 17:
                    s = 2 - idx
                else:
                    s = 1 - idx
                set_px(img, hx, y, steel[max(0, s)])

        # Subtle ambient occlusion shadow on wood immediately left of right hoop on lower curve
        ao_rx = rh_x0 - 1
        if y >= 14 and in_barrel(ao_rx, y) and in_barrel(ao_rx, y - 1) and in_barrel(ao_rx, y + 1):
            cur = img.getpixel((ao_rx, y))
            if cur in wood:
                wi = wood.index(cur)
                set_px(img, ao_rx, y, wood[max(1, wi - 1)])

    # 4. Small copper ballot slot bezel mounted on the top plane of the barrel (x=10..16, y=7..10)
    # Top/back bezel edge
    set_px(img, 10, 7, copper[1])
    fill_rect(img, 11, 7, 14, 7, copper[4])
    set_px(img, 15, 7, copper[3])
    set_px(img, 16, 7, copper[0])

    # Crisp dark ballot drop slot (5px x 1px) inside copper frame
    set_px(img, 10, 8, copper[3])
    fill_rect(img, 11, 8, 15, 8, ink[0])
    set_px(img, 16, 8, copper[0])

    # Inner lower copper lip catching top-left light
    set_px(img, 10, 9, copper[2])
    fill_rect(img, 11, 9, 13, 9, copper[5])
    fill_rect(img, 14, 9, 15, 9, copper[4])
    set_px(img, 16, 9, copper[0])

    # Dark copper front outline of plate resting on top wood stave
    fill_rect(img, 10, 10, 16, 10, copper[0])

    # 5. Two-legged darkwood trestle stand with squat 3/4 top-down feet
    # Left upright post (x=2..5, y=15..22)
    for y in range(15, 23):
        set_px(img, 2, y, darkwood[0])
        set_px(img, 3, y, darkwood[5] if y <= 18 else darkwood[4])
        set_px(img, 4, y, darkwood[3] if y <= 19 else darkwood[2])
        set_px(img, 5, y, darkwood[0])

    # Left squat foot (x=1..7, y=23..27) showing 3/4 top surface and front thickness
    set_px(img, 2, 23, darkwood[0])
    set_px(img, 3, 23, darkwood[4])
    set_px(img, 4, 23, darkwood[3])
    fill_rect(img, 5, 23, 6, 23, darkwood[0])

    set_px(img, 1, 24, darkwood[0])
    fill_rect(img, 2, 24, 4, 24, darkwood[5])
    fill_rect(img, 5, 24, 6, 24, darkwood[4])
    set_px(img, 7, 24, darkwood[0])

    set_px(img, 1, 25, darkwood[0])
    fill_rect(img, 2, 25, 3, 25, darkwood[4])
    fill_rect(img, 4, 25, 5, 25, darkwood[3])
    set_px(img, 6, 25, darkwood[2])
    set_px(img, 7, 25, darkwood[0])

    set_px(img, 1, 26, darkwood[0])
    fill_rect(img, 2, 26, 3, 26, darkwood[2])
    fill_rect(img, 4, 26, 6, 26, darkwood[1])
    set_px(img, 7, 26, darkwood[0])

    fill_rect(img, 1, 27, 7, 27, darkwood[0])

    # Right upright post (x=21..24, y=15..22)
    for y in range(15, 23):
        set_px(img, 21, y, darkwood[0])
        set_px(img, 22, y, darkwood[4] if y <= 18 else darkwood[3])
        set_px(img, 23, y, darkwood[2] if y <= 19 else darkwood[1])
        set_px(img, 24, y, darkwood[0])

    # Right squat foot (x=19..25, y=23..27) shaded slightly darker than left foot
    fill_rect(img, 20, 23, 21, 23, darkwood[0])
    set_px(img, 22, 23, darkwood[3])
    set_px(img, 23, 23, darkwood[2])
    set_px(img, 24, 23, darkwood[0])

    set_px(img, 19, 24, darkwood[0])
    fill_rect(img, 20, 24, 22, 24, darkwood[4])
    fill_rect(img, 23, 24, 24, 24, darkwood[3])
    set_px(img, 25, 24, darkwood[0])

    set_px(img, 19, 25, darkwood[0])
    fill_rect(img, 20, 25, 21, 25, darkwood[3])
    fill_rect(img, 22, 25, 23, 25, darkwood[2])
    set_px(img, 24, 25, darkwood[1])
    set_px(img, 25, 25, darkwood[0])

    set_px(img, 19, 26, darkwood[0])
    fill_rect(img, 20, 26, 21, 26, darkwood[2])
    fill_rect(img, 22, 26, 24, 26, darkwood[1])
    set_px(img, 25, 26, darkwood[0])

    fill_rect(img, 19, 27, 25, 27, darkwood[0])

    # 6. Iron axle bearing blocks and hand crank on the right end
    # Left axle bearing cap (x=1..5, y=12..15)
    fill_rect(img, 2, 12, 4, 12, steel[0])
    set_px(img, 1, 13, steel[0])
    set_px(img, 2, 13, steel[6])
    fill_rect(img, 3, 13, 4, 13, steel[5])
    set_px(img, 5, 13, steel[0])
    set_px(img, 1, 14, steel[0])
    set_px(img, 2, 14, steel[4])
    fill_rect(img, 3, 14, 4, 14, steel[3])
    set_px(img, 5, 14, steel[0])
    fill_rect(img, 2, 15, 5, 15, steel[0])

    # Right axle bearing cap (x=21..24, y=12..15)
    fill_rect(img, 22, 12, 24, 12, steel[0])
    set_px(img, 21, 13, steel[0])
    fill_rect(img, 22, 13, 23, 13, steel[4])
    set_px(img, 24, 13, steel[3])
    set_px(img, 21, 14, steel[0])
    fill_rect(img, 22, 14, 23, 14, steel[2])
    set_px(img, 24, 14, steel[1])
    fill_rect(img, 21, 15, 24, 15, steel[0])

    # Horizontal axle shaft emerging right into crank elbow (x=25..27, y=12..15)
    set_px(img, 25, 12, steel[0])
    set_px(img, 25, 13, steel[4])
    set_px(img, 26, 13, steel[3])
    set_px(img, 27, 13, steel[0])
    set_px(img, 25, 14, steel[2])
    set_px(img, 26, 14, steel[1])
    set_px(img, 27, 14, steel[0])
    fill_rect(img, 25, 15, 27, 15, steel[0])

    # Vertical steel crank throw arm rising into clear space (x=25..27, y=5..12)
    set_px(img, 26, 5, steel[0])
    for y in range(6, 13):
        set_px(img, 25, y, steel[0])
        if y <= 7:
            core = steel[5]
        elif y <= 10:
            core = steel[4]
        else:
            core = steel[3]
        set_px(img, 26, y, core)
        if y >= 9:
            set_px(img, 27, y, steel[0])

    # Turned wooden crank handle grip jutting right at top of crank arm (x=27..30, y=5..8)
    fill_rect(img, 27, 5, 30, 5, wood[0])
    fill_rect(img, 27, 6, 28, 6, cedar[5])
    set_px(img, 29, 6, wood[6])
    set_px(img, 30, 6, wood[0])
    fill_rect(img, 27, 7, 28, 7, wood[4])
    set_px(img, 29, 7, wood[3])
    set_px(img, 30, 7, wood[0])
    fill_rect(img, 27, 8, 30, 8, wood[0])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-dwarven-guild-ballot-drum"
    img = draw_ballot_drum()
    verify_sprite(img, (32, 32))

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()