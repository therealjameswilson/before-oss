import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX720 !== "1" && !sources.includes("2004har14.pdf#page=9"),
  "Box 720 evidence is not in this public snapshot");

test("Box 720 keeps both Jane Smiley profiles and attributes teaching to the initialed filing only", async ({ page }) => {
  expect((await page.goto("./people/50e0c432-19dc-5712-bdb5-87e3fa9366e6/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Jane Smiley");
  await expect(page.getByRole("main")).not.toContainText("English teacher");
  expect((await page.goto("./people/6a6a3b03-be44-5024-ad9b-f3727125a02b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Jane C Smiley");
  await expect(page.getByRole("main")).toContainText("English teacher");
  await expect(page.getByRole("main")).toContainText("Undergraduate; B.A. recorded");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("English teacher");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("English teacher");
});
