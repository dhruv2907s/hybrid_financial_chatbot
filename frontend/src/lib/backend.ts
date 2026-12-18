import { timingSafeEqual } from "crypto";
import { NextRequest } from "next/server";

const rateLimitStore = new Map<string, number[]>();

export interface BackendConfig {
  renderApiUrl: string;
  apiSecret: string;
}

export function getBackendConfig(): BackendConfig | null {
  const renderApiUrl = (process.env.RENDER_API_URL || "").trim().replace(/\/+$/, "");
  const apiSecret = (process.env.CHAT_API_SECRET || "").trim();
  if (!renderApiUrl || !apiSecret) {
    return null;
  }
  return { renderApiUrl, apiSecret };
}

export function isAccessCodeRequired(): boolean {
  return Boolean((process.env.APP_ACCESS_CODE || "").trim());
}

export function verifyAccessCode(provided: string | null): boolean {
  const expected = (process.env.APP_ACCESS_CODE || "").trim();
  if (!expected) {
    return true;
  }
  if (!provided) {
    return false;
  }
  const expectedBuf = Buffer.from(expected, "utf8");
  const providedBuf = Buffer.from(provided.trim(), "utf8");
  if (expectedBuf.length !== providedBuf.length) {
    return false;
  }
  return timingSafeEqual(expectedBuf, providedBuf);
}

export function getClientIp(request: NextRequest): string {
  const forwarded = request.headers.get("x-forwarded-for");
  if (forwarded) {
    return forwarded.split(",")[0].trim();
  }
  return request.headers.get("x-real-ip") || "unknown";
}

export function checkFrontendRateLimit(ip: string): { allowed: boolean; retryAfterSeconds?: number } {
  const maxRequests = Number(process.env.FRONTEND_RATE_LIMIT_MAX || "20");
  const windowSeconds = Number(process.env.FRONTEND_RATE_LIMIT_WINDOW_SECONDS || "3600");
  const limit = Number.isFinite(maxRequests) && maxRequests > 0 ? maxRequests : 20;
  const windowMs = (Number.isFinite(windowSeconds) && windowSeconds > 0 ? windowSeconds : 3600) * 1000;

  const now = Date.now();
  const recent = (rateLimitStore.get(ip) || []).filter((ts) => now - ts < windowMs);
  if (recent.length >= limit) {
    const retryAfterSeconds = Math.max(1, Math.ceil((windowMs - (now - recent[0])) / 1000));
    rateLimitStore.set(ip, recent);
    return { allowed: false, retryAfterSeconds };
  }
  recent.push(now);
  rateLimitStore.set(ip, recent);
  return { allowed: true };
}

export async function parseErrorMessage(response: Response, fallback: string): Promise<string> {
  try {
    const data = (await response.json()) as { detail?: unknown; error?: unknown; message?: unknown };
    if (typeof data.detail === "string" && data.detail.trim()) {
      return data.detail;
    }
    if (typeof data.error === "string" && data.error.trim()) {
      return data.error;
    }
    if (typeof data.message === "string" && data.message.trim()) {
      return data.message;
    }
  } catch {
    // ignore JSON parse errors
  }
  return fallback;
}
