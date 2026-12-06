import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX722 !== "1" && !sources.includes("Bounded Box 722 comparisons"),
  "Box 722 evidence is not in this public snapshot");

test("Box 722 keeps the compatible Everett Army reserve entry on only one profile", async ({ page }) => {
  expect((await page.goto("./people/8b64d546-6df9-5ec1-8ab0-d79520c4dfc6/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Enlisted Reserve Corps entry");
  await expect(page.getByRole("main")).toContainText("Automobile-manufacturing occupations");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Reserve Corps");
  expect((await page.goto("./people/c9401858-0c70-526d-9020-4737c946a60c/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Evidence conflicts" })).toContainText("incompatible");
  await expect(page.getByRole("main")).not.toContainText("Enlisted Reserve Corps entry");
  await expect(page.getByRole("main")).not.toContainText("Edward H Smith");
});

test("Box 722 does not display the unlinked Foy Smith station lead as public oil employment", async ({ page }) => {
  expect((await page.goto("./people/296f8c8b-7612-5eb7-b97c-265b94685692/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Foy E Smith");
  await expect(page.getByRole("main")).not.toContainText("Atlantic Service Station");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).not.toContainText("Foy E Smith");
});
