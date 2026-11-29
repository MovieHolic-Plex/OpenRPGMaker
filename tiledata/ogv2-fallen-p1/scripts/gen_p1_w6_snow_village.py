#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator — Fallen Star P1 Wave 6 (Snow Village Props)
Produces 5 1x RGBA PNGs into tiledata/ogv2-fallen-p1/pieces/ using ONLY locked fable-city.json colors,
binary alpha (0 or 255), and zero #000000 pixels.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parents[1] / "pieces"


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette(palette_path: Path) -> tuple[dict[str, list[str]], set[tuple[int, int, int]]]:
    data = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[str]] = data["ramps"]
    allowed_rgb: set[tuple[int, int, int]] = set()
    for hex_list in ramps.values():
        for hx in hex_list:
            r, g, b, _ = hex_to_rgba(hx)
            allowed_rgb.add((r, g, b))
    return ramps, allowed_rgb


def build_token_map(ramps: dict[str, list[str]]) -> dict[str, tuple[int, int, int, int]]:
    spec: dict[str, tuple[str, int]] = {
        # Snow / frost / winter shadow tones
        "W": ("white", 6),      # #fcfaf4 brightest sunlit snow ridge
        "w": ("white", 5),      # #f2eeea warm sunlit snow
        "v": ("white", 4),      # #e4e0e2 soft snow / pale birch bark
        "u": ("white", 3),      # #d0ccd4 shaded birch bark
        "S": ("coolwhite", 5),  # #eef2f2 crisp cool snow
        "s": ("coolwhite", 4),  # #dde2e8 cool snow mid-light
        "c": ("coolwhite", 3),  # #c4cad6 cool sky-snow midtone
        "b": ("coolwhite", 2),  # #a4acbe soft snow contour / shadow
        "a": ("coolwhite", 1),  # #8088a0 deep snow base shadow
        "z": ("coolwhite", 0),  # #5c6480 dark slate-snow crease
        "T": ("tile", 6),       # #b8c8d0 sky-blue snow mid-shadow
        "t": ("tile", 5),       # #92a8b8 crisp blue snow shadow
        "g": ("tile", 4),       # #7088a0 winter cast shadow
        "G": ("tile", 3),       # #546a88 deep cast shadow under timber
        # Timber / bark / cut end-grain tones
        "0": ("darkwood", 0),   # #140c14 deepest wood crevice (non-black)
        "1": ("darkwood", 1),   # #22141c dark timber outline
        "2": ("darkwood", 2),   # #331e22 dark bark shadow
        "3": ("darkwood", 3),   # #462a28 bark dark mid
        "4": ("wood", 2),       # #4a2e2c shaded oak
        "5": ("wood", 3),       # #633f2e mid-dark oak
        "6": ("wood", 4),       # #7e5536 mid oak
        "7": ("wood", 5),       # #9b6f44 warm sunlit oak
        "8": ("cedar", 4),      # #b88e5c bright oak / cedar top
        "9": ("cedar", 5),      # #d2ac78 sunlit timber top
        "L": ("cedar", 6),      # #e6c898 pale sunlit split wood
        "F": ("floorwood", 3),  # #a4662c amber heartwood core
        "f": ("floorwood", 4),  # #c48a48 golden split wood
        "E": ("cream", 5),      # #f2e8c4 pale cut birch/oak end-grain highlight
        "e": ("cream", 4),      # #e4d6a8 cut wood end-grain mid
        "d": ("cream", 3),      # #cdbd92 cut wood end-grain shaded
        "r": ("cream", 2),      # #ab9a78 weathered wood rim
        # Iron / steel splitting hatchet
        "K": ("steel", 1),      # #30303f dark iron outline / poll
        "k": ("steel", 2),      # #484a58 dark steel
        "m": ("steel", 3),      # #646874 mid steel cheek
        "M": ("steel", 4),      # #848a92 light steel cheek
        "I": ("steel", 5),      # #a8aeb0 bright steel bevel
        "H": ("steel", 6),      # #cdd2d0 gleaming steel edge
    }
    cmap: dict[str, tuple[int, int, int, int]] = {".": (0, 0, 0, 0)}
    for ch, (ramp_name, idx) in spec.items():
        cmap[ch] = hex_to_rgba(ramps[ramp_name][idx])
    return cmap


# 1. fs-p1-snowfield-mound.png (16x16)
# Asymmetrical 3/4 wind-drifted snowbank with sunlit upper-left ridge, cool sky midtones, and bottom-right shadow
MOUND_16X16 = [
    "................",
    "................",
    "................",
    "....ccbb........",
    "..ccWWWWscb.....",
    ".cWWWWWWWSScb...",
    ".cWWWWWwwSSWWcb.",
    ".bWWWWwSSscWWsb.",
    ".bwWWwSsccSWWscb",
    ".bswWwscTTsWssTb",
    ".bcswsccTtsscTTa",
    "..bccscTTttccTta",
    "..abccTTtggttgga",
    "...abbttgggggaa.",
    ".....aaggggaa...",
    "................",
]

# 2. fs-p1-snowfield-bench.png (32x16)
# Sturdy 3/4 outdoor oak plank bench with slatted backrest, pillowy snow patches, and heavy trestle legs
BENCH_32X16 = [
    "....bbccccbb........bcccccbb....",
    "...2WWWWWWWWs222222bWWWWWWWWs2..",
    "..18sWWWWWWss9988778sWWWWWWss71.",
    "..154bbccccb665544554bbccccb541.",
    "....164.......1651.......164....",
    "..17998877889887788988778877651.",
    "..14554433445443344544334433221.",
    "..12bWWWWsc22322223222322223221.",
    ".18sWWWWWWsb9988778898bcWWWWsc71",
    ".16bsWWWWscb3322332232bWWWWWWs61",
    ".189bbccbb9L9988778897sWWWWWWs71",
    ".1356554456655443344544bbccbb421",
    "...125641..............146521...",
    "...13875216778877667761257831...",
    "..b12764112223322223221146721Gg.",
    "..sc1101Gga..........aGg1101Gga.",
]

# 3. fs-p1-snowfield-fence.png (48x16)
# 4 round weathered posts (12px spacing, seamless wrap across 48px) with 3/4 snow-capped tops & 2 split-log rails
FENCE_48X16 = [
    "................................................",
    ".....bcb.........ccb.........bcb.........ccb....",
    "....bWWWs.......cWWWs.......bWWss.......cWWWs...",
    "....sWWsc.......bWWsc.......sWWcb.......sWWsc...",
    "....19bc1.bbccb.1bc81..bccb.19bc1.bcccb.1bc81...",
    "bccb18751bWWWWsb187512bWWWs218751bWWWWsb18751ccb",
    "WWs817641sWWWWs8176419sWWWs817641sWWWWs817641sWW",
    "676518640667765518640766765518640667765518640667",
    "222217530222122217530222122217530222122217530222",
    "....17640.......17640.......17640.......17640...",
    "88781864088sc887186408988sc7186408sc889718640898",
    "554517530556554417530556554417530556554417530556",
    "221217530222122117530221222117530222122117530221",
    "....16530.......16530.......16530.......16530...",
    "..bsc242Gga...bsc242Gga...bsc242Gga...bsc242Gga.",
    "...atc1GGa.....atc1GGa.....atc1GGa.....atc1GGa..",
]

# 4. fs-p1-snowfield-firewood.png (32x16)
# Organic staggered 3/4 cord of split birch/oak logs with receding bark sides, heartwood end-grains & snow blanket
FIREWOOD_32X16 = [
    "..........bbccccbb..............",
    "........ccWWWWWWWWscbb..........",
    "......ccWWWWWWWWWWWWWWscb.......",
    "....cbWWWWWWwwSSWWWWWWWWscb.....",
    "...2bWWWWwwSSsccSSWWWWWWWssb....",
    "..26sWWWwSsccb23bbSWWWWWWWsc2...",
    ".165bsWwsb21EEe135bsWWWWssb531..",
    ".1531bbcb2EeFed1652bbccbb265321.",
    "13vu21EEe1efFe21EEe219L912vu321.",
    "12uv31eFd21212EeEFd1efFe21uv2531",
    "1521EEed1EeFe1efFe21eFd1EEe12641",
    "1431efFd1efFd21221EeFed1efFd1531",
    "121EeFe212121EeFe1efFe21212EeFe1",
    "bsc1eFd1EeFe1efFd21dFe1EeFe1efF1",
    "Wsct1121efFd11221G11121efFd1121g",
    ".abttgaa1111Gga..ggaGga1111Ggga.",
]

# 5. fs-p1-snowfield-pile.png (32x16)
# Frontier timber & kindling stack in a wooden rack with end-stakes, side braces, light frost & wedged iron hatchet
PILE_32X16 = [
    "..................1EL1..........",
    "................19EL51..........",
    "...bc.......KKk19L51.......cb...",
    "..1Ws1.....KMMk851........1sW1..",
    "..1861bWWs2KHIm218998216721761..",
    "..17519ss871HI0L98876278sW1751..",
    "..175189987620fL98765289sc1751..",
    ".127517887652898765426787615721.",
    ".16751EEee1EEef1EEee1Ed1Ee15761.",
    "164751efFF1efFF1efFF1d51d5157461",
    "152751212212122121221Ee1Ed157251",
    "141751EeFe1EEee1EeFe1d61d6157141",
    "130751efFd1efFF1efFd1Ed1Ee157031",
    "121751221221221221221d51d5157121",
    "b118626776644667766446677626811g",
    "sc1111GGgga..aGGgga..aGGgg1111Ga",
]


SPRITES: list[tuple[str, tuple[int, int], list[str]]] = [
    ("fs-p1-snowfield-mound.png", (16, 16), MOUND_16X16),
    ("fs-p1-snowfield-bench.png", (32, 16), BENCH_32X16),
    ("fs-p1-snowfield-fence.png", (48, 16), FENCE_48X16),
    ("fs-p1-snowfield-firewood.png", (32, 16), FIREWOOD_32X16),
    ("fs-p1-snowfield-pile.png", (32, 16), PILE_32X16),
]


def render_grid(
    rows: list[str],
    expected_size: tuple[int, int],
    cmap: dict[str, tuple[int, int, int, int]],
) -> Image.Image:
    exp_w, exp_h = expected_size
    if len(rows) != exp_h:
        raise ValueError(f"Expected {exp_h} rows, got {len(rows)}")
    img = Image.new("RGBA", (exp_w, exp_h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != exp_w:
            raise ValueError(f"Row {y} length {len(row)} != {exp_w}: {row!r}")
        for x, ch in enumerate(row):
            if ch not in cmap:
                raise KeyError(f"Unknown token {ch!r} at ({x}, {y})")
            px[x, y] = cmap[ch]
    return img


def verify_png(
    png_path: Path,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
) -> dict[str, int | tuple[int, int]]:
    with Image.open(png_path) as im:
        if im.mode != "RGBA":
            raise AssertionError(f"{png_path.name}: mode {im.mode} != RGBA")
        if im.size != expected_size:
            raise AssertionError(f"{png_path.name}: size {im.size} != {expected_size}")
        palette_violations = 0
        alpha_violations = 0
        pure_black = 0
        opaque_pixels = 0
        for r, g, b, a in im.getdata():
            if a not in (0, 255):
                alpha_violations += 1
            if a > 0:
                opaque_pixels += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in allowed_rgb:
                    palette_violations += 1

    assert palette_violations == 0, f"{png_path.name}: palette_violations={palette_violations}"
    assert alpha_violations == 0, f"{png_path.name}: alpha_violations={alpha_violations}"
    assert pure_black == 0, f"{png_path.name}: pure_black={pure_black}"
    return {
        "size": expected_size,
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    ramps, allowed_rgb = load_palette(PALETTE_PATH)
    cmap = build_token_map(ramps)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for filename, expected_size, grid in SPRITES:
        img = render_grid(grid, expected_size, cmap)
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        stats = verify_png(out_path, expected_size, allowed_rgb)
        w, h = stats["size"]
        print(
            f"{out_path}: {w}x{h} | opaque={stats['opaque_pixels']} | "
            f"pv={stats['palette_violations']} | av={stats['alpha_violations']} | "
            f"black={stats['pure_black']}"
        )


if __name__ == "__main__":
    main()
