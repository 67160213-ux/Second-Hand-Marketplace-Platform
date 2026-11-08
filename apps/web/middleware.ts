import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Protect /admin routes
  if (pathname.startsWith("/admin")) {
    // Check for auth cookie if present
    const authCookie = request.cookies.get("token")?.value;
    const userRoleCookie = request.cookies.get("user_role")?.value;

    // If cookies are set and user is not admin/moderator, redirect
    if (userRoleCookie && !["ADMIN", "MODERATOR"].includes(userRoleCookie.toUpperCase())) {
      const url = request.nextUrl.clone();
      url.pathname = "/login";
      url.searchParams.set("error", "unauthorized");
      return NextResponse.redirect(url);
    }
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/admin/:path*"],
};

