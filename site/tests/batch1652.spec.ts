import { expect, test, type Page } from "@playwright/test";

const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const lastCivilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});

test("Biggs's two teaching jobs preserve their chronology", async ({ page }) => {
  await page.goto("people/93c45e4a-c1a2-50f2-bf63-753ca44f6872/");
  await expect(lastCivilian(page)).toContainText("War Relocation Authority");
  await expect(lastCivilian(page)).toContainText("Documented civilian government employment");
  await expect(earlier(page)).toContainText("Methodist Board of Foreign Missions");
  await expect(evidence(page).getByRole("link", { name: /Biographic Register of the Department of State, 1950/i }).first())
    .toHaveAttribute("href", /\/page\/43\//);
});

test("Bray's Cornell work and OPA job are distinct without an inferred last employer", async ({ page }) => {
  await page.goto("people/1357d6af-6e00-5639-90e8-8c824e2e047e/");
  await expect(earlier(page)).toContainText("Cornell University");
  await expect(earlier(page)).toContainText("Office of Price Administration");
  await expect(evidence(page)).toContainText("February to August 1943");
  await expect(lastCivilian(page)).not.toContainText("Office of Price Administration");
});

test("Forsten's new register evidence stays qualified and distinguishes posting from arrival", async ({ page }) => {
  await page.goto("people/4171cc0a-b1c8-5308-8791-0df29b8ee5a1/");
  await expect(earlier(page)).toContainText("Engineering clerk (probable match)");
  await expect(earlier(page)).toContainText("medium");
  await expect(evidence(page)).toContainText("it need not be the effective posting date");
  await expect(lastCivilian(page)).not.toContainText("Federal Works Agency");
});

test("Neither Wilson nor Roof inherits the rejected namesake's federal career", async ({ page }) => {
  await page.goto("people/5fb54e17-1a20-5a54-b788-fc30f73f22bf/");
  await expect(page.getByRole("heading", { name: "Edward C Wilson", exact: true })).toBeVisible();
  await expect(page.locator("main")).not.toContainText("Department of Justice");
  await page.goto("people/edfbbbc2-3f67-51e5-bdba-2055348242ef/");
  await expect(page.getByRole("heading", { name: "William R Roof", exact: true })).toBeVisible();
  await expect(page.locator("main")).not.toContainText("Treasury");
});
