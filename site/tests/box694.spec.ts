import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX694 !== "1" && !sources.includes("sn85040694"),
  "Box 694 evidence is not in this public snapshot");

const earlier = "Earlier pre-OSS affiliations";
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";

test("Box 694 keeps student history and newsroom contributions out of the last-employer section", async ({ page }) => {
  expect((await page.goto("./people/150753e4-19dc-51f0-a280-9b7a243259b7/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toContainText("St. Lawrence University");
  await expect(page.getByRole("region", { name: earlier })).toContainText("Student; directed a campus play");
  await expect(page.getByRole("region", { name: earlier })).toContainText("precise degree history under review");
  await expect(page.getByRole("region", { name: last })).not.toContainText("St. Lawrence University");
  expect((await page.goto("./people/0a0e60a5-9fdc-5aee-b8e9-70dcfadbd70b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toContainText("Washington Times Herald");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Washington Times Herald");
  await expect(page.locator('a[href*="sn85040694"]').first()).toBeVisible();
});

test("Box 694 separates documented earlier work from the later OSS or Army pathways", async ({ page }) => {
  expect((await page.goto("./people/9b1b6453-00f3-531e-8726-16e833e8edd5/"))?.ok()).toBeTruthy();
  for (const label of ["Die Freiheit", "Volkszeitung für Südwestsachsen", "Volksblatt für Anhalt", "Deutsche Friedensgesellschaft", "Reichstag"]) {
    await expect(page.getByRole("region", { name: earlier })).toContainText(label);
  }
  expect((await page.goto("./people/5a4dccbe-4f04-5fbf-aacf-2fcc29c92afe/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).toContainText("National Broadcasting Company");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("National Broadcasting Company");
  await expect(page.locator('a[href*="Tune-In-1943-05.pdf#page=48"]').first()).toBeVisible();
  expect((await page.goto("./people/e98c7cf5-db89-5a51-ac64-6ba8bc7a5a37/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: immediate })).toContainText("Fort Oglethorpe");
  await expect(page.getByRole("region", { name: earlier })).toHaveCount(0);
  await expect(page.getByRole("region", { name: last })).not.toContainText("Fort Snelling");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("Fort Snelling");
});
