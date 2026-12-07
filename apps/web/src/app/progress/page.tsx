"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { PatternList } from "@/components/PatternList";
import {
  ApiError,
  completeDrill,
  deleteMyData,
  generateDrill,
  getProgress,
} from "@/lib/api";
import type { Drill, ProgressResponse } from "@/lib/types";
import { useAuthStore } from "@/store/authStore";
import { usePracticeStore } from "@/store/practiceStore";

export default function ProgressPage() {
  const router = useRouter();
  const { token, clear } = useAuthStore();
  const setActiveDrillPrompt = usePracticeStore((s) => s.setActiveDrillPrompt);
  const [data, setData] = useState<ProgressResponse | null>(null);
  const [drill, setDrill] = useState<Drill | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!token) {
      router.replace("/login");
      return;
    }
    void (async () => {
      try {
        const progress = await getProgress(token);
        setData(progress);
      } catch (err) {
        setError(
          err instanceof ApiError
            ? err.message
            : "Could not load progress. Refresh after the API is running.",
        );
      } finally {
        setLoading(false);
      }
    })();
  }, [token, router]);

  async function onPracticePattern(tag: string) {
    if (!token) return;
    try {
      const created = await generateDrill(token, tag);
      setDrill(created);
      setActiveDrillPrompt(created.prompt_text);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Could not create a drill. Try again.",
      );
    }
  }

  async function onCompleteDrill() {
    if (!token || !drill) return;
    try {
      const done = await completeDrill(token, drill.id);
      setDrill(done);
      setActiveDrillPrompt(null);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Could not mark the drill complete.",
      );
    }
  }

  async function onDeleteData() {
    if (!token) return;
    const ok = window.confirm(
      "Delete all your Vaani data permanently? This cannot be undone.",
    );
    if (!ok) return;
    try {
      await deleteMyData(token);
      clear();
      router.push("/");
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Could not delete data. Try again later.",
      );
    }
  }

  if (!token) return null;

  return (
    <main className="mx-auto max-w-3xl space-y-8 px-4 py-8">
      <div>
        <h1 className="font-display text-xl text-ink">Progress</h1>
        <p className="mt-2 text-sm text-muted">
          Score trends, recurring habits, and short drills. Only text is stored.
        </p>
      </div>

      {loading && <p className="text-sm text-muted">Loading your progress…</p>}
      {error && <p className="text-sm text-danger">{error}</p>}

      {data && (
        <>
          <section className="rounded-card border border-line bg-surface p-4">
            <h2 className="font-display text-md text-ink">Practice streak</h2>
            <p className="mt-2 text-2xl font-semibold text-brand">
              {data.streak_days} day{data.streak_days === 1 ? "" : "s"}
            </p>
          </section>

          <section className="rounded-card border border-line bg-surface p-4">
            <h2 className="mb-4 font-display text-md text-ink">Score trends</h2>
            {data.score_trends.length === 0 ? (
              <p className="text-sm text-muted">
                No scores yet. Complete a practice session to see trends.
              </p>
            ) : (
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data.score_trends}>
                    <CartesianGrid stroke="var(--color-line)" />
                    <XAxis dataKey="date" tick={{ fill: "var(--color-muted)", fontSize: 12 }} />
                    <YAxis domain={[0, 100]} tick={{ fill: "var(--color-muted)", fontSize: 12 }} />
                    <Tooltip />
                    <Legend />
                    <Line type="monotone" dataKey="clarity" stroke="var(--color-brand)" dot={false} />
                    <Line type="monotone" dataKey="structure" stroke="var(--color-accent)" dot={false} />
                    <Line type="monotone" dataKey="brevity" stroke="var(--color-success)" dot={false} />
                    <Line type="monotone" dataKey="confidence" stroke="var(--color-danger)" dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </section>

          <section>
            <h2 className="mb-3 font-display text-md text-ink">Top patterns</h2>
            <PatternList patterns={data.top_patterns} onPractice={onPracticePattern} />
          </section>
        </>
      )}

      {drill && (
        <section className="rounded-card border border-line bg-surface p-4">
          <h2 className="font-display text-md text-ink">Your drill</h2>
          <p className="mt-2 text-sm text-ink">{drill.prompt_text}</p>
          <div className="mt-4 flex flex-wrap gap-2">
            <button
              type="button"
              className="min-h-[44px] rounded-full bg-brand px-4 text-sm text-white"
              onClick={() => router.push("/practice")}
            >
              Practice now
            </button>
            {!drill.completed_at && (
              <button
                type="button"
                className="min-h-[44px] rounded-full border border-line px-4 text-sm"
                onClick={() => void onCompleteDrill()}
              >
                Mark complete
              </button>
            )}
            {drill.completed_at && (
              <p className="text-sm text-success">Drill completed. Nice work.</p>
            )}
          </div>
        </section>
      )}

      <section className="border-t border-line pt-6">
        <h2 className="font-display text-md text-ink">Privacy</h2>
        <p className="mt-2 text-sm text-muted">
          Vaani never stores audio. Delete everything tied to your account below.
        </p>
        <button
          type="button"
          onClick={() => void onDeleteData()}
          className="mt-3 min-h-[44px] rounded-full border border-danger px-4 text-sm text-danger"
        >
          Delete my data
        </button>
      </section>
    </main>
  );
}
