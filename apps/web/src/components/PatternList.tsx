"use client";

import { ArrowDownRight, ArrowRight, ArrowUpRight } from "lucide-react";

type Pattern = {
  tag: string;
  count: number;
  recent_count_7d: number;
  trend: string;
};

export function PatternList({
  patterns,
  onPractice,
}: {
  patterns: Pattern[];
  onPractice: (tag: string) => void;
}) {
  if (patterns.length === 0) {
    return (
      <p className="text-sm text-muted">
        No recurring habits yet. Practice a few answers and they will show up here.
      </p>
    );
  }

  return (
    <ul className="space-y-3">
      {patterns.map((pattern) => {
        const Icon =
          pattern.trend === "improving"
            ? ArrowDownRight
            : pattern.trend === "rising"
              ? ArrowUpRight
              : ArrowRight;
        return (
          <li
            key={pattern.tag}
            className="flex flex-wrap items-center justify-between gap-3 rounded-card border border-line bg-surface p-4"
          >
            <div>
              <p className="font-medium text-ink">
                {pattern.tag.replaceAll("_", " ")}
              </p>
              <p className="text-xs text-muted">
                {pattern.count} total · {pattern.recent_count_7d} in last 7 days ·{" "}
                {pattern.trend}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <Icon className="h-4 w-4 text-muted" aria-hidden />
              <button
                type="button"
                className="min-h-[44px] rounded-full bg-brand px-4 text-sm text-white"
                onClick={() => onPractice(pattern.tag)}
              >
                Practice this pattern
              </button>
            </div>
          </li>
        );
      })}
    </ul>
  );
}
