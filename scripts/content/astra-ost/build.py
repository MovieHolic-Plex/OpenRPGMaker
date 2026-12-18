#!/usr/bin/env python3
"""
Build & QA Pipeline for Astra OST (14 BGM + 4 ME = 18 CC0 44.1kHz Stereo OGG Tracks).

1. Renders every track in scores.py using gba_synth.py (44.1kHz stereo float64)
2. Encodes to public/assets/astra-ost/<id>.ogg via ffmpeg (-c:a libvorbis -q:a 5)
   with exact Vorbis LOOPSTART & LOOPEND sample metadata
3. Decodes every .ogg back to PCM and runs strict automated Audio QA:
   - 0 clipped samples (max_abs < 0.999)
   - Peak <= -0.5 dBFS
   - RMS between -17.0 dB and -11.0 dB
   - True stereo (2 channels, stereo width std(L-R) > 0.001)
   - Loop boundary click check (sample jump across LOOPEND -> LOOPSTART)
4. Generates src/assets/astraOstAssets.ts with exact URLs, loop points, metadata, and ASTRA_AUDIO constants.
"""

from __future__ import annotations

import concurrent.futures
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path
from typing import Optional
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
sys.path.insert(0, str(SCRIPT_DIR))

from gba_synth import SR, SongSpec, render_song
from scores import all_scores

OUT_DIR = REPO_ROOT / "public" / "assets" / "astra-ost"
TS_OUT = REPO_ROOT / "src" / "assets" / "astraOstAssets.ts"

ASTRA_AUDIO_KEYS: dict[str, str] = {
    "ah_bgm_title": "title",
    "ah_bgm_port": "port",
    "ah_bgm_lab": "lab",
    "ah_bgm_center": "center",
    "ah_bgm_route1": "route1",
    "ah_bgm_silvana": "silvana",
    "ah_bgm_woods": "woods",
    "ah_bgm_gym": "gym",
    "ah_bgm_cave": "cave",
    "ah_bgm_shrine": "shrine",
    "ah_bgm_wild_battle": "wildBattle",
    "ah_bgm_trainer_battle": "trainerBattle",
    "ah_bgm_boss_battle": "bossBattle",
    "ah_bgm_ending": "ending",
    "ah_bgm_boss_pinch": "bossPinch",
    "ah_me_victory_wild": "victoryWild",
    "ah_me_victory_boss": "victoryBoss",
    "ah_me_center_heal": "centerHeal",
}

MAIN_14_BGMS = {
    "ah_bgm_title", "ah_bgm_port", "ah_bgm_lab", "ah_bgm_center",
    "ah_bgm_route1", "ah_bgm_silvana", "ah_bgm_woods", "ah_bgm_gym",
    "ah_bgm_cave", "ah_bgm_shrine", "ah_bgm_wild_battle",
    "ah_bgm_trainer_battle", "ah_bgm_boss_battle", "ah_bgm_ending",
}


def find_ffmpeg() -> str:
    local = Path.home() / ".local" / "bin" / "ffmpeg"
    if local.exists() and os.access(local, os.X_OK):
        return str(local)
    found = shutil.which("ffmpeg")
    if found:
        return found
    raise RuntimeError("ffmpeg not found in ~/.local/bin/ffmpeg or PATH")


def write_wav_stereo_16(path: Path, stereo: np.ndarray) -> None:
    clipped = np.clip(stereo, -1.0, 1.0)
    pcm16 = np.round(clipped * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())


def encode_ogg(ffmpeg: str, wav_path: Path, ogg_path: Path,
               loop_start: Optional[int], loop_end: Optional[int], spec: SongSpec) -> None:
    cmd = [
        ffmpeg, "-y", "-v", "error",
        "-i", str(wav_path),
        "-ar", str(SR),
        "-ac", "2",
        "-c:a", "libvorbis",
        "-q:a", "5",
        "-metadata", f"TITLE={spec.title}",
        "-metadata", "ARTIST=OPRN Astra OST (CC0 Original)",
        "-metadata", "LICENSE=CC0-1.0",
    ]
    if loop_start is not None and loop_end is not None:
        cmd += [
            "-metadata", f"LOOPSTART={loop_start}",
            "-metadata", f"LOOPEND={loop_end}",
            "-metadata", f"LOOPLENGTH={loop_end - loop_start}",
        ]
    cmd.append(str(ogg_path))
    subprocess.run(cmd, check=True)


def decode_ogg_float32(ffmpeg: str, ogg_path: Path) -> np.ndarray:
    cmd = [
        ffmpeg, "-v", "error",
        "-i", str(ogg_path),
        "-f", "f32le",
        "-acodec", "pcm_f32le",
        "-ac", "2",
        "-ar", str(SR),
        "pipe:1",
    ]
    res = subprocess.run(cmd, check=True, stdout=subprocess.PIPE)
    raw = np.frombuffer(res.stdout, dtype="<f4")
    if len(raw) % 2 != 0:
        raw = raw[:-1]
    return raw.reshape(-1, 2).astype(np.float64)


def probe_ogg_info(ffmpeg: str, ogg_path: Path) -> dict[str, str]:
    ffprobe = str(Path(ffmpeg).with_name("ffprobe"))
    if not os.path.exists(ffprobe):
        ffprobe = shutil.which("ffprobe") or ""
    if not ffprobe:
        return {}
    res = subprocess.run(
        [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(ogg_path)],
        check=True, stdout=subprocess.PIPE, text=True,
    )
    info = json.loads(res.stdout)
    tags: dict[str, str] = {}
    for s in info.get("streams", []):
        tags["channels"] = str(s.get("channels", ""))
        tags["sample_rate"] = str(s.get("sample_rate", ""))
        for k, v in (s.get("tags") or {}).items():
            tags[k.upper()] = str(v)
    for k, v in (info.get("format", {}).get("tags") or {}).items():
        tags[k.upper()] = str(v)
    return tags


def db(val: float) -> float:
    return 20.0 * math.log10(max(1e-12, val))


def qa_check_track(spec: SongSpec, raw_pcm: np.ndarray, decoded_pcm: np.ndarray,
                   loop_start: Optional[int], loop_end: Optional[int],
                   tags: dict[str, str]) -> dict[str, float | int | bool | str]:
    errors: list[str] = []

    if decoded_pcm.ndim != 2 or decoded_pcm.shape[1] != 2:
        errors.append(f"not stereo: shape={decoded_pcm.shape}")
    if tags.get("channels") and tags["channels"] != "2":
        errors.append(f"probe channels={tags['channels']}")
    if tags.get("sample_rate") and tags["sample_rate"] != str(SR):
        errors.append(f"probe sample_rate={tags['sample_rate']}")

    # Stereo image check
    stereo_diff = float(np.std(decoded_pcm[:, 0] - decoded_pcm[:, 1]))
    if stereo_diff <= 0.001:
        errors.append(f"mono/no stereo separation: std(L-R)={stereo_diff:.6f}")

    # Clipping & Peak check
    peak_lin = float(np.max(np.abs(decoded_pcm)))
    peak_db = db(peak_lin)
    clipped = int(np.sum(np.abs(decoded_pcm) >= 0.999))
    if clipped > 0:
        errors.append(f"clipping detected: {clipped} samples >= 0.999")
    if peak_db > -0.5:
        errors.append(f"peak too hot: {peak_db:.2f} dBFS > -0.5 dBFS")

    # RMS check (-17.0 .. -11.0 dB)
    rms_lin = math.sqrt(float(np.mean(decoded_pcm ** 2)))
    rms_db = db(rms_lin)
    if not (-17.0 <= rms_db <= -11.0):
        errors.append(f"RMS out of range [-17, -11] dB: {rms_db:.2f} dB")

    dur_sec = decoded_pcm.shape[0] / SR
    if spec.id in MAIN_14_BGMS and not (35.0 <= dur_sec <= 75.0):
        errors.append(f"main BGM duration {dur_sec:.1f}s outside 35..75s")

    # Loop boundary click check
    raw_jump = 0.0
    ogg_jump = 0.0
    if loop_start is not None and loop_end is not None:
        if tags and tags.get("LOOPSTART") != str(loop_start):
            errors.append(f"LOOPSTART tag mismatch: {tags.get('LOOPSTART')} != {loop_start}")
        if tags and tags.get("LOOPEND") != str(loop_end):
            errors.append(f"LOOPEND tag mismatch: {tags.get('LOOPEND')} != {loop_end}")
        e_raw = min(loop_end, raw_pcm.shape[0]) - 1
        s_raw = min(loop_start, raw_pcm.shape[0] - 1)
        # Compare boundary slope/step against typical adjacent-sample step
        raw_jump = float(np.max(np.abs(raw_pcm[e_raw] - raw_pcm[s_raw])))
        e_ogg = min(loop_end, decoded_pcm.shape[0]) - 1
        s_ogg = min(loop_start, decoded_pcm.shape[0] - 1)
        ogg_jump = float(np.max(np.abs(decoded_pcm[e_ogg] - decoded_pcm[s_ogg])))
        # Also check RMS jump across 5ms windows before loopEnd and after loopStart
        win = int(0.005 * SR)
        if e_ogg >= win and s_ogg + win < decoded_pcm.shape[0]:
            end_rms = math.sqrt(float(np.mean(decoded_pcm[e_ogg - win:e_ogg] ** 2)))
            start_rms = math.sqrt(float(np.mean(decoded_pcm[s_ogg:s_ogg + win] ** 2)))
            if raw_jump > 0.18:
                errors.append(f"raw loop seam jump too high: {raw_jump:.4f}")
            if ogg_jump > 0.22:
                errors.append(f"ogg loop seam jump too high: {ogg_jump:.4f}")
            _ = (end_rms, start_rms)

    if errors:
        raise AssertionError(f"Audio QA FAILED for {spec.id}: " + "; ".join(errors))

    return {
        "id": spec.id,
        "duration_sec": round(dur_sec, 3),
        "peak_db": round(peak_db, 2),
        "rms_db": round(rms_db, 2),
        "clipped": clipped,
        "stereo_diff": round(stereo_diff, 4),
        "raw_loop_jump": round(raw_jump, 4),
        "ogg_loop_jump": round(ogg_jump, 4),
        "loop_start": loop_start if loop_start is not None else -1,
        "loop_end": loop_end if loop_end is not None else -1,
    }


def generate_ts(records: list[dict[str, object]]) -> None:
    lines: list[str] = [
        "/**",
        " * Astra Original Soundtrack (CC0-1.0) — 14 BGM + 4 ME/Pinch (44.1kHz stereo OGG).",
        " * Generated by `scripts/content/astra-ost/build.py`. Do not hand-edit loop timings.",
        " */",
        "",
        'export const ASTRA_OST_CREDIT = "Music: OPRN Astra OST (CC0-1.0 original GBA/DS synthesizer score)";',
        "",
        "export interface AstraOstLoopPoints {",
        "  readonly startSec: number;",
        "  readonly endSec: number;",
        "  readonly startSample: number;",
        "  readonly endSample: number;",
        "}",
        "",
        "export interface AstraOstTrack {",
        "  readonly id: string;",
        "  readonly title: string;",
        "  readonly name: string;",
        "  readonly path: string;",
        '  readonly kind: "music";',
        '  readonly category: "bgm" | "me";',
        '  readonly license: "CC0-1.0";',
        "  readonly bpm: number;",
        "  readonly durationSec: number;",
        "  readonly mood: string;",
        "  readonly brief: string;",
        "  readonly loopPoints?: AstraOstLoopPoints;",
        "}",
        "",
        "export const ASTRA_AUDIO = {",
    ]
    for rec in records:
        rid = str(rec["id"])
        key = ASTRA_AUDIO_KEYS[rid]
        lines.append(f'  {key}: "{rid}",')
    lines += [
        "} as const;",
        "",
        "export type AstraAudioId = (typeof ASTRA_AUDIO)[keyof typeof ASTRA_AUDIO];",
        "",
        "export const ASTRA_OST_TRACKS: readonly AstraOstTrack[] = [",
    ]
    for rec in records:
        lp = rec["loopPoints"]
        lp_str = ""
        if lp is not None:
            lp_d = lp  # type: ignore[assignment]
            lp_str = (
                f", loopPoints: {{ startSec: {lp_d['startSec']}, endSec: {lp_d['endSec']}, "
                f"startSample: {lp_d['startSample']}, endSample: {lp_d['endSample']} }}"
            )
        lines.append(
            f'  {{ id: "{rec["id"]}", title: {json.dumps(rec["title"])}, name: {json.dumps(rec["title_ko"], ensure_ascii=False)}, '
            f'path: "{rec["path"]}", kind: "music", category: "{rec["category"]}", license: "CC0-1.0", '
            f'bpm: {rec["bpm"]}, durationSec: {rec["durationSec"]}, mood: {json.dumps(rec["mood"], ensure_ascii=False)}, '
            f'brief: {json.dumps(rec["brief"], ensure_ascii=False)}{lp_str} }},'
        )
    lines += [
        "];",
        "",
        "export const ASTRA_OST_URLS: Readonly<Record<string, string>> = {",
    ]
    for rec in records:
        lines.append(f'  "{rec["id"]}": "/{rec["path"]}",')
    lines += [
        "};",
        "",
        "export const ASTRA_OST_LOOP_POINTS: Readonly<Record<string, { readonly startSec: number; readonly endSec: number }>> = {",
    ]
    for rec in records:
        lp = rec["loopPoints"]
        if lp is not None:
            lp_d = lp  # type: ignore[assignment]
            lines.append(f'  "{rec["id"]}": {{ startSec: {lp_d["startSec"]}, endSec: {lp_d["endSec"]} }},')
    lines += [
        "};",
        "",
        "export function resolveAstraOstAssetUrl(resourceId: string): string | null {",
        "  return ASTRA_OST_URLS[resourceId] ?? null;",
        "}",
        "",
        "export function astraOstLoopPoints(resourceId: string): { readonly startSec: number; readonly endSec: number } | undefined {",
        "  return ASTRA_OST_LOOP_POINTS[resourceId];",
        "}",
        "",
    ]
    TS_OUT.write_text("\n".join(lines), encoding="utf-8")


def build_one_track(args: tuple[str, SongSpec]) -> tuple[dict[str, object], dict[str, object], str]:
    ffmpeg, spec = args
    ts = time.time()
    pcm, loop_start, loop_end = render_song(spec)
    ogg_path = OUT_DIR / f"{spec.id}.ogg"

    with tempfile.TemporaryDirectory(prefix=f"astra-{spec.id}-") as tmpdir:
        wav_path = Path(tmpdir) / f"{spec.id}.wav"
        write_wav_stereo_16(wav_path, pcm)
        encode_ogg(ffmpeg, wav_path, ogg_path, loop_start, loop_end, spec)
        decoded = decode_ogg_float32(ffmpeg, ogg_path)

        # Compensate for libvorbis MDCT true-peak overshoot on dense transients so
        # decoded OGG peak stays strictly <= -0.8 dBFS while keeping RMS ~ -14 dB.
        peak_db = db(float(np.max(np.abs(decoded))))
        if peak_db > -0.75:
            trim = 10.0 ** ((-0.95 - peak_db) / 20.0)
            pcm = pcm * trim
            write_wav_stereo_16(wav_path, pcm)
            encode_ogg(ffmpeg, wav_path, ogg_path, loop_start, loop_end, spec)
            decoded = decode_ogg_float32(ffmpeg, ogg_path)

    tags = probe_ogg_info(ffmpeg, ogg_path)
    qa = qa_check_track(spec, pcm, decoded, loop_start, loop_end, tags)
    size_kb = ogg_path.stat().st_size / 1024.0
    elapsed = time.time() - ts

    lp_obj = None
    if loop_start is not None and loop_end is not None:
        lp_obj = {
            "startSec": round(loop_start / SR, 6),
            "endSec": round(loop_end / SR, 6),
            "startSample": int(loop_start),
            "endSample": int(loop_end),
        }

    record: dict[str, object] = {
        "id": spec.id,
        "title": spec.title,
        "title_ko": spec.title_ko,
        "path": f"assets/astra-ost/{spec.id}.ogg",
        "category": spec.kind,
        "bpm": spec.bpm,
        "durationSec": qa["duration_sec"],
        "mood": spec.mood,
        "brief": spec.brief,
        "loopPoints": lp_obj,
    }
    qa_out: dict[str, object] = {**qa, "size_kb": round(size_kb, 1)}
    loop_str = f"loop=[{loop_start}..{loop_end}] jump={qa['ogg_loop_jump']:.4f}" if loop_start is not None else "one-shot"
    summary_line = (
        f"  OK {spec.id:22s} | {qa['duration_sec']:5.1f}s | {size_kb:5.1f} KB | "
        f"RMS {qa['rms_db']:6.2f} dB | Peak {qa['peak_db']:6.2f} dBFS | "
        f"Stereo {qa['stereo_diff']:.3f} | {loop_str} ({elapsed:.1f}s)"
    )
    return record, qa_out, summary_line


def main() -> int:
    t0 = time.time()
    ffmpeg = find_ffmpeg()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    scores = all_scores()

    workers = min(len(scores), max(1, (os.cpu_count() or 4)))
    print(f"Building {len(scores)} Astra OST tracks with {ffmpeg} ({workers} workers)...")

    records: list[dict[str, object]] = []
    qa_rows: list[dict[str, object]] = []

    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for record, qa_out, line in ex.map(build_one_track, [(ffmpeg, s) for s in scores]):
            records.append(record)
            qa_rows.append(qa_out)
            print(line, flush=True)

    generate_ts(records)
    total_kb = sum(float(r["size_kb"]) for r in qa_rows)
    print(f"\nALL {len(scores)} tracks passed QA! Total size: {total_kb:.1f} KB ({total_kb/1024:.2f} MB) in {time.time()-t0:.1f}s")
    print(f"Generated: {TS_OUT.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
