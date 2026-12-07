"use client";

import type { ScenarioId } from "@/lib/types";

const SCENARIOS: Array<{ id: ScenarioId; label: string }> = [
  { id: "interview", label: "Interview" },
  { id: "explain_project", label: "Explain my project" },
  { id: "ask_for_raise", label: "Ask for a raise" },
  { id: "free_talk", label: "Free talk" },
  { id: "custom", label: "Custom" },
];

type Props = {
  value: ScenarioId;
  customContext: string;
  onChange: (value: ScenarioId) => void;
  onCustomContext: (value: string) => void;
  disabled?: boolean;
};

export function ScenarioPicker({
  value,
  customContext,
  onChange,
  onCustomContext,
  disabled,
}: Props) {
  return (
    <div className="space-y-3">
      <div
        className="-mx-1 flex gap-2 overflow-x-auto px-1 pb-1"
        role="listbox"
        aria-label="Practice scenario"
      >
        {SCENARIOS.map((item) => {
          const active = value === item.id;
          return (
            <button
              key={item.id}
              type="button"
              role="option"
              aria-selected={active}
              disabled={disabled}
              onClick={() => onChange(item.id)}
              className={[
                "shrink-0 min-h-[40px] rounded-full border px-4 text-sm transition",
                active
                  ? "border-brand bg-brand text-white"
                  : "border-line bg-surface/80 text-ink hover:border-brand/40",
                disabled ? "opacity-60" : "",
              ].join(" ")}
            >
              {item.label}
            </button>
          );
        })}
      </div>
      {value === "custom" && (
        <input
          type="text"
          value={customContext}
          disabled={disabled}
          onChange={(e) => onCustomContext(e.target.value)}
          placeholder="I have a presentation on Friday about…"
          className="w-full min-h-[44px] rounded-input border border-line bg-surface px-3 text-sm text-ink placeholder:text-muted/70"
          aria-label="Custom situation"
        />
      )}
    </div>
  );
}
