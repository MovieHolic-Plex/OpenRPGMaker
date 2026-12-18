// scripts/lib/releaseAssets.mjs
// 릴리스 자산 계약 — 한 릴리스가 «내려받을 수 있는 상태»인지 판정하는 순수 함수들.
//
// 왜 (2026-11-07): scripts/release-auto.mjs 가 `gh release create` 로 릴리스를 **바로 발행**하고
// 데스크톱 산출물은 나중에 desktop-release 가 올렸다. 그 사이 latest 는 자산 0개인 릴리스를
// 가리켰고, 빌드가 실패하자 README 의 /releases/latest/download/OPRN.Studio-windows.exe 가
// 404 가 됐다(v0.408.0, 2026-11-06 22:05Z ~ 11-07). 순서를 뒤집는다: 초안 생성 → 빌드·업로드 →
// 이름·크기 검증 → 발행. 업로드가 실패하면 초안으로 남고 latest 는 이전 정상 릴리스를 계속 준다.

/**
 * README·문서가 버전 없이 부르는 이름과 버전이 박힌 이름, 합쳐 6개가 릴리스에 있어야 한다.
 * 윈도우는 NSIS 설치판(기본 다운로드)과 portable exe 둘이다(2026-11-24): portable 은 실행마다 1.89GB 를 풀어
 * 30초 넘게 화면 없이 기다렸다. zip 은 2026-11-23 에 같은 무설치 실행본의 중복이라 뺐다.
 * electron-builder 산출물 이름(`<product>-<version>-<arch>.<ext>`)을 전제로 한다.
 *
 * @param {string} version `0.408.0` 처럼 v 없는 버전
 * @returns {readonly string[]}
 */
export function requiredDesktopAssets(version) {
  const plain = String(version ?? "").replace(/^v/, "").trim();
  if (!/^\d+\.\d+\.\d+$/.test(plain)) throw new Error(`버전이 X.Y.Z 가 아닙니다: ${version}`);
  return [
    // README·릴리스 노트가 버전 없이 부르는 고정 이름
    "OPRN.Studio-windows-setup.exe",
    "OPRN.Studio-windows.exe",
    "OPRN.Studio-linux.AppImage",
    // 버전이 박힌 이름(옛 릴리스·직접 링크용)
    `OPRN.Studio-Setup-${plain}.exe`,
    `OPRN.Studio.${plain}.exe`,
    `OPRN.Studio-${plain}.AppImage`,
  ];
}

/**
 * 앱 자동 업데이트(electron/main/appUpdate.ts)가 읽는 파일이 처음 실리는 판. 그 전 판의 빌드 설정에는 publish 가 없어
 * latest.yml 을 만들지 못한다 — 옛 초안을 다시 채울 때 영영 모자란 자산으로 걸리지 않게 판으로 가른다.
 * desktop-release.yml 의 jq 판정과 같은 값이어야 한다(그쪽은 체크아웃 전에 돈다).
 */
export const UPDATE_FEED_SINCE = "0.420.0";

/**
 * 자동 업데이트 자산. 앱은 Latest 릴리스의 latest.yml(윈도 NSIS)·latest-linux.yml(AppImage)을 읽고,
 * 윈도는 설치판 blockmap 으로 차등 받는다(AppImage 는 파일 안 blockmap). 발행 전에 있어야 한다 —
 * 발행되는 순간 설치된 앱이 그 릴리스를 본다.
 *
 * @param {string} version
 * @returns {readonly string[]}
 */
export function requiredUpdateAssets(version) {
  const plain = String(version ?? "").replace(/^v/, "").trim();
  if (!/^\d+\.\d+\.\d+$/.test(plain)) throw new Error(`버전이 X.Y.Z 가 아닙니다: ${version}`);
  if (compareParts(plain.split(".").map(Number), UPDATE_FEED_SINCE.split(".").map(Number)) < 0) return [];
  return ["latest.yml", "latest-linux.yml", `OPRN.Studio-Setup-${plain}.exe.blockmap`];
}

/**
 * 릴리스 자산 목록에서 «없는 이름»과 «크기 0»을 가려낸다. gh api 의 asset 은
 * `{ name, size, state }` 꼴이다. 업로드가 끝나지 않은 자산은 state 가 `starter` 이고
 * size 가 0 이라 크기 검사만으로도 걸린다.
 *
 * @param {string} version
 * @param {ReadonlyArray<{ name?: string, size?: number, state?: string }>} assets
 * @returns {{ readonly ok: boolean, readonly missing: readonly string[], readonly empty: readonly string[] }}
 */
export function checkDesktopAssets(version, assets) {
  const byName = new Map();
  for (const asset of assets ?? []) {
    if (asset && typeof asset.name === "string") byName.set(asset.name, asset);
  }
  const missing = [];
  const empty = [];
  for (const name of [...requiredDesktopAssets(version), ...requiredUpdateAssets(version)]) {
    const asset = byName.get(name);
    if (!asset) {
      missing.push(name);
      continue;
    }
    if (!(Number(asset.size) > 0)) empty.push(name);
  }
  return { ok: missing.length === 0 && empty.length === 0, missing, empty };
}

/**
 * `vX.Y.Z` 태그 목록에서 가장 높은 버전. 발행할 때 «이 릴리스가 latest 인가»를 정하는 데 쓴다 —
 * 옛 초안을 뒤늦게 발행하면서 latest 를 뒤로 돌리지 않기 위해서다. 비교는 숫자 3자리로 한다
 * (`sort -V` 와 같은 결과: v0.9.0 < v0.10.0).
 *
 * @param {Iterable<string>} tags
 * @returns {string | null}
 */
export function highestReleaseTag(tags) {
  let best = null;
  let bestParts = null;
  for (const raw of tags ?? []) {
    const tag = String(raw ?? "").trim();
    const match = /^v(\d+)\.(\d+)\.(\d+)$/.exec(tag);
    if (!match) continue;
    const parts = [Number(match[1]), Number(match[2]), Number(match[3])];
    if (!bestParts || compareParts(parts, bestParts) > 0) {
      best = tag;
      bestParts = parts;
    }
  }
  return best;
}

function compareParts(a, b) {
  for (let index = 0; index < 3; index += 1) {
    if (a[index] !== b[index]) return a[index] - b[index];
  }
  return 0;
}

/**
 * GitHub REST 목록 API(`/releases`)가 장애·색인 지연으로 방금 만든 초안 릴리스를 누락할 때
 * (2026-12-02 v0.513.0·v0.514.0 실측), GraphQL `repository.releases.nodes` 결과를 REST 목록에
 * 합쳐 초안·최신 판정을 유지한다. REST 에 이미 있는 항목(id 또는 tag_name 일치)은 덮지 않는다.
 *
 * @param {ReadonlyArray<Record<string, unknown>> | null | undefined} restReleases
 * @param {ReadonlyArray<{ databaseId?: number | null, tagName?: string | null, isDraft?: boolean, createdAt?: string | null, publishedAt?: string | null }> | null | undefined} graphqlNodes
 * @returns {Array<Record<string, unknown>>}
 */
export function mergeGraphqlDraftReleases(restReleases, graphqlNodes) {
  const rest = Array.isArray(restReleases) ? [...restReleases] : [];
  if (!Array.isArray(graphqlNodes) || graphqlNodes.length === 0) return rest;
  const seenIds = new Set();
  const seenTags = new Set();
  for (const item of rest) {
    if (item && typeof item.id === "number") seenIds.add(item.id);
    if (item && typeof item.tag_name === "string" && item.tag_name) seenTags.add(item.tag_name);
  }
  const missing = [];
  for (const node of graphqlNodes) {
    const tag = typeof node?.tagName === "string" ? node.tagName.trim() : "";
    if (!tag) continue;
    const id = typeof node.databaseId === "number" ? node.databaseId : null;
    if ((id !== null && seenIds.has(id)) || seenTags.has(tag)) continue;
    if (id !== null) seenIds.add(id);
    seenTags.add(tag);
    missing.push({
      id,
      tag_name: tag,
      draft: Boolean(node.isDraft),
      created_at: node.createdAt ?? null,
      published_at: node.publishedAt ?? null,
    });
  }
  return [...missing, ...rest];
}

/**
 * 발행된(초안 아님, `published_at` 존재) `vX.Y.Z` 릴리스 목록에서 기준 정보를 뽑는다.
 *
 * 왜 (2026-12-02 v0.514.0/v0.515.0 사고): 이전 초안(`v0.514.0`)이 상위 판(`v0.515.0`)보다 뒤늦게
 * 발행돼 `published_at` 이 더 최근이 되면, `published_at` 내림차순 1번을 `sinceTag` 로 잡는 순간
 * `auto-release` 가 `v0.515.0` 에 이미 실린 커밋을 미발행으로 오판해 5분마다 `propose` 실패
 * (`v0.515.0 이후 커밋 없음`)에 빠진다.
 *
 * - `sinceTag`: 가장 높은 semver 버전(`highestReleaseTag`) — 커밋·차분 기준선은 절대 뒤로 가지 않는다.
 * - `lastPublishedAt`: 가장 최근 `published_at` — 발행 쿨다운 계산용.
 *
 * @param {ReadonlyArray<{ tag_name?: string | null, draft?: boolean, published_at?: string | null }> | null | undefined} releases
 * @returns {{ readonly sinceTag: string, readonly lastPublishedAt: string, readonly tagPublishedAt: string } | null}
 */
export function selectPublishedBaseline(releases) {
  const published = (Array.isArray(releases) ? releases : []).filter(
    (release) =>
      release &&
      !release.draft &&
      typeof release.published_at === "string" &&
      release.published_at.trim() !== "" &&
      /^v\d+\.\d+\.\d+$/u.test(release.tag_name ?? ""),
  );
  if (published.length === 0) return null;
  const sinceTag = highestReleaseTag(published.map((release) => release.tag_name));
  if (!sinceTag) return null;
  const highestRelease = published.find((release) => release.tag_name === sinceTag) ?? published[0];
  const mostRecent = [...published].sort((a, b) => String(b.published_at).localeCompare(String(a.published_at)))[0];
  return {
    sinceTag,
    lastPublishedAt: mostRecent.published_at,
    tagPublishedAt: highestRelease.published_at,
  };
}
