const { test, expect } = require("@playwright/test");

test("dashboard completes a high-risk case lifecycle", async ({ page }) => {
  const tenantId = `e2e-dashboard-${Date.now()}`;

  await page.goto("/");
  await page.getByTestId("tenant-id").fill(tenantId);
  await page.getByTestId("refresh").click();

  await expect(page.getByTestId("health-status")).toHaveText("ok");
  await expect(page.getByTestId("metric-total-cases")).toHaveText("0");

  await page.getByTestId("user-id").fill("e2e-hr-001");
  await page.getByTestId("role").selectOption("hr_specialist");
  await page.getByTestId("employee-id").fill("E-1001");
  await page.getByTestId("case-text").fill("نحتاج إجراء إنهاء عقد لموظف بسبب مخالفة ونريد صياغة الرد.");
  await page.getByTestId("analyze-case").click();

  await expect(page.getByTestId("submit-state")).toHaveText("ready");
  await expect(page.getByTestId("case-count")).toHaveText("1 cases");
  await expect(page.getByTestId("selected-case-status")).toHaveText("approval_pending");
  await expect(page.getByTestId("case-detail")).toContainText("termination");
  await expect(page.getByTestId("case-detail")).toContainText("high");
  await expect(page.getByTestId("metric-pending")).toHaveText("1");

  await page.getByRole("button", { name: "Approve" }).click();
  await expect(page.getByTestId("selected-case-status")).toHaveText("approved");
  await expect(page.getByTestId("metric-pending")).toHaveText("0");

  await page.getByRole("button", { name: "Record Feedback" }).click();
  await expect(page.getByTestId("metric-feedback")).toHaveText("1");

  await page.getByRole("button", { name: "Load Audit" }).click();
  await expect(page.getByTestId("audit-count")).toContainText("3 events");
  await expect(page.getByTestId("audit-trail")).toContainText("case_analysis");
  await expect(page.getByTestId("audit-trail")).toContainText("human_approval_decision");
  await expect(page.getByTestId("audit-trail")).toContainText("feedback_recorded");
});

test("dashboard shows recoverable API connection errors", async ({ page }) => {
  const tenantId = `e2e-offline-${Date.now()}`;

  await page.goto("/");
  await page.getByTestId("api-base").fill("http://127.0.0.1:9");
  await page.getByTestId("tenant-id").fill(tenantId);
  await page.getByTestId("refresh").click();

  await expect(page.getByTestId("health-status")).toHaveText("offline");
  await expect(page.getByTestId("app-status")).toContainText("Some dashboard data is unavailable");
  await expect(page.getByTestId("case-list")).toContainText("Cases unavailable");
  await expect(page.getByTestId("metric-total-cases")).toHaveText("--");
});
