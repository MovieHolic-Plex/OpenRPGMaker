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


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb() -> set[tuple[int, int, int]]:
    allowed = set()
    for shades in PALETTE.values():
        for hx in shades:
            r, g, b, _ = hex_to_rgba(hx)
            allowed.add((r, g, b))
    return allowed


def validate_image(img: Image.Image, allowed_rgb: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def put(px, x: int, y: int, hx: str) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = hex_to_rgba(hx)


def hline(px, x0: int, x1: int, y: int, hx: str) -> None:
    for x in range(x0, x1 + 1):
        put(px, x, y, hx)


def draw_seed_wheel(px, cx: int, cy: int) -> None:
    k = PALETTE["kuro"]
    hub = PALETTE["cedar"][5]

    # 5x5 round chunky black seed wheel with top-left glossy sheen and golden seed-pip axle hub
    put(px, cx - 1, cy - 2, k[2])
    put(px, cx, cy - 2, k[1])
    put(px, cx + 1, cy - 2, k[0])

    put(px, cx - 2, cy - 1, k[2])
    put(px, cx - 1, cy - 1, k[5])
    put(px, cx, cy - 1, k[3])
    put(px, cx + 1, cy - 1, k[1])
    put(px, cx + 2, cy - 1, k[0])

    put(px, cx - 2, cy, k[1])
    put(px, cx - 1, cy, k[3])
    put(px, cx, cy, hub)
    put(px, cx + 1, cy, k[1])
    put(px, cx + 2, cy, k[0])

    put(px, cx - 2, cy + 1, k[1])
    put(px, cx - 1, cy + 1, k[2])
    put(px, cx, cy + 1, k[1])
    put(px, cx + 1, cy + 1, k[0])
    put(px, cx + 2, cy + 1, k[0])

    put(px, cx - 1, cy + 2, k[0])
    put(px, cx, cy + 2, k[0])
    put(px, cx + 1, cy + 2, k[0])


def draw_hazelnut_roller_skate() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    fol = PALETTE["foliage"]
    fw = PALETTE["floorwood"]
    cha = PALETTE["cha"]
    ced = PALETTE["cedar"]
    crm = PALETTE["cream"]
    wd = PALETTE["wood"]
    stl = PALETTE["steel"]
    pav = PALETTE["pavement"]

    wheel_centers = [6, 12, 19, 25]

    # 1. Opaque soft contact shadow on the ground beneath the four wheels
    hline(px, 4, 27, 29, pav[2])
    put(px, 15, 29, pav[3])
    put(px, 16, 29, pav[3])
    for cx in wheel_centers:
        hline(px, cx - 1, cx + 1, 29, pav[1])
        hline(px, cx - 1, cx + 1, 30, pav[2])
        put(px, cx, 30, pav[1])

    # 2. Four small round chunky black seed wheels under the flat plate
    for cx in wheel_centers:
        draw_seed_wheel(px, cx, 26)

    # 3. Flat skate plate in 3/4 top-down perspective (visible top deck shelf + front vertical face)
    hline(px, 3, 5, 19, stl[0])
    hline(px, 26, 28, 19, stl[0])

    put(px, 2, 20, stl[0])
    put(px, 3, 20, stl[6])
    put(px, 4, 20, stl[5])
    put(px, 5, 20, stl[5])
    put(px, 26, 20, stl[5])
    put(px, 27, 20, stl[5])
    put(px, 28, 20, stl[4])
    put(px, 29, 20, stl[0])

    put(px, 2, 21, stl[0])
    hline(px, 3, 6, 21, stl[6])
    hline(px, 7, 18, 21, stl[5])
    hline(px, 19, 28, 21, stl[4])
    put(px, 29, 21, stl[0])

    put(px, 2, 22, stl[0])
    hline(px, 3, 11, 22, stl[3])
    hline(px, 12, 22, 22, stl[2])
    hline(px, 23, 28, 22, stl[1])
    put(px, 29, 22, stl[0])

    hline(px, 3, 28, 23, stl[0])
    for cx in wheel_centers:
        put(px, cx, 23, stl[3])

    # 4. Boot body: brown hazelnut shell half with golden hazelnut-shell toe dome
    # y=10: top rim outline of halved shell and golden toe dome
    hline(px, 5, 6, 10, cha[0])
    hline(px, 18, 21, 10, fw[0])

    # y=11: cut pale woody rim at ankle + sunlit 3/4 top plane of golden toe
    put(px, 4, 11, cha[0])
    put(px, 5, 11, crm[3])
    hline(px, 6, 11, 11, ced[6])
    hline(px, 18, 21, 11, cha[7])
    hline(px, 22, 24, 11, fw[0])

    # y=12: 3/4 upper shell plane and specular highlight on golden hazelnut toe
    put(px, 4, 12, cha[0])
    hline(px, 5, 7, 12, crm[3])
    put(px, 8, 12, ced[5])
    hline(px, 9, 11, 12, ced[6])
    put(px, 18, 12, fw[5])
    put(px, 19, 12, cha[7])
    put(px, 20, 12, crm[5])
    put(px, 21, 12, crm[5])
    put(px, 22, 12, cha[7])
    hline(px, 23, 24, 12, fw[5])
    hline(px, 25, 26, 12, fw[0])

    # y=13: 3/4 upper surface (pale basal scar on heel left, golden dome on toe right)
    put(px, 4, 13, cha[0])
    put(px, 5, 13, crm[3])
    put(px, 6, 13, crm[3])
    put(px, 7, 13, ced[5])
    put(px, 8, 13, fw[2])
    hline(px, 9, 12, 13, fw[5])
    hline(px, 18, 20, 13, fw[5])
    hline(px, 21, 23, 13, cha[7])
    hline(px, 24, 25, 13, fw[5])
    put(px, 26, 13, fw[4])
    put(px, 27, 13, fw[0])

    # y=14: equator transition from 3/4 top plane to vertical side shell wall
    put(px, 4, 14, cha[0])
    put(px, 5, 14, crm[2])
    put(px, 6, 14, ced[4])
    put(px, 7, 14, crm[2])
    put(px, 8, 14, fw[2])
    hline(px, 9, 12, 14, fw[4])
    hline(px, 18, 24, 14, fw[4])
    hline(px, 25, 26, 14, fw[3])
    put(px, 27, 14, fw[2])
    put(px, 28, 14, fw[0])

    # y=15: front/side hazelnut shell with longitudinal striations + pointed hazelnut toe tip
    put(px, 4, 15, cha[0])
    put(px, 5, 15, crm[2])
    put(px, 6, 15, crm[2])
    put(px, 7, 15, ced[3])
    put(px, 8, 15, fw[2])
    put(px, 9, 15, fw[3])
    put(px, 10, 15, fw[4])
    put(px, 11, 15, fw[3])
    put(px, 12, 15, fw[3])
    put(px, 18, 15, fw[3])
    hline(px, 19, 23, 15, fw[4])
    hline(px, 24, 26, 15, fw[3])
    put(px, 27, 15, ced[5])
    put(px, 28, 15, fw[0])

    # y=16: rich chestnut-brown striated front face
    put(px, 4, 16, cha[0])
    put(px, 5, 16, ced[3])
    put(px, 6, 16, crm[1])
    put(px, 7, 16, ced[3])
    put(px, 8, 16, fw[1])
    hline(px, 9, 12, 16, fw[3])
    put(px, 10, 16, fw[2])
    hline(px, 18, 25, 16, fw[3])
    hline(px, 21, 24, 16, fw[2])
    put(px, 26, 16, fw[2])
    put(px, 27, 16, fw[2])
    put(px, 28, 16, fw[0])

    # y=17
    put(px, 4, 17, cha[0])
    hline(px, 5, 7, 17, ced[2])
    put(px, 8, 17, fw[1])
    hline(px, 9, 12, 17, fw[2])
    hline(px, 18, 24, 17, fw[2])
    hline(px, 19, 21, 17, fw[3])
    hline(px, 25, 26, 17, fw[1])
    put(px, 27, 17, fw[0])

    # y=18
    put(px, 5, 18, cha[0])
    hline(px, 6, 7, 18, ced[1])
    hline(px, 8, 12, 18, fw[1])
    put(px, 10, 18, fw[2])
    hline(px, 18, 23, 18, fw[2])
    hline(px, 21, 26, 18, fw[1])
    put(px, 27, 18, fw[0])

    # y=19: lower shaded curvature of hazelnut shell
    put(px, 5, 19, cha[0])
    hline(px, 6, 12, 19, fw[1])
    hline(px, 18, 25, 19, fw[1])
    put(px, 26, 19, fw[0])

    # y=20: bottom shell outline resting on top of the flat skate plate
    hline(px, 5, 25, 20, fw[0])

    # 5. High green leaf cuff (3/4 open ankle collar) + green leaf strap across the hazelnut boot
    put(px, 3, 2, fol[0])
    put(px, 4, 2, fol[0])
    hline(px, 7, 12, 2, fol[0])

    put(px, 3, 3, fol[0])
    put(px, 4, 3, fol[6])
    put(px, 5, 3, fol[0])
    put(px, 6, 3, fol[0])
    hline(px, 7, 10, 3, fol[5])
    hline(px, 11, 12, 3, fol[4])
    put(px, 13, 3, fol[0])

    # 3/4 open cuff interior visible from above
    put(px, 4, 4, fol[0])
    put(px, 5, 4, fol[5])
    put(px, 6, 4, fol[4])
    hline(px, 7, 9, 4, fol[1])
    hline(px, 10, 12, 4, wd[1])
    put(px, 13, 4, fol[3])
    put(px, 14, 4, fol[0])

    put(px, 4, 5, fol[0])
    put(px, 5, 5, fol[5])
    put(px, 6, 5, fol[5])
    hline(px, 7, 8, 5, fol[1])
    hline(px, 9, 12, 5, wd[1])
    put(px, 13, 5, wd[2])
    put(px, 14, 5, fol[3])
    put(px, 15, 5, fol[0])

    # Sunlit near rim of the rolled green leaf cuff
    put(px, 4, 6, fol[0])
    put(px, 5, 6, fol[4])
    put(px, 6, 6, fol[5])
    hline(px, 7, 10, 6, fol[6])
    hline(px, 11, 13, 6, fol[5])
    put(px, 14, 6, fol[3])
    put(px, 15, 6, fol[0])

    # Leaf cuff front/side body with midrib highlight flowing into the instep strap
    put(px, 5, 7, fol[0])
    put(px, 6, 7, fol[5])
    put(px, 7, 7, fol[6])
    hline(px, 8, 11, 7, fol[4])
    put(px, 9, 7, fol[5])
    hline(px, 12, 13, 7, fol[3])
    put(px, 14, 7, fol[2])
    put(px, 15, 7, fol[0])

    put(px, 5, 8, fol[0])
    put(px, 6, 8, fol[4])
    put(px, 7, 8, fol[5])
    put(px, 8, 8, fol[6])
    hline(px, 9, 11, 8, fol[4])
    hline(px, 12, 13, 8, fol[3])
    put(px, 14, 8, fol[2])
    put(px, 15, 8, fol[0])

    put(px, 5, 9, fol[0])
    hline(px, 6, 8, 9, fol[4])
    hline(px, 9, 10, 9, fol[5])
    hline(px, 11, 12, 9, fol[3])
    hline(px, 13, 14, 9, fol[4])
    hline(px, 15, 16, 9, fol[0])

    # Cuff base tucked into the halved hazelnut rim + 3/4 top plane of green leaf strap arching over instep
    hline(px, 7, 10, 10, fol[3])
    put(px, 8, 10, fol[4])
    put(px, 11, 10, fol[2])
    put(px, 12, 10, fol[0])
    hline(px, 13, 15, 10, fol[5])
    put(px, 14, 10, fol[6])
    put(px, 16, 10, fol[4])
    put(px, 17, 10, fol[0])

    put(px, 12, 11, fol[0])
    hline(px, 13, 16, 11, fol[5])
    put(px, 15, 11, fol[6])
    put(px, 17, 11, fol[0])

    put(px, 12, 12, fol[0])
    hline(px, 13, 15, 12, fol[5])
    put(px, 15, 12, fol[6])
    put(px, 16, 12, fol[4])
    put(px, 17, 12, fol[0])

    put(px, 13, 13, fol[0])
    put(px, 14, 13, fol[5])
    put(px, 15, 13, fol[6])
    put(px, 16, 13, fol[4])
    put(px, 17, 13, fol[0])

    # Vertical front face of the green leaf strap across the brown hazelnut shell half
    for y, (c_left, c_vein, c_right) in enumerate(
        [
            (fol[4], fol[5], fol[3]),
            (fol[4], fol[5], fol[3]),
            (fol[3], fol[4], fol[2]),
            (fol[3], fol[4], fol[2]),
            (fol[2], fol[3], fol[1]),
            (fol[2], fol[2], fol[1]),
        ],
        start=14,
    ):
        put(px, 13, y, fol[0])
        put(px, 14, y, c_left)
        put(px, 15, y, c_vein)
        put(px, 16, y, c_right)
        put(px, 17, y, fol[0])

    hline(px, 14, 16, 20, fol[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_hazelnut_roller_skate()
    if sprite.size != (32, 32):
        raise ValueError(f"Expected 32x32 sprite, got {sprite.size}")
    validate_image(sprite, allowed_rgb)

    out_path = os.path.join(out_dir, "fa-hazelnut-roller-skate.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()