#!/usr/bin/env node
// 데스크톱 패키지 빌드 전후로 public/ 자산과 dist 산출물 완결성을 검증한다.
//
// 왜 (2026-12-01, v0.478.0~v0.486.0 용량 급감 사고):
//   mdc2 셀프호스티드 러너에서 ci-fast / ci-related-tests 가 남긴 `.git/info/sparse-checkout`
//   (`!public/**`, `!*.png`, `!public/assets/shared/**`)이 desktop-release 로 누수되어
//   `public/` 전체(PNG 11,253장·오디오·칩셋·초상)가 빠진 359MB 패키지가 오류 없이 발행됐다.
//
// 쓰기:
//   node scripts/verify-desktop-dist.mjs --stage checkout [--repo .]
//   node scripts/verify-desktop-dist.mjs --stage dist [--repo .] [--dist dist] [--electron dist-electron]
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");

export const REQUIRED_CHECKOUT_FILES = Object.freeze([
  "tiledata/gen-kits.lock.json",
  "tiledata/worldmap-kit.lock.json",
  "harness-data/game-concepts/seed.json",
]);

export const REQUIRED_DIST_FILES = Object.freeze([
  "index.html",
  "start-screen.html",
  "ondemand-assets.json",
  "demos/chrono-bell.project.json",
]);

export const REQUIRED_ELECTRON_FILES = Object.freeze([
  "main.cjs",
  "app.cjs",
  "preload.cjs",
  "project-core.cjs",
  "ai-worker.mjs",
]);

function arg(name, fallback) {
  const index = process.argv.indexOf(`--${name}`);
  return index >= 0 ? process.argv[index + 1] : fallback;
}

/** `git ls-files -z -- public/` 로 HEAD 인덱스가 추적하는 public/ 상대 경로 목록을 얻는다. */
export function listTrackedPublicFiles(repoRoot = REPO_ROOT) {
  const result = spawnSync("git", ["ls-files", "-z", "--", "public/"], {
    cwd: repoRoot,
    encoding: "utf8",
    maxBuffer: 1 << 28,
  });
  if (result.status !== 0) {
    throw new Error(`git ls-files public/ 실패: ${result.stderr.trim()}`);
  }
  return result.stdout
    .split("\0")
    .filter((entry) => entry.startsWith("public/"))
    .map((entry) => entry.slice("public/".length));
}

/**
 * 체크아웃 직후 검증: git 이 추적하는 public/ 파일 전부와 패키징 필수 파일이 디스크에 실존해야 한다.
 * sparse-checkout 오염으로 public/ 미디어가 빠지면 빌드 전에 1초 안에 차단한다.
 */
export function verifyCheckoutFiles({
  repoRoot,
  trackedPublicFiles,
  requiredCheckoutFiles = REQUIRED_CHECKOUT_FILES,
}) {
  if (!Array.isArray(trackedPublicFiles) || trackedPublicFiles.length === 0) {
    return {
      ok: false,
      trackedCount: 0,
      missingPublic: [],
      missingRequired: ["public/ (tracked file list empty)"],
    };
  }
  const missingPublic = [];
  for (const rel of trackedPublicFiles) {
    if (!existsSync(join(repoRoot, "public", rel))) missingPublic.push(`public/${rel}`);
  }
  const missingRequired = [];
  for (const rel of requiredCheckoutFiles) {
    if (!existsSync(join(repoRoot, rel))) missingRequired.push(rel);
  }
  return {
    ok: missingPublic.length === 0 && missingRequired.length === 0,
    trackedCount: trackedPublicFiles.length,
    missingPublic,
    missingRequired,
  };
}

function hasAnyFile(dir) {
  if (!existsSync(dir)) return false;
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = join(dir, entry.name);
    if (entry.isFile()) return true;
    if (entry.isDirectory() && hasAnyFile(full)) return true;
  }
  return false;
}

/**
 * electron-builder 직전 검증:
 *   1. 모든 git 추적 public/ 파일이 dist/ 에 남아 있거나 dist/ondemand-assets.json 에 등록돼 있어야 한다.
 *   2. ondemand-assets.json 이 유효한 https 매니페스트여야 한다.
 *   3. 렌더러·데모·Electron 필수 산출물과 worker-data 가 비어 있지 않아야 한다.
 */
export function verifyDistCoverage({
  distDir,
  electronDir,
  trackedPublicFiles,
  requiredDistFiles = REQUIRED_DIST_FILES,
  requiredElectronFiles = REQUIRED_ELECTRON_FILES,
}) {
  const errors = [];
  if (!Array.isArray(trackedPublicFiles) || trackedPublicFiles.length === 0) {
    return {
      ok: false,
      trackedCount: 0,
      inDistCount: 0,
      onDemandCount: 0,
      missingPublic: [],
      errors: ["git 추적 public/ 파일 목록이 비어 있습니다"],
    };
  }

  for (const rel of requiredDistFiles) {
    const full = join(distDir, rel);
    if (!existsSync(full) || statSync(full).size <= 0) {
      errors.push(`필수 dist 산출물 누락 또는 빈 파일: ${rel}`);
    }
  }
  if (electronDir) {
    for (const rel of requiredElectronFiles) {
      const full = join(electronDir, rel);
      if (!existsSync(full) || statSync(full).size <= 0) {
        errors.push(`필수 Electron 산출물 누락 또는 빈 파일: ${rel}`);
      }
    }
    if (!hasAnyFile(join(electronDir, "worker-data"))) {
      errors.push("필수 Electron 산출물 누락: worker-data/");
    }
  }

  let onDemandFiles = {};
  const manifestPath = join(distDir, "ondemand-assets.json");
  if (existsSync(manifestPath)) {
    try {
      const parsed = JSON.parse(readFileSync(manifestPath, "utf8"));
      if (!parsed || typeof parsed !== "object" || typeof parsed.base !== "string" || !/^https:\/\/[^/]+\/.+\/$/u.test(parsed.base)) {
        errors.push("ondemand-assets.json 의 base URL 형식이 올바르지 않습니다");
      } else if (!parsed.files || typeof parsed.files !== "object" || Array.isArray(parsed.files)) {
        errors.push("ondemand-assets.json 의 files 맵이 올바르지 않습니다");
      } else {
        onDemandFiles = parsed.files;
      }
    } catch (error) {
      errors.push(`ondemand-assets.json JSON 파싱 실패: ${error instanceof Error ? error.message : String(error)}`);
    }
  }

  let inDistCount = 0;
  let onDemandCount = 0;
  const missingPublic = [];
  for (const rel of trackedPublicFiles) {
    if (existsSync(join(distDir, rel))) {
      inDistCount += 1;
    } else if (Object.hasOwn(onDemandFiles, rel)) {
      onDemandCount += 1;
    } else {
      missingPublic.push(rel);
    }
  }

  const pngInDist = trackedPublicFiles.filter((rel) => rel.toLowerCase().endsWith(".png") && existsSync(join(distDir, rel))).length;
  const trackedPngCount = trackedPublicFiles.filter((rel) => rel.toLowerCase().endsWith(".png")).length;
  if (trackedPngCount > 0 && pngInDist === 0) {
    errors.push(`dist/ 에 남아 있는 추적 PNG 가 0개입니다 (추적 PNG ${trackedPngCount}개)`);
  }

  return {
    ok: errors.length === 0 && missingPublic.length === 0,
    trackedCount: trackedPublicFiles.length,
    inDistCount,
    onDemandCount,
    missingPublic,
    errors,
  };
}

function main() {
  const stage = arg("stage", "dist");
  const repoRoot = resolve(REPO_ROOT, arg("repo", "."));
  const trackedPublicFiles = listTrackedPublicFiles(repoRoot);

  if (stage === "checkout") {
    const result = verifyCheckoutFiles({ repoRoot, trackedPublicFiles });
    if (!result.ok) {
      if (result.missingRequired.length > 0) {
        process.stderr.write(`verify-desktop-dist(checkout) FAIL — 필수 파일 누락(${result.missingRequired.length}): ${result.missingRequired.join(", ")}\n`);
      }
      if (result.missingPublic.length > 0) {
        const sample = result.missingPublic.slice(0, 12).join(", ");
        process.stderr.write(`verify-desktop-dist(checkout) FAIL — public/ 추적 파일 ${result.missingPublic.length}/${result.trackedCount}개 누락 (sparse-checkout 오염 의심): ${sample}\n`);
      }
      process.exit(1);
    }
    process.stdout.write(`verify-desktop-dist(checkout): OK — public/ ${result.trackedCount}개 + 필수 파일 ${REQUIRED_CHECKOUT_FILES.length}개 실존 확인\n`);
    return;
  }

  if (stage === "dist") {
    const distDir = resolve(repoRoot, arg("dist", "dist"));
    const electronDir = resolve(repoRoot, arg("electron", "dist-electron"));
    const result = verifyDistCoverage({ distDir, electronDir, trackedPublicFiles });
    if (!result.ok) {
      for (const message of result.errors) {
        process.stderr.write(`verify-desktop-dist(dist) FAIL — ${message}\n`);
      }
      if (result.missingPublic.length > 0) {
        const sample = result.missingPublic.slice(0, 12).join(", ");
        process.stderr.write(`verify-desktop-dist(dist) FAIL — public/ 추적 파일 ${result.missingPublic.length}/${result.trackedCount}개가 dist·ondemand 양쪽에 없음: ${sample}\n`);
      }
      process.exit(1);
    }
    process.stdout.write(
      `verify-desktop-dist(dist): OK — public/ 추적 ${result.trackedCount}개 전부 커버 (dist ${result.inDistCount}개 + ondemand ${result.onDemandCount}개)\n`,
    );
    return;
  }

  throw new Error(`알 수 없는 --stage 값: ${stage} (checkout 또는 dist 만 허용)`);
}

if (resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) main();
