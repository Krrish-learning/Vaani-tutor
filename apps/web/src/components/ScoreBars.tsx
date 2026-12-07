"use client";

import type { Scores } from "@/lib/types";

const LABELS: Array<{ key: keyof Scores; label: string }> = [
  { key: "clarity", label: "Clarity" },
  { key: "structure", label: "Structure" },
  { key: "brevity", label: "Brevity" },
  { key: "confidence", label: "Confidence" },
];

export function ScoreBars({ scores }: { scores: Scores }) {
  return (
    <div className="grid gap-3" aria-label="Communication scores">
      {LABELS.map(({ key, label }) => {
        const value = scores[key];
        return (
          <div key={key}>
            <div className="mb-1.5 flex justify-between text-xs text-muted">
              <span>{label}</span>
              <span className="tabular-nums text-ink">{value}</span>
            </div>
            <div className="h-2 overflow-hidden rounded-full bg-line/80">
              <div
                className="h-full rounded-full bg-brand transition-[width] duration-500"
                style={{ width: `${value}%` }}
                role="progressbar"
                aria-valuenow={value}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-label={`${label} ${value}`}
              />
            </div>
          </div>
        );
      })}
    </div>
  );
}
