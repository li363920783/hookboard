import { fileURLToPath, URL } from "node:url";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { viteSingleFile } from "vite-plugin-singlefile";

// The hub serves exactly one file: web/index.html. Everything is inlined into
// it at build time so there is still nothing else to serve, and it works offline.
// The hub can bind a LAN address instead of loopback (see config.json), so the
// dev proxy target is overridable without editing this file.
const HUB_URL = process.env.HUB_URL || "http://127.0.0.1:8899";

export default defineConfig({
  plugins: [react(), viteSingleFile()],
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
  },
  server: {
    proxy: {
      "/api": HUB_URL,
      "/a": HUB_URL,
    },
  },
  build: { outDir: "dist", emptyOutDir: true },
});