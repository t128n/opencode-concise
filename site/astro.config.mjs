import { defineConfig } from "astro/config"
import react from "@astrojs/react"
import tailwindcss from "@tailwindcss/vite"

// GitHub Pages project site: https://t128n.github.io/opencode-concise/
export default defineConfig({
  site: "https://t128n.github.io",
  base: "/opencode-concise",
  integrations: [react()],
  vite: { plugins: [tailwindcss()] },
})
