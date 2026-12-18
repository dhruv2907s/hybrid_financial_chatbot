"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  durationSeconds?: number;
}

const EXAMPLE_QUERIES = [
  "What is NVDA's price?",
  "Predict tomorrow's direction for AAPL",
  "Risk: TSLA, $50k account, entry $170, stop $160, target $195",
  "Portfolio: NVDA:15000, MSFT:10000, GLD:5000",
];

export default function FinanceChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "assistant",
      content:
        "**FinanceBot — Quantitative Risk Engine**\n\nAsk for a live stock quote, a PyTorch TFT forecast, trade risk sizing, or portfolio analysis.",
    },
  ]);
  const [input, setInput] = useState("");
  const [accessCode, setAccessCode] = useState("");
  const [accessCodeRequired, setAccessCodeRequired] = useState(false);
  const [backendOk, setBackendOk] = useState<boolean | null>(null);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const sendingRef = useRef(false);

  useEffect(() => {
    fetch("/api/health", { cache: "no-store" })
      .then(async (res) => {
        const data = (await res.json()) as { ok?: boolean; accessCodeRequired?: boolean };
        setBackendOk(Boolean(res.ok && data.ok));
        if (typeof data.accessCodeRequired === "boolean") {
          setAccessCodeRequired(data.accessCodeRequired);
        }
      })
      .catch(() => setBackendOk(false));
  }, []);

  async function sendMessage(text: string) {
    const trimmed = text.trim();
    if (!trimmed || sendingRef.current || isSending) {
      return;
    }

    sendingRef.current = true;
    setIsSending(true);
    setError(null);

    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      role: "user",
      content: trimmed,
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");

    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (accessCode.trim()) {
      headers["x-access-code"] = accessCode.trim();
    }

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers,
        body: JSON.stringify({ message: trimmed }),
        cache: "no-store",
      });
      const data = (await res.json()) as {
        reply?: string;
        duration_seconds?: number;
        error?: string;
      };
      if (!res.ok || !data.reply) {
        throw new Error(data.error || `Request failed (HTTP ${res.status}).`);
      }
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          content: data.reply || "",
          durationSeconds: data.duration_seconds,
        },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to reach FinanceBot.");
    } finally {
      sendingRef.current = false;
      setIsSending(false);
    }
  }

  function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    void sendMessage(input);
  }

  return (
    <main className="terminal-shell">
      <header className="header-bar">
        <div>
          <h1 className="brand-title">
            Finance<span>Bot</span>
          </h1>
          <p className="brand-sub">
            Groq LLM · PyTorch TFT Forecast · Quantitative Risk Engine
          </p>
        </div>
        <span className={`status-pill ${backendOk ? "ok" : ""}`}>
          {backendOk === null
            ? "CHECKING BACKEND…"
            : backendOk
            ? "● API ONLINE"
            : "○ API OFFLINE / WAKING"}
        </span>
      </header>

      <div className="examples-bar">
        {EXAMPLE_QUERIES.map((q) => (
          <button
            key={q}
            type="button"
            className="example-btn"
            disabled={isSending}
            onClick={() => void sendMessage(q)}
          >
            {q}
          </button>
        ))}
      </div>

      <section className="chat-window" aria-label="Chat messages">
        {messages.map((msg) => (
          <div key={msg.id} className={msg.role === "user" ? "msg-user" : "msg-bot"}>
            {msg.role === "user" ? (
              <div>{msg.content}</div>
            ) : (
              <div className="markdown-body">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
              </div>
            )}
            {typeof msg.durationSeconds === "number" && (
              <div className="msg-meta">Completed in {msg.durationSeconds}s</div>
            )}
          </div>
        ))}
        {isSending && <div className="msg-meta">Running FinanceBot…</div>}
      </section>

      {error && (
        <div className="error-box" role="alert">
          {error}
        </div>
      )}

      <form className="composer-form" onSubmit={handleSubmit}>
        {accessCodeRequired && (
          <input
            type="password"
            className="text-input"
            placeholder="Access code"
            value={accessCode}
            onChange={(e) => setAccessCode(e.target.value)}
            disabled={isSending}
            required
          />
        )}
        <div className="composer-row">
          <input
            type="text"
            className="text-input"
            placeholder="Ask about a stock price, TFT forecast, trade risk, or portfolio…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isSending}
            maxLength={1000}
            required
          />
          <button type="submit" className="send-btn" disabled={isSending}>
            {isSending ? "Running…" : "Send"}
          </button>
        </div>
      </form>
    </main>
  );
}
