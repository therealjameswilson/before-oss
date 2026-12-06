import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX719 !== "1" && !sources.includes("S-1265-0000-0008-00001"),
  "Box 719 evidence is not in this public snapshot");

test("Box 719 qualifies the Miriam Sluchan wartime employment", async ({ page }) => {
  expect((await page.goto("./people/60bf4d6b-b09b-56e8-813d-a74abb50f4e0/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Employee; listed with the Secretariat");
  await expect(page.getByRole("main")).toContainText("A.B. degree candidate");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Secretariat");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Secretariat");
});

test("Box 719 separates Peter Sluiter's market, Camp Swift posting and OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/29d968b4-8b4e-5964-b760-88aa03d643ba/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Military police attachment, Camp Swift");
  await expect(page.getByRole("main")).toContainText("High school student; institution not named");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("803rd");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).toContainText("meat market");
});

test("Box 719 preserves the Slyder spelling and distinguishes Sluzevich's training", async ({ page }) => {
  expect((await page.goto("./people/8c35ef6f-00d7-549c-9548-d1a98001f4ed/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Jack F Slyder");
  await expect(page.getByRole("main")).toContainText("Slyper");
  expect((await page.goto("./people/7d703772-ff26-54e6-bfd6-06aad61462d5/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Officer candidate, Class 32-42");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Class 32-42");
});
