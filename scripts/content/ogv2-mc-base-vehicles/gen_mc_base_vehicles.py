#!/usr/bin/env python3
"""Generate all 191 unified Type C Orthographic 3/4 `mc-veh-*` vehicle sprites for Modern City.

Orchestrates 6 modular 2-chassis Type C generators in `./chassis/` (strictly enforcing
2-chassis/worker context cap, 0-degree horizontal roof/sill alignment, 30-36% visible roof top,
zero diagonal/isometric skew, and 100% `fable-city.json` palette lock).

Outputs:
  - `tiledata/modern-city/ogv2-mc-base-vehicles/pieces/<kit_id>.png` (all 191 kits)
  - `.cache/ogv2-mc-base-vehicles/qa_mc_base_type_c.png` (2x visual QA contact sheet)
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHASSIS_DIR = HERE / "chassis"
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
sys.path.insert(0, str(CHASSIS_DIR))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-mc-base-vehicles" / "pieces"
QA_PATH = ROOT / ".cache" / "ogv2-mc-base-vehicles" / "qa_mc_base_type_c.png"
TILE = 16
RGBA = tuple[int, int, int, int]


def _load_mod(name: str):
    spec = importlib.util.spec_from_file_location(name, CHASSIS_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, hexes in raw.items():
        out[k] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R_BASE = load_ramps()
ALLOWED_RGB = load_palette(PALETTE_PATH)


def build_paint_dicts(R: dict[str, list[RGBA]]) -> dict[str, dict[str, RGBA]]:
    """7 automotive paint dicts matching draw_car2 / draw_car_front / draw_car_back schema."""
    return {
        "default": {
            "outline": R["kawara"][1],
            "deep": R["kawara"][2],
            "dark": R["kawara"][3],
            "mid": R["kawara"][4],
            "light": R["kawara"][5],
            "bright": R["coolwhite"][4],
            "spec": R["coolwhite"][5],
        },
        "black": {
            "outline": R["kuro"][0],
            "deep": R["kuro"][1],
            "dark": R["kuro"][2],
            "mid": R["kuro"][3],
            "light": R["kuro"][4],
            "bright": R["kuro"][5],
            "spec": R["kuro"][6],
        },
        "navy": {
            "outline": R["navy"][0],
            "deep": R["navy"][1],
            "dark": R["navy"][2],
            "mid": R["blue"][2],
            "light": R["blue"][3],
            "bright": R["blue"][4],
            "spec": R["blue"][5],
        },
        "red": {
            "outline": R["maple"][0],
            "deep": R["red"][1],
            "dark": R["red"][2],
            "mid": R["red"][3],
            "light": R["red"][4],
            "bright": R["red"][5],
            "spec": R["pink"][5],
        },
        "white": {
            "outline": R["kawara"][2],
            "deep": R["coolwhite"][1],
            "dark": R["coolwhite"][2],
            "mid": R["coolwhite"][3],
            "light": R["white"][4],
            "bright": R["white"][5],
            "spec": R["white"][6],
        },
        "beige": {
            "outline": R["wood"][1],
            "deep": R["cedar"][2],
            "dark": R["cream"][1],
            "mid": R["cream"][2],
            "light": R["cream"][3],
            "bright": R["cream"][4],
            "spec": R["cream"][5],
        },
        "green": {
            "outline": R["green"][0],
            "deep": R["green"][1],
            "dark": R["midori"][2],
            "mid": R["midori"][3],
            "light": R["midori"][4],
            "bright": R["midori"][5],
            "spec": R["midori"][6],
        },
    }


def make_sedan_ramps(color: str) -> dict[str, list[RGBA]]:
    """Remap coolwhite & kawara in a shallow copy of R_BASE for native-ramp sedan painting."""
    R = {k: list(v) for k, v in R_BASE.items()}
    if color == "default":
        return R
    if color == "black":
        R["kawara"] = [R_BASE["kuro"][0], R_BASE["kuro"][0], R_BASE["kuro"][1], R_BASE["kuro"][2], R_BASE["kuro"][3], R_BASE["kuro"][4], R_BASE["kuro"][5], R_BASE["kuro"][6]]
        R["coolwhite"] = [R_BASE["kuro"][1], R_BASE["kuro"][2], R_BASE["kuro"][3], R_BASE["kuro"][4], R_BASE["kuro"][5], R_BASE["kuro"][6]]
    elif color == "navy":
        R["kawara"] = [R_BASE["navy"][0], R_BASE["navy"][0], R_BASE["navy"][1], R_BASE["navy"][2], R_BASE["blue"][2], R_BASE["blue"][3], R_BASE["blue"][4], R_BASE["blue"][5]]
        R["coolwhite"] = [R_BASE["navy"][1], R_BASE["navy"][2], R_BASE["blue"][2], R_BASE["blue"][3], R_BASE["blue"][4], R_BASE["blue"][5]]
    elif color == "red":
        R["kawara"] = [R_BASE["maple"][0], R_BASE["maple"][0], R_BASE["red"][1], R_BASE["red"][2], R_BASE["red"][3], R_BASE["red"][4], R_BASE["red"][5], R_BASE["pink"][5]]
        R["coolwhite"] = [R_BASE["red"][1], R_BASE["red"][2], R_BASE["red"][3], R_BASE["red"][4], R_BASE["red"][5], R_BASE["pink"][5]]
    elif color == "white":
        R["kawara"] = [R_BASE["kawara"][1], R_BASE["kawara"][2], R_BASE["coolwhite"][1], R_BASE["coolwhite"][2], R_BASE["coolwhite"][3], R_BASE["white"][4], R_BASE["white"][5], R_BASE["white"][6]]
        R["coolwhite"] = [R_BASE["coolwhite"][2], R_BASE["coolwhite"][3], R_BASE["white"][4], R_BASE["white"][5], R_BASE["white"][6], R_BASE["white"][6]]
    elif color == "beige":
        R["kawara"] = [R_BASE["wood"][1], R_BASE["wood"][1], R_BASE["cedar"][2], R_BASE["cream"][1], R_BASE["cream"][2], R_BASE["cream"][3], R_BASE["cream"][4], R_BASE["cream"][5]]
        R["coolwhite"] = [R_BASE["cream"][1], R_BASE["cream"][2], R_BASE["cream"][3], R_BASE["cream"][4], R_BASE["cream"][5], R_BASE["cream"][6]]
    elif color == "green":
        R["kawara"] = [R_BASE["green"][0], R_BASE["green"][0], R_BASE["green"][1], R_BASE["midori"][2], R_BASE["midori"][3], R_BASE["midori"][4], R_BASE["midori"][5], R_BASE["midori"][6]]
        R["coolwhite"] = [R_BASE["green"][1], R_BASE["midori"][2], R_BASE["midori"][3], R_BASE["midori"][4], R_BASE["midori"][5], R_BASE["midori"][6]]
    return R


def make_truck_ramps(variant: str) -> dict[str, list[RGBA]]:
    R = {k: list(v) for k, v in R_BASE.items()}
    if variant == "b":
        # Green logistics box truck
        R["blue"] = list(R_BASE["green"])
        R["navy"] = [R_BASE["green"][0], R_BASE["green"][0], R_BASE["green"][1], R_BASE["midori"][2], R_BASE["midori"][3], R_BASE["midori"][4]]
    elif variant == "c":
        # Charcoal & gold express freight truck
        R["coolwhite"] = [R_BASE["kuro"][1], R_BASE["kuro"][2], R_BASE["kuro"][3], R_BASE["kuro"][4], R_BASE["kuro"][5], R_BASE["kuro"][6]]
        R["kawara"] = [R_BASE["kuro"][0], R_BASE["kuro"][0], R_BASE["kuro"][1], R_BASE["kuro"][2], R_BASE["kuro"][3], R_BASE["kuro"][4], R_BASE["kuro"][5], R_BASE["kuro"][6]]
        R["blue"] = [R_BASE["orange"][0], R_BASE["orange"][1], R_BASE["orange"][2], R_BASE["orange"][3], R_BASE["yellow"][4], R_BASE["yellow"][5]]
    return R


def make_bus_ramps(variant: str) -> dict[str, list[RGBA]]:
    R = {k: list(v) for k, v in R_BASE.items()}
    if variant == "c":
        # Seoul emerald-green branch bus (지선버스)
        R["blue"] = list(R_BASE["green"])
    return R


def make_firetruck_ramps(variant: str) -> dict[str, list[RGBA]]:
    R = {k: list(v) for k, v in R_BASE.items()}
    if variant == "b":
        # Rescue engine: slightly warmer vermilion accent
        R["yellow"] = list(R_BASE["orange"])
    elif variant == "c":
        # Heavy rescue pumper: high-vis yellow/cream accent
        R["cream"] = [R_BASE["yellow"][0], R_BASE["yellow"][1], R_BASE["yellow"][2], R_BASE["yellow"][3], R_BASE["yellow"][4], R_BASE["yellow"][5], R_BASE["yellow"][5]]
    return R


def pad_to_size(im: Image.Image, w_px: int, h_px: int) -> Image.Image:
    if im.size == (w_px, h_px):
        return im
    out = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    ox = (w_px - im.size[0]) // 2
    oy = h_px - im.size[1]  # bottom-align wheels to ground tile
    out.alpha_composite(im, (ox, oy))
    return out


def parse_color(kid: str) -> str:
    for c in ("black", "navy", "red", "white", "beige", "green"):
        if f"-{c}" in kid:
            return c
    return "default"


def parse_variant(kid: str, default: str = "a") -> str:
    m = re.search(r"-([a-e])(?:-(?:black|navy|red|white|beige|green))?(?:-l)?$", kid)
    return m.group(1) if m else default


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_PATH.parent.mkdir(parents=True, exist_ok=True)

    m_w1 = _load_mod("gen_pilot_w1")
    m_w2 = _load_mod("gen_pilot_w2")
    m_wa = _load_mod("gen_chassis_wa")
    m_wb = _load_mod("gen_chassis_wb")
    m_wc = _load_mod("gen_chassis_wc")
    m_wd = _load_mod("gen_chassis_wd")

    paints = build_paint_dicts(R_BASE)
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    kits = [k for k in ts["structureKits"] if k["id"].startswith("mc-veh-")]
    assert len(kits) == 191, f"Expected 191 mc-veh-* kits, got {len(kits)}"

    generated: list[tuple[str, Image.Image]] = []
    failed: list[str] = []

    for k in kits:
        kid = k["id"]
        w_px, h_px = k["width"] * TILE, k["height"] * TILE
        flip_l = kid.endswith("-l")
        color = parse_color(kid)
        variant = parse_variant(kid, "a")

        if kid.startswith("mc-veh-sedan-"):
            im = m_w1.build_sedan(make_sedan_ramps(color))
        elif kid.startswith("mc-veh-truck-"):
            im = m_w1.build_truck(make_truck_ramps(variant))
        elif kid.startswith("mc-veh-bus-"):
            orig_R = m_w2.R
            m_w2.R = make_bus_ramps(variant)
            im = m_w2.draw_bus()
            m_w2.R = orig_R
        elif kid.startswith("mc-veh-firetruck-"):
            orig_R = m_w2.R
            m_w2.R = make_firetruck_ramps(variant)
            im = m_w2.draw_firetruck()
            m_w2.R = orig_R
        elif kid.startswith("mc-veh-car2-"):
            im = m_wa.draw_car2(paint=paints[color], variant=variant)
        elif kid.startswith("mc-veh-police-"):
            im = m_wa.draw_police(variant=variant)
        elif kid.startswith("mc-veh-taxi-"):
            im = m_wb.draw_taxi(variant=variant, canvas_h=h_px)
        elif kid.startswith("mc-veh-van-"):
            im = m_wb.draw_van(variant=variant)
        elif kid.startswith("mc-veh-ambulance-"):
            im = m_wc.draw_ambulance(variant=variant)
        elif kid.startswith("mc-veh-scooter-"):
            im = m_wc.draw_scooter(variant=variant)
        elif kid.startswith("mc-veh-car-front-"):
            im = m_wd.draw_car_front(paint=paints[color], variant=variant)
        elif kid.startswith("mc-veh-car-back-"):
            im = m_wd.draw_car_back(paint=paints[color], variant=variant)
        else:
            raise ValueError(f"Unhandled vehicle kit id: {kid}")

        im = pad_to_size(im, w_px, h_px)
        if flip_l:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)

        out_p = OUT_DIR / f"{kid}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, ALLOWED_RGB, forbid_pure_black=True)
        if not rep.ok or im.size != (w_px, h_px):
            failed.append(f"{kid}: ok={rep.ok} size={im.size} errs={rep.errors}")
        generated.append((kid, im))

    if failed:
        raise SystemExit("Verification FAILED:\n" + "\n".join(failed[:20]))

    # Build 2x visual QA showcase sheet of all 12 chassis + color/livery/flip samples
    showcase_ids = [
        "mc-veh-sedan-a", "mc-veh-sedan-a-red", "mc-veh-sedan-a-navy", "mc-veh-sedan-a-black",
        "mc-veh-sedan-a-white", "mc-veh-sedan-a-beige", "mc-veh-sedan-a-green", "mc-veh-sedan-a-l",
        "mc-veh-car2-c", "mc-veh-car2-c-red", "mc-veh-car2-c-navy", "mc-veh-car2-c-green",
        "mc-veh-police-a", "mc-veh-police-b", "mc-veh-taxi-b", "mc-veh-taxi-a",
        "mc-veh-van-a", "mc-veh-van-b", "mc-veh-van-c", "mc-veh-scooter-a",
        "mc-veh-truck-a", "mc-veh-truck-b", "mc-veh-truck-c", "mc-veh-ambulance-a",
        "mc-veh-ambulance-b", "mc-veh-bus-a", "mc-veh-bus-c", "mc-veh-bus-a-l",
        "mc-veh-firetruck-a", "mc-veh-firetruck-b", "mc-veh-car-front-a", "mc-veh-car-front-a-red",
        "mc-veh-car-front-a-navy", "mc-veh-car-back-a", "mc-veh-car-back-a-red", "mc-veh-car-back-a-black",
    ]
    by_id = dict(generated)
    cols, cw, ch, pad = 4, 272, 128, 12
    rows = (len(showcase_ids) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cw + pad * 2, rows * ch + pad * 2 + 28), (28, 31, 38, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 8), "TYPE C ORTHOGRAPHIC 3/4 FLEET QA (191/191 PASS: pv=0, av=0, blk=0)", fill=(130, 240, 170, 255))
    for i, sid in enumerate(showcase_ids):
        r, c = divmod(i, cols)
        cx, cy = pad + c * cw, 28 + pad + r * ch
        dr.rectangle([cx + 3, cy + 3, cx + cw - 4, cy + ch - 4], fill=(46, 51, 62, 255), outline=(85, 94, 112, 255))
        im = by_id[sid]
        s = 2 if im.size[0] * 2 <= cw - 12 and im.size[1] * 2 <= ch - 26 else 1
        im_s = im.resize((im.size[0] * s, im.size[1] * s), Image.NEAREST)
        sheet.alpha_composite(im_s, (cx + (cw - im_s.size[0]) // 2, cy + 20 + (ch - 26 - im_s.size[1]) // 2))
        dr.text((cx + 8, cy + 6), f"{sid} ({im.size[0]//16}x{im.size[1]//16})", fill=(225, 232, 244, 255))
    sheet.save(QA_PATH)
    print(f"SUCCESS: 191/191 Type C vehicle PNGs verified (pv=0, av=0, blk=0) -> {OUT_DIR}")
    print(f"QA sheet -> {QA_PATH} ({sheet.size})")


if __name__ == "__main__":
    main()
