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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Palette violation RGB ({r}, {g}, {b}) at ({x}, {y})")


def draw_shell_book_cradle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = RAMPS["wood"]
    cream = RAMPS["cream"]
    red = RAMPS["red"]
    yellow = RAMPS["yellow"]
    ink = RAMPS["ink"]
    asphalt = RAMPS["asphalt"]

    def put(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col

    # 1. Soft opaque contact shadow directly under the bottom V-hinge (biased slightly bottom-right)
    for x in range(10, 23):
        if x in (10, 21, 22):
            put(x, 28, asphalt[1])
        elif x in (11, 12):
            put(x, 28, asphalt[0])
        elif x in (19, 20):
            put(x, 28, ink[0])

    for x in range(11, 22):
        if x in (11, 12, 20, 21):
            put(x, 29, asphalt[1])
        else:
            put(x, 29, ink[0])

    for x in range(13, 21):
        if x in (13, 14, 19, 20):
            put(x, 30, asphalt[1])
        else:
            put(x, 30, asphalt[0])

    # Low V-slope vertical rise from center hinge (d = 0..14)
    v_rise = [0, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5]

    # Gentle rounded 2-lobe scallop curve along each board's top edge (d = 0..13)
    # Broad flat crests and 2px-wide rounded valleys prevent any spiky silhouette
    y_top_scallop = [7, 6, 5, 5, 5, 6, 6, 5, 4, 4, 4, 4, 5, 6]

    # 2. Upper/inner flat smooth surfaces of left (x=1..15) and right (x=16..30) walnut boards
    for x in range(1, 31):
        is_left = x <= 15
        d = (15 - x) if is_left else (x - 16)
        y_front_top = 24 - v_rise[d]

        if d == 14:
            # Subtle 1px 3/4 perspective widening on lower half of outer side edges
            for y in range(13, y_front_top):
                put(x, y, wood[0])
            continue

        yt = y_top_scallop[d]
        for y in range(yt, y_front_top):
            if d == 13 and y <= 12:
                put(x, y, wood[0])
            elif y == yt:
                put(x, y, wood[0])
            elif y == yt + 1:
                # Top-edge thickness bevel catching top-left light
                if is_left:
                    if d == 0:
                        put(x, y, wood[3])
                    elif d in (2, 3, 4, 8, 9, 10, 11):
                        put(x, y, wood[6])
                    else:
                        put(x, y, wood[5])
                else:
                    if d == 0:
                        put(x, y, wood[2])
                    elif d in (2, 3, 4, 7, 8, 9, 10):
                        put(x, y, wood[5])
                    else:
                        put(x, y, wood[4])
            else:
                # Smooth flat board interior planes meeting at the center V-hinge seam
                if d == 0:
                    put(x, y, wood[1] if is_left else wood[2])
                elif is_left:
                    if (d == 13 and y >= 13) or (d == 12 and y <= 11):
                        col = wood[6] if y <= 16 else wood[5]
                    elif d >= 8:
                        col = wood[5]
                    elif d >= 3:
                        col = wood[4]
                    else:
                        col = wood[3]
                    # Subtle straight plank wood-grain line parallel to board slope
                    if 4 <= d <= 11 and y == 10 - v_rise[d] // 2:
                        col = wood[4]
                    put(x, y, col)
                else:
                    if d == 13 and y >= 13:
                        col = wood[2]
                    elif 2 <= d <= 9:
                        col = wood[4]
                    else:
                        col = wood[3]
                    if 4 <= d <= 11 and y == 10 - v_rise[d] // 2:
                        col = wood[3]
                    put(x, y, col)

    # Small back brass hinge pin visible in the top V-notch between the two boards
    put(15, 7, yellow[0])
    put(16, 7, yellow[0])
    put(15, 8, yellow[3])
    put(16, 8, yellow[1])
    put(15, 11, wood[0])
    put(16, 11, wood[0])

    # 3. Front face of the two V-shaped boards (6px plank thickness, no feet)
    for x in range(1, 31):
        is_left = x <= 15
        d = (15 - x) if is_left else (x - 16)
        y_front_top = 24 - v_rise[d]

        for dy in range(6):
            y = y_front_top + dy
            if d == 14 or dy == 5:
                put(x, y, wood[0])
            elif dy == 0:
                # Continuous V-shaped upper front rim across both boards
                if is_left:
                    if d >= 12:
                        put(x, y, wood[6])
                    elif d >= 2:
                        put(x, y, wood[5])
                    elif d == 1:
                        put(x, y, wood[4])
                    else:
                        put(x, y, wood[2])
                else:
                    if d == 0:
                        put(x, y, wood[1])
                    elif d <= 11:
                        put(x, y, wood[3])
                    else:
                        put(x, y, wood[4])
            elif dy == 1:
                if is_left:
                    col = wood[2] if d == 0 else (wood[5] if d >= 11 else wood[4])
                else:
                    col = wood[1] if d == 0 else (wood[3] if d <= 6 else wood[2])
                put(x, y, col)
            elif dy == 2:
                if is_left:
                    col = wood[1] if d == 0 else (wood[4] if (d >= 9 or 5 <= d <= 7) else wood[3])
                else:
                    col = wood[0] if d == 0 else (wood[1] if d >= 10 else wood[2])
                put(x, y, col)
            elif dy == 3:
                if is_left:
                    col = wood[1] if d == 0 else (wood[2] if d <= 3 else wood[3])
                else:
                    col = wood[0] if d == 0 else wood[1]
                put(x, y, col)
            elif dy == 4:
                if is_left:
                    col = wood[1] if d <= 2 else wood[2]
                else:
                    col = wood[0] if d == 0 else wood[1]
                put(x, y, col)

    # 4. Brass bottom hinge joining the two flat boards at the V vertex
    put(15, 25, yellow[0])
    put(16, 25, yellow[0])
    put(14, 26, yellow[0])
    put(15, 26, yellow[4])
    put(16, 26, yellow[2])
    put(17, 26, yellow[0])
    put(14, 27, yellow[3])
    put(15, 27, yellow[3])
    put(16, 27, yellow[2])
    put(17, 27, yellow[1])
    put(14, 28, yellow[0])
    put(15, 28, yellow[2])
    put(16, 28, yellow[1])
    put(17, 28, yellow[0])
    put(15, 29, yellow[0])
    put(16, 29, yellow[0])

    # 5. Open bound book resting snugly inside the V
    # Left and right crimson leather binding edges (x=4 and x=27, d=11, v_rise=4)
    put(4, 10, red[0])
    for y in range(11, 19):
        if y <= 12:
            put(4, y, red[4])
        elif y <= 17:
            put(4, y, red[3])
        else:
            put(4, y, red[2])
    put(4, 19, red[0])

    put(27, 10, red[0])
    for y in range(11, 19):
        put(27, y, red[1])
    put(27, 19, red[0])

    # Bottom leather cover resting flush on the two V-boards
    for x in range(5, 27):
        is_left = x <= 15
        d = (15 - x) if is_left else (x - 16)
        y_cov = 23 - v_rise[d]
        if d == 0:
            put(x, y_cov, red[0])
        elif is_left:
            put(x, y_cov, red[2] if d >= 5 else red[1])
        else:
            put(x, y_cov, red[1] if d <= 5 else red[0])

    # Open cream pages & thick front folio page-stack
    y_page_top = [12, 11, 10, 10, 9, 9, 9, 9, 9, 9, 10]
    for x in range(5, 27):
        is_left = x <= 15
        d = (15 - x) if is_left else (x - 16)
        yt = y_page_top[d]
        y_rim = 20 - v_rise[d]
        y_stack1 = 21 - v_rise[d]
        y_stack2 = 22 - v_rise[d]

        # Top page outline separating pages from walnut wood
        if d <= 1 or (not is_left and d >= 9):
            put(x, yt, cream[0])
        else:
            put(x, yt, cream[1])

        # Open page top surfaces angled into the center spine gutter
        for y in range(yt + 1, y_rim + 1):
            if x == 15:
                put(x, y, cream[3] if y == y_rim else cream[2])
            elif x == 16:
                if y == yt + 1:
                    put(x, y, cream[0])
                elif y == y_rim:
                    put(x, y, cream[2])
                else:
                    put(x, y, cream[1])
            elif is_left:
                if y == y_rim:
                    put(x, y, cream[6] if 3 <= d <= 9 else cream[5])
                elif 5 <= d <= 8 and y <= yt + 3:
                    put(x, y, cream[6])
                elif d in (1, 10):
                    put(x, y, cream[4])
                else:
                    put(x, y, cream[5])
            else:
                if y == y_rim:
                    put(x, y, cream[5] if 4 <= d <= 7 else cream[4])
                elif d == 1:
                    put(x, y, cream[3])
                elif 4 <= d <= 7:
                    put(x, y, cream[5])
                elif d == 10:
                    put(x, y, cream[3])
                else:
                    put(x, y, cream[4])

        # Front layered page-block thickness
        if d == 0:
            put(x, y_stack1, cream[2] if is_left else cream[1])
            put(x, y_stack2, cream[1] if is_left else cream[0])
        elif is_left:
            put(x, y_stack1, cream[4] if d % 2 == 0 else cream[3])
            put(x, y_stack2, cream[1] if d == 10 else cream[2])
        else:
            put(x, y_stack1, cream[3] if d in (4, 6, 8) else cream[2])
            put(x, y_stack2, cream[0] if d >= 9 else cream[1])

    # Illuminated rubricated initial & V-sloped text lines on left page
    put(7, 11, red[3])
    put(8, 11, yellow[3])
    put(7, 12, red[2])
    put(8, 12, red[3])

    for x in range(10, 14):
        d = 15 - x
        put(x, 14 - v_rise[d], cream[2])

    for x in range(7, 14):
        if x == 10:
            continue
        d = 15 - x
        put(x, 17 - v_rise[d], cream[2] if x % 2 == 1 else cream[3])

    for x in range(7, 14):
        if x == 11:
            continue
        d = 15 - x
        put(x, 19 - v_rise[d], cream[2] if x % 2 == 0 else cream[3])

    # V-sloped text lines on right page
    for x in range(18, 25):
        if x == 21:
            continue
        d = x - 16
        put(x, 15 - v_rise[d], cream[2])

    for x in range(18, 25):
        if x == 20:
            continue
        d = x - 16
        put(x, 17 - v_rise[d], cream[2])

    for x in range(18, 24):
        if x == 22:
            continue
        d = x - 16
        put(x, 19 - v_rise[d], cream[2])

    # Tiny silk bookmark ribbon draping from the center gutter onto the cover edge
    put(15, 20, red[2])
    put(15, 21, red[3])
    put(14, 22, red[3])
    put(15, 22, red[1])
    put(14, 23, red[4])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-library-shell-book-cradle"
    img = draw_shell_book_cradle()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()