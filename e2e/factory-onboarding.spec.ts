import { test, expect } from "@playwright/test";

test.describe("Paperclip Dev Factory — Full Onboarding Journey", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/");
  });

  // ─── Page Load & Structure ───────────────────────────────────────

  test("index page loads with correct title and structure", async ({
    page,
  }) => {
    await expect(page).toHaveTitle("Paperclip Dev Factory");
    await expect(page.locator("h1")).toContainText("Paperclip Dev Factory");
    await expect(page.locator(".lead")).toBeVisible();
  });

  test("security headers are present", async ({ page }) => {
    const response = await page.goto("/");
    const headers = response!.headers();
    expect(headers["content-security-policy"]).toContain("default-src 'self'");
    expect(headers["x-content-type-options"]).toBe("nosniff");
    expect(headers["x-frame-options"]).toBe("DENY");
    expect(headers["x-request-id"]).toBeTruthy();
  });

  test("progress rail shows 3 steps", async ({ page }) => {
    const steps = page.locator("[data-progress-step]");
    await expect(steps).toHaveCount(3);
    await expect(steps.nth(0)).toContainText("01 Intent");
    await expect(steps.nth(1)).toContainText("02 Routing");
    await expect(steps.nth(2)).toContainText("03 AI Draft");
  });

  // ─── Step 1: Intent ──────────────────────────────────────────────

  test("step 1 is visible on load, step 2 and 3 are hidden", async ({
    page,
  }) => {
    const panels = page.locator("[data-step]");
    await expect(panels.nth(0)).toBeVisible();
    await expect(panels.nth(0)).not.toHaveAttribute("hidden");
    await expect(panels.nth(1)).toHaveAttribute("hidden", "");
    await expect(panels.nth(2)).toHaveAttribute("hidden", "");
  });

  test("typing idea updates live preview", async ({ page }) => {
    const idea = page.locator("#idea");
    await idea.fill("AI 기반 자동화 워크스페이스 서비스");

    const preview = page.locator("[data-preview-name]");
    await expect(preview).toContainText("AI 기반 자동화 워크스페이스 서비스");
  });

  test("clicking next step advances to step 2", async ({ page }) => {
    await page.locator("[data-next-step]").click();

    const panels = page.locator("[data-step]");
    await expect(panels.nth(0)).toHaveAttribute("hidden", "");
    await expect(panels.nth(1)).toBeVisible();
    await expect(panels.nth(1)).not.toHaveAttribute("hidden");
  });

  // ─── Step 2: Routing ─────────────────────────────────────────────

  test("chip selection works and updates hidden fields", async ({ page }) => {
    await page.locator("[data-next-step]").click();

    // Select persona
    await page
      .locator('.choice-chip[data-target="persona"][data-value="solo-founder"]')
      .click();
    await expect(page.locator('input[name="persona"]')).toHaveValue(
      "solo-founder"
    );

    // Select intent
    await page
      .locator(
        '.choice-chip[data-target="intent"][data-value="launch-product"]'
      )
      .click();
    await expect(page.locator('input[name="intent"]')).toHaveValue(
      "launch-product"
    );

    // Select vibe
    await page
      .locator('.choice-chip[data-target="vibe"][data-value="premium"]')
      .click();
    await expect(page.locator('input[name="vibe"]')).toHaveValue("premium");

    // Select speed
    await page
      .locator(
        '.choice-chip[data-target="launch_speed"][data-value="this-week"]'
      )
      .click();
    await expect(page.locator('input[name="launch_speed"]')).toHaveValue(
      "this-week"
    );
  });

  test("selected chips get visual highlight", async ({ page }) => {
    await page.locator("[data-next-step]").click();

    const chip = page.locator(
      '.choice-chip[data-target="persona"][data-value="ops-manager"]'
    );
    await chip.click();

    await expect(chip).toHaveAttribute("data-selected", "true");
  });

  test("prev button returns to step 1", async ({ page }) => {
    await page.locator("[data-next-step]").click();
    await page.locator("[data-prev-step]").first().click();

    const panels = page.locator("[data-step]");
    await expect(panels.nth(0)).toBeVisible();
    await expect(panels.nth(0)).not.toHaveAttribute("hidden");
    await expect(panels.nth(1)).toHaveAttribute("hidden", "");
  });

  // ─── Step 3: AI Draft + Submit ───────────────────────────────────

  test("AI prefill fills step 3 fields from API", async ({ page }) => {
    // Step 1: type idea
    await page
      .locator("#idea")
      .fill(
        "운영팀의 반복 요청을 자동 분류하고 승인과 작업 생성을 한 화면에서 처리하는 서비스"
      );
    await page.locator("[data-next-step]").click();

    // Step 2: pick all chips
    await page
      .locator('.choice-chip[data-target="persona"][data-value="ops-manager"]')
      .click();
    await page
      .locator(
        '.choice-chip[data-target="intent"][data-value="automate-workflow"]'
      )
      .click();
    await page
      .locator('.choice-chip[data-target="vibe"][data-value="premium"]')
      .click();
    await page
      .locator(
        '.choice-chip[data-target="launch_speed"][data-value="this-month"]'
      )
      .click();

    // Click AI prefill
    const prefillBtn = page.locator("[data-run-prefill]");
    await prefillBtn.click();

    // Wait for prefill response
    await page.waitForResponse(
      (resp) =>
        resp.url().includes("/api/onboarding/prefill") &&
        resp.status() === 200,
      { timeout: 15_000 }
    );

    // Step 3 should now be visible
    const panels = page.locator("[data-step]");
    await expect(panels.nth(2)).toBeVisible();

    // Fields should be filled
    const targetUsers = page.locator('textarea[name="target_users"]');
    await expect(targetUsers).not.toHaveValue("");

    const features = page.locator('textarea[name="must_have_features"]');
    await expect(features).not.toHaveValue("");

    // Status pill should show success
    const status = page.locator("[data-prefill-status]");
    await expect(status).toHaveAttribute("data-state", "success");
  });

  test("full journey: idea → routing → draft → blueprint", async ({
    page,
  }) => {
    // ── Step 1: Intent
    await page
      .locator("#idea")
      .fill("프리랜서가 견적서를 AI로 생성하고 클라이언트와 공유하는 서비스");
    await page.locator("[data-next-step]").click();

    // ── Step 2: Routing
    await page
      .locator('.choice-chip[data-target="persona"][data-value="solo-founder"]')
      .click();
    await page
      .locator(
        '.choice-chip[data-target="intent"][data-value="launch-product"]'
      )
      .click();
    await page
      .locator('.choice-chip[data-target="vibe"][data-value="minimal"]')
      .click();
    await page
      .locator(
        '.choice-chip[data-target="launch_speed"][data-value="this-week"]'
      )
      .click();

    // Trigger AI prefill
    await page.locator("[data-run-prefill]").click();
    await page.waitForResponse(
      (resp) =>
        resp.url().includes("/api/onboarding/prefill") &&
        resp.status() === 200,
      { timeout: 15_000 }
    );

    // ── Step 3: Submit blueprint
    // Fields are filled by AI. Submit the form.
    await page.locator('button[type="submit"]').click();

    // Wait for page to reload with results
    await page.waitForLoadState("networkidle");

    // ── Verify results
    const resultCard = page.locator(".result-card");
    await expect(resultCard).toBeVisible();

    // Blueprint product name should appear
    const resultArticle = resultCard.locator("article");
    await expect(resultArticle).toBeVisible();

    // Agent roster should list planner, builder, qa
    const agentItems = resultArticle.locator("ul").first().locator("li");
    const agentText = await agentItems.allTextContents();
    const roles = agentText.join(" ").toLowerCase();
    expect(roles).toContain("planner");
    expect(roles).toContain("builder");
    expect(roles).toContain("qa");

    // Verification gate items should be listed
    const gateSection = resultArticle.locator("h4", { hasText: "검증 게이트" });
    await expect(gateSection).toBeVisible();

    await page.screenshot({ path: "e2e/artifacts/full-journey-result.png", fullPage: true });
  });

  // ─── API Endpoints ───────────────────────────────────────────────

  test("POST /api/requests returns 201 with blueprint", async ({ request }) => {
    const response = await request.post("/api/requests", {
      data: {
        idea: "비개발자가 아이디어를 입력하면 에이전트 팀이 개발을 진행하는 플랫폼",
        target_users: "창업자",
        must_have_features: ["요구사항 입력 폼", "청사진 자동 생성"],
        constraints: ["MVP 범위 유지"],
        github_visibility: "public",
      },
    });

    expect(response.status()).toBe(201);
    const body = await response.json();
    expect(body.id).toBeTruthy();
    expect(body.blueprint.product_name).toBeTruthy();
    expect(body.blueprint.agent_roster.length).toBeGreaterThanOrEqual(3);
    expect(body.verification_gate.intake.status).toBe("passed");
    expect(body.verification_gate.blueprint.status).toBe("passed");
  });

  test("POST /api/onboarding/prefill returns AI suggestions", async ({
    request,
  }) => {
    const response = await request.post("/api/onboarding/prefill", {
      data: {
        idea: "운영팀 반복 요청을 자동 분류하는 AI 워크스페이스",
        persona: "ops-manager",
        intent: "automate-workflow",
        vibe: "premium",
        launch_speed: "this-month",
      },
    });

    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.product_name).toBeTruthy();
    expect(body.hero_summary).toBeTruthy();
    expect(body.must_have_features.length).toBeGreaterThanOrEqual(3);
    expect(body.constraints.length).toBeGreaterThanOrEqual(2);
  });

  test("GET /health returns healthy", async ({ request }) => {
    const response = await request.get("/health");
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.status).toBe("healthy");
    expect(body.version).toBe("0.1.0");
  });

  test("GET /health/ready checks database", async ({ request }) => {
    const response = await request.get("/health/ready");
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.checks.database.ok).toBe(true);
  });

  // ─── Error Handling ──────────────────────────────────────────────

  test("POST /api/requests with invalid data returns 422", async ({
    request,
  }) => {
    const response = await request.post("/api/requests", {
      data: {
        idea: "short",
        target_users: "u",
        must_have_features: [],
      },
    });

    expect(response.status()).toBe(422);
  });

  // ─── Responsive & Visual ─────────────────────────────────────────

  test("page renders correctly on mobile viewport", async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto("/");

    await expect(page.locator("h1")).toBeVisible();
    await expect(page.locator("#idea")).toBeVisible();

    await page.screenshot({ path: "e2e/artifacts/mobile-viewport.png", fullPage: true });
  });
});
