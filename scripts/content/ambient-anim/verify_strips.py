#!/usr/bin/env python3
"""
Verify generated horizontal N-frame PNG strips against a worker wave manifest.
Checks:
  1. File exists & exact size (W * frames, H)
  2. Frame 0 is 100% byte-identical to origPng
  3. Binary alpha only (0 or 255)
  4. No newly introduced pure black (#000000) pixels
  5. Real animation motion across frames (not frozen, every frame differs from prev or distinct >= 50% frames)
  6. Generates 4x nearest-neighbor animated GIF preview for visual QA
"""
import json, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]

def resolve_path(p: str, root: Path = ROOT) -> Path:
    path = Path(p)
    return path if path.is_absolute() else (root / path)

def normalized_rgba_bytes(img: Image.Image) -> bytes:
    """Zero RGB on alpha-0 pixels so invisible RGB differences never count as visible motion."""
    data = bytearray(img.tobytes())
    for i in range(0, len(data), 4):
        if data[i + 3] == 0:
            data[i] = 0
            data[i + 1] = 0
            data[i + 2] = 0
    return bytes(data)

def validate_strip_item(it: dict, root: Path = ROOT, write_gif: bool = False):
    """Return (ok: bool, error_reason: str | None) for one manifest item."""
    orig_p = resolve_path(it["origPng"], root)
    sp = resolve_path(it["stripPng"], root)
    if not orig_p.exists():
        return False, f"MISSING origPng ({orig_p})"
    if not sp.exists():
        return False, f"MISSING stripPng ({sp})"
    orig = Image.open(orig_p).convert("RGBA")
    W, H = orig.size
    N = it["frames"]
    fps = it["fps"]
    strip = Image.open(sp).convert("RGBA")
    if strip.size != (W * N, H):
        return False, f"BAD SIZE {strip.size}, expected {(W * N, H)}"

    f0 = strip.crop((0, 0, W, H))
    if f0.tobytes() != orig.tobytes():
        return False, "FRAME 0 MISMATCH (must equal origPng byte-for-byte)"

    orig_px = orig.load()
    orig_has_black = set()
    for y in range(H):
        for x in range(W):
            r, g, b, a = orig_px[x, y]
            if a == 255 and r == 0 and g == 0 and b == 0:
                orig_has_black.add((x, y))

    spx = strip.load()
    alpha_bad = 0
    black_bad = 0
    frames_imgs = [f0]
    frame_bytes = [normalized_rgba_bytes(f0)]
    for fi in range(1, N):
        fr = strip.crop((fi * W, 0, (fi + 1) * W, H))
        frames_imgs.append(fr)
        frame_bytes.append(normalized_rgba_bytes(fr))
        for y in range(H):
            for x in range(W):
                r, g, b, a = spx[fi * W + x, y]
                if a not in (0, 255):
                    alpha_bad += 1
                elif a == 255 and r == 0 and g == 0 and b == 0 and (x, y) not in orig_has_black:
                    black_bad += 1

    if alpha_bad > 0:
        return False, f"NON-BINARY ALPHA: {alpha_bad}px"
    if black_bad > 0:
        return False, f"NEW PURE BLACK #000000: {black_bad}px"

    unique_frames = len(set(frame_bytes))
    if unique_frames < max(4, N // 2):
        return False, f"TOO STATIC: only {unique_frames}/{N} unique frames"

    f0_norm = frame_bytes[0]
    max_diff = 0
    for fi in range(1, N):
        fn_norm = frame_bytes[fi]
        d = 0
        for i in range(0, len(f0_norm), 4):
            if fn_norm[i:i + 4] != f0_norm[i:i + 4]:
                d += 1
        if d > max_diff:
            max_diff = d
    if max_diff < 4:
        return False, f"BARELY MOVES: max_diff={max_diff}px"

    if write_gif:
        scale = 4 if max(W, H) <= 48 else (3 if max(W, H) <= 80 else 2)
        gif_frames = []
        for fr in frames_imgs:
            bg = Image.new("RGBA", (W, H), (28, 30, 38, 255))
            bg.alpha_composite(fr)
            gif_frames.append(bg.resize((W * scale, H * scale), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
        gif_path = resolve_path(it["gifPath"], root)
        gif_path.parent.mkdir(parents=True, exist_ok=True)
        gif_frames[0].save(
            gif_path, save_all=True, append_images=gif_frames[1:],
            duration=max(60, int(1000 / max(1, fps))), loop=0,
        )
    return True, None

def verify_manifest(manifest_path: str):
    m = json.load(open(resolve_path(manifest_path), encoding="utf-8"))
    items = m["items"]
    passed = 0
    failed = []
    for it in items:
        ok, reason = validate_strip_item(it, ROOT, write_gif=True)
        if ok:
            passed += 1
        else:
            failed.append((it["slug"], reason))

    print(f"VERIFY {manifest_path}: PASS {passed}/{len(items)}, FAIL {len(failed)}")
    for slug, reason in failed:
        print(f"  FAIL {slug}: {reason}")
    return 0 if not failed else 1

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: verify_strips.py <manifest.json> [...]")
        sys.exit(2)
    rc = 0
    for mp in sys.argv[1:]:
        rc |= verify_manifest(mp)
    sys.exit(rc)
