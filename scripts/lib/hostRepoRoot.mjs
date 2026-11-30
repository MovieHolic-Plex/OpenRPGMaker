// 호스트 모듈(scripts/lib/*)이 저장소(Electron 에서는 앱) 뿌리를 찾는 곳. 부를 때만 계산한다.
//
// 왜 한 곳인가: Electron 메인은 CJS 번들이라 import.meta 가 빈 객체다. `fileURLToPath(import.meta.url)` 을
// 함수 안에 두어도 부르는 순간 던진다 — 2026-11-30 캐릭터 만들기가 'The "path" argument … Received undefined' 로
// 죽었다(workshopGen). Electron 메인은 OPRN_REPO_ROOT 를 앱 경로로 정해 두고, 스크립트로 돌 때만 모듈 URL 을 쓴다.
// build-electron.mjs 검사는 메인 번들의 import.meta.url 읽기를 이 함수·try·존재 확인 밖에서 하면 막는다.
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

/** @param {string | undefined} moduleUrl scripts/lib 아래 모듈의 import.meta.url (CJS 번들에서는 undefined) */
export function hostRepoRoot(moduleUrl) {
  const fromEnv = process.env.OPRN_REPO_ROOT?.trim();
  if (fromEnv) return fromEnv;
  if (moduleUrl) return resolve(dirname(fileURLToPath(moduleUrl)), "..", "..");
  throw new Error("저장소 위치를 모른다 — 번들된 호스트(Electron 메인)는 OPRN_REPO_ROOT 를 정해야 한다(CJS 번들에는 import.meta.url 이 없다).");
}

const META_URL = /\bimport_meta\d*\.url\b/g;
// 부를 때 던지지 않는 읽기: hostRepoRoot(import.meta.url). 같은 줄에 존재 확인(`import.meta.url ? …`·`&&`·`typeof`)이 있으면 그 줄은 둔다.
const ROOT_READ = /\bhostRepoRoot\d*\)?\(import_meta\d*\.url\)/g;
const CHECKED = /\bimport_meta\d*\.url\s*(?:\?(?!\.)|&&)|typeof import_meta\d*\.url/;

/**
 * CJS 번들 글에서 import.meta.url 을 위험하게 읽는 줄. 최상위 읽기는 로드 때 앱을 죽이고(2026-09-22·10-04),
 * 함수 안의 맨 읽기(fileURLToPath·new URL)는 부를 때 그 기능을 죽인다(2026-11-30 workshopGen).
 * try 블록 바로 안(앞 줄이 `try {`)은 던져도 잡히므로 둔다.
 * @param {string} text @returns {{ no: number, line: string, topLevel: boolean }[]}
 */
export function unguardedImportMetaReads(text) {
  const lines = text.split("\n");
  const offenders = [];
  lines.forEach((line, index) => {
    if (!META_URL.test(line)) return;
    META_URL.lastIndex = 0;
    const topLevel = /^\S/.test(line) && !/^(?:var|let|const) [\w$]+ = (?:async )?(?:\([^)]*\)|[\w$]+) =>/.test(line) && !/^(?:async )?function\b/.test(line);
    const reads = line.match(META_URL)?.length ?? 0;
    const safe = CHECKED.test(line) ? reads : line.match(ROOT_READ)?.length ?? 0;
    const inTry = /\btry\s*\{\s*$/.test(lines[index - 1] ?? "") || /\btry\s*\{.*\bimport_meta\d*\.url\b.*\}\s*catch\b/.test(line);
    if (topLevel || (reads > safe && !inTry)) offenders.push({ no: index + 1, line, topLevel });
  });
  return offenders;
}
