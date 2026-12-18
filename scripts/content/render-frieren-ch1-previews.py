#!/usr/bin/env python3
"""Render real composited screenshots of Map 1 & Map 2 (full map + real 20x15 in-game camera viewport!).

Renders all 4 OPRN layers (`lowerTiles -> lowerOverlayTiles -> upperTiles -> upperOverlayTiles`),
panorama skies, Frieren & Fern 24x32 walking sprites, and meteor/petals overlays.
"""
import base64
import io
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
PROTO_DIR = ROOT / "qa-runs/frieren-pilot/prototype"
PROJECT_JSON = PROTO_DIR / "frieren-ch1-prototype.project.json"
PANO_DIR = ROOT / "public/assets/panoramas"


def decode_data_url(data_url: str) -> Image.Image:
    _, b64 = data_url.split(",", 1)
    return Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")


def crop_charset_frame(sheet: Image.Image, char_idx: int, direction_row: int = 2, pat: int = 1) -> Image.Image:
    cx = (char_idx % 4) * 72
    cy = (char_idx // 4) * 128
    fx = cx + pat * 24
    fy = cy + direction_row * 32
    return sheet.crop((fx, fy, fx + 24, fy + 32))


def draw_meteor_overlay(im: Image.Image) -> None:
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    meteors = [
        (56, 10, 42), (128, 6, 48), (210, 14, 44), (280, 8, 52),
        (356, 12, 46), (432, 8, 44), (92, 34, 34), (176, 38, 38),
        (254, 32, 42), (324, 36, 40), (410, 40, 36), (34, 48, 28),
        (232, 54, 32), (382, 56, 30),
    ]
    for mx, my, length in meteors:
        x0, y0 = mx, my
        x1, y1 = mx - length, my + int(length * 0.50)
        d.line([(x0, y0), (x1, y1)], fill=(120, 190, 255, 115), width=3)
        d.line([(x0, y0), (x1, y1)], fill=(235, 248, 255, 225), width=1)
        d.ellipse([x1 - 2, y1 - 2, x1 + 2, y1 + 2], fill=(255, 255, 255, 255))
    im.alpha_composite(overlay)


def draw_petals_overlay(im: Image.Image, count: int = 34) -> None:
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    w, h = im.size
    for i in range(count):
        px = (i * 61 + 23) % (w - 12) + 6
        py = (i * 43 + 13) % (h - 12) + 6
        col = (158, 206, 255, 195) if i % 2 == 0 else (225, 238, 255, 215)
        d.polygon([(px, py - 2), (px + 2, py), (px, py + 2), (px - 2, py)], fill=col)
    im.alpha_composite(overlay)


def render_map(
    proj: dict,
    map_id: str,
    chipset: Image.Image,
    party_sheet: Image.Image,
    actors: list[tuple[int, int, int, int]],
    weather: str | None = None,
    cam_tile_rect: tuple[int, int, int, int] | None = None,
) -> tuple[Path, Path]:
    m = proj["maps"][map_id]
    w, h, ts = m["width"], m["height"], m["tileSize"]
    cols = chipset.width // ts
    canvas = Image.new("RGBA", (w * ts, h * ts), (20, 26, 40, 255))

    # 1) Panorama background
    bg_id = (m.get("background") or {}).get("imageId")
    if bg_id:
        pano_path = PANO_DIR / f"{bg_id}.png"
        if pano_path.exists():
            pano = Image.open(pano_path).convert("RGBA")
            scale = max(canvas.width / pano.width, canvas.height / pano.height)
            rw, rh = max(1, int(round(pano.width * scale))), max(1, int(round(pano.height * scale)))
            canvas.alpha_composite(pano.resize((rw, rh), Image.Resampling.NEAREST), (0, 0))
            if bg_id == "oprn-pano-sky-day":
                for cld in ["oprn-pano-sky-day-clouds-far.png", "oprn-pano-sky-day-clouds-near.png"]:
                    cp = PANO_DIR / cld
                    if cp.exists():
                        canvas.alpha_composite(Image.open(cp).convert("RGBA").resize((rw, rh), Image.Resampling.NEAREST), (0, 0))
            elif bg_id == "oprn-pano-night":
                for star_name in ["oprn-pano-night-stars-far.png", "oprn-pano-night-stars-near.png"]:
                    sp = PANO_DIR / star_name
                    if sp.exists():
                        canvas.alpha_composite(Image.open(sp).convert("RGBA").resize((rw, rh), Image.Resampling.NEAREST), (0, 0))

    # 2) Lower + LowerOverlay + Upper layers
    for layer_key in ["lowerTiles", "lowerOverlayTiles", "upperTiles"]:
        layer = m.get(layer_key)
        if not layer:
            continue
        for y in range(h):
            for x in range(w):
                tid = layer[y * w + x]
                if tid is None or tid < 0:
                    continue
                if layer_key == "lowerTiles" and tid == 0:
                    continue
                sx, sy = (tid % cols) * ts, (tid // cols) * ts
                canvas.alpha_composite(chipset.crop((sx, sy, sx + ts, sy + ts)), (x * ts, y * ts))

    # 3) Actors (Frieren + Fern) placed before upperOverlayTiles so arch/canopies frame them cleanly!
    for char_idx, dir_row, tx, ty in actors:
        spr = crop_charset_frame(party_sheet, char_idx, dir_row, 1)
        px = tx * ts + (ts - 24) // 2
        py = (ty + 1) * ts - 32
        canvas.alpha_composite(spr, (px, py))

    # 4) UpperOverlay layer (forest canopies & stone gazebo arch framing!)
    up_ov = m.get("upperOverlayTiles")
    if up_ov:
        for y in range(h):
            for x in range(w):
                tid = up_ov[y * w + x]
                if tid is None or tid < 0:
                    continue
                sx, sy = (tid % cols) * ts, (tid // cols) * ts
                canvas.alpha_composite(chipset.crop((sx, sy, sx + ts, sy + ts)), (x * ts, y * ts))

    # 5) Weather overlay
    if weather == "meteor":
        draw_meteor_overlay(canvas)
    elif weather == "petals":
        draw_petals_overlay(canvas)

    # Save full map (2x)
    full_path = PROTO_DIR / f"preview_{map_id}_x2.png"
    canvas.resize((canvas.width * 2, canvas.height * 2), Image.Resampling.NEAREST).save(full_path, "PNG")

    # Save real in-game 20x15 camera viewport (3x nearest -> 960x720, matches 1024x768 @ 3.2x!)
    cx0, cy0, cw, ch = cam_tile_rect or (0, 0, min(20, w), min(15, h))
    vp = canvas.crop((cx0 * ts, cy0 * ts, (cx0 + cw) * ts, (cy0 + ch) * ts))
    vp_path = PROTO_DIR / f"viewport_{map_id}_x3.png"
    vp.resize((vp.width * 3, vp.height * 3), Image.Resampling.NEAREST).save(vp_path, "PNG")
    return full_path, vp_path


def main():
    proj = json.loads(PROJECT_JSON.read_text(encoding="utf-8"))
    chipset = decode_data_url(proj["assets"]["uploaded"]["asset_frieren_ch1_chipset"]["dataUrl"])
    party_sheet = decode_data_url(proj["assets"]["uploaded"]["frieren_party_charset"]["dataUrl"])

    f1, v1 = render_map(
        proj, "map_himmel_plaza", chipset, party_sheet,
        actors=[(0, 0, 15, 12), (1, 0, 16, 13)],  # Frieren & Fern facing Grand Himmel Statue
        weather="petals",
        cam_tile_rect=(2, 2, 20, 15),  # In-game viewport: Chapel + Cottage + Well + Grand Statue Square!
    )
    f2, v2 = render_map(
        proj, "map_meteor_canyon", chipset, party_sheet,
        actors=[(0, 0, 14, 7), (1, 0, 15, 7)],  # Standing under Gazebo Arch watching Meteor Shower!
        weather="meteor",
        cam_tile_rect=(3, 1, 20, 15),  # In-game viewport: Night Meteor Sky + Arch + Camp Tent + Campfire!
    )
    print("Rendered full:", f1, f2)
    print("Rendered 20x15 viewports:", v1, v2)


if __name__ == "__main__":
    main()
