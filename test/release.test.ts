import { describe, expect, it } from "vitest";
import { checkDesktopAssets, highestReleaseTag, mergeGraphqlDraftReleases, requiredDesktopAssets, requiredUpdateAssets, selectPublishedBaseline } from "../scripts/lib/releaseAssets.mjs";
import { appVersionLabel, parseDescribe } from "../scripts/lib/appVersion.mjs";
import { DEV_GROUP_TITLE, HIGHLIGHTS_TITLE, SECTION_TITLES, buildReleaseSections, bumpVersion, collectReleaseItems, decideReleaseKind, enrichReleaseItems, extractPrNumber, extractReleaseNotesFromPrBody, parseCommitSubject, pickHighlights, renderReleaseNotes } from "../scripts/lib/releaseNotes.mjs";
import { changelogEntryFor, ghReleaseCreateArgs, gitAnnotateTagArgs, writeReleaseNotesFile } from "../scripts/lib/releaseFiles.mjs";
import {
  decideAutoRelease,
  diffFailedFiles,
  evaluateAppUpdateE2eNeed,
  evaluateDirectMainRelease,
  evaluateDraftRecovery,
  evaluateReleaseCiFastReuse,
  evaluateStaleAutoReleasePrRecovery,
  isManifestDiffOnlyRootVersion,
  isRunnerDisconnectJob,
  isShippedAppPath,
  isTransientGhError,
  layerBaselines,
  parseDisconnectRecoveryAttempts,
  parseRecoveryAttemptedShas,
  runCompleteness,
  selectShippedAppFiles,
  selectUserFacingCommits,
  summarizeShardReports,
} from "../scripts/lib/releaseGate.mjs";
import {
  computeDemoConcurrency,
  isDemoCacheInputRelevant,
  normalizePackageLockForHash,
  prunePerDemoCache,
  readCgroupResourceLimits,
  resolveDemoCacheScope,
  shouldRunPrDemoBake,
  sortDemosByWeight,
} from "../scripts/content/bake-demos-lib.mjs";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, utimesSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { isolateTimers } from "./mergedTeardown";

// test/releaseAssets.test.ts
// 릴리스 자산 계약 — «자산이 0개인 릴리스가 latest 가 되던» 사고(v0.408.0, 2026-11-07)의
// 판정을 순수 함수로 고정한다. 이 검사가 느슨해지면 순서를 뒤집어도 워크플로가 발행해 버린다.
describe("releaseAssets", () => {
  isolateTimers();
  const full = (version: string, size = 1_100_000_000) =>
    requiredDesktopAssets(version).map((name) => ({ name, size }));
  describe("requiredDesktopAssets", () => {
    it("README 가 버전 없이 부르는 이름 3개와 버전 이름 3개를 요구한다 — 윈도우는 설치판과 portable", () => {
      expect(requiredDesktopAssets("0.408.0")).toEqual([
        "OPRN.Studio-windows-setup.exe",
        "OPRN.Studio-windows.exe",
        "OPRN.Studio-linux.AppImage",
        "OPRN.Studio-Setup-0.408.0.exe",
        "OPRN.Studio.0.408.0.exe",
        "OPRN.Studio-0.408.0.AppImage",
      ]);
    });

    it("설치판이 빠진 릴리스(v0.418.0 까지의 portable 만)는 불통과 — README 기본 단추가 404 가 된다", () => {
      const assets = ["OPRN.Studio-windows.exe", "OPRN.Studio-linux.AppImage", "OPRN.Studio.0.418.0.exe", "OPRN.Studio-0.418.0.AppImage"].map(
        (name) => ({ name, size: 1_000_000_000 }),
      );
      expect(checkDesktopAssets("0.418.0", assets)).toEqual({ ok: false, missing: ["OPRN.Studio-windows-setup.exe", "OPRN.Studio-Setup-0.418.0.exe"], empty: [] });
    });

    it("윈도우 zip 은 요구하지 않는다 — zip 없이 exe·AppImage 만 있는 릴리스가 통과해야 한다", () => {
      const assets = ["OPRN.Studio-windows-setup.exe", "OPRN.Studio-windows.exe", "OPRN.Studio-linux.AppImage", "OPRN.Studio-Setup-0.417.0.exe", "OPRN.Studio.0.417.0.exe", "OPRN.Studio-0.417.0.AppImage"].map(
        (name) => ({ name, size: 1_000_000_000 }),
      );
      expect(checkDesktopAssets("0.417.0", assets)).toEqual({ ok: true, missing: [], empty: [] });
    });

    it("v 접두어를 받아들인다", () => {
      expect(requiredDesktopAssets("v0.408.0")).toEqual(requiredDesktopAssets("0.408.0"));
    });

    it("X.Y.Z 가 아니면 던진다 — 잘못된 이름으로 검사하지 않게", () => {
      expect(() => requiredDesktopAssets("0.408")).toThrow(/X\.Y\.Z/);
      expect(() => requiredDesktopAssets("")).toThrow(/X\.Y\.Z/);
    });
  });
  describe("checkDesktopAssets", () => {
    it("자산이 0개인 릴리스는 불통과 — 이것이 v0.408.0 이 latest 가 된 상태다", () => {
      const result = checkDesktopAssets("0.408.0", []);
      expect(result.ok).toBe(false);
      expect(result.missing).toHaveLength(6);
      expect(result.empty).toEqual([]);
    });

    it("이름이 다 맞고 크기가 있으면 통과", () => {
      expect(checkDesktopAssets("0.408.0", full("0.408.0"))).toEqual({ ok: true, missing: [], empty: [] });
    });

    it("크기 0 인 자산(업로드 미완료·starter)은 불통과", () => {
      const assets = full("0.408.0");
      // #4970 부터 목록 맨 앞은 설치판이다 — 자리로 덮지 말고 portable exe 를 이름으로 찾아 크기만 0 으로.
      const portable = assets.findIndex((asset) => asset.name === "OPRN.Studio-windows.exe");
      assets[portable] = { name: "OPRN.Studio-windows.exe", size: 0, state: "starter" };
      const result = checkDesktopAssets("0.408.0", assets);
      expect(result.ok).toBe(false);
      expect(result.missing).toEqual([]);
      expect(result.empty).toEqual(["OPRN.Studio-windows.exe"]);
    });

    it("하나만 빠져도 불통과하고 그 이름을 지목한다", () => {
      const assets = full("0.408.0").filter((asset) => asset.name !== "OPRN.Studio-linux.AppImage");
      const result = checkDesktopAssets("0.408.0", assets);
      expect(result.ok).toBe(false);
      expect(result.missing).toEqual(["OPRN.Studio-linux.AppImage"]);
    });

    it("옛 버전 이름만 있으면(다른 릴리스 자산) 이 버전은 불통과", () => {
      const result = checkDesktopAssets("0.408.0", full("0.407.0"));
      expect(result.ok).toBe(false);
      expect(result.missing).toHaveLength(3);
    });
  });
  describe("highestReleaseTag", () => {
    it("숫자 세 자리로 비교한다 — v0.9.0 < v0.10.0", () => {
      expect(highestReleaseTag(["v0.9.0", "v0.10.0", "v0.408.0"])).toBe("v0.408.0");
      expect(highestReleaseTag(["v0.9.0", "v0.10.0"])).toBe("v0.10.0");
    });

    it("릴리스 태그가 아니면 건너뛴다", () => {
      expect(highestReleaseTag(["nightly", "v0.1.0-rc1", "v0.2.0"])).toBe("v0.2.0");
    });

    it("하나도 없으면 null — 이때는 latest 를 건드리지 않는다", () => {
      expect(highestReleaseTag([])).toBeNull();
    });
  });
  describe("requiredUpdateAssets", () => {
    it("0.420.0 부터 latest.yml·latest-linux.yml·설치판 blockmap 이 있어야 발행한다 — 없으면 설치된 앱이 새 판을 못 찾는다", () => {
      expect(requiredUpdateAssets("v0.420.0")).toEqual(["latest.yml", "latest-linux.yml", "OPRN.Studio-Setup-0.420.0.exe.blockmap"]);
      const withoutFeed = requiredDesktopAssets("0.420.0").map((name) => ({ name, size: 1_000_000_000 }));
      expect(checkDesktopAssets("0.420.0", withoutFeed)).toEqual({ ok: false, missing: requiredUpdateAssets("0.420.0"), empty: [] });
      const withFeed = [...withoutFeed, ...requiredUpdateAssets("0.420.0").map((name) => ({ name, size: 900 }))];
      expect(checkDesktopAssets("0.420.0", withFeed).ok).toBe(true);
    });

    it("그 전 판은 요구하지 않는다 — 옛 초안을 다시 채울 때 만들 수 없는 파일로 영영 걸리지 않게", () => {
      expect(requiredUpdateAssets("0.419.0")).toEqual([]);
      expect(checkDesktopAssets("0.419.0", requiredDesktopAssets("0.419.0").map((name) => ({ name, size: 1 }))).ok).toBe(true);
    });
  });
  describe("mergeGraphqlDraftReleases", () => {
    it("REST /releases 목록에서 지연 누락된 GraphQL 초안 릴리스를 앞쪽에 합친다", () => {
      const rest = [
        { id: 466561328, tag_name: "v0.513.0", draft: false, created_at: "2026-12-02T16:04:50Z", published_at: "2026-12-02T16:15:36Z" },
      ];
      const gql = [
        { databaseId: 466668811, tagName: "v0.514.0", isDraft: true, createdAt: "2026-12-02T17:40:26Z", publishedAt: null },
        { databaseId: 466561328, tagName: "v0.513.0", isDraft: false, createdAt: "2026-12-02T16:04:50Z", publishedAt: "2026-12-02T16:15:36Z" },
      ];
      expect(mergeGraphqlDraftReleases(rest, gql)).toEqual([
        { id: 466668811, tag_name: "v0.514.0", draft: true, created_at: "2026-12-02T17:40:26Z", published_at: null },
        rest[0],
      ]);
    });

    it("태그 없는 초안이나 중복 id·tag_name 은 건너뛰고 REST 원본 필드를 유지한다", () => {
      const rest = [
        { id: 100, tag_name: "v0.514.0", draft: true, assets: [{ name: "a", size: 1 }] },
      ];
      const gql = [
        { databaseId: 100, tagName: "v0.514.0", isDraft: true, createdAt: "2026-12-02T17:40:26Z", publishedAt: null },
        { databaseId: 101, tagName: null, isDraft: true, createdAt: "2026-12-02T17:41:00Z", publishedAt: null },
        { databaseId: 102, tagName: "  ", isDraft: true, createdAt: "2026-12-02T17:42:00Z", publishedAt: null },
      ];
      expect(mergeGraphqlDraftReleases(rest, gql)).toEqual(rest);
    });
  });
  describe("selectPublishedBaseline", () => {
    it("옛 초안이 더 높은 버전보다 늦게 발행돼도 sinceTag 는 최고 semver 를 유지한다 (2026-12-02 v0.514.0/v0.515.0)", () => {
      const releases = [
        { tag_name: "v0.515.0", draft: false, published_at: "2026-12-02T18:57:20Z" },
        { tag_name: "v0.514.0", draft: false, published_at: "2026-12-02T19:02:59Z" },
        { tag_name: "v0.516.0", draft: true, published_at: null },
      ];
      expect(selectPublishedBaseline(releases)).toEqual({
        sinceTag: "v0.515.0",
        lastPublishedAt: "2026-12-02T19:02:59Z",
        tagPublishedAt: "2026-12-02T18:57:20Z",
      });
    });

    it("초안·비버전 태그·published_at 누락 항목은 제외하고, 발행된 판이 없으면 null 을 돌려준다", () => {
      expect(
        selectPublishedBaseline([
          { tag_name: "v0.516.0", draft: true, published_at: "2026-12-02T19:10:00Z" },
          { tag_name: "nightly", draft: false, published_at: "2026-12-02T19:11:00Z" },
          { tag_name: "v0.515.0", draft: false, published_at: null },
        ]),
      ).toBeNull();
    });
  });
});

// test/releaseTooling.test.ts
// 릴리스 도구의 순수 계산을 케이스로 직접 고정한다(저장소 이력에 의존하지 않는다).
describe("releaseTooling", () => {
  isolateTimers();
  describe("parseDescribe", () => {
    it("태그·커밋 수·sha 를 분해한다", () => {
      expect(parseDescribe("v0.1.0-3-gddc7a88")).toEqual({
        tag: "v0.1.0",
        commitsSinceTag: 3,
        commit: "gddc7a88",
        dirty: false,
      });
    });

    it("태그가 없으면 sha 만 남기고 커밋 수는 미정으로 둔다", () => {
      expect(parseDescribe("ddc7a88")).toEqual({ tag: null, commitsSinceTag: null, commit: "gddc7a88", dirty: false });
    });

    it("더러운 트리를 표시한다", () => {
      expect(parseDescribe("v0.1.0-0-gddc7a88-dirty")).toEqual({
        tag: "v0.1.0",
        commitsSinceTag: 0,
        commit: "gddc7a88",
        dirty: true,
      });
    });

    it("해석 못 하는 입력은 null — 호출자가 폴백을 정한다", () => {
      expect(parseDescribe("")).toBeNull();
      expect(parseDescribe(undefined)).toBeNull();
      expect(parseDescribe("--releases")).toBeNull();
    });
  });
  describe("appVersionLabel", () => {
    const base = { version: "0.1.0", commit: "gddc7a88", dirty: false };

    it("태그가 현재 버전 그대로이고 그 위 커밋이 없으면 릴리스 라벨이다", () => {
      expect(appVersionLabel({ ...base, tag: "v0.1.0", commitsSinceTag: 0 })).toBe("0.1.0");
    });

    it("태그 이후 커밋 수를 dev 카운터로 쓴다", () => {
      expect(appVersionLabel({ ...base, tag: "v0.1.0", commitsSinceTag: 3 })).toBe("0.1.0-dev.3+gddc7a88");
    });

    it("태그가 없으면 저장소 전체 커밋 수를 쓴다", () => {
      expect(appVersionLabel({ ...base, tag: null, commitsSinceTag: 184 })).toBe("0.1.0-dev.184+gddc7a88");
    });

    it("더러운 트리는 build metadata 에 표시한다", () => {
      expect(appVersionLabel({ ...base, tag: "v0.1.0", commitsSinceTag: 3, dirty: true })).toBe("0.1.0-dev.3+gddc7a88.dirty");
    });

    it("git  못 쓰면 죽지 않고 nogit 으로 떨어진다", () => {
      expect(appVersionLabel({ ...base, commit: "unknown", tag: null, commitsSinceTag: 0 })).toBe("0.1.0+nogit");
    });

    it("태그가 다른 버전이면(범프 직후 커밋) dev 라벨이다", () => {
      expect(appVersionLabel({ version: "0.2.0", tag: "v0.1.0", commitsSinceTag: 1, commit: "gddc7a88", dirty: false })).toBe(
        "0.2.0-dev.1+gddc7a88",
      );
    });
  });
  describe("bumpVersion", () => {
    it("semver 자리를 올린다", () => {
      expect(bumpVersion("0.1.0", "patch")).toBe("0.1.1");
      expect(bumpVersion("0.1.0", "minor")).toBe("0.2.0");
      expect(bumpVersion("0.1.0", "major")).toBe("1.0.0");
      expect(bumpVersion("1.4.9", "patch")).toBe("1.4.10");
    });

    it("모르는 종류는 던진다 — 조용히 0.0.0 을 만들지 않는다", () => {
      expect(() => bumpVersion("0.1.0", "huge")).toThrow();
    });
  });
  describe("parseCommitSubject", () => {
    it("타입·스코프·요약을 뽑고 깨지는 변경을 표시한다", () => {
      expect(parseCommitSubject("feat(editor): 목차를 고친다")).toEqual({
        type: "feat",
        scope: "editor",
        summary: "목차를 고친다",
        breaking: false,
      });
      expect(parseCommitSubject("fix(ai)!: 응답 형식을 바꾼다")).toEqual({
        type: "fix",
        scope: "ai",
        summary: "응답 형식을 바꾼다",
        breaking: true,
      });
    });

    it("머지 커밋과 릴리스 커밋은 노트에서 뺀다", () => {
      expect(parseCommitSubject("Merge branch 'persistence/p1-port' (#845)")).toBeNull();
      expect(parseCommitSubject("chore(release): v0.2.0")).toBeNull();
    });

    it("규약을 안 따른 커밋도 버리지 않는다 — 조용히 사라지는 변경을 만들지 않기 위해서다", () => {
      expect(parseCommitSubject("맵 목록 전환을 고침")).toEqual({
        type: null,
        scope: null,
        summary: "맵 목록 전환을 고침",
        breaking: false,
      });
    });
  });
  describe("collectReleaseItems", () => {
    it("같은 요약은 한 번만 남기고 sha 를 7자로 자른다", () => {
      const items = collectReleaseItems([
        { sha: "ddc7a88eb1234567890", subject: "feat(editor): 같은 변경" },
        { sha: "aaaaaaaaa1111111111", subject: "feat(editor): 같은 변경" },
        { sha: "bbbbbbbbb2222222222", subject: "fix: 다른 변경" },
      ]);
      expect(items).toHaveLength(2);
      expect(items[0]).toMatchObject({ sha: "ddc7a88", section: "기능" });
      expect(items[1]).toMatchObject({ section: "수정" });
    });

    it("모르는 타입과 비규약 커밋은 기타로 간다", () => {
      const items = collectReleaseItems([
        { sha: "ccccccc3333333333333", subject: "wip: 실험" },
        { sha: "ddddddd4444444444444", subject: "그냥 메시지" },
      ]);
      expect(items.map((item) => item.section)).toEqual(["기타", "기타"]);
    });
  });
  describe("buildReleaseSections", () => {
    it("선언된 순서대로 묶고 빈 섹션은 만들지 않는다", () => {
      const items = collectReleaseItems([
        { sha: "1111111aaaaaaaaaaaaa", subject: "fix: 고침" },
        { sha: "2222222bbbbbbbbbbbbb", subject: "feat: 추가" },
      ]);
      const sections = buildReleaseSections(items);
      expect(sections.map((section) => section.title)).toEqual(["기능", "수정"]);
      expect(SECTION_TITLES.map(([, title]) => title)).toContain("기능");
    });

    it("깨지는 변경은 맨 앞 섹션으로도 세우고 원래 섹션에도 남긴다", () => {
      const items = collectReleaseItems([
        { sha: "1111111aaaaaaaaaaaaa", subject: "feat!: 저장 포맷 변경" },
        { sha: "2222222bbbbbbbbbbbbb", subject: "fix: 고침" },
      ]);
      const sections = buildReleaseSections(items);
      expect(sections[0].title).toBe("깨지는 변경");
      expect(sections[0].items).toHaveLength(1);
      expect(sections.find((section) => section.title === "기능")?.items).toHaveLength(1);
    });
  });
  describe("renderReleaseNotes", () => {
    const sections = buildReleaseSections(
      collectReleaseItems([{ sha: "1111111aaaaaaaaaaaaa", subject: "feat(editor): 목차를 고친다" }]),
    );

    it("버전 표제와 섹션 제목, sha 를 담는다", () => {
      const notes = renderReleaseNotes({ version: "0.2.0", date: "2026-09-16", sections });
      expect(notes.startsWith("## 0.2.0 — 2026-09-16")).toBe(true);
      expect(notes).toContain("### 기능");
      expect(notes).toContain("`1111111`");
    });

    it("사람이 쓴 표제가 있으면 주요 변경을 덮어쓰고 기능 절보다 앞에 둔다", () => {
      const notes = renderReleaseNotes({ version: "0.2.0", date: "2026-09-16", summary: "로컬 저장 첫 배포", sections });
      expect(notes).toContain(`### ${HIGHLIGHTS_TITLE}`);
      expect(notes).toContain("로컬 저장 첫 배포");
      expect(notes.indexOf("로컬 저장 첫 배포")).toBeLessThan(notes.indexOf("### 기능"));
      expect(notes).not.toMatch(/### 주요 변경\n\n- /);
    });

    it("변경이 없으면 빈 문서 대신 그렇다고 말한다", () => {
      const notes = renderReleaseNotes({ version: "0.1.1", date: "2026-09-16", sections: [] });
      expect(notes).toContain("기록할 만한 변경이 없습니다.");
    });

    it("생략한 커밋이 있으면 밝힌다", () => {
      const notes = renderReleaseNotes({ version: "0.1.0", date: "2026-09-16", sections, omitted: 4100 });
      expect(notes).toContain("4100");
    });
  });
  describe("decideReleaseKind", () => {
    const commits = (subjects: readonly string[]) =>
      subjects.map((subject, index) => ({ sha: String(index).repeat(7).slice(0, 7), subject }));

    it("feat 와 깨지는 변경은 MINOR", () => {
      expect(decideReleaseKind(commits(["feat: 추가"]))).toBe("minor");
      expect(decideReleaseKind(commits(["fix!: 저장 포맷 교체"]))).toBe("minor");
    });

    it("고치는 것은 PATCH", () => {
      expect(decideReleaseKind(commits(["fix: 고침"]))).toBe("patch");
      expect(decideReleaseKind(commits(["refactor: 정리"]))).toBe("patch");
    });

    it("규약 밖 메시지도 PATCH 로 다 — 동작이 바뀌었을 수 있다", () => {
      expect(decideReleaseKind(commits(["그냥 메시지"]))).toBe("patch");
    });

    it("문서·테스트·잡무만 였으면 낼 릴리스가 없다", () => {
      expect(decideReleaseKind(commits(["docs: 문서", "chore: 잡무", "test: 테스트"]))).toBeNull();
    });

    it("머지만 있거나 커밋이 없으면 null", () => {
      expect(decideReleaseKind([])).toBeNull();
      expect(decideReleaseKind(commits(["Merge branch 'x' (#1)"]))).toBeNull();
    });
  });
  describe("changelogEntryFor", () => {
    const text = [
      "# 변경 기록",
      "",
      "<!-- releases -->",
      "",
      "## 0.2.0 — 2026-09-16",
      "",
      "### 기능",
      "",
      "- 새 기능",
      "",
      "## 0.1.0 — 2026-09-15",
      "",
      "- 옛 기능",
    ].join("\n");

    it("한 버전의 절만 낸다", () => {
      const entry = changelogEntryFor(text, "0.2.0");
      expect(entry).toContain("0.2.0");
      expect(entry).toContain("- 새 기능");
      expect(entry).not.toContain("0.1.0");
    });

    it("없는 버전이면 null", () => {
      expect(changelogEntryFor(text, "9.9.9")).toBeNull();
    });
  });
  describe("pickHighlights and richer notes layout", () => {
    const commits = (subjects: readonly string[]) =>
      subjects.map((subject, index) => ({ sha: `${String(index + 1).padStart(7, "0")}`, subject }));

    it("feat/fix/perf 만 고르고 깨지는 변경·feat 를 앞에, 최대 5개를 남긴다", () => {
      const items = collectReleaseItems(
        commits([
          "fix: 오래된 수정 (#10)",
          "feat: 다섯째 기능",
          "feat: 넷째 기능",
          "chore: 잡무는 빼기",
          "docs: 문서도 빼기",
          "feat!: 깨지는 기능 (#7)",
          "perf: 성능",
          "feat: 둘째 기능",
          "fix: 첫째 수정 (#11)",
          "feat: 첫째 기능 (#9)",
        ]),
      );
      const picked = pickHighlights(items);
      expect(picked).toHaveLength(5);
      expect(picked[0]).toMatchObject({ breaking: true, summary: "깨지는 기능 (#7)" });
      expect(picked.slice(1).map((item) => item.type)).toEqual(["feat", "feat", "feat", "feat"]);
      expect(picked.map((item) => item.summary)).toContain("첫째 기능 (#9)");
      expect(picked.some((item) => item.type === "fix" || item.section === "잡무")).toBe(false);
    });

    it("사용자 섹션을 앞에 두고 내부 섹션은 개발 안에 접는다", () => {
      const sections = buildReleaseSections(
        collectReleaseItems(
          commits(["feat: 기능 하나", "fix: 수정 하나", "chore: 잡무 하나", "test: 테스트 하나", "docs: 문서 하나"]),
        ),
      );
      const notes = renderReleaseNotes({ version: "0.3.0", date: "2026-11-19", sections });
      expect(notes.startsWith("## 0.3.0 — 2026-11-19")).toBe(true);
      expect(notes).toContain(`### ${HIGHLIGHTS_TITLE}`);
      expect(notes.indexOf("### 기능")).toBeLessThan(notes.indexOf("### 수정"));
      expect(notes.indexOf("### 수정")).toBeLessThan(notes.indexOf("<details>"));
      expect(notes).toContain(`<summary>${DEV_GROUP_TITLE}</summary>`);
      expect(notes).toContain("### 잡무");
      expect(notes).toContain("### 테스트");
      expect(notes).toContain("### 문서");
      expect(notes.indexOf("<details>")).toBeLessThan(notes.indexOf("### 잡무"));
      expect(notes).toContain("</details>");
      expect(notes).not.toContain("### 잡무\n\n- 잡무 하나\n\n### 기능");
    });

    it("내부 항목이 없으면 개발 접기를 만들지 않는다", () => {
      const sections = buildReleaseSections(collectReleaseItems(commits(["feat: 기능만"])));
      const notes = renderReleaseNotes({ version: "0.3.1", date: "2026-11-19", sections });
      expect(notes).not.toContain("<details>");
      expect(notes).not.toContain(`<summary>${DEV_GROUP_TITLE}</summary>`);
    });
  });
  describe("extractPrNumber and PR release notes", () => {
    it("스쿼시 머지의 (#123) 를 읽고 맨 끝 #123 도 허용한다", () => {
      expect(extractPrNumber("feat(editor): 메뉴를 고친다 (#4772)")).toBe(4772);
      expect(extractPrNumber("메뉴를 고친다 #90")).toBe(90);
      expect(extractPrNumber("feat: 번호 없음")).toBeNull();
    });

    it("PR 본문의 릴리스 노트 절에서 첫 줄을 꺼낸다", () => {
      expect(
        extractReleaseNotesFromPrBody(
          ["## 요약", "내부 설명", "", "## 릴리스 노트", "", "- 맵 우클릭 메뉴 글자가 잘리지 않습니다.", "", "## 테스트", "생략"].join("\n"),
        ),
      ).toBe("맵 우클릭 메뉴 글자가 잘리지 않습니다.");
      expect(extractReleaseNotesFromPrBody("### Release notes\n\n이벤트 생성이 영어에서 Create event 로 바뀝니다.")).toBe(
        "이벤트 생성이 영어에서 Create event 로 바뀝니다.",
      );
      expect(extractReleaseNotesFromPrBody("**Release notes:** 한 줄로 적는다.")).toBe("한 줄로 적는다.");
      expect(extractReleaseNotesFromPrBody("## 설명\n본문만 있음")).toBeNull();
      expect(extractReleaseNotesFromPrBody("## 릴리스 노트\n\n")).toBeNull();
    });

    it("enrich 는 노트가 있으면 쓰고, gh 실패·빈 절은 제목으로 남긴다", () => {
      const items = collectReleaseItems([
        { sha: "1111111aaaaaaaa", subject: "feat: 메뉴 수정 (#12)" },
        { sha: "2222222bbbbbbbb", subject: "fix: 다른 수정 (#13)" },
        { sha: "3333333cccccccc", subject: "feat: 번호 없는 기능" },
      ]);
      const bodies: Record<number, string | Error> = {
        12: "## 릴리스 노트\n\n우클릭 메뉴 글자가 전부 보입니다.",
        13: new Error("API down"),
      };
      const enriched = enrichReleaseItems(items, (number) => {
        const value = bodies[number];
        if (value instanceof Error) throw value;
        return value ?? null;
      });
      expect(enriched[0]?.note).toBe("우클릭 메뉴 글자가 전부 보입니다.");
      expect(enriched[1]?.note).toBeUndefined();
      expect(enriched[2]?.note).toBeUndefined();
      const notes = renderReleaseNotes({
        version: "0.4.0",
        date: "2026-11-19",
        sections: buildReleaseSections(enriched),
      });
      expect(notes).toContain("우클릭 메뉴 글자가 전부 보입니다. (#12)");
      expect(notes).toContain("다른 수정 (#13)");
      expect(notes).toContain("번호 없는 기능");
    });

    it("fetchPrBody 가 없으면 항목을 그대로 둔다", () => {
      const items = collectReleaseItems([{ sha: "1111111aaaaaaaa", subject: "feat: 메뉴 수정 (#12)" }]);
      const enriched = enrichReleaseItems(items);
      expect(enriched[0]?.note).toBeUndefined();
      expect(enriched[0]?.prNumber).toBe(12);
    });
  });
  describe("git tag and gh release note files", () => {
    it("주석 글자를 # 가 아닌 값으로 두고 --notes-file 을 쓴다", () => {
      expect(gitAnnotateTagArgs("v0.4.0", "/tmp/notes.md", "abc")).toEqual([
        "-c",
        "core.commentChar=;",
        "tag",
        "-a",
        "v0.4.0",
        "-F",
        "/tmp/notes.md",
        "abc",
      ]);
      expect(ghReleaseCreateArgs("v0.4.0", "/tmp/notes.md", { draft: true })).toEqual([
        "release",
        "create",
        "v0.4.0",
        "--title",
        "v0.4.0",
        "--notes-file",
        "/tmp/notes.md",
        "--draft",
      ]);
    });

    it("노트 파일은 ##/### 제목 줄을 그대로 두고 끝 줄바꿈을 붙인다", () => {
      const dir = mkdtempSync(join(tmpdir(), "oprn-notes-"));
      try {
        const path = join(dir, "notes.md");
        const body = "## 0.4.0 — 2026-11-19\n\n### 기능\n\n- 항목\n";
        writeReleaseNotesFile(path, body.trimEnd());
        expect(readFileSync(path, "utf8")).toBe(body);
      } finally {
        rmSync(dir, { recursive: true, force: true });
      }
    });
  });
  describe("조건 기반 자동 릴리스 판정 (releaseGate)", () => {
    it("사용자 체감 변경은 feat·fix·perf·revert·breaking 을 포함하고 시험·CI 범위는 빼고 센다", () => {
      const picked = selectUserFacingCommits([
        { sha: "a", subject: "feat(database): 자료집 머리줄" },
        { sha: "b", subject: "fix: 저장 오류" },
        { sha: "c", subject: "fix(test): 기대값" },
        { sha: "d", subject: "ci(full): 밤 1회" },
        { sha: "e", subject: "perf(test): 픽스처" },
        { sha: "f", subject: "chore(release): v0.419.0" },
        { sha: "g", subject: "feat(editor)!: 깨지는 변경" },
        { sha: "h", subject: "perf(ai,editor): 렉 개선" },
        { sha: "i", subject: "revert(editor): 회귀 되돌림" },
        { sha: "j", subject: "refactor(ai-ui): UI 정리" },
        { sha: "k", subject: "refactor(editor)!: 깨지는 정리" },
      ]);
      expect(picked.map((commit) => commit.sha)).toEqual(["a", "b", "g", "h", "i", "k"]);
    });

    it("실제 앱 번들 경로(src/electron/public 등)만 추리고 테스트·문서·하네스·버전 전용 manifest 는 제외한다", () => {
      expect(isShippedAppPath("src/components/AiPanel.tsx")).toBe(true);
      expect(isShippedAppPath("electron/main/appUpdate.ts")).toBe(true);
      expect(isShippedAppPath("public/assets/tiles.png")).toBe(true);
      expect(isShippedAppPath("src/harnesses/building-gen/index.ts")).toBe(false);
      expect(isShippedAppPath("src/components/AiPanel.test.tsx")).toBe(false);
      expect(isShippedAppPath("openwiki/release-and-version.md")).toBe(false);

      expect(
        selectShippedAppFiles(
          [
            "openwiki/release-and-version.md",
            "test/release.test.ts",
            "src/harnesses/foo/bar.ts",
            "package.json",
            "package-lock.json",
            "src/components/AiPanel.tsx",
          ],
          { packageManifestDiffOnlyVersion: true, lockfileDiffOnlyVersion: true },
        ),
      ).toEqual(["src/components/AiPanel.tsx"]);

      expect(
        selectShippedAppFiles(["package.json", "openwiki/a.md"], {
          packageManifestDiffOnlyVersion: false,
          lockfileDiffOnlyVersion: true,
        }),
      ).toEqual(["package.json"]);
    });

    it("커밋 말머리가 refactor·style 이더라도 실제 앱 경로가 바뀌면 자동 릴리스를 통과시키고 patch 를 낸다", () => {
      const decision = decideAutoRelease({
        userCommits: [],
        shippedAppFiles: ["src/components/AiPanel.tsx"],
        sinceTag: "v0.510.1",
        ciDiff: null,
        lastPublishedAt: "2026-12-02T09:00:00Z",
        recentReleaseTags: ["v0.510.1"],
        holdPrs: [],
        draftTags: [],
        openReleasePr: null,
        now: "2026-12-02T09:20:00Z",
      });
      expect(decision.release).toBe(true);
      expect(decideReleaseKind([{ sha: "1", subject: "style(editor): 간격 조정" }], { hasShippedAppChanges: true })).toBe("patch");
      expect(decideReleaseKind([{ sha: "2", subject: "revert(editor): 되돌림" }])).toBe("patch");
    });

    it("플레이크(단독 재실행 통과)는 실패에서 빠지고, 기준 판에서 통과한 파일의 실패만 새 실패다", () => {
      const candidate = summarizeShardReports([
        { tests: { failedFiles: ["test/a.test.ts", "test/flaky.test.ts"], testFiles: ["test/a.test.ts", "test/b.test.ts", "test/flaky.test.ts"] }, flakeRetries: ["test/flaky.test.ts"] },
        { tests: { failedFiles: ["test/old.test.ts", "test/brandnew.test.ts"], testFiles: ["test/old.test.ts", "test/brandnew.test.ts", "test/fixed.test.ts"] } },
      ]);
      const baseline = summarizeShardReports([
        { tests: { failedFiles: ["test/old.test.ts", "test/fixed.test.ts"], testFiles: ["test/a.test.ts", "test/b.test.ts", "test/old.test.ts", "test/fixed.test.ts", "test/flaky.test.ts"] } },
      ]);
      expect(diffFailedFiles(candidate, baseline)).toEqual({
        ok: false,
        newFailures: ["test/a.test.ts"],
        notInBaseline: ["test/brandnew.test.ts"],
        stillFailing: ["test/old.test.ts"],
        fixed: ["test/fixed.test.ts"],
      });
    });

    it("가장 새 기준 판이 파일을 돌렸으면 그 결과를, 빠진 샤드의 파일만 앞 판에서 채운다", () => {
      const newest = { failedFiles: ["test/x.test.ts"], ranFiles: ["test/x.test.ts", "test/y.test.ts"] };
      const older = { failedFiles: ["test/y.test.ts", "test/z.test.ts"], ranFiles: ["test/x.test.ts", "test/y.test.ts", "test/z.test.ts"] };
      expect(layerBaselines([newest, older])).toEqual({
        failedFiles: ["test/x.test.ts", "test/z.test.ts"],
        ranFiles: ["test/x.test.ts", "test/y.test.ts", "test/z.test.ts"],
      });
    });

    it("샤드 잡이 취소됐거나 리포트가 빠지면 불완전한 판이다", () => {
      const jobs = [{ name: "tests (1)", conclusion: "failure" }, { name: "tests (2)", conclusion: "success" }];
      expect(runCompleteness({ testJobs: jobs, reportCount: 2 }).complete).toBe(true);
      expect(runCompleteness({ testJobs: jobs, reportCount: 1 }).complete).toBe(false);
      expect(runCompleteness({ testJobs: [jobs[0], { name: "tests (2)", conclusion: "cancelled" }], reportCount: 2 }).complete).toBe(false);
    });

    const passing = () => ({
      userCommits: [{ sha: "0", subject: "feat: x" }],
      sinceTag: "v0.429.0",
      ciDiff: null,
      lastPublishedAt: "2026-11-28T00:00:00Z",
      recentReleaseTags: ["v0.429.0"],
      holdPrs: [],
      draftTags: [],
      openReleasePr: null,
      now: "2026-11-28T00:10:00Z",
    });

    it("조건과 하루 상한이 다 맞으면 ci-full 없이도 발행한다(10분 경계 포함)", () => {
      const decision = decideAutoRelease(passing());
      expect(decision.release).toBe(true);
      expect(decision.reasons).toEqual([]);
    });

    it("하나라도 안 맞으면 넘어가고 안 맞는 것마다 이유를 남긴다", () => {
      const cases = [
        [{ userCommits: [] }, "user-commits"],
        [{ now: "2026-11-28T00:09:00Z" }, "since-publish"],
        [{ holdPrs: [{ number: 5040 }] }, "hold-label"],
        [{ recentReleaseTags: Array.from({ length: 72 }, (_, index) => `v0.4${10 + index}.0`) }, "daily-cap"],
        [{ draftTags: ["v0.430.0"] }, "no-draft"],
        [{ openReleasePr: { number: 5041, auto: true } }, "no-open-release-pr"],
      ];
      for (const [override, id] of cases) {
        const decision = decideAutoRelease({ ...passing(), ...override });
        expect(decision.release).toBe(false);
        expect(decision.checks.filter((check) => !check.ok).map((check) => check.id)).toEqual([id]);
        expect(decision.reasons).toHaveLength(1);
      }
    });

    it("requireCiFull: true 를 켜면 ci-full 대조 실패·누락을 막는다", () => {
      const ok = decideAutoRelease({ ...passing(), requireCiFull: true, ciDiff: { ok: true, newFailures: [], notInBaseline: [] } });
      expect(ok.release).toBe(true);
      for (const ciDiff of [
        { ok: false, newFailures: ["test/a.test.ts"], notInBaseline: [] },
        { ok: false, error: "판 없음" },
        null,
      ]) {
        const decision = decideAutoRelease({ ...passing(), requireCiFull: true, ciDiff });
        expect(decision.release).toBe(false);
        expect(decision.checks.filter((check) => !check.ok).map((check) => check.id)).toEqual(["ci-full"]);
      }
    });

    it("mainCiFast 가 실제 실패면 깨진 main 위에 release/next PR 을 열지 않고 보류한다(취소·진행 중·누락은 허용)", () => {
      const sha = "a".repeat(40);
      const red = decideAutoRelease({
        ...passing(),
        mainCiFast: { sha, missing: [], pending: [], failed: [{ name: "fast-parity (1/2)", conclusion: "failure" }] },
      });
      expect(red.release).toBe(false);
      expect(red.checks.filter((check) => !check.ok).map((check) => check.id)).toEqual(["main-ci-fast"]);

      for (const mainCiFast of [
        { sha, missing: [], pending: [], failed: [] },
        { sha, missing: [], pending: [{ name: "fast" }], failed: [] },
        { sha, missing: ["fast"], pending: [], failed: [] },
        { sha, missing: [], pending: [], failed: [{ name: "fast", conclusion: "cancelled" }] },
        null,
      ]) {
        expect(decideAutoRelease({ ...passing(), mainCiFast }).release).toBe(true);
      }
    });
  });

  describe("app-update-e2e 중복 실행 판정 (releaseGate)", () => {
    it("isManifestDiffOnlyRootVersion 은 루트 version 만 바뀐 package.json·package-lock.json 을 동일로 본다", () => {
      const pkgA = JSON.stringify({ name: "oprn", version: "0.420.0", dependencies: { zod: "^4.0.0" } });
      const pkgB = JSON.stringify({ name: "oprn", version: "0.421.0", dependencies: { zod: "^4.0.0" } });
      const pkgDep = JSON.stringify({ name: "oprn", version: "0.421.0", dependencies: { zod: "^4.1.0" } });
      expect(isManifestDiffOnlyRootVersion(pkgA, pkgB)).toBe(true);
      expect(isManifestDiffOnlyRootVersion(pkgA, pkgDep)).toBe(false);

      const lockA = JSON.stringify({
        name: "oprn",
        version: "0.420.0",
        lockfileVersion: 3,
        packages: { "": { name: "oprn", version: "0.420.0" }, "node_modules/electron": { version: "45.3.3" } },
      });
      const lockB = JSON.stringify({
        name: "oprn",
        version: "0.421.0",
        lockfileVersion: 3,
        packages: { "": { name: "oprn", version: "0.421.0" }, "node_modules/electron": { version: "45.3.3" } },
      });
      const lockElectron = JSON.stringify({
        name: "oprn",
        version: "0.421.0",
        lockfileVersion: 3,
        packages: { "": { name: "oprn", version: "0.421.0" }, "node_modules/electron": { version: "45.4.0" } },
      });
      expect(isManifestDiffOnlyRootVersion(lockA, lockB)).toBe(true);
      expect(isManifestDiffOnlyRootVersion(lockA, lockElectron)).toBe(false);
      expect(isManifestDiffOnlyRootVersion("{broken", lockB)).toBe(false);
    });

    it("업데이트·Electron·의존성 변경이 없고 최근 14일 내 통과 기록이 있으면 건너뛴다", () => {
      const base = {
        sinceTag: "v0.421.0",
        changedFiles: ["src/player/scene.ts", "CHANGELOG.md", "package.json", "package-lock.json"],
        packageManifestDiffOnlyVersion: true,
        lockfileDiffOnlyVersion: true,
        lastPassingRun: { id: 123, completedAt: "2026-11-26T00:00:00Z" },
        now: "2026-11-27T12:00:00Z",
      };
      expect(evaluateAppUpdateE2eNeed(base).required).toBe(false);

      // electron 또는 업데이트 관련 파일 변경 → 반드시 실행
      expect(evaluateAppUpdateE2eNeed({ ...base, changedFiles: ["electron/main/appUpdate.ts"] })).toMatchObject({
        required: true,
        matchedFiles: ["electron/main/appUpdate.ts"],
      });
      expect(evaluateAppUpdateE2eNeed({ ...base, changedFiles: ["src/app/appUpdateChip.ts"] }).required).toBe(true);
      expect(evaluateAppUpdateE2eNeed({ ...base, changedFiles: ["scripts/electron-builder.config.mjs"] }).required).toBe(true);
      // 의존성 변경 → 반드시 실행
      expect(evaluateAppUpdateE2eNeed({ ...base, lockfileDiffOnlyVersion: false }).required).toBe(true);
      expect(evaluateAppUpdateE2eNeed({ ...base, packageManifestDiffOnlyVersion: false }).required).toBe(true);
      // 14일 초과 → 반드시 실행
      expect(evaluateAppUpdateE2eNeed({ ...base, lastPassingRun: { id: 99, completedAt: "2026-11-01T00:00:00Z" } }).required).toBe(true);
      // 기록 없음·diff 실패·0.420 이전 → 보수적으로 실행
      expect(evaluateAppUpdateE2eNeed({ ...base, lastPassingRun: null }).required).toBe(true);
      expect(evaluateAppUpdateE2eNeed({ ...base, changedFiles: null }).required).toBe(true);
      expect(evaluateAppUpdateE2eNeed({ ...base, sinceTag: "v0.419.0" }).required).toBe(true);
    });
  });

  describe("release/next ci-fast 초록 재사용 판정 (releaseGate)", () => {
    const shaA = "a".repeat(40);
    const shaB = "b".repeat(40);
    const green = { missing: [], pending: [], failed: [] };
    const base = {
      baseSha: shaA,
      currentMainSha: shaA,
      prParentSha: shaA,
      changedFiles: ["package.json", "package-lock.json", "CHANGELOG.md"],
      packageManifestDiffOnlyVersion: true,
      lockfileDiffOnlyVersion: true,
      baseChecksEvaluation: green,
    };

    it("버전·CHANGELOG 만 바뀌고 origin/main 이 이미 ci-fast 초록이면 재사용한다", () => {
      expect(evaluateReleaseCiFastReuse(base)).toMatchObject({ reuse: true, waitForBase: false });
    });

    it("origin/main 의 ci-fast 가 진행 중이거나 체크 등록 대기 중이면 중복 디스패치 대신 그 판을 기다린다", () => {
      expect(
        evaluateReleaseCiFastReuse({
          ...base,
          baseChecksEvaluation: { missing: [], pending: [{ name: "fast" }], failed: [] },
        }),
      ).toMatchObject({ reuse: false, waitForBase: true });
      // 머지 직후 4개 잡 중 일부만 등록된 상태(pending + missing)
      expect(
        evaluateReleaseCiFastReuse({
          ...base,
          baseChecksEvaluation: { missing: ["fast-parity"], pending: [{ name: "fast" }], failed: [] },
        }),
      ).toMatchObject({ reuse: false, waitForBase: true });
      // 워크플로 런은 queued/in_progress 인데 아직 체크런 등록 전(missing + baseCiFastActive)
      expect(
        evaluateReleaseCiFastReuse({
          ...base,
          baseChecksEvaluation: { missing: ["fast", "fast-static"], pending: [], failed: [] },
          baseCiFastActive: true,
        }),
      ).toMatchObject({ reuse: false, waitForBase: true });
    });

    it("main 이동·부모 불일치·코드 파일 변경·의존성 변경·체크 실패/누락은 보수적으로 재사용을 거부한다", () => {
      const rejected = [
        { currentMainSha: shaB },
        { prParentSha: shaB },
        { baseSha: "short" },
        { changedFiles: ["package.json", "src/app/main.ts"] },
        { changedFiles: [] },
        { changedFiles: null },
        { packageManifestDiffOnlyVersion: false },
        { lockfileDiffOnlyVersion: false },
        { baseChecksEvaluation: null },
        { baseChecksEvaluation: { missing: ["fast"], pending: [], failed: [] } },
        { baseChecksEvaluation: { missing: [], pending: [], failed: [{ name: "fast" }] } },
      ];
      for (const override of rejected) {
        expect(evaluateReleaseCiFastReuse({ ...base, ...override })).toMatchObject({
          reuse: false,
          waitForBase: false,
        });
      }
    });

    it("evaluateDirectMainRelease 는 e2e 불필요 + origin/main ci-fast 초록일 때만 직접 푸시를 허용한다", () => {
      const directBase = {
        mainSha: shaA,
        baseChecksEvaluation: green,
        baseCiFastActive: false,
        e2eRequired: false,
        holdPrs: [],
        openReleasePr: null,
      };
      expect(evaluateDirectMainRelease(directBase)).toMatchObject({ direct: true, waitForBase: false });

      // origin/main ci-fast 진행 중 또는 등록 대기 → PR 열기 전에 대기
      expect(
        evaluateDirectMainRelease({
          ...directBase,
          baseChecksEvaluation: { missing: [], pending: [{ name: "fast" }], failed: [] },
        }),
      ).toMatchObject({ direct: false, waitForBase: true });
      expect(
        evaluateDirectMainRelease({
          ...directBase,
          baseChecksEvaluation: { missing: ["fast"], pending: [], failed: [] },
          baseCiFastActive: true,
        }),
      ).toMatchObject({ direct: false, waitForBase: true });

      // e2e 필요·hold-release·열린 PR·체크 실패/누락·잘못된 SHA → PR 경로로 폴백
      const rejected = [
        { e2eRequired: true },
        { holdPrs: [{ number: 123 }] },
        { openReleasePr: { number: 456 } },
        { mainSha: "short" },
        { baseChecksEvaluation: null },
        { baseChecksEvaluation: { missing: ["fast"], pending: [], failed: [] } },
        { baseChecksEvaluation: { missing: [], pending: [], failed: [{ name: "fast" }] } },
      ];
      for (const override of rejected) {
        expect(evaluateDirectMainRelease({ ...directBase, ...override })).toMatchObject({
          direct: false,
          waitForBase: false,
        });
      }
    });

    it("isTransientGhError 는 GitHub 5xx/504 및 네트워크 일시 오류만 재시도 대상으로 본다", () => {
      expect(isTransientGhError("HTTP 504: 504 Gateway Timeout (https://api.github.com/graphql)")).toBe(true);
      expect(isTransientGhError("error fetching labels: non-200 OK status code: 504 Gateway Timeout body: <html>")).toBe(true);
      expect(isTransientGhError("HTTP 502: Bad Gateway")).toBe(true);
      expect(isTransientGhError("Post https://api.github.com/graphql: net/http: TLS handshake timeout")).toBe(true);
      expect(isTransientGhError("HTTP 422: Validation Failed")).toBe(false);
      expect(isTransientGhError("HTTP 403: Resource not accessible by integration")).toBe(false);
      expect(isTransientGhError("")).toBe(false);
    });

    it("evaluateDraftRecovery 는 실패한 초안 뒤에 새 초록 origin/main 이 들어오면 SHA 당 1회 복구한다", () => {
      const brokenSha = "1".repeat(40);
      const fixedSha = "2".repeat(40);
      const green = { missing: [], pending: [], failed: [] };
      const draft = { tag: "v0.450.0", createdAt: "2026-11-29T14:17:06Z" };
      const failedRun = {
        id: 100,
        status: "completed",
        conclusion: "failure",
        headSha: brokenSha,
        event: "workflow_dispatch",
        createdAt: "2026-11-29T14:17:13Z",
      };

      // 실패 후 새 초록 main 커밋 → 복구 디스패치
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          mainChecksEvaluation: green,
          desktopRuns: [failedRun],
          now: "2026-11-29T14:30:00Z",
        }),
      ).toMatchObject({ recover: true, tag: "v0.450.0", sourceRef: fixedSha });

      // 같은 실패 SHA 그대로이면 무한 재시도 금지
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: brokenSha,
          mainChecksEvaluation: green,
          desktopRuns: [failedRun],
          now: "2026-11-29T14:30:00Z",
        }).recover,
      ).toBe(false);

      // 진행 중인 desktop-release 가 있으면 대기
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          mainChecksEvaluation: green,
          desktopRuns: [{ ...failedRun, status: "in_progress", conclusion: null }],
          now: "2026-11-29T14:30:00Z",
        }).recover,
      ).toBe(false);

      // hold-release 활성 또는 main ci-fast 미통과면 보류
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [{ number: 5501 }],
          currentMainSha: fixedSha,
          mainChecksEvaluation: green,
          desktopRuns: [failedRun],
          now: "2026-11-29T14:30:00Z",
        }).recover,
      ).toBe(false);
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          mainChecksEvaluation: { missing: [], pending: [{ name: "fast" }], failed: [] },
          desktopRuns: [failedRun],
          now: "2026-11-29T14:30:00Z",
        }).recover,
      ).toBe(false);

      // 초안 직후(5분 미만) 실행 이력 없음 → 초기 디스패치와 경쟁하지 않고 대기
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          mainChecksEvaluation: green,
          desktopRuns: [],
          now: "2026-11-29T14:19:00Z",
        }).recover,
      ).toBe(false);

      // 초안 후 5분 경과 + 디스패치 누락(이력 없음) → 복구 디스패치
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          mainChecksEvaluation: green,
          desktopRuns: [],
          now: "2026-11-29T14:23:00Z",
        }),
      ).toMatchObject({ recover: true, tag: "v0.450.0", sourceRef: fixedSha });

      // API 조회 실패(desktopRuns=null 또는 attemptedSourceShas=null)는 빈 이력으로 오인하지 않고 보수적으로 보류
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          mainChecksEvaluation: green,
          desktopRuns: null,
          now: "2026-11-29T14:30:00Z",
        }).recover,
      ).toBe(false);
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          mainChecksEvaluation: green,
          desktopRuns: [failedRun],
          attemptedSourceShas: null,
          now: "2026-11-29T14:30:00Z",
        }).recover,
      ).toBe(false);

      // schedule 이 fixedSha 위에서 돌았더라도 실제로는 깨진 태그(brokenSha)를 빌드했으므로 source_ref=fixedSha 복구를 막지 않는다
      const scheduledFailAtFixed = {
        id: 101,
        status: "completed",
        conclusion: "failure",
        headSha: fixedSha,
        event: "schedule",
        createdAt: "2026-11-29T14:30:00Z",
      };
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          draftTagCommitSha: brokenSha,
          mainChecksEvaluation: green,
          desktopRuns: [scheduledFailAtFixed],
          now: "2026-11-29T14:35:00Z",
        }),
      ).toMatchObject({ recover: true, tag: "v0.450.0", sourceRef: fixedSha });

      // 외부 사용자가 위조한 코멘트 마커는 무시하고 자동화 계정(github-actions[bot]) 코멘트만 인정한다
      const spoofedOnly = parseRecoveryAttemptedShas(
        [{ author: "external-user", body: `<!-- draft-recovery tag=v0.450.0 source_ref=${fixedSha} -->` }],
        "v0.450.0",
      );
      expect(spoofedOnly.size).toBe(0);

      // 이미 추적 이슈 마커로 (tag, source_ref=fixedSha) 복구를 시도한 경우 재시도 금지
      const attempted = parseRecoveryAttemptedShas(
        [{ author: "github-actions[bot]", body: `v0.450.0 초안 자동 복구\n<!-- draft-recovery tag=v0.450.0 source_ref=${fixedSha} -->` }],
        "v0.450.0",
      );
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          draftTagCommitSha: brokenSha,
          mainChecksEvaluation: green,
          desktopRuns: [scheduledFailAtFixed],
          attemptedSourceShas: attempted,
          now: "2026-11-29T14:35:00Z",
        }).recover,
      ).toBe(false);
    });

    it("isRunnerDisconnectJob 과 evaluateDraftRecovery 는 러너 통신 끊김일 때만 새 커밋 없이 1회 즉시 재시도한다", () => {
      const tagSha = "6".repeat(40);
      const fixedSha = "7".repeat(40);
      const green = { missing: [], pending: [], failed: [] };
      const noCiOnTagCommit = { missing: ["fast", "fast-static"], pending: [], failed: [] };
      const draft = { tag: "v0.510.0", createdAt: "2026-12-02T08:17:40Z" };
      const disconnectMsg = "The self-hosted runner lost communication with the server.";

      // 1) isRunnerDisconnectJob 판별: 실패 스텝 0 + 러너 끊김 annotation 일 때만 true
      expect(
        isRunnerDisconnectJob(
          { conclusion: "failure", steps: [{ conclusion: "success" }, { conclusion: null }] },
          [{ message: disconnectMsg }],
        ),
      ).toBe(true);
      // 실제 스텝 실패가 있으면 인프라 끊김으로 오인하지 않는다
      expect(
        isRunnerDisconnectJob(
          { conclusion: "failure", steps: [{ conclusion: "success" }, { conclusion: "failure" }] },
          [{ message: disconnectMsg }],
        ),
      ).toBe(false);
      // 수동 취소(cancelled) 또는 일반 annotation 은 false
      expect(
        isRunnerDisconnectJob(
          { conclusion: "cancelled", steps: [{ conclusion: "success" }] },
          [{ message: disconnectMsg }],
        ),
      ).toBe(false);
      expect(
        isRunnerDisconnectJob(
          { conclusion: "failure", steps: [{ conclusion: "success" }] },
          [{ message: "Process completed with exit code 1." }],
        ),
      ).toBe(false);

      // 2) 태그 커밋 직후 러너 끊김 (main === tagSha 라 ci-fast 가 아예 없는 실전 케이스) → 원래 태그(sourceRef=null) 1회 즉시 재시도
      const disconnectRun = {
        id: 46839982898,
        status: "completed",
        conclusion: "failure",
        headSha: tagSha,
        event: "workflow_dispatch",
        createdAt: "2026-12-02T08:17:50Z",
        runnerDisconnect: true,
      };
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: tagSha,
          draftTagCommitSha: tagSha,
          mainChecksEvaluation: noCiOnTagCommit,
          desktopRuns: [disconnectRun],
          attemptedSourceShas: [],
          attemptedDisconnectRetries: 0,
          now: "2026-12-02T08:32:00Z",
        }),
      ).toMatchObject({
        recover: true,
        disconnectRetry: true,
        failedRunId: 46839982898,
        tag: "v0.510.0",
        sourceRef: null,
      });

      // 3) 이미 새 초록 origin/main 커밋이 들어왔으면 기존 경로 A(source_ref=fixedSha)를 우선한다
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          draftTagCommitSha: tagSha,
          mainChecksEvaluation: green,
          desktopRuns: [disconnectRun],
          attemptedSourceShas: [],
          attemptedDisconnectRetries: 0,
          now: "2026-12-02T08:42:00Z",
        }),
      ).toMatchObject({
        recover: true,
        tag: "v0.510.0",
        sourceRef: fixedSha,
      });

      // 4) source_ref 복구 런 도중 러너가 끊긴 경우(attemptedSourceShas=[fixedSha]) → 깨진 태그가 아닌 fixedSha 로 1회 재시도
      const disconnectAfterSourceRecovery = {
        id: 46839990000,
        status: "completed",
        conclusion: "failure",
        headSha: fixedSha,
        event: "workflow_dispatch",
        createdAt: "2026-12-02T08:43:00Z",
        runnerDisconnect: true,
      };
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: fixedSha,
          draftTagCommitSha: tagSha,
          mainChecksEvaluation: green,
          desktopRuns: [disconnectAfterSourceRecovery],
          attemptedSourceShas: [fixedSha],
          attemptedDisconnectRetries: 0,
          now: "2026-12-02T08:47:00Z",
        }),
      ).toMatchObject({
        recover: true,
        disconnectRetry: true,
        failedRunId: 46839990000,
        tag: "v0.510.0",
        sourceRef: fixedSha,
      });

      // 5) 외부 위조 마커는 무시하고 자동화 계정(github-actions[bot]) 마커만 횟수로 인정한다
      expect(
        parseDisconnectRecoveryAttempts(
          [{ author: "external-user", body: "<!-- draft-recovery-disconnect tag=v0.510.0 run_id=46839982898 -->" }],
          "v0.510.0",
        ).count,
      ).toBe(0);
      const trustedDisconnectAttempts = parseDisconnectRecoveryAttempts(
        [{ author: "github-actions[bot]", body: "<!-- draft-recovery-disconnect tag=v0.510.0 run_id=46839982898 -->" }],
        "v0.510.0",
      );
      expect(trustedDisconnectAttempts.count).toBe(1);

      // 6) 이미 1회 재시도 마커가 있으면 무한 재시도 차단
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: tagSha,
          draftTagCommitSha: tagSha,
          mainChecksEvaluation: noCiOnTagCommit,
          desktopRuns: [disconnectRun],
          attemptedSourceShas: [],
          attemptedDisconnectRetries: trustedDisconnectAttempts.count,
          now: "2026-12-02T08:37:00Z",
        }).recover,
      ).toBe(false);

      // 7) 마커가 누락됐더라도 동일 초안에서 러너 끊김 실패가 2회 쌓였으면 물리적으로 차단
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: tagSha,
          draftTagCommitSha: tagSha,
          mainChecksEvaluation: noCiOnTagCommit,
          desktopRuns: [
            { ...disconnectRun, id: 46839982999, createdAt: "2026-12-02T08:33:00Z" },
            disconnectRun,
          ],
          attemptedSourceShas: [],
          attemptedDisconnectRetries: 0,
          now: "2026-12-02T08:40:00Z",
        }).recover,
      ).toBe(false);

      // 8) 직전 실패가 일반 코드 실패(runnerDisconnect=false)이거나 조회 실패(attemptedDisconnectRetries=null)면 보류
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: tagSha,
          draftTagCommitSha: tagSha,
          mainChecksEvaluation: noCiOnTagCommit,
          desktopRuns: [{ ...disconnectRun, runnerDisconnect: false }],
          attemptedSourceShas: [],
          attemptedDisconnectRetries: 0,
          now: "2026-12-02T08:32:00Z",
        }).recover,
      ).toBe(false);
      expect(
        evaluateDraftRecovery({
          draftReleases: [draft],
          holdPrs: [],
          currentMainSha: tagSha,
          draftTagCommitSha: tagSha,
          mainChecksEvaluation: noCiOnTagCommit,
          desktopRuns: [disconnectRun],
          attemptedSourceShas: [],
          attemptedDisconnectRetries: null,
          now: "2026-12-02T08:32:00Z",
        }).recover,
      ).toBe(false);
    });

    it("evaluateStaleAutoReleasePrRecovery 는 뒤처진 실패 자동 PR 뒤 새 초록 origin/main 이 들어오면 안전하게 정리한다", () => {
      const brokenSha = "3".repeat(40);
      const fixedSha = "4".repeat(40);
      const headSha = "5".repeat(40);
      const green = { missing: [], pending: [], failed: [] };
      const staleAutoPr = {
        number: 5687,
        auto: true,
        headRefOid: headSha,
        baseRefOid: brokenSha,
        createdAt: "2026-12-01T12:27:48Z",
      };
      const base = {
        openReleasePr: staleAutoPr,
        holdPrs: [],
        draftReleases: [],
        currentMainSha: fixedSha,
        prBaseSha: brokenSha,
        mainChecksEvaluation: green,
        hasActivePrWorkflow: false,
        now: "2026-12-01T12:55:00Z",
      };

      // 뒤처진 실패 자동 PR + 새 초록 main + 활성 워크플로 없음 → 자동 정리 대상
      expect(evaluateStaleAutoReleasePrRecovery(base)).toMatchObject({
        recover: true,
        prNumber: 5687,
        mainSha: fixedSha,
        prBaseSha: brokenSha,
      });

      // 사람이 연 release/next PR (auto-release 라벨 없음) 은 절대 건드리지 않는다
      expect(
        evaluateStaleAutoReleasePrRecovery({ ...base, openReleasePr: { ...staleAutoPr, auto: false } }).recover,
      ).toBe(false);

      // 같은 커밋(main 미이동)에서는 닫지 않아 무한 재시도를 막는다
      expect(
        evaluateStaleAutoReleasePrRecovery({ ...base, currentMainSha: brokenSha }).recover,
      ).toBe(false);

      // hold-release·초안 대기·워크플로 진행/조회 실패·main ci-fast 미통과·생성 5분 미만 → 보수적으로 보류
      const blocked = [
        { holdPrs: [{ number: 5700 }] },
        { draftReleases: [{ tag: "v0.503.0" }] },
        { hasActivePrWorkflow: true },
        { hasActivePrWorkflow: null },
        { mainChecksEvaluation: null },
        { mainChecksEvaluation: { missing: [], pending: [{ name: "fast" }], failed: [] } },
        { mainChecksEvaluation: { missing: [], pending: [], failed: [{ name: "fast-parity (1/2)", conclusion: "failure" }] } },
        { mainChecksEvaluation: { missing: ["fast"], pending: [], failed: [] } },
        { now: "2026-12-01T12:30:00Z" },
        { openReleasePr: { ...staleAutoPr, createdAt: null } },
      ];
      for (const override of blocked) {
        expect(evaluateStaleAutoReleasePrRecovery({ ...base, ...override }).recover).toBe(false);
      }
    });
  });

  describe("데모 굽기 캐시·병렬 도우미 (bake-demos-lib)", () => {
    it("normalizePackageLockForHash 는 루트 버전 범프를 무시하고 의존성 변경만 반영한다", () => {
      const v1 = JSON.stringify({ name: "oprn", version: "0.420.0", packages: { "": { version: "0.420.0" }, "node_modules/zod": { version: "4.6.7" } } });
      const v2 = JSON.stringify({ name: "oprn", version: "0.421.0", packages: { "": { version: "0.421.0" }, "node_modules/zod": { version: "4.6.7" } } });
      const dep = JSON.stringify({ name: "oprn", version: "0.421.0", packages: { "": { version: "0.421.0" }, "node_modules/zod": { version: "4.6.8" } } });
      expect(normalizePackageLockForHash(v1)).toBe(normalizePackageLockForHash(v2));
      expect(normalizePackageLockForHash(v1)).not.toBe(normalizePackageLockForHash(dep));
    });

    it("computeDemoConcurrency 는 CPU·메모리 상한과 환경변수 덮어쓰기를 따른다", () => {
      const GiB = 1024 ** 3;
      expect(computeDemoConcurrency({ missCount: 5, cpuCount: 40, totalMemBytes: 251 * GiB, envConcurrency: undefined })).toBe(5);
      expect(computeDemoConcurrency({ missCount: 5, cpuCount: 8, totalMemBytes: 16 * GiB, envConcurrency: undefined })).toBe(1);
      expect(computeDemoConcurrency({ missCount: 2, cpuCount: 40, totalMemBytes: 251 * GiB, envConcurrency: undefined })).toBe(2);
      expect(computeDemoConcurrency({ missCount: 5, cpuCount: 40, totalMemBytes: 251 * GiB, envConcurrency: "3" })).toBe(3);
      // 호스트 40코어/251GiB 여도 mdc2-ci-fast systemd cgroup(4코어/18GiB) 상한을 따른다
      expect(computeDemoConcurrency({
        missCount: 6,
        cpuCount: 40,
        totalMemBytes: 251 * GiB,
        cgroupLimits: { cpuLimit: 4, memLimitBytes: 18 * GiB },
        envConcurrency: undefined,
      })).toBe(1);
      expect(computeDemoConcurrency({
        missCount: 6,
        cpuCount: 40,
        totalMemBytes: 251 * GiB,
        cgroupLimits: { cpuLimit: 12, memLimitBytes: 36 * GiB },
        envConcurrency: undefined,
      })).toBe(3);
    });

    it("readCgroupResourceLimits 는 systemd cgroup v2 경로와 상위 슬라이스 상한 중 최솟값을 읽는다", () => {
      const GiB = 1024 ** 3;
      const files: Record<string, string> = {
        "/proc/self/cgroup": "0::/ghrunner.slice/ghrunner-mdc2-10.service\n",
        "/sys/fs/cgroup/ghrunner.slice/ghrunner-mdc2-10.service/memory.max": `${18 * GiB}\n`,
        "/sys/fs/cgroup/ghrunner.slice/ghrunner-mdc2-10.service/cpu.max": "400000 100000\n",
        "/sys/fs/cgroup/ghrunner.slice/memory.max": `${120 * GiB}\n`,
        "/sys/fs/cgroup/ghrunner.slice/cpu.max": "2400000 100000\n",
      };
      expect(readCgroupResourceLimits({ readText: (p) => files[p] ?? null })).toEqual({
        cpuLimit: 4,
        memLimitBytes: 18 * GiB,
      });

      const unlimited: Record<string, string> = {
        "/proc/self/cgroup": "0::/user.slice/app.scope\n",
        "/sys/fs/cgroup/user.slice/app.scope/memory.max": "max\n",
        "/sys/fs/cgroup/user.slice/app.scope/cpu.max": "max 100000\n",
      };
      expect(readCgroupResourceLimits({ readText: (p) => unlimited[p] ?? null })).toEqual({
        cpuLimit: null,
        memLimitBytes: null,
      });

      expect(readCgroupResourceLimits({ readText: () => null })).toEqual({
        cpuLimit: null,
        memLimitBytes: null,
      });
    });

    it("sortDemosByWeight 는 가장 무거운 chrono-bell 을 맨 앞에 둔다", () => {
      expect(sortDemosByWeight(["emerald-crown", "chrono-bell", "first-love"])).toEqual(["chrono-bell", "first-love", "emerald-crown"]);
    });

    it("isDemoCacheInputRelevant 는 에디터·Electron·타입 전용 경로를 제외하고 flagship 스코프에서는 데모 핵심 경로만 추적한다", () => {
      expect(resolveDemoCacheScope("flagship")).toBe("flagship");
      expect(resolveDemoCacheScope(undefined)).toBe("graph");
      // 공통 제외: Electron·에디터·영속성·타입 선언
      expect(isDemoCacheInputRelevant("electron/shared/appUpdate.ts", "graph")).toBe(false);
      expect(isDemoCacheInputRelevant("src/project/persistence/electronRepository.ts", "graph")).toBe(false);
      expect(isDemoCacheInputRelevant("src/project/types/database.ts", "graph")).toBe(false);
      expect(isDemoCacheInputRelevant("src/editor/panels/database.ts", "graph")).toBe(false);
      // flagship 스코프: 데모·직렬화·내보내기·번들 자산만 포함, 무관한 UI/에셋 JSON 제외
      expect(isDemoCacheInputRelevant("src/project/flagship/chronoBell.ts", "flagship")).toBe(true);
      expect(isDemoCacheInputRelevant("src/project/io/serialize.ts", "flagship")).toBe(true);
      expect(isDemoCacheInputRelevant("src/project/export/prepareWebExport.ts", "flagship")).toBe(true);
      expect(isDemoCacheInputRelevant("src/assets/bundledTilesets.json", "flagship")).toBe(true);
      expect(isDemoCacheInputRelevant("assets/bgm-release-v1.json", "flagship")).toBe(true);
      expect(isDemoCacheInputRelevant("src/project/dialogueStyles.ts", "flagship")).toBe(false);
      expect(isDemoCacheInputRelevant("src/assets/sharedCharacterGraphics.json", "flagship")).toBe(false);
    });

    it("shouldRunPrDemoBake 는 데모·타일셋·코어 충돌 변경에만 true 를 돌려주고 일반 UI/문서 PR 은 건너뛴다", () => {
      expect(shouldRunPrDemoBake(["src/editor/panels/database.ts", "README.md", "openwiki/release-and-version.md"])).toEqual({
        run: false,
        matchedFiles: [],
      });
      expect(shouldRunPrDemoBake(["src/assets/beodeulCityTileset.json"])).toEqual({
        run: true,
        matchedFiles: ["src/assets/beodeulCityTileset.json"],
      });
      expect(shouldRunPrDemoBake(["src/project/flagship/fallen/forestMaps.ts", "src/editor/app.ts"])).toEqual({
        run: true,
        matchedFiles: ["src/project/flagship/fallen/forestMaps.ts"],
      });
      expect(shouldRunPrDemoBake(["src/project/collision.ts"])).toEqual({
        run: true,
        matchedFiles: ["src/project/collision.ts"],
      });
      expect(shouldRunPrDemoBake(["src/project/eventDrafts.ts"])).toEqual({
        run: true,
        matchedFiles: ["src/project/eventDrafts.ts"],
      });
      expect(shouldRunPrDemoBake(["src/project/types/events.ts"])).toEqual({
        run: true,
        matchedFiles: ["src/project/types/events.ts"],
      });
      expect(isDemoCacheInputRelevant("src/project/types/events.ts", "graph")).toBe(true);
      expect(isDemoCacheInputRelevant("src/project/types/events.ts", "flagship")).toBe(true);
      expect(shouldRunPrDemoBake(["src/project/types/database.ts", "src/project/persistence/electronRepository.ts"])).toEqual({
        run: false,
        matchedFiles: [],
      });
      expect(shouldRunPrDemoBake(["src/editor/tools/jrpgChapterTools.ts"])).toEqual({
        run: true,
        matchedFiles: ["src/editor/tools/jrpgChapterTools.ts"],
      });
      expect(shouldRunPrDemoBake(["src/editor/lootFeedback.ts"])).toEqual({
        run: true,
        matchedFiles: ["src/editor/lootFeedback.ts"],
      });
    });

    it("prunePerDemoCache 는 데모마다 최신 N개만 남기고 다른 데모의 항목은 지우지 않는다", () => {
      const dir = mkdtempSync(join(tmpdir(), "oprn-bake-prune-"));
      try {
        const v2 = join(dir, "v2");
        mkdirSync(v2, { recursive: true });
        const mk = (name: string, sec: number) => {
          const p = join(v2, name);
          mkdirSync(p, { recursive: true });
          writeFileSync(join(p, "marker"), "ok");
          const t = new Date(1_700_000_000_000 + sec * 1000);
          utimesSync(p, t, t);
          return p;
        };
        const oldFl = mk(`first-love-${"1".repeat(64)}`, 1);
        const midFl = mk(`first-love-${"2".repeat(64)}`, 2);
        const newFl = mk(`first-love-${"3".repeat(64)}`, 3);
        const cb = mk(`chrono-bell-${"a".repeat(64)}`, 0);
        prunePerDemoCache(dir, 2);
        expect(existsSync(oldFl)).toBe(false);
        expect(existsSync(midFl)).toBe(true);
        expect(existsSync(newFl)).toBe(true);
        expect(existsSync(cb)).toBe(true);
      } finally {
        rmSync(dir, { recursive: true, force: true });
      }
    });
  });
});
