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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols
}


def put(px, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    px[x, y] = col


def hline(px, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px[x, y] = col


def vline(px, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px[x, y] = col


def rect(px, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = col


def draw_firewood_sling() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()

    steel = RAMPS["steel"]
    wood = RAMPS["wood"]
    darkwood = RAMPS["darkwood"]
    cedar = RAMPS["cedar"]
    cream = RAMPS["cream"]
    floorwood = RAMPS["floorwood"]
    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]

    # 1. Opaque contact shadow on floor plane (rectilinear, keeping leg gaps clear)
    hline(px, 8, 39, 27, pavement[1])
    hline(px, 8, 10, 27, asphalt[1])
    hline(px, 37, 39, 27, asphalt[1])
    hline(px, 9, 38, 28, pavement[2])

    hline(px, 3, 5, 29, asphalt[1])
    put(px, 6, 29, pavement[2])
    hline(px, 42, 44, 29, asphalt[1])
    put(px, 45, 29, pavement[2])

    # 2. Back straight vertical iron legs (emerging cleanly below the front rail)
    # Back-left straight leg (x = 8..10, y = 24..26; 2px gap x = 6..7 from front-left leg)
    vline(px, 8, 24, 26, steel[0])
    put(px, 9, 24, steel[2])
    put(px, 9, 25, steel[1])
    put(px, 9, 26, steel[0])
    vline(px, 10, 24, 26, steel[0])

    # Back-right straight leg (x = 37..39, y = 24..26; 2px gap x = 40..41 from front-right leg)
    vline(px, 37, 24, 26, steel[0])
    put(px, 38, 24, steel[1])
    put(px, 38, 25, steel[1])
    put(px, 38, 26, steel[0])
    vline(px, 39, 24, 26, steel[0])

    # 3. Horizontal pile of split logs seen from the side (top plane y = 5..11, front face y = 12..20)
    # --- TOP PLANE OF SPLIT LOG STACK ---
    # Back top split billet (bark side up, y = 5..7)
    hline(px, 9, 25, 5, wood[0])
    hline(px, 26, 38, 5, darkwood[0])

    put(px, 8, 6, wood[1])
    hline(px, 9, 22, 6, wood[4])
    hline(px, 11, 14, 6, wood[5])
    hline(px, 18, 20, 6, wood[5])
    put(px, 16, 6, wood[3])
    hline(px, 23, 33, 6, wood[3])
    hline(px, 25, 27, 6, wood[4])
    put(px, 30, 6, wood[2])
    hline(px, 34, 38, 6, wood[2])
    put(px, 39, 6, wood[0])

    put(px, 7, 7, wood[0])
    hline(px, 8, 23, 7, wood[1])
    hline(px, 12, 15, 7, wood[2])
    hline(px, 16, 22, 7, cream[4])  # wedged pale split edge of middle billet
    hline(px, 24, 39, 7, wood[0])
    hline(px, 27, 30, 7, wood[1])
    put(px, 40, 7, darkwood[0])

    # Middle top split billet (cleaved pale heartwood facing up toward top-left light, y = 8..9)
    put(px, 6, 8, cedar[1])
    hline(px, 7, 19, 8, cream[5])
    hline(px, 13, 15, 8, cream[4])
    hline(px, 20, 31, 8, cream[4])
    hline(px, 24, 26, 8, cedar[5])
    hline(px, 32, 40, 8, cedar[5])
    hline(px, 37, 39, 8, cedar[3])
    put(px, 41, 8, cedar[0])

    put(px, 6, 9, wood[0])
    hline(px, 7, 16, 9, cream[4])
    hline(px, 10, 12, 9, cedar[4])
    put(px, 15, 9, cedar[2])
    hline(px, 17, 29, 9, cedar[2])
    hline(px, 20, 23, 9, cedar[3])
    hline(px, 30, 40, 9, wood[1])
    put(px, 41, 9, darkwood[0])

    # Front-top split billet upper cleaved facet & 3/4 corner ridge (y = 10..11)
    put(px, 6, 10, cedar[1])
    hline(px, 7, 22, 10, cedar[5])
    hline(px, 11, 15, 10, cedar[6])
    hline(px, 18, 20, 10, cedar[4])
    hline(px, 23, 33, 10, cedar[4])
    hline(px, 27, 29, 10, cedar[3])
    hline(px, 34, 40, 10, cedar[3])
    put(px, 41, 10, cedar[0])

    put(px, 6, 11, cedar[2])
    hline(px, 7, 18, 11, cream[5])
    hline(px, 19, 30, 11, cedar[6])
    hline(px, 23, 25, 11, cedar[5])
    hline(px, 31, 37, 11, cedar[5])
    hline(px, 38, 40, 11, cedar[4])
    put(px, 41, 11, cedar[1])

    # --- FRONT FACE OF SPLIT LOG STACK ---
    # Tier 1 front face: rough dark bark of front-top split billet (y = 12..14)
    put(px, 6, 12, wood[0])
    hline(px, 7, 19, 12, wood[3])
    hline(px, 9, 11, 12, wood[4])
    hline(px, 16, 17, 12, wood[4])
    hline(px, 20, 24, 12, cedar[4])  # angled split bevel dip
    hline(px, 25, 35, 12, wood[2])
    hline(px, 28, 30, 12, wood[3])
    hline(px, 36, 40, 12, wood[1])
    put(px, 41, 12, darkwood[0])

    put(px, 6, 13, wood[0])
    hline(px, 7, 21, 13, wood[2])
    hline(px, 8, 10, 13, wood[3])
    hline(px, 12, 13, 13, wood[1])
    put(px, 19, 13, wood[1])
    hline(px, 22, 35, 13, wood[1])
    hline(px, 25, 27, 13, wood[2])
    hline(px, 36, 40, 13, darkwood[1])
    put(px, 41, 13, darkwood[0])

    hline(px, 6, 23, 14, wood[0])
    hline(px, 14, 16, 14, darkwood[0])
    hline(px, 24, 41, 14, darkwood[0])
    hline(px, 28, 30, 14, wood[1])

    # Tier 2 front face: pale/golden cleaved split heartwood billet (y = 15..17)
    put(px, 6, 15, cedar[1])
    hline(px, 7, 20, 15, cedar[5])
    hline(px, 9, 13, 15, cream[4])
    hline(px, 21, 33, 15, cedar[4])
    hline(px, 25, 27, 15, cedar[5])
    hline(px, 34, 40, 15, cedar[3])
    put(px, 41, 15, cedar[0])

    put(px, 6, 16, cedar[0])
    hline(px, 7, 18, 16, cedar[4])
    hline(px, 7, 9, 16, cedar[2])
    hline(px, 14, 17, 16, cedar[3])
    hline(px, 19, 31, 16, cedar[3])
    put(px, 25, 16, cedar[2])
    put(px, 26, 16, wood[1])  # knot in split wood
    put(px, 27, 16, cedar[2])
    hline(px, 32, 35, 16, cedar[2])
    hline(px, 36, 40, 16, wood[2])  # twisted bark edge at right end
    put(px, 41, 16, wood[0])

    hline(px, 6, 20, 17, wood[0])
    hline(px, 10, 12, 17, cedar[1])
    hline(px, 21, 41, 17, darkwood[0])

    # Tier 3 front face: bottom split billet with upper bark and warm split base (y = 18..20)
    put(px, 6, 18, wood[0])
    hline(px, 7, 21, 18, wood[3])
    hline(px, 8, 10, 18, wood[4])
    hline(px, 12, 13, 18, wood[2])
    hline(px, 15, 17, 18, wood[4])
    hline(px, 22, 25, 18, floorwood[3])
    hline(px, 26, 34, 18, wood[2])
    hline(px, 27, 28, 18, wood[3])
    hline(px, 35, 40, 18, wood[1])
    put(px, 41, 18, darkwood[0])

    put(px, 6, 19, cedar[0])
    hline(px, 7, 19, 19, floorwood[4])
    hline(px, 11, 13, 19, floorwood[3])
    hline(px, 20, 31, 19, floorwood[3])
    hline(px, 28, 30, 19, floorwood[2])
    hline(px, 32, 40, 19, cedar[2])
    put(px, 41, 19, wood[0])

    hline(px, 6, 14, 20, wood[1])
    hline(px, 15, 17, 20, darkwood[0])
    hline(px, 18, 29, 20, cedar[1])
    hline(px, 30, 32, 20, darkwood[0])
    hline(px, 33, 41, 20, wood[0])

    # 4. Rectangular iron log rack foreground: two upright end bars, horizontal rail, front straight legs
    # Left upright end-frame top receding bar (y = 2..7)
    hline(px, 8, 10, 2, steel[0])
    for step, y in enumerate(range(3, 8)):
        x_left = 7 - step
        put(px, x_left, y, steel[0])
        put(px, x_left + 1, y, steel[5] if y >= 5 else steel[4])
        put(px, x_left + 2, y, steel[4])
        put(px, x_left + 3, y, steel[0])

    # Right upright end-frame top receding bar (y = 2..7)
    hline(px, 37, 39, 2, steel[0])
    for step, y in enumerate(range(3, 8)):
        x_left = 37 + step
        put(px, x_left, y, steel[0])
        put(px, x_left + 1, y, steel[4] if y >= 6 else steel[3])
        put(px, x_left + 2, y, steel[3])
        put(px, x_left + 3, y, steel[0])

    # Front-left upright vertical bar + straight front-left leg (x = 3..5, y = 8..28)
    vline(px, 3, 8, 28, steel[0])
    put(px, 4, 8, steel[5])
    vline(px, 4, 9, 13, steel[4])
    vline(px, 4, 14, 20, steel[3])
    put(px, 4, 21, steel[5])  # forged corner joint rivet
    vline(px, 4, 22, 25, steel[3])
    vline(px, 4, 26, 27, steel[2])
    put(px, 4, 28, steel[0])
    vline(px, 5, 8, 14, steel[1])
    vline(px, 5, 15, 20, steel[0])
    vline(px, 5, 24, 28, steel[0])

    # Front-right upright vertical bar + straight front-right leg (x = 42..44, y = 8..28)
    vline(px, 42, 8, 20, steel[0])
    vline(px, 42, 24, 28, steel[0])
    put(px, 43, 8, steel[4])
    vline(px, 43, 9, 14, steel[3])
    vline(px, 43, 15, 20, steel[2])
    put(px, 43, 21, steel[4])  # forged corner joint rivet
    vline(px, 43, 22, 25, steel[2])
    vline(px, 43, 26, 27, steel[1])
    put(px, 43, 28, steel[0])
    vline(px, 44, 8, 28, steel[0])

    # Horizontal front bottom iron rail connecting the two upright end frames (y = 21..23, x = 5..42)
    hline(px, 5, 24, 21, steel[3])
    hline(px, 15, 17, 21, steel[4])
    hline(px, 25, 42, 21, steel[2])
    hline(px, 30, 31, 21, steel[3])

    hline(px, 5, 22, 22, steel[2])
    hline(px, 23, 42, 22, steel[1])

    hline(px, 5, 42, 23, steel[0])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_firewood_sling()
    verify_sprite(sprite, (48, 32))
    sprite.save(os.path.join(out_dir, "fa-smiths-firewood-sling.png"))


if __name__ == "__main__":
    main()