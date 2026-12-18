import { NextRequest, NextResponse } from "next/server";
import {
  checkFrontendRateLimit,
  getBackendConfig,
  getClientIp,
  parseErrorMessage,
  verifyAccessCode,
} from "@/lib/backend";

export const maxDuration = 60;
export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  const config = getBackendConfig();
  if (!config) {
    return NextResponse.json(
      {
        error:
          "Frontend server environment variables are not configured. Set RENDER_API_URL and CHAT_API_SECRET in Vercel.",
      },
      { status: 503 }
    );
  }

  const accessCode = request.headers.get("x-access-code");
  if (!verifyAccessCode(accessCode)) {
    return NextResponse.json(
      { error: "Invalid or missing access code." },
      { status: 401 }
    );
  }

  const rate = checkFrontendRateLimit(getClientIp(request));
  if (!rate.allowed) {
    return NextResponse.json(
      {
        error: `Rate limit reached. Please wait ${rate.retryAfterSeconds ?? 60}s before sending another query.`,
      },
      {
        status: 429,
        headers: rate.retryAfterSeconds ? { "Retry-After": String(rate.retryAfterSeconds) } : undefined,
      }
    );
  }

  let body: { message?: unknown };
  try {
    body = (await request.json()) as { message?: unknown };
  } catch {
    return NextResponse.json({ error: "Invalid JSON request body." }, { status: 400 });
  }

  const message = typeof body.message === "string" ? body.message.trim() : "";
  if (!message) {
    return NextResponse.json({ error: "Please enter a message." }, { status: 422 });
  }
  if (message.length > 1000) {
    return NextResponse.json({ error: "Please keep your message under 1000 characters." }, { status: 422 });
  }

  try {
    const upstream = await fetch(`${config.renderApiUrl}/api/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": config.apiSecret,
      },
      body: JSON.stringify({ message }),
      cache: "no-store",
      signal: AbortSignal.timeout(55000),
    });

    if (!upstream.ok) {
      const errMsg = await parseErrorMessage(
        upstream,
        `Backend rejected the request (HTTP ${upstream.status}).`
      );
      return NextResponse.json({ error: errMsg }, { status: upstream.status });
    }

    const data = await upstream.json();
    return NextResponse.json(data, { status: 200 });
  } catch (error) {
    const isTimeout = error instanceof Error && error.name === "TimeoutError";
    return NextResponse.json(
      {
        error: isTimeout
          ? "The backend took too long to respond (Render free tier may be waking up). Please retry in a few seconds."
          : "Could not connect to the FinanceBot backend. Check that Render is running and RENDER_API_URL is correct.",
      },
      { status: isTimeout ? 504 : 502 }
    );
  }
}
