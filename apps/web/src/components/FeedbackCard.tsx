"use client";

import { useState } from "react";
import { ChevronDown, ChevronUp, Volume2 } from "lucide-react";
import type { CoachFeedback } from "@/lib/types";
import { ScoreBars } from "@/components/ScoreBars";

type Props = {
  feedback: CoachFeedback;
  onHearBetter: (text: string) => void;
};

export function FeedbackCard({ feedback, onHearBetter }: Props) {
  const [open, setOpen] = useState(false);

  return (
    <article className="animate-card-in mt-3 overflow-hidden rounded-card border border-line bg-surface shadow-sm">
      <div className="border-b border-line bg-accent/10 px-4 py-3">
        <p className="text-[12px] font-semibold uppercase tracking-wide text-muted">
          Fix this first
        </p>
        <p className="mt-1 text-sm font-medium text-ink">{feedback.top_fix}</p>
      </div>

      <div className="space-y-4 px-4 py-4">
        <div>
          <p className="text-[12px] font-semibold uppercase tracking-wide text-muted">
            Say it better
          </p>
          <p className="mt-1 text-sm text-ink">{feedback.better}</p>
          <button
            type="button"
            className="mt-3 inline-flex min-h-[44px] items-center gap-2 rounded-full bg-accent px-4 text-sm font-semibold text-ink"
            onClick={() => onHearBetter(feedback.better)}
          >
            <Volume2 className="h-4 w-4" aria-hidden />
            Hear it, then repeat it
          </button>
        </div>

        <ScoreBars scores={feedback.scores} />

        {feedback.fillers.length > 0 && (
          <p className="text-xs text-muted">
            Fillers noticed: {feedback.fillers.join(", ")}
          </p>
        )}

        <button
          type="button"
          className="inline-flex min-h-[44px] items-center gap-1 text-sm font-medium text-brand"
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
        >
          {open ? "Hide details" : "Show more"}
          {open ? (
            <ChevronUp className="h-4 w-4" aria-hidden />
          ) : (
            <ChevronDown className="h-4 w-4" aria-hidden />
          )}
        </button>

        {open && (
          <div className="space-y-2 border-t border-line pt-3 text-sm text-muted">
            <p>Coach reply: {feedback.reply}</p>
            {feedback.patterns.length > 0 ? (
              <p>
                Patterns:{" "}
                {feedback.patterns.map((p) => p.replaceAll("_", " ")).join(", ")}
              </p>
            ) : (
              <p>No strong habit tags this turn — keep going.</p>
            )}
          </div>
        )}
      </div>
    </article>
  );
}
