/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#0D0D12",
        primary: "#0D0D12",
        accent: "#C9A84C",
        surface: "#FAF8F5",
        "surface-dark": "#1A1A24",
        "text-light": "#FAF8F5",
        "text-dark": "#2A2A35",
        "text-muted": "#A1A1AA"
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
        serif: ['"Playfair Display"', 'serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      }
    },
  },
  plugins: [],
}
