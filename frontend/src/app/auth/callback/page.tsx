"use client";

import React, { Suspense, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { getSupabase } from "@/lib/supabase";
import { Loader2 } from "lucide-react";

function AuthCallbackInner() {
  const router = useRouter();
  const searchParams = useSearchParams();

  useEffect(() => {
    let active = true;
    const code = searchParams.get("code");
    const err = searchParams.get("error_description") || searchParams.get("error");

    (async () => {
      if (err) {
        router.replace(`/auth/login?error_description=${encodeURIComponent(err)}`);
        return;
      }
      try {
        const sb = getSupabase();
        const syncVerifiedProfile = async (sessionUser: any) => {
          if (!sessionUser?.id || !sessionUser?.email) return;
          try {
            await fetch("/api/v1/auth/register-sync", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                user_id: sessionUser.id,
                email: sessionUser.email,
                full_name:
                  sessionUser.user_metadata?.full_name ||
                  sessionUser.email.split("@")[0] ||
                  "Học viên mới",
                requested_role: "student",
              }),
            });
          } catch {}
        };
        if (code) {
          const { data: exData, error } = await sb.auth.exchangeCodeForSession(code);
          if (!active) return;
          if (error) {
            router.replace(`/auth/login?error_description=${encodeURIComponent(error.message)}`);
            return;
          }
          await syncVerifiedProfile(exData?.session?.user);
          if (!active) return;
          router.replace("/portal/student");
          return;
        }
        const { data } = await sb.auth.getSession();
        if (!active) return;
        if (data?.session) {
          await syncVerifiedProfile(data.session.user);
          if (!active) return;
          router.replace("/portal/student");
        } else {
          router.replace("/auth/login?verified=1");
        }
      } catch {
        if (active) router.replace("/auth/login?verified=1");
      }
    })();

    return () => {
      active = false;
    };
  }, [router, searchParams]);

  return (
    <div className="min-h-screen bg-canvas text-ink flex items-center justify-center px-4">
      <div className="flex items-center gap-3 text-sm font-medium text-ink-secondary">
        <Loader2 className="w-5 h-5 animate-spin text-brand" />
        <span>Đang hoàn tất xác nhận email...</span>
      </div>
    </div>
  );
}

export default function AuthCallbackPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-canvas flex items-center justify-center">
          <Loader2 className="w-6 h-6 animate-spin text-brand" />
        </div>
      }
    >
      <AuthCallbackInner />
    </Suspense>
  );
}
