#!/usr/bin/env python3
"""Codex gpt-image-2-codex 1536x1024 시트 전/후처리:
  --prep <stem> <out_ref.png>              : 기존 도트 full+bust를 마젠타 좌/우 4x 참조 패널로 합성
  --bake <raw.png> <stem> [--style pixel-hd|smooth] : 크로마키 → 좌/우 분리 → 144px 도트(기본) 또는 256px Smooth 저장
"""
import argparse
import json
import sys
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PORTRAITS = ROOT / "public/assets/shared/portraits"

SPECS = {
    "pixel-hd": {"bust_h": 144, "full_tall_h": 288, "full_squat_h": 144, "full_max_w": 192, "colors": 128},
    "smooth": {"bust_h": 256, "full_tall_h": 512, "full_squat_h": 256, "full_max_w": 320, "colors": 256},
}


def flood_bg(is_mag: np.ndarray) -> np.ndarray:
    h, w = is_mag.shape
    bg = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if is_mag[0, x]:
            bg[0, x] = True
            q.append((0, x))
        if is_mag[h - 1, x]:
            bg[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_mag[y, 0] and not bg[y, 0]:
            bg[y, 0] = True
            q.append((y, 0))
        if is_mag[y, w - 1] and not bg[y, w - 1]:
            bg[y, w - 1] = True
            q.append((y, w - 1))
    while q:
        y, x = q.popleft()
        if y > 0 and is_mag[y - 1, x] and not bg[y - 1, x]:
            bg[y - 1, x] = True
            q.append((y - 1, x))
        if y + 1 < h and is_mag[y + 1, x] and not bg[y + 1, x]:
            bg[y + 1, x] = True
            q.append((y + 1, x))
        if x > 0 and is_mag[y, x - 1] and not bg[y, x - 1]:
            bg[y, x - 1] = True
            q.append((y, x - 1))
        if x + 1 < w and is_mag[y, x + 1] and not bg[y, x + 1]:
            bg[y, x + 1] = True
            q.append((y, x + 1))
    return bg


def dilate(m: np.ndarray, iters: int = 1) -> np.ndarray:
    out = m.copy()
    for _ in range(iters):
        p = np.pad(out, 1, mode="constant", constant_values=False)
        out = out | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return out


def key_magenta(src_path: Path, smooth_alpha: bool = False) -> Image.Image:
    im = Image.open(src_path).convert("RGBA")
    a = np.array(im)
    rgb = a[..., :3].astype(np.float32)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    d = np.sqrt((r - 255.0) ** 2 + g ** 2 + (b - 255.0) ** 2)
    is_mag = (d < 115.0) | ((r > 155) & (b > 155) & (g < np.minimum(r, b) - 55) & (np.abs(r - b) < 70))
    pocket = (d < 90.0) | ((r > 180) & (b > 180) & (g < 85) & (np.abs(r - b) < 50))
    bg = flood_bg(is_mag) | pocket
    fg = ~bg
    ring1 = fg & dilate(bg, 1)
    band = fg & dilate(bg, 3)
    spill = np.clip(np.minimum(r, b) - g - 12.0, 0.0, None)
    out = a.copy()
    out[..., 0] = np.where(band, np.clip(r - spill * 0.95, 0, 255), r).astype(np.uint8)
    out[..., 2] = np.where(band, np.clip(b - spill * 0.95, 0, 255), b).astype(np.uint8)
    if smooth_alpha:
        alpha = np.where(bg, 0.0, 255.0)
        alpha = np.where(ring1, np.clip(255.0 - spill * 1.5, 80.0, 255.0), alpha)
        out[..., 3] = alpha.astype(np.uint8)
    else:
        out[..., 3] = np.where(bg, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def split_lr(im: Image.Image) -> tuple[Image.Image, Image.Image]:
    arr = np.array(im)
    col = (arr[..., 3] > 32).sum(axis=0)
    w = arr.shape[1]
    lo, hi = int(w * 0.24), int(w * 0.72)
    mid = col[lo:hi]
    zeros = np.where(mid <= 2)[0]
    if len(zeros):
        splits = np.where(np.diff(zeros) > 1)[0] + 1
        best = max(np.split(zeros, splits), key=len)
        sx = lo + int(best[len(best) // 2])
    else:
        sx = lo + int(np.argmin(mid))

    def crop_nz(sub: Image.Image) -> Image.Image:
        bb = sub.getbbox()
        return sub.crop(bb) if bb else sub

    return crop_nz(im.crop((0, 0, sx, im.height))), crop_nz(im.crop((sx, 0, im.width, im.height)))


def target_size(im: Image.Image, kind: str, style: str) -> tuple[int, int]:
    spec = SPECS[style]
    w, h = im.size
    if kind == "bust":
        th = spec["bust_h"]
        return max(1, round(w * th / h)), th
    if h / max(1, w) >= 1.5:
        th = spec["full_tall_h"]
        return max(1, round(w * th / h)), th
    th = spec["full_squat_h"]
    tw = max(1, round(w * th / h))
    if tw > spec["full_max_w"]:
        tw = spec["full_max_w"]
        th = max(1, round(h * tw / w))
    return tw, th


def bake_one(im: Image.Image, kind: str, style: str) -> Image.Image:
    im = im.convert("RGBA")
    tw, th = target_size(im, kind, style)
    colors = SPECS[style]["colors"]
    if style == "smooth":
        res = im.resize((tw, th), Image.Resampling.LANCZOS)
        return res.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    arr = np.array(im)
    fg = arr[..., 3] >= 128
    rgb = arr[..., :3].copy()
    for _ in range(3):
        filled = rgb.copy()
        nfg = fg.copy()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sfg = np.roll(np.roll(fg, dy, axis=0), dx, axis=1)
            srgb = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1)
            take = (~nfg) & sfg
            filled[take] = srgb[take]
            nfg |= take
        rgb, fg = filled, nfg
    rgb_s = Image.fromarray(rgb, "RGB").resize((tw, th), Image.Resampling.BOX)
    a_s = im.split()[3].resize((tw, th), Image.Resampling.BOX).point(lambda v: 255 if v >= 128 else 0)
    merged = Image.merge("RGBA", (*rgb_s.split(), a_s))
    return merged.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)


def prep_ref(stem: str, out_path: Path) -> None:
    d = PORTRAITS / stem
    bust_p = d / "bust-base.png"
    full_p = d / "full-base.png"
    if not bust_p.exists():
        raise FileNotFoundError(f"Missing {bust_p}")
    bust = Image.open(bust_p).convert("RGBA")
    full = Image.open(full_p).convert("RGBA") if full_p.exists() else bust
    # Compose clean 960x640 magenta reference sheet (LEFT = full 4x, RIGHT = bust 6x)
    canvas = Image.new("RGBA", (960, 640), (255, 0, 255, 255))
    f_h = 560
    f_w = min(400, max(1, round(full.width * f_h / full.height)))
    f_h = max(1, round(full.height * f_w / full.width))
    f_s = full.resize((f_w, f_h), Image.Resampling.NEAREST)
    canvas.alpha_composite(f_s, ((440 - f_w) // 2, (640 - f_h) // 2))

    b_h = 480
    b_w = min(440, max(1, round(bust.width * b_h / bust.height)))
    b_h = max(1, round(bust.height * b_w / bust.width))
    b_s = bust.resize((b_w, b_h), Image.Resampling.NEAREST)
    canvas.alpha_composite(b_s, (480 + (460 - b_w) // 2, 640 - b_h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, optimize=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prep", nargs=2, metavar=("STEM", "OUT_PNG"))
    ap.add_argument("--bake", nargs=2, metavar=("RAW_PNG", "STEM"))
    ap.add_argument("--style", choices=["pixel-hd", "smooth"], default="pixel-hd")
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args()

    if args.prep:
        prep_ref(args.prep[0], Path(args.prep[1]))
        print(json.dumps({"ok": True, "ref": args.prep[1]}))
        return

    if args.bake:
        raw_p, stem = Path(args.bake[0]), args.bake[1]
        rgba = key_magenta(raw_p, smooth_alpha=(args.style == "smooth"))
        full_im, bust_im = split_lr(rgba)
        if full_im.width < 32 or bust_im.width < 32:
            print(json.dumps({"ok": False, "error": f"split failed: full={full_im.size}, bust={bust_im.size}"}))
            sys.exit(1)
        dst = args.out_dir if args.out_dir else (PORTRAITS / stem)
        dst.mkdir(parents=True, exist_ok=True)
        bust_out = bake_one(bust_im, "bust", args.style)
        full_out = bake_one(full_im, "full", args.style)
        bp = dst / "bust-base.png"
        fp = dst / "full-base.png"
        bust_out.save(bp, optimize=True)
        full_out.save(fp, optimize=True)
        print(json.dumps({
            "ok": True,
            "stem": stem,
            "style": args.style,
            "bust": {"size": list(bust_out.size), "bytes": bp.stat().st_size},
            "full": {"size": list(full_out.size), "bytes": fp.stat().st_size},
        }))
        return

    ap.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
