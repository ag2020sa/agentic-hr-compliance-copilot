const { defineConfig } = require("@playwright/test");
const fs = require("fs");

const chromePath = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH || "/usr/bin/google-chrome";
const launchOptions = fs.existsSync(chromePath) ? { executablePath: chromePath } : {};

module.exports = defineConfig({
  testDir: "./tests",
  timeout: 45_000,
  expect: {
    timeout: 10_000,
  },
  reporter: [["list"]],
  use: {
    baseURL: "http://127.0.0.1:5173",
    browserName: "chromium",
    headless: true,
    launchOptions,
    viewport: { width: 1440, height: 1000 },
  },
  webServer: {
    command: "python3 -m http.server 5173",
    url: "http://127.0.0.1:5173",
    reuseExistingServer: true,
    timeout: 30_000,
  },
});
