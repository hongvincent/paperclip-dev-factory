import { test, expect } from "@playwright/test";

test("debug: capture all console messages and test next button", async ({
  page,
}) => {
  const consoleMessages: string[] = [];
  const errors: string[] = [];

  page.on("console", (msg) => {
    consoleMessages.push(`${msg.type()}: ${msg.text()}`);
  });

  page.on("pageerror", (error) => {
    errors.push(error.message);
  });

  await page.goto("/");

  console.log("\n=== PAGE LOADED ===");

  // Check if steps array is populated
  const stepsCount = await page.locator("[data-step]").count();
  console.log("Steps found:", stepsCount);

  // Check if next button exists
  const nextButtonCount = await page.locator("[data-next-step]").count();
  console.log("Next buttons found:", nextButtonCount);

  // Check current step visibility
  for (let i = 0; i < stepsCount; i++) {
    const step = page.locator("[data-step]").nth(i);
    const isVisible = await step.isVisible();
    const hasHidden = await step.getAttribute("hidden");
    console.log(`Step ${i}: visible=${isVisible}, hidden_attr=${hasHidden}`);
  }

  // Try clicking next button
  console.log("\n=== CLICKING NEXT BUTTON ===");
  const nextButton = page.locator("[data-next-step]").first();
  await nextButton.click();

  // Wait a bit
  await page.waitForTimeout(500);

  // Check step visibility after click
  for (let i = 0; i < stepsCount; i++) {
    const step = page.locator("[data-step]").nth(i);
    const isVisible = await step.isVisible();
    const hasHidden = await step.getAttribute("hidden");
    console.log(`After click - Step ${i}: visible=${isVisible}, hidden_attr=${hasHidden}`);
  }

  console.log("\n=== CONSOLE MESSAGES ===");
  consoleMessages.forEach((msg) => console.log(msg));

  console.log("\n=== ERRORS ===");
  errors.forEach((err) => console.log(err));

  if (errors.length > 0) {
    throw new Error(`Page errors detected: ${errors.join(", ")}`);
  }

  // Final assertion
  const step0Visible = await page.locator("[data-step]").nth(0).isVisible();
  const step1Visible = await page.locator("[data-step]").nth(1).isVisible();

  console.log(`\nFinal: Step 0 visible=${step0Visible}, Step 1 visible=${step1Visible}`);

  expect(step1Visible).toBe(true);
});

test("debug: test auto-fill example button", async ({ page }) => {
  const consoleMessages: string[] = [];

  page.on("console", (msg) => {
    consoleMessages.push(`${msg.type()}: ${msg.text()}`);
  });

  await page.goto("/");

  const ideaField = page.locator("#idea");
  const fillButton = page.locator("[data-fill-example]");

  console.log("\n=== CHECKING AUTO-FILL BUTTON ===");
  const fillButtonExists = await fillButton.count();
  console.log("Fill button count:", fillButtonExists);

  if (fillButtonExists > 0) {
    await fillButton.click();
    await page.waitForTimeout(300);

    const ideaValue = await ideaField.inputValue();
    console.log("Idea value after click:", ideaValue);
    console.log("Length:", ideaValue.length);

    expect(ideaValue.length).toBeGreaterThan(12);
  } else {
    console.log("ERROR: Fill button not found!");
  }

  console.log("\n=== CONSOLE MESSAGES ===");
  consoleMessages.forEach((msg) => console.log(msg));
});
