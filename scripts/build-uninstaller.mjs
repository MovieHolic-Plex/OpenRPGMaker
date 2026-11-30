#!/usr/bin/env node
// 단독 Windows 복구 언인스톨러(OPRN.Studio-Uninstaller.exe, ~100~200KB)를 makensis 로 직접 굽는다.
// wine 이 필요 없고, Linux/macOS/Windows 어디서나 app-builder-lib 의 makensis 로 생성된다.
//
// 사용: node scripts/build-uninstaller.mjs [--out dist-packages/OPRN.Studio-Uninstaller.exe]
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { PRODUCT_BRAND, PRODUCT_SLUG } from "../src/brand.ts";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const pkg = JSON.parse(readFileSync(resolve(ROOT, "package.json"), "utf8"));
const { verifyNsisFileIntegrity } = require(resolve(ROOT, "scripts/nsis-wine-shim/extract-uninstaller.cjs"));

function resolveAppBuilderModule(subpath) {
  return require(subpath);
}

const outFlagIndex = process.argv.indexOf("--out");
const outPath = resolve(
  ROOT,
  outFlagIndex >= 0 && process.argv[outFlagIndex + 1]
    ? process.argv[outFlagIndex + 1]
    : "dist-packages/OPRN.Studio-Uninstaller.exe",
);
mkdirSync(dirname(outPath), { recursive: true });

const { UUID } = resolveAppBuilderModule("builder-util-runtime");
const windowsToolset = resolveAppBuilderModule("app-builder-lib/out/toolsets/windows");
const ELECTRON_BUILDER_NS_UUID = UUID.parse("50e065bc-3134-11e6-9bab-38c9862bdaf3");
const appId = `com.${PRODUCT_SLUG}.studio`;
const appGuid = UUID.v5(appId, ELECTRON_BUILDER_NS_UUID);
const makensis = await windowsToolset.getMakeNsisPath();
const scriptPath = resolve(ROOT, "build/standalone-uninstaller.nsi");

const args = [
  "-WX",
  "-INPUTCHARSET", "UTF8",
  `-DPRODUCT_NAME=${PRODUCT_BRAND}`,
  `-DAPP_PACKAGE_NAME=${pkg.name}`,
  `-DAPP_GUID=${appGuid}`,
  `-DVERSION=${pkg.version}`,
  `-DOUT_FILE=${outPath}`,
  scriptPath,
];

execFileSync(makensis.path, args, {
  env: { ...process.env, ...(makensis.env ?? {}) },
  stdio: "inherit",
});

const integrity = verifyNsisFileIntegrity(outPath, { expectUninstaller: false });
const size = statSync(outPath).size;
console.log(
  `[build-uninstaller] OK: ${outPath} (${size} bytes, guid=${appGuid}, crc32=0x${(integrity.storedCrc ?? 0).toString(16).padStart(8, "0")})`,
);
