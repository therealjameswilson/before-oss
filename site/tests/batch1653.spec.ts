import { expect, test, type Page } from "@playwright/test";

const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});
const lastCivilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });

test("Knox's two teaching appointments use the corresponding historical college names", async ({ page }) => {
  await page.goto("people/a7a1c327-d4ad-59d5-b373-0b749d362807/");
  await expect(earlier(page)).toContainText("Morgan College");
  await expect(lastCivilian(page)).toContainText("Morgan State College");
  await expect(evidence(page)).toContainText("November 20, 1939");
});

test("Kidd's archivist job and trustees' legal staff are not conflated", async ({ page }) => {
  await page.goto("people/f3f64ef6-1d83-5d1c-bb76-519d40ab6288/");
  await expect(earlier(page)).toContainText("Assistant archivist");
  await expect(earlier(page)).toContainText("Documented civilian government employment");
  await expect(evidence(page)).toContainText("No direct corporate hire");
  await expect(lastCivilian(page)).not.toContainText("Associated Gas and Electric");
});

test("Olson's petroleum occupation is not a named oil company", async ({ page }) => {
  await page.goto("people/d65b9333-c8d3-5fae-ac0d-17e47aeb23a0/");
  await expect(earlier(page)).toContainText("Petroleum engineer (employer unnamed)");
  await page.goto("oil-companies/");
  await expect(page.getByRole("link", { name: /Clinton L Olson/ })).toHaveCount(0);
});

test("Martin's immediate commission role is distinct from his verified WPB job", async ({ page }) => {
  await page.goto("people/ac722df1-5455-58ba-8abf-a5f8b0573e8b/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate).toContainText("Urgency Rating Commission");
  await expect(immediate).not.toContainText("Documented civilian government employment");
  await expect(earlier(page)).toContainText("War Production Board");
  await expect(evidence(page)).toContainText("neither establishes a separate commission payroll");
});

test("A retrospective FEA title does not create a verified 1942 FEA appointment", async ({ page }) => {
  await page.goto("people/8b8cca0e-e89e-5b4a-8c3e-ff97c62e917d/");
  await expect(earlier(page)).toContainText("Farm Credit Administration");
  await expect(earlier(page)).toContainText("Personnel officer (appointment start unresolved)");
  await expect(evidence(page)).toContainText("September 25, 1943");
  await expect(lastCivilian(page)).not.toContainText("Foreign Economic Administration");
});
