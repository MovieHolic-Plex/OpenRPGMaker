#!/usr/bin/env python3
"""Generate 5 classical marble & weathered stone ruin sprites (1x RGBA PNGs)
for OpenRPGMaker Fallen Star P1 remake (Wave 3: Ruins & Statues).

Strict object-gen-v2 checks enforced programmatically:
- Exact target pixel dimensions
- palette_violations == 0 against harness/object-gen-v2/palettes/fable-city.json
- alpha_violations == 0 (binary alpha: only 0 or 255)
- pure_black == 0 (zero #000000 pixels)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

WORKTREE_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = WORKTREE_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parents[1] / "pieces"

# Single-character pixel legend strictly locked to fable-city.json hex colors
LEGEND: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    # Outlines & ground contact shadow (NO #000000)
    "k": (0x1C, 0x1A, 0x2C, 255),  # asphalt[0]   #1c1a2c
    "i": (0x1A, 0x12, 0x26, 255),  # ink[0]       #1a1226
    "o": (0x2A, 0x26, 0x40, 255),  # pavement[0]  #2a2640
    "d": (0x3A, 0x34, 0x52, 255),  # concrete[0]  #3a3452
    "p": (0x40, 0x3A, 0x56, 255),  # pavement[1]  #403a56
    # Cool marble shadows (slate-lavender)
    "u": (0x54, 0x4C, 0x68, 255),  # concrete[1]  #544c68
    "c": (0x5C, 0x64, 0x80, 255),  # coolwhite[0] #5c6480
    "v": (0x6E, 0x6A, 0x84, 255),  # white[0]     #6e6a84
    "b": (0x80, 0x88, 0xA0, 255),  # coolwhite[1] #8088a0
    "m": (0x94, 0x90, 0xA4, 255),  # white[1]     #9490a4
    "a": (0xA4, 0xAC, 0xBE, 255),  # coolwhite[2] #a4acbe
    # Classical sculpted marble highlights & midtones
    "n": (0xB4, 0xB0, 0xBE, 255),  # white[2]     #b4b0be
    "l": (0xC4, 0xCA, 0xD6, 255),  # coolwhite[3] #c4cad6
    "w": (0xD0, 0xCC, 0xD4, 255),  # white[3]     #d0ccd4
    "e": (0xE4, 0xE0, 0xE2, 255),  # white[4]     #e4e0e2
    "f": (0xF2, 0xEE, 0xEA, 255),  # white[5]     #f2eeea
    "W": (0xFC, 0xFA, 0xF4, 255),  # white[6]     #fcfaf4
    # Warm sunlit ivory & astral relief accents
    "Y": (0xFA, 0xF3, 0xDC, 255),  # cream[6]     #faf3dc
    "y": (0xF2, 0xE8, 0xC4, 255),  # cream[5]     #f2e8c4
    "g": (0xE4, 0xD6, 0xA8, 255),  # cream[4]     #e4d6a8
    "r": (0xCD, 0xBD, 0x92, 255),  # cream[3]     #cdbd92
    # Architectural weathered stone & plinth ramps
    "S": (0xE6, 0xE2, 0xD0, 255),  # concrete[6]  #e6e2d0
    "t": (0xDC, 0xD4, 0xC4, 255),  # stone[6]     #dcd4c4
    "s": (0xCD, 0xC8, 0xBA, 255),  # concrete[5]  #cdc8ba
    "q": (0xC4, 0xB8, 0xAC, 255),  # stone[5]     #c4b8ac
    "h": (0xB0, 0xAA, 0xA6, 255),  # concrete[4]  #b0aaa6
    "j": (0x90, 0x8A, 0x94, 255),  # concrete[3]  #908a94
    "x": (0x76, 0x70, 0x84, 255),  # pavement[3]  #767084
    "z": (0x5A, 0x54, 0x6C, 255),  # pavement[2]  #5a546c
    # Ruin moss tuft ramp
    "M": (0x98, 0xA8, 0x5E, 255),  # moss[4]      #98a85e
    "G": (0x76, 0x86, 0x44, 255),  # moss[3]      #768644
    "F": (0x56, 0x64, 0x32, 255),  # moss[2]      #566432
    "D": (0x3A, 0x45, 0x26, 255),  # moss[1]      #3a4526
}

# 1. fs-p1-statue.png (16x48): Hooded Stargazer / Knight statue clasping vertical sword on octagonal 3/4 plinth
STATUE_16X48 = [
    "................",
    "................",
    "................",
    "................",
    "......vWWm......",
    ".....vWffno.....",
    "....vWfwwano....",
    "....cWfdpwbo....",
    "....cfodwmbo....",
    "....cfudnvao....",
    ".....vfdpbo.....",
    "....vWfwwabo....",
    "...vWWfeewlbo...",
    "..vWffewnmlcbo..",
    "..cfewmYgmbcbo..",
    "..cfwmnWbdmcbo..",
    "..cfedWYyfdpbo..",
    "..cfewWffncbbo..",
    "...vfeewmncbo...",
    "...cfwmdWmabo...",
    "...cfewdWlcbo...",
    "...cfwndWlabo...",
    "..vcfewdWmcbo...",
    "..cfewmdWlcbo...",
    "..cfenmdWmcvo...",
    "..cfewmdWlcbbo..",
    "..cfwmcdWlacbo..",
    "..cfewcdWmbcbo..",
    "..cfwncdWlbcbo..",
    "..cfemcdWmbcbo..",
    "..cfwvcdypbcvo..",
    "...vfwuddbbuo...",
    "...odpuooopdo...",
    "..vSSstttshxzo..",
    ".vSWfssssshjxzo.",
    ".dWWffssshhjxzo.",
    "..duupzzzzzpuo..",
    "..vssshhhjjxzo..",
    "..vsquxjjxupzo..",
    "..vsquxjjxupzo..",
    "..vsquxhhxupzo..",
    "..vsqussssupzo..",
    ".vSSstttttshxzo.",
    "vSWfssssssshjxzo",
    "dsqquhhhhjjxxzzo",
    "dsqqujxxxzzzzpuo",
    "oduupoooooooooik",
    ".kkkkkkkkkkkkkk.",
]

# 2. fs-p1-marble-bust.png (16x32): Classical curly-haired scholar bust on fluted column pedestal
MARBLE_BUST_16X32 = [
    "................",
    ".....vWfWmo.....",
    "....vWfyfwno....",
    "...vWfwewlabo...",
    "...cfWffwwcbo...",
    "...vfwcWdcabo...",
    "....vfWewmbo....",
    "....vfwudnbo....",
    ".....vfwmbo.....",
    ".....ocwnco.....",
    "..vvWWfewwYgvo..",
    ".vWWffewmwfdbo..",
    ".cfwewmnwlacbo..",
    "..cfewnmlabcvo..",
    "...vfwmlbcbuo...",
    "....odvmmbpo....",
    ".....ocwbpo.....",
    "....vfwwlabo....",
    "..vWffeeewlabo..",
    ".vWWffffeewlcbo.",
    "..duupbbbbcpuo..",
    "..vfwcwecwlbco..",
    "..vfwcwecwlbco..",
    "..vfwcwecwlbco..",
    "..vfwcwecwlbco..",
    "..vfecwmcwnbco..",
    "..vfwwnnnmbbco..",
    ".vWWffssssshxzo.",
    ".dWWfssssshhjxzo",
    ".dsqqhhhhjjxxzzo",
    ".oduupooooooooik",
    "..kkkkkkkkkkkkk.",
]

# 3. fs-p1-sarcophagus.png (32x32): Royal medieval stone sarcophagus with sword & star lid relief + blind-arcade arches
SARCOPHAGUS_32X32 = [
    "................................",
    "................................",
    "...vvvvvvvvvvvvvvvvvvvvvvvvvo...",
    "..vWWWWWWWWWWWWffffffeeeeewlbo..",
    "..vWWffffffffffeeeeeewwwwnlcbo..",
    "..vWfewwwwwwwwwwwwwwwnnnmlbcbo..",
    "..vWfwwwwwwwwwwwwwwwwduwnmbcbo..",
    "..vWfwwwYwwwwwwWywwwwnndnmbcbo..",
    "..vWfwwyWyvwwwwWfpwwwnnmmmbcbo..",
    "..vWfwYWYWpwyWWfWWWWWWWWfmbcbo..",
    "..vWfwwgWcpwppvWllllllllpmbcbo..",
    "..vWfwwwgpwwwwwWfpupppppmmbcbo..",
    "..vWfwwwwwwwwwwnnmmmmmmbbbbcbo..",
    "..vWfewwwwnnnnnmmmmmmbbbbcccbo..",
    "..vWWfffffffffeeeeeewwwwllbcbo..",
    "..dffeeeeewwwwwnnnnnmmmmbbccpo..",
    "..dssssshhhhhhjjjjjjxxxxzzppuo..",
    "...ooopppduupppdooopppduupppo...",
    "...vssssshhhhhhjjjjjjxxxxzzpo...",
    "...vsfsdoosshhdooohhjjdoojxzo...",
    "...vWfdozxoWfdozxxoshdozxpszo...",
    "...vshduzxsshduzxxhhjdpzzxxzo...",
    "...vshduzxsshduzxxhhjdpzzxxzo...",
    "...vshduzxsshduzxxhhjdpzzxxzo...",
    "...vshsshhjshsshhjjhjhhjjxxzo...",
    "...dssssshhhhhhjjjjjjxxxxzzpo...",
    ".vvSSSstttttttsssssshhhhjjxxzo..",
    ".vSWWffsttdtttssssdshhhhjjdxzo..",
    ".dsqqqqMGhhuhhhhhhhuhjjjjjuxzo..",
    ".dqqjjjGFxxpxxxxxxxpxzzzzzppuo..",
    ".oduuupDFoooooooooooooooopppik..",
    "..kkkkkkkkkkkkkkkkkkkkkkkkkkkk..",
]

# 4. fs-p1-lion-statue.png (32x32): Guardian recumbent marble lion facing left on moulded 3/4 stone plinth
LION_STATUE_32X32 = [
    "................................",
    "................................",
    "................................",
    "........vWWfvo..................",
    "......vvWWfffevo................",
    ".....vWWfcvWfeewvo..............",
    "....vWWfeewWfyfewlbo............",
    "....cfdoWfncWffewlcbo...........",
    "...vWWfeewmcWfwewlabo...........",
    "...odWffwmbcWfwmcWlabvffeevo....",
    "....odppnmvcWfwncWfwbWWfffewbo..",
    "....vWffwmboWfencWfwlWffeewwlcv.",
    ".....vfwnbcoWfwmcWflcWfewwmWfabo",
    "......vcpbcoWfemcWmbcfewncwWlcb.",
    ".....vWffwncWfwmbWmbcfewmcbolbo.",
    ".....cfewmbcWfnmbmmbcfwwmlcbnbo.",
    "....vWfewmbpcwmbbccbcfewwmlbcbo.",
    "...vWWfewwmbcbbbbccpvfewwnmbcbo.",
    "..vWffewmduppccccccpodfwwnmbcvo.",
    ".vvWfwnbodWWffffeewbovWWfewmbco.",
    ".vSWdWdWodWdWdWfeewmbodWffwnczo.",
    ".vSSdupppodupppduupppooduuppxzo.",
    ".vSSstttttttttssssssshhhhjjxxzo.",
    ".vSWWffffssssssshhhhhhjjjjxxxzo.",
    "..duuupppppzzzzzzzzzzzzzzpppuo..",
    "..vssssshhhhhhjjjjjjxxxxzzzzpo..",
    "..vshuxxxxxxjjshuxxxxxxjjxzzpo..",
    "..vshuxhhhhhjjshuxhhhhhjjxzzpo..",
    ".vSSstttttttttssssssshhhhjjxxzo.",
    ".dsqqqqhhhhhhhjjjjjjxxxxxzzzzpo.",
    ".oduuuupppppoooooooooooooooppik.",
    "..kkkkkkkkkkkkkkkkkkkkkkkkkkkk..",
]

# 5. fs-p1-hint-tablet.png (16x32): Ancient inscribed arched stone stele with 3/4 depth, star crest, crack & moss tuft
HINT_TABLET_16X32 = [
    "................",
    "................",
    "................",
    "................",
    ".....vSSstto....",
    "...vvSWWffstxo..",
    "..vSWffssshdxzo.",
    "..vWfshhjjduxzo.",
    "..vWsjjYjjshxzo.",
    "..vWsjyYypjjxzo.",
    "..vWsjjgpjjjxzo.",
    "..vWshhhhhjjxzo.",
    "..vWsddddddpxzo.",
    "..vWssssssssxzo.",
    "..vWsddhddpdxzo.",
    "..vWsttsttstxzo.",
    "..vWsdhdddpdxzo.",
    "..vWsthttsttxzo.",
    "..vWsddpddhdxzo.",
    "..vWsttstthtxzo.",
    "..vWshddpddjxzo.",
    "..vWshttsttjxzo.",
    "..vWshhhhhjjxzo.",
    "..vshjjjjxxxzzo.",
    "..duuppppppppuo.",
    ".vSSstttttshxzo.",
    ".vSMGssssshhjxzo",
    ".dsGFMhhhhjjxxzo",
    ".dqDFGjjjjxxxzzo",
    ".odDFpxxxxMGzzpo",
    ".oduuooooooDFpik",
    "..kkkkkkkkkkkkk.",
]

SPRITES: list[tuple[str, tuple[int, int], list[str]]] = [
    ("fs-p1-statue.png", (16, 48), STATUE_16X48),
    ("fs-p1-marble-bust.png", (16, 32), MARBLE_BUST_16X32),
    ("fs-p1-sarcophagus.png", (32, 32), SARCOPHAGUS_32X32),
    ("fs-p1-lion-statue.png", (32, 32), LION_STATUE_32X32),
    ("fs-p1-hint-tablet.png", (16, 32), HINT_TABLET_16X32),
]


def load_allowed_palette(palette_path: Path) -> set[str]:
    data = json.loads(palette_path.read_text(encoding="utf-8"))
    allowed: set[str] = set()
    for colors in data["ramps"].values():
        for hex_str in colors:
            allowed.add(hex_str.lower())
    return allowed


def render_grid(rows: list[str], expected_size: tuple[int, int], name: str) -> Image.Image:
    exp_w, exp_h = expected_size
    if len(rows) != exp_h:
        raise ValueError(f"{name}: expected {exp_h} rows, got {len(rows)}")
    img = Image.new("RGBA", (exp_w, exp_h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != exp_w:
            raise ValueError(f"{name} row {y}: expected width {exp_w}, got {len(row)} ({row!r})")
        for x, ch in enumerate(row):
            if ch not in LEGEND:
                raise KeyError(f"{name} ({x},{y}): unknown legend token {ch!r}")
            px[x, y] = LEGEND[ch]
    return img


def verify_png(path: Path, expected_size: tuple[int, int], allowed_hex: set[str]) -> dict[str, object]:
    with Image.open(path) as im:
        rgba = im.convert("RGBA")
        size = rgba.size
        if size != expected_size:
            raise AssertionError(f"{path.name}: size {size} != expected {expected_size}")
        palette_violations = 0
        alpha_violations = 0
        pure_black = 0
        opaque_pixels = 0
        used_colors: set[str] = set()

        for r, g, b, a in rgba.getdata():
            if a not in (0, 255):
                alpha_violations += 1
            if a == 255:
                opaque_pixels += 1
                hex_code = f"#{r:02x}{g:02x}{b:02x}"
                used_colors.add(hex_code)
                if hex_code == "#000000":
                    pure_black += 1
                if hex_code not in allowed_hex:
                    palette_violations += 1

        if palette_violations != 0 or alpha_violations != 0 or pure_black != 0:
            raise AssertionError(
                f"{path.name} failed checks: pv={palette_violations}, av={alpha_violations}, pb={pure_black}"
            )
        return {
            "name": path.name,
            "path": str(path),
            "size": f"{size[0]}x{size[1]}",
            "opaque_pixels": opaque_pixels,
            "unique_colors": len(used_colors),
            "palette_violations": palette_violations,
            "alpha_violations": alpha_violations,
            "pure_black": pure_black,
        }


def main() -> None:
    allowed_hex = load_allowed_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for filename, expected_size, grid in SPRITES:
        out_path = OUT_DIR / filename
        img = render_grid(grid, expected_size, filename)
        img.save(out_path, format="PNG")
        stats = verify_png(out_path, expected_size, allowed_hex)
        print(
            f"OK {stats['name']} ({stats['size']}) | "
            f"colors={stats['unique_colors']} opaque={stats['opaque_pixels']} | "
            f"palette_violations={stats['palette_violations']} "
            f"alpha_violations={stats['alpha_violations']} "
            f"pure_black={stats['pure_black']}"
        )


if __name__ == "__main__":
    main()
