import os
import sys
from PIL import Image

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 16:
        px[x, y] = color


def hspan(px, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def draw_moonphase_volume():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    navy = PAL["navy"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow underneath and along lower-right edge
    put(px, 2, 15, pave[0])
    hspan(px, 3, 26, 15, ink[0])
    put(px, 27, 15, pave[0])
    put(px, 28, 14, ink[0])
    put(px, 29, 12, ink[0])
    put(px, 29, 13, pave[0])
    put(px, 30, 11, pave[0])

    # 2. Top cover plane (3/4 top-down slightly angled flat atlas, y=1..8)
    # Row y=1: back edge outline + silver corner caps
    put(px, 4, 1, steel[1])
    put(px, 5, 1, steel[3])
    hspan(px, 6, 26, 1, navy[0])
    put(px, 27, 1, steel[2])
    put(px, 28, 1, steel[1])
    put(px, 29, 1, steel[0])

    # Row y=2: upper inner cover bevel + silver corner brackets
    put(px, 4, 2, steel[1])
    put(px, 5, 2, steel[6])
    put(px, 6, 2, steel[4])
    hspan(px, 7, 17, 2, navy[4])
    hspan(px, 18, 26, 2, navy[3])
    put(px, 27, 2, steel[4])
    put(px, 28, 2, steel[3])
    put(px, 29, 2, steel[0])

    # Row y=3: upper silver spine rib + dark blue cover interior
    put(px, 3, 3, steel[0])
    put(px, 4, 3, steel[5])
    put(px, 5, 3, navy[1])
    hspan(px, 6, 16, 3, navy[3])
    hspan(px, 17, 27, 3, navy[2])
    put(px, 28, 3, navy[0])
    put(px, 29, 3, navy[0])

    # Row y=4: spine ridge + dark blue cover interior
    put(px, 3, 4, navy[0])
    put(px, 4, 4, navy[4])
    put(px, 5, 4, navy[1])
    hspan(px, 6, 15, 4, navy[3])
    hspan(px, 16, 27, 4, navy[2])
    put(px, 28, 4, navy[0])

    # Row y=5: spine ridge + dark blue cover interior
    put(px, 3, 5, navy[0])
    put(px, 4, 5, navy[4])
    put(px, 5, 5, navy[1])
    hspan(px, 6, 14, 5, navy[3])
    hspan(px, 15, 27, 5, navy[2])
    put(px, 28, 5, navy[0])

    # Row y=6: spine steps left + dark blue cover interior
    put(px, 2, 6, navy[0])
    put(px, 3, 6, navy[4])
    put(px, 4, 6, navy[1])
    hspan(px, 5, 13, 6, navy[3])
    hspan(px, 14, 26, 6, navy[2])
    put(px, 27, 6, navy[0])

    # Row y=7: lower cover margin + front-right silver corner top
    put(px, 2, 7, navy[0])
    put(px, 3, 7, navy[4])
    put(px, 4, 7, navy[1])
    hspan(px, 5, 11, 7, navy[3])
    hspan(px, 12, 24, 7, navy[2])
    put(px, 25, 7, navy[1])
    put(px, 26, 7, steel[5])
    put(px, 27, 7, steel[1])

    # Row y=8: front bevel catch-light of top cover + front-right silver corner
    put(px, 1, 8, navy[0])
    put(px, 2, 8, navy[5])
    put(px, 3, 8, navy[4])
    put(px, 4, 8, navy[2])
    hspan(px, 5, 15, 8, navy[4])
    hspan(px, 16, 24, 8, navy[3])
    put(px, 25, 8, steel[5])
    put(px, 26, 8, steel[6])
    put(px, 27, 8, steel[2])

    # 3. Row of 5 gold moon phase circles stamped across cover (y=3..6, x=6..25)
    # Phase 1: Left crescent '(' at x=6..8
    put(px, 7, 3, yellow[4])
    put(px, 8, 3, yellow[3])
    put(px, 6, 4, yellow[5])
    put(px, 7, 4, navy[1])
    put(px, 8, 4, navy[1])
    put(px, 6, 5, yellow[4])
    put(px, 7, 5, navy[1])
    put(px, 8, 5, navy[1])
    put(px, 7, 6, yellow[3])
    put(px, 8, 6, yellow[2])

    # Phase 2: Waxing/left half moon at x=10..12
    put(px, 11, 3, yellow[4])
    put(px, 10, 4, yellow[5])
    put(px, 11, 4, yellow[4])
    put(px, 12, 4, navy[1])
    put(px, 10, 5, yellow[4])
    put(px, 11, 5, yellow[3])
    put(px, 12, 5, navy[1])
    put(px, 11, 6, yellow[2])

    # Phase 3: Center full moon (4x4 circle) at x=14..17
    put(px, 15, 3, yellow[5])
    put(px, 16, 3, yellow[4])
    put(px, 14, 4, yellow[5])
    put(px, 15, 4, yellow[5])
    put(px, 16, 4, yellow[4])
    put(px, 17, 4, yellow[3])
    put(px, 14, 5, yellow[4])
    put(px, 15, 5, yellow[4])
    put(px, 16, 5, yellow[3])
    put(px, 17, 5, yellow[2])
    put(px, 15, 6, yellow[3])
    put(px, 16, 6, yellow[2])

    # Phase 4: Waning/right half moon at x=19..21
    put(px, 20, 3, yellow[4])
    put(px, 19, 4, navy[1])
    put(px, 20, 4, yellow[5])
    put(px, 21, 4, yellow[4])
    put(px, 19, 5, navy[1])
    put(px, 20, 5, yellow[4])
    put(px, 21, 5, yellow[3])
    put(px, 20, 6, yellow[2])

    # Phase 5: Right crescent ')' at x=23..25
    put(px, 23, 3, yellow[4])
    put(px, 24, 3, yellow[3])
    put(px, 23, 4, navy[1])
    put(px, 24, 4, navy[1])
    put(px, 25, 4, yellow[4])
    put(px, 23, 5, navy[1])
    put(px, 24, 5, navy[1])
    put(px, 25, 5, yellow[3])
    put(px, 23, 6, yellow[3])
    put(px, 24, 6, yellow[2])

    # 4. Front thickness: rounded spine, cover overhang, layered cream pages, bottom board
    # Row y=9: underside lip of top cover board
    put(px, 1, 9, navy[0])
    put(px, 2, 9, navy[4])
    put(px, 3, 9, navy[3])
    put(px, 4, 9, navy[1])
    hspan(px, 5, 17, 9, navy[1])
    hspan(px, 18, 24, 9, navy[0])
    put(px, 25, 9, steel[2])
    put(px, 26, 9, steel[1])
    put(px, 27, 9, steel[0])

    # Row y=10: silver spine band + under-cover shadow on cream pages
    put(px, 1, 10, steel[0])
    put(px, 2, 10, steel[6])
    put(px, 3, 10, steel[4])
    put(px, 4, 10, steel[2])
    put(px, 5, 10, cream[0])
    hspan(px, 6, 17, 10, cream[2])
    hspan(px, 18, 26, 10, cream[1])
    put(px, 27, 10, cream[2])

    # Row y=11: lower silver spine band + bright sunlit cream page block
    put(px, 1, 11, steel[0])
    put(px, 2, 11, steel[4])
    put(px, 3, 11, steel[2])
    put(px, 4, 11, steel[1])
    put(px, 5, 11, cream[1])
    hspan(px, 6, 13, 11, cream[6])
    hspan(px, 14, 22, 11, cream[5])
    hspan(px, 23, 26, 11, cream[4])
    put(px, 27, 11, cream[3])

    # Row y=12: rounded spine + horizontal page-layer striations
    put(px, 1, 12, navy[0])
    put(px, 2, 12, navy[3])
    put(px, 3, 12, navy[2])
    put(px, 4, 12, navy[1])
    put(px, 5, 12, cream[1])
    hspan(px, 6, 19, 12, cream[3])
    put(px, 8, 12, cream[4])
    put(px, 9, 12, cream[4])
    put(px, 14, 12, cream[4])
    put(px, 15, 12, cream[4])
    hspan(px, 20, 27, 12, cream[2])

    # Row y=13: lower spine + lower lit cream page layer
    put(px, 1, 13, navy[0])
    put(px, 2, 13, navy[2])
    put(px, 3, 13, navy[1])
    put(px, 4, 13, navy[0])
    put(px, 5, 13, cream[1])
    hspan(px, 6, 14, 13, cream[5])
    hspan(px, 15, 22, 13, cream[4])
    hspan(px, 23, 26, 13, cream[3])
    put(px, 27, 13, cream[1])

    # Row y=14: bottom navy cover board + silver bottom-right corner
    hspan(px, 2, 4, 14, navy[0])
    hspan(px, 5, 15, 14, navy[1])
    hspan(px, 16, 24, 14, navy[0])
    put(px, 25, 14, steel[3])
    put(px, 26, 14, steel[2])
    put(px, 27, 14, steel[0])

    # 5. Right fore-edge face (shaded cream pages receding in perspective + bottom cover)
    # Column x=28 (y=6..13)
    put(px, 28, 6, cream[0])
    put(px, 28, 7, cream[2])
    put(px, 28, 8, cream[1])
    put(px, 28, 9, cream[2])
    put(px, 28, 10, cream[1])
    put(px, 28, 11, cream[2])
    put(px, 28, 12, navy[1])
    put(px, 28, 13, navy[0])

    # Column x=29 (y=4..11)
    put(px, 29, 4, cream[0])
    put(px, 29, 5, cream[1])
    put(px, 29, 6, cream[2])
    put(px, 29, 7, cream[1])
    put(px, 29, 8, cream[2])
    put(px, 29, 9, cream[0])
    put(px, 29, 10, navy[1])
    put(px, 29, 11, navy[0])

    # Column x=30: outer material-matched outline (cream[0] on pages, navy[0] on cover)
    for y in range(4, 9):
        put(px, 30, y, cream[0])
    put(px, 30, 9, navy[0])
    put(px, 30, 10, navy[0])

    return img


def validate_image(img, expected_size):
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-library-moonphase-volume"
    img = draw_moonphase_volume()
    validate_image(img, (32, 16))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()