import { expect, test } from "@playwright/test";

const badge = "Documented civilian government employment";

test("a source-backed civilian appointment is distinct from intervening military service", async ({ page }) => {
  await page.goto("people/e8b40847-8897-5d2a-8d44-03dbd47d705f/");
  const lastCivilian = page.getByRole("region", { name: "Last civilian employer before service", exact: true });
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });
  await expect(lastCivilian).toContainText("Federal Bureau of Investigation");
  const evidence = lastCivilian.getByRole("link", { name: badge, exact: true });
  await expect(evidence).toBeVisible();
  const target = await evidence.getAttribute("href");
  expect(target).toMatch(/^#claim-/);
  await expect(page.locator(target!)).toContainText("Interview");
  await expect(immediate).toContainText("Counter Intelligence Corps");
  await expect(immediate.getByRole("link", { name: badge })).toHaveCount(0);
});

test("the employment decision does not carry over to an unresolved duplicate", async ({ page }) => {
  await page.goto("people/6a07b2e4-a988-57d7-b0b5-8769c3b4ce23/");
  await expect(page.getByRole("link", { name: badge, exact: true }).first()).toBeVisible();
  await page.goto("people/31642b74-4ab5-5552-8fb9-6ff12ee33c72/");
  await expect(page.getByRole("link", { name: badge, exact: true })).toHaveCount(0);
});

test("an earlier verified civilian job does not become the immediate affiliation", async ({ page }) => {
  await page.goto("people/d66cd8d4-b1c4-5dff-9432-a69a90e7caa4/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });
  const earlier = page.getByRole("region", { name: /^(Earlier pre-OSS affiliations|Other documented affiliations and occupations)$/ });
  await expect(immediate).toContainText("Special Operations Executive");
  await expect(immediate.getByRole("link", { name: badge })).toHaveCount(0);
  await expect(earlier.getByRole("link", { name: badge, exact: true })).toHaveCount(1);
  await expect(earlier).toContainText("Consular Service clerk");
});
