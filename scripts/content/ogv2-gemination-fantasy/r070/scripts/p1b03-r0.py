import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def build_allowed_rgb_set() -> set[tuple[int, int, int]]:
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            allowed.add((r, g, b))
    return allowed


def render_grid(width: int, height: int, rows: list[str], legend: dict[str, str | None]) -> Image.Image:
    cleaned = [r.replace(" ", "") for r in rows]
    if len(cleaned) != height:
        raise ValueError(f"Expected {height} rows, got {len(cleaned)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rgba_map: dict[str, tuple[int, int, int, int] | None] = {}
    for ch, hex_color in legend.items():
        rgba_map[ch] = None if hex_color is None else hex_to_rgba(hex_color)

    for y, row in enumerate(cleaned):
        if len(row) != width:
            raise ValueError(f"Row {y} expected width {width}, got {len(row)}")
        for x, ch in enumerate(row):
            if ch not in rgba_map:
                raise KeyError(f"Unknown legend symbol '{ch}' at ({x}, {y})")
            color = rgba_map[ch]
            if color is not None:
                draw.point((x, y), fill=color)
    return img


def draw_red_dye_wool_tub() -> Image.Image:
    legend = {
        ".": None,
        "s": PALETTE["ink"][0],
        "S": PALETTE["ink"][1],
        "w": PALETTE["cedar"][0],
        "1": PALETTE["cedar"][1],
        "2": PALETTE["cedar"][2],
        "3": PALETTE["cedar"][3],
        "4": PALETTE["cedar"][4],
        "5": PALETTE["cedar"][5],
        "6": PALETTE["cedar"][6],
        "m": PALETTE["steel"][0],
        "M": PALETTE["steel"][1],
        "h": PALETTE["steel"][2],
        "H": PALETTE["steel"][3],
        "I": PALETTE["steel"][4],
        "J": PALETTE["steel"][5],
        "c": PALETTE["cream"][0],
        "C": PALETTE["cream"][1],
        "u": PALETTE["cream"][2],
        "U": PALETTE["cream"][3],
        "v": PALETTE["cream"][4],
        "V": PALETTE["cream"][5],
        "W": PALETTE["cream"][6],
        "p": PALETTE["pink"][3],
        "P": PALETTE["pink"][4],
        "q": PALETTE["pink"][5],
        "r": PALETTE["red"][0],
        "d": PALETTE["maple"][1],
        "R": PALETTE["red"][1],
        "a": PALETTE["red"][2],
        "A": PALETTE["red"][3],
        "e": PALETTE["red"][4],
        "E": PALETTE["red"][5],
    }
    rows = [
        "........ ........ ........ ........",
        "........ ...ccccc cccc.... ........",
        "........ .ccWWWWV VVVvcc.. ........",
        ".......c cWWWVVVV vvvUUucc ........",
        "......cW WWVVVVvv vUUUUuuc c.......",
        ".....cWW WVVVvvUU CCCvvVVu uc......",
        ".....cWW VVVvvUCc cWWVVVvv uuc.....",
        "....cWWV VVvvUCcW WWVVvvvU uuuc....",
        "...wcWVV VvvUCcWW VVVvvUUu uuucw...",
        "..w6cVVv vvUCcWWV VvvvUuuC Cuuc4w..",
        ".w65wcVv vUUcVVVv vvUUuCCv Vvuuc3w.",
        "w66wdccu uUcVVvvU UCCCqPPv vvucw33w",
        "w65wdRdc cccvvUUq qPPPeeeA Aarwd33w",
        "w66wdRda rrrrqqPe eEEEeeeA AaRdw43w",
        "w566wddR reEEEEee EEEeeeeA AaRdw42w",
        ".w665wwr eEEEEEee eAAAaaaA aRrw43w.",
        ".ww6655r EEEEEEee AAAaaRRr w4433ww.",
        "..w5ww5r EEEeeeAA AAaRRAAa Rww43w..",
        "..mJIH5r EEEeeAAA aaRreEEA R13hMm..",
        "..mJJIHr EEeeAAAa RreeEEEA RmHhMm..",
        "...w5mJr EEeAAAaa RreEEEeA RmHhw...",
        "...w552r EeeAAAaR reEEEeeA R143w...",
        "...w552r eeAAAaaR rAeEEeeA r143w...",
        "...w5524 rAAAaaRr AAeeeAAa r132w...",
        "...mJIH4 rAAaaRrA AAAAaaRr 13hMm...",
        "...mJJIH mrrAAaaR RaaaRRrm HHhMm...",
        "....w552 mJHrrrrr rrrrrrmH Hhhw....",
        "....w552 44mHHhhm mmmmmHHh h21w....",
        "...Sw552 44411111 111233w3 221wS...",
        "....SSww w54433w3 3333w32w wwSS....",
        ".....SSs swwwwwww wwwwwwws sSS.....",
        ".......S SSssssss ssssssSS S.......",
    ]
    return render_grid(32, 32, rows, legend)


def draw_flask_saddlebag() -> Image.Image:
    legend = {
        ".": None,
        "s": PALETTE["ink"][0],
        "S": PALETTE["ink"][1],
        "k": PALETTE["straw"][0],
        "K": PALETTE["straw"][2],
        "c": PALETTE["straw"][3],
        "C": PALETTE["straw"][4],
        "Q": PALETTE["straw"][5],
        "g": PALETTE["teal"][0],
        "1": PALETTE["teal"][1],
        "2": PALETTE["teal"][2],
        "3": PALETTE["teal"][3],
        "4": PALETTE["teal"][4],
        "5": PALETTE["teal"][5],
        "G": PALETTE["coolwhite"][5],
        "l": PALETTE["cha"][0],
        "d": PALETTE["cha"][1],
        "D": PALETTE["cha"][2],
        "m": PALETTE["cha"][3],
        "M": PALETTE["cha"][4],
        "L": PALETTE["cha"][5],
        "t": PALETTE["cha"][6],
        "T": PALETTE["cha"][7],
        "b": PALETTE["yellow"][0],
        "B": PALETTE["yellow"][3],
        "Y": PALETTE["yellow"][5],
    }
    rows = [
        "........ ........ ........ ........",
        "........ .....kkk kkk..... ........",
        "........ ....kQQC CCck.... ........",
        "........ ....kQCC CCKk.... ........",
        "........ ...g5kcC CKk4g... ........",
        "........ ..gG5kcc KKk42g.. ........",
        "........ ...g5554 4332g... ........",
        "........ ....g544 332g.... ........",
        "........ .ltLgG54 331gMDl. ........",
        "........ ltTLLg43 32gMMmDl ........",
        "......lb YBlLLTgg ggTMMbBY bl......",
        "......lb BbltTTLM MMLmDbBb dl......",
        ".....ltt TTLMTggg gggTMLmD ddl.....",
        ".....ltt TLMlg114 311glMLm Ddl.....",
        "....lttT LMlg15GG 4321glML mDdl....",
        "...lttTL Tmg14GG5 44321gmT LmDdl...",
        "...lttLM mg14G555 444321gm LmDdl...",
        "..lttTLM g14GG433 3343211g TLmDdl..",
        "..lttLMm g4G44555 5443221g MLmDdl..",
        ".lttTLMg 4GG43333 33322221 gmTLmDl.",
        ".lttLMmg 4G443333 33222211 gmMLmDl.",
        ".ltTLMmg 4G433332 22222111 gmMTmDl.",
        ".ltLMmmg 14443332 22221111 gmmDmDl.",
        ".ltLMTMm g1444332 2222111g mMTDddl.",
        ".ltLMmmT mmg14433 32211gmm TmmDddl.",
        ".lMLMmmM Tmmggggg gggggmmT mDDDddl.",
        "..lLMMmM MTmMMMMM MMMMmMTm DDDDdl..",
        "...lMMmm mmTmmMMM MMMmmTmm DDDdl...",
        "...SlmDD DDmmmmmm mmmmDDDD dddlS...",
        "....SSll lldddddd ddddddll llSS....",
        ".....SSs ssllllll llllllss sSS.....",
        ".......S SSssssss ssssssSS S.......",
    ]
    return render_grid(32, 32, rows, legend)


def draw_golden_quince() -> Image.Image:
    legend = {
        ".": None,
        "s": PALETTE["ink"][0],
        "S": PALETTE["ink"][1],
        "w": PALETTE["wood"][0],
        "W": PALETTE["wood"][4],
        "0": PALETTE["yellow"][0],
        "1": PALETTE["yellow"][1],
        "2": PALETTE["yellow"][2],
        "3": PALETTE["yellow"][3],
        "4": PALETTE["yellow"][4],
        "5": PALETTE["yellow"][5],
        "o": PALETTE["orange"][2],
        "O": PALETTE["orange"][4],
        "g": PALETTE["foliage"][0],
        "f": PALETTE["foliage"][1],
        "F": PALETTE["foliage"][2],
        "l": PALETTE["foliage"][3],
        "L": PALETTE["foliage"][4],
        "B": PALETTE["foliage"][5],
        "H": PALETTE["foliage"][6],
    }
    rows = [
        "......ww ........",
        "...000wW 000.....",
        "..0454wW 3430....",
        ".04541ww gLBHBg..",
        ".0553145 3gBHHBg.",
        "04541454 1gffBHg.",
        "0554o443 1gLLfBg.",
        "0544O44o 1gLLlFg.",
        "0443O33O 1gLlFlg.",
        "044333O2 1gllFFg.",
        "03333O22 11glFFg.",
        ".033O222 11glFg0.",
        ".0222221 111gg10.",
        "..011221 111110..",
        "..Ss0000 0000sS..",
        "...SSsss sssSS...",
    ]
    return render_grid(16, 16, rows, legend)


def validate_sprite(
    img: Image.Image,
    sprite_id: str,
    expected_size: tuple[int, int],
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    width, height = img.size
    pixels = img.load()
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)
    allowed_rgbs = build_allowed_rgb_set()

    sprites = [
        ("fa-red-dye-wool-tub", (32, 32), draw_red_dye_wool_tub()),
        ("fa-flask-saddlebag", (32, 32), draw_flask_saddlebag()),
        ("fa-golden-quince", (16, 16), draw_golden_quince()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size, allowed_rgbs)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()