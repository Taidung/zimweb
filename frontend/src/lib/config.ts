// ==============================================================================
// ZIM WEB — CENTRALIZED CLIENT CONFIGURATION
// ==============================================================================

export const ENV = {
  isProduction: process.env.NODE_ENV === "production",
  isDevelopment: process.env.NODE_ENV === "development",
  apiUrl: process.env.NEXT_PUBLIC_API_URL || (typeof window !== "undefined" ? window.location.origin : "http://localhost:8000"),
  supabaseUrl: process.env.NEXT_PUBLIC_SUPABASE_URL || "https://nyljdgkmmfuthfioyscx.supabase.co",
  supabaseAnonKey: process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY || "",
};

export function getApiBaseUrl(): string {
  // If NEXT_PUBLIC_API_URL is explicitly configured, use it
  if (process.env.NEXT_PUBLIC_API_URL) {
    return process.env.NEXT_PUBLIC_API_URL.replace(/\/$/, "");
  }
  // When running in the browser, fallback to current origin for proxying or localhost in dev
  if (typeof window !== "undefined") {
    // If running on localhost:3000 in development, default to backend at localhost:8000
    if (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") {
      return "http://localhost:8000";
    }
    return window.location.origin;
  }
  return "http://localhost:8000";
}
