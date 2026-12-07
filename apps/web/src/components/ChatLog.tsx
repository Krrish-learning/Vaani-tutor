"use client";

import type { ChatMessage } from "@/lib/types";
import { FeedbackCard } from "@/components/FeedbackCard";

type Props = {
  messages: ChatMessage[];
  onHearBetter: (text: string) => void;
};

export function ChatLog({ messages, onHearBetter }: Props) {
  if (messages.length === 0) {
    return (
      <div className="flex flex-1 items-center justify-center rounded-card border border-dashed border-line/80 bg-surface/50 px-6 py-16 text-center">
        <p className="max-w-sm text-sm text-muted">
          Say your first answer and Vaani will start learning your style.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-5" aria-live="polite" aria-relevant="additions">
      {messages.map((message) => (
        <div
          key={message.id}
          className={message.role === "user" ? "ml-4 sm:ml-10" : "mr-4 sm:mr-10"}
        >
          <div
            className={[
              "rounded-card px-4 py-3 text-sm leading-relaxed",
              message.role === "user"
                ? "bg-brand text-white"
                : "border border-line bg-surface text-ink shadow-sm",
            ].join(" ")}
          >
            <p
              className={[
                "mb-1 text-[12px] font-medium tracking-wide",
                message.role === "user" ? "text-white/75" : "text-muted",
              ].join(" ")}
            >
              {message.role === "user" ? "You" : "Vaani"}
            </p>
            <p>{message.text}</p>
          </div>
          {message.role === "user" && message.feedback && (
            <FeedbackCard feedback={message.feedback} onHearBetter={onHearBetter} />
          )}
        </div>
      ))}
    </div>
  );
}
