import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// React talks only to Flask, never to the FHIR server (docs/decisions.md 001).
// The dev proxy keeps the session cookie same-origin.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": "http://localhost:5000",
      "/auth": "http://localhost:5000",
    },
  },
});
