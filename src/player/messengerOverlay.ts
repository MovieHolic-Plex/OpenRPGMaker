/**
 * Universal Smartphone Messenger UI Overlay (`createMessengerOverlay`).
 *
 * - Floating corner notification badge `[📱 N]` with unread pulse animation (click or `M` key).
 * - Handheld retro-modern phone frame with 3 tabs:
 *     1. 채팅 (Threads + sequential typing bubbles + interactive reply buttons with condition badges)
 *     2. 약속 (Date Promises + double-booking conflict warning banner)
 *     3. 프로필 (Characters, affection tier heart bar, gift hints, social stat bars)
 */
import "@/styles/runtime/messengerOverlay.css";
import {
  DEFAULT_ROMANCE_SOCIAL_STATS,
  ROMANCE_PHASE_LABELS,
  applyMessengerReply,
  detectDoubleBooking,
  evaluateMissedPromises,
  formatChoiceConditionBadge,
  getSocialStatProgress,
  getThreadUnreadCount,
  getUnreadMessengerCount,
  markThreadRead,
  pushMessengerMessage,
  resolveAffectionTier,
  type DatePromise,
  type MessengerMessage,
  type MessengerThread,
  type MessengerThreadSeed,
  type RomanceCharacterProfile,
  type RomanceSimSession,
  type RomanceTimePhase,
  type SocialStatDef,
} from "@/project/romanceSim";

export type MessengerTabId = "chat" | "promises" | "profile";

export interface MessengerOverlayState {
  readonly open: boolean;
  readonly activeTab: MessengerTabId;
  readonly activeThreadId: string | null;
  readonly unreadCount: number;
  readonly conflictCount: number;
  readonly threads: readonly MessengerThread[];
  readonly promises: readonly DatePromise[];
  readonly profiles: readonly RomanceCharacterProfile[];
}

export interface MessengerOverlayOptions {
  readonly host: HTMLElement;
  readonly session: RomanceSimSession;
  readonly statDefs?: readonly SocialStatDef[];
  readonly initialThreads?: readonly MessengerThread[];
  readonly initialPromises?: readonly DatePromise[];
  readonly initialProfiles?: readonly RomanceCharacterProfile[];
  /** Keyboard shortcut code to toggle phone. Defaults to `"KeyM"`. Pass `null` to disable. */
  readonly toggleKey?: string | null;
  /** Sequential typing delay (ms) between follow-up NPC bubbles. Defaults to 420ms. */
  readonly typingDelayMs?: number;
  readonly canToggle?: () => boolean;
  readonly onAffectionChange?: (npcId: string, delta: number) => void;
  readonly onPromiseScheduled?: (promise: DatePromise) => void;
  readonly onStateChange?: (state: MessengerOverlayState) => void;
}

export interface MessengerOverlayController {
  readonly badge: HTMLButtonElement;
  readonly root: HTMLDivElement;
  open(tab?: MessengerTabId, threadId?: string): void;
  close(): void;
  toggle(): void;
  isOpen(): boolean;
  setThreads(threads: readonly MessengerThread[]): void;
  pushMessage(threadId: string, message: MessengerMessage, threadSeed?: MessengerThreadSeed): void;
  setPromises(promises: readonly DatePromise[]): void;
  addPromise(promise: Omit<DatePromise, "status"> & { status?: DatePromise["status"] }): void;
  advanceTime(day: number, phase: RomanceTimePhase): readonly DatePromise[];
  setProfiles(profiles: readonly RomanceCharacterProfile[]): void;
  refresh(): void;
  getState(): MessengerOverlayState;
  destroy(): void;
}

const PROMISE_STATUS_LABEL: Readonly<Record<DatePromise["status"], string>> = {
  pending: "예정",
  kept: "완료",
  missed: "놓침",
  conflict: "충돌!",
};

function isEditableElement(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || target.isContentEditable;
}

function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className?: string,
  text?: string,
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function renderAvatar(name: string, avatarUrl?: string): HTMLDivElement {
  const box = el("div", "oprn-msg-avatar");
  if (avatarUrl) {
    const img = el("img");
    img.src = avatarUrl;
    img.alt = name;
    box.append(img);
  } else {
    box.textContent = name.trim().slice(0, 1) || "?";
  }
  return box;
}

function renderHearts(hearts: number, maxHearts: number): string {
  const filled = "♥".repeat(Math.max(0, Math.min(maxHearts, hearts)));
  const empty = "♡".repeat(Math.max(0, maxHearts - Math.max(0, Math.min(maxHearts, hearts))));
  return `${filled}${empty}`;
}

export function createMessengerOverlay(options: MessengerOverlayOptions): MessengerOverlayController {
  const statDefs = options.statDefs ?? DEFAULT_ROMANCE_SOCIAL_STATS;
  const toggleKey = options.toggleKey === undefined ? "KeyM" : options.toggleKey;
  const typingDelayMs = Math.max(0, options.typingDelayMs ?? 420);

  let isOpen = false;
  let activeTab: MessengerTabId = "chat";
  let activeThreadId: string | null = null;
  let threads: readonly MessengerThread[] = [...(options.initialThreads ?? [])];
  let promises: readonly DatePromise[] = detectDoubleBooking(options.initialPromises ?? []).updatedPromises;
  let profiles: readonly RomanceCharacterProfile[] = [...(options.initialProfiles ?? [])];
  const pendingTimers = new Set<ReturnType<typeof setTimeout>>();

  // Floating corner notification badge `[📱 N]`
  const badge = el("button", "oprn-msg-badge");
  badge.type = "button";
  badge.dataset.testid = "messenger-toggle-badge";
  badge.setAttribute("aria-label", "스마트폰 메신저 열기");
  const badgeIcon = el("span", undefined, "📱");
  const badgeCount = el("span", "oprn-msg-badge-count", "0");
  const badgeHint = el("span", "oprn-msg-badge-hint", "M");
  badge.append(badgeIcon, badgeCount, badgeHint);

  // Backdrop & phone frame
  const backdrop = el("div", "oprn-msg-backdrop");
  backdrop.hidden = true;
  backdrop.dataset.testid = "messenger-overlay";

  const phone = el("div", "oprn-msg-phone");
  phone.dataset.testid = "messenger-phone";
  phone.setAttribute("role", "dialog");
  phone.setAttribute("aria-label", "스마트폰 메신저");

  const statusBar = el("div", "oprn-msg-statusbar");
  const statusLeft = el("div", "oprn-msg-statusbar-left");
  const signal = el("span", "oprn-msg-signal", "▂▄▆█");
  const statusTitle = el("span", undefined, "OPRN Talk");
  statusLeft.append(signal, statusTitle);
  const closeBtn = el("button", "oprn-msg-close", "닫기 ✕");
  closeBtn.type = "button";
  closeBtn.dataset.testid = "messenger-close-btn";
  statusBar.append(statusLeft, closeBtn);

  const tabsBar = el("div", "oprn-msg-tabs");
  tabsBar.setAttribute("role", "tablist");

  const tabChat = el("button", "oprn-msg-tab");
  tabChat.type = "button";
  tabChat.dataset.testid = "messenger-tab-chat";
  tabChat.setAttribute("role", "tab");

  const tabPromises = el("button", "oprn-msg-tab");
  tabPromises.type = "button";
  tabPromises.dataset.testid = "messenger-tab-promises";
  tabPromises.setAttribute("role", "tab");

  const tabProfile = el("button", "oprn-msg-tab");
  tabProfile.type = "button";
  tabProfile.dataset.testid = "messenger-tab-profile";
  tabProfile.setAttribute("role", "tab");

  tabsBar.append(tabChat, tabPromises, tabProfile);

  const body = el("div", "oprn-msg-body");
  phone.append(statusBar, tabsBar, body);
  backdrop.append(phone);
  options.host.append(badge, backdrop);

  function snapshotState(): MessengerOverlayState {
    const conflictReport = detectDoubleBooking(promises);
    return {
      open: isOpen,
      activeTab,
      activeThreadId,
      unreadCount: getUnreadMessengerCount(threads),
      conflictCount: conflictReport.conflicts.length,
      threads,
      promises,
      profiles,
    };
  }

  function emitState(): void {
    options.onStateChange?.(snapshotState());
  }

  function clearPendingTimers(): void {
    for (const timer of pendingTimers) clearTimeout(timer);
    pendingTimers.clear();
  }

  function setThreadTyping(threadId: string, typing: boolean): void {
    threads = threads.map((t) => (t.id === threadId ? { ...t, typing } : t));
  }

  function handleReplyClick(threadId: string, messageId: string, optionId: string): void {
    const result = applyMessengerReply(threads, threadId, messageId, optionId, options.session, {
      statDefs,
      appendFollowUpImmediately: typingDelayMs === 0,
    });
    if (!result.ok) return;

    threads = result.threads;
    for (const [npcId, delta] of Object.entries(result.appliedAffection)) {
      if (delta !== 0) options.onAffectionChange?.(npcId, delta);
    }

    if (result.scheduledPromise) {
      promises = detectDoubleBooking([...promises, result.scheduledPromise]).updatedPromises;
      options.onPromiseScheduled?.(result.scheduledPromise);
    }

    if (typingDelayMs > 0 && result.followUpMessages.length > 0) {
      setThreadTyping(threadId, true);
      render();
      emitState();

      result.followUpMessages.forEach((msg, index) => {
        const isLast = index === result.followUpMessages.length - 1;
        const timer = setTimeout(() => {
          pendingTimers.delete(timer);
          threads = pushMessengerMessage(threads, threadId, {
            ...msg,
            read: isOpen && activeTab === "chat" && activeThreadId === threadId,
          });
          if (isLast) setThreadTyping(threadId, false);
          render();
          emitState();
        }, typingDelayMs * (index + 1));
        pendingTimers.add(timer);
      });
      return;
    }

    render();
    emitState();
  }

  function renderChatTab(): void {
    if (activeThreadId) {
      const thread = threads.find((t) => t.id === activeThreadId);
      if (!thread) {
        activeThreadId = null;
      } else {
        const header = el("div", "oprn-msg-chat-header");
        const backBtn = el("button", "oprn-msg-back", "← 목록");
        backBtn.type = "button";
        backBtn.addEventListener("click", () => {
          activeThreadId = null;
          render();
          emitState();
        });
        const avatar = renderAvatar(thread.npcName, thread.avatarUrl);
        const titleWrap = el("div", "oprn-msg-thread-meta");
        titleWrap.append(el("div", "oprn-msg-thread-name", thread.npcName));
        if (thread.subtitle) titleWrap.append(el("div", "oprn-msg-thread-preview", thread.subtitle));
        header.append(backBtn, avatar, titleWrap);

        const scroll = el("div", "oprn-msg-scroll");
        scroll.dataset.testid = "messenger-chat-log";
        for (const msg of thread.messages) {
          const row = el("div", "oprn-msg-bubble-row");
          row.dataset.sender = msg.sender;
          row.append(el("div", "oprn-msg-bubble", msg.text));
          if (msg.timestamp) row.append(el("div", "oprn-msg-bubble-time", msg.timestamp));
          scroll.append(row);
        }
        if (thread.typing) {
          const typing = el("div", "oprn-msg-typing");
          typing.dataset.testid = "messenger-typing";
          typing.append(el("span"), el("span"), el("span"));
          scroll.append(typing);
        }

        body.append(header, scroll);

        // Find latest unanswered message with reply options
        const promptMsg = [...thread.messages]
          .reverse()
          .find((m) => m.replies && m.replies.length > 0 && !m.repliedOptionId);

        if (promptMsg && promptMsg.replies) {
          const repliesBox = el("div", "oprn-msg-replies");
          repliesBox.dataset.testid = "messenger-reply-options";
          for (const opt of promptMsg.replies) {
            const btn = el("button", "oprn-msg-reply-btn");
            btn.type = "button";
            btn.dataset.replyId = opt.id;
            const textSpan = el("span", undefined, opt.text);
            btn.append(textSpan);
            let allowed = true;
            if (opt.condition) {
              const condBadge = formatChoiceConditionBadge(opt.condition, options.session, statDefs);
              allowed = condBadge.met;
              const badgeEl = el("span", "oprn-msg-cond-badge", condBadge.label);
              badgeEl.dataset.met = String(condBadge.met);
              btn.append(badgeEl);
            }
            btn.disabled = !allowed;
            btn.addEventListener("click", () => handleReplyClick(thread.id, promptMsg.id, opt.id));
            repliesBox.append(btn);
          }
          body.append(repliesBox);
        }

        // Scroll chat log to latest bubble
        queueMicrotask(() => {
          scroll.scrollTop = scroll.scrollHeight;
        });
        return;
      }
    }

    const scroll = el("div", "oprn-msg-scroll");
    scroll.dataset.testid = "messenger-thread-list";
    if (threads.length === 0) {
      scroll.append(el("div", "oprn-msg-empty", "도착한 메시지가 없습니다."));
    } else {
      for (const thread of threads) {
        const unread = getThreadUnreadCount(thread);
        const last = thread.messages[thread.messages.length - 1];
        const btn = el("button", "oprn-msg-thread-item");
        btn.type = "button";
        btn.dataset.threadId = thread.id;
        const avatar = renderAvatar(thread.npcName, thread.avatarUrl);
        const meta = el("div", "oprn-msg-thread-meta");
        const top = el("div", "oprn-msg-thread-top");
        top.append(el("span", "oprn-msg-thread-name", thread.npcName));
        if (last?.timestamp) top.append(el("span", "oprn-msg-thread-time", last.timestamp));
        const preview = el("div", "oprn-msg-thread-preview", thread.typing ? "입력 중..." : (last?.text ?? ""));
        meta.append(top, preview);
        btn.append(avatar, meta);
        if (unread > 0) {
          btn.append(el("span", "oprn-msg-tab-dot", String(unread)));
        }
        btn.addEventListener("click", () => {
          activeThreadId = thread.id;
          threads = markThreadRead(threads, thread.id);
          render();
          emitState();
        });
        scroll.append(btn);
      }
    }
    body.append(scroll);
  }

  function renderPromisesTab(): void {
    const scroll = el("div", "oprn-msg-scroll");
    scroll.dataset.testid = "messenger-promises-list";
    const report = detectDoubleBooking(promises);

    if (report.hasConflict) {
      const banner = el(
        "div",
        "oprn-msg-conflict-banner",
        `⚠️ 일정 충돌 ${report.conflicts.length}건! 같은 시간대에 약속이 겹쳐 한 곳을 놓칠 수 있습니다.`,
      );
      banner.dataset.testid = "messenger-conflict-warning";
      scroll.append(banner);
    }

    if (report.updatedPromises.length === 0) {
      scroll.append(el("div", "oprn-msg-empty", "잡혀 있는 데이트 약속이 없습니다."));
    } else {
      const phaseOrder: Record<RomanceTimePhase, number> = { morning: 0, day: 1, evening: 2, night: 3 };
      const sorted = [...report.updatedPromises].sort((a, b) =>
        a.day !== b.day ? a.day - b.day : phaseOrder[a.phase] - phaseOrder[b.phase],
      );
      for (const promise of sorted) {
        const card = el("div", "oprn-msg-promise-card");
        card.dataset.status = promise.status;
        const head = el("div", "oprn-msg-promise-head");
        head.append(
          el("span", "oprn-msg-promise-slot", `Day ${promise.day} · ${ROMANCE_PHASE_LABELS[promise.phase]}`),
        );
        const pill = el("span", "oprn-msg-status-pill", PROMISE_STATUS_LABEL[promise.status]);
        pill.dataset.status = promise.status;
        head.append(pill);

        const who = promise.npcName ?? promise.npcId;
        const detail = el("div", undefined, `${who} — ${promise.label}`);
        card.append(head, detail);
        scroll.append(card);
      }
    }
    body.append(scroll);
  }

  function renderProfileTab(): void {
    const scroll = el("div", "oprn-msg-scroll");
    scroll.dataset.testid = "messenger-profile-panel";

    scroll.append(el("div", "oprn-msg-section-title", "♥ 인물 호감도 & 취향"));
    if (profiles.length === 0) {
      scroll.append(el("div", "oprn-msg-empty", "등록된 인물 프로필이 없습니다."));
    } else {
      for (const prof of profiles) {
        const rawAff =
          options.session.friendships?.[prof.npcId] ??
          (prof.affectionVarId ? options.session.variables?.[prof.affectionVarId] : undefined) ??
          0;
        const maxAff = prof.maxAffection ?? 100;
        const tier = resolveAffectionTier(rawAff, maxAff);

        const card = el("div", "oprn-msg-profile-card");
        const top = el("div", "oprn-msg-profile-top");
        top.append(renderAvatar(prof.name, prof.avatarUrl));
        const info = el("div", "oprn-msg-thread-meta");
        info.append(el("div", "oprn-msg-thread-name", prof.name));
        if (prof.role) info.append(el("div", "oprn-msg-thread-preview", prof.role));
        top.append(info);

        const heartsRow = el("div", "oprn-msg-hearts");
        heartsRow.append(
          el("span", "oprn-msg-hearts-icons", renderHearts(tier.hearts, tier.maxHearts)),
          el("span", "oprn-msg-hearts-label", `${tier.label} (${Math.round(rawAff)}/${maxAff})`),
        );
        card.append(top, heartsRow);

        if (prof.giftHints && prof.giftHints.length > 0) {
          card.append(el("div", "oprn-msg-gift-hints", `🎁 선물 힌트: ${prof.giftHints.join(", ")}`));
        }
        scroll.append(card);
      }
    }

    scroll.append(el("div", "oprn-msg-section-title", "★ 나의 매력 · 능력치"));
    for (const def of statDefs) {
      const prog = getSocialStatProgress(options.session, def.id, statDefs);
      const row = el("div", "oprn-msg-stat-row");
      const head = el("div", "oprn-msg-stat-head");
      head.append(
        el("span", undefined, `${prog.icon} ${prog.label} Lv.${prog.level}`),
        el("span", "oprn-msg-thread-time", prog.nextThreshold !== null ? `${prog.points}/${prog.nextThreshold}` : "MAX"),
      );
      const bar = el("div", "oprn-msg-stat-bar");
      const fill = el("div", "oprn-msg-stat-fill");
      fill.style.width = `${Math.round(prog.progressRatio * 100)}%`;
      bar.append(fill);
      row.append(head, bar);
      scroll.append(row);
    }

    body.append(scroll);
  }

  function render(): void {
    const unread = getUnreadMessengerCount(threads);
    const conflicts = detectDoubleBooking(promises).conflicts.length;

    badgeCount.textContent = String(unread);
    badge.dataset.unread = String(unread > 0);
    badge.title = unread > 0 ? `읽지 않은 메시지 ${unread}건 (M)` : "스마트폰 메신저 (M)";

    backdrop.hidden = !isOpen;
    if (!isOpen) return;

    // Update tab labels & indicators
    tabChat.textContent = "채팅";
    if (unread > 0) tabChat.append(el("span", "oprn-msg-tab-dot", String(unread)));
    tabChat.setAttribute("aria-selected", String(activeTab === "chat"));

    tabPromises.textContent = "약속";
    if (conflicts > 0) {
      const dot = el("span", "oprn-msg-tab-dot", "!");
      dot.dataset.warn = "true";
      tabPromises.append(dot);
    }
    tabPromises.setAttribute("aria-selected", String(activeTab === "promises"));

    tabProfile.textContent = "프로필";
    tabProfile.setAttribute("aria-selected", String(activeTab === "profile"));

    body.replaceChildren();
    if (activeTab === "chat") renderChatTab();
    else if (activeTab === "promises") renderPromisesTab();
    else renderProfileTab();
  }

  function open(tab?: MessengerTabId, threadId?: string): void {
    if (tab) activeTab = tab;
    if (threadId !== undefined) {
      activeThreadId = threadId;
      threads = markThreadRead(threads, threadId);
    }
    isOpen = true;
    render();
    emitState();
  }

  function close(): void {
    if (!isOpen) return;
    isOpen = false;
    render();
    emitState();
  }

  function toggle(): void {
    if (isOpen) close();
    else open();
  }

  const onBadgeClick = (): void => toggle();
  const onCloseClick = (): void => close();
  const onBackdropClick = (ev: MouseEvent): void => {
    if (ev.target === backdrop) close();
  };
  const onTabChat = (): void => {
    activeTab = "chat";
    render();
    emitState();
  };
  const onTabPromises = (): void => {
    activeTab = "promises";
    render();
    emitState();
  };
  const onTabProfile = (): void => {
    activeTab = "profile";
    render();
    emitState();
  };
  const onKeyDown = (ev: KeyboardEvent): void => {
    if (ev.key === "Escape" && isOpen) {
      ev.preventDefault();
      ev.stopPropagation();
      close();
      return;
    }
    if (!toggleKey || ev.ctrlKey || ev.metaKey || ev.altKey) return;
    if (ev.code !== toggleKey && ev.key.toLowerCase() !== "m") return;
    if (isEditableElement(ev.target)) return;
    if (options.canToggle && !options.canToggle()) return;
    ev.preventDefault();
    toggle();
  };

  badge.addEventListener("click", onBadgeClick);
  closeBtn.addEventListener("click", onCloseClick);
  backdrop.addEventListener("click", onBackdropClick);
  tabChat.addEventListener("click", onTabChat);
  tabPromises.addEventListener("click", onTabPromises);
  tabProfile.addEventListener("click", onTabProfile);
  window.addEventListener("keydown", onKeyDown);

  render();

  return {
    badge,
    root: backdrop,
    open,
    close,
    toggle,
    isOpen: () => isOpen,
    setThreads(next) {
      threads = [...next];
      if (isOpen && activeTab === "chat" && activeThreadId) {
        threads = markThreadRead(threads, activeThreadId);
      }
      render();
      emitState();
    },
    pushMessage(threadId, message, threadSeed) {
      const readNow = isOpen && activeTab === "chat" && activeThreadId === threadId;
      threads = pushMessengerMessage(threads, threadId, readNow ? { ...message, read: true } : message, threadSeed);
      render();
      emitState();
    },
    setPromises(next) {
      promises = detectDoubleBooking(next).updatedPromises;
      render();
      emitState();
    },
    addPromise(promise) {
      const withStatus: DatePromise = { ...promise, status: promise.status ?? "pending" };
      promises = detectDoubleBooking([...promises, withStatus]).updatedPromises;
      render();
      emitState();
    },
    advanceTime(day, phase) {
      const res = evaluateMissedPromises(promises, day, phase);
      promises = res.promises;
      render();
      emitState();
      return res.newlyMissed;
    },
    setProfiles(next) {
      profiles = [...next];
      render();
      emitState();
    },
    refresh() {
      render();
    },
    getState: snapshotState,
    destroy() {
      clearPendingTimers();
      badge.removeEventListener("click", onBadgeClick);
      closeBtn.removeEventListener("click", onCloseClick);
      backdrop.removeEventListener("click", onBackdropClick);
      tabChat.removeEventListener("click", onTabChat);
      tabPromises.removeEventListener("click", onTabPromises);
      tabProfile.removeEventListener("click", onTabProfile);
      window.removeEventListener("keydown", onKeyDown);
      badge.remove();
      backdrop.remove();
    },
  };
}
