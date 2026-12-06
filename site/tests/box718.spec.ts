import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX718 !== "1" && !sources.includes("veterans.nd.gov/sites/www/files/documents/resource/S_0.pdf"),
  "Box 718 evidence is not in this public snapshot");

test("Box 718 distinguishes Slocum's WWI units and civic roles from an OSS predecessor", async ({ page }) => {
  expect((await page.goto("./people/2bf67489-dbaf-53ef-82ba-48f25507cd04/"))?.ok()).toBeTruthy();
  const main = page.getByRole("main");
  await expect(main).toContainText("328th Infantry");
  await expect(main).toContainText("Rafu Shimpo");
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(conflict).toContainText("1894");
  await expect(conflict).toContainText("1895");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("328th Infantry");
});

test("Box 718 publishes the Slockbower campus role without assigning railroad employment", async ({ page }) => {
  expect((await page.goto("./people/049b0875-d40b-58c5-aa9e-adacc7f40990/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Business staff, campus newspaper");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Railroad");
});

test("Box 718 preserves the Slotkin filing and labels the teaching category without naming a school", async ({ page }) => {
  expect((await page.goto("./people/d30ecb3c-8afe-5212-a019-6ded91dd4ecd/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1 })).toContainText("A N Slotkin");
  await expect(page.getByRole("main")).toContainText("Secondary-school teachers and principals");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Board of Education");
});
