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


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def validate_image(img: Image.Image) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_carved_salamander_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    c = [hex_to_rgba(h) for h in PALETTE["concrete"]]
    ib = [hex_to_rgba(h) for h in PALETTE["ibushi"]]
    asp = [hex_to_rgba(h) for h in PALETTE["asphalt"]]
    pav = [hex_to_rgba(h) for h in PALETTE["pavement"]]

    def set_px(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col

    def hline(x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            set_px(x, y, col)

    def rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                set_px(x, y, col)

    # -------------------------------------------------------------------------
    # 1. Soft opaque contact shadow under the plinth (top-left light source)
    # -------------------------------------------------------------------------
    hline(3, 29, 30, pav[0])
    hline(5, 27, 30, asp[0])
    set_px(2, 30, c[0])
    set_px(30, 30, pav[0])
    set_px(30, 29, pav[0])

    # -------------------------------------------------------------------------
    # 2. 3/4 Square Plinth: Front face (y = 22..29) + Top plane (y = 2..21)
    # -------------------------------------------------------------------------
    # Stepped base plinth molding (x = 1..30, y = 27..29)
    hline(2, 29, 29, c[0])
    set_px(1, 28, c[0])
    set_px(30, 28, c[0])
    set_px(2, 27, c[0])
    set_px(29, 27, c[0])
    set_px(1, 27, c[0])
    set_px(30, 27, c[0])

    # Base step top shoulder & lip (y = 27)
    set_px(2, 27, c[5])
    hline(3, 18, 27, c[4])
    hline(19, 26, 27, c[3])
    hline(27, 29, 27, c[2])
    set_px(1, 27, c[0])
    set_px(30, 27, c[0])

    # Base step vertical front face (y = 28)
    hline(2, 5, 28, c[4])
    hline(6, 16, 28, c[3])
    hline(17, 25, 28, c[2])
    hline(26, 29, 28, c[1])
    # Carved masonry seams on base
    set_px(10, 28, c[1])
    set_px(21, 28, c[1])

    # Inset plinth shaft (x = 3..28, y = 23..26)
    for y in range(23, 27):
        set_px(3, y, c[0])
        set_px(28, y, c[0])
        # Left lit pillar
        set_px(4, y, c[4] if y < 26 else c[3])
        set_px(5, y, c[3])
        set_px(6, y, c[3])
        # Right shaded pillar
        set_px(25, y, c[2])
        set_px(26, y, c[2] if y < 25 else c[1])
        set_px(27, y, c[1])

    # Recessed carved panel on front shaft (x = 7..24, y = 23..26)
    hline(7, 24, 23, c[1])
    for y in range(24, 27):
        set_px(7, y, c[1])
    rect(8, 24, 16, 25, c[3])
    rect(17, 24, 24, 25, c[2])
    # Subtle block joints inside recessed front panel
    set_px(15, 24, c[2])
    set_px(15, 25, c[1])
    hline(8, 18, 26, c[4])
    hline(19, 24, 26, c[2])

    # Overhang shadow crease under top slab (y = 22)
    hline(3, 21, 22, c[1])
    hline(22, 28, 22, c[0])
    set_px(2, 22, c[0])
    set_px(29, 22, c[0])

    # Top slab of the square plinth (x = 2..29, y = 2..21)
    # Chamfered outer outline
    hline(3, 28, 2, c[0])
    for y in range(3, 22):
        set_px(2, y, c[0])
        set_px(29, y, c[0])

    # Flat top stone field (x = 3..28, y = 3..20)
    rect(3, 3, 28, 19, c[5])

    # Top & left lit bevel rim
    hline(3, 23, 3, c[6])
    hline(24, 27, 3, c[5])
    for y in range(3, 17):
        set_px(3, y, c[6])
    for y in range(17, 20):
        set_px(3, y, c[5])

    # Right inner bevel & subtle outer-corner stone weathering
    for y in range(4, 20):
        set_px(28, y, c[4])
    set_px(4, 18, c[4])
    set_px(5, 19, c[4])
    set_px(4, 5, c[6])
    set_px(26, 4, c[4])

    # Front lip highlight (y = 20) & front slab rim thickness (y = 21)
    hline(3, 19, 20, c[6])
    hline(20, 27, 20, c[5])
    set_px(28, 20, c[4])
    hline(3, 17, 21, c[3])
    hline(18, 26, 21, c[2])
    hline(27, 28, 21, c[1])

    # -------------------------------------------------------------------------
    # 3. Grey Stone Salamander Statue seen from directly above on the plinth
    #    Clear lizard silhouette: rounded head, 4 splayed legs, S-curved tail
    # -------------------------------------------------------------------------
    stone_interior: set[tuple[int, int]] = set()

    # Rounded head (x = 4..8, y = 10..13)
    for x in range(5, 8):
        stone_interior.add((x, 10))
        stone_interior.add((x, 13))
    for x in range(4, 9):
        stone_interior.add((x, 11))
        stone_interior.add((x, 12))

    # Distinct narrower neck (x = 9)
    stone_interior.add((9, 11))
    stone_interior.add((9, 12))

    # Elongated lizard torso (x = 10..16, y = 10..13)
    for x in range(10, 17):
        for y in range(10, 14):
            stone_interior.add((x, y))

    # Front-upper splayed leg & broad forefoot
    for pt in [(11, 9), (10, 8), (11, 8), (9, 7), (10, 7), (8, 6), (9, 6), (10, 6)]:
        stone_interior.add(pt)

    # Front-lower splayed leg & broad forefoot
    for pt in [(11, 14), (10, 15), (11, 15), (9, 16), (10, 16), (8, 17), (9, 17), (10, 17)]:
        stone_interior.add(pt)

    # Hind-upper splayed leg & broad hind foot
    for pt in [(15, 9), (15, 8), (16, 8), (16, 7), (17, 7), (15, 6), (16, 6), (17, 6)]:
        stone_interior.add(pt)

    # Hind-lower splayed leg & broad hind foot
    for pt in [(15, 14), (15, 15), (16, 15), (16, 16), (17, 16), (15, 17), (16, 17), (17, 17)]:
        stone_interior.add(pt)

    # Tail curving cleanly into an S (x = 17..27, y = 5..18)
    s_tail_points = [
        # Tail root & sweep down into lower curve of S
        (17, 11), (17, 12),
        (18, 11), (18, 12),
        (19, 12), (19, 13),
        (20, 13), (20, 14),
        (21, 14), (21, 15),
        (22, 15), (22, 16), (22, 17),
        # Bottom arch of S
        (23, 17), (23, 18),
        (24, 17), (24, 18),
        (25, 17), (25, 18),
        (26, 17), (26, 18),
        # Right bend sweeping up-left across the middle of S
        (27, 17), (27, 16), (27, 15), (27, 14), (27, 13), (27, 12),
        (26, 12), (26, 11),
        (25, 11), (25, 10),
        (24, 10), (24, 9),
        # Upper-left bend sweeping right into top arch & curled tip of S
        (23, 9), (23, 8), (23, 7), (23, 6),
        (24, 6), (24, 5),
        (25, 5),
        (26, 5),
        (27, 5), (27, 6),
    ]
    for pt in s_tail_points:
        stone_interior.add(pt)

    # Compute crisp 1px dark grey-stone outline (ibushi[0]) via 4-neighborhood
    stone_outline: set[tuple[int, int]] = set()
    for x, y in stone_interior:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb not in stone_interior:
                stone_outline.add(nb)

    # Subtle outer contact shadow on the plinth top (only under outer bottom edges,
    # preserving bright plinth contrast inside all leg/head/tail gaps)
    top_contact_shadow = [
        (5, 15), (6, 15),
        (8, 19), (9, 19), (10, 19),
        (15, 19), (16, 19), (17, 19),
        (27, 19), (28, 18),
    ]
    for sx, sy in top_contact_shadow:
        if (sx, sy) not in stone_interior and (sx, sy) not in stone_outline:
            set_px(sx, sy, c[3])

    # Render salamander dark basalt outline
    for x, y in stone_outline:
        set_px(x, y, ib[0])

    # Base grey stone fill for salamander body
    for x, y in stone_interior:
        set_px(x, y, ib[4])

    # Directional 3D stone volume shading (light from top-left, shadow on bottom-right)
    for x, y in stone_interior:
        down_out = (x, y + 1) in stone_outline
        right_out = (x + 1, y) in stone_outline
        up_in = (x, y - 1) in stone_interior
        left_in = (x - 1, y) in stone_interior

        if down_out and right_out and (up_in or left_in):
            set_px(x, y, ib[2])
        elif (down_out and up_in) or (right_out and left_in):
            set_px(x, y, ib[3])

    # Sculpted highlights & anatomical stone details
    # 1. Rounded head crown, snout highlight, and carved eye indentations
    set_px(4, 11, ib[5])
    set_px(5, 10, ib[5])
    set_px(7, 10, ib[5])
    set_px(5, 11, ib[6])
    set_px(6, 11, ib[6])
    set_px(7, 11, ib[5])
    set_px(4, 12, ib[4])
    set_px(5, 12, ib[4])
    set_px(6, 12, ib[4])
    set_px(7, 12, ib[3])
    set_px(8, 12, ib[3])
    set_px(5, 13, ib[3])
    set_px(7, 13, ib[2])
    # Symmetrical carved eyes on the rounded head
    set_px(6, 10, ib[2])
    set_px(6, 13, ib[2])

    # 2. Neck & torso dorsal ridge highlights and belly shading
    set_px(9, 11, ib[5])
    set_px(9, 12, ib[3])
    for x in range(10, 17):
        set_px(x, 11, ib[5])
        set_px(x, 12, ib[4])
        set_px(x, 13, ib[3])
    set_px(11, 11, ib[6])
    set_px(12, 11, ib[6])
    for x in (10, 12, 13, 14):
        set_px(x, 10, ib[5])
    for x in (12, 13, 16):
        set_px(x, 13, ib[2])

    # 3. Four splayed legs lit edges & knuckles
    for pt in [(8, 6), (9, 6), (9, 7), (10, 8)]:
        set_px(pt[0], pt[1], ib[5])
    set_px(10, 6, ib[4])
    set_px(11, 9, ib[4])

    for pt in [(8, 17), (9, 16), (10, 15)]:
        set_px(pt[0], pt[1], ib[5])
    set_px(9, 17, ib[3])
    set_px(10, 17, ib[2])

    for pt in [(15, 6), (16, 6), (15, 8), (16, 7)]:
        set_px(pt[0], pt[1], ib[5])
    set_px(17, 6, ib[4])
    set_px(15, 9, ib[4])

    for pt in [(15, 17), (15, 15), (16, 16)]:
        set_px(pt[0], pt[1], ib[5])
    set_px(16, 17, ib[3])
    set_px(17, 17, ib[2])

    # 4. S-curved tail dorsal ridge highlights & underside bevels
    for pt in [(17, 11), (18, 11), (19, 12), (20, 13), (21, 14), (22, 15)]:
        set_px(pt[0], pt[1], ib[5])
    for pt in [(17, 12), (18, 12), (19, 13), (20, 14), (21, 15), (22, 16)]:
        set_px(pt[0], pt[1], ib[3])

    for x in range(23, 27):
        set_px(x, 17, ib[4])
        set_px(x, 18, ib[2])
    set_px(22, 17, ib[3])
    set_px(27, 17, ib[2])
    set_px(27, 16, ib[3])
    set_px(27, 15, ib[3])
    set_px(27, 14, ib[4])
    set_px(27, 13, ib[4])
    set_px(27, 12, ib[3])

    for pt in [(26, 11), (25, 10), (24, 9), (23, 8), (23, 7), (23, 6)]:
        set_px(pt[0], pt[1], ib[5])
    for pt in [(26, 12), (25, 11), (24, 10), (23, 9)]:
        set_px(pt[0], pt[1], ib[3])

    set_px(24, 5, ib[6])
    set_px(25, 5, ib[5])
    set_px(24, 6, ib[4])
    set_px(26, 5, ib[5])
    set_px(27, 5, ib[4])
    set_px(27, 6, ib[3])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_carved_salamander_statue()
    if sprite.size != (32, 32):
        raise ValueError(f"Invalid size {sprite.size}, expected (32, 32)")
    validate_image(sprite)
    sprite.save(os.path.join(out_dir, "fa-carved-salamander-statue.png"), format="PNG")


if __name__ == "__main__":
    main()