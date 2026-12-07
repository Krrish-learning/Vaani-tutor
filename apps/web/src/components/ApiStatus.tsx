"use client";

import { useEffect, useState } from "react";
import { fetchHealth, type HealthResponse } from "@/lib/api";

type StatusState =
  | { kind: "loading" }
  | { kind: "ok"; data: HealthResponse }
  | { kind: "error"; message: string };

/**
 * Client component so we can show live API status without blocking the page.
 */
export function ApiStatus() {
  const [state, setState] = useState<StatusState>({ kind: "loading" });

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const data = await fetchHealth();
        if (!cancelled) {
          setState({ kind: "ok", data });
        }
      } catch (error) {
        if (!cancelled) {
          const message =
            error instanceof Error
              ? error.message
              : "Could not reach the API. Start it on port 8000, then refresh.";
          setState({ kind: "error", message });
        }
      }
    }

    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <section
      className="rounded-[18px] border border-[#DDE1F0] bg-white p-5 shadow-sm"
      aria-live="polite"
    >
      <h2 className="mb-2 text-lg font-semibold text-ink">API health</h2>

      {state.kind === "loading" && (
        <p className="text-muted">Checking http://localhost:8000/api/health…</p>
      )}

      {state.kind === "ok" && (
        <div className="space-y-1 text-sm">
          <p className="font-medium text-[#2E8B6A]">Connected — status ok</p>
          <p className="text-muted">Service: {state.data.service}</p>
          <p className="text-muted">
            Coach model env set: {String(state.data.coach_model_configured)}
          </p>
        </div>
      )}

      {state.kind === "error" && (
        <div className="space-y-2 text-sm">
          <p className="font-medium text-[#D6455D]">API not reachable</p>
          <p className="text-muted">{state.message}</p>
          <p className="text-muted">
            Fix: run the API (`uvicorn` or Docker Compose), then refresh this page.
          </p>
        </div>
      )}
    </section>
  );
}
