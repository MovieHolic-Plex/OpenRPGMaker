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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def stand_top_bounds(x: int) -> tuple[int, int]:
    if x in (1, 30):
        return (15, 17)
    if x in (2, 3, 4, 27, 28, 29):
        return (14, 18)
    if x in (5, 6, 7, 8, 23, 24, 25, 26):
        return (13, 19)
    return (12, 20)


def draw_contact_shadow(img: Image.Image) -> None:
    asphalt = RAMP["asphalt"]
    # Opaque ground contact shadow slightly offset down-right from top-left light
    hspan(img, 27, 6, 25, asphalt[0])
    set_px(img, 6, 27, asphalt[1])
    set_px(img, 26, 27, asphalt[1])

    hspan(img, 28, 5, 27, asphalt[0])
    set_px(img, 5, 28, asphalt[1])
    set_px(img, 6, 28, asphalt[1])
    set_px(img, 26, 28, asphalt[1])
    set_px(img, 27, 28, asphalt[1])

    hspan(img, 29, 7, 26, asphalt[0])
    set_px(img, 7, 29, asphalt[1])
    set_px(img, 25, 29, asphalt[1])
    set_px(img, 26, 29, asphalt[1])

    hspan(img, 30, 9, 23, asphalt[0])
    set_px(img, 9, 30, asphalt[1])
    set_px(img, 10, 30, asphalt[1])
    set_px(img, 22, 30, asphalt[1])
    set_px(img, 23, 30, asphalt[1])


def draw_wooden_stand(img: Image.Image) -> None:
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]

    # 1. Turned wooden pedestal stem (y = 24..25, x = 11..20)
    set_px(img, 11, 24, wood[0])
    hspan(img, 24, 12, 14, wood[2])
    hspan(img, 24, 15, 19, wood[1])
    set_px(img, 20, 24, wood[0])

    set_px(img, 11, 25, wood[0])
    hspan(img, 25, 12, 14, wood[4])
    hspan(img, 25, 15, 17, wood[3])
    hspan(img, 25, 18, 19, wood[1])
    set_px(img, 20, 25, wood[0])

    # 2. Flared round wooden foot base (y = 26..29, x = 7..24)
    # y = 26: top bevel of flared foot
    set_px(img, 8, 26, wood[0])
    set_px(img, 9, 26, wood[5])
    hspan(img, 26, 10, 12, wood[6])
    hspan(img, 26, 13, 16, wood[5])
    hspan(img, 26, 17, 19, wood[4])
    hspan(img, 26, 20, 22, wood[2])
    set_px(img, 23, 26, wood[0])

    # y = 27: cylindrical front face of round foot
    set_px(img, 7, 27, wood[0])
    set_px(img, 8, 27, wood[3])
    hspan(img, 27, 9, 12, wood[5])
    hspan(img, 27, 13, 16, wood[4])
    hspan(img, 27, 17, 20, wood[3])
    hspan(img, 27, 21, 23, wood[1])
    set_px(img, 24, 27, wood[0])

    # y = 28: lower curve of round foot
    hspan(img, 28, 8, 9, wood[0])
    hspan(img, 28, 10, 13, wood[4])
    hspan(img, 28, 14, 17, wood[3])
    hspan(img, 28, 18, 21, wood[1])
    hspan(img, 28, 22, 23, wood[0])

    # y = 29: curved bottom front outline of foot
    hspan(img, 29, 10, 21, wood[0])

    # 3. Round wooden tabletop ellipse (y = 12..20) + 3px front slab rim (y_front+1 .. y_front+3)
    for x in range(1, 31):
        yb, yf = stand_top_bounds(x)

        if x in (1, 30):
            for y in range(yb, yf + 4):
                set_px(img, x, y, wood[0])
            continue

        # Back rim dark wood outline
        set_px(img, x, yb, wood[0])

        # Tabletop flat top plane interior
        for y in range(yb + 1, yf):
            if x <= 10:
                col = cedar[5]
            elif x <= 20:
                col = wood[6]
            else:
                col = wood[5]

            # Subtle horizontal wood grain streaks
            if (y == 14 and 6 <= x <= 23) or (y == 18 and 11 <= x <= 25):
                col = wood[5] if x <= 14 else wood[4]
            elif y == 16 and 13 <= x <= 18:
                col = cedar[5]
            set_px(img, x, y, col)

        # Front bevel edge highlight where flat top meets vertical rim
        if x == 2:
            bevel = wood[4]
        elif x <= 5:
            bevel = cedar[5]
        elif x <= 12:
            bevel = cedar[6]
        elif x <= 18:
            bevel = cedar[5]
        elif x <= 24:
            bevel = wood[6]
        elif x <= 28:
            bevel = wood[5]
        else:
            bevel = wood[3]
        set_px(img, x, yf, bevel)

        # 2px vertical front wooden rim face + 1px bottom outline
        if x <= 4:
            r1, r2 = wood[4], wood[3]
        elif x <= 12:
            r1, r2 = wood[5], wood[4]
        elif x <= 19:
            r1, r2 = wood[4], wood[3]
        elif x <= 25:
            r1, r2 = wood[3], wood[2]
        else:
            r1, r2 = wood[2], wood[1]

        set_px(img, x, yf + 1, r1)
        set_px(img, x, yf + 2, r2)
        set_px(img, x, yf + 3, wood[0])

    # 4. Cast shadows of the two fezzes onto the tabletop interior (shifted down-right)
    shadow_cells_dark = [
        (15, 16), (15, 17), (16, 17),
        (8, 18), (9, 18), (10, 18), (11, 18), (12, 18), (13, 18),
        (23, 18), (24, 18), (25, 18), (26, 18), (27, 18), (29, 16), (29, 17),
    ]
    shadow_cells_mid = [
        (15, 15), (16, 16), (15, 18), (16, 18), (7, 18), (14, 18),
        (22, 18), (28, 18), (29, 15),
    ]
    for sx, sy in shadow_cells_mid:
        yb, yf = stand_top_bounds(sx)
        if yb < sy < yf:
            set_px(img, sx, sy, wood[4])
    for sx, sy in shadow_cells_dark:
        yb, yf = stand_top_bounds(sx)
        if yb < sy < yf:
            set_px(img, sx, sy, wood[3])


def draw_fez(img: Image.Image, cx: int, top_y: int) -> None:
    red = RAMP["red"]
    maple = RAMP["maple"]
    kuro = RAMP["kuro"]

    # Flat top crown ellipse (dy = 0..5, width = 9px: dx = -4..+4)
    # dy = 0: back crown outline
    hspan(img, top_y + 0, cx - 2, cx + 2, red[0])

    # dy = 1: upper flat crown plane
    set_px(img, cx - 3, top_y + 1, red[0])
    hspan(img, top_y + 1, cx - 2, cx + 0, red[4])
    hspan(img, top_y + 1, cx + 1, cx + 2, red[3])
    set_px(img, cx + 3, top_y + 1, red[0])

    # dy = 2: mid-upper flat crown plane
    set_px(img, cx - 4, top_y + 2, red[0])
    hspan(img, top_y + 2, cx - 3, cx - 1, red[4])
    hspan(img, top_y + 2, cx + 0, cx + 2, red[3])
    set_px(img, cx + 3, top_y + 2, red[2])
    set_px(img, cx + 4, top_y + 2, red[0])

    # dy = 3: center flat crown plane
    set_px(img, cx - 4, top_y + 3, red[0])
    set_px(img, cx - 3, top_y + 3, red[5])
    hspan(img, top_y + 3, cx - 2, cx - 1, red[4])
    hspan(img, top_y + 3, cx + 0, cx + 2, red[3])
    set_px(img, cx + 3, top_y + 3, red[2])
    set_px(img, cx + 4, top_y + 3, red[0])

    # dy = 4: lower flat crown plane + side crown lip highlights
    set_px(img, cx - 4, top_y + 4, red[0])
    set_px(img, cx - 3, top_y + 4, red[5])
    hspan(img, top_y + 4, cx - 2, cx + 0, red[4])
    hspan(img, top_y + 4, cx + 1, cx + 2, red[3])
    set_px(img, cx + 3, top_y + 4, red[4])
    set_px(img, cx + 4, top_y + 4, red[0])

    # dy = 5: crisp front edge ridge of flat crown + upper frustum shoulder
    set_px(img, cx - 4, top_y + 5, red[0])
    set_px(img, cx - 3, top_y + 5, red[3])
    hspan(img, top_y + 5, cx - 2, cx - 1, red[5])
    hspan(img, top_y + 5, cx + 0, cx + 1, red[4])
    set_px(img, cx + 2, top_y + 5, red[3])
    set_px(img, cx + 3, top_y + 5, red[1])
    set_px(img, cx + 4, top_y + 5, red[0])

    # Tapered short cylinder body: upper-mid frustum (dy = 6..8, width = 11px: dx = -5..+5)
    for dy in (6, 7, 8):
        y = top_y + dy
        set_px(img, cx - 5, y, red[0])
        set_px(img, cx - 4, y, red[3])
        hspan(img, y, cx - 3, cx - 1, red[4])
        hspan(img, y, cx + 0, cx + 1, red[3])
        set_px(img, cx + 2, y, red[2])
        set_px(img, cx + 3, y, red[2] if dy == 6 else red[1])
        set_px(img, cx + 4, y, red[1])
        set_px(img, cx + 5, y, red[0])

    # Tapered short cylinder body: lower frustum (dy = 9..12, width = 13px: dx = -6..+6)
    for dy in (9, 10, 11, 12):
        y = top_y + dy
        set_px(img, cx - 6, y, red[0])
        set_px(img, cx - 5, y, red[2] if dy == 12 else red[3])
        hspan(img, y, cx - 4, cx - 2, red[3] if dy == 12 else red[4])
        hspan(img, y, cx - 1, cx + 0, red[3])
        set_px(img, cx + 1, y, red[2])
        set_px(img, cx + 2, y, red[2])
        set_px(img, cx + 3, y, red[1])
        set_px(img, cx + 4, y, red[1])
        set_px(img, cx + 5, y, maple[1] if dy in (10, 11) else red[1])
        set_px(img, cx + 6, y, maple[0] if dy >= 11 else red[0])

    # Curved bottom rim in 3/4 view (dy = 13..14)
    y13 = top_y + 13
    hspan(img, y13, cx - 5, cx - 4, red[0])
    hspan(img, y13, cx - 3, cx - 2, red[3])
    hspan(img, y13, cx - 1, cx + 1, red[2])
    hspan(img, y13, cx + 2, cx + 3, red[1])
    hspan(img, y13, cx + 4, cx + 5, maple[0])

    y14 = top_y + 14
    hspan(img, y14, cx - 3, cx + 0, red[0])
    hspan(img, y14, cx + 1, cx + 3, maple[0])

    # Black silk tassel anchored at center crown button and falling over the front-left edge
    # Center pin knot on flat top
    set_px(img, cx + 0, top_y + 2, kuro[3])
    set_px(img, cx + 0, top_y + 3, kuro[0])

    # Cord crossing flat crown toward edge
    set_px(img, cx - 1, top_y + 3, kuro[1])
    set_px(img, cx - 2, top_y + 4, kuro[1])

    # Cord bending over the flat crown edge
    set_px(img, cx - 3, top_y + 5, kuro[3])
    set_px(img, cx - 2, top_y + 5, kuro[0])

    # Hanging cord & knotted tassel cap
    set_px(img, cx - 3, top_y + 6, kuro[2])
    set_px(img, cx - 2, top_y + 6, kuro[0])
    set_px(img, cx - 3, top_y + 7, kuro[1])
    set_px(img, cx - 2, top_y + 7, kuro[0])
    set_px(img, cx - 3, top_y + 8, kuro[4])
    set_px(img, cx - 2, top_y + 8, kuro[1])

    # Heavy flared black silk tassel fringe
    set_px(img, cx - 4, top_y + 9, kuro[2])
    set_px(img, cx - 3, top_y + 9, kuro[1])
    set_px(img, cx - 2, top_y + 9, kuro[0])

    set_px(img, cx - 4, top_y + 10, kuro[3])
    set_px(img, cx - 3, top_y + 10, kuro[1])
    set_px(img, cx - 2, top_y + 10, kuro[0])

    set_px(img, cx - 4, top_y + 11, kuro[2])
    set_px(img, cx - 3, top_y + 11, kuro[0])
    set_px(img, cx - 2, top_y + 11, kuro[1])

    set_px(img, cx - 4, top_y + 12, kuro[1])
    set_px(img, cx - 3, top_y + 12, kuro[0])
    set_px(img, cx - 2, top_y + 12, kuro[0])

    # Separated fringe tips at bottom of tassel
    set_px(img, cx - 4, top_y + 13, kuro[0])
    set_px(img, cx - 2, top_y + 13, kuro[0])


def validate_image(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def build_fez_stand_sprite() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw_contact_shadow(img)
    draw_wooden_stand(img)
    # Two separate red fez hats side by side on the round wooden stand
    draw_fez(img, cx=8, top_y=3)
    draw_fez(img, cx=23, top_y=3)
    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_fez_stand_sprite()
    validate_image(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-desert-fez-stack.png"), format="PNG")


if __name__ == "__main__":
    main()