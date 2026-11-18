/**
 * Authentication and Session Management Utility for SecondSense Frontend.
 * Sets both localStorage and standard cookies to support Client Components & Edge Middleware.
 */

export interface AuthSessionData {
  accessToken: string;
  refreshToken?: string;
  userId: string;
  roles: string[];
  email?: string;
  displayName?: string;
}

export function setAuthSession(data: AuthSessionData): void {
  if (typeof window === "undefined") return;

  // 1. LocalStorage
  localStorage.setItem("token", data.accessToken);
  localStorage.setItem("user_id", data.userId);
  localStorage.setItem("user_roles", JSON.stringify(data.roles));
  if (data.email) localStorage.setItem("user_email", data.email);
  if (data.displayName) localStorage.setItem("user_display_name", data.displayName);

  // 2. Cookie synchronization for Next.js Middleware route guards
  const primaryRole = data.roles.includes("ADMIN")
    ? "ADMIN"
    : data.roles.includes("MODERATOR")
    ? "MODERATOR"
    : data.roles.includes("SELLER")
    ? "SELLER"
    : "BUYER";

  const isSecure = window.location.protocol === "https:";
  const maxAge = 60 * 60 * 24 * 7; // 7 days

  document.cookie = `token=${encodeURIComponent(
    data.accessToken
  )}; path=/; max-age=${maxAge}; SameSite=Lax${isSecure ? "; Secure" : ""}`;
  document.cookie = `user_role=${encodeURIComponent(
    primaryRole
  )}; path=/; max-age=${maxAge}; SameSite=Lax${isSecure ? "; Secure" : ""}`;

  window.dispatchEvent(new Event("handtoyou-auth-updated"));
}

export function clearAuthSession(): void {
  if (typeof window === "undefined") return;

  localStorage.removeItem("token");
  localStorage.removeItem("user_id");
  localStorage.removeItem("user_roles");
  localStorage.removeItem("user_email");
  localStorage.removeItem("user_display_name");

  document.cookie = "token=; path=/; max-age=0; SameSite=Lax";
  document.cookie = "user_role=; path=/; max-age=0; SameSite=Lax";

  window.dispatchEvent(new Event("handtoyou-auth-updated"));
}

export function getAuthToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("token");
}

export function getUserRoles(): string[] {
  if (typeof window === "undefined") return [];
  const stored = localStorage.getItem("user_roles");
  if (!stored) return [];
  try {
    return JSON.parse(stored);
  } catch {
    return [];
  }
}

