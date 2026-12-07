import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        bg: "var(--color-bg)",
        surface: "var(--color-surface)",
        ink: "var(--color-ink)",
        muted: "var(--color-muted)",
        line: "var(--color-line)",
        brand: "var(--color-brand)",
        accent: "var(--color-accent)",
        danger: "var(--color-danger)",
        success: "var(--color-success)",
      },
      borderRadius: {
        card: "18px",
        input: "14px",
      },
      fontFamily: {
        display: ["var(--font-display)", '"Bricolage Grotesque"', "system-ui", "sans-serif"],
        body: ["var(--font-body)", "Hind", "system-ui", "sans-serif"],
      },
      fontSize: {
        xs: "14px",
        sm: "16px",
        md: "18px",
        lg: "24px",
        xl: "32px",
        "2xl": "48px",
      },
      maxWidth: {
        prose: "70ch",
      },
      spacing: {
        4.5: "18px",
      },
      keyframes: {
        "orb-pulse": {
          "0%, 100%": { transform: "scale(1)", opacity: "0.9" },
          "50%": { transform: "scale(1.06)", opacity: "1" },
        },
        "card-in": {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "orb-pulse": "orb-pulse 1.4s ease-in-out infinite",
        "card-in": "card-in 280ms ease-out",
      },
    },
  },
  plugins: [],
};

export default config;
