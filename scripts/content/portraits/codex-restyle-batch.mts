#!/usr/bin/env bun
/**
 * Codex CLI (gpt-image-2-codex) 일괄 초상 리스타일링 배치 스크립트.
 *
 * 기존 72px/64px 도트 초상(FantasyPeople 200 · ScarloxyPeople 136 · 기타 128 = 464종)의
 * 캐릭터 정체성(머리·눈·복장·색)을 그대로 유지하면서 고해상도 2D JRPG 원화(1536x1024)를 생성하고,
 * 기본 144px 고밀도 도트(pixel-hd) 또는 256px Smooth(--style smooth)로 자동 키잉·설치한다.
 *
 * 원화 PNG는 `.omo/asset-gen-tmp/codex-portraits/raw/<stem>.png`에 영구 보존되어
 * 중단 후 이어하기(resume) 및 144px ↔ 256px 재굽기가 API 재호출 없이 가능하다.
 *
 * 사용 예:
 *   bun scripts/content/portraits/codex-restyle-batch.mts --group fp --concurrency 6
 *   bun scripts/content/portraits/codex-restyle-batch.mts --only fp-woodland-elf-ranger --style pixel-hd
 *   bun scripts/content/portraits/codex-restyle-batch.mts --rebake-only --style smooth --group fp
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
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
const STYLE_REF_PATH = resolve(ROOT, "public/assets/shared/portraits/purple-mage/bust-base.png");
const BAKER = resolve(ROOT, "scripts/content/portraits/codex_bake_144.py");

interface Target {
  readonly stem: string;
  readonly name: string;
  readonly group: "fp" | "sc" | "other";
}

function allTargets(): Target[] {
  const out: Target[] = [];
  for (const s of FANTASY_PEOPLE_PORTRAIT_SETS) out.push({ stem: s.stem, name: s.name, group: "fp" });
  for (const s of PAIRED_CHARSET_PORTRAIT_SETS) {
    out.push({ stem: s.stem, name: s.name, group: s.stem.startsWith("sc-") ? "sc" : "other" });
  }
  for (const s of CAST_PORTRAIT_SETS) {
    if (s.stem.startsWith("sc-")) out.push({ stem: s.stem, name: s.name, group: "sc" });
  }
  return out;
}

function parseArgs(argv: string[]) {
  let group = "all";
  let only: string[] = [];
  let style: "pixel-hd" | "smooth" = "pixel-hd";
  let concurrency = 6;
  let limit = 0;
  let dryRun = false;
  let rebakeOnly = false;
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i]!;
    if (a === "--group") group = argv[++i] ?? "all";
    else if (a === "--only") only = (argv[++i] ?? "").split(",").map((s) => s.trim()).filter(Boolean);
    else if (a === "--style") style = (argv[++i] === "smooth" ? "smooth" : "pixel-hd");
    else if (a === "--concurrency") concurrency = Math.max(1, Math.min(12, Number(argv[++i] ?? 6) || 6));
    else if (a === "--limit") limit = Math.max(0, Number(argv[++i] ?? 0) || 0);
    else if (a === "--dry-run") dryRun = true;
    else if (a === "--rebake-only") rebakeOnly = true;
  }
  return { group, only, style, concurrency, limit, dryRun, rebakeOnly };
}

function runPython(args: string[]): Record<string, unknown> {
  const res = spawnSync("python3", [BAKER, ...args], { encoding: "utf8" });
  if (res.status !== 0) {
    throw new Error(`codex_bake_144.py failed: ${res.stderr || res.stdout}`);
  }
  return JSON.parse(res.stdout.trim()) as Record<string, unknown>;
}

function buildPrompt(t: Target): string {
  const isNonHuman = t.stem.startsWith("mon-") || t.stem.startsWith("ub-") || t.stem.startsWith("veh-") || t.stem.startsWith("rtp-animal-");
  const subjectNote = isNonHuman
    ? `Keep the exact non-human creature/monster/vehicle anatomy, silhouette, and proportions from Image 1 (do NOT turn creatures, animals, or vehicles into humans).`
    : `Keep the exact same character identity, gender, apparent age, hairstyle, hair color, eye color, facial features, outfit, accessories, and colors from Image 1.`;
  return [
    `Redraw the subject from Image 1 (${t.name}, id: ${t.stem}) into a polished, crisp high-resolution 2D JRPG character illustration sheet matching the clean dark anime linework and vivid cel-shading style of Image 2.`,
    `${subjectNote} Completely remove coarse low-res pixel blocks: render crisp dark outlines, expressive detailed eyes, rich cel-shaded highlights and shadows, zero JPEG artifacts, zero dithering.`,
    `Layout: landscape 3:2 sheet on a 100% flat uniform pure magenta (#FF00FF) background with NO shadows, NO floor, NO border, NO text, NO watermark.`,
    `LEFT half: full-body standing figure (entire body/vehicle fully inside canvas, slight 3/4 front view, natural stance matching Image 1's left figure).`,
    `RIGHT half: large tight close-up bust portrait (head, neck, shoulders and upper chest running cleanly to the bottom edge, slight 3/4 view matching Image 1's right figure identically).`,
    `Leave a wide, completely empty pure magenta (#FF00FF) vertical gap between the left full-body figure and the right bust so they NEVER touch.`,
  ].join(" ");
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

  console.log(`Targets: ${list.length} | group=${opts.group} | style=${opts.style} | concurrency=${opts.concurrency} | rebakeOnly=${opts.rebakeOnly}`);
  if (opts.dryRun) {
    console.log(list.slice(0, 15).map((t) => `  ${t.stem} (${t.name})`).join("\n"));
    return;
  }

  if (!opts.rebakeOnly && !(await hasCodexImageAuth())) {
    throw new Error("Codex CLI 인증(~/.codex/auth.json)을 찾을 수 없습니다.");
  }

  const styleRefB64 = readFileSync(STYLE_REF_PATH).toString("base64");
  let nextIdx = 0;
  let okCount = 0;
  let skipCount = 0;
  const failures: Array<{ stem: string; error: string }> = [];

  async function processOne(t: Target): Promise<void> {
    const rawPath = resolve(RAW_DIR, `${t.stem}.png`);
    const t0 = Date.now();
    if (!existsSync(rawPath)) {
      if (opts.rebakeOnly) {
        skipCount += 1;
        return;
      }
      const refPath = resolve(REF_DIR, `${t.stem}.png`);
      runPython(["--prep", t.stem, refPath]);
      const charRefB64 = readFileSync(refPath).toString("base64");
      let lastErr = "";
      for (let attempt = 1; attempt <= 3; attempt += 1) {
        try {
          const res = await generateCodexImage({
            prompt: buildPrompt(t),
            size: "1536x1024",
            referenceImages: [
              { mimeType: "image/png", data: charRefB64 },
              { mimeType: "image/png", data: styleRefB64 },
            ],
          });
          writeFileSync(rawPath, Buffer.from(res.base64, "base64"));
          lastErr = "";
          break;
        } catch (err) {
          lastErr = err instanceof Error ? err.message : String(err);
          console.error(`[retry ${attempt}/3] ${t.stem}: ${lastErr}`);
          await new Promise((r) => setTimeout(r, attempt * 3000));
        }
      }
      if (lastErr) {
        failures.push({ stem: t.stem, error: lastErr });
        return;
      }
    } else {
      skipCount += 1;
    }

    try {
      const baked = runPython(["--bake", rawPath, t.stem, "--style", opts.style]);
      okCount += 1;
      const dt = ((Date.now() - t0) / 1000).toFixed(1);
      const bust = baked.bust as { size: number[]; bytes: number };
      const full = baked.full as { size: number[]; bytes: number };
      console.log(`[${okCount}/${list.length}] ${t.stem} OK (${dt}s) | bust=${bust.size.join("x")} ${(bust.bytes / 1024).toFixed(1)}KB | full=${full.size.join("x")} ${(full.bytes / 1024).toFixed(1)}KB`);
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      failures.push({ stem: t.stem, error: msg });
      console.error(`[bake-err] ${t.stem}: ${msg}`);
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
  const report = { total: list.length, ok: okCount, cachedRaw: skipCount, failed: failures.length, failures };
  writeFileSync(resolve(WORK, `report-${opts.group}-${Date.now()}.json`), JSON.stringify(report, null, 2));
  console.log("BATCH SUMMARY:", JSON.stringify({ total: report.total, ok: report.ok, cachedRaw: report.cachedRaw, failed: report.failed }));
  if (failures.length) process.exitCode = 1;
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
