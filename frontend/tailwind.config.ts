import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: { 0: "#0A0F1D", 1: "#0E1526", 2: "#121B32", 3: "#182443" },
        line: { DEFAULT: "#223055", soft: "#1A2440" },
        brand: { blue: "#2E6BFF", cyan: "#28D9E8", soft: "#1B3D8F" },
        status: { green: "#2FD98A", amber: "#F5A623", red: "#F0475B", critical: "#FF2E63" },
        text: { 0: "#F3F6FC", 1: "#AFBBD6", 2: "#7686AA" },
      },
      fontFamily: {
        sans: ["Inter", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      borderRadius: { xl2: "14px" },
    },
  },
  plugins: [],
};
export default config;
