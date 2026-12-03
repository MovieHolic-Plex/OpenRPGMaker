import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import test from "node:test";
import zlib from "node:zlib";

const ROOT = resolve(import.meta.dirname, "..");
const require = createRequire(import.meta.url);
const {
  NSIS_SIGNATURE,
  FH_FLAGS_UNINSTALL,
  FH_FLAGS_NO_CRC,
  verifyNsisBinaryIntegrity,
} = require(resolve(ROOT, "scripts/nsis-wine-shim/extract-uninstaller.cjs"));

function makeSyntheticNsisBuffer({ flags = FH_FLAGS_UNINSTALL, payloadSize = 64, corruptCrc = false } = {}) {
  const fhOffset = 1024;
  const headerAndPayloadSize = 28 + payloadSize;
  const hasCrc = (flags & FH_FLAGS_NO_CRC) === 0;
  const totalLength = headerAndPayloadSize + (hasCrc ? 4 : 0);
  const buf = Buffer.alloc(fhOffset + totalLength);
  buf.writeUInt32LE(flags, fhOffset);
  NSIS_SIGNATURE.copy(buf, fhOffset + 4);
  buf.writeUInt32LE(256, fhOffset + 20);
  buf.writeUInt32LE(totalLength, fhOffset + 24);
  for (let i = 0; i < payloadSize; i += 1) {
    buf[fhOffset + 28 + i] = (i * 37) & 0xff;
  }
  if (hasCrc) {
    const crcOffset = fhOffset + totalLength - 4;
    const crc = zlib.crc32(buf.subarray(512, crcOffset)) >>> 0;
    buf.writeUInt32LE((corruptCrc ? crc ^ 0x00000001 : crc) >>> 0, crcOffset);
  }
  return buf;
}

test("verifyNsisBinaryIntegrity accepts a valid uninstaller buffer with matching CRC32", () => {
  const buf = makeSyntheticNsisBuffer({ flags: FH_FLAGS_UNINSTALL });
  const result = verifyNsisBinaryIntegrity(buf, { expectUninstaller: true });
  assert.equal(result.isUninstaller, true);
  assert.equal(result.noCrc, false);
  assert.equal(result.storedCrc, result.computedCrc);
});

test("verifyNsisBinaryIntegrity rejects a 1-bit CRC mismatch", () => {
  const buf = makeSyntheticNsisBuffer({ flags: FH_FLAGS_UNINSTALL, corruptCrc: true });
  assert.throws(
    () => verifyNsisBinaryIntegrity(buf, { expectUninstaller: true }),
    /CRC32 불일치/,
  );
});

test("verifyNsisBinaryIntegrity rejects installer flags when expectUninstaller is true", () => {
  const buf = makeSyntheticNsisBuffer({ flags: 0 });
  assert.throws(
    () => verifyNsisBinaryIntegrity(buf, { expectUninstaller: true }),
    /FH_FLAGS_UNINSTALL/,
  );
});

test("verifyNsisBinaryIntegrity allows FH_FLAGS_NO_CRC without CRC verification", () => {
  const buf = makeSyntheticNsisBuffer({ flags: FH_FLAGS_UNINSTALL | FH_FLAGS_NO_CRC });
  const result = verifyNsisBinaryIntegrity(buf, { expectUninstaller: true });
  assert.equal(result.noCrc, true);
  assert.equal(result.storedCrc, null);
});

test("electron-builder config wires build/installer.nsh while preserving oneClick auto-update", async () => {
  const { default: config } = await import(resolve(ROOT, "scripts/electron-builder.config.mjs"));
  assert.equal(config.nsis.include, "build/installer.nsh");
  assert.equal(config.nsis.oneClick, true);
  assert.equal(config.nsis.perMachine, false);
});

test("build/installer.nsh defines all recovery hooks and cleans protocol, updater cache, and locked files", () => {
  const nsh = readFileSync(resolve(ROOT, "build/installer.nsh"), "utf8");
  for (const hook of [
    "customHeader",
    "customCheckAppRunning",
    "customInit",
    "customUnInstallCheck",
    "customUnInstallCheckCurrentUser",
    "customInstall",
    "customUnInit",
    "customUnInstall",
    "customRemoveFiles",
  ]) {
    assert.match(nsh, new RegExp(`!macro\\s+${hook}\\b`), `missing NSIS hook ${hook}`);
  }
  assert.match(nsh, /DeleteRegKey\s+HKCU\s+"Software\\Classes\\oprn"/);
  assert.match(nsh, /-updater/);
  assert.match(nsh, /\/REBOOTOK/);
  assert.match(nsh, /--uninstall/);
  assert.doesNotMatch(nsh, /RMDir[^\n]*OPRN Games/i);
});

test("NSIS installer and standalone uninstaller prevent hang/self-kill regressions", () => {
  for (const relPath of ["build/installer.nsh", "build/standalone-uninstaller.nsi"]) {
    const src = readFileSync(resolve(ROOT, relPath), "utf8");
    const codeLines = src.split(/\r?\n/).filter((line) => !line.trim().startsWith(";"));
    const code = codeLines.join("\n");

    // 1) Never use taskkill /T (tree kill kills the auto-update installer child spawned by OPRN Studio.exe)
    assert.doesNotMatch(code, /taskkill\.exe[^\n]*\/T\b/i, `${relPath} must not use taskkill /T`);

    // 2) Never call WMI Get-CimInstance (prone to indefinite hangs on Windows)
    assert.doesNotMatch(code, /Get-CimInstance/i, `${relPath} must not use WMI Get-CimInstance`);

    // 3) Every nsExec::Exec call must have a /TIMEOUT= guard
    const execLines = codeLines.filter((line) => /nsExec::Exec\b/.test(line));
    assert.ok(execLines.length > 0, `${relPath} should contain guarded nsExec::Exec calls`);
    for (const line of execLines) {
      assert.match(line, /nsExec::Exec\s+\/TIMEOUT=\d+/, `${relPath} has unbounded nsExec::Exec: ${line.trim()}`);
    }

    // 4) Prefer 64-bit Sysnative PowerShell so 32-bit NSIS can inspect 64-bit MainModule paths
    assert.match(code, /Sysnative\\WindowsPowerShell/, `${relPath} should prefer 64-bit Sysnative PowerShell`);
  }

  const nsh = readFileSync(resolve(ROOT, "build/installer.nsh"), "utf8");
  assert.match(nsh, /DeleteRegValue\s+SHELL_CONTEXT\s+"\$\{UNINSTALL_REGISTRY_KEY\}"\s+UninstallString/);
  assert.match(nsh, /OPRN_STAGE_AND_CLEAN_DIR/);
  assert.match(nsh, /\$\{DriveSpace\}/);
  assert.match(nsh, /install\.log/);
  assert.match(nsh, /OPRN_SET_BANNER_TEXT/);
});

test("standalone recovery uninstallers use matching APP_GUID and never delete user project directories", () => {
  const expectedGuid = "0690da08-7a03-5d61-ad46-df8703f64cc8";
  const standaloneNsi = readFileSync(resolve(ROOT, "build/standalone-uninstaller.nsi"), "utf8");
  const ps1 = readFileSync(resolve(ROOT, "scripts/uninstall-oprn.ps1"), "utf8");
  const sh = readFileSync(resolve(ROOT, "scripts/uninstall-oprn.sh"), "utf8");

  assert.ok(standaloneNsi.includes(expectedGuid), "standalone-uninstaller.nsi must match APP_GUID");
  assert.ok(ps1.includes(expectedGuid), "uninstall-oprn.ps1 must match APP_GUID");
  assert.doesNotMatch(standaloneNsi, /RMDir[^\n]*OPRN Games/i);
  assert.doesNotMatch(ps1, /Remove-DirReliably[^\n]*OPRN Games/i);
  assert.doesNotMatch(sh, /remove_path[^\n]*OPRN Games/i);
});
