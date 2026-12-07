"use client";

import { FormEvent, useEffect, useMemo, useRef } from "react";
import { useRouter } from "next/navigation";
import { ChatLog } from "@/components/ChatLog";
import { Orb } from "@/components/Orb";
import { ScenarioPicker } from "@/components/ScenarioPicker";
import { ApiError, createSession, endSession, submitTurn } from "@/lib/api";
import { createBrowserStt } from "@/lib/stt";
import { createBrowserTts } from "@/lib/tts";
import { useAuthStore } from "@/store/authStore";
import { usePracticeStore } from "@/store/practiceStore";

const STATE_COPY = {
  idle: "Tap the mic to speak, or type below. Enter sends · Shift+Enter new line.",
  listening: "Listening… speak naturally, then tap the mic again to stop.",
  thinking: "Vaani is preparing one top fix for you.",
  speaking: "Playing Vaani’s reply.",
  error: "Something blocked this turn. Fix below, then try again.",
} as const;

export default function PracticePage() {
  const router = useRouter();
  const token = useAuthStore((s) => s.token);
  const {
    scenario,
    customContext,
    sessionId,
    messages,
    draft,
    partialTranscript,
    state,
    errorMessage,
    voiceReplies,
    activeDrillPrompt,
    setScenario,
    setCustomContext,
    setSessionId,
    addMessage,
    updateLastUserFeedback,
    setDraft,
    setPartialTranscript,
    setState,
    setError,
    setVoiceReplies,
    resetSessionLocal,
  } = usePracticeStore();

  const stt = useMemo(() => createBrowserStt(), []);
  const tts = useMemo(() => createBrowserTts(), []);
  const sttRef = useRef(stt);
  sttRef.current = stt;
  const startingMic = useRef(false);

  useEffect(() => {
    if (!token) router.replace("/login");
  }, [token, router]);

  useEffect(() => {
    return () => {
      sttRef.current.stop();
      tts.stop();
    };
  }, [tts]);

  async function ensureSession(): Promise<string> {
    if (!token) throw new ApiError("auth_required", "Log in to practice.");
    if (sessionId) return sessionId;
    const created = await createSession(
      token,
      scenario,
      scenario === "custom" ? customContext : undefined,
    );
    setSessionId(created.id);
    addMessage({
      id: crypto.randomUUID(),
      role: "coach",
      text: created.opening_prompt,
    });
    return created.id;
  }

  async function sendAnswer(text: string) {
    const trimmed = text.trim();
    if (!trimmed || !token) return;

    stt.stop();
    setError(null);
    setState("thinking");
    const userMessageId = crypto.randomUUID();
    addMessage({ id: userMessageId, role: "user", text: trimmed });
    setDraft("");
    setPartialTranscript("");

    try {
      const id = await ensureSession();
      const result = await submitTurn(token, id, trimmed);
      updateLastUserFeedback(userMessageId, result.feedback);
      addMessage({
        id: crypto.randomUUID(),
        role: "coach",
        text: result.feedback.reply,
      });
      if (voiceReplies && tts.supported) {
        setState("speaking");
        tts.speak(result.feedback.reply, () => setState("idle"));
      } else {
        setState("idle");
      }
    } catch (err) {
      const message =
        err instanceof ApiError
          ? err.message
          : "Could not reach Vaani. Check that the API is running, then send again.";
      setError(message);
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void sendAnswer(draft);
  }

  async function toggleMic() {
    if (!stt.supported) {
      setError(
        "Speech recognition is not available here. Typing still works — use the box below.",
      );
      return;
    }
    if (startingMic.current) return;

    if (state === "listening") {
      stt.stop();
      setState("idle");
      return;
    }
    if (state === "thinking" || state === "speaking") return;

    setError(null);
    setPartialTranscript("");
    startingMic.current = true;
    setState("listening");

    try {
      await stt.start({
        onPartial: (text) => setPartialTranscript(text),
        onFinal: (text) => {
          const current = usePracticeStore.getState().draft;
          const next = [current, text].filter(Boolean).join(" ").trim();
          setDraft(next);
          setPartialTranscript("");
        },
        onError: (message) => {
          setError(message);
          setState("error");
        },
        onEnd: () => {
          const current = usePracticeStore.getState().state;
          if (current === "listening") setState("idle");
        },
      });
    } finally {
      startingMic.current = false;
      // If start failed before listening began, store may already be error.
      if (
        usePracticeStore.getState().state === "listening" &&
        usePracticeStore.getState().errorMessage
      ) {
        setState("error");
      }
    }
  }

  async function onNewScenario() {
    if (!token) return;
    tts.stop();
    stt.stop();
    if (sessionId) {
      try {
        await endSession(token, sessionId);
      } catch {
        /* ignore end errors when switching */
      }
    }
    resetSessionLocal();
  }

  async function onEndPractice() {
    if (!token || !sessionId) return;
    try {
      const summary = await endSession(token, sessionId);
      addMessage({
        id: crypto.randomUUID(),
        role: "coach",
        text: summary.summary,
      });
      setSessionId(null);
      setState("idle");
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Could not end the session. You can still keep practicing.",
      );
    }
  }

  if (!token) {
    return null;
  }

  const liveHearing = partialTranscript || (state === "listening" ? "…" : "");

  return (
    <main className="mx-auto flex min-h-[calc(100vh-64px)] max-w-3xl flex-col px-4 pb-4 pt-5">
      <div className="mb-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="font-display text-xl text-ink">Practice</h1>
            <p className="text-xs text-muted">One top fix after you finish speaking</p>
          </div>
          <label className="flex min-h-[44px] items-center gap-2 rounded-full border border-line bg-surface px-3 text-sm text-muted">
            <input
              type="checkbox"
              className="accent-[var(--color-brand)]"
              checked={voiceReplies}
              onChange={(e) => setVoiceReplies(e.target.checked)}
            />
            Voice replies
          </label>
        </div>

        <ScenarioPicker
          value={scenario}
          customContext={customContext}
          onChange={(value) => {
            void onNewScenario().then(() => setScenario(value));
          }}
          onCustomContext={setCustomContext}
          disabled={state === "thinking"}
        />

        {activeDrillPrompt && (
          <p className="rounded-card border border-accent/40 bg-accent/10 px-4 py-3 text-sm text-ink">
            Drill: {activeDrillPrompt}
          </p>
        )}

        <div
          className={[
            "rounded-full px-4 py-2 text-sm",
            state === "error" || errorMessage
              ? "bg-danger/10 text-danger"
              : "bg-surface/70 text-muted",
          ].join(" ")}
          aria-live="polite"
        >
          {errorMessage || STATE_COPY[state]}
        </div>
      </div>

      <div className="min-h-0 flex-1 overflow-y-auto pb-4">
        <ChatLog
          messages={messages}
          onHearBetter={(text) => {
            if (!tts.supported) {
              setError("Text-to-speech is not available in this browser.");
              return;
            }
            setState("speaking");
            tts.speak(text, () => setState("idle"));
          }}
        />
      </div>

      <form
        onSubmit={onSubmit}
        className="sticky bottom-0 mt-auto space-y-3 rounded-t-card border border-line bg-surface/95 p-4 shadow-[0_-8px_30px_rgba(20,24,43,0.06)] backdrop-blur"
      >
        {state === "listening" && (
          <p className="text-center text-sm italic text-muted">
            Hearing: {liveHearing}
          </p>
        )}

        <div className="flex items-end gap-3">
          {stt.supported ? (
            <div className="mb-1 shrink-0">
              <Orb state={state === "error" ? "idle" : state} onToggle={() => void toggleMic()} />
            </div>
          ) : (
            <p className="mb-2 max-w-[8.5rem] text-xs text-muted">
              Mic unavailable here — typing works.
            </p>
          )}
          <textarea
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                void sendAnswer(draft);
              }
            }}
            rows={3}
            placeholder="Type your answer…"
            className="min-h-[88px] flex-1 resize-none rounded-input border border-line bg-bg/60 px-3 py-3 text-sm text-ink placeholder:text-muted/70"
            aria-label="Your answer"
          />
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            type="submit"
            disabled={state === "thinking" || !draft.trim()}
            className="min-h-[44px] flex-1 rounded-full bg-brand px-5 text-sm font-semibold text-white disabled:opacity-45 sm:flex-none"
          >
            Send answer
          </button>
          <button
            type="button"
            onClick={() => void onEndPractice()}
            className="min-h-[44px] rounded-full border border-line px-5 text-sm text-ink"
          >
            End session
          </button>
        </div>
        <p className="text-xs text-muted">
          Privacy: only text is saved — never audio. Prefer{" "}
          <span className="font-medium text-ink">localhost</span> for the mic.
        </p>
      </form>
    </main>
  );
}
