// ==============================================================================
// ZIM WEB — SUPABASE BROWSER CLIENT
// ==============================================================================

import { createClient, SupabaseClient } from "@supabase/supabase-js";
import { ENV } from "./config";

let supabaseInstance: SupabaseClient | null = null;

export function getSupabase(): SupabaseClient {
  if (supabaseInstance) return supabaseInstance;

  const url = ENV.supabaseUrl;
  const anonKey = ENV.supabaseAnonKey;

  if (!url || !anonKey) {
    console.warn("[SUPABASE] Missing NEXT_PUBLIC_SUPABASE_URL or NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY");
  }

  supabaseInstance = createClient(url, anonKey, {
    auth: {
      persistSession: true,
      autoRefreshToken: true,
      detectSessionInUrl: true,
    },
  });

  return supabaseInstance;
}

export async function getAuthToken(): Promise<string | null> {
  try {
    const supabase = getSupabase();
    const { data: { session } } = await supabase.auth.getSession();
    return session?.access_token || null;
  } catch (err) {
    console.error("[SUPABASE] Error reading session token:", err);
    return null;
  }
}
