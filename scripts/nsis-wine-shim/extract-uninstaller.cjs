// NSIS 설치판의 «언인스톨러 꺼내기» 단계를 wine 없이 수행하고, 추출된 언인스톨러의
// NSIS 헤더·CRC32 무결성까지 즉시 검증한다.
//
// 왜(2026-11-24 실측): electron-builder 26.18 의 NsisTarget 은 언인스톨러를 만들려고 BUILD_UNINSTALLER 로 중간 설치기를 굽고,
// 그 exe 를 wine 으로 실행해 `<출력 폴더>/<설치기 이름에서 exe 를 뗀 것>__uninstaller.exe` 를 쓰게 한다. mdc2 러너에는 wine 이 없어
// `spawn wine ENOENT` 로 실패했고, electron-builder 가 받는 Wine 11 묶음(toolsets.wine 1.0.1)은 이 박스에서 ntdll 로드에 실패했다.
// app-builder-lib 은 같은 일을 순수 JS 로 하는 UninstallerReader 를 갖고 있다(macOS Catalina 이상에서 쓰는 길). 그것을 부른다.
// 출력 경로 규칙은 NsisTarget.js 의 `path.join(this.outDir, `${path.basename(installerPath, "exe")}__uninstaller.exe`)` 와 같다.
//
// 왜 CRC32 검증을 붙이는가: UninstallerReader 는 설치기 PE 스텁에 uninstaller innerBuffer 를 그대로 이어 붙인다.
// installerIcon 과 uninstallerIcon 이 달라지거나 리소스 패치가 어긋나면 NSIS CRCCheck 가 윈도 실행 시
// "Installer integrity check has failed" 로 실패해 삭제 자체가 불가능해진다. 빌드 시점에 즉시 잡는다.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const zlib = require("node:zlib");

const NSIS_SIGNATURE = Buffer.from([
  0xef, 0xbe, 0xad, 0xde,
  0x4e, 0x75, 0x6c, 0x6c, 0x73, 0x6f, 0x66, 0x74, 0x49, 0x6e, 0x73, 0x74,
]);
const FH_FLAGS_UNINSTALL = 0x1;
const FH_FLAGS_NO_CRC = 0x4;
const NSIS_CRC_START_OFFSET = 512;

/**
 * NSIS 실행 파일(설치기 또는 언인스톨러)의 firstheader 와 CRC32 무결성을 검증한다.
 * @param {Buffer} buffer
 * @param {{ expectUninstaller?: boolean }} [options]
 */
function verifyNsisBinaryIntegrity(buffer, options = {}) {
  const expectUninstaller = options.expectUninstaller === true;
  if (!Buffer.isBuffer(buffer) || buffer.length < NSIS_CRC_START_OFFSET + 32) {
    throw new Error(`NSIS 바이너리가 너무 작습니다 (${buffer ? buffer.length : 0} bytes).`);
  }
  const sigOffset = buffer.indexOf(NSIS_SIGNATURE, NSIS_CRC_START_OFFSET);
  if (sigOffset < NSIS_CRC_START_OFFSET + 4) {
    throw new Error("NSIS firstheader 시그니처(NullsoftInst)를 찾지 못했습니다.");
  }
  const fhOffset = sigOffset - 4;
  const flags = buffer.readUInt32LE(fhOffset);
  const headerLength = buffer.readUInt32LE(fhOffset + 20);
  const totalLength = buffer.readUInt32LE(fhOffset + 24);
  const isUninstaller = (flags & FH_FLAGS_UNINSTALL) !== 0;
  const noCrc = (flags & FH_FLAGS_NO_CRC) !== 0;

  if (expectUninstaller && !isUninstaller) {
    throw new Error(`추출된 파일에 FH_FLAGS_UNINSTALL 플래그가 없습니다 (flags=0x${flags.toString(16)}).`);
  }
  if (totalLength < 32 || fhOffset + totalLength > buffer.length) {
    throw new Error(
      `NSIS 데이터 길이가 파일 크기를 벗어났습니다 (fhOffset=${fhOffset}, totalLength=${totalLength}, fileSize=${buffer.length}).`,
    );
  }

  let storedCrc = null;
  let computedCrc = null;
  if (!noCrc) {
    const crcOffset = fhOffset + totalLength - 4;
    storedCrc = buffer.readUInt32LE(crcOffset);
    computedCrc = zlib.crc32(buffer.subarray(NSIS_CRC_START_OFFSET, crcOffset)) >>> 0;
    if (storedCrc !== computedCrc) {
      throw new Error(
        `NSIS CRC32 불일치 (stored=0x${storedCrc.toString(16).padStart(8, "0")}, computed=0x${computedCrc.toString(16).padStart(8, "0")}) — 윈도 실행 시 "Installer integrity check has failed" 로 실패합니다. installerIcon 과 uninstallerIcon 이 동일한지 확인하세요.`,
      );
    }
  }

  return {
    fhOffset,
    flags,
    isUninstaller,
    noCrc,
    headerLength,
    totalLength,
    storedCrc,
    computedCrc,
  };
}

function verifyNsisFileIntegrity(filePath, options = {}) {
  return verifyNsisBinaryIntegrity(fs.readFileSync(filePath), options);
}

module.exports = {
  NSIS_SIGNATURE,
  FH_FLAGS_UNINSTALL,
  FH_FLAGS_NO_CRC,
  verifyNsisBinaryIntegrity,
  verifyNsisFileIntegrity,
};

if (require.main === module) {
  const installer = process.argv[2];
  if (!installer || !installer.endsWith(".exe")) {
    console.error(`nsis-wine-shim: 설치기 exe 경로가 아니다: ${installer ?? "(없음)"}`);
    process.exit(2);
  }
  const appBuilderLib = path.dirname(require.resolve("app-builder-lib/package.json", { paths: [process.cwd(), __dirname] }));
  const { UninstallerReader } = require(path.join(appBuilderLib, "out/targets/nsis/nsisUtil"));
  const out = path.join(path.dirname(installer), `${path.basename(installer, "exe")}__uninstaller.exe`);
  UninstallerReader.exec(installer, out).then(
    () => {
      verifyNsisFileIntegrity(out, { expectUninstaller: true });
      process.exit(0);
    },
    (error) => {
      console.error(error);
      process.exit(1);
    },
  );
}
