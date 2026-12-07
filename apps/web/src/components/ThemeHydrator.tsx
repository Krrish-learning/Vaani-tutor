"use client";

import { useEffect } from "react";
import { useThemeStore } from "@/store/themeStore";

export function ThemeHydrator() {
  const hydrateDom = useThemeStore((s) => s.hydrateDom);

  useEffect(() => {
    hydrateDom();
  }, [hydrateDom]);

  return null;
}
