"use client";

import Link from "next/link";
import { Orb } from "@/components/Orb";
import { useAuthStore } from "@/store/authStore";

export default function HomePage() {
  const user = useAuthStore((s) => s.user);

  return (
    <main className="relative mx-auto flex min-h-[calc(100vh-64px)] max-w-3xl flex-col items-center justify-center px-6 py-16 text-center">
      <div className="mb-10 flex flex-col items-center gap-6">
        <Orb state="idle" size="hero" label="Vaani mic" />
        <div className="space-y-3">
          <h1 className="font-display text-[48px] leading-none tracking-tight text-ink sm:text-[56px]">
            Vaani
          </h1>
          <p className="mx-auto max-w-[28ch] text-md text-muted sm:text-lg">
            Speak your thoughts. Get sharper every day.
          </p>
        </div>
      </div>

      <div className="flex flex-col items-center gap-3">
        <Link
          href={user ? "/practice" : "/register"}
          className="inline-flex min-h-[48px] items-center rounded-full bg-brand px-8 text-sm font-semibold text-white shadow-sm transition hover:opacity-95"
        >
          Start speaking
        </Link>
        <p className="max-w-sm text-xs text-muted">
          Only text is saved — never audio. You can delete your data anytime.
        </p>
      </div>
    </main>
  );
}
