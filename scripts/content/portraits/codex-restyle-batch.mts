#!/usr/bin/env bun
/**
 * Codex CLI (gpt-image-2-codex) 일괄 초상 리스타일링 배치 스크립트.
 *
 * 기존 72px/64px 도트 초상(FantasyPeople 200 · ScarloxyPeople 136 · 기타 128 = 464종)의
 * 캐릭터 정체성(머리·눈·복장·색)을 그대로 유지하면서 고해상도 2D JRPG 원화(1536x1024)를 생성하고,
 * 기본 `--style both`로 **144px 128색 고밀도 도트(`public/assets/shared/portraits/`)**와
 * **256px Smooth 일러스트(`public/assets/shared/portraits-smooth/`)** 두 버전을 동시에 자동 키잉·설치한다.
 *
 * 5표정 캐스트 세트(`sc-blaze-ace` 등 32종)는 기본 원화 흉상을 참조해 2x2 표정 시트(happy/sad/angry/surprised)도
 * 자동으로 함께 생성·베이크하여 5표정 전체의 화풍·얼굴 일관성을 유지한다.
 *
 * 원화 PNG는 `.omo/asset-gen-tmp/codex-portraits/raw/<stem>.png`(및 `<stem>-exprs.png`)에 영구 보존되어
 * 중단 후 이어하기(resume) 및 재굽기가 API 재호출 없이 가능하다.
 *
 * 사용 예:
 *   bun scripts/content/portraits/codex-restyle-batch.mts --group fp --concurrency 8
 *   bun scripts/content/portraits/codex-restyle-batch.mts --only sc-blaze-ace,mon-m2-4 --style both
 *   bun scripts/content/portraits/codex-restyle-batch.mts --rebake-only --style both --group all
 */
import { existsSync, mkdirSync, readFileSync, unlinkSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { spawnSync } from "node:child_process";
import { generateCodexImage, hasCodexImageAuth } from "../../lib/codexImageRuntime.ts";
import {
  CAST_PORTRAIT_SETS,
  FANTASY_PEOPLE_PORTRAIT_SETS,
  PAIRED_CHARSET_PORTRAIT_SETS,
} from "../../../src/assets/sharedPortraitAssets.ts";

const ROOT = resolve(import.meta.dir, "../../..");
const WORK = resolve(ROOT, ".omo/asset-gen-tmp/codex-portraits");
const RAW_DIR = resolve(WORK, "raw");
const REF_DIR = resolve(WORK, "refs");
const STYLE_REF_PATH = resolve(REF_DIR, "_style_ref_magenta.png");
const BAKER = resolve(ROOT, "scripts/content/portraits/codex_bake_144.py");

interface Target {
  readonly stem: string;
  readonly name: string;
  readonly group: "fp" | "sc" | "other";
  readonly hasExprs: boolean;
}

function allTargets(): Target[] {
  const out: Target[] = [];
  for (const s of FANTASY_PEOPLE_PORTRAIT_SETS) out.push({ stem: s.stem, name: s.name, group: "fp", hasExprs: false });
  for (const s of PAIRED_CHARSET_PORTRAIT_SETS) {
    out.push({ stem: s.stem, name: s.name, group: s.stem.startsWith("sc-") ? "sc" : "other", hasExprs: false });
  }
  for (const s of CAST_PORTRAIT_SETS) {
    if (s.stem.startsWith("sc-")) out.push({ stem: s.stem, name: s.name, group: "sc", hasExprs: true });
  }
  return out;
}

function parseArgs(argv: string[]) {
  let group = "all";
  let only: string[] = [];
  let style: "both" | "pixel-hd" | "smooth" = "both";
  let concurrency = 8;
  let limit = 0;
  let dryRun = false;
  let rebakeOnly = false;
  let skipDone = false;
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i]!;
    if (a === "--group") group = argv[++i] ?? "all";
    else if (a === "--only") only = (argv[++i] ?? "").split(",").map((s) => s.trim()).filter(Boolean);
    else if (a === "--style") {
      const v = argv[++i];
      style = v === "smooth" ? "smooth" : v === "pixel-hd" ? "pixel-hd" : "both";
    }
    else if (a === "--concurrency") concurrency = Math.max(1, Math.min(16, Number(argv[++i] ?? 8) || 8));
    else if (a === "--limit") limit = Math.max(0, Number(argv[++i] ?? 0) || 0);
    else if (a === "--dry-run") dryRun = true;
    else if (a === "--rebake-only") rebakeOnly = true;
    else if (a === "--skip-done") skipDone = true;
  }
  return { group, only, style, concurrency, limit, dryRun, rebakeOnly, skipDone };
}

function runPython(args: string[]): Record<string, unknown> {
  const res = spawnSync("python3", [BAKER, ...args], { encoding: "utf8" });
  if (res.status !== 0) {
    throw new Error(`codex_bake_144.py failed: ${res.stderr || res.stdout}`);
  }
  return JSON.parse(res.stdout.trim()) as Record<string, unknown>;
}

function buildBasePrompt(t: Target): string {
  const isNonHuman = t.stem.startsWith("mon-") || t.stem.startsWith("ub-") || t.stem.startsWith("veh-") || t.stem.startsWith("rtp-animal-");
  const subjectNote = isNonHuman
    ? `Keep the exact non-human creature/monster/animal/vehicle anatomy, silhouette, materials, and proportions from Image 1 (NEVER turn creatures, animals, or vehicles into humans).`
    : `Keep the exact same character identity, gender, apparent age, hairstyle, hair color, eye color, facial features, outfit, accessories, and colors from Image 1.`;
  return [
    `Redraw the subject from Image 1 (${t.name}, id: ${t.stem}) into a polished, crisp high-resolution 2D JRPG character illustration sheet matching the clean dark anime linework and vivid cel-shading style of Image 2.`,
    `${subjectNote} Completely remove coarse low-res pixel blocks: render crisp dark outlines, expressive detailed eyes, rich cel-shaded highlights and shadows, zero JPEG artifacts, zero dithering.`,
    `Layout: landscape 3:2 sheet on a 100% flat uniform solid pure magenta (#FF00FF) chromakey background — NEVER use black, white, dark, or gradient backgrounds, NO glowing aura, NO drop shadows, NO floor, NO border, NO text, NO watermark.`,
    `LEFT half: full-body standing figure (entire body/vehicle fully inside canvas, slight 3/4 front view, natural stance matching Image 1's left figure).`,
    `RIGHT half: large tight close-up bust portrait (head, neck, shoulders and upper chest running cleanly to the bottom edge, slight 3/4 view matching Image 1's right figure identically).`,
    `Leave a wide, completely empty pure magenta (#FF00FF) vertical gap between the left full-body figure and the right bust so they NEVER touch.`,
  ].join(" ");
}

function buildExprPrompt(t: Target): string {
  return [
    `Create a clean 2x2 facial expression sheet of the EXACT same character bust from Image 1 (${t.name}, id: ${t.stem}).`,
    `Keep the EXACT same hairstyle, hair color, eye color, outfit, accessories, framing, angle, lighting, dark anime linework, and cel-shading style from Image 1 — ONLY change the facial expression (eyes, eyebrows, mouth).`,
    `Background: 100% flat uniform pure magenta (#FF00FF) with NO borders, NO dividing lines, NO text, NO labels, NO shadows.`,
    `Leave wide completely empty pure magenta (#FF00FF) vertical and horizontal gaps separating the 4 busts cleanly into a 2x2 grid so none of the 4 busts touch each other.`,
    `TOP-LEFT bust: HAPPY (bright joyful smile, cheerful eyes).`,
    `TOP-RIGHT bust: SAD (downcast sorrowful eyes, gentle frown, worried brows).`,
    `BOTTOM-LEFT bust: ANGRY (sharp furrowed brows, fierce glare, tense shouting or scowling mouth).`,
    `BOTTOM-RIGHT bust: SURPRISED (wide shocked eyes, raised eyebrows, open surprised mouth).`,
  ].join(" ");
}

async function generateWithRetry(
  label: string,
  params: Parameters<typeof generateCodexImage>[0],
): Promise<Buffer> {
  let lastErr = "";
  for (let attempt = 1; attempt <= 4; attempt += 1) {
    try {
      const res = await generateCodexImage(params);
      return Buffer.from(res.base64, "base64");
    } catch (err) {
      lastErr = err instanceof Error ? err.message : String(err);
      const waitMs = /429|rate|limit/i.test(lastErr) ? attempt * 8000 : attempt * 3500;
      console.error(`[retry ${attempt}/4] ${label}: ${lastErr}`);
      await new Promise((r) => setTimeout(r, waitMs));
    }
  }
  throw new Error(lastErr || "Codex image generation failed");
}

function alreadyBaked(t: Target, style: "both" | "pixel-hd" | "smooth"): boolean {
  const dirs = style === "both"
    ? [resolve(ROOT, "public/assets/shared/portraits", t.stem), resolve(ROOT, "public/assets/shared/portraits-smooth", t.stem)]
    : [resolve(ROOT, style === "smooth" ? "public/assets/shared/portraits-smooth" : "public/assets/shared/portraits", t.stem)];
  const rawOk = existsSync(resolve(RAW_DIR, `${t.stem}.png`)) && (!t.hasExprs || existsSync(resolve(RAW_DIR, `${t.stem}-exprs.png`)));
  if (!rawOk) return false;
  for (const d of dirs) {
    if (!existsSync(resolve(d, "bust-base.png")) || !existsSync(resolve(d, "full-base.png"))) return false;
    if (t.hasExprs) {
      for (const e of ["happy", "sad", "angry", "surprised"]) {
        if (!existsSync(resolve(d, `bust-${e}.png`))) return false;
      }
    }
  }
  return true;
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  mkdirSync(RAW_DIR, { recursive: true });
  mkdirSync(REF_DIR, { recursive: true });

  let list = allTargets();
  if (opts.only.length) {
    const set = new Set(opts.only);
    list = list.filter((t) => set.has(t.stem));
  } else if (opts.group !== "all") {
    list = list.filter((t) => t.group === opts.group);
  }
  if (opts.limit > 0) list = list.slice(0, opts.limit);

  console.log(`Targets: ${list.length} | group=${opts.group} | style=${opts.style} | concurrency=${opts.concurrency} | rebakeOnly=${opts.rebakeOnly} | skipDone=${opts.skipDone}`);
  if (opts.dryRun) {
    console.log(list.slice(0, 20).map((t) => `  ${t.stem} (${t.name})${t.hasExprs ? " [5expr]" : ""}`).join("\n"));
    return;
  }

  if (!opts.rebakeOnly && !(await hasCodexImageAuth())) {
    throw new Error("Codex CLI 인증(~/.codex/auth.json)을 찾을 수 없습니다.");
  }

  if (!existsSync(STYLE_REF_PATH)) runPython(["--prep-style", STYLE_REF_PATH]);
  const styleRefB64 = readFileSync(STYLE_REF_PATH).toString("base64");
  let nextIdx = 0;
  let okCount = 0;
  let cachedCount = 0;
  let skippedCount = 0;
  const failures: Array<{ stem: string; error: string }> = [];

  async function processOne(t: Target): Promise<void> {
    if (opts.skipDone && alreadyBaked(t, opts.style)) {
      skippedCount += 1;
      okCount += 1;
      return;
    }
    const rawPath = resolve(RAW_DIR, `${t.stem}.png`);
    const exprRawPath = resolve(RAW_DIR, `${t.stem}-exprs.png`);
    const t0 = Date.now();
    try {
      let baked: Record<string, unknown> | undefined;
      for (let bakeAttempt = 1; bakeAttempt <= 3; bakeAttempt += 1) {
        if (!existsSync(rawPath)) {
          if (opts.rebakeOnly) {
            skippedCount += 1;
            return;
          }
          const refPath = resolve(REF_DIR, `${t.stem}.png`);
          if (!existsSync(refPath)) runPython(["--prep", t.stem, refPath]);
          const charRefB64 = readFileSync(refPath).toString("base64");
          const buf = await generateWithRetry(t.stem, {
            prompt: buildBasePrompt(t),
            size: "1536x1024",
            referenceImages: [
              { mimeType: "image/png", data: charRefB64 },
              { mimeType: "image/png", data: styleRefB64 },
            ],
          });
          writeFileSync(rawPath, buf);
        } else if (bakeAttempt === 1) {
          cachedCount += 1;
        }
        try {
          baked = runPython(["--bake", rawPath, t.stem, "--style", opts.style]);
          break;
        } catch (bakeErr) {
          if (opts.rebakeOnly || bakeAttempt === 3) throw bakeErr;
          console.error(`[qa-regen ${bakeAttempt}/3] ${t.stem}: ${bakeErr instanceof Error ? bakeErr.message : String(bakeErr)}`);
          try { unlinkSync(rawPath); } catch { /* ignore */ }
        }
      }
      if (!baked) throw new Error("bake returned empty");

      if (t.hasExprs) {
        for (let exprAttempt = 1; exprAttempt <= 3; exprAttempt += 1) {
          if (!existsSync(exprRawPath)) {
            if (opts.rebakeOnly) break;
            const bustRefPath = resolve(REF_DIR, `${t.stem}-bust.png`);
            runPython(["--prep-bust", rawPath, bustRefPath]);
            const bustRefB64 = readFileSync(bustRefPath).toString("base64");
            const buf = await generateWithRetry(`${t.stem}-exprs`, {
              prompt: buildExprPrompt(t),
              size: "1024x1024",
              referenceImages: [{ mimeType: "image/png", data: bustRefB64 }],
            });
            writeFileSync(exprRawPath, buf);
          }
          try {
            runPython(["--bake-exprs", exprRawPath, t.stem, "--style", opts.style]);
            break;
          } catch (exprErr) {
            if (opts.rebakeOnly || exprAttempt === 3) throw exprErr;
            console.error(`[qa-regen-expr ${exprAttempt}/3] ${t.stem}: ${exprErr instanceof Error ? exprErr.message : String(exprErr)}`);
            try { unlinkSync(exprRawPath); } catch { /* ignore */ }
          }
        }
      }

      okCount += 1;
      const dt = ((Date.now() - t0) / 1000).toFixed(1);
      const bust = baked.bust as { size: number[]; bytes: number };
      const full = baked.full as { size: number[]; bytes: number };
      const smoothInfo = baked.smooth as { bust: { bytes: number }; full: { bytes: number } } | undefined;
      const smoothTag = smoothInfo ? ` | smooth=${(smoothInfo.bust.bytes / 1024).toFixed(1)}/${(smoothInfo.full.bytes / 1024).toFixed(1)}KB` : "";
      console.log(`[${okCount}/${list.length}] ${t.stem}${t.hasExprs ? "[5e]" : ""} OK (${dt}s) | 144=${bust.size.join("x")} ${(bust.bytes / 1024).toFixed(1)}KB full=${full.size.join("x")} ${(full.bytes / 1024).toFixed(1)}KB${smoothTag}`);
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      failures.push({ stem: t.stem, error: msg });
      console.error(`[err] ${t.stem}: ${msg}`);
    }
  }

  async function worker() {
    while (true) {
      const i = nextIdx++;
      if (i >= list.length) return;
      await processOne(list[i]!);
    }
  }

  await Promise.all(Array.from({ length: opts.concurrency }, () => worker()));
  const report = { total: list.length, ok: okCount, cachedRaw: cachedCount, skipped: skippedCount, failed: failures.length, failures };
  writeFileSync(resolve(WORK, `report-${opts.group}-${Date.now()}.json`), JSON.stringify(report, null, 2));
  console.log("BATCH SUMMARY:", JSON.stringify({ total: report.total, ok: report.ok, cachedRaw: report.cachedRaw, skipped: report.skipped, failed: report.failed }));
  if (failures.length) process.exitCode = 1;
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
