import { NextResponse, type NextRequest } from "next/server";

/**
 * Vercel now routes internal rewrites using the rewritten destination path,
 * which flattens every request to /api/app and breaks Flask routing.
 *
 * This edge middleware rewrites requests to the Flask serverless function
 * while preserving the original path:
 *   /            -> /api/app/
 *   /about-me/   -> /api/app/about-me/
 *   /admin       -> /api/app/admin
 *
 * /static and /api are excluded: static files are served by the filesystem
 * route and /api/app is the function itself.
 */
export const config = {
  matcher: ["/((?!api|static).*)"],
};

export function middleware(req: NextRequest) {
  const url = req.nextUrl.clone();
  url.pathname = `/api/app${req.nextUrl.pathname}`;
  return NextResponse.rewrite(url);
}
