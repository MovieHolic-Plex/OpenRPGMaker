// test/appUpdate.test.ts
// 앱 자동 업데이트의 순수 판단(electron/shared/appUpdate.ts). 설치 형태 판정이 틀리면 portable 이 스스로를
// 지우려 하거나(설치판 경로), 설치판이 칩만 띄우고 끝난다. 실제 교체·재시작은 CI e2e(app-update-e2e.yml)가 본다.
import { describe, expect, it } from "vitest";
import {
  APP_UPDATE_CHECK_TIMEOUT_MS,
  APP_UPDATE_FIRST_CHECK_MS,
  APP_UPDATE_INTERVAL_MS,
  APP_UPDATE_REOPEN_TTL_MS,
  appUpdateButtonView,
  appUpdateChipText,
  appUpdateIndicatorView,
  appUpdateModeFor,
  appUpdateQuitAndInstallOptions,
  appUpdateVersionJumpLabel,
  compareSemver,
  formatDownloadProgressMeta,
  formatUpdateBytes,
  formatUpdateEta,
  formatUpdateSpeed,
  isDeltaUpdateTransfer,
  isReleaseNoteHeading,
  isSafeReleaseDownloadUrl,
  isUpdateSnoozed,
  parseReleaseNoteCategory,
  portableDownloadUrl,
  releasePageUrl,
  releasesLatestPageUrl,
  releasesListPageUrl,
  resolveValidReopenProjectDirs,
  restoreLaunchEnv,
  shouldRefreshPreparedUpdate,
  snapshotLaunchEnv,
  summarizeReleaseNotes,
  summarizeReleaseNotesRange,
  summarizeReleaseNotesRangeDetailed,
} from "../electron/shared/appUpdate";

describe("appUpdateModeFor", () => {
  it("윈도 portable 은 알리기만, 설치판은 자동", () => {
    expect(appUpdateModeFor({ platform: "win32", isPackaged: true, env: { PORTABLE_EXECUTABLE_FILE: "C:\\a.exe" } })).toBe("manual");
    expect(appUpdateModeFor({ platform: "win32", isPackaged: true, env: {} })).toBe("auto");
  });

  it("리눅스는 AppImage 로 켰을 때만 자동이고, 개발 실행·맥은 끈다", () => {
    expect(appUpdateModeFor({ platform: "linux", isPackaged: true, env: { APPIMAGE: "/x/OPRN.AppImage" } })).toBe("auto");
    expect(appUpdateModeFor({ platform: "linux", isPackaged: true, env: {} })).toBe("off");
    expect(appUpdateModeFor({ platform: "win32", isPackaged: false, env: {} })).toBe("off");
    expect(appUpdateModeFor({ platform: "darwin", isPackaged: true, env: {} })).toBe("off");
  });
});

describe("appUpdateChipText", () => {
  it("다 받았을 때와 portable 새 판일 때만 칩을 띄운다", () => {
    expect(appUpdateChipText({ kind: "ready", version: "0.420.0" })).toBe("v0.420 준비됨 · 다시 시작");
    expect(appUpdateChipText({ kind: "available", version: "0.420.0", downloadUrl: portableDownloadUrl("0.420.0") })).toBe("새 버전 있음 · 내려받기");
    expect(appUpdateChipText({ kind: "downloading", version: "0.420.0" })).toBeNull();
    expect(appUpdateChipText({ kind: "idle" })).toBeNull();
  });

  it("portable 링크는 그 판의 고정 이름 exe 다", () => {
    expect(portableDownloadUrl("v0.420.0")).toBe("https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/download/v0.420.0/OPRN.Studio-windows.exe");
  });
});

describe("summarizeReleaseNotes", () => {
  it("GitHub 피드 HTML 의 「주요 변경」 절에서 항목만 최대 3개 뽑고 PR 번호를 뗀다", () => {
    const html = "<h2>주요 변경</h2><ul><li>앱 안 자동 업데이트 (#5010)</li><li><strong>윈도</strong> 설치판</li><li>셋</li><li>넷</li></ul><h2>개발</h2><ul><li>내부</li></ul>";
    expect(summarizeReleaseNotes(html)).toEqual(["앱 안 자동 업데이트", "윈도 설치판", "셋"]);
  });

  it("「주요 변경」 절이 끝나면 다음 절 항목을 가져오지 않는다", () => {
    expect(summarizeReleaseNotes("## 주요 변경\n- 하나\n## 개발\n- 내부")).toEqual(["하나"]);
  });

  it("릴리스 본문 항목 끝의 PR 번호와 커밋 해시를 함께 뗈다", () => {
    expect(summarizeReleaseNotes("## 주요 변경\n- ai — 영역 지시에 다리를 더한다 (#5084) (e875d17)")).toEqual(["ai — 영역 지시에 다리를 더한다"]);
  });

  it("긴 한국어 릴리스 노트 문장도 70자에서 잘리지 않고 최대 140자까지 보존한다", () => {
    const longLine = "새 버전이 있으면 편집기와 시작 화면 오른쪽 상단에 녹색 업데이트 아이콘이 뜨고, 클릭하면 중앙 대화상자로 이번 변경 내역을 쾌적하게 확인할 수 있습니다";
    expect(summarizeReleaseNotes(`## 주요 변경\n- ${longLine}`)).toEqual([longLine]);
  });

  it("항목이 없거나 본문이 아니면 빈 배열", () => {
    expect(summarizeReleaseNotes("그냥 문장")).toEqual([]);
    expect(summarizeReleaseNotes(null)).toEqual([]);
  });
});

describe("summarizeReleaseNotesRange", () => {
  const rel = (tag: string, items: string[], extra: Record<string, unknown> = {}) => ({
    tag_name: tag,
    body: `## 주요 변경\n${items.map((item) => `- ${item}`).join("\n")}`,
    ...extra,
  });
  const feed = [rel("v0.428.0", ["가"]), rel("v0.427.0", ["나", "다"]), rel("v0.426.0", ["라"]), rel("v0.425.0", ["마"])];

  it("밀린 판이 둘 이상이면 새 것부터 버전 제목을 앞세운다 (현재 판은 뺀다)", () => {
    expect(summarizeReleaseNotesRange(feed, "0.426.0", "0.428.0")).toEqual(["## v0.428", "가", "## v0.427", "나", "다"]);
  });

  it("밀린 판이 하나면 제목 없이 그 줄만 준다", () => {
    const lines = summarizeReleaseNotesRange(feed, "0.427.0", "0.428.0");
    expect(lines).toEqual(["가"]);
    expect(lines.some(isReleaseNoteHeading)).toBe(false);
  });

  it("초안·시험판·latest 보다 새 판·변경 줄 없는 판은 건너뛴다", () => {
    const mixed = [
      rel("v0.430.0", ["아직"]),
      rel("v0.429.0", ["초안"], { draft: true }),
      { tag_name: "v0.428.0", body: "그냥 문장" },
      rel("v0.427.0", ["시험"], { prerelease: true }),
      rel("v0.426.0", ["진짜"]),
      rel("v0.425.0", ["또"]),
    ];
    expect(summarizeReleaseNotesRange(mixed, "0.424.0", "0.428.0")).toEqual(["## v0.426", "진짜", "## v0.425", "또"]);
  });

  it("판당·전체 줄 한도를 지키고 오래된 판부터 자른다", () => {
    const many = ["a", "b", "c", "d", "e", "f", "g"];
    const big = [rel("v0.428.0", many), rel("v0.427.0", many), rel("v0.426.0", many)];
    const lines = summarizeReleaseNotesRange(big, "0.425.0", "0.428.0", { perVersionMax: 5, totalMax: 12 });
    expect(lines).toEqual(["## v0.428", "a", "b", "c", "d", "e", "## v0.427", "a", "b", "c", "d", "e"]);
  });

  it("릴리스가 없거나 구간 밖이면 빈 배열", () => {
    expect(summarizeReleaseNotesRange([], "0.1.0", "0.2.0")).toEqual([]);
    expect(summarizeReleaseNotesRange(feed, "0.428.0", "0.428.0")).toEqual([]);
  });

  it("summarizeReleaseNotesRangeDetailed 은 통합 버전 수·생략 버전 수·상한 초과 여부를 함께 계산한다", () => {
    const many = ["a", "b", "c", "d", "e"];
    const big = [
      rel("v0.462.0", many),
      rel("v0.461.0", many),
      { tag_name: "v0.460.0", body: "노트 없음" },
      rel("v0.459.0", many),
    ];
    const detail = summarizeReleaseNotesRangeDetailed(big, "0.420.0", "0.462.0", {
      perVersionMax: 5,
      totalMax: 12,
      fetchedLimit: 4,
    });
    expect(detail.versionCount).toBe(4);
    expect(detail.omittedVersionCount).toBe(1);
    expect(detail.moreThanFetched).toBe(true);
    expect(detail.lines).toEqual(["## v0.462", ...many, "## v0.461", ...many]);
  });
});

describe("shouldRefreshPreparedUpdate & appUpdateVersionJumpLabel", () => {
  it("이미 받아 둔 ready 버전보다 더 새 릴리스가 나왔을 때만 갱신을 허용한다", () => {
    expect(shouldRefreshPreparedUpdate("0.450.0", "0.462.0")).toBe(true);
    expect(shouldRefreshPreparedUpdate("0.450.0", "v0.451.0")).toBe(true);
    expect(shouldRefreshPreparedUpdate("0.462.0", "0.462.0")).toBe(false);
    expect(shouldRefreshPreparedUpdate("0.462.0", "0.461.0")).toBe(false);
    expect(shouldRefreshPreparedUpdate("0.462.0", null)).toBe(false);
    expect(shouldRefreshPreparedUpdate("0.462.0", "")).toBe(false);
  });

  it("단일·다중·상한 초과 버전 점프 배지 문구를 일관되게 만든다", () => {
    expect(appUpdateVersionJumpLabel({ currentVersion: "0.461.0", targetVersion: "0.462.0", versionCount: 1 })).toBe("v0.461 → v0.462");
    expect(appUpdateVersionJumpLabel({ currentVersion: "0.420.0", targetVersion: "0.462.0", versionCount: 42 })).toBe("v0.420 → v0.462 · 42개 버전 통합");
    expect(appUpdateVersionJumpLabel({ currentVersion: "0.300.0", targetVersion: "0.462.0", versionCount: 100, moreThanFetched: true })).toBe("v0.300 → v0.462 · 100+개 버전 통합");
  });
});

describe("restoreLaunchEnv", () => {
  it("새 판에 물려줄 환경에서 실행이 쓴 경로는 지우고 켜질 때 값은 돌려놓는다", () => {
    const launch = snapshotLaunchEnv({ OPRN_RENDERER_DIR: "/user/dist" });
    const env: Record<string, string | undefined> = {
      PATH: "/bin",
      OPRN_OH_MY_PI_WORKER_BIN: "/tmp/.mount_old/resources/app.asar.unpacked/dist-electron/oh-my-pi-worker",
      OPRN_RENDERER_DIR: "/tmp/.mount_old/resources/app.asar/dist",
    };
    restoreLaunchEnv(env, launch);
    expect(env).toEqual({ PATH: "/bin", OPRN_RENDERER_DIR: "/user/dist" });
  });

  it("저장소 뿌리(OPRN_REPO_ROOT)도 켜질 때 값으로 돌린다 — 새 판이 옛 설치 경로를 물려받지 않게", () => {
    const fresh = snapshotLaunchEnv({});
    const env: Record<string, string | undefined> = { OPRN_REPO_ROOT: "/tmp/.mount_old/resources/app.asar" };
    restoreLaunchEnv(env, fresh);
    expect(env).toEqual({});
    const given = snapshotLaunchEnv({ OPRN_REPO_ROOT: "/home/me/oprn" });
    const later: Record<string, string | undefined> = { OPRN_REPO_ROOT: "/tmp/.mount_old/resources/app.asar" };
    restoreLaunchEnv(later, given);
    expect(later).toEqual({ OPRN_REPO_ROOT: "/home/me/oprn" });
  });
});

describe("compareSemver", () => {
  it("v 접두사와 프리릴리스를 포함해 버전을 비교한다", () => {
    expect(compareSemver("0.421.0", "0.420.0")).toBeGreaterThan(0);
    expect(compareSemver("v0.420.0", "0.420.0")).toBe(0);
    expect(compareSemver("0.420.0", "0.420.0-dev.1")).toBeGreaterThan(0);
    expect(compareSemver("0.420.0-beta.2", "0.420.0-beta.10")).toBeLessThan(0);
    expect(compareSemver("0.419.9", "0.420.0")).toBeLessThan(0);
  });
});

describe("isSafeReleaseDownloadUrl", () => {
  it("공식 저장소 릴리스 주소만 허용한다", () => {
    expect(isSafeReleaseDownloadUrl(portableDownloadUrl("0.420.0"))).toBe(true);
    expect(isSafeReleaseDownloadUrl(releasesLatestPageUrl())).toBe(true);
    expect(isSafeReleaseDownloadUrl("https://evil.example/OPRN.exe")).toBe(false);
  });
});

describe("appUpdateButtonView", () => {
  const base = { mode: "auto" as const, enabled: true, currentVersion: "0.420.0" };

  it("상태별 버튼 문구·활성·동작을 일관되게 돌려준다", () => {
    expect(appUpdateButtonView({ ...base, state: { kind: "idle" } })).toMatchObject({
      label: "업데이트 확인", action: "check", disabled: false,
    });
    expect(appUpdateButtonView({ ...base, state: { kind: "checking" } })).toMatchObject({
      label: "확인 중…", action: "none", disabled: true,
    });
    expect(appUpdateButtonView({ ...base, state: { kind: "downloading", version: "0.421.0", percent: 42.4 } })).toMatchObject({
      label: "내려받는 중 42%", detail: "v0.421 을 내려받고 있어요 (42%).", action: "none", disabled: true,
    });
    expect(appUpdateButtonView({ ...base, state: { kind: "downloading", version: "0.421.0" } })).toMatchObject({
      label: "다운로드 준비 중…", detail: "v0.421 내려받기를 준비하고 있어요…", action: "none", disabled: true,
    });
    expect(appUpdateButtonView({ ...base, state: { kind: "ready", version: "0.421.0" } })).toMatchObject({
      label: "v0.421 다시 시작", action: "install", disabled: false,
    });
    expect(appUpdateButtonView({ ...base, state: { kind: "available", version: "0.421.0", downloadUrl: releasesLatestPageUrl() } })).toMatchObject({
      label: "v0.421 내려받기", action: "download", disabled: false,
    });
    expect(appUpdateButtonView({ ...base, state: { kind: "up-to-date", checkedAt: 1 } })).toMatchObject({
      label: "업데이트 확인", detail: "최신 버전이에요 (v0.420)", action: "check", disabled: false,
    });
    expect(appUpdateButtonView({ ...base, state: { kind: "error", message: "네트워크 오류" } })).toMatchObject({
      label: "다시 확인", detail: "네트워크 오류", action: "check", disabled: false,
    });
  });

  it("자동 업데이트 확인 주기는 시작 15초 후·이후 15분 간격, 수동 확인 타임아웃은 15초다", () => {
    expect(APP_UPDATE_FIRST_CHECK_MS).toBe(15_000);
    expect(APP_UPDATE_INTERVAL_MS).toBe(15 * 60 * 1000);
    expect(APP_UPDATE_CHECK_TIMEOUT_MS).toBe(15_000);
  });
});

describe("appUpdateQuitAndInstallOptions", () => {
  it("Windows NSIS 는 원클릭 진행 창이 바로 보이게 isSilent=false, Linux·e2e 는 무음 교체를 쓴다", () => {
    expect(appUpdateQuitAndInstallOptions({ platform: "win32" })).toEqual({ isSilent: false, isForceRunAfter: true });
    expect(appUpdateQuitAndInstallOptions({ platform: "win32", e2e: true })).toEqual({ isSilent: true, isForceRunAfter: true });
    expect(appUpdateQuitAndInstallOptions({ platform: "linux" })).toEqual({ isSilent: true, isForceRunAfter: true });
  });
});

describe("appUpdateIndicatorView", () => {
  it("새 버전 감지·다운로드·준비 상태에서만 오른쪽 상단 녹색 아이콘과 변경 사항 정보를 돌려준다", () => {
    expect(appUpdateIndicatorView({ kind: "idle" })).toBeNull();
    expect(appUpdateIndicatorView({ kind: "checking" })).toBeNull();
    expect(appUpdateIndicatorView({ kind: "up-to-date", checkedAt: 1 })).toBeNull();
    expect(appUpdateIndicatorView({ kind: "error", message: "네트워크 오류" })).toBeNull();
    expect(appUpdateIndicatorView({ kind: "downloading", version: "0.421.0", percent: 42.4, releaseNotes: ["자동 저장 개선"] })).toMatchObject({
      kind: "downloading",
      version: "0.421",
      percent: 42,
      label: "새 버전 v0.421 내려받는 중 (42%)",
      notes: ["자동 저장 개선"],
      releaseUrl: releasePageUrl("0.421.0"),
      action: "info",
    });
    expect(appUpdateIndicatorView({ kind: "downloading", version: "0.421.0" })).toMatchObject({
      kind: "downloading",
      version: "0.421",
      percent: null,
      label: "새 버전 v0.421 내려받는 중…",
      notes: [],
      action: "info",
    });
    expect(appUpdateIndicatorView({ kind: "ready", version: "0.421.0", releaseNotes: ["새 UI", "버그 수정"] })).toMatchObject({
      kind: "ready",
      version: "0.421",
      label: "새 버전 v0.421 준비됨 · 변경 사항 보기",
      notes: ["새 UI", "버그 수정"],
      releaseUrl: "https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/tag/v0.421.0",
      action: "install",
    });
    expect(appUpdateIndicatorView({ kind: "available", version: "0.421.0", downloadUrl: portableDownloadUrl("0.421.0") })).toMatchObject({
      kind: "available",
      version: "0.421",
      label: "새 버전 v0.421 있음 · 변경 사항 보기",
      notes: [],
      versionCount: null,
      omittedVersionCount: 0,
      moreThanFetched: false,
      action: "download",
    });
    expect(appUpdateIndicatorView({
      kind: "ready",
      version: "0.462.0",
      releaseNotes: ["## v0.462", "새 기능", "## v0.461", "버그 수정"],
      versionCount: 42,
      omittedVersionCount: 34,
      moreThanFetched: false,
    })).toMatchObject({
      kind: "ready",
      version: "0.462",
      versionCount: 42,
      omittedVersionCount: 34,
      moreThanFetched: false,
      releaseUrl: releasesListPageUrl(),
      action: "install",
    });
    expect(appUpdateIndicatorView({
      kind: "available",
      version: "0.463.0",
      downloadUrl: releasesLatestPageUrl(),
      canAutoDownload: true,
      cancelled: true,
    })).toMatchObject({
      kind: "available",
      version: "0.463",
      canAutoDownload: true,
      cancelled: true,
      action: "start-download",
    });
    expect(appUpdateIndicatorView({
      kind: "downloading",
      version: "0.463.0",
      percent: 50,
      transferredBytes: 15 * 1024 * 1024,
      totalBytes: 30 * 1024 * 1024,
      bytesPerSecond: 5 * 1024 * 1024,
    })).toMatchObject({
      kind: "downloading",
      percent: 50,
      isDelta: true,
      progressMeta: "15.0 MB / 30.0 MB · 5.0 MB/s · 약 3초 남음",
    });
  });
});

describe("download formatting, snooze, note category, and reopen restore", () => {
  it("전송 용량·속도·남은 시간과 차등 패치 여부를 일관되게 포맷한다", () => {
    expect(formatUpdateBytes(512)).toBe("512 B");
    expect(formatUpdateBytes(15 * 1024 * 1024)).toBe("15.0 MB");
    expect(formatUpdateBytes(682 * 1024 * 1024)).toBe("682 MB");
    expect(formatUpdateSpeed(12.5 * 1024 * 1024)).toBe("12.5 MB/s");
    expect(formatUpdateEta(10, 100, 10)).toBe("약 9초 남음");
    expect(formatUpdateEta(99, 100, 10)).toBe("곧 완료");
    expect(isDeltaUpdateTransfer(35 * 1024 * 1024)).toBe(true);
    expect(isDeltaUpdateTransfer(680 * 1024 * 1024)).toBe(false);
    expect(formatDownloadProgressMeta({
      transferredBytes: 10 * 1024 * 1024,
      totalBytes: 40 * 1024 * 1024,
      bytesPerSecond: 10 * 1024 * 1024,
    })).toBe("10.0 MB / 40.0 MB · 10.0 MB/s · 약 3초 남음");
  });

  it("스누즈 만료 여부를 시각 기준으로 판정한다", () => {
    expect(isUpdateSnoozed(2_000, 1_000)).toBe(true);
    expect(isUpdateSnoozed(1_000, 1_000)).toBe(false);
    expect(isUpdateSnoozed(null, 1_000)).toBe(false);
  });

  it("릴리스 노트 줄에서 카테고리 배지를 추출한다", () => {
    expect(parseReleaseNoteCategory("feat(editor): 자동 복원 추가")).toEqual({
      badge: "기능",
      tone: "feat",
      text: "자동 복원 추가",
    });
    expect(parseReleaseNoteCategory("ai — 영역 지시에 다리를 더한다")).toEqual({
      badge: "AI",
      tone: "ai",
      text: "영역 지시에 다리를 더한다",
    });
    expect(parseReleaseNoteCategory("일반 변경 사항")).toEqual({
      badge: null,
      tone: "default",
      text: "일반 변경 사항",
    });
  });

  it("업데이트 재시작 복원 목록은 유효 기간 안의 중복 없는 경로만 돌려준다", () => {
    const now = 1_000_000;
    expect(resolveValidReopenProjectDirs({ dirs: ["/a", " /b ", "/a", ""], savedAt: now - 5_000 }, now)).toEqual(["/a", "/b"]);
    expect(resolveValidReopenProjectDirs({ dirs: ["/a"], savedAt: now - APP_UPDATE_REOPEN_TTL_MS - 1 }, now)).toEqual([]);
  });
});
