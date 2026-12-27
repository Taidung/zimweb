"use client";

import React, { createContext, useContext, useEffect, useState, useRef, useCallback } from "react";
import { usePathname } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import {
  GuestConversionState,
  PromotionBranch,
  PersistedGuestConversionData,
  GUEST_CONVERSION_STORAGE_KEY,
  TAB_INSTANCE_STORAGE_KEY,
  createInitialConversionData,
  parsePersistedConversionData,
  advanceHomeDwell,
  transitionPlacementStarted,
  transitionPlacementSubmitted,
  transitionAIConsultationPending,
  transitionAIConsultationCompleted,
  transitionPromotionDismissed,
  transitionRegistered,
  isLockedByAnotherTab,
  isDismissedInCooldown,
} from "@/lib/guestConversionStateMachine";

interface PlacementResultsGatePayload {
  sessionToken: string;
  placementValid: boolean;
  resultSaved: boolean;
  aiConsultationValid: boolean;
  resultsUiRendered: boolean;
}

interface GuestConversionContextValue {
  state: GuestConversionState;
  dwellMs: number;
  activeBranch: PromotionBranch;
  isPopupVisible: boolean;
  claimSessionToken: string;
  markPlacementStarted: (sessionToken?: string) => void;
  markPlacementSubmitted: () => void;
  markAIConsultationPending: () => void;
  evaluatePlacementResultsReady: (payload: PlacementResultsGatePayload) => void;
  dismissPromotion: () => void;
  markRegistered: () => void;
}

const GuestConversionContext = createContext<GuestConversionContextValue | undefined>(undefined);

function getOrCreateTabId(): string {
  if (typeof window === "undefined") return "ssr-tab";
  try {
    let tabId = window.sessionStorage.getItem(TAB_INSTANCE_STORAGE_KEY);
    if (!tabId) {
      tabId =
        typeof crypto !== "undefined" && typeof crypto.randomUUID === "function"
          ? crypto.randomUUID()
          : `tab-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
      window.sessionStorage.setItem(TAB_INSTANCE_STORAGE_KEY, tabId);
    }
    return tabId;
  } catch {
    return `tab-${Date.now()}`;
  }
}

export function GuestConversionProvider({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { user, loading: authLoading } = useAuth();
  const isAuthenticated = Boolean(user);

  const tabIdRef = useRef<string>("init-tab");
  const lastActiveTickRef = useRef<number | null>(null);
  const [data, setData] = useState<PersistedGuestConversionData>(() => createInitialConversionData());
  const dataRef = useRef<PersistedGuestConversionData>(data);
  const [claimSessionToken, setClaimSessionToken] = useState<string>("");
  const [hydrated, setHydrated] = useState(false);

  const persistAndSet = useCallback((next: PersistedGuestConversionData) => {
    dataRef.current = next;
    setData(next);
    if (typeof window !== "undefined") {
      try {
        window.localStorage.setItem(GUEST_CONVERSION_STORAGE_KEY, JSON.stringify(next));
      } catch {}
    }
  }, []);

  // Hydrate initial state and tab identity once on client mount
  useEffect(() => {
    tabIdRef.current = getOrCreateTabId();
    const now = Date.now();
    try {
      const raw = window.localStorage.getItem(GUEST_CONVERSION_STORAGE_KEY);
      const parsed = parsePersistedConversionData(raw, now);
      dataRef.current = parsed;
      setData(parsed);

      const savedToken = window.sessionStorage.getItem("zim_guest_token");
      if (savedToken) {
        setClaimSessionToken(savedToken);
      }
    } catch {}
    setHydrated(true);
  }, []);

  // Cross-tab synchronization via storage event
  useEffect(() => {
    if (typeof window === "undefined") return;
    const handleStorage = (e: StorageEvent) => {
      if (e.key === GUEST_CONVERSION_STORAGE_KEY) {
        const synced = parsePersistedConversionData(e.newValue, Date.now());
        dataRef.current = synced;
        setData(synced);
      }
    };
    window.addEventListener("storage", handleStorage);
    return () => window.removeEventListener("storage", handleStorage);
  }, []);

  // Force REGISTERED immediately when user is authenticated
  useEffect(() => {
    if (!hydrated || authLoading) return;
    if (isAuthenticated && dataRef.current.state !== "REGISTERED") {
      lastActiveTickRef.current = null;
      const next = transitionRegistered(dataRef.current, Date.now());
      persistAndSet(next);
    }
  }, [hydrated, authLoading, isAuthenticated, persistAndSet]);

  // Active visible dwell tracking on Homepage ("/") only
  useEffect(() => {
    if (!hydrated || authLoading) return;

    const isHomeRoute = pathname === "/";
    const isPlacementOrPortalRoute =
      pathname.startsWith("/placement") || pathname.startsWith("/portal") || pathname.startsWith("/auth");

    const flushAndEvaluate = (deltaMs: number) => {
      const now = Date.now();
      const latestRaw =
        typeof window !== "undefined" ? window.localStorage.getItem(GUEST_CONVERSION_STORAGE_KEY) : null;
      const baseData = latestRaw ? parsePersistedConversionData(latestRaw, now) : dataRef.current;

      const isVisible =
        typeof document !== "undefined" ? document.visibilityState === "visible" : true;

      const next = advanceHomeDwell({
        data: baseData,
        currentTabId: tabIdRef.current,
        isHomeRoute,
        isTabVisible: isVisible,
        isAuthenticated,
        deltaMs,
        now,
      });

      if (
        next.state !== dataRef.current.state ||
        next.dwellMs !== dataRef.current.dwellMs ||
        next.activeBranch !== dataRef.current.activeBranch
      ) {
        persistAndSet(next);
      }
    };

    if (
      !isHomeRoute ||
      isAuthenticated ||
      isPlacementOrPortalRoute ||
      dataRef.current.placementLocked ||
      dataRef.current.registered ||
      dataRef.current.state === "PROMOTION_DISPLAYED" ||
      isDismissedInCooldown(dataRef.current, Date.now())
    ) {
      // Stop timer cleanly when leaving homepage, authenticated, already displayed, or in dismiss cooldown
      lastActiveTickRef.current = null;
      return;
    }

    const startOrPauseVisibility = () => {
      const visible = typeof document === "undefined" || document.visibilityState === "visible";
      const now = Date.now();
      if (visible) {
        // Re-sync with latest storage before resuming
        lastActiveTickRef.current = now;
        flushAndEvaluate(0);
      } else {
        // Tab switched/hidden: accumulate elapsed visible ms up to exact pause instant, then halt
        if (lastActiveTickRef.current !== null) {
          const delta = Math.max(0, now - lastActiveTickRef.current);
          lastActiveTickRef.current = null;
          flushAndEvaluate(delta);
        }
      }
    };

    startOrPauseVisibility();

    const intervalId = window.setInterval(() => {
      if (typeof document !== "undefined" && document.visibilityState !== "visible") {
        lastActiveTickRef.current = null;
        return;
      }
      const now = Date.now();
      const last = lastActiveTickRef.current ?? now;
      const delta = Math.max(0, now - last);
      lastActiveTickRef.current = now;
      flushAndEvaluate(delta);
    }, 1000);

    document.addEventListener("visibilitychange", startOrPauseVisibility);

    return () => {
      window.clearInterval(intervalId);
      document.removeEventListener("visibilitychange", startOrPauseVisibility);
      // Flush exact elapsed visible ms up to unmount / route navigation
      if (lastActiveTickRef.current !== null && typeof document !== "undefined" && document.visibilityState === "visible") {
        const delta = Math.max(0, Date.now() - lastActiveTickRef.current);
        lastActiveTickRef.current = null;
        flushAndEvaluate(delta);
      } else {
        lastActiveTickRef.current = null;
      }
    };
  }, [hydrated, authLoading, pathname, isAuthenticated, persistAndSet]);

  const markPlacementStarted = useCallback(
    (sessionToken?: string) => {
      lastActiveTickRef.current = null;
      if (sessionToken) {
        setClaimSessionToken(sessionToken);
      }
      const now = Date.now();
      const next = transitionPlacementStarted(dataRef.current, now);
      persistAndSet(next);
    },
    [persistAndSet]
  );

  const markPlacementSubmitted = useCallback(() => {
    lastActiveTickRef.current = null;
    const now = Date.now();
    const next = transitionPlacementSubmitted(dataRef.current, now);
    persistAndSet(next);
  }, [persistAndSet]);

  const markAIConsultationPending = useCallback(() => {
    lastActiveTickRef.current = null;
    const now = Date.now();
    const next = transitionAIConsultationPending(dataRef.current, now);
    persistAndSet(next);
  }, [persistAndSet]);

  const evaluatePlacementResultsReady = useCallback(
    (payload: PlacementResultsGatePayload) => {
      if (payload.sessionToken) {
        setClaimSessionToken(payload.sessionToken);
      }
      const now = Date.now();
      const latestRaw =
        typeof window !== "undefined" ? window.localStorage.getItem(GUEST_CONVERSION_STORAGE_KEY) : null;
      const baseData = latestRaw ? parsePersistedConversionData(latestRaw, now) : dataRef.current;

      const next = transitionAIConsultationCompleted({
        data: baseData,
        currentTabId: tabIdRef.current,
        isAuthenticated,
        placementValid: payload.placementValid,
        resultSaved: payload.resultSaved,
        aiConsultationValid: payload.aiConsultationValid,
        resultsUiRendered: payload.resultsUiRendered,
        now,
      });
      persistAndSet(next);
    },
    [isAuthenticated, persistAndSet]
  );

  const dismissPromotion = useCallback(() => {
    const now = Date.now();
    const next = transitionPromotionDismissed(dataRef.current, now);
    persistAndSet(next);
  }, [persistAndSet]);

  const markRegistered = useCallback(() => {
    lastActiveTickRef.current = null;
    const now = Date.now();
    const next = transitionRegistered(dataRef.current, now);
    persistAndSet(next);
  }, [persistAndSet]);

  const now = Date.now();
  const routeAllowsCurrentBranch =
    (data.activeBranch === "HOME" && pathname === "/" && !data.placementLocked) ||
    (data.activeBranch === "PLACEMENT" && pathname.startsWith("/placement/results"));

  const isPopupVisible =
    hydrated &&
    !authLoading &&
    !isAuthenticated &&
    !data.registered &&
    data.state === "PROMOTION_DISPLAYED" &&
    routeAllowsCurrentBranch &&
    !isDismissedInCooldown(data, now) &&
    !isLockedByAnotherTab(data, tabIdRef.current);

  return (
    <GuestConversionContext.Provider
      value={{
        state: data.state,
        dwellMs: data.dwellMs,
        activeBranch: data.activeBranch,
        isPopupVisible,
        claimSessionToken,
        markPlacementStarted,
        markPlacementSubmitted,
        markAIConsultationPending,
        evaluatePlacementResultsReady,
        dismissPromotion,
        markRegistered,
      }}
    >
      {children}
    </GuestConversionContext.Provider>
  );
}

export function useGuestConversion(): GuestConversionContextValue {
  const ctx = useContext(GuestConversionContext);
  if (!ctx) {
    throw new Error("useGuestConversion must be used within a GuestConversionProvider");
  }
  return ctx;
}
