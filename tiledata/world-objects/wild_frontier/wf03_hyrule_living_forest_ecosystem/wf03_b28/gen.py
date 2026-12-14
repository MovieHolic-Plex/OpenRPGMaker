#!/usr/bin/env python3
"""Generate wild_frontier wf03_b28 forest fungi micro-batch (4 sprites, OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b28/pieces"
TARGET_IDS = (
    "wf-w03-fungi-sunshroom-red",
    "wf-w03-fungi-zapshroom-gold",
    "wf-w03-fungi-rushroom-ledge",
    "wf-w03-fungi-hylian-pair",
)


def paint_ascii(cv: MaterialCanvas, ox: int, oy: int, rows: list[str], leg: dict[str, tuple[str, int]]) -> None:
    """Paint a hand-sculpted stepped pixel cluster map onto MaterialCanvas."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                mat, tone = leg[ch]
                cv.P(ox + dx, oy + dy, mat, tone)


def paint_stalk(cv: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str = "cream", under_t: int = 1) -> None:
    """Chunky 2-4px 3/4 mushroom stalk: lit left, mid core, shaded right, dark under-cap crease."""
    for dy in range(h):
        for dx in range(w):
            if dy == 0:
                t = under_t if dx > 0 else under_t + 1
            elif dx == 0:
                t = 5 if dy < h - 1 else 4
            elif dx == w - 1:
                t = 1 if dy > 1 else 0
            elif dx == 1 and w >= 4:
                t = 4
            else:
                t = 3 if dy < h - 1 else 2
            cv.P(x + dx, y + dy, mat, t)


def build_sunshroom_red(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fungi-sunshroom-red (32x16): Warm 3/4 scarlet-and-orange flat-capped forest mushrooms."""
    cv = MaterialCanvas(32, 16, ramps)
    leg = {
        "Y": ("orange", 5), "O": ("orange", 4), "o": ("orange", 3),
        "R": ("red", 5), "r": ("red", 4), "m": ("red", 3), "d": ("red", 2), "k": ("red", 1), "g": ("red", 0),
        "M": ("moss", 4), "n": ("moss", 3), "s": ("moss", 2),
        "F": ("foliage", 4), "f": ("foliage", 2), "e": ("foliage", 1),
    }
    # 5 staggered 3/4 flat-table sunshroom caps + chunky 2-4px cream stalks
    paint_stalk(cv, 7, 6, 3, 6)
    paint_ascii(cv, 3, 2, [
        "..YYOOOrrr.",
        ".YYOOOrrrmm",
        "YOooorrmmmd",
        ".rrmmmmdddk",
        "..ddkkkkgg.",
    ], leg)

    paint_stalk(cv, 21, 5, 3, 7)
    paint_ascii(cv, 17, 1, [
        "..YYOOOrrr.",
        ".YYOOOrrmmm",
        "OOoormmmmmd",
        ".rrmmmddddk",
        "..ddkkkkggg",
    ], leg)

    paint_stalk(cv, 12, 10, 4, 4)
    paint_ascii(cv, 7, 5, [
        "..YYYOOOOrrrr.",
        ".YYYOOOOrrrmmm",
        "YYOOooorrmmmmd",
        "ROooorrmmmmddk",
        ".rrmmmmmddddk.",
        "..ddkkkkkkggg.",
    ], leg)

    paint_stalk(cv, 23, 10, 3, 4)
    paint_ascii(cv, 19, 6, [
        "..YYOOrrr..",
        ".YYOOrrrmm.",
        "gOoormmmmmd",
        ".kmmmmdddk.",
        "..ddkkkkgg.",
    ], leg)

    paint_stalk(cv, 4, 11, 2, 3)
    paint_ascii(cv, 2, 8, [
        ".YYOOr.",
        "YOOrmm.",
        "rmmddk.",
        ".dkkgg.",
    ], leg)

    paint_ascii(cv, 2, 12, [
        ".MMnn.FFff......MMnn.FFff..",
        "..nsfe.ffee.MMnn.sfe..ffee.",
    ], leg)
    cv.foot_shadow(3, 13, 26, h=2, mat="ink", t=0)
    return cv


def build_zapshroom_gold(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fungi-zapshroom-gold (32x16): Crisp 3/4 golden-yellow zig-zag rimmed mushrooms."""
    cv = MaterialCanvas(32, 16, ramps)
    leg = {
        "W": ("yellow", 5), "Y": ("yellow", 4), "y": ("yellow", 3),
        "a": ("orange", 4), "d": ("yellow", 2), "k": ("yellow", 1), "g": ("yellow", 0),
        "M": ("moss", 4), "n": ("moss", 3), "F": ("foliage", 3), "f": ("foliage", 2), "e": ("foliage", 1),
    }
    # 5 staggered golden zig-zag umbrella caps with chunky 2px lightning teeth
    paint_stalk(cv, 9, 6, 3, 7)
    paint_ascii(cv, 5, 1, [
        "...WWWYYYY..",
        "..WWWYYYYyy.",
        ".WWYYYyaayyd",
        "WWYYyyaayddk",
        "YYddggyddggk",
        ".kk..ggkk...",
    ], leg)

    paint_stalk(cv, 21, 7, 3, 6)
    paint_ascii(cv, 17, 2, [
        "...WWWYYYY..",
        "..WWWYYYYyy.",
        ".WWYYYyaayyd",
        "gWYYyyaayddk",
        "kYddggyddggk",
        ".kk..ggkk...",
    ], leg)

    paint_stalk(cv, 4, 10, 3, 4)
    paint_ascii(cv, 1, 6, [
        "..WWWYYY..",
        ".WWYYYYyy.",
        "WWYYyaaddk",
        "YYddgyyddk",
        ".kk..ggkk.",
    ], leg)

    paint_stalk(cv, 15, 10, 4, 4)
    paint_ascii(cv, 11, 6, [
        "...WWWWYYYY..",
        "..WWWYYYYyyy.",
        ".WWYYYyaaydd.",
        "WWYYyyaaydddk",
        "YYddggyddgddk",
        ".kk..ggkk..gg",
    ], leg)

    paint_stalk(cv, 26, 11, 2, 3)
    paint_ascii(cv, 23, 8, [
        "..WWYYY.",
        ".WWYYyyd",
        "gYYddydd",
        ".kk..ggk",
    ], leg)

    paint_ascii(cv, 2, 12, [
        "MMnn...FFff...MMnn..FFff...",
        ".nfee.ffee.MMnn.nfee..ffee.",
    ], leg)
    cv.foot_shadow(2, 13, 27, h=2, mat="ink", t=0)
    return cv


def build_rushroom_ledge(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fungi-rushroom-ledge (32x32): Mossy stone block sprouting purple-and-pink tiered cliff mushrooms."""
    cv = MaterialCanvas(32, 32, ramps)
    # Multi-lobed 3/4 crag stone block with 38% visible top plane & cluster grain
    cv.box3(6, 5, 19, 7, 16, "stone", tt=5, ft=3, back=False, edge=True, grain=True, seed=17)
    cv.box3(3, 8, 8, 5, 14, "stone", tt=5, ft=3, back=False, edge=True, grain=True, seed=31)
    cv.box3(20, 7, 8, 5, 16, "flagstone", tt=4, ft=2, back=False, edge=True, grain=True, seed=43)
    cv.box3(7, 19, 17, 3, 9, "stone", tt=4, ft=2, back=False, edge=True, grain=True, seed=59)
    for px, py in ((6, 5), (7, 5), (6, 6), (24, 5), (3, 8), (3, 9), (27, 7), (3, 21), (27, 22)):
        cv.P(px, py, None)
    cv.HL(8, 5, 11, "stone", 5)
    cv.HL(4, 8, 5, "stone", 5)
    cv.VL(3, 10, 6, "stone", 4)
    # Deep 2px cliff crevices for mushroom roots
    cv.R(8, 13, 6, 2, "stone", 0)
    cv.R(17, 12, 6, 2, "stone", 0)
    cv.R(10, 21, 5, 2, "stone", 1)
    cv.VL(19, 13, 6, "stone", 1)
    cv.HL(7, 27, 17, "stone", 0)

    moss_leg = {
        "L": ("moss", 5), "M": ("moss", 4), "m": ("moss", 3),
        "F": ("foliage", 4), "f": ("foliage", 3), "d": ("foliage", 2), "e": ("foliage", 1),
    }
    paint_ascii(cv, 4, 4, [
        "....LLLMMMMmm...........",
        "..LLLMMMMmmmFFff........",
        ".LLMMMMmmmFFFfffd..MMmm.",
        ".MMMMmmmffdddeee..MMMmmf",
        "MMmmmffdd.........mmffde",
        ".mmffd..................",
    ], moss_leg)
    paint_ascii(cv, 4, 26, [
        "MMmm.........MMmm...FFff",
        ".mmfdd.MMmm...mmfdd.ffde",
        "..fdee..mmfd...fdee.fdee",
    ], moss_leg)

    # 5 tiered purple-and-pink cliff Rushroom fans on curved 2-3px kinari stalks
    shroom_leg = {
        "W": ("pink", 5), "P": ("pink", 4), "p": ("pink", 3), "m": ("pink", 2),
        "q": ("concrete", 1), "v": ("rooftile", 1), "u": ("ink", 1),
        "S": ("kinari", 5), "s": ("kinari", 3), "k": ("kinari", 1),
    }
    paint_ascii(cv, 1, 9, [
        "..WWWPPP..",
        ".WWPPPppqq",
        "WWPPppmmvv",
        ".pmmqvvvu.",
        "..uvvvuu..",
        "....SSsk..",
        ".....SSsk.",
        "......ssk.",
    ], shroom_leg)
    paint_ascii(cv, 14, 7, [
        "..WWWWPPPP..",
        ".WWWPPPPppq.",
        "WWPPPpppmqvv",
        "WPPppmmqqvvv",
        ".ppmmqvvvuu.",
        "..uvvvuuuu..",
        "....SSsk....",
        "....SSsk....",
        "....ssk.....",
    ], shroom_leg)
    paint_ascii(cv, 22, 14, [
        "..WWWPPP..",
        ".WWPPPppqq",
        "uWPPppmmvv",
        ".vmmqvvvu.",
        "..SSskuu..",
        ".SSsk.....",
        ".ssk......",
    ], shroom_leg)
    paint_ascii(cv, 5, 15, [
        "..WWWPPPP..",
        ".WWPPPPppq.",
        "WWPPppmmqvv",
        ".pmmqvvvuu.",
        "..uvvvuuu..",
        "....SSsk...",
        "....SSsk...",
        ".....ssk...",
    ], shroom_leg)
    paint_ascii(cv, 16, 20, [
        "..WWPPP..",
        ".WWPPPppq",
        "WPPppmmvv",
        ".pmqvvvu.",
        "..SSsku..",
        "..SSsk...",
        "...ssk...",
    ], shroom_leg)

    cv.foot_shadow(4, 28, 24, h=2, mat="ink", t=0)
    cv.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return cv


def build_hylian_pair(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fungi-hylian-pair (16x16): Pair of 3/4 classic orange-tan woodland mushrooms."""
    cv = MaterialCanvas(16, 16, ramps)
    leg = {
        "C": ("cream", 5), "Y": ("orange", 5), "O": ("orange", 4), "o": ("orange", 3),
        "t": ("floorwood", 4), "b": ("floorwood", 3), "d": ("orange", 2), "k": ("orange", 1), "g": ("wood", 1),
        "M": ("moss", 4), "m": ("moss", 3), "f": ("foliage", 2), "e": ("foliage", 1),
    }
    paint_stalk(cv, 4, 7, 4, 6)
    paint_ascii(cv, 1, 1, [
        "..YYYOOO...",
        ".YYCCOOott.",
        "YYCCOOoobbd",
        "YOOooCCbbdk",
        ".obbbbdddk.",
        "..ddkkkggg.",
    ], leg)

    paint_stalk(cv, 10, 11, 3, 3)
    paint_ascii(cv, 7, 6, [
        "..YYOOO.",
        ".YYCCoot",
        "gYOOobbd",
        "kobbbddk",
        ".ddkkgg.",
    ], leg)

    paint_ascii(cv, 1, 12, [
        ".MMm....mff...",
        "..mfee.mfee.Mm",
    ], leg)
    cv.foot_shadow(2, 13, 12, h=2, mat="ink", t=0)
    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    _ = tex_cluster
    builders = (
        ("wf-w03-fungi-sunshroom-red", build_sunshroom_red),
        ("wf-w03-fungi-zapshroom-gold", build_zapshroom_gold),
        ("wf-w03-fungi-rushroom-ledge", build_rushroom_ledge),
        ("wf-w03-fungi-hylian-pair", build_hylian_pair),
    )
    assert tuple(k for k, _ in builders) == TARGET_IDS
    for piece_id, fn in builders:
        cv = fn(ramps)
        cv.save(OUT_DIR / f"{piece_id}.png")


if __name__ == "__main__":
    main()
