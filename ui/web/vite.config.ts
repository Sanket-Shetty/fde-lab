import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, "../..", "METRICS_"); // reads the repo's .env; stays on the server
  return {
    plugins: [react()],
    server: {
      proxy: {
        "/v1": {
          target: "http://localhost:8000",
          headers: { "X-API-Key": env.METRICS_API_KEY },
        },
      },
    },
  };
});
