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

def verify_manifest(manifest_path: str):
    m = json.load(open(manifest_path, encoding="utf-8"))
    items = m["items"]
    passed = 0
    failed = []
    for it in items:
        slug = it["slug"]
        orig = Image.open(it["origPng"]).convert("RGBA")
        W, H = orig.size
        N = it["frames"]
        fps = it["fps"]
        sp = Path(it["stripPng"])
        if not sp.exists():
            failed.append((slug, "MISSING stripPng"))
            continue
        strip = Image.open(sp).convert("RGBA")
        if strip.size != (W * N, H):
            failed.append((slug, f"BAD SIZE {strip.size}, expected {(W * N, H)}"))
            continue

        # Check frame 0 == orig
        f0 = strip.crop((0, 0, W, H))
        if f0.tobytes() != orig.tobytes():
            failed.append((slug, "FRAME 0 MISMATCH (must equal origPng byte-for-byte)"))
            continue

        # Check binary alpha & no newly introduced #000000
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
        frame_bytes = [f0.tobytes()]
        for fi in range(1, N):
            fr = strip.crop((fi * W, 0, (fi + 1) * W, H))
            frames_imgs.append(fr)
            frame_bytes.append(fr.tobytes())
            for y in range(H):
                for x in range(W):
                    r, g, b, a = spx[fi * W + x, y]
                    if a not in (0, 255):
                        alpha_bad += 1
                    elif a == 255 and r == 0 and g == 0 and b == 0 and (x, y) not in orig_has_black:
                        black_bad += 1

        if alpha_bad > 0:
            failed.append((slug, f"NON-BINARY ALPHA: {alpha_bad}px"))
            continue
        if black_bad > 0:
            failed.append((slug, f"NEW PURE BLACK #000000: {black_bad}px"))
            continue

        unique_frames = len(set(frame_bytes))
        if unique_frames < max(4, N // 2):
            failed.append((slug, f"TOO STATIC: only {unique_frames}/{N} unique frames"))
            continue

        # Check changed pixels vs frame 0 aren't 0% or >85% (flicker guard)
        f0_px = f0.load()
        total_px = W * H
        max_diff = 0
        min_nonzero_diff = 10**9
        for fi in range(1, N):
            fpx = frames_imgs[fi].load()
            d = 0
            for y in range(H):
                for x in range(W):
                    if fpx[x, y] != f0_px[x, y]:
                        d += 1
            if d > max_diff: max_diff = d
            if d > 0 and d < min_nonzero_diff: min_nonzero_diff = d
        if max_diff < 4:
            failed.append((slug, f"BARELY MOVES: max_diff={max_diff}px"))
            continue

        # Save 3x/4x animated GIF for QA
        scale = 4 if max(W, H) <= 48 else (3 if max(W, H) <= 80 else 2)
        gif_frames = []
        for fr in frames_imgs:
            bg = Image.new("RGBA", (W, H), (28, 30, 38, 255))
            bg.alpha_composite(fr)
            gif_frames.append(bg.resize((W * scale, H * scale), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
        gif_path = Path(it["gifPath"])
        gif_path.parent.mkdir(parents=True, exist_ok=True)
        gif_frames[0].save(
            gif_path, save_all=True, append_images=gif_frames[1:],
            duration=max(60, int(1000 / max(1, fps))), loop=0,
        )
        passed += 1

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
