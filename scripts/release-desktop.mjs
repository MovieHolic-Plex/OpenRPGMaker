#!/usr/bin/env node
// 최신 vX.Y.Z GitHub Release 에 리눅스 AppImage · 윈도우 단일 exe(portable)가 없으면
// 그 태그에서 빌드해 올린다. 이미 있으면 바로 끝난다.
// 윈도우 zip 은 2026-11-23 에 버렸다 — exe 와 같은 무설치 실행본을 1GB 더 올리던 중복이다.
// 기본 경로는 GitHub Actions(.github/workflows/desktop-release.yml)다. 이 스크립트는
// OPRN_DESKTOP_LOCAL=1 일 때만 빌드한다. 20분짜리 버전 제안과 분리한다.

import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { checkDesktopAssets } from "./lib/releaseAssets.mjs";

const repo = process.cwd();
const buildRoot = process.env.OPRN_DESKTOP_BUILD || join(homedir(), ".cache", "oprn-desktop-release");
const lockFile = `${buildRoot}.lock`;
// 윈도우 exe 를 테스트용 PC 로 바로 보낸다(GitHub 에서 다시 받지 않는다). 비우면 건너뛴다.
// OPRN_WIN_DELIVER_HOST="" 로 끈다. 전달 실패는 릴리스 업로드를 실패시키지 않는다.
const deliverHost = process.env.OPRN_WIN_DELIVER_HOST ?? "ubbio@100.112.124.41";
const deliverDir = process.env.OPRN_WIN_DELIVER_DIR ?? "Downloads/oprn-app";
// Android Dev 는 tag:android-dev 라 Tailscale 으로 Windows 에 직접 붙지 못한다.
// 빌드 산출물을 여기에 두면 Windows 가 가져간다.
// 빈 문자열이면 로컬 복사본을 만들지 않는다(Actions 러너).
const dropDir = process.env.OPRN_DESKTOP_DROP === "" ? "" : (process.env.OPRN_DESKTOP_DROP || join(homedir(), "oprn-desktop-drop"));
const inPlace = process.env.OPRN_DESKTOP_IN_PLACE === "1";

function run(command, args, { cwd = repo, allowFailure = false } = {}) {
  try {
    return execFileSync(command, args, { cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
  } catch (error) {
    if (allowFailure) return null;
    const stderr = error?.stderr ? String(error.stderr).trim() : "";
    throw new Error(`${command} ${args.join(" ")} 실패${stderr ? `: ${stderr}` : ""}`);
  }
}

function runInherit(command, args, cwd) {
  execFileSync(command, args, { cwd, stdio: "inherit" });
}

function takeLock() {
  if (existsSync(lockFile)) {
    const pid = Number(readFileSync(lockFile, "utf8"));
    if (pid > 0) {
      try {
        process.kill(pid, 0);
        console.log(`[release-desktop] 이미 실행 중 (pid ${pid})`);
        process.exit(0);
      } catch {
        // 죽은 잠금
      }
    }
  }
  writeFileSync(lockFile, String(process.pid));
}

function releaseLock() {
  try {
    if (existsSync(lockFile) && readFileSync(lockFile, "utf8").trim() === String(process.pid)) rmSync(lockFile);
  } catch {
    // 잠금 정리 실패는 다음 실행이 pid 로 판단한다
  }
}

function latestVersionTag() {
  const output = run("git", ["tag", "-l", "v[0-9]*", "--sort=-v:refname"]);
  const tag = output.split("\n").map((line) => line.trim()).find((line) => /^v\d+\.\d+\.\d+$/.test(line));
  if (!tag) throw new Error("vX.Y.Z 태그가 없음");
  return tag;
}

function assetNames(tag) {
  const raw = run("gh", ["release", "view", tag, "--json", "assets"]);
  const assets = JSON.parse(raw).assets ?? [];
  return assets.map((asset) => asset.name);
}

function assetList(tag) {
  const raw = run("gh", ["release", "view", tag, "--json", "assets"]);
  return JSON.parse(raw).assets ?? [];
}

/** 단일 실행 exe(portable)를 SFTP 로 올리고 원격 크기를 대조한다. 압축을 풀지 않는다 — 그대로 실행한다. */
function deliverWindowsExe(exePath) {
  const name = exePath.split("/").pop();
  const localSize = statSync(exePath).size;
  const ssh = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=15"];
  const listing = execFileSync("sftp", ["-b", "-", ...ssh, "-P", "22", deliverHost], {
    input: `-mkdir ${deliverDir}\nput "${exePath}" "${deliverDir}/${name}"\nls -l "${deliverDir}/${name}"\n`,
    encoding: "utf8",
    stdio: ["pipe", "pipe", "pipe"],
  });
  const line = listing.split("\n").find((row) => row.includes(name) && !row.startsWith("sftp>"));
  const remoteSize = Number(line?.trim().split(/\s+/)[4]);
  if (remoteSize !== localSize) throw new Error(`원격 exe 크기 불일치: 로컬 ${localSize}, 원격 ${remoteSize || "(없음)"}`);
  console.log(`[release-desktop] 윈도우 단일 exe 전달: ${deliverHost} ${deliverDir}/${name} (${localSize} bytes)`);
}

function hasDesktop(names) {
  const appImage = names.some((name) => name.endsWith(".AppImage"));
  // 윈도우는 설치판(OPRN.Studio-Setup-*.exe)과 portable exe 둘이다 — 하나라도 없으면 다음 실행이 다시 빌드한다.
  const setup = names.some((name) => /^OPRN\.Studio-Setup-.*\.exe$/.test(name));
  const portable = names.some((name) => name.endsWith(".exe") && !/^OPRN\.Studio-Setup-/.test(name));
  return appImage && setup && portable;
}

if (process.env.OPRN_DESKTOP_LOCAL !== "1") {
  console.log("[release-desktop] 건너뜀. 데스크톱 패키지는 GitHub Actions desktop-release 가 mdc2 러너에서 만들어 릴리스에 올린다. 이 머신에서 빌드하려면 OPRN_DESKTOP_LOCAL=1.");
  process.exit(0);
}

function resolveTag() {
  const given = process.env.OPRN_DESKTOP_TAG?.trim();
  if (!given) return latestVersionTag();
  if (!/^v\d+\.\d+\.\d+$/.test(given)) throw new Error(`태그가 vX.Y.Z 가 아님: ${given}`);
  return given;
}

takeLock();
process.on("exit", releaseLock);
try {
  if (!inPlace) run("git", ["fetch", "origin", "--tags", "--quiet"], { allowFailure: true });
  const tag = resolveTag();
  const names = assetNames(tag);
  if (hasDesktop(names)) {
    console.log(`[release-desktop] ${tag} 에 AppImage·윈도우 단일 exe 가 이미 있음`);
    process.exit(0);
  }

  const buildDir = inPlace ? repo : buildRoot;
  console.log(`[release-desktop] ${tag} 데스크톱 빌드 시작${inPlace ? " (현재 체크아웃)" : ""}`);
  if (!inPlace) {
    run("git", ["worktree", "prune"]);
    if (existsSync(buildRoot)) run("git", ["worktree", "remove", "--force", buildRoot], { allowFailure: true });
    if (existsSync(buildRoot)) rmSync(buildRoot, { recursive: true, force: true });
    run("git", ["worktree", "add", "--detach", buildRoot, tag]);
  }

  const env = {
    ...process.env,
    VITE_CACHE_DIR: join(buildDir, ".vite-cache"),
    npm_config_fund: "false",
    npm_config_audit: "false",
    // -mx=9 가 코어 수만큼 사전을 잡아 메모리를 먹는다. 래퍼가 -mmemuse 를 붙인다.
    ELECTRON_BUILDER_7ZIP_PATH: join(dirname(fileURLToPath(import.meta.url)), "7za-memcap.sh"),
    // NSIS 설치판의 언인스톨러 꺼내기를 wine 없이 한다(scripts/nsis-wine-shim/extract-uninstaller.cjs).
    PATH: `${join(buildDir, "scripts/nsis-wine-shim")}:${process.env.PATH ?? ""}`,
    USE_SYSTEM_WINE: "true",
  };
  execFileSync("node", ["scripts/verify-desktop-dist.mjs", "--stage", "checkout"], { cwd: buildDir, stdio: "inherit", env });
  execFileSync("npm", ["ci"], { cwd: buildDir, stdio: "inherit", env });
  execFileSync("node", ["scripts/build-electron.mjs"], { cwd: buildDir, stdio: "inherit", env });
  // 카탈로그 BGM 은 데스크톱이 처음 재생할 때 받는다(electron/main/bgmOnDemand.ts) — 281곡 모두 «쓸 수 있음».
  execFileSync("npx", ["vite", "build", "--configLoader", "runner"], { cwd: buildDir, stdio: "inherit", env: { ...env, OPRN_ASSUME_ALL_BGM_INSTALLED: "1" } });
  // 예제 프로젝트(dist/demos) — 편집기 「예제 프로젝트」·컨셉 피드 «열기»가 읽는다. desktop-release.yml 과 같은 절차.
  execFileSync("npm", ["run", "bake:demos"], { cwd: buildDir, stdio: "inherit", env });
  // 공용 초상·장소 내려받기를 패키지에서 빼고 처음 쓸 때 받게 한다(electron/main/assetsOnDemand.ts). desktop-release.yml 과 같은 절차.
  execFileSync("node", ["scripts/desktop-ondemand-assets.mjs"], { cwd: buildDir, stdio: "inherit", env });
  // 패키지에 실릴 PNG 를 무손실로 다시 압축한다(scripts/desktop-png-optimize.mjs). 저장소 원본은 그대로다.
  execFileSync("node", ["scripts/desktop-png-optimize.mjs"], { cwd: buildDir, stdio: "inherit", env });
  // 패키징 직전 dist/·ondemand-assets.json·dist-electron/ 완결성 확인(public/ 누락 방지).
  execFileSync("node", ["scripts/verify-desktop-dist.mjs", "--stage", "dist"], { cwd: buildDir, stdio: "inherit", env });
  // icon-tool.js is CJS. Without this, Node walks up to ~/package.json ("type":"module") and dies on require.
  writeFileSync(join(homedir(), ".cache/electron-builder/package.json"), "{\"type\":\"commonjs\"}\n");
  execFileSync(
    "npx",
    ["electron-builder", "--config", "scripts/electron-builder.config.mjs", "--publish", "never", "--linux", "AppImage", "--win", "nsis", "portable", "--x64"],
    { cwd: buildDir, stdio: "inherit", env },
  );

  const outDir = join(buildDir, "dist-packages");
  const files = readdirSync(outDir)
    .filter((name) => name.endsWith(".AppImage") || name.endsWith(".exe"))
    .map((name) => join(outDir, name));
  const missing = [".AppImage", "OPRN.Studio-Setup-", ".exe"].filter((need) => !files.some((file) => file.includes(need)));
  if (missing.length) throw new Error(`산출물이 부족합니다(${missing.join(", ")}): ${files.join(", ") || "(없음)"}`);

  // README 의 /releases/latest/download/ 주소는 버전 없는 이름을 본다.
  const stableName = (file) => {
    if (file.endsWith(".AppImage")) return "OPRN.Studio-linux.AppImage";
    if (/OPRN\.Studio-Setup-[^/]*\.exe$/.test(file)) return "OPRN.Studio-windows-setup.exe";
    return "OPRN.Studio-windows.exe";
  };
  const stable = [];
  for (const file of files) {
    const alias = join(outDir, stableName(file));
    if (alias !== file) {
      copyFileSync(file, alias);
      stable.push(alias);
    }
  }
  // 앱 자동 업데이트 파일(latest.yml·latest-linux.yml·설치판 blockmap) — 이름 그대로 올린다. 있어야 하는지는 checkDesktopAssets 가 판으로 가른다.
  const feed = readdirSync(outDir)
    .filter((name) => name === "latest.yml" || name === "latest-linux.yml" || /^OPRN\.Studio-Setup-.*\.exe\.blockmap$/.test(name))
    .map((name) => join(outDir, name));
  runInherit("gh", ["release", "upload", tag, ...files, ...stable, ...feed, "--clobber"], repo);
  console.log(`[release-desktop] ${tag} 업로드 완료: ${[...files, ...stable, ...feed].map((file) => file.split("/").pop()).join(", ")}`);

  // 같은 순서 계약: 업로드한 이름·크기를 다시 읽어 확인한 뒤에만 발행한다.
  const check = checkDesktopAssets(tag.replace(/^v/, ""), assetList(tag));
  if (!check.ok) {
    throw new Error(`자산 검증 실패 — 발행하지 않는다(초안 유지). 없음: ${check.missing.join(", ") || "없음"} / 빈 파일: ${check.empty.join(", ") || "없음"}`);
  }
  if (process.env.OPRN_DESKTOP_NO_PUBLISH !== "1") {
    run("gh", ["release", "edit", tag, "--draft=false"]);
    console.log(`[release-desktop] ${tag} 자산 검증 후 발행`);
  }

  if (dropDir) {
    const winFiles = [...files, ...stable].filter((file) => file.endsWith(".exe"));
    mkdirSync(dropDir, { recursive: true });
    for (const file of winFiles) copyFileSync(file, join(dropDir, file.split("/").pop()));
    writeFileSync(join(dropDir, "VERSION"), `${tag.slice(1)}\n`);
    console.log(`[release-desktop] Windows 가 가져갈 파일: ${dropDir}`);
  }

  // 원격 PC 전달은 바로 켜 볼 수 있는 portable 을 보낸다(설치판은 설치 단계가 있다).
  const winExe = files.find((file) => file.endsWith(".exe") && !/OPRN\.Studio-Setup-[^/]*\.exe$/.test(file));
  if (deliverHost && winExe) {
    try {
      deliverWindowsExe(winExe);
    } catch (error) {
      console.error(`[release-desktop] 윈도우 exe 전달 실패: ${error instanceof Error ? error.message : String(error)}`);
    }
  }
} catch (error) {
  console.error(`[release-desktop] ${error instanceof Error ? error.message : String(error)}`);
  process.exit(1);
} finally {
  if (!inPlace) run("git", ["worktree", "remove", "--force", buildRoot], { allowFailure: true });
  releaseLock();
}
