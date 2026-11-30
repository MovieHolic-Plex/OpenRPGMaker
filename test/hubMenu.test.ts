// @vitest-environment happy-dom
import { describe, expect, it } from "vitest";
import { hubBoardFor, hubMenuEnabled, hubPageFor, renderHubMenu } from "@/player/hubMenu";
import type { PlayerStatusMenuActions } from "@/player/playerStatusMenuTypes";
import { normalizeSystemRecords } from "@/project/databaseRecordModel";
import { createBlankProject } from "@/project/defaults";
import { startSession } from "@/project/session";
import type { Project } from "@/project/types";

function combatProject(): Project {
  const project = createBlankProject();
  const map = Object.values(project.maps)[0]!;
  map.encounterRate = 25;
  map.troopIds = [project.database.troops[0]?.id ?? "troop_qa"];
  return project;
}

const noop = new Proxy({}, { get: () => () => undefined }) as PlayerStatusMenuActions;

describe("ESC 허브 메뉴", () => {
  it("기본으로 켜지고 옛 메뉴(legacy)를 고르면 꺼진다", () => {
    const project = combatProject();
    const session = startSession(project, 1);
    expect(hubMenuEnabled(project, session)).toBe(true);
    project.system.menuLayout = "hub";
    expect(hubMenuEnabled(project, session)).toBe(true);
    project.system.menuLayout = "legacy";
    expect(hubMenuEnabled(project, session)).toBe(false);
  });

  it("저장 정규화가 menuLayout·menuTheme 를 남기고 모르는 값은 버린다", () => {
    const project = createBlankProject();
    const kept = normalizeSystemRecords({ ...project.system, menuLayout: "hub", menuTheme: { window: "#203060", accent: "#ffcc66" } });
    expect(kept.menuLayout).toBe("hub");
    expect(kept.menuTheme).toEqual({ window: "#203060", accent: "#ffcc66" });
    const dropped = normalizeSystemRecords({ ...project.system, menuLayout: "fancy" as never });
    expect(dropped.menuLayout).toBeUndefined();
    expect(dropped.menuTheme).toBeUndefined();
  });

  it("전투 없는 게임은 허브를 켜도 옛 메뉴다", () => {
    const project = createBlankProject();
    project.system.menuLayout = "hub";
    expect(hubMenuEnabled(project, startSession(project, 1))).toBe(false);
  });

  it("컨트롤러 상태를 허브 쪽으로 옮긴다", () => {
    expect(hubPageFor({ mode: "main", selectedCommand: "items" }, false)).toBe("hub");
    expect(hubPageFor({ mode: "function", selectedCommand: "items" }, false)).toBe("items");
    expect(hubPageFor({ mode: "function", selectedCommand: "items", itemActionId: "x" }, false)).toBe("generic");
    expect(hubPageFor({ mode: "function", selectedCommand: "skills" }, false)).toBe("generic");
    expect(hubPageFor({ mode: "function", selectedCommand: "skills", skillActorId: "a" }, false)).toBe("skills");
    expect(hubPageFor({ mode: "function", selectedCommand: "skills", skillActorId: "a" }, true)).toBe("generic");
    expect(hubPageFor({ mode: "function", selectedCommand: "equipment", equipmentActorId: "a" }, false)).toBe("equipment");
    expect(hubPageFor({ mode: "function", selectedCommand: "save" }, false)).toBe("generic");
  });

  it("아이템 상세는 설명 전문과 32px 아이콘을 보인다", () => {
    const project = combatProject();
    project.system.menuLayout = "hub";
    const item = project.database.items.find((record) => record.description.length > 0)!;
    item.description = "첫 줄 설명이다.\n둘째 줄도 잘리지 않고 끝까지 보여야 하는 긴 설명이다.";
    const session = startSession(project, 1);
    session.inventory = { [item.id]: 3 };
    const panel = renderHubMenu({
      project, session, slots: [], mode: "function", selectedCommand: "items", actions: noop,
      board: { w: 480, h: 270, zoom: 1, tall: false }, hubSel: 0, hubCand: -1,
      hubActions: { focus: () => undefined, openPage: () => undefined, back: () => undefined },
    });
    expect(panel.dataset.hubPage).toBe("items");
    expect(panel.querySelector("[data-testid='hub-item-description']")?.textContent).toBe("첫 줄 설명이다. 둘째 줄도 잘리지 않고 끝까지 보여야 하는 긴 설명이다.");
    expect(panel.querySelector(`[data-testid='hub-item-${item.id}'] .hub-ic32, [data-testid='hub-item-${item.id}'] img`)).not.toBeNull();
    expect(panel.textContent).not.toContain("특수");
  });

  it("타이틀 배경 리소스가 있어도 ESC 허브 .hub-back 에 타이틀 일러스트를 깔지 않는다", () => {
    const project = combatProject();
    expect(project.system.titleResourceId).toBeTruthy();
    expect(project.system.titleScreen?.backgroundResourceId).toBeTruthy();
    const session = startSession(project, 1);
    const panel = renderHubMenu({
      project, session, slots: [], mode: "main", selectedCommand: "items", actions: noop,
      board: { w: 480, h: 270, zoom: 1, tall: false }, hubSel: 0, hubCand: -1,
      hubActions: { focus: () => undefined, openPage: () => undefined, back: () => undefined },
    });
    const back = panel.querySelector<HTMLElement>(".hub-back");
    expect(back).not.toBeNull();
    expect(back?.style.backgroundImage).toBe("");
    expect(back?.dataset.fallback).toBeUndefined();
  });

  it("허브 스킬 카드는 직업 습득 기술까지 세고, 장 라벨에 맵 이름이 이미 있으면 중복 출력하지 않는다", () => {
    const project = combatProject();
    const map = Object.values(project.maps)[0]!;
    map.name = "왕도 아스텔";
    project.system.chapter = { variableId: "var_test_chapter", labels: { "0": "제1막 · 왕도 아스텔" } };
    const session = startSession(project, 1);
    const leadId = session.partyActorIds[0]!;
    const lead = project.database.actors.find((a) => a.id === leadId)!;
    const cls = project.database.classes.find((c) => c.id === lead.classId);
    const skillId = project.database.skills[0]?.id;
    if (cls && skillId && !(cls.learnedSkills ?? []).some((l) => l.skillId === skillId)) {
      cls.learnedSkills = [...(cls.learnedSkills ?? []), { level: 1, skillId }];
    }
    session.actorSkillIds = {};
    const panel = renderHubMenu({
      project, session, slots: [], mode: "main", selectedCommand: "items", actions: noop,
      board: { w: 480, h: 270, zoom: 1, tall: false }, hubSel: 0, hubCand: -1,
      hubActions: { focus: () => undefined, openPage: () => undefined, back: () => undefined },
    });
    const skillTile = panel.querySelector("[data-testid='hub-tile-skills']")?.textContent ?? "";
    expect(skillTile).not.toContain("기술 0개");
    const info = panel.querySelector(".hub-sys .info")?.textContent ?? "";
    expect(info.split("왕도 아스텔").length - 1).toBe(1);
  });

  it("hubBoardFor 가 adaptive 무대 크기를 읽고 극단 비율에서도 잘리지 않게 맞춘다", () => {
    const project = combatProject();
    project.system.playResolution = { width: 480, height: 270 };
    const mkViewport = (w: number, h: number, windowPanelH?: number): HTMLElement => {
      const vp = document.createElement("div");
      vp.className = "play-viewport";
      vp.style.setProperty("--play-logical-width", `${w}px`);
      vp.style.setProperty("--play-logical-height", `${h}px`);
      if (windowPanelH !== undefined) {
        vp.dataset.windowPanel = "true";
        vp.style.setProperty("--panel-h", `${windowPanelH}px`);
      }
      return vp;
    };

    // UWQHD 3440×1440 (6x → 574×240): 가로 꽉 채움, zoom 1, 잘림 0
    expect(hubBoardFor(project, mkViewport(574, 240))).toMatchObject({ w: 574, h: 240, zoom: 1, tall: false, offsetX: 0, offsetY: 0 });
    // QHD 2560×1440 (5x → 512×288): 가로·세로 꽉 채움
    expect(hubBoardFor(project, mkViewport(512, 288))).toMatchObject({ w: 512, h: 288, zoom: 1, tall: false, offsetX: 0, offsetY: 0 });
    // HD 1280×720 (3x → 427×240): 가로 배치 유지 + 427×240 안에 축소 맞춤
    const hd = hubBoardFor(project, mkViewport(427, 240));
    expect(hd.tall).toBe(false);
    expect(hd.w * hd.zoom).toBeLessThanOrEqual(427.5);
    expect(hd.h * hd.zoom).toBeLessThanOrEqual(240.5);
    // Super-ultrawide 5120×1440 (8x → 640×180): 세로 잘림 없이 중앙 축소 맞춤
    const sw = hubBoardFor(project, mkViewport(640, 180));
    expect(sw.tall).toBe(false);
    expect(sw.w * sw.zoom).toBeLessThanOrEqual(640.5);
    expect(sw.h * sw.zoom).toBeLessThanOrEqual(180.5);
    // Narrow desktop 420×800 (2x → 210×400): 세로 tall 모드 + 210 폭 안에 맞춤
    const narrow = hubBoardFor(project, mkViewport(210, 400));
    expect(narrow.tall).toBe(true);
    expect(narrow.w * narrow.zoom).toBeLessThanOrEqual(210.5);
    expect(narrow.h * narrow.zoom).toBeLessThanOrEqual(400.5);
    // Mobile portrait windowPanel: 320×panelH 그대로
    expect(hubBoardFor(project, mkViewport(195, 230, 400))).toMatchObject({ w: 320, h: 400, zoom: 1, tall: true });
  });

  it("터치 UI 호스트에서는 PC 단축키(Esc·Q/E·1~4) 대신 터치 안내(B 돌아가기)를 표시한다", () => {
    const project = combatProject();
    const session = startSession(project, 1);
    const leadId = session.partyActorIds[0]!;
    const hubPanel = renderHubMenu({
      project, session, slots: [], mode: "main", selectedCommand: "items", actions: noop,
      board: { w: 320, h: 360, zoom: 1, tall: true, touch: true }, hubSel: 0, hubCand: -1,
      hubActions: { focus: () => undefined, openPage: () => undefined, back: () => undefined },
    });
    expect(hubPanel.querySelector("[data-testid='hub-tile-items'] .k")).toBeNull();
    const skillsPanel = renderHubMenu({
      project, session, slots: [], mode: "detail", selectedCommand: "skills", skillActorId: leadId, actions: noop,
      board: { w: 320, h: 360, zoom: 1, tall: true, touch: true }, hubSel: 0, hubCand: -1,
      hubActions: { focus: () => undefined, openPage: () => undefined, back: () => undefined },
    });
    const headText = skillsPanel.querySelector(".hub-head")?.textContent ?? "";
    expect(headText).toContain("B 돌아가기");
    expect(headText).not.toContain("Esc 돌아가기");
    expect(skillsPanel.querySelector(".hub-head .kb")).toBeNull();
  });
});
