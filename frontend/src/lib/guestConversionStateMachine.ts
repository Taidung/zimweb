// ==============================================================================
// ZIM WEB — SMART GUEST CONVERSION STATE MACHINE (ZIM-19)
// Pure deterministic state management with active visible time tracking,
// Placement Test preemption, AI consultation gate, 7-day cooldown,
// and multi-tab singleton coordination (zero sensitive data in storage).
// ==============================================================================

export type GuestConversionState =
  | "GUEST_HOME_IDLE"
  | "GUEST_HOME_DWELLING"
  | "PLACEMENT_STARTED"
  | "PLACEMENT_SUBMITTED"
  | "AI_CONSULTATION_PENDING"
  | "AI_CONSULTATION_COMPLETED"
  | "PROMOTION_ELIGIBLE"
  | "PROMOTION_DISPLAYED"
  | "PROMOTION_DISMISSED"
  | "REGISTERED";

export type PromotionBranch = "HOME" | "PLACEMENT" | null;

export const HOME_DWELL_THRESHOLD_MS = 60_000;
export const DISMISS_COOLDOWN_MS = 7 * 24 * 60 * 60 * 1000;
export const GUEST_CONVERSION_STORAGE_KEY = "zim_guest_conversion_state_v1";
export const TAB_INSTANCE_STORAGE_KEY = "zim_tab_instance_id_v1";

export interface ActiveTabLock {
  tabId: string;
  branch: Exclude<PromotionBranch, null>;
  lockedAt: number;
}

export interface PersistedGuestConversionData {
  version: 1;
  state: GuestConversionState;
  dwellMs: number;
  placementLocked: boolean;
  activeBranch: PromotionBranch;
  dismissedUntil: number | null;
  registered: boolean;
  activeTabLock: ActiveTabLock | null;
  lastTickTabId?: string | null;
  updatedAt: number;
}

export function createInitialConversionData(now: number = Date.now()): PersistedGuestConversionData {
  return {
    version: 1,
    state: "GUEST_HOME_IDLE",
    dwellMs: 0,
    placementLocked: false,
    activeBranch: null,
    dismissedUntil: null,
    registered: false,
    activeTabLock: null,
    lastTickTabId: null,
    updatedAt: now,
  };
}

export function parsePersistedConversionData(raw: string | null, now: number = Date.now()): PersistedGuestConversionData {
  if (!raw) return createInitialConversionData(now);
  try {
    const parsed = JSON.parse(raw);
    if (!parsed || parsed.version !== 1) return createInitialConversionData(now);

    const dismissedUntil = typeof parsed.dismissedUntil === "number" ? parsed.dismissedUntil : null;
    const isCooldownExpired = dismissedUntil !== null && now >= dismissedUntil;

    let state: GuestConversionState = parsed.state || "GUEST_HOME_IDLE";
    let dwellMs = typeof parsed.dwellMs === "number" && parsed.dwellMs >= 0 ? parsed.dwellMs : 0;
    if (state === "PROMOTION_DISMISSED" && isCooldownExpired) {
      state = parsed.placementLocked ? "PLACEMENT_STARTED" : "GUEST_HOME_IDLE";
      dwellMs = 0;
    }

    return {
      version: 1,
      state,
      dwellMs,
      placementLocked: Boolean(parsed.placementLocked),
      activeBranch: parsed.activeBranch === "HOME" || parsed.activeBranch === "PLACEMENT" ? parsed.activeBranch : null,
      dismissedUntil: isCooldownExpired ? null : dismissedUntil,
      registered: Boolean(parsed.registered),
      activeTabLock:
        parsed.activeTabLock && typeof parsed.activeTabLock.tabId === "string"
          ? parsed.activeTabLock
          : null,
      lastTickTabId: typeof parsed.lastTickTabId === "string" ? parsed.lastTickTabId : null,
      updatedAt: typeof parsed.updatedAt === "number" ? parsed.updatedAt : now,
    };
  } catch {
    return createInitialConversionData(now);
  }
}

export function isDismissedInCooldown(data: PersistedGuestConversionData, now: number): boolean {
  return data.dismissedUntil !== null && now < data.dismissedUntil;
}

export function isLockedByAnotherTab(data: PersistedGuestConversionData, currentTabId: string): boolean {
  if (!data.activeTabLock) return false;
  return data.activeTabLock.tabId !== currentTabId;
}

export interface DwellEvaluationInput {
  data: PersistedGuestConversionData;
  currentTabId: string;
  isHomeRoute: boolean;
  isTabVisible: boolean;
  isAuthenticated: boolean;
  deltaMs: number;
  now: number;
}

/**
 * Advances active visible dwell time ONLY when user is an unauthenticated guest,
 * on homepage ("/"), tab is actively visible, Placement has not started,
 * and not dismissed/registered.
 */
export function advanceHomeDwell(input: DwellEvaluationInput): PersistedGuestConversionData {
  const { data, currentTabId, isHomeRoute, isTabVisible, isAuthenticated, deltaMs, now } = input;

  // Priority Rule 1: Registered or Authenticated -> NEVER show guest popup
  if (isAuthenticated || data.registered || data.state === "REGISTERED") {
    return {
      ...data,
      state: "REGISTERED",
      registered: isAuthenticated ? data.registered : data.registered,
      activeBranch: null,
      activeTabLock: null,
      updatedAt: now,
    };
  }

  // Priority Rule 2: Placement Started / Submitted / AI Pending / Completed -> Homepage 60s timer disabled
  if (data.placementLocked) {
    return data;
  }

  // Cooldown or already displayed/dismissed
  if (isDismissedInCooldown(data, now)) {
    return {
      ...data,
      state: "PROMOTION_DISMISSED",
      activeBranch: null,
      updatedAt: now,
    };
  }

  if (data.state === "PROMOTION_DISPLAYED") {
    // Prevent another tab from concurrently displaying popup
    return data;
  }

  // Do NOT accumulate time when not on homepage or tab is hidden/backgrounded
  if (!isHomeRoute || !isTabVisible) {
    return data;
  }

  // Prevent double-counting elapsed wall-clock time across multiple concurrently open homepage tabs
  let clampedDelta = deltaMs > 0 ? deltaMs : 0;
  if (
    data.dwellMs > 0 &&
    data.lastTickTabId &&
    data.lastTickTabId !== currentTabId &&
    now - data.updatedAt < clampedDelta
  ) {
    clampedDelta = Math.max(0, now - data.updatedAt);
  }

  const nextDwellMs = data.dwellMs + clampedDelta;

  if (nextDwellMs >= HOME_DWELL_THRESHOLD_MS) {
    // Check if another tab already holds active lock
    if (isLockedByAnotherTab(data, currentTabId)) {
      return {
        ...data,
        dwellMs: HOME_DWELL_THRESHOLD_MS,
        state: "PROMOTION_ELIGIBLE",
        lastTickTabId: currentTabId,
        updatedAt: now,
      };
    }

    return {
      ...data,
      dwellMs: HOME_DWELL_THRESHOLD_MS,
      state: "PROMOTION_DISPLAYED",
      activeBranch: "HOME",
      activeTabLock: {
        tabId: currentTabId,
        branch: "HOME",
        lockedAt: now,
      },
      lastTickTabId: currentTabId,
      updatedAt: now,
    };
  }

  return {
    ...data,
    dwellMs: nextDwellMs,
    state: nextDwellMs > 0 ? "GUEST_HOME_DWELLING" : "GUEST_HOME_IDLE",
    lastTickTabId: currentTabId,
    updatedAt: now,
  };
}

export function transitionPlacementStarted(
  data: PersistedGuestConversionData,
  now: number
): PersistedGuestConversionData {
  if (data.registered || data.state === "REGISTERED") return data;

  return {
    ...data,
    state: "PLACEMENT_STARTED",
    placementLocked: true,
    activeBranch: null,
    activeTabLock: null,
    updatedAt: now,
  };
}

export function transitionPlacementSubmitted(
  data: PersistedGuestConversionData,
  now: number
): PersistedGuestConversionData {
  if (data.registered || data.state === "REGISTERED") return data;

  return {
    ...data,
    state: "AI_CONSULTATION_PENDING",
    placementLocked: true,
    activeBranch: null,
    activeTabLock: null,
    updatedAt: now,
  };
}

export function transitionAIConsultationPending(
  data: PersistedGuestConversionData,
  now: number
): PersistedGuestConversionData {
  if (data.registered || data.state === "REGISTERED") return data;

  return {
    ...data,
    state: "AI_CONSULTATION_PENDING",
    placementLocked: true,
    activeBranch: null,
    activeTabLock: null,
    updatedAt: now,
  };
}

export interface AIConsultationCompletedInput {
  data: PersistedGuestConversionData;
  currentTabId: string;
  isAuthenticated: boolean;
  placementValid: boolean;
  resultSaved: boolean;
  aiConsultationValid: boolean;
  resultsUiRendered: boolean;
  now: number;
}

/**
 * Branch B Gate: ONLY unlocks post-placement promotion after ALL 4 criteria are true:
 * 1) Placement Test valid & finished
 * 2) Results saved / created successfully
 * 3) AI consultation finished without error (no fake/fallback trigger on AI failure)
 * 4) Results & consultation UI is actually rendered on screen
 */
export function transitionAIConsultationCompleted(
  input: AIConsultationCompletedInput
): PersistedGuestConversionData {
  const {
    data,
    currentTabId,
    isAuthenticated,
    placementValid,
    resultSaved,
    aiConsultationValid,
    resultsUiRendered,
    now,
  } = input;

  if (isAuthenticated || data.registered || data.state === "REGISTERED") {
    return {
      ...data,
      state: "REGISTERED",
      activeBranch: null,
      activeTabLock: null,
      updatedAt: now,
    };
  }

  if (!placementValid || !resultSaved || !aiConsultationValid || !resultsUiRendered) {
    // Stay strictly non-promotional when AI failed or pending or results unrendered
    return {
      ...data,
      state: "AI_CONSULTATION_PENDING",
      placementLocked: true,
      activeBranch: null,
      updatedAt: now,
    };
  }

  if (isDismissedInCooldown(data, now)) {
    return {
      ...data,
      state: "PROMOTION_DISMISSED",
      placementLocked: true,
      activeBranch: null,
      updatedAt: now,
    };
  }

  if (isLockedByAnotherTab(data, currentTabId)) {
    return {
      ...data,
      state: "AI_CONSULTATION_COMPLETED",
      placementLocked: true,
      updatedAt: now,
    };
  }

  return {
    ...data,
    state: "PROMOTION_DISPLAYED",
    placementLocked: true,
    activeBranch: "PLACEMENT",
    activeTabLock: {
      tabId: currentTabId,
      branch: "PLACEMENT",
      lockedAt: now,
    },
    updatedAt: now,
  };
}

export function transitionPromotionDismissed(
  data: PersistedGuestConversionData,
  now: number
): PersistedGuestConversionData {
  if (data.registered || data.state === "REGISTERED") return data;

  return {
    ...data,
    state: "PROMOTION_DISMISSED",
    activeBranch: null,
    activeTabLock: null,
    dismissedUntil: now + DISMISS_COOLDOWN_MS,
    updatedAt: now,
  };
}

export function transitionRegistered(
  data: PersistedGuestConversionData,
  now: number
): PersistedGuestConversionData {
  return {
    ...data,
    state: "REGISTERED",
    registered: true,
    activeBranch: null,
    activeTabLock: null,
    updatedAt: now,
  };
}
