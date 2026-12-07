"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

type ThemeState = {
  dark: boolean;
  toggle: () => void;
  hydrateDom: () => void;
};

export const useThemeStore = create<ThemeState>()(
  persist(
    (set, get) => ({
      dark: false,
      toggle: () => {
        const next = !get().dark;
        set({ dark: next });
        document.documentElement.classList.toggle("dark", next);
      },
      hydrateDom: () => {
        document.documentElement.classList.toggle("dark", get().dark);
      },
    }),
    { name: "vaani-theme" },
  ),
);
