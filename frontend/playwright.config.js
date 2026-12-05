import { defineConfig } from "@playwright/test";

const baseURL = "http://127.0.0.1:8765";
export default defineConfig({
  testDir: "./tests",
  reporter: "line",
  use: {
    baseURL,
    browserName: "chromium",
    launchOptions: { executablePath: process.env.CHROMIUM_PATH },
  },
  webServer: {
    command: `${process.env.TP2_PYTHON ?? "python"} -m portail --port 8765 --fail-once`,
    cwd: "..",
    port: 8765,
    reuseExistingServer: false,
  },
});
