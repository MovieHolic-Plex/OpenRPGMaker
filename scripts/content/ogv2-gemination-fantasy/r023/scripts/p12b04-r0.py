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
ALLOWED_RGB = {(r, g, b) for ramp in RAMPS.values() for (r, g, b, _) in ramp}


def draw_mud_base(px, w: int, h: int) -> set[tuple[int, int]]:
    soil = RAMPS["soil"]
    darkwood = RAMPS["darkwood"]

    # Organic, asymmetric harbor mud patch spanning most of the 32x16 canvas
    row_spans = {
        1: [(3, 6), (24, 27)],
        2: [(2, 28)],
        3: [(1, 29)],
        4: [(1, 29)],
        5: [(1, 30)],
        6: [(1, 30)],
        7: [(1, 30)],
        8: [(2, 30)],
        9: [(2, 30)],
        10: [(2, 30)],
        11: [(3, 30)],
        12: [(3, 30)],
        13: [(4, 30)],
        14: [(5, 30)],
        15: [(8, 29)],
    }

    mud_coords: set[tuple[int, int]] = set()
    for y, spans in row_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                if 0 <= x < w and 0 <= y < h:
                    mud_coords.add((x, y))

    for (x, y) in mud_coords:
        top_out = (x, y - 1) not in mud_coords
        left_out = (x - 1, y) not in mud_coords
        bot_out = (x, y + 1) not in mud_coords
        right_out = (x + 1, y) not in mud_coords

        if bot_out or right_out:
            px[x, y] = soil[0]
        elif top_out or left_out:
            px[x, y] = soil[1]
        else:
            # Asymmetric wet mud mottling shaded from top-left to bottom-right
            val = (x * 7 + y * 13 + (x ^ y) * 3) % 11
            if x + y < 18 and val in (0, 1, 2, 3):
                px[x, y] = soil[3]
            elif x + y > 28 and val in (0, 1, 2, 3, 4):
                px[x, y] = soil[1]
            else:
                px[x, y] = soil[2]

    # Small wet mud sheen highlights on exposed upper-left/edge ripples
    wet_highlights = [
        (2, 6, soil[4]),
        (3, 6, soil[5]),
        (3, 7, soil[4]),
        (4, 7, soil[3]),
        (2, 8, soil[3]),
        (3, 9, soil[4]),
        (27, 3, soil[4]),
        (28, 3, soil[3]),
        (28, 7, soil[3]),
        (5, 13, soil[3]),
    ]
    for x, y, col in wet_highlights:
        if (x, y) in mud_coords:
            px[x, y] = col

    # Soft opaque contact shadows under and to the bottom-right of both boards & loops
    for x in range(6, 28):
        if (x, 7) in mud_coords:
            px[x, 7] = darkwood[0] if 7 <= x <= 25 else darkwood[1]
    for y in range(2, 7):
        if (27, y) in mud_coords:
            px[27, y] = darkwood[1]
    px[26, 6] = darkwood[0]

    for x in range(2, 6):
        if (x, 5) in mud_coords:
            px[x, 5] = darkwood[1]

    for x in range(9, 30):
        if (x, 15) in mud_coords:
            px[x, 15] = darkwood[0] if 10 <= x <= 27 else darkwood[1]
    for y in range(10, 14):
        if (30, y) in mud_coords:
            px[30, y] = darkwood[1]
    px[29, 14] = darkwood[0]

    for x in range(5, 9):
        if (x, 14) in mud_coords:
            px[x, 14] = darkwood[1]

    return mud_coords


def draw_rush_board(px, bx: int, by: int, phase: int, tweak_pos: tuple[int, int]) -> None:
    """
    Draws one long narrow 22x7 rush mudboard in 3/4 top-down perspective:
    - y = by: top outline (straw[0])
    - y = by+1..by+3: 3px plain diagonal crisscross rush top plane (43% of board height)
    - y = by+4..by+5: 2px thick blunt golden braided front face
    - y = by+6: bottom outline (yellow[0])
    """
    straw = RAMPS["straw"]
    yellow = RAMPS["yellow"]
    bw = 22  # x spans bx .. bx + 21

    # Top outline (blunt-rounded corners left untouched at bx and bx+21)
    for x in range(bx + 1, bx + bw - 1):
        px[x, by] = straw[0]

    # 3px top plane: woven rush with a plain diagonal crisscross pattern
    for ly in range(3):
        y = by + 1 + ly
        px[bx, y] = straw[0]
        px[bx + bw - 1, y] = straw[0]

        # Braided blunt end rims framing the rush weave
        px[bx + 1, y] = yellow[4 - ly]
        px[bx + bw - 2, y] = yellow[3 - ly]

        # Interior plain diagonal X-crisscross rush weave (18px wide x 3px tall)
        for lx in range(18):
            x = bx + 2 + lx
            rx = lx + 5 + phase * 2
            ry = ly + 1
            a = (rx + ry) % 4
            b = (rx - ry) % 4

            if b == 0:
                idx = 5  # '\' diagonal rush strand
            elif a == 0:
                idx = 4  # '/' crossing diagonal rush strand
            elif a == 2 and b == 2:
                idx = 3  # secondary weave crossing
            else:
                idx = 2 if ((rx + ry) % 2 == 1 and rx % 2 == 0) else 3

            # Top-left to bottom-right directional shading
            if lx >= 13:
                idx = max(1, idx - 1)
            elif lx <= 3 and ly == 0 and idx == 4:
                idx = 5

            # Non-symmetric natural fiber variation
            if (lx, ly) == tweak_pos:
                idx = max(2, idx - 1)

            px[x, y] = straw[idx]

    # 2px front face: thick blunt edge of golden braid
    y_upper = by + 4
    px[bx, y_upper] = yellow[0]
    px[bx + bw - 1, y_upper] = yellow[0]
    for dx in range(1, bw - 1):
        x = bx + dx
        k = (dx + phase) % 3
        base = (5, 4, 3)[k]
        if dx >= 16:
            base -= 1
        if dx == bw - 2:
            base = 2
        px[x, y_upper] = yellow[base]

    y_lower = by + 5
    px[bx, y_lower] = yellow[0]
    px[bx + bw - 1, y_lower] = yellow[0]
    for dx in range(1, bw - 1):
        x = bx + dx
        # Shift braid phase by -1 so each plait twists diagonally into the front face
        k = (dx - 1 + phase) % 3
        base = (3, 2, 1)[k]
        if dx == 1:
            base = max(2, base)
        elif dx >= 17:
            base = min(2, base)
        px[x, y_lower] = yellow[base]

    # Bottom outline
    for x in range(bx + 1, bx + bw - 1):
        px[x, by + 6] = yellow[0]


def draw_rope_loops(px) -> None:
    """
    Draws asymmetric twisted rope loops fastened at the left end of each mudboard.
    """
    cha = RAMPS["cha"]
    darkwood = RAMPS["darkwood"]
    soil = RAMPS["soil"]

    # Loop A (attached to left end of upper board at x=5..6, y=1..4, looping out to x=1..4)
    loop_a_outline = [
        (3, 0), (4, 0),
        (2, 1), (1, 2), (1, 3),
        (2, 4), (3, 5), (4, 5), (5, 5),
    ]
    for x, y in loop_a_outline:
        px[x, y] = cha[0]

    # Shadowed wet mud visible inside hollow opening of Loop A
    px[3, 2] = darkwood[1]
    px[4, 2] = darkwood[1]
    px[3, 3] = soil[1]
    px[4, 3] = soil[2]

    loop_a_body = [
        (3, 1, cha[6]), (4, 1, cha[7]), (5, 1, cha[5]), (6, 1, cha[3]),
        (2, 2, cha[6]), (2, 3, cha[4]),
        (3, 4, cha[4]), (4, 4, cha[5]), (5, 4, cha[3]), (6, 4, cha[2]),
    ]
    for x, y, col in loop_a_body:
        px[x, y] = col

    # Loop B (attached to left end of lower board at x=8..9, drooping slightly lower to y=9..14)
    loop_b_outline = [
        (5, 9), (6, 9), (7, 9),
        (4, 10), (3, 11), (3, 12),
        (4, 13), (5, 13), (6, 14), (7, 14), (8, 14),
    ]
    for x, y in loop_b_outline:
        px[x, y] = cha[0]

    # Shadowed wet mud visible inside hollow opening of Loop B
    px[5, 11] = darkwood[1]
    px[6, 11] = darkwood[1]
    px[7, 11] = soil[1]
    px[6, 12] = soil[2]
    px[7, 12] = soil[1]

    loop_b_body = [
        (5, 10, cha[6]), (6, 10, cha[7]), (7, 10, cha[5]), (8, 10, cha[4]), (9, 10, cha[3]),
        (4, 11, cha[6]), (4, 12, cha[4]), (5, 12, cha[5]),
        (6, 13, cha[4]), (7, 13, cha[3]), (8, 13, cha[2]),
    ]
    for x, y, col in loop_b_body:
        px[x, y] = col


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
                raise ValueError(f"Off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})")


def build_mudboards_sprite() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    draw_mud_base(px, w, h)
    # Upper/back board and staggered lower/front board lying side by side
    draw_rush_board(px, bx=5, by=0, phase=0, tweak_pos=(5, 1))
    draw_rush_board(px, bx=8, by=8, phase=1, tweak_pos=(11, 0))
    draw_rope_loops(px)

    validate_sprite(img, (w, h))
    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_mudboards_sprite()
    out_path = os.path.join(out_dir, "fa-harbor-braided-rush-mudboards.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()