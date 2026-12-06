import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX717 !== "1" && !sources.includes("business-interregnum-in-hollywood"),
  "Box 717 evidence is not in this public snapshot");

test("Box 717 shows George Skouras at Warner Bros. separately from theater ownership", async ({ page }) => {
  expect((await page.goto("./people/463fca81-940f-5324-96b6-fe87f8f73e04/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(earlier).toContainText("Warner Bros.");
  await expect(earlier).toContainText("Skouras Theatre Chain");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Skouras Theatre Chain");
});

test("Box 717 shows Frank Skokoski's replacement depot in the immediate slot", async ({ page }) => {
  expect((await page.goto("./people/00957063-3d4a-5a8d-92f4-54da2c3b8905/"))?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate).toContainText("Army replacement depot");
  await expect(immediate).not.toContainText("541st Parachute Infantry Regiment");
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("541st Parachute Infantry Regiment");
});

test("Box 717 documents Sladek's Library of Congress work without a direct OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/89f18c27-1fe5-54b0-9e2a-f04d649b93e7/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(earlier).toContainText("Library of Congress");
  await expect(earlier).toContainText("German University in Prague");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Library of Congress");
});
