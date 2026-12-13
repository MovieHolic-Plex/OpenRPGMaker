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
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def draw_bench_end_frame(px, x0: int) -> None:
    """Draw one upright 15px-wide wrought-iron rectangular bench end frame in 3/4 view."""
    K = RAMPS["kuro"]
    A = RAMPS["asphalt"]

    def put(dx: int, y: int, color: tuple[int, int, int, int]) -> None:
        px[x0 + dx, y] = color

    def hspan(dx1: int, dx2: int, y: int, color: tuple[int, int, int, int]) -> None:
        for dx in range(dx1, dx2 + 1):
            px[x0 + dx, y] = color

    # --- 1. Top flat forged iron bar (3/4 top plane y=1..5 + front face y=6..7) ---
    hspan(0, 14, 1, K[0])

    put(0, 2, K[0])
    hspan(1, 9, 2, K[4])
    hspan(10, 13, 2, K[3])
    put(14, 2, K[0])

    put(0, 3, K[0])
    put(1, 3, K[4])
    hspan(2, 9, 3, K[3])
    hspan(10, 13, 3, K[2])
    put(14, 3, K[0])
    # Countersunk slat-mounting bolt holes on top plane
    put(3, 3, K[0])
    put(4, 3, K[4])
    put(11, 3, K[0])
    put(12, 3, K[3])

    put(0, 4, K[0])
    put(1, 4, K[4])
    hspan(2, 8, 4, K[3])
    hspan(9, 13, 4, K[2])
    put(14, 4, K[0])

    # Front-top forged bevel ridge
    put(0, 5, K[0])
    hspan(1, 4, 5, K[5])
    hspan(5, 10, 5, K[4])
    hspan(11, 13, 5, K[3])
    put(14, 5, K[0])

    # Vertical front face of top rail + forged corner rivets
    put(0, 6, K[0])
    put(1, 6, K[4])
    hspan(2, 8, 6, K[2])
    hspan(9, 12, 6, K[1])
    put(13, 6, K[3])
    put(14, 6, K[0])

    # Underside outline of top rail across cutout window; vertical posts continue
    put(0, 7, K[0])
    put(1, 7, K[2])
    hspan(2, 12, 7, K[0])
    put(13, 7, K[1])
    put(14, 7, K[0])

    # --- 2. Left & right vertical posts of rectangle (y=8..21) ---
    for y in range(8, 22):
        # Left post (dx=0..2), showing inner 3/4 side-wall thickness at dx=2
        put(0, y, K[0])
        if y <= 10:
            put(1, y, K[4])
        elif y <= 18:
            put(1, y, K[3])
        else:
            put(1, y, K[2])
        put(2, y, K[1])

        # Right post (dx=12..14), shaded on right side
        put(12, y, K[0])
        if y <= 13:
            put(13, y, K[2])
        else:
            put(13, y, K[1])
        put(14, y, K[0])

    # --- 3. Symmetrical wrought-iron scroll curls inside open window (dx=3..11, y=8..21) ---
    # y=8 and y=21 remain open transparent air gaps framing the scroll arches
    # Upper paired C-volute scroll curls (y=9..12)
    put(4, 9, K[4])
    put(5, 9, K[4])
    put(6, 9, K[3])
    put(8, 9, K[4])
    put(9, 9, K[3])
    put(10, 9, K[2])

    put(3, 10, K[3])
    put(7, 10, K[3])
    put(11, 10, K[1])

    # Curled inner spiral eye tips at (5,11) and (9,11)
    put(3, 11, K[2])
    put(5, 11, K[4])
    put(7, 11, K[2])
    put(9, 11, K[3])
    put(11, 11, K[0])

    put(4, 12, K[1])
    put(5, 12, K[0])
    put(7, 12, K[2])
    put(9, 12, K[0])
    put(10, 12, K[0])

    # Central vertical spindle & forged collar clasp (y=13..16)
    put(7, 13, K[2])

    put(5, 14, K[4])
    put(6, 14, K[4])
    put(7, 14, K[5])
    put(8, 14, K[3])
    put(9, 14, K[2])

    put(5, 15, K[2])
    put(6, 15, K[1])
    put(7, 15, K[1])
    put(8, 15, K[0])
    put(9, 15, K[0])

    put(7, 16, K[2])

    # Lower paired C-volute scroll curls (y=17..20)
    put(4, 17, K[3])
    put(5, 17, K[4])
    put(7, 17, K[2])
    put(9, 17, K[3])
    put(10, 17, K[2])

    # Curled inner spiral eye tips at (5,18) and (9,18)
    put(3, 18, K[3])
    put(5, 18, K[1])
    put(7, 18, K[2])
    put(9, 18, K[0])
    put(11, 18, K[1])

    put(3, 19, K[2])
    put(7, 19, K[1])
    put(11, 19, K[0])

    put(4, 20, K[1])
    put(5, 20, K[0])
    put(6, 20, K[0])
    put(8, 20, K[0])
    put(9, 20, K[0])
    put(10, 20, K[0])

    # --- 4. Bottom horizontal rail of rectangle (y=22..25) ---
    # Rear outline of bottom rail's visible 3/4 top surface
    put(0, 22, K[0])
    put(1, 22, K[2])
    hspan(2, 12, 22, K[0])
    put(13, 22, K[1])
    put(14, 22, K[0])

    # Visible 3/4 top surface of bottom rail
    put(0, 23, K[0])
    hspan(1, 5, 23, K[4])
    hspan(6, 10, 23, K[3])
    hspan(11, 13, 23, K[2])
    put(14, 23, K[0])

    # Front vertical face of bottom rail + forged corner rivets
    put(0, 24, K[0])
    put(1, 24, K[4])
    hspan(2, 8, 24, K[2])
    hspan(9, 12, 24, K[1])
    put(13, 24, K[3])
    put(14, 24, K[0])

    # Bottom outline of rectangular frame across center span; legs continue at corners
    put(0, 25, K[0])
    put(1, 25, K[2])
    hspan(2, 12, 25, K[0])
    put(13, 25, K[1])
    put(14, 25, K[0])

    # --- 5. Two splayed wrought-iron feet at bottom (y=26..29) + contact shadow (y=30) ---
    # Foot necks (dx=0..3 and dx=11..14, with open 7px arch dx=4..10 between them)
    put(0, 26, K[0])
    put(1, 26, K[3])
    put(2, 26, K[2])
    put(3, 26, K[0])

    put(11, 26, K[0])
    put(12, 26, K[2])
    put(13, 26, K[1])
    put(14, 26, K[0])

    # Splayed 3/4 top foot pads (dx=0..4 and dx=10..14)
    put(0, 27, K[0])
    put(1, 27, K[5])
    put(2, 27, K[4])
    put(3, 27, K[3])
    put(4, 27, K[0])

    put(10, 27, K[0])
    put(11, 27, K[3])
    put(12, 27, K[3])
    put(13, 27, K[2])
    put(14, 27, K[0])

    # Front vertical toe faces of the two feet
    put(0, 28, K[0])
    put(1, 28, K[3])
    put(2, 28, K[2])
    put(3, 28, K[1])
    put(4, 28, K[0])

    put(10, 28, K[0])
    put(11, 28, K[2])
    put(12, 28, K[1])
    put(13, 28, K[1])
    put(14, 28, K[0])

    # Flat base outline of both feet
    hspan(0, 4, 29, K[0])
    hspan(10, 14, 29, K[0])

    # Soft opaque floor contact shadow directly under each foot
    hspan(1, 3, 30, A[0])
    put(4, 30, A[1])
    hspan(11, 13, 30, A[0])
    put(14, 30, A[1])


def make_forged_bench_ends() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Two matching upright wrought-iron bench end frames side by side (x=0..14 and x=17..31)
    draw_bench_end_frame(px, 0)
    draw_bench_end_frame(px, 17)

    return img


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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = make_forged_bench_ends()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-forged-bench-ends.png"))


if __name__ == "__main__":
    main()