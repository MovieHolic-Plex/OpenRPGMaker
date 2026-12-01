#!/usr/bin/env python3
"""Codex gpt-image-2-codex 시트 전/후처리:
  --prep <stem> <out_ref.png>                         : 기존 도트 full+bust를 마젠타 좌/우 참조 패널로 합성
  --prep-bust <raw_base.png> <out_bust.png>           : 생성된 원화에서 오른쪽 흉상만 깔끔히 추출(표정 2x2 시트 참조용)
  --bake <raw.png> <stem> [--style both|pixel-hd|smooth]
                                                      : 크로마키 → 좌/우 분리 → portraits/(144px) + portraits-smooth/(256px) 저장
  --bake-exprs <raw_2x2.png> <stem> [--style both|pixel-hd|smooth]
                                                      : 2x2 표정 시트(happy/sad/angry/surprised) → 양쪽 폴더에 4표정 저장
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
PORTRAITS_SMOOTH = ROOT / "public/assets/shared/portraits-smooth"

SPECS = {
    "pixel-hd": {"bust_h": 144, "full_tall_h": 288, "full_squat_h": 144, "full_max_w": 192, "colors": 128},
    "smooth": {"bust_h": 256, "full_tall_h": 512, "full_squat_h": 256, "full_max_w": 320, "colors": 256},
}

EXPR_GRID_ORDER = ("happy", "sad", "angry", "surprised")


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


def key_magenta(src_path: Path, smooth_alpha: bool = False) -> tuple[Image.Image, float]:
    im = Image.open(src_path).convert("RGBA")
    a = np.array(im)
    rgb = a[..., :3].astype(np.float32)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    d = np.sqrt((r - 255.0) ** 2 + g ** 2 + (b - 255.0) ** 2)
    is_mag = (d < 115.0) | ((r > 155) & (b > 155) & (g < np.minimum(r, b) - 55) & (np.abs(r - b) < 70))
    pocket = (d < 90.0) | ((r > 180) & (b > 180) & (g < 85) & (np.abs(r - b) < 50))
    bg = flood_bg(is_mag) | pocket
    bg_frac = float(bg.mean())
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
    return Image.fromarray(out, "RGBA"), bg_frac


def find_split_coord(proj: np.ndarray, lo_frac: float, hi_frac: float) -> tuple[int, int]:
    n = len(proj)
    lo, hi = int(n * lo_frac), int(n * hi_frac)
    mid = proj[lo:hi]
    zeros = np.where(mid <= 2)[0]
    if len(zeros):
        splits = np.where(np.diff(zeros) > 1)[0] + 1
        best = max(np.split(zeros, splits), key=len)
        coord = lo + int(best[len(best) // 2])
        return coord, int(proj[coord])
    idx = int(np.argmin(mid))
    return lo + idx, int(mid[idx])


def crop_nz(sub: Image.Image) -> Image.Image:
    bb = sub.getbbox()
    return sub.crop(bb) if bb else sub


def split_lr(im: Image.Image) -> tuple[Image.Image, Image.Image, int]:
    arr = np.array(im)
    col = (arr[..., 3] > 32).sum(axis=0)
    sx, gap_px = find_split_coord(col, 0.24, 0.72)
    return crop_nz(im.crop((0, 0, sx, im.height))), crop_nz(im.crop((sx, 0, im.width, im.height))), gap_px


def split_2x2(im: Image.Image) -> tuple[list[Image.Image], int, int]:
    arr = np.array(im)
    fg = arr[..., 3] > 32
    sx, gx = find_split_coord(fg.sum(axis=0), 0.35, 0.65)
    sy, gy = find_split_coord(fg.sum(axis=1), 0.35, 0.65)
    return [
        crop_nz(im.crop((0, 0, sx, sy))),
        crop_nz(im.crop((sx, 0, im.width, sy))),
        crop_nz(im.crop((0, sy, sx, im.height))),
        crop_nz(im.crop((sx, sy, im.width, im.height))),
    ], gx, gy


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


def bleed_rgb(im: Image.Image, steps: int = 3) -> Image.Image:
    arr = np.array(im)
    fg = arr[..., 3] >= 128
    rgb = arr[..., :3].copy()
    for _ in range(steps):
        filled = rgb.copy()
        nfg = fg.copy()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sfg = np.roll(np.roll(fg, dy, axis=0), dx, axis=1)
            srgb = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1)
            take = (~nfg) & sfg
            filled[take] = srgb[take]
            nfg |= take
        rgb, fg = filled, nfg
    return Image.fromarray(rgb, "RGB")


def bake_one(im: Image.Image, kind: str, style: str) -> Image.Image:
    im = im.convert("RGBA")
    tw, th = target_size(im, kind, style)
    colors = SPECS[style]["colors"]
    rgb_bled = bleed_rgb(im, steps=3)
    if style == "smooth":
        rgb_s = rgb_bled.resize((tw, th), Image.Resampling.LANCZOS)
        a_s = im.split()[3].resize((tw, th), Image.Resampling.LANCZOS)
        merged = Image.merge("RGBA", (*rgb_s.split(), a_s))
        return merged.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    rgb_s = rgb_bled.resize((tw, th), Image.Resampling.BOX)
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


def prep_style_ref(out_path: Path) -> None:
    src = PORTRAITS_SMOOTH / "purple-mage" / "bust-base.png"
    if not src.exists():
        src = PORTRAITS / "purple-mage" / "bust-base.png"
    im = Image.open(src).convert("RGBA")
    canvas = Image.new("RGBA", (320, 320), (255, 0, 255, 255))
    s = min(300 / max(1, im.width), 300 / max(1, im.height))
    nw, nh = max(1, round(im.width * s)), max(1, round(im.height * s))
    r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(r, ((320 - nw) // 2, 320 - nh))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, optimize=True)


def prep_bust_ref(raw_path: Path, out_path: Path) -> None:
    rgba, _ = key_magenta(raw_path, smooth_alpha=False)
    _, bust_im, _ = split_lr(rgba)
    canvas = Image.new("RGBA", (512, 512), (255, 0, 255, 255))
    scale = min(460 / max(1, bust_im.width), 480 / max(1, bust_im.height))
    bw, bh = max(1, round(bust_im.width * scale)), max(1, round(bust_im.height * scale))
    resized = bust_im.resize((bw, bh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(resized, ((512 - bw) // 2, 512 - bh))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, optimize=True)


def dest_dir(stem: str, style: str, out_dir: Path | None) -> Path:
    if out_dir is not None:
        return out_dir
    return (PORTRAITS_SMOOTH if style == "smooth" else PORTRAITS) / stem


def styles_for(mode: str) -> list[str]:
    return ["pixel-hd", "smooth"] if mode == "both" else [mode]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prep", nargs=2, metavar=("STEM", "OUT_PNG"))
    ap.add_argument("--prep-style", metavar="OUT_PNG")
    ap.add_argument("--prep-bust", nargs=2, metavar=("RAW_PNG", "OUT_PNG"))
    ap.add_argument("--bake", nargs=2, metavar=("RAW_PNG", "STEM"))
    ap.add_argument("--bake-exprs", nargs=2, metavar=("RAW_2X2_PNG", "STEM"))
    ap.add_argument("--style", choices=["both", "pixel-hd", "smooth"], default="both")
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args()

    if args.prep:
        prep_ref(args.prep[0], Path(args.prep[1]))
        print(json.dumps({"ok": True, "ref": args.prep[1]}))
        return

    if args.prep_style:
        prep_style_ref(Path(args.prep_style))
        print(json.dumps({"ok": True, "styleRef": args.prep_style}))
        return

    if args.prep_bust:
        prep_bust_ref(Path(args.prep_bust[0]), Path(args.prep_bust[1]))
        print(json.dumps({"ok": True, "bustRef": args.prep_bust[1]}))
        return

    if args.bake:
        raw_p, stem = Path(args.bake[0]), args.bake[1]
        summary: dict[str, object] = {"ok": True, "stem": stem, "style": args.style}
        for st in styles_for(args.style):
            rgba, bg_frac = key_magenta(raw_p, smooth_alpha=(st == "smooth"))
            if bg_frac < 0.22:
                print(json.dumps({"ok": False, "error": f"bad magenta background (bg_frac={bg_frac:.3f})"}))
                sys.exit(1)
            full_im, bust_im, gap_px = split_lr(rgba)
            if gap_px > 12:
                print(json.dumps({"ok": False, "error": f"left/right figures touch (gap_px={gap_px})"}))
                sys.exit(1)
            if full_im.width < 64 or full_im.height < 64 or bust_im.width < 100 or bust_im.height < 100:
                print(json.dumps({"ok": False, "error": f"split failed: full={full_im.size}, bust={bust_im.size}"}))
                sys.exit(1)
            bust_opaque = float((np.array(bust_im)[..., 3] > 32).mean())
            if bust_opaque > 0.94:
                print(json.dumps({"ok": False, "error": f"unkeyed bust rectangle (opaque={bust_opaque:.3f})"}))
                sys.exit(1)
            dst = dest_dir(stem, st, args.out_dir)
            dst.mkdir(parents=True, exist_ok=True)
            bust_out = bake_one(bust_im, "bust", st)
            full_out = bake_one(full_im, "full", st)
            bp = dst / "bust-base.png"
            fp = dst / "full-base.png"
            bust_out.save(bp, optimize=True)
            full_out.save(fp, optimize=True)
            summary[st] = {
                "bust": {"size": list(bust_out.size), "bytes": bp.stat().st_size},
                "full": {"size": list(full_out.size), "bytes": fp.stat().st_size},
                "bgFrac": round(bg_frac, 3),
                "gapPx": gap_px,
            }
        primary = summary.get("pixel-hd") or summary.get("smooth")
        summary["bust"] = primary["bust"]  # type: ignore[index]
        summary["full"] = primary["full"]  # type: ignore[index]
        print(json.dumps(summary))
        return

    if args.bake_exprs:
        raw_p, stem = Path(args.bake_exprs[0]), args.bake_exprs[1]
        summary = {"ok": True, "stem": stem, "style": args.style, "expressions": {}}
        for st in styles_for(args.style):
            rgba, bg_frac = key_magenta(raw_p, smooth_alpha=(st == "smooth"))
            if bg_frac < 0.18:
                print(json.dumps({"ok": False, "error": f"bad expr magenta background (bg_frac={bg_frac:.3f})"}))
                sys.exit(1)
            cells, gx, gy = split_2x2(rgba)
            if gx > 16 or gy > 16:
                print(json.dumps({"ok": False, "error": f"expr cells touch (gx={gx}, gy={gy})"}))
                sys.exit(1)
            dst = dest_dir(stem, st, args.out_dir)
            dst.mkdir(parents=True, exist_ok=True)
            per_style: dict[str, object] = {}
            for expr, cell in zip(EXPR_GRID_ORDER, cells):
                if cell.width < 64 or cell.height < 64:
                    print(json.dumps({"ok": False, "error": f"expr split failed for {expr}: {cell.size}"}))
                    sys.exit(1)
                cell_opaque = float((np.array(cell)[..., 3] > 32).mean())
                if cell_opaque > 0.94:
                    print(json.dumps({"ok": False, "error": f"unkeyed expr cell {expr} (opaque={cell_opaque:.3f})"}))
                    sys.exit(1)
                baked = bake_one(cell, "bust", st)
                out_p = dst / f"bust-{expr}.png"
                baked.save(out_p, optimize=True)
                per_style[expr] = {"size": list(baked.size), "bytes": out_p.stat().st_size}
            summary["expressions"][st] = per_style  # type: ignore[index]
        print(json.dumps(summary))
        return

    ap.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
