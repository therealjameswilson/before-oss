import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX691 !== "1" && !sources.includes("news/11956251.arthur-sclater"),
  "Box 691 evidence is not in this public snapshot");

const indexed = "How the person appears in the index";
const civilian = "Last civilian employer before service";

test("the Harry Schwartz Army record stays on the separate enlisted profile", async ({ page }) => {
  expect((await page.goto("./people/82395afc-fdfa-57a3-b1a9-d75b8f3368cb/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: indexed })).toContainText("2ND LT");
  await expect(page.locator("main")).toContainText("Undergraduate (candidate identity)");
  await expect(page.locator("main")).not.toContainText("1943-08-26");
  expect((await page.goto("./people/0bb7195f-21ce-5420-8215-d22e51e3f323/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: indexed })).toContainText("T 5");
  await expect(page.getByRole("region", { name: "Other documented affiliations and occupations" })).toContainText("1943-08-26");
  await expect(page.locator("main")).not.toContainText("Undergraduate (candidate identity)");
});

test("the new Carnegie credit does not transfer between the Sanford variants", async ({ page }) => {
  expect((await page.goto("./people/a9a10897-8506-56a8-9318-88bfaf75f8c3/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).toContainText("Associate editor, historical supplementary volumes (candidate identity)");
  await expect(page.getByRole("link", { name: /Research in International Economics by Federal Agencies/ }).first()).toBeVisible();
  expect((await page.goto("./people/ba02d5d6-531c-5d07-95e2-5c68c926bee8/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).not.toContainText("Associate editor, historical supplementary volumes (candidate identity)");
});

test("Sclater's occupation is not a named civilian company or an oil-company result", async ({ page }) => {
  expect((await page.goto("./people/e845d1a5-e8e4-5c22-8d8d-75275a7952cb/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("Wood-pulp agent");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/wood.pulp|Anglo.Mexican/i);
  await expect(page.locator('a[href*="11956251.arthur-sclater"]').first()).toBeVisible();
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Oil company work list" })).not.toContainText("Arthur Sclater");
});

test("Yale doctoral study is distinct from Buffalo faculty evidence", async ({ page }) => {
  expect((await page.goto("./people/735f36f8-6e94-5d23-a384-7fd215c2f381/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).toContainText("Psychology doctoral student");
  await expect(page.locator("main")).toContainText("University of Buffalo");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Yale University");
});
