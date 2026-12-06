import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX697 !== "1" && !sources.includes("SHDAI_Dossiers-Carriere-militaires_Air_1856_1920_0.pdf#page=644"),
  "Box 697 evidence is not in this public snapshot");
const earlier = "Earlier pre-OSS affiliations";
const other = "Other documented affiliations and occupations";
const immediate = "Immediate pre-OSS affiliation";
const last = "Last civilian employer before service";
const evidence = "Evidence and citations";

test("Box 697 keeps SerVaas's employer, earlier campus work and graduate study distinct", async ({ page }) => {
  expect((await page.goto("./people/f046ad43-c5c0-5fb5-9c2f-3ce38da14c64/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: immediate })).toContainText("Shortridge High School");
  await expect(page.getByRole("region", { name: last })).toContainText("Shortridge High School");
  const previous = page.getByRole("region", { name: earlier });
  await expect(previous).toContainText("Janitorial worker");
  await expect(previous).toContainText("Graduate chemistry student");
  await expect(page.getByRole("region", { name: last })).not.toContainText("DuPont");
});

test("Box 697 shows Sérot's military career and gives Seyd an occupation, not a publisher employer", async ({ page }) => {
  expect((await page.goto("./people/1e49ce8b-9f99-5f9b-bc4f-2a694d0da393/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: other })).toContainText("Officer cadet");
  await expect(page.locator('a[href*="SHDAI_Dossiers-Carriere-militaires_Air_1856_1920_0.pdf"]').first()).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("French military aviation");
  expect((await page.goto("./people/6d27cabf-88d3-5960-91bf-d1b98796537b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: evidence })).toContainText("writer in 1937");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Viking");
});

test("Box 697 consolidation exposes one Selz attendance with both independent citations", async ({ page }) => {
  expect((await page.goto("./people/a3f4d0d6-d47f-5c05-9534-a161d6edae5e/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier }).getByText("University student", { exact: true })).toHaveCount(1);
  await expect(page.getByRole("region", { name: evidence })).toContainText("Smithsonian biography gives 1937–1938");
  await expect(page.locator('a[href*="transcript_selz.pdf"]').first()).toBeVisible();
});
