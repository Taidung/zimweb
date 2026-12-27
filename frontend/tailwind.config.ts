import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/context/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-sans)", "system-ui", "-apple-system", "sans-serif"],
        serif: ["var(--font-sans)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "monospace"],
      },
      colors: {
        canvas: "var(--bg-canvas)",
        surface: {
          DEFAULT: "var(--bg-surface)",
          subtle: "var(--bg-surface-subtle)",
          elevated: "var(--bg-surface-elevated)",
        },
        ink: {
          DEFAULT: "var(--text-primary)",
          secondary: "var(--text-secondary)",
          muted: "var(--text-muted)",
        },
        edge: {
          DEFAULT: "var(--border-subtle)",
          strong: "var(--border-strong)",
        },
        brand: {
          DEFAULT: "var(--accent-brand)",
          hover: "var(--accent-brand-hover)",
          solid: "var(--accent-brand-solid)",
          "solid-hover": "var(--accent-brand-solid-hover)",
          fg: "var(--accent-brand-fg)",
          soft: "var(--accent-soft)",
          50: "#FFF1F4",
          100: "#FFE0E7",
          500: "#FF2E6D",
          600: "#DA1E39",
          700: "#B91730",
        },
        blue: {
          50: "#FFF1F4",
          100: "#FFE0E7",
          200: "#FEC2D0",
          300: "#FDA4B8",
          400: "#FF5C8D",
          500: "#FF2E6D",
          600: "#DA1E39",
          700: "#B91730",
          800: "#9E1428",
          900: "#7F1020",
          950: "#4A0712",
        },
        teal: {
          DEFAULT: "var(--accent-teal)",
          soft: "var(--accent-teal-soft)",
        },
        warm: {
          DEFAULT: "var(--accent-warm)",
          soft: "var(--accent-warm-soft)",
        },
        danger: {
          DEFAULT: "var(--accent-danger)",
          soft: "var(--accent-danger-soft)",
        },
        footer: {
          DEFAULT: "var(--footer-bg)",
          edge: "var(--footer-border)",
        },
      },
    },
  },
  plugins: [],
};
export default config;
