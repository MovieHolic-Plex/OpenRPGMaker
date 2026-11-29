import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it, vi } from "vitest";
import { BOOT_TIP_LINES, bootBriefLines } from "@/app/bootBrief";
import { desktopWindowChrome } from "@/app/windowChrome";
import { isWindowControlAction, windowChromeFor, WINDOW_CONTROL_ACTIONS } from "../electron/shared/windowControl";
import { firstShowSteps } from "../electron/main/windowShow";
import { isolateTimers } from "./mergedTeardown";

describe("bootBrief", () => {
  isolateTimers();
  const project = {
    meta: { title: "Medieval · 공용 타일과 AI 조립 참고" },
    maps: { a: {}, b: {}, c: {}, d: {} },
    tilesets: { t: {} },
    database: { items: [{}, {}] },
  };
  describe("bootBriefLines", () => {
    it("reads the open project when a model is connected", () => {
      expect(bootBriefLines(project, true)).toEqual([
        "Medieval · 공용 타일과 AI 조립 참고",
        "맵 4개 · 아이템 2개",
        "타일셋 1개",
      ]);
    });

    it("uses a title when the project name is blank", () => {
      expect(bootBriefLines({ ...project, meta: { title: "  " } }, true)[0]).toBe("제목 없는 프로젝트");
    });

    it("keeps feature names when no model is connected", () => {
      expect(bootBriefLines(project, false)).toEqual(BOOT_TIP_LINES);
    });
  });
});

describe("desktopWindowControls", () => {
  isolateTimers();
  describe("데스크톱 창 컨트롤 계약", () => {
    it("메인이 받는 동작은 네 가지뿐이고 그 밖은 모두 거절한다", () => {
      // Break: 렌더러가 보낸 임의 문자열(예: "destroy")을 그대로 창 메서드에 넘기면 닫기 절차를 우회한다.
      expect([...WINDOW_CONTROL_ACTIONS]).toEqual(["toggle-fullscreen", "minimize", "toggle-maximize", "close"]);
      for (const ok of WINDOW_CONTROL_ACTIONS) expect(isWindowControlAction(ok)).toBe(true);
      for (const bad of ["destroy", "quit", "maximize", "", undefined, null, 1, {}, ["close"]]) expect(isWindowControlAction(bad)).toBe(false);
    });

    it("아직 보이지 않은 창을 처음 보일 때 전체화면을 강제하지 않고 창 모드로 보인다", () => {
      // Break: 앱 실행 시 전체화면을 강제하면 사용자가 원하지 않아도 전체화면으로 열린다.
      expect(firstShowSteps("darwin")).toEqual(["show"]);
      expect(firstShowSteps("win32")).toEqual(["show"]);
      expect(firstShowSteps("linux")).toEqual(["show"]);
    });

    it("Windows·Linux 는 단추를 직접 그리고 macOS 는 OS 신호등을 쓴다", () => {
      // Break: macOS 에서도 오른쪽 단추를 그려 신호등과 이중이 된다.
      expect(windowChromeFor("win32")).toEqual({ platform: "win32", drawsOwnButtons: true });
      expect(windowChromeFor("linux")).toEqual({ platform: "linux", drawsOwnButtons: true });
      expect(windowChromeFor("freebsd")).toEqual({ platform: "linux", drawsOwnButtons: true });
      expect(windowChromeFor("darwin")).toEqual({ platform: "darwin", drawsOwnButtons: false });
    });

    it("브릿지가 없으면(브라우저·팀 페이지) 창 크롬을 만들지 않는다", () => {
      // Break: 브라우저에서 단추가 떠서 눌러도 아무 일도 안 일어난다.
      expect(desktopWindowChrome(undefined, { platform: "Win32", userAgent: "" })).toBeNull();
      expect(desktopWindowChrome({}, undefined)).toBeNull();
    });

    it("프리로드가 준 platform 을 우선하고, 없으면 navigator 로 추정한다", () => {
      const control = vi.fn(async () => true);
      expect(desktopWindowChrome({ windowControl: control, platform: "darwin" }, { platform: "Win32", userAgent: "" })).toMatchObject({ platform: "darwin", drawsOwnButtons: false });
      expect(desktopWindowChrome({ windowControl: control }, { platform: "MacIntel", userAgent: "" })).toMatchObject({ platform: "darwin" });
      expect(desktopWindowChrome({ windowControl: control }, { platform: "Win32", userAgent: "" })).toMatchObject({ platform: "win32", drawsOwnButtons: true });
      expect(desktopWindowChrome({ windowControl: control }, { platform: "Linux x86_64", userAgent: "" })).toMatchObject({ platform: "linux" });
    });

    it("강제 다크 첫 화면(.fr-root.is-blades·.start-boot)에서 창 단추 전경이 밝은 색으로 전환되고 부팅 로더·모달 위에 놓인다", () => {
      // Break: 라이트 OS(--text-1 #1F1F1E)에서 강제 다크 블레이드(#090a0f) 위에 검은 창 단추가 그려지거나,
      // #oprn-boot-loader 등이 창 단추를 덮어 최소화·닫기가 안 보이게 된다.
      const read = (rel: string) => readFileSync(resolve(process.cwd(), rel), "utf8");
      const wcCss = read("src/styles/shell/window-controls.css");
      const indexHtml = read("index.html");
      const rmCss = read("src/styles/resources/resource-manager.part-6.css");
      const aiCss = read("src/editor/panels/aiAuthoring/style.css");

      const wcZ = Number(/\.studio-window-controls\s*\{[\s\S]*?z-index:\s*(\d+)/.exec(wcCss)?.[1]);
      const bootZ = Number(/#oprn-boot-loader\s*\{[\s\S]*?z-index:\s*(\d+)/.exec(indexHtml)?.[1]);
      const rmZ = Number(/\.rm-url-backdrop\s*\{[\s\S]*?z-index:\s*(\d+)/.exec(rmCss)?.[1]);
      const aiZ = Number(/\.ai-authoring-backdrop\s*\{[\s\S]*?z-index:\s*(\d+)/.exec(aiCss)?.[1]);

      expect(wcZ).toBeGreaterThan(bootZ);
      expect(wcZ).toBeGreaterThan(rmZ);
      expect(wcZ).toBeGreaterThan(aiZ);
      expect(wcCss).toMatch(/body\.has-window-buttons:has\(\.fr-root\.is-blades,\s*\.start-boot\)\s*\.studio-window-controls\s*\{[\s\S]*?--swc-fg:\s*#f8fafc/i);
    });
  });
});
