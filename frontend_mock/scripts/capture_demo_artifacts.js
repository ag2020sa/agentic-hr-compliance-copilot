const { chromium } = require("@playwright/test");
const fs = require("fs");
const path = require("path");
const { spawn } = require("child_process");

const FRONTEND_URL = process.env.FRONTEND_URL || "http://127.0.0.1:5173";
const CHROME_PATH = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH || "/usr/bin/google-chrome";
const ROOT_DIR = path.resolve(__dirname, "..");
const PROJECT_DIR = path.resolve(ROOT_DIR, "..");
const SCREENSHOT_DIR = path.join(PROJECT_DIR, "docs", "demo_artifacts", "screenshots");
const SUMMARY_PATH = path.join(PROJECT_DIR, "docs", "demo_artifacts", "frontend_demo_artifacts.json");

async function canReach(url) {
  try {
    const response = await fetch(url, { signal: AbortSignal.timeout(1200) });
    return response.ok;
  } catch {
    return false;
  }
}

async function waitForServer(url, timeoutMs = 10000) {
  const startedAt = Date.now();
  while (Date.now() - startedAt < timeoutMs) {
    if (await canReach(url)) return;
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  throw new Error(`Frontend server did not become reachable at ${url}`);
}

async function ensureFrontendServer() {
  if (await canReach(FRONTEND_URL)) return null;
  const server = spawn("python3", ["-m", "http.server", "5173"], {
    cwd: ROOT_DIR,
    stdio: "ignore",
  });
  await waitForServer(FRONTEND_URL);
  return server;
}

async function main() {
  fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
  const server = await ensureFrontendServer();
  const launchOptions = fs.existsSync(CHROME_PATH) ? { executablePath: CHROME_PATH } : {};
  const browser = await chromium.launch({ headless: true, ...launchOptions });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const tenantId = `portfolio-demo-${Date.now()}`;

  async function clearToasts() {
    await page.locator(".toast").evaluateAll((nodes) => nodes.forEach((node) => node.remove())).catch(() => {});
  }

  try {
    await page.goto(FRONTEND_URL);
    await page.getByTestId("tenant-id").fill(tenantId);
    await page.getByTestId("refresh").click();
    await page.getByTestId("run-demo-flow").click();
    await page.getByTestId("case-count").waitFor({ state: "visible" });
    await page.waitForFunction(() => document.querySelector("[data-testid='case-count']")?.textContent?.includes("2 cases"));
    await page.waitForFunction(() => document.querySelector("[data-testid='metric-feedback']")?.textContent === "1");

    const workspacePath = path.join(SCREENSHOT_DIR, "frontend_workspace_demo.png");
    await clearToasts();
    await page.screenshot({ path: workspacePath, fullPage: true });

    await page.getByTestId("nav-audit").click();
    await page.waitForFunction(() => document.querySelector("[data-testid='audit-trail']")?.textContent?.includes("case_analysis"));
    const auditPath = path.join(SCREENSHOT_DIR, "frontend_audit_demo.png");
    await clearToasts();
    await page.screenshot({ path: auditPath, fullPage: true });

    await page.getByTestId("nav-ops").click();
    await page.getByTestId("run-eval").click();
    await page.waitForFunction(() => document.querySelector("#evalJson")?.textContent?.includes('"passed_tests": 5'));
    const opsPath = path.join(SCREENSHOT_DIR, "frontend_ops_demo.png");
    await clearToasts();
    await page.screenshot({ path: opsPath, fullPage: true });

    const summary = {
      generated_at: new Date().toISOString(),
      tenant_id: tenantId,
      frontend_url: FRONTEND_URL,
      screenshots: [
        path.relative(PROJECT_DIR, workspacePath),
        path.relative(PROJECT_DIR, auditPath),
        path.relative(PROJECT_DIR, opsPath),
      ],
    };
    fs.writeFileSync(SUMMARY_PATH, `${JSON.stringify(summary, null, 2)}\n`);
    console.log(JSON.stringify(summary, null, 2));
  } finally {
    await browser.close();
    if (server) server.kill();
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
