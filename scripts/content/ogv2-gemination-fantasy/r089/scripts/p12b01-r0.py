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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def draw_daisy_parade_bass() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    red = RAMPS["red"]
    white = RAMPS["white"]
    yellow = RAMPS["yellow"]
    steel = RAMPS["steel"]
    asphalt = RAMPS["asphalt"]

    def put(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = col

    def hline(x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            put(x, y, col)

    # ------------------------------------------------------------------
    # 1. Opaque Contact Shadow under the wooden cradle stand & drum
    # ------------------------------------------------------------------
    hline(8, 22, 29, asphalt[1])
    hline(9, 21, 29, asphalt[0])

    hline(3, 28, 30, asphalt[1])
    hline(4, 6, 30, asphalt[0])
    hline(12, 18, 30, asphalt[0])
    hline(24, 26, 30, asphalt[0])
    put(28, 30, asphalt[2])

    # ------------------------------------------------------------------
    # 2. Simple Wooden Stand (cradle arms, stretcher crossbar, feet)
    # ------------------------------------------------------------------
    # Left & right side cradle posts (y = 20..25)
    hline(2, 4, 20, wood[0])
    hline(26, 28, 20, wood[0])

    # Top plane of side cradle posts (3/4 view)
    put(2, 21, wood[0])
    put(3, 21, wood[6])
    put(4, 21, wood[5])

    put(26, 21, wood[5])
    put(27, 21, wood[4])
    put(28, 21, wood[0])

    # Cradle post bodies hugging the lower sides of the drum
    for y, l_end, r_start in [(22, 4, 26), (23, 5, 25), (24, 6, 24), (25, 7, 23)]:
        put(2, y, wood[0])
        put(3, y, wood[5])
        for x in range(4, l_end):
            put(x, y, wood[4] if x == 4 else wood[3])
        if l_end >= 5:
            put(l_end, y, wood[5] if y < 25 else wood[4])

        if r_start <= 25:
            put(r_start, y, wood[4] if y < 25 else wood[3])
        for x in range(r_start + 1, 27):
            put(x, y, wood[3] if x == 26 and y < 25 else wood[2])
        put(27, y, wood[2] if y < 25 else wood[1])
        put(28, y, wood[0])

    # Top outline of horizontal stretcher behind drum base
    hline(8, 22, 25, wood[0])

    # y = 26: Forward-protruding foot top planes & exposed stretcher top plane
    put(2, 26, wood[0])
    put(3, 26, wood[6])
    hline(4, 5, 26, wood[5])
    put(6, 26, wood[4])
    put(7, 26, wood[0])
    hline(8, 10, 26, wood[4])

    hline(20, 22, 26, wood[3])
    put(23, 26, wood[0])
    hline(24, 25, 26, wood[5])
    put(26, 26, wood[4])
    put(27, 26, wood[3])
    put(28, 26, wood[0])

    # y = 27: Foot front faces & stretcher crossbar front face
    put(2, 27, wood[0])
    hline(3, 4, 27, wood[4])
    hline(5, 6, 27, wood[3])
    put(7, 27, wood[1])
    hline(8, 14, 27, wood[3])
    hline(15, 22, 27, wood[2])
    put(23, 27, wood[1])
    hline(24, 25, 27, wood[3])
    hline(26, 27, 27, wood[2])
    put(28, 27, wood[0])

    # y = 28: Lower foot faces & stretcher bottom outline (1px arch above floor)
    put(2, 28, wood[0])
    hline(3, 4, 28, wood[3])
    hline(5, 6, 28, wood[2])
    put(7, 28, wood[0])
    hline(8, 22, 28, wood[0])
    put(23, 28, wood[0])
    hline(24, 25, 28, wood[2])
    hline(26, 27, 28, wood[1])
    put(28, 28, wood[0])

    # y = 29: Planted left & right wooden feet bottom outlines
    hline(2, 7, 29, wood[0])
    hline(23, 28, 29, wood[0])

    # ------------------------------------------------------------------
    # 3. Round Bass Drum Cylinder (Back Hoop + Red Shell + Daisies)
    # ------------------------------------------------------------------
    cx = 15
    cy_back = 10
    cy_front = 18

    # Exact pixel-art concentric oval half-widths by |dy|
    hw_outer = [11, 11, 11, 10, 10, 9, 8, 7, 5, 3]      # ay = 0..9 (23x19)
    hw_hoop = [10, 10, 10, 9, 9, 8, 7, 5, 3]            # ay = 0..8 (21x17)
    hw_inner_rim = [9, 9, 9, 8, 8, 7, 5, 3]             # ay = 0..7 (19x15)
    hw_head = [8, 8, 8, 7, 7, 5, 3]                     # ay = 0..6 (17x13)

    def max_ay_for_dx(adx: int) -> int:
        best = 0
        for ay, hw in enumerate(hw_outer):
            if hw >= adx:
                best = ay
        return best

    # Extrude back hoop (2px axial width) and red shell (6px axial width)
    for dx in range(-11, 12):
        x = cx + dx
        adx = abs(dx)
        m_ay = max_ay_for_dx(adx)
        y_top = cy_back - m_ay
        y_front_top = cy_front - m_ay

        if adx == 11:
            # Outer left/right tangent silhouette walls
            put(x, y_top, cedar[0])
            put(x, y_top + 1, cedar[0])
            for y in range(y_top + 2, y_front_top):
                put(x, y, red[0])
        else:
            # Back hoop rear outline
            put(x, y_top, cedar[0])

            # Back hoop lit wooden rim
            if -6 <= dx <= -2:
                hoop_col = cedar[6]
            elif -8 <= dx <= -7 or -1 <= dx <= 2:
                hoop_col = cedar[5]
            elif -10 <= dx <= -9 or 3 <= dx <= 5:
                hoop_col = cedar[4]
            elif 6 <= dx <= 8:
                hoop_col = cedar[3]
            else:
                hoop_col = cedar[2]
            put(x, y_top + 1, hoop_col)

            # Visible 6px cylindrical red shell
            for y in range(y_top + 2, y_front_top):
                rel_y = y - (y_top + 2)  # 0..5 from rear hoop to front hoop
                if dx <= -9:
                    s_idx = 3
                elif -8 <= dx <= -2:
                    s_idx = 5 if (-6 <= dx <= -3 and rel_y in (1, 2)) else 4
                elif -1 <= dx <= 3:
                    s_idx = 3
                elif 4 <= dx <= 7:
                    s_idx = 2
                else:
                    s_idx = 1

                # Ambient occlusion creases next to raised wooden hoops
                if rel_y == 0 or rel_y == 5:
                    s_idx = max(1, s_idx - 1)

                put(x, y, red[s_idx])

    # Small steel rim clasps on the back hoop
    put(12, 1, steel[0])
    put(12, 2, steel[5])
    put(18, 1, steel[0])
    put(18, 2, steel[4])

    # Ring of small white daisies painted around the curved red shell
    daisies = [
        # (cx_d, cy_d, center_col, top_left_petal, bot_right_petal)
        (6, 10, yellow[4], white[6], white[5]),
        (10, 7, yellow[4], white[6], white[5]),
        (15, 6, yellow[4], white[6], white[5]),
        (20, 7, yellow[3], white[5], white[4]),
        (24, 10, yellow[3], white[4], white[3]),
    ]
    for dx_c, dy_c, c_col, p_lit, p_shd in daisies:
        put(dx_c, dy_c, c_col)
        put(dx_c, dy_c - 1, p_lit)
        put(dx_c - 1, dy_c, p_lit)
        put(dx_c + 1, dy_c, p_shd)
        put(dx_c, dy_c + 1, p_shd)

    # ------------------------------------------------------------------
    # 4. Front Wooden Hoop, White Drumhead & Steel Rim Claws
    # ------------------------------------------------------------------
    # Outer dark cedar outline of front hoop
    for dy in range(-9, 10):
        hw = hw_outer[abs(dy)]
        for dx in range(-hw, hw + 1):
            put(cx + dx, cy_front + dy, cedar[0])

    # Lit front cedar hoop body
    for dy in range(-8, 9):
        hw = hw_hoop[abs(dy)]
        for dx in range(-hw, hw + 1):
            lv = (-dx / 10.0) + (-dy / 8.0)
            if lv >= 1.25:
                c_col = cedar[6]
            elif lv >= 0.65:
                c_col = cedar[5]
            elif lv >= 0.05:
                c_col = cedar[4]
            elif lv >= -0.55:
                c_col = cedar[3]
            elif lv >= -1.15:
                c_col = cedar[2]
            else:
                c_col = cedar[1]
            put(cx + dx, cy_front + dy, c_col)

    # Inner bevel of front hoop framing the recessed white drumhead
    for dy in range(-7, 8):
        hw = hw_inner_rim[abs(dy)]
        for dx in range(-hw, hw + 1):
            bevel_col = cedar[1] if (dx + dy <= 2) else cedar[2]
            put(cx + dx, cy_front + dy, bevel_col)

    # Build membership set for the taut white drumhead
    head_pixels: set[tuple[int, int]] = set()
    for dy in range(-6, 7):
        hw = hw_head[abs(dy)]
        for dx in range(-hw, hw + 1):
            head_pixels.add((cx + dx, cy_front + dy))

    subtle_ring_pts = {
        (14, 16), (16, 16),
        (12, 18), (18, 18),
        (14, 20), (16, 20),
    }

    # Shade white drumhead (1px inset rim shadow + flat membrane gradient)
    for (x, y) in head_pixels:
        dx = x - cx
        dy = y - cy_front
        d_sum = dx + dy
        on_top_or_left_edge = ((x - 1, y) not in head_pixels) or ((x, y - 1) not in head_pixels)

        if on_top_or_left_edge and d_sum <= 2:
            w_idx = 2 if d_sum <= -4 else 3
        else:
            if d_sum <= -2:
                w_idx = 6
            elif d_sum <= 4:
                w_idx = 5
            elif d_sum <= 8:
                w_idx = 4
            else:
                w_idx = 3

            if (x, y) in subtle_ring_pts:
                w_idx = max(3, w_idx - 1)

        put(x, y, white[w_idx])

    # 6 symmetric steel tension claws gripping the front hoop
    # Top-left & top-right
    put(12, 9, steel[0])
    put(12, 10, steel[5])
    put(18, 9, steel[0])
    put(18, 10, steel[4])
    # Mid-left & mid-right
    put(4, 17, steel[0])
    put(5, 17, steel[5])
    put(25, 17, steel[3])
    put(26, 17, steel[0])
    # Bottom-left & bottom-right
    put(12, 26, steel[4])
    put(12, 27, steel[0])
    put(18, 26, steel[3])
    put(18, 27, steel[0])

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
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-fairy-daisy-parade-bass"
    img = draw_daisy_parade_bass()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()