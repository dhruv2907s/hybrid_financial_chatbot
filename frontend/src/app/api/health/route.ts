import { NextResponse } from "next/server";
import { getBackendConfig, isAccessCodeRequired } from "@/lib/backend";

export const maxDuration = 60;
export const dynamic = "force-dynamic";

export async function GET() {
  const config = getBackendConfig();
  const accessCodeRequired = isAccessCodeRequired();

  if (!config) {
    return NextResponse.json(
      {
        ok: false,
        accessCodeRequired,
        backendReachable: false,
        error: "Server configuration incomplete: RENDER_API_URL or CHAT_API_SECRET is not set.",
      },
      { status: 503 }
    );
  }

  try {
    const response = await fetch(`${config.renderApiUrl}/health`, {
      method: "GET",
      cache: "no-store",
      signal: AbortSignal.timeout(15000),
    });

    if (!response.ok) {
      return NextResponse.json(
        {
          ok: false,
          accessCodeRequired,
          backendReachable: false,
          error: `Backend health check returned HTTP ${response.status}.`,
        },
        { status: 502 }
      );
    }

    const data = (await response.json()) as {
      status?: string;
      provider_keys_configured?: boolean;
      api_secret_configured?: boolean;
    };

    return NextResponse.json({
      ok: data.status === "ok",
      accessCodeRequired,
      backendReachable: true,
      providerKeysConfigured: Boolean(data.provider_keys_configured),
      apiSecretConfigured: Boolean(data.api_secret_configured),
    });
  } catch {
    return NextResponse.json(
      {
        ok: false,
        accessCodeRequired,
        backendReachable: false,
        error: "FinanceBot backend is waking up or unreachable right now.",
      },
      { status: 503 }
    );
  }
}
