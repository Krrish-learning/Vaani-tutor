"use client";

import { Loader2, Mic, Volume2 } from "lucide-react";
import type { PracticeState } from "@/lib/types";

type Props = {
  state: PracticeState;
  onToggle?: () => void;
  disabled?: boolean;
  size?: "sm" | "lg" | "hero";
  label?: string;
};

const LABELS: Record<PracticeState, string> = {
  idle: "Tap to speak",
  listening: "Listening… tap to stop",
  thinking: "Vaani is thinking…",
  speaking: "Vaani is speaking…",
  error: "Try again",
};

const SIZE: Record<NonNullable<Props["size"]>, string> = {
  sm: "h-14 w-14",
  lg: "h-20 w-20",
  hero: "h-36 w-36 sm:h-44 sm:w-44",
};

export function Orb({ state, onToggle, disabled, size = "lg", label }: Props) {
  const pulse = state === "listening";
  const speaking = state === "speaking";
  const thinking = state === "thinking";
  const interactive = Boolean(onToggle) && !disabled && !thinking;

  return (
    <button
      type="button"
      aria-label={label ?? LABELS[state]}
      disabled={!interactive}
      onClick={onToggle}
      onKeyDown={(e) => {
        if (!interactive) return;
        if (e.key === " " || e.key === "Enter") {
          e.preventDefault();
          onToggle?.();
        }
      }}
      className={[
        SIZE[size],
        "relative inline-flex items-center justify-center rounded-full",
        "min-h-[44px] min-w-[44px] transition duration-200",
        "focus-visible:outline-none",
        interactive ? "cursor-pointer hover:scale-[1.02] active:scale-[0.98]" : "cursor-default",
        (disabled || thinking) && onToggle ? "opacity-70" : "",
        pulse ? "animate-orb-pulse" : "",
      ].join(" ")}
    >
      {/* Soft outer aura */}
      <span
        aria-hidden
        className={[
          "absolute inset-[-18%] rounded-full",
          pulse
            ? "bg-accent/25"
            : speaking
              ? "bg-brand/20"
              : "bg-brand/10",
        ].join(" ")}
      />
      {/* Ring */}
      <span
        aria-hidden
        className={[
          "absolute inset-0 rounded-full border-2",
          pulse ? "border-accent" : "border-brand/40",
        ].join(" ")}
      />
      {/* Core */}
      <span
        aria-hidden
        className={[
          "absolute inset-[14%] rounded-full shadow-inner",
          pulse ? "bg-accent" : speaking || thinking ? "bg-brand" : "bg-brand",
        ].join(" ")}
      />
      <span className="relative z-10 text-white">
        {thinking ? (
          <Loader2 className="h-6 w-6 animate-spin" aria-hidden />
        ) : speaking ? (
          <Volume2 className="h-6 w-6" aria-hidden />
        ) : (
          <Mic className="h-6 w-6" aria-hidden />
        )}
      </span>
      <span className="sr-only">{label ?? LABELS[state]}</span>
    </button>
  );
}
