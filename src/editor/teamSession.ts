import { syncTeamReadOnlyUi } from './teamReadOnlyUi';
import { setTeamRole } from '@/project/teamAccess';
import { store } from '@/project/store';
import type { TeamStatus } from '../../electron/shared/team';
import { toast } from '@/util/toast';
import { TEAM_COLLAB_ENABLED } from '../../electron/shared/teamCollab';

let latest: TeamStatus | null = null;
let hostConnectionIndicator: HTMLButtonElement | undefined;
const HOST_DISCONNECTED_DETAIL = '프로젝트 저장 호스트와 연결이 끊겼어요. 편집을 계속할 수 있고 다시 연결되면 자동으로 저장해요.';
export function teamSessionStatus(): TeamStatus | null { return latest; }

export function renderHostConnectionIndicator(): HTMLElement {
  if (hostConnectionIndicator?.ownerDocument === document) return hostConnectionIndicator;
  const indicator = document.createElement('button');
  indicator.type = 'button';
  indicator.className = 'studio-host-connection';
  indicator.hidden = true;
  indicator.title = HOST_DISCONNECTED_DETAIL;
  indicator.textContent = '프로젝트 저장 연결 끊김';
  indicator.addEventListener('click', () => toast(HOST_DISCONNECTED_DETAIL, { durationMs: 5000 }));
  hostConnectionIndicator = indicator;
  return indicator;
}

export async function initializeTeamAccess(): Promise<void> {
  if (!window.oprn?.team) return;
  setTeamRole(null);
  try { latest = await window.oprn.team.status(); setTeamRole(latest.member.role); }
  catch { latest = null; }
}

/**
 * Poll the durable revision, not PRAGMA data_version (same-connection writes do not change it).
 *
 * 리비전 폴링·역할 읽기는 혼자 쓰는 호스트 프로젝트에도 필요하다(다른 탭·창이 저장한 변경을 받아 온다) — 그대로 둔다.
 * 위에 얹힌 사람 팀 협업 표면(팀 이름·팀원 이름 막대, 「팀 관리 ↗」)은
 * @deprecated multi-user team collaboration is not supported yet (2026-10-21).
 * TEAM_COLLAB_ENABLED 가 꺼져 있으면 톱바에서 호스트 연결 끊김만 표시한다.
 */
export function startTeamSession(): void {
  const bridge = window.oprn?.team;
  if (!bridge) return;
  // `initializeTeamAccess()` already fetched the revision immediately before the
  // project boot. Starting at -1 makes the first poll call refreshFromHost(),
  // which downloads and deserializes the same multi-megabyte project a second
  // time before the editor has even painted its first frame.
  //
  // Keep the earlier revision as the baseline so a write that lands during boot
  // is still detected: the next status response will differ and trigger the
  // normal clean-editor refresh path.
  let seen = latest?.revision ?? -1, running = false;
  const bar = document.createElement('aside');
  bar.className = 'oprn-team-session-bar';
  bar.setAttribute('aria-label', TEAM_COLLAB_ENABLED ? '팀 연결 상태' : '호스트 연결 상태');
  Object.assign(bar.style, { position: 'fixed', bottom: '14px', left: 'min(340px, 24vw)', maxWidth: 'calc(100vw - 360px)', zIndex: '90', display: 'flex', alignItems: 'center', gap: '10px', background: '#fffdf8', color: '#625b4e', border: '1px solid #ddd4c4', borderRadius: '10px', boxShadow: '0 3px 12px #3027190d', padding: '9px 12px', fontSize: '11px' });
  const text = document.createElement('span');
  bar.append(text);
  if (TEAM_COLLAB_ENABLED && !window.oprn?.closeIsHostDriven) {
    const link = document.createElement('a'); link.href = '/__oprn/team' + (new URLSearchParams(location.search).has('hostProject') ? '?hostProject=' + encodeURIComponent(new URLSearchParams(location.search).get('hostProject')!) : ''); link.target = '_blank'; link.rel = 'noopener';
    Object.assign(link.style, { color: '#596c50', fontWeight: '600', whiteSpace: 'nowrap', textDecoration: 'none' });
    link.textContent = '팀 관리 ↗'; bar.append(link);
  }
  if (TEAM_COLLAB_ENABLED) {
    document.body.append(bar);
    document.body.classList.add('has-team-session-bar');
  }
  syncTeamReadOnlyUi();
  const poll = async () => {
    if (running) return;
    running = true;
    let receivedStatus = false;
    try {
      latest = await bridge.status();
      receivedStatus = true;
      if (!TEAM_COLLAB_ENABLED) renderHostConnectionIndicator().hidden = true;
      setTeamRole(latest.member.role);
      syncTeamReadOnlyUi();
      // Our own autosave bumps the revision too; refetching it downloaded and re-hashed
      // the whole project a few seconds after every save.
      if (latest.revision !== seen && store.isOwnSavedHostRevision(latest.revision)) seen = latest.revision;
      if (latest.revision !== seen && await store.refreshFromHost()) {
        seen = latest.revision;
        const kept = store.externalChangeConflict();
        if (kept) toast(`바깥 변경을 반영했습니다. 같은 곳(${kept.join(', ')})은 저장 안 된 내 편집을 남겼습니다.`, 'info');
      }
      if (!TEAM_COLLAB_ENABLED) return;
      text.textContent = `${latest.team.name} · ${latest.member.label}${latest.member.role === 'viewer' ? ' · 보기 전용 — 변경할 수 없습니다' : ''}${seen >= 0 && latest.revision !== seen && store.hasUnsavedChanges() ? ' · 저장 후 팀 변경 반영' : ''}`;
    } catch {
      if (receivedStatus) return;
      // 팀 협업이 꺼져 있으면 연결이 끊겨도 역할을 지우지 않는다 — 편집은 계속되고, 저장은 자동 저장 재시도가 맡는다.
      latest = null;
      if (TEAM_COLLAB_ENABLED) {
        setTeamRole(null);
        syncTeamReadOnlyUi();
        text.textContent = '팀 연결 끊김 · 저장 상태를 확인하세요';
      } else {
        renderHostConnectionIndicator().hidden = false;
      }
    }
    finally {
      running = false;
      // 기다리는 동안 또 바뀜 알림이 왔으면 한 번 더 본다.
      if (again) { again = false; void poll(); }
    }
  };
  let again = false;
  void poll();
  const timer = window.setInterval(() => { void poll(); }, 3000);
  // 호스트가 저장 리비전을 밀어 주면 3초를 기다리지 않고 바로 본다 — 코딩 에이전트의 저장이 1초 안에 보인다.
  const unsubscribe = window.oprn?.project?.onChanged?.((revision) => {
    if (revision === seen || store.isOwnSavedHostRevision(revision)) return;
    if (running) again = true; else void poll();
  });
  // 저장이 날아가는 동안 온 바깥 변경은 refreshFromHost 가 미룬다. 저장이 끝나면 다시 본다.
  const unsubscribeSave = store.subscribeAutoSave((state) => { if (state.kind === 'saved' && latest && latest.revision !== seen) void poll(); });
  window.addEventListener('pagehide', () => { clearInterval(timer); unsubscribe?.(); unsubscribeSave(); }, { once: true });
}
