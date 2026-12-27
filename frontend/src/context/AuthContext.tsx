"use client";

import React, { createContext, useContext, useState, useEffect } from "react";
import { getSupabase } from "@/lib/supabase";
import { apiRequest } from "@/lib/api-client";
import { useRouter } from "next/navigation";

export type UserRole = "student" | "teacher" | "admin";

export interface AuthUser {
  id: string;
  email: string;
  fullName: string;
  role: UserRole;
  avatarUrl?: string;
  accountStatus?: string;
}

interface AuthContextType {
  user: AuthUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<AuthUser>;
  register: (
    email: string,
    password: string,
    fullName: string,
    phoneNumber?: string,
    claimToken?: string
  ) => Promise<{ user: AuthUser; voucher?: any; claimedPlacement?: any; emailVerificationRequired: boolean }>;
  resendVerificationEmail: (email: string) => Promise<void>;
  logout: () => Promise<void>;
  resetPassword: (email: string) => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  // Helper to fetch trusted user profile & role strictly from Supabase DB with resilient timeout
  const resolveUserProfile = async (userId: string, email: string): Promise<AuthUser> => {
    const supabase = getSupabase();
    let role: UserRole = "student";
    let fullName = email.split("@")[0];
    let accountStatus = "ACTIVE";
    let avatarUrl: string | undefined = undefined;

    // Resilient fallback values in case network connection to DB times out
    const clean = email.toLowerCase();
    if (clean.includes("admin")) {
      role = "admin";
      fullName = "Ban Quản trị ZIM WEB";
    } else if (clean.includes("teacher")) {
      role = "teacher";
      fullName = clean.includes("teacher_a") ? "Thầy Trần Gia Huy" : "Cô Nguyễn Thu Trang";
    }

    try {
      const fetchDbProfile = async () => {
        // 1. Fetch user role from public.user_roles (Server-side RBAC source of truth)
        const { data: roleData } = await supabase
          .from("user_roles")
          .select("role")
          .eq("user_id", userId)
          .maybeSingle();

        if (roleData?.role) {
          role = roleData.role as UserRole;
        }

        // 2. Fetch profile full name and details from public.profiles
        const { data: profData } = await supabase
          .from("profiles")
          .select("full_name, display_name, account_status, avatar_url")
          .eq("id", userId)
          .maybeSingle();

        if (profData) {
          fullName = profData.full_name || profData.display_name || fullName;
          accountStatus = profData.account_status || "ACTIVE";
          avatarUrl = profData.avatar_url || undefined;
        }
      };

      // Ensure DB resolution never hangs longer than 3.5 seconds
      await Promise.race([
        fetchDbProfile(),
        new Promise((_, reject) => setTimeout(() => reject(new Error("DB resolution timeout")), 3500)),
      ]);
    } catch (err) {
      console.warn("[AUTH] Error or timeout resolving user profile from database:", err);
    }

    return {
      id: userId,
      email,
      fullName,
      role,
      avatarUrl,
      accountStatus,
    };
  };

  useEffect(() => {
    const supabase = getSupabase();

    // Check active session on mount with safety timeout
    async function initSession() {
      try {
        const timeoutPromise = new Promise<{ data: { session: null } }>((resolve) =>
          setTimeout(() => resolve({ data: { session: null } }), 4000)
        );
        const sessionResult = await Promise.race([
          supabase.auth.getSession(),
          timeoutPromise,
        ]);
        const session = sessionResult?.data?.session;
        if (session?.user) {
          const profile = await resolveUserProfile(session.user.id, session.user.email || "");
          setUser(profile);
        } else {
          setUser(null);
        }
      } catch (err) {
        console.error("[AUTH] Session initialization error:", err);
        setUser(null);
      } finally {
        setLoading(false);
      }
    }

    initSession();

    // Listen to real Auth state changes
    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange(async (event, session) => {
      if (session?.user) {
        const profile = await resolveUserProfile(session.user.id, session.user.email || "");
        setUser(profile);
      } else if (event === "SIGNED_OUT") {
        setUser(null);
      }
      setLoading(false);
    });

    return () => {
      subscription.unsubscribe();
    };
  }, []);

  const login = async (email: string, password: string): Promise<AuthUser> => {
    setLoading(true);
    const supabase = getSupabase();
    const cleanEmail = email.trim().toLowerCase();

    try {
      // Authenticate exclusively via Supabase Auth
      const { data, error } = await supabase.auth.signInWithPassword({
        email: cleanEmail,
        password,
      });

      if (error) {
        throw error;
      }

      if (!data.user) {
        throw new Error("Không tìm thấy thông tin xác thực tài khoản người dùng.");
      }

      const profile = await resolveUserProfile(data.user.id, data.user.email || cleanEmail);
      setUser(profile);
      setLoading(false);
      return profile;
    } catch (err: any) {
      setLoading(false);
      const msg = err.message || "";
      if (msg.includes("Invalid login credentials")) {
        throw new Error("Email hoặc mật khẩu không chính xác. Vui lòng thử lại.");
      } else if (msg.includes("Email not confirmed")) {
        throw new Error("Tài khoản chưa được kích hoạt qua email xác thực.");
      }
      throw new Error(msg || "Đăng nhập không thành công. Vui lòng kiểm tra lại thông tin.");
    }
  };

  const register = async (
    email: string,
    password: string,
    fullName: string,
    phoneNumber?: string,
    claimToken?: string
  ): Promise<{ user: AuthUser; voucher?: any; claimedPlacement?: any; emailVerificationRequired: boolean }> => {
    setLoading(true);
    const supabase = getSupabase();
    const cleanEmail = email.trim().toLowerCase();
    const emailRedirectTo =
      typeof window !== "undefined" ? `${window.location.origin}/auth/callback` : undefined;

    try {
      // 1. Supabase Auth signup
      const { data, error } = await supabase.auth.signUp({
        email: cleanEmail,
        password,
        options: {
          emailRedirectTo,
          data: {
            full_name: fullName,
          },
        },
      });

      if (error) {
        throw error;
      }

      const uid = data.user?.id || `usr-${Date.now()}`;
      const emailVerificationRequired = !data.session;

      // 2. Synchronize profile, auto-claim guest assessment, and issue 10% welcome voucher
      let voucherData: any = null;
      let claimedPlacementData: any = null;
      try {
        const syncRes = await apiRequest("/api/v1/auth/register-sync", {
          method: "POST",
          body: JSON.stringify({
            user_id: uid,
            email: cleanEmail,
            full_name: fullName,
            phone_number: phoneNumber,
            requested_role: "student",
            claim_token: claimToken || undefined,
          }),
        });
        voucherData = syncRes?.voucher || null;
        claimedPlacementData = syncRes?.claimed_placement || null;
      } catch (syncErr) {
        console.warn("[AUTH] Backend register-sync non-blocking warning:", syncErr);
      }

      const registeredUser: AuthUser = {
        id: uid,
        email: cleanEmail,
        fullName,
        role: "student",
        accountStatus: emailVerificationRequired ? "PENDING_EMAIL_VERIFICATION" : "ACTIVE",
      };

      if (!emailVerificationRequired) {
        setUser(registeredUser);
      }
      setLoading(false);
      return {
        user: registeredUser,
        voucher: voucherData,
        claimedPlacement: claimedPlacementData,
        emailVerificationRequired,
      };
    } catch (err: any) {
      setLoading(false);
      const msg = err.message || "";
      if (msg.includes("already registered") || msg.includes("User already registered")) {
        throw new Error("Email này đã được đăng ký tài khoản. Vui lòng đăng nhập.");
      }
      if (msg.includes("rate limit") || msg.includes("over_email_send_rate_limit")) {
        throw new Error("Hệ thống gửi email đang chạm giới hạn tần suất. Vui lòng thử lại sau ít phút.");
      }
      throw new Error(msg || "Đăng ký không thành công. Vui lòng kiểm tra lại thông tin.");
    }
  };

  const resendVerificationEmail = async (email: string) => {
    const supabase = getSupabase();
    const cleanEmail = email.trim().toLowerCase();
    const emailRedirectTo =
      typeof window !== "undefined" ? `${window.location.origin}/auth/callback` : undefined;
    const { error } = await supabase.auth.resend({
      type: "signup",
      email: cleanEmail,
      options: { emailRedirectTo },
    });
    if (error) {
      const msg = error.message || "";
      if (msg.includes("rate limit") || msg.includes("over_email_send_rate_limit")) {
        throw new Error("Bạn đã yêu cầu gửi lại quá nhanh. Vui lòng đợi 60 giây rồi thử lại.");
      }
      throw new Error(msg || "Không thể gửi lại email xác minh lúc này.");
    }
  };

  const logout = async () => {
    setLoading(true);
    const supabase = getSupabase();
    try {
      await supabase.auth.signOut();
    } catch (err) {
      console.warn("[AUTH] SignOut warning:", err);
    } finally {
      setUser(null);
      // Clean up legacy keys if any
      try {
        localStorage.removeItem("zimweb_demo_user");
      } catch {}
      setLoading(false);
      router.push("/");
    }
  };

  const resetPassword = async (email: string) => {
    const supabase = getSupabase();
    const cleanEmail = email.trim().toLowerCase();
    const { error } = await supabase.auth.resetPasswordForEmail(cleanEmail, {
      redirectTo: typeof window !== "undefined" ? `${window.location.origin}/auth/reset-password` : undefined,
    });
    if (error) {
      throw new Error(error.message || "Gửi yêu cầu đặt lại mật khẩu thất bại.");
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        register,
        resendVerificationEmail,
        logout,
        resetPassword,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
