import math
import os
import random
import sys
from pathlib import Path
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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % 32, idx // 32
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x, y = idx % 32, idx // 32
            raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def ring_top_mask(dx: int, dy: int) -> bool:
    outer_w = {0: 10, 1: 10, 2: 10, 3: 9, 4: 7, 5: 5}
    hole_w = {0: 6, 1: 6, 2: 4}
    ady = abs(dy)
    if ady > 5 or abs(dx) > outer_w[ady]:
        return False
    if ady in hole_w and abs(dx) <= hole_w[ady]:
        return False
    return True


def ring_body_mask(dx: int, dy: int) -> bool:
    return ring_top_mask(dx, dy) or ring_top_mask(dx, dy - 1)


def draw_trivet(
    img: Image.Image,
    cx: int,
    cy: int,
    tier: int,
    back_leg_x: int,
    back_leg_y1: int,
    front_left_x: int,
    front_left_y1: int,
    front_right_x: int,
    front_right_y1: int,
    rivet_offsets: list[tuple[int, int]],
) -> None:
    steel = RAMPS["steel"]

    # 1. Draw back leg first so the front arc of the ring stays cleanly in front.
    back_y0 = cy - 3
    lit_leg = steel[3 + min(tier, 1)]
    dark_leg = steel[2]
    for y in range(back_y0, back_leg_y1 + 1):
        if y == back_leg_y1:
            for ox in range(4):
                set_px(img, back_leg_x + ox, y, steel[0])
        else:
            set_px(img, back_leg_x, y, steel[0])
            set_px(img, back_leg_x + 1, y, lit_leg if y < back_leg_y1 - 1 else steel[2])
            set_px(img, back_leg_x + 2, y, dark_leg if y < back_leg_y1 - 1 else steel[1])
            set_px(img, back_leg_x + 3, y, steel[0])

    # 2. Draw the flat 3/4 ring with extruded 3D thickness and open center gap.
    for dy in range(-5, 7):
        for dx in range(-10, 11):
            if not ring_body_mask(dx, dy):
                continue
            x, y = cx + dx, cy + dy
            is_outline = not (
                ring_body_mask(dx - 1, dy)
                and ring_body_mask(dx + 1, dy)
                and ring_body_mask(dx, dy - 1)
                and ring_body_mask(dx, dy + 1)
            )
            if is_outline:
                set_px(img, x, y, steel[0])
                continue

            is_vertical_wall = not ring_top_mask(dx, dy + 1)
            if is_vertical_wall:
                if dy > 0:
                    # Outer front vertical edge
                    if dx < -3:
                        col = steel[3] if tier == 2 else steel[2]
                    elif dx <= 3:
                        col = steel[2]
                    else:
                        col = steel[1]
                else:
                    # Inner back hole rim
                    col = steel[2] if dx > 0 else steel[1]
                set_px(img, x, y, col)
            else:
                # Flat top ring plane lit from top-left
                light_score = -dx * 0.75 - dy * 1.25
                if tier == 2:
                    if light_score > 5.0:
                        col = steel[6]
                    elif light_score > -2.5:
                        col = steel[5]
                    else:
                        col = steel[4]
                elif tier == 1:
                    if light_score > 5.5:
                        col = steel[5]
                    elif light_score > -3.0:
                        col = steel[4]
                    else:
                        col = steel[3]
                else:
                    if light_score > 3.5:
                        col = steel[4]
                    elif light_score > -4.0:
                        col = steel[3]
                    else:
                        col = steel[2]
                set_px(img, x, y, col)

    # 3. Draw the two front straight vertical legs welded seamlessly to the front underside.
    for lx0, ly1 in ((front_left_x, front_left_y1), (front_right_x, front_right_y1)):
        for ox in range(4):
            x = lx0 + ox
            dx = x - cx
            ring_bot_y = cy + max(dy for dy in range(0, 7) if ring_body_mask(dx, dy))
            if ox in (0, 3):
                for y in range(ring_bot_y, ly1 + 1):
                    set_px(img, x, y, steel[0])
            elif ox == 1:
                shaft_hi = steel[4] if tier >= 1 else steel[3]
                shaft_lo = steel[3] if tier >= 1 else steel[2]
                for y in range(ring_bot_y - 1, ly1):
                    set_px(img, x, y, shaft_hi if y < ly1 - 1 else shaft_lo)
                set_px(img, x, ly1, steel[0])
            else:
                shaft_mid = steel[2]
                for y in range(ring_bot_y - 1, ly1):
                    set_px(img, x, y, shaft_mid if y < ly1 - 1 else steel[1])
                set_px(img, x, ly1, steel[0])

    # 4. Subtle forged leg-weld rivet highlights on the flat top ring.
    rivet_col = steel[6] if tier == 2 else steel[5]
    for rdx, rdy in rivet_offsets:
        set_px(img, cx + rdx, cy + rdy, rivet_col)


def build_iron_tripod_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pave = RAMPS["pavement"]

    # Soft opaque ground contact shadows under the three feet of the bottom trivet.
    foot_pads = [
        (14, 17, 24),  # back foot pad
        (5, 8, 30),    # front-left foot pad
        (20, 23, 30),  # front-right foot pad
    ]
    for x0, x1, fy in foot_pads:
        for x in range(x0 - 1, x1 + 2):
            set_px(img, x, fy, pave[1])
        for x in range(x0, x1 + 1):
            set_px(img, x, fy, pave[0])
            set_px(img, x, fy + 1 if fy < 30 else fy - 1, pave[1])

    # Bottom trivet (tier 0)
    draw_trivet(
        img,
        cx=14,
        cy=22,
        tier=0,
        back_leg_x=14,
        back_leg_y1=24,
        front_left_x=5,
        front_left_y1=30,
        front_right_x=20,
        front_right_y1=30,
        rivet_offsets=[(-7, 3), (7, 3), (1, -4)],
    )

    # Middle trivet (tier 1), shifted right & up with clear open hole and side gap
    draw_trivet(
        img,
        cx=18,
        cy=14,
        tier=1,
        back_leg_x=20,
        back_leg_y1=15,
        front_left_x=9,
        front_left_y1=21,
        front_right_x=24,
        front_right_y1=22,
        rivet_offsets=[(-7, 3), (7, 3), (3, -4)],
    )

    # Top trivet (tier 2), shifted left & up with wide open center gap
    draw_trivet(
        img,
        cx=12,
        cy=6,
        tier=2,
        back_leg_x=7,
        back_leg_y1=8,
        front_left_x=3,
        front_left_y1=14,
        front_right_x=15,
        front_right_y1=15,
        rivet_offsets=[(-7, 3), (5, 4), (-3, -4)],
    )

    return img


def build_forge_waterwheel_paddles() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    steel = RAMPS["steel"]
    wood = RAMPS["cha"]
    pave = RAMPS["pavement"]

    # 1. Ground contact shadow beneath the wooden pallet (opaque pixels only).
    for x in range(2, 31):
        set_px(img, x, 30, pave[1])
    for bx0, bx1 in ((2, 7), (13, 18), (25, 30)):
        for x in range(bx0, bx1 + 1):
            set_px(img, x, 30, pave[0])
    set_px(img, 30, 29, pave[0])

    # 2. Wooden pallet top deck (x=1..30, y=10..24) and front runner blocks (y=25..29).
    draw.rectangle([1, 10, 30, 29], fill=wood[0])

    # Four horizontal top deck slats (y=11..12, 14..16, 18..20, 22..23) separated by dark gaps.
    slats = [
        (11, 12),
        (14, 16),
        (18, 20),
        (22, 23),
    ]
    for sy0, sy1 in slats:
        for y in range(sy0, sy1 + 1):
            for x in range(2, 30):
                if y == sy0 and x < 20:
                    col = wood[6] if x < 10 else wood[5]
                elif x < 16:
                    col = wood[5]
                elif x < 25:
                    col = wood[4]
                else:
                    col = wood[3]
                set_px(img, x, y, col)
        # Subtle wood grain & board end nails on visible left/right wings
        set_px(img, 3, sy0, wood[6])
        set_px(img, 28, sy1, wood[3])

    # Inter-slat gaps on visible pallet wings
    for gy in (13, 17, 21):
        for x in range(2, 30):
            set_px(img, x, gy, wood[1] if 3 <= x <= 28 else wood[0])

    # Cast shadow on front pallet slat immediately below & right of the iron stack
    for x in range(6, 28):
        set_px(img, x, 22, wood[3] if x < 24 else wood[2])
    set_px(img, 27, 11, wood[3])
    for y in range(12, 23):
        if y not in (13, 17, 21):
            set_px(img, 27, y, wood[2])

    # Front vertical edge of front deck plank (y=24)
    for x in range(2, 30):
        col = wood[4] if x < 14 else (wood[3] if x < 24 else wood[2])
        set_px(img, x, 24, col)
    for nx in (3, 5, 14, 17, 26, 28):
        set_px(img, nx, 24, wood[1])

    # Three oak runner blocks (x=1..6, 13..18, 25..30) and two dark fork slots (y=25..27)
    blocks = [(2, 5, True), (14, 17, False), (26, 29, False)]
    for bx0, bx1, is_left in blocks:
        for x in range(bx0, bx1 + 1):
            set_px(img, x, 25, wood[2] if not is_left else wood[3])
            for y in (26, 27):
                if bx0 == 26:
                    c = wood[3] if x <= 27 else wood[2]
                else:
                    c = wood[4] if x <= bx0 + 1 else wood[3]
                set_px(img, x, y, c)

    # Two dark hollow fork openings between blocks (x=7..12 and x=19..24)
    for fx0, fx1 in ((7, 12), (19, 24)):
        for x in range(fx0, fx1 + 1):
            set_px(img, x, 25, wood[0])
            set_px(img, x, 26, wood[0])
            set_px(img, x, 27, wood[1])

    # Bottom pallet skid board (y=28), with wood[0] outline at y=29
    for x in range(2, 30):
        set_px(img, x, 28, wood[3] if x < 16 else wood[2])
    for sx in (6, 13, 18, 25):
        set_px(img, sx, 28, wood[1])

    # 3. Neat stack of FOUR flat rectangular iron paddle boards (x=5..26, y=2..21).
    # Draw lower three stepped boards (Board 1 at y=19..21, Board 2 at y=16..18, Board 3 at y=13..15)
    lower_boards = [
        (19, 0),  # Board 1 (bottom)
        (16, 1),  # Board 2
        (13, 2),  # Board 3
    ]
    for y_lip, b_idx in lower_boards:
        y_face = y_lip + 1
        y_seam = y_lip + 2
        for x in range(5, 27):
            set_px(img, x, y_seam, steel[0])
        set_px(img, 5, y_lip, steel[0])
        set_px(img, 26, y_lip, steel[0])
        set_px(img, 5, y_face, steel[0])
        set_px(img, 26, y_face, steel[0])

        for x in range(6, 26):
            # Exposed 1px flat top lip catching top-left light
            if x < 16:
                lip_col = steel[5] if b_idx >= 1 else steel[4]
            elif x < 23:
                lip_col = steel[4]
            else:
                lip_col = steel[3]
            set_px(img, x, y_lip, lip_col)

            # Shaded vertical front iron thickness
            if x < 12:
                face_col = steel[3] if b_idx >= 1 else steel[2]
            elif x < 22:
                face_col = steel[2]
            else:
                face_col = steel[1]
            set_px(img, x, y_face, face_col)

    # Topmost Board (#4): full flat rectangular top face (y=2..10), front face (y=11), dark seam (y=12)
    draw.rectangle([5, 2, 26, 12], fill=steel[0])

    # Top flat surface (x=6..25, y=3..10)
    for y in range(3, 11):
        for x in range(6, 26):
            if y == 3:
                col = steel[6] if x < 15 else (steel[5] if x < 23 else steel[4])
            elif y == 10:
                col = steel[6] if x < 14 else (steel[5] if x < 23 else steel[4])
            elif x == 6:
                col = steel[5]
            elif x == 25:
                col = steel[3]
            else:
                if x + y * 1.5 < 20:
                    col = steel[5]
                elif x > 21 and y > 7:
                    col = steel[3]
                else:
                    col = steel[4]
            set_px(img, x, y, col)

    # Subtle forged longitudinal paddle-plate bevel along center (x=12..19)
    for x in range(12, 20):
        set_px(img, x, 6, steel[3])
        set_px(img, x, 7, steel[5])

    # Board 4 front vertical thickness (y=11)
    for x in range(6, 26):
        face_col = steel[3] if x < 13 else (steel[2] if x < 22 else steel[1])
        set_px(img, x, 11, face_col)

    # Crisp punched bolt holes at both ends of the flat rectangular paddle board
    # Left end pair: (8..9, 4..5) and (8..9, 8..9)
    # Right end pair: (22..23, 4..5) and (22..23, 8..9)
    bolt_holes = [
        (8, 4, True),
        (8, 8, True),
        (22, 4, False),
        (22, 8, False),
    ]
    for hx, hy, is_left in bolt_holes:
        set_px(img, hx, hy, steel[0])
        set_px(img, hx + 1, hy, steel[0])
        set_px(img, hx, hy + 1, steel[0])
        set_px(img, hx + 1, hy + 1, steel[1])
        # Rim catch-light on bottom-right edge of hole
        rim_hi = steel[6] if is_left else steel[5]
        set_px(img, hx + 1, hy + 2, rim_hi)
        set_px(img, hx + 2, hy + 1, rim_hi)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-iron-tripod-stack": build_iron_tripod_stack(),
        "fa-forge-waterwheel-paddles": build_forge_waterwheel_paddles(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()