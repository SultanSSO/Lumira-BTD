import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        paper: "#F4EFE4",
        card: "#FBF8F1",
        ink: "#18221D",
        muted: "#66716A",
        line: "#D8D0C0",
        clay: "#B0441F",
        clayDark: "#8E3415",
        gold: "#C08A2D",
        sage: "#5D735F",
        mist: "#E8E1D3",
      },
      fontFamily: {
        display: ["var(--font-fraunces)", "Georgia", "serif"],
        sans: ["var(--font-jakarta)", "system-ui", "sans-serif"],
      },
      boxShadow: {
        lift: "0 18px 40px -24px rgba(24, 34, 29, 0.35)",
      },
      maxWidth: {
        content: "72rem",
      },
    },
  },
  plugins: [],
};

export default config;
