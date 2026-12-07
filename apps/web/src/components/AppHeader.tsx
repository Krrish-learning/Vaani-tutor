"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Moon, Sun } from "lucide-react";
import { useAuthStore } from "@/store/authStore";
import { useThemeStore } from "@/store/themeStore";

export function AppHeader() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, clear } = useAuthStore();
  const { dark, toggle } = useThemeStore();
  const isLanding = pathname === "/";

  const linkClass = (href: string) =>
    [
      "inline-flex min-h-[44px] items-center px-3 text-sm transition",
      pathname === href ? "font-semibold text-brand" : "text-muted hover:text-ink",
    ].join(" ");

  return (
    <header
      className={[
        "sticky top-0 z-40 border-b border-line/70 backdrop-blur-md",
        isLanding ? "bg-bg/70" : "bg-surface/80",
      ].join(" ")}
    >
      <div className="mx-auto flex max-w-3xl items-center justify-between gap-3 px-4 py-3">
        <Link href="/" className="font-display text-lg font-extrabold tracking-tight text-ink">
          Vaani
        </Link>
        <nav className="flex items-center gap-0.5" aria-label="Primary">
          <Link className={linkClass("/practice")} href="/practice">
            Practice
          </Link>
          <Link className={linkClass("/progress")} href="/progress">
            Progress
          </Link>
          {user ? (
            <button
              type="button"
              className="inline-flex min-h-[44px] items-center px-3 text-sm text-muted hover:text-ink"
              onClick={() => {
                clear();
                router.push("/login");
              }}
            >
              Log out
            </button>
          ) : (
            <Link className={linkClass("/login")} href="/login">
              Log in
            </Link>
          )}
          <button
            type="button"
            aria-label={dark ? "Switch to light mode" : "Switch to dark mode"}
            className="ml-1 inline-flex min-h-[44px] min-w-[44px] items-center justify-center rounded-full border border-line bg-surface text-ink"
            onClick={toggle}
          >
            {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          </button>
        </nav>
      </div>
    </header>
  );
}
