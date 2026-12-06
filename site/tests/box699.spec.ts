import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX699 !== "1" && !sources.includes("the-art-of-poetry-no-36-karl-shapiro"),
  "Box 699 evidence is not in this public snapshot");
const other = "Other documented affiliations and occupations";
const earlier = "Earlier pre-OSS affiliations";
const immediate = "Immediate pre-OSS affiliation";
const last = "Last civilian employer before service";
const evidence = "Evidence and citations";

test("Box 699 shows Shapiro’s employment separately from study and from the military", async ({ page }) => {
  expect((await page.goto("./people/058bcf30-30b6-5ff3-9b32-920b5f92a9ce/"))?.ok()).toBeTruthy();
  const history = page.getByRole("region", { name: earlier });
  await expect(history.getByRole("heading", { name: "Enoch Pratt Free Library", exact: true })).toBeVisible();
  await expect(history.getByRole("heading", { name: "Enoch Pratt Library School", exact: true })).toBeVisible();
  await expect(history).toContainText("Company headquarters clerk");
  await expect(history).toContainText("Sears");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Enoch Pratt Free Library");
  await expect(page.getByRole("region", { name: evidence })).toContainText("credential is unverified");
  await expect(page.locator('a[href*="the-art-of-poetry-no-36-karl-shapiro"]').first()).toBeVisible();
});

test("Box 699 sources Shannon’s immediately preceding military branch, not a civilian employer", async ({ page }) => {
  expect((await page.goto("./people/4ba5072f-f292-5093-8858-b2deee248d2c/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: immediate })).toContainText("United States Army");
  await expect(page.getByRole("region", { name: last })).not.toContainText("United States Army");
  await expect(page.locator('a[href*="arsof-history.org/icons/shannon.html"]').first()).toBeVisible();
});

test("Box 699 keeps the two John B. Sharp dossiers separately addressable", async ({ page }) => {
  expect((await page.goto("./people/34d052f9-72f6-5699-a897-92ab37c5d706/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: other })).toContainText("Enlisted Reserve Corps entry");
  expect((await page.goto("./people/bd591492-651e-50e3-872a-b652322f8361/"))?.ok()).toBeTruthy();
  await expect(page.getByText(/Enlisted Reserve Corps entry/)).toHaveCount(0);
  await expect(page.getByText(/No card evidence is transferred across the two dossiers/).first()).toBeVisible();
});
