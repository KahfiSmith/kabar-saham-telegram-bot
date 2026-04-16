import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./hooks/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        surface: "#f3f6f8",
        ink: "#111827",
        muted: "#667085",
        line: "#d8e0e5",
        accent: "#0f7b6c",
        mint: "#d9f2ea",
        sun: "#f5b84b",
        warning: "#a16207",
        danger: "#c24141",
      },
    },
  },
  plugins: [],
};

export default config;
